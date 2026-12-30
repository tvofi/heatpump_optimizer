"""worse_tank.py A B: houses with a hot-water tank of their own (solves.py MODE=hot): who misses more hot water in B than in A by over 0.05 K, by kind."""
import collections, sys, io, contextlib, os
sys.argv = [sys.argv[0], sys.argv[1], sys.argv[2]]
with contextlib.redirect_stdout(io.StringIO()): exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hot_table.py")).read())
w = [i for i in ok if ", tank," in a[i]["house"] or sys.argv[1] != "v1135"]; f = lambda k, r: sum(r[i][k] for i in w)
print(f"{sys.argv[1]} > {sys.argv[2]}, {len(w)} houses: less {sum(b[i]['miss'] < a[i]['miss']-.05 for i in w)}, more {sum(b[i]['miss'] > a[i]['miss']+.05 for i in w)}, miss {f('miss', a):.1f} > {f('miss', b):.1f}, obj {f('obj', a):.1f} > {f('obj', b):.1f}, cost {f('cost', a):.1f} > {f('cost', b):.1f}, cold {f('cold', a):.2f} > {f('cold', b):.2f}, cpu {f('cpu', a):.0f} > {f('cpu', b):.0f}")
for i in w:
    x, y = a[i], b[i]
    if y["miss"] > x["miss"]+.05: print("  more miss", i, x["house"], " ".join(f"{k} {x[k]:.2f}>{y[k]:.2f}" for k in ("miss", "obj", "cost", "kwh")))
    elif y["miss"] >= x["miss"]-.05 and y["obj"] > x["obj"]+.02*abs(x["obj"])+.05: print("  dearer, no less missed", i, x["house"], " ".join(f"{k} {x[k]:.2f}>{y[k]:.2f}" for k in ("miss", "obj", "cost", "kwh", "cold", "room")))
