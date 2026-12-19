"""Per-leaf comparison of numbers, placeholders and backticked/quoted names between da.json and en.json."""
import json, re, sys, collections
m = json.load(open(sys.argv[1]))[:1628]
NUM = re.compile(r"(?<![\w.])-?\d+(?:[.,]\d+)?")
PH = re.compile(r"\{[^}]*\}")
BT = re.compile(r"`([^`]+)`")
def nums(s):
    s = PH.sub(" ", s)
    return collections.Counter(x.replace(",", ".") for x in NUM.findall(s))
leafs = {}
for x in m:
    leafs.setdefault(x["path"], x)
bad = 0
for p, x in leafs.items():
    d, e = x["da_leaf"], x["en_leaf"]
    issues = []
    if nums(d) != nums(e): issues.append(f"nums da={dict(nums(d))} en={dict(nums(e))}")
    if sorted(PH.findall(d)) != sorted(PH.findall(e)): issues.append(f"ph da={PH.findall(d)} en={PH.findall(e)}")
    if sorted(BT.findall(d)) != sorted(BT.findall(e)): issues.append(f"bt da={BT.findall(d)} en={BT.findall(e)}")
    if issues:
        bad += 1
        print("##", p); print("  DA:", d); print("  EN:", e); [print("  ", i) for i in issues]
print("RESULT leaves=%d mismatched=%d" % (len(leafs), bad))
