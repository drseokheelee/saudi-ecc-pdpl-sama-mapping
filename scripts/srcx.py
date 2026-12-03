"""Extract primary-text passages (ECC-2, PDPL, Implementing Regulation, Transfer Regulation v2.0, SAMA CSF) from pdftotext output."""
import re
import os
D = os.environ.get("SRC_DIR", "src/")  # folder holding pdftotext extracts of the primary texts (not distributed)
ecc = open(D + "ecc2_controls.txt").read().splitlines()
pdpl = open(D + "pdpl_c.txt").read().splitlines()
ir_all = open(D + "ir.txt").read().splitlines()
ir = ir_all[:822]  # Implementing Regulation only (2023 Transfer Regulation follows)
tr = open(D + "transfer.txt").read().splitlines()
csf = [l for l in open(D + "csf.txt").read().splitlines() if l.strip()]
clean = lambda s: re.sub(r"\s+", " ", s).strip()

def ecc_block(sd):
    if sd == "3-1":
        a = next(i for i, x in enumerate(ecc) if x.strip().startswith("3 Cybersecurity Resilience"))
        b = next(i for i, x in enumerate(ecc) if x.strip().startswith("4 Third-Party"))
        return clean(" ".join(ecc[a + 1:b]))
    pat = re.compile(r"^\s*(\d)[-.](\d{1,2})\s+[A-Z]")
    out, start = [], None
    for i, l in enumerate(ecc):
        m = pat.match(l)
        if m:
            if start is not None:
                break
            if f"{m.group(1)}-{m.group(2)}" == sd:
                start = i
        if start is not None:
            out.append(l)
    return clean(" ".join(out)).split(" 3 Cybersecurity Resilience")[0].split(" 4 Third-Party and Cloud")[0].split(" 22 Cybersecurity Defense")[0].split(" 2 Cybersecurity Defense")[0]

def pdpl_arts(nums):
    out, on = [], False
    for l in pdpl:
        m = re.match(r"^Article (\d+)\s*$", l.strip())
        if m:
            on = int(m.group(1)) in nums
        if on:
            out.append(l)
    return clean(" ".join(out))

def _arts(lines, nums, label):
    out, on = [], False
    for l in lines:
        m = re.match(r"^\s*Article (\d+):", l)
        if m:
            on = int(m.group(1)) in nums
        if on and "Page" not in l and "Document Classification" not in l:
            out.append(l)
    return f"[{label}] " + clean(" ".join(out)) if out else ""

ir_arts = lambda nums: _arts(ir, nums, "Implementing Regulation")
tr_arts = lambda nums: _arts(tr, nums, "Transfer Regulation v2.0")

def csf_block(sd):
    out, on = [], False
    for l in csf:
        s = l.strip()
        if re.match(r"^\d\.\d\.\d+ [A-Z]", s):
            on = s.startswith(sd + " ")
        if on and not s.startswith("Version 1.0"):
            out.append(s)
    t = clean(" ".join(out))
    for stop in (" Appendix A", " Appendix", " Appendices"):
        if stop in t:
            t = t.split(stop)[0]
    return t

def extract(unit):
    """Return the Saudi text for a unit label from units.csv."""
    m = re.match(r"^(\d-\d{1,2}) ", unit)
    if m:
        return ecc_block(m.group(1))
    m = re.match(r"^(\d\.\d\.\d+) ", unit)
    if m:
        return csf_block(m.group(1))
    if unit.startswith("IR Art. 4(5)(c)"):
        return " ".join([ir_arts({4}), ir_arts({11}), ir_arts({25})])
    m = re.match(r"^Art\. (\d+)(?:–(\d+))?", unit)
    if m:
        a = int(m.group(1)); b = int(m.group(2) or a)
        text = pdpl_arts(set(range(a, b + 1)))
        extra = {8: ir_arts({17}), 17: ir_arts({22}), 22: ir_arts({25}), 28: ir_arts({31}), 30: ir_arts({32, 34}),
                 31: ir_arts({33}), 19: ir_arts({23}), 20: ir_arts({24}), 21: ir_arts({3}), 23: ir_arts({26}),
                 24: ir_arts({11, 27}), 29: tr_arts({3, 4, 7})}
        return " ".join(x for x in [text, extra.get(a, "")] if x)
    raise ValueError(unit)
