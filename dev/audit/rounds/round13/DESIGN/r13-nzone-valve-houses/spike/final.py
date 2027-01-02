import re, os
import numpy as np
D, OFF = {}, {}
def rd(n, tag):
    if not os.path.exists(n): return
    for l in open(n):
        m = re.match(r"(.+) w(\d+) ([A-Z]) (\w+) +J +([\d.]+) under +([\d.]+) coldest ([-+.\d]+) below ([\d.]+)", l)
        if m: D.setdefault((tag, m[1], m[3] + " " + m[4]), {})[int(m[2])] = tuple(float(m[i]) for i in (5, 6, 7, 8))
        m = re.match(r"(.+) w(\d+) learned scaled +([\d. ]+) sd.*offset (\S+)", l)
        if m: OFF[tag, m[1], int(m[2])] = (m[4], m[3].split())
for n in ("final-a", "final-b", "null-colder", "first-plan-sun"): rd(f"out/{n}.txt", "f")
rd("out/seven-days.txt", "7"); rd("out/probe-m2-a.txt", "lo"); rd("out/probe-m2-b.txt", "lo"); rd("out/probe-p2.txt", "hi")
cells = ("small-open", "sun", "small-wanted", "equal", "one-at-17")
def line(tag, c, a="W scaled", b="P main", gate=True):
    x, p = D.get((tag, c, a), {}), D.get((tag, c, b), {}); ws = sorted(set(x) & set(p))
    if not ws: return None
    shut = [w for w in ws if OFF.get((tag, c, w), ("0",))[0] in ("None",)]
    d = np.array([[0.0] * 4 if gate and w in shut else [x[w][i] - p[w][i] for i in range(4)] for w in ws])
    return ws, shut, d, np.array([p[w] for w in ws])
for c in cells:
    for g in (True, False):
        r = line("f", c, gate=g)
        if r is None: continue
        ws, shut, d, p = r; n = D.get(("f", c, "N main"), {}); o = D.get(("f", c, "O main"), {})
        P = D[("f", c, "P main")]; fl = [max([abs(q[w][0] - P[w][0]) for q in (n, o) if w in q] or [0]) for w in ws]
        fb = [max([abs(q[w][3] - P[w][3]) for q in (n, o) if w in q] or [0]) for w in ws]
        worse = [(w, round(d[i, 0], 2), round(fl[i], 2)) for i, w in enumerate(ws) if d[i, 0] > fl[i]]
        longer = [(w, round(d[i, 3], 3), round(fb[i], 3), round(p[i, 3], 2)) for i, w in enumerate(ws) if d[i, 3] > fb[i]]
        print(f"{c:13s}{'gate ' if g else 'law  '}{len(ws)}w today {p[:, 0].mean():8.2f} rise {d[:, 0].mean():+7.2f} ({d[:, 0].std(ddof=1) / len(ws) ** .5:.2f}) max {d[:, 0].max():+.2f} shut {shut} above floor {worse} | under min {p[:, 3].mean():.2f} {d[:, 3].mean():+.3f} longer {longer} | Kh under {d[:, 1].mean():+.2f} | coldest {d[:, 2].min():+.3f}", flush=True)
        if g: print("      by weather", " ".join(f"{v:+.1f}" for v in d[:, 0]), "| floor", " ".join(f"{v:.2f}" for v in fl), "| N", " ".join(f"{n[w][0] - P[w][0]:+.2f}" for w in ws if w in n), "| O", " ".join(f"{o[w][0] - P[w][0]:+.2f}" for w in ws if w in o))
for t, name in (("7", "seven days"), ("lo", "sensor 2 K low"), ("hi", "sensor 2 K high")):
    for c in cells:
        for g in (True, False):
            r = line(t, c, gate=g)
            if r and (g or r[1]): print(f"{name:16s}{c:13s}{'gate' if g else 'law '} weathers {r[0]} shut {r[1]} rise {' '.join('%+.1f' % v for v in r[2][:, 0])} under min {' '.join('%+.2f' % v for v in r[2][:, 3])} learned {[OFF[t, c, w][1] for w in r[0] if (t, c, w) in OFF]}")
for a, b in (("F scaled", "P main"), ("F scaled", "P scaled"), ("P scaled", "P main"), ("W scaled", "P scaled"), ("W scaled", "F scaled")):
    r = line("f", "sun", a, b, gate=False)
    if r: print(f"sun {a} minus {b}: {len(r[0])} weathers {r[2][:, 0].mean():+.2f} ({r[2][:, 0].std(ddof=1) / len(r[0]) ** .5 if len(r[0]) > 1 else float('nan'):.2f})", " ".join("%+.1f" % v for v in r[2][:, 0]))
k = [v for (t, c, w), v in OFF.items() if t in ("f",)]
op = [float(x) for v in k if v[0] not in ("None",) for x in v[1]]; sh = [float(x) for v in k if v[0] in ("None",) for x in v[1]]
print(f"learned over true, offset found: {len(op) // 4} runs {min(op):.2f} to {max(op):.2f}; none found: {len(sh) // 4} runs", f"{min(sh):.2f} to {max(sh):.2f}" if sh else "")
