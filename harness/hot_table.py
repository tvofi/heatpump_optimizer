"""hot_table.py A B [DIR_A]: random houses of solves.py MODE=hot in two trees: which plans moved, and how. Trees named as in out/parts."""
import json, glob, os, sys
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../out/parts"); SP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../speed/out/parts")
def rd(t):
    r = {}
    for d in (P, SP):
        for f in glob.glob(f"{d}/hot_{t}.*"):
            if not f.endswith("err"):
                for x in open(f):
                    if x[:1] == "{": y = json.loads(x); r.setdefault(y["i"], y)
    return r
a, b = rd(sys.argv[1]), rd(sys.argv[2]); ok = [i for i in sorted(a) if i in b and "err" not in a[i] and "err" not in b[i]]; mv = [i for i in ok if a[i]["dig"] != b[i]["dig"]]
print(f"{sys.argv[1]} > {sys.argv[2]}: houses {len(ok)}, moved {len(mv)}, errors {[i for i in a if 'err' in a[i]]} {[i for i in b if 'err' in b[i]]}")
for k in ("miss", "breach", "obj", "cost", "cold", "kwh", "steps", "cpu", "runs"): print(f"  {k:7s} {sum(a[i][k] for i in ok):14.2f} > {sum(b[i][k] for i in ok):14.2f}")
print("  slower by more than a tenth (cpu, and simulated steps up):", [(i, a[i]["cpu"], b[i]["cpu"], round(b[i]["steps"]/max(a[i]["steps"],1), 2)) for i in ok if b[i]["cpu"] > 1.1*a[i]["cpu"]+.1 and b[i]["steps"] > 1.1*a[i]["steps"]])
for i in mv:
    x, y = a[i], b[i]
    if y["miss"] > x["miss"]+.05 or y["cold"] > x["cold"]+.05 or y["obj"]+y["breach"] > x["obj"]+x["breach"]+.005*abs(x["obj"]): print("  worse", i, x["house"], " ".join(f"{k} {x[k]:.2f}>{y[k]:.2f}" for k in ("miss", "breach", "obj", "cost", "cold", "kwh")))
