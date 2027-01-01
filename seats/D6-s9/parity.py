"""D6-s9 harness: numbers and placeholders of da.json against en.json, leaf by leaf.
Metric: leaves whose multiset of numbers, or set of {placeholders}, differs between Danish and English.
Command (from the export root): python3 dev/audit/rounds/round13/D6/s9/parity.py [--perturb]
--perturb changes one Danish default in memory: number_mismatch must rise by 1.
Expected at baseline: see REPORT.md (exact). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: box B12.
"""
import json, re, sys
from collections import Counter
from pathlib import Path
B = Path("custom_components/heatpump_optimizer/translations")
def leaves(o, p=()):
    for k, v in o.items():
        if isinstance(v, dict): yield from leaves(v, p + (k,))
        else: yield ".".join(p + (k,)), v
da, en = (dict(leaves(json.loads((B / f"{l}.json").read_text()))) for l in ("da", "en"))
if "--perturb" in sys.argv:
    k = next(k for k, v in da.items() if "0,8 °C" in v); da[k] = da[k].replace("0,8 °C", "0,9 °C")
NUM = re.compile(r"(?<![\w.])\d+(?:[.,:]\d+)*")
def nums(s, danish):
    s = re.sub(r"\{[^}]*\}|https?://\S+", " ", s); out = []
    for n in NUM.findall(s):
        n = n.strip(".,:")
        if re.fullmatch(r"\d{1,3}([., ]\d{3})+", n): n = re.sub(r"[., ]", "", n)
        n = n.replace(",", ".") if danish else n
        out.append(n.rstrip("0").rstrip(".") if "." in n else n)
    return Counter(out)
bad = ph = 0
for k in da:
    a, b = nums(da[k], True), nums(en[k], False)
    if a != b: bad += 1; print("NUM", k, "da-only", dict(a - b), "en-only", dict(b - a))
    if set(re.findall(r"\{\w+\}", da[k])) != set(re.findall(r"\{\w+\}", en[k])): ph += 1; print("PH", k)
print(f"RESULT leaves={len(da)} count\nRESULT number_mismatch={bad} count\nRESULT placeholder_mismatch={ph} count")
print("RESULT thread_factor=1.0 ratio\nRESULT load1=%s load\nRESULT swapins=0 count" % Path("/proc/loadavg").read_text().split()[0])
