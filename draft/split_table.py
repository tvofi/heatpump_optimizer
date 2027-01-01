"""Folds split_plans.py's ROW lines: per arm the worst gap, each part's range as a share of the thermostat's cost; then one line a house."""
import sys
rows = [l.rstrip("\n").split("\t") for f in sys.argv[1:] for l in open(f) if l.startswith("ROW")]
names = ("hours", "energy", "cooler", "stored", "fuel")
for arm in ("plan", "flat", "thermostat"):
    r = [x for x in rows if x[2] == arm]
    print(f"{arm}: {len(r)} houses, worst gap {max(float(x[10]) for x in r):.4f}, largest part {max(abs(float(v)) for x in r for v in x[5:10]):.2f}")
    for i, n in enumerate(names):
        s = sorted(100 * float(x[5 + i]) / float(x[3]) for x in r if float(x[3]) > 1)
        print(f"   {n:7s} % of the thermostat's cost: min {s[0]:.0f} median {s[len(s)//2]:.0f} max {s[-1]:.0f}")
print("house arm thermostat saved hours energy cooler stored fuel")
for x in sorted(rows, key=lambda x: (x[2] != "plan", x[1])):
    if x[2] != "thermostat":
        print(*x[1:10])
