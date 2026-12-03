"""Add stricter-obligation driver and cross-instrument linkage tags; compute summary and sensitivity counts."""
import csv, pathlib
from collections import Counter, defaultdict
out = pathlib.Path(__file__).resolve().parents[1] / "data"
units = list(csv.DictReader(open(out / "units_with_applicability.csv", encoding="utf-8")))
NEW, STR = "New obligation", "Stricter obligation"
# driver of each stricter obligation (first author's reading of the delta)
PARAM = {"1-3","1-5","1-6","2-2","2-4","2-5","2-6","2-10","2-11","2-12","2-15","4-2","Art31",
         "3.2.1","3.2.4","3.3.5","3.3.7","3.3.8","3.3.10","3.3.14","3.4.1"}
SCOPE = {"1-1","3.1.3","1-8","Art5–7","Art10","Art27","Art23","IR-auto","Art29(1)","Art29(2)(b)","Art19","Art36","Art25–26",
         "3.1.2","3.1.6"}
# rule: where a unit has both kinds of element, scope or actor takes precedence (S > P)
MIXED = {"1-1": "also prescribes content (action plan, review triggers); approval by the Authorized Official makes it S",
         "3.1.3": "also prescribes content and a standards layer; board endorsement makes it S"}
LINK = defaultdict(list)
for c in ["4-1","4-2","3.4.1","3.4.2","3.4.3","Art8"]: LINK[c].append("flow-down")
for c in ["Art19","Art23","Art24"]: LINK[c].append("incorporation by reference")
for c in ["2-7","4-2"]: LINK[c].append("delegation")
for c in ["Art23","Art24"]: LINK[c].append("coexisting authorities")
for c in ["2-13","3.3.15","Art20"]: LINK[c].append("cumulative reporting")
for u in units:
    c = u["code"]
    u["stricter_driver"] = ("prescribed parameter" if c in PARAM else "scope or actor" if c in SCOPE else "") if u["severity"] == STR else ""
    if u["severity"] == STR: assert u["stricter_driver"], c
    u["linkage"] = "; ".join(LINK.get(c, []))
    u["driver_note"] = MIXED.get(c, "")
assert sum(u["stricter_driver"]=="prescribed parameter" for u in units)==len(PARAM)
assert sum(u["stricter_driver"]=="scope or actor" for u in units)==len(SCOPE)
with open(out / "units_with_applicability.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(units[0].keys())); w.writeheader(); w.writerows(units)

rows = []
for inst in ["ECC-2","PDPL","SAMA CSF",None]:
    s = [u for u in units if inst is None or u["instrument"]==inst]
    n = len(s); new = sum(u["severity"]==NEW for u in s)
    p = sum(u["stricter_driver"]=="prescribed parameter" for u in s); sc = sum(u["stricter_driver"]=="scope or actor" for u in s)
    rows.append(dict(instrument=inst or "Total", units=n, new=new, stricter_parameter=p, stricter_scope=sc,
                     new_or_stricter=new+p+sc, pct_all=round(100*(new+p+sc)/n), new_or_scope=new+sc, pct_conservative=round(100*(new+sc)/n)))
with open(out / "driver_summary.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
for r in rows: print(r)

# linkage summary
lk = Counter(); sev = defaultdict(Counter)
for u in units:
    for t in filter(None, u["linkage"].split("; ")): lk[t]+=1; sev[t][u["severity"]]+=1
linked = [u for u in units if u["linkage"]]
print("linkage", dict(lk), "distinct linked units", len(linked), Counter(u["severity"] for u in linked))
for t in sev: print(t, dict(sev[t]), [u["code"] for u in units if t in u["linkage"]])

# sensitivity of distinct actions for bank+CNI profile
app = [u for u in units if u["code"]!="Art23" and u["severity"] in (NEW, STR)]
full = len({u["cluster"] for u in app})
bygt = len({(u["cluster"], u["severity"]) for u in app})
print("bank+CNI: units", len(app), "no merge", len(app), "merge same gap type only", bygt, "full", full)
