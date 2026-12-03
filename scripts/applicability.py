"""Applicability and shared-implementation model over the 93-unit dataset.
Adds role/cluster tags to each unit and computes, for illustrative profiles, how many units apply
directly, by contractual flow-down, or remain undetermined from the texts, and how many distinct
implementation actions remain once units that share a control objective are implemented once.
Usage: python scripts/applicability.py data/units.csv data/
"""
import csv, re, sys
from collections import Counter, OrderedDict
from pathlib import Path

NEW, STR = "New obligation", "Stricter obligation"
units = list(csv.DictReader(open(sys.argv[1], encoding="utf-8")))
out = Path(sys.argv[2])

def code(u):
    m = re.match(r"^(\d-\d{1,2}|\d\.\d\.\d+) ", u["unit"])
    if m: return m.group(1)
    if u["unit"].startswith("IR Art. 4(5)(c)"): return "IR-auto"
    m = re.match(r"^Art\. ([\d–()a-z]+)", u["unit"]); return "Art" + m.group(1)

# ---- shared-implementation clusters (same control objective in ECC-2 and CSF) ----
CLUSTER = {"1-1": "strategy", "3.1.2": "strategy", "1-3": "policy", "3.1.3": "policy", "1-4": "roles", "3.1.4": "roles",
    "1-5": "risk", "3.2.1": "risk", "1-6": "projects", "3.1.5": "projects", "1-7": "compliance", "3.2.2": "compliance",
    "1-8": "audit", "3.2.5": "audit", "1-9": "hr", "3.3.1": "hr", "1-10": "awareness", "3.1.6": "awareness", "3.1.7": "awareness",
    "2-1": "assets", "3.3.3": "assets", "2-2": "iam", "3.3.5": "iam", "2-5": "network", "3.3.8": "network",
    "2-6": "mobile", "3.3.10": "mobile", "2-8": "crypto", "3.3.9": "crypto", "2-10": "vuln", "3.3.17": "vuln",
    "2-11": "pentest", "3.2.4": "pentest", "2-12": "logging", "3.3.14": "logging", "2-14": "physical", "3.3.2": "physical",
    "2-15": "appsec", "3.3.6": "appsec", "4-1": "thirdparty", "3.4.1": "thirdparty"}
# duties owed to a specific regulator (report, approve, no-objection, register) are never merged
REGULATOR_FACING = {"1-2", "2-13", "3.1.1", "3.3.13", "3.3.15", "3.4.2", "3.4.3", "4-2", "Art20", "Art30(4)(c)"}

# ---- PDPL roles ----
TRANSFER = {"Art29(1)", "Art29(2)(a)", "Art29(2)(b)", "Art29(2)(c)", "Art29(3)"}
BOTH = {"Art8", "Art19", "Art20", "Art35", "Art36", "Art38(2)", "Art40"} | TRANSFER   # bind processors too
COND = {"Art23": "health", "Art24": "credit"}
NONBANK_EXCL = {"3.2.3", "3.3.12", "3.3.13"}

for u in units:
    c = code(u); u["code"] = c
    u["cluster"] = CLUSTER.get(c, c) if c not in REGULATOR_FACING else c
    u["regulator_facing"] = "yes" if c in REGULATOR_FACING else ""
    if u["instrument"] == "PDPL":
        u["addressee"] = "controller and processor" if c in BOTH else "controller"
        u["condition"] = "transfer outside the Kingdom" if c in TRANSFER else (COND.get(c, "") and f"{COND[c]} data")
    elif u["instrument"] == "ECC-2":
        u["addressee"] = "entity in ECC-2 scope"; u["condition"] = "uses cloud or hosting" if c == "4-2" else ""
    else:
        u["addressee"] = "SAMA Member Organization"; u["condition"] = "banks only (non-bank exclusion, §1.4)" if c in NONBANK_EXCL else ""

def pdpl(role, transfer=False, credit=False, health=False):
    s = set()
    for u in units:
        if u["instrument"] != "PDPL": continue
        c = u["code"]
        if role == "processor" and c not in BOTH: continue
        if c in TRANSFER and not transfer: continue
        if c == "Art24" and not credit: continue
        if c == "Art23" and not health: continue
        s.add(u["unit_id"])
    return s
ids = lambda inst, codes=None: {u["unit_id"] for u in units if u["instrument"] == inst and (codes is None or u["code"] in codes)}

PROFILES = OrderedDict([
 ("Security equipment or solution supplier to a SAMA-regulated bank (processor, no transfer)",
  dict(direct=pdpl("processor"), flow=ids("ECC-2", {"4-1"}) | ids("SAMA CSF", {"3.4.1"}), undet=set())),
 ("Foreign cloud provider hosting bank and government workloads (processor, data abroad)",
  dict(direct=pdpl("processor", transfer=True), flow=ids("ECC-2", {"4-1", "4-2"}) | ids("SAMA CSF", {"3.4.1", "3.4.3"}),
       undet=ids("ECC-2") - ids("ECC-2", {"4-1", "4-2"}))),
 ("Payment service provider (controller, credit data, no transfer)",
  dict(direct=pdpl("controller", credit=True), flow=set(), undet=ids("ECC-2") | ids("SAMA CSF"))),
 ("Foreign AI service processing personal data of Saudi residents (controller, data abroad)",
  dict(direct=pdpl("controller", transfer=True), flow=ids("ECC-2", {"4-1"}) | ids("SAMA CSF", {"3.4.1"}), undet=set())),
 ("Bank that also owns or operates CNI (controller, credit data, data abroad, cloud user)",
  dict(direct=ids("ECC-2") | ids("SAMA CSF") | pdpl("controller", transfer=True, credit=True), flow=set(), undet=set())),
])
byid = {u["unit_id"]: u for u in units}
rows = []
for name, p in PROFILES.items():
    app = p["direct"] | p["flow"]
    gap = [byid[i] for i in app if byid[i]["severity"] in (NEW, STR)]
    actions = {u["cluster"] for u in gap}
    rows.append(dict(profile=name, direct=len(p["direct"]), flow=len(p["flow"]), undetermined=len(p["undet"]),
        new=sum(u["severity"] == NEW for u in gap), stricter=sum(u["severity"] == STR for u in gap),
        actions=len(actions), merged=len(gap) - len(actions)))
for r in rows: print(r)

fields = list(units[0].keys())
with open(out / "units_with_applicability.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields); w.writeheader(); w.writerows(units)
with open(out / "profile_counts.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
# convergent clusters actually merged in the bank+CNI profile
bank = [byid[i] for i in PROFILES[list(PROFILES)[-1]]["direct"] if byid[i]["severity"] in (NEW, STR)]
cl = Counter(u["cluster"] for u in bank)
print("merged clusters (bank+CNI):", {k: v for k, v in cl.items() if v > 1})
