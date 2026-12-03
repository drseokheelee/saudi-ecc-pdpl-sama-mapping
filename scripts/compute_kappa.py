"""Compare the second coder's ratings with the author's and report agreement.

Usage: python scripts/compute_kappa.py <answer_key.csv> <returned_coding_sheet.xlsx> <output folder>
Outputs: printed summary, agreement_summary.txt and disagreements.csv in the output folder (for the adjudication meeting)
"""
import csv
import random
import sys
from pathlib import Path

from openpyxl import load_workbook
from sklearn.metrics import cohen_kappa_score, confusion_matrix

CATS = ["A", "B", "C"]
N_BOOT = 2000
SEED = 20261202


def boot_ci(a, b, **kw):
    rng = random.Random(SEED)
    n, vals = len(a), []
    for _ in range(N_BOOT):
        idx = [rng.randrange(n) for _ in range(n)]
        x, y = [a[i] for i in idx], [b[i] for i in idx]
        if len(set(x) | set(y)) < 2:
            continue
        vals.append(cohen_kappa_score(x, y, **kw))
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def main(key_csv: str, sheet_xlsx: str, out_dir: str) -> None:
    key = {r["unit_id"]: r for r in csv.DictReader(open(key_csv, encoding="utf-8"))}
    wb = load_workbook(sheet_xlsx, data_only=True)
    ws = wb["Coding"]
    hdr = [str(c.value or "") for c in ws[1]]
    col = lambda s: next(i for i, h in enumerate(hdr) if h.startswith(s))
    c_id, c_rate, c_reason = col("Unit ID"), col("Your rating"), col("Reason")
    c_drv = next((i for i, h in enumerate(hdr) if h.startswith("If B")), None)
    coder = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[c_id] is None:
            continue
        rating = (str(row[c_rate]).strip().upper() if row[c_rate] else "")
        if rating not in CATS:
            raise ValueError(f"Missing or invalid rating for {row[c_id]}: {row[c_rate]!r}")
        drv = (str(row[c_drv]).strip().upper() if c_drv is not None and row[c_drv] else "")
        coder[row[c_id]] = {"rating": rating, "reason": row[c_reason] or "", "driver": drv}
    missing = set(key) - set(coder)
    if missing:
        raise ValueError(f"Units not rated: {sorted(missing)}")

    ids = sorted(key)
    a = [key[i]["author_category"] for i in ids]
    b = [coder[i]["rating"] for i in ids]
    a_bin = ["no" if x == "A" else "yes" for x in a]
    b_bin = ["no" if x == "A" else "yes" for x in b]

    agree = sum(x == y for x, y in zip(a, b)) / len(a)
    k3 = cohen_kappa_score(a, b, labels=CATS)
    kw = cohen_kappa_score(a, b, labels=CATS, weights="linear")
    kb = cohen_kappa_score(a_bin, b_bin)
    ci3, ciw, cib = boot_ci(a, b, labels=CATS), boot_ci(a, b, labels=CATS, weights="linear"), boot_ci(a_bin, b_bin)
    cm = confusion_matrix(a, b, labels=CATS)

    lines = [
        f"Units compared: {len(a)}",
        f"Percent agreement (3 categories): {agree:.1%}",
        f"Cohen's kappa, 3 categories: {k3:.3f} (95% bootstrap CI {ci3[0]:.3f} to {ci3[1]:.3f})",
        f"Linearly weighted kappa (A<B<C): {kw:.3f} (95% CI {ciw[0]:.3f} to {ciw[1]:.3f})",
        f"Cohen's kappa, binary extra action needed vs not: {kb:.3f} (95% CI {cib[0]:.3f} to {cib[1]:.3f})",
        "Confusion matrix (rows = author, columns = coder 2; order A, B, C):",
        *("  " + " ".join(f"{v:3d}" for v in r) for r in cm),
        f"Units without agreement: {sum(x != y for x, y in zip(a, b))}",
    ]
    # stricter-driver agreement on units both raters placed in B
    units = {u["unit_id"]: u for u in csv.DictReader(open(Path(__file__).resolve().parents[1] / "data" / "units_with_applicability.csv", encoding="utf-8"))}
    to_ps = {"prescribed parameter": "P", "scope or actor": "S"}
    bb = [i for i in ids if a[ids.index(i)] == "B" and coder[i]["rating"] == "B" and coder[i]["driver"] in ("P", "S")]
    if bb:
        da = [to_ps[units[i]["stricter_driver"]] for i in bb]; dc = [coder[i]["driver"] for i in bb]
        pa = sum(x == y for x, y in zip(da, dc)) / len(bb)
        kd = cohen_kappa_score(da, dc) if len(set(da) | set(dc)) > 1 else float("nan")
        lines += [f"Stricter driver (P/S), units both rated B: n={len(bb)}, agreement {pa:.1%}, kappa {kd:.3f}",
                  "  driver disagreements: " + ", ".join(f"{i} author {x} / coder {y}" for i, x, y in zip(bb, da, dc) if x != y)]
    # cluster check
    if "Cluster check" in wb.sheetnames:
        wc = wb["Cluster check"]; h = [str(c.value or "") for c in wc[1]]
        ci = next(i for i, x in enumerate(h) if x.startswith("Same control")); cc = next(i for i, x in enumerate(h) if x.startswith("Comment"))
        ans = [(r[1], r[3], str(r[ci] or "").strip().lower(), r[cc] or "") for r in wc.iter_rows(min_row=2, values_only=True) if r[0]]
        yes = sum(x[2] == "yes" for x in ans); blank = sum(x[2] not in ("yes", "no") for x in ans)
        lines += [f"Cluster check: coder agrees with {yes} of {len(ans)} ECC-CSF pairs ({blank} unanswered)",
                  *(f"  not agreed: {e} / {c} {('- ' + m) if m else ''}" for e, c, r, m in ans if r == "no")]
    print("\n".join(lines))
    out = Path(out_dir)
    (out / "agreement_summary.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    with open(out / "disagreements.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["unit_id", "instrument", "unit", "author_severity", "author_category",
                    "coder2_category", "coder2_reason", "resolution", "rating_changed (Y/N)"])
        for i in ids:
            if key[i]["author_category"] != coder[i]["rating"]:
                k = key[i]
                w.writerow([i, k["instrument"], k["unit"], k["author_severity"], k["author_category"],
                            coder[i]["rating"], coder[i]["reason"], "", ""])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
