"""Extract the 93 mapping units from the v1 manuscript (.tex) into data/units.csv.

Usage: python scripts/extract_units.py data/manuscript_v1.tex data/units.csv
"""
import csv
import re
import sys

TABLE_INSTRUMENT = {
    "tab1a": "ECC-2", "tab1b": "ECC-2", "tab1c": "ECC-2", "tabA1": "ECC-2", "tabA2": "ECC-2",
    "tab2a": "PDPL", "tab2b": "PDPL", "tabA4": "PDPL", "tabA5": "PDPL", "tabA6": "PDPL", "tabA7": "PDPL",
    "tab3a": "SAMA CSF", "tab3b": "SAMA CSF", "tab3c": "SAMA CSF", "tab3d": "SAMA CSF",
    "tabA9": "SAMA CSF", "tabA10": "SAMA CSF",
}
SEVERITIES = ("Critical", "Structural", "Procedural", "Minor")


def clean(s: str) -> str:
    s = re.sub(r"\\textsuperscript\{[^}]*\}", "", s)
    s = re.sub(r"\\(emph|textit|textbf)\{([^}]*)\}", r"\2", s)
    s = re.sub(r"\\ref\{[^}]*\}", "", s)
    s = s.replace("---", "—").replace("--", "–").replace("~", " ")
    s = s.replace("\\S", "§").replace("\\&", "&").replace("``", '"').replace("''", '"')
    return re.sub(r"\s+", " ", s).strip()


def main(tex_path: str, out_path: str) -> None:
    tex = open(tex_path, encoding="utf-8").read()
    rows = []
    for m in re.finditer(r"\\begin\{table\}.*?\\end\{table\}", tex, re.S):
        block = m.group(0)
        lab = re.search(r"\\label\{(tab[^}]*)\}", block)
        if not lab or lab.group(1) not in TABLE_INSTRUMENT:
            continue
        table_id = lab.group(1)
        body = re.search(r"\\midrule(.*?)\\bottomrule", block, re.S).group(1)
        for line in body.split("\\\\"):
            line = line.strip()
            if not line:
                continue
            cells = [c.strip() for c in line.split("&")]
            if len(cells) != 4:
                raise ValueError(f"Unexpected row in {table_id}: {line[:80]}")
            unit, ref, sev, delta = (clean(c) for c in cells)
            sev = sev.split()[0]
            assert sev in SEVERITIES, (table_id, unit, sev)
            rows.append({
                "instrument": TABLE_INSTRUMENT[table_id],
                "unit": unit,
                "counterpart": ref,
                "severity": sev,
                "delta": delta,
                "source_table": table_id,
            })
    for i, r in enumerate(rows, 1):
        r["unit_id"] = f"U{i:03d}"
    fields = ["unit_id", "instrument", "unit", "counterpart", "severity", "delta", "source_table"]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    # Consistency check against the manuscript's reported counts
    from collections import Counter
    n = Counter(r["instrument"] for r in rows)
    cs = Counter(r["instrument"] for r in rows if r["severity"] in ("Critical", "Structural"))
    print("units:", dict(n), "total", len(rows))
    print("Critical/Structural:", dict(cs), "total", sum(cs.values()))
    print("by severity:", dict(Counter(r["severity"] for r in rows)))
    assert len(rows) == 93 and n == {"ECC-2": 28, "PDPL": 33, "SAMA CSF": 32}
    assert cs == {"ECC-2": 21, "PDPL": 17, "SAMA CSF": 18}


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
