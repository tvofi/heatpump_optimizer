"""Groups regret_oracle.py's plain-plant lines and oracle.py's rows by price and horizon (no measurement of its own).
Command: python3 dev/audit/rounds/round13/D0/s3/oracle_sum.py"""
import json, os, re
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
R = []
for l in open(os.path.join(H, "regret_oracle_plain.txt")):
    m = re.search(r"^(\S+)\tC_real=(\S+)\tC_model=(\S+)\tC_same=(\S+) \((\S+) of.*model_gap=(\S+)", l)
    if m: R.append(("plain", m[1], float(m[2]), float(m[4]), m[5], float(m[6])))
p = os.path.join(H, "oracle.jsonl")
if os.path.exists(p):
    for r in map(json.loads, open(p)):
        if "error" in r: print("ERROR", r["cell"], r["error"]); continue
        R.append((r["cell"].split("/")[4], r["cell"], r["C_real"], r["C_same"], r["winner"], None))
def line(k, v):
    g = sorted(x[2] - x[3] for x in v); c = sum(abs(x[2]) for x in v)
    print(f"{k:42s} n={len(v)} C_real={sum(x[2] for x in v):.1f} regret={sum(g):.3f} ({100*sum(g)/max(1e-9,c):.2f}%) drop1={sum(g[:-1]):.3f} max={g[-1]:.3f} n>1%={sum(x[2]-x[3] > .01*max(1,abs(x[2])) for x in v)} max_model_gap={max((x[5] for x in v if x[5] is not None), default=float('nan')):.4f}")
for f, lab in ((lambda x: x[0], "plant"), (lambda x: x[1].split("/")[0], "price"), (lambda x: x[1].split("/")[1], "weather"), (lambda x: x[1].split("/")[5], "horizon")):
    for k in sorted({f(x) for x in R}): line(f"{lab} {k}", [x for x in R if f(x) == k])
for x in sorted(R, key=lambda x: x[3] - x[2])[:12]: print(f"{x[1]:60s} C_real={x[2]:.3f} C_same={x[3]:.3f} regret={x[2]-x[3]:.3f} {x[4]}")
