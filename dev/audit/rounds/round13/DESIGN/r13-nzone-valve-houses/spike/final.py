"""The proof's table, R13-NZONE-VALVE-HOUSES. Run beside out/: python3 final.py [scaled|steady|plain]
A row whose outlet was never seen open has its gate shut and keeps today's plan: rise 0. The floor is today's code, tank 0.05 K warmer (N) or colder (O)."""
import glob, re, sys
import numpy as np
CFG = (sys.argv[1:] or ["steady"])[0]; LAW = "W " + CFG
D, OFF = {}, {}


def rd(n, tag):
    for l in open(n):
        m = re.match(r"(.+) w(\d+) ([A-Z]) (\w+) +J +([\d.]+) under +([\d.]+) coldest ([-+.\d]+) below ([\d.]+)", l)
        if m:
            D.setdefault((tag, m[1], m[3] + " " + m[4]), {})[int(m[2])] = tuple(float(m[i]) for i in (5, 6, 7, 8))
        m = re.match(r"(.+) w(\d+) learned (scaled|steady|plain) +([\d. ]+) sd.*offset (\S+)", l)
        if m:
            OFF[tag, m[1], int(m[2]), m[3]] = (m[5], m[4].split())


for n in glob.glob("out/final-*.txt") + glob.glob("out/steady-*.txt") + glob.glob("out/plain-*.txt") + ["out/null-colder.txt", "out/first-plan-sun.txt"]:
    rd(n, "proof")
rd("out/seven-days.txt", "seven days"); rd("out/probe-m2-a.txt", "2 K low"); rd("out/probe-m2-b.txt", "2 K low"); rd("out/probe-p2.txt", "2 K high")
CELLS = ("small-open", "sun", "small-wanted", "equal", "one-at-17")


def rows(tag, c, a, b="P main", gate=True):
    x, p = D.get((tag, c, a), {}), D.get((tag, c, b), {}); ws = sorted(set(x) & set(p))
    shut = [w for w in ws if gate and OFF.get((tag, c, w, a.split()[1]), ("0",))[0] == "None"]
    return ws, shut, np.array([[0.0] * 4 if w in shut else [x[w][i] - p[w][i] for i in range(4)] for w in ws]), p


se = lambda v: v.std(ddof=1) / len(v) ** .5 if len(v) > 1 else float("nan")
bad = total = 0
for c in CELLS:
    ws, shut, d, p = rows("proof", c, LAW)
    if not ws:
        continue
    pair = [D.get(("proof", c, a), {}) for a in ("N main", "O main")]
    fl = [[max(abs(q[w][i] - p[w][i]) for q in pair if w in q) for w in ws] for i in (0, 3)]
    up = [f"w{w} {d[k, 0]:+.2f}" for k, w in enumerate(ws) if d[k, 0] > fl[0][k]]; lo = [f"w{w} {d[k, 3]:+.3f} of {p[w][3]:.1f}" for k, w in enumerate(ws) if d[k, 3] > fl[1][k]]
    bad += len(up); total += len(ws)
    print(f"{c:13s}{len(ws)} weathers today {np.mean([p[w][0] for w in ws]):8.2f} rise {d[:, 0].mean():+7.2f} ({se(d[:, 0]):.2f}) shut {shut} | above the floor {up} | longer under the minimum {lo} | coldest {d[:, 2].min():+.3f}")
    print("     by weather", " ".join(f"{v:+.1f}" for v in d[:, 0]), "| floor", " ".join(f"{v:.2f}" for v in fl[0]))
print(LAW, "weathers above the floor:", bad, "of", total)
for c in CELLS:
    a, b = D.get(("proof", c, "W steady"), {}), D.get(("proof", c, "W scaled"), {}); ws = sorted(set(a) & set(b))
    if ws:
        v = np.array([a[w][0] - b[w][0] for w in ws]); print(f"steady minus scaled {c:13s}{len(ws)} weathers {v.mean():+.2f} max {v.max():+.2f}")
for a, b in (("F scaled", "P main"), ("P scaled", "P main"), (LAW, "P scaled")):
    ws, _, d, _ = rows("proof", "sun", a, b, False)
    if ws:
        print(f"sun {a} minus {b}: {len(ws)} weathers {d[:, 0].mean():+.2f} ({se(d[:, 0]):.2f}) worse {(d[:, 0] > 0.2).sum()}")
k = [v for key, v in OFF.items() if key[0] == "proof" and key[3] == CFG]
for none in (False, True):
    v = [float(x) for o, xs in k if (o == "None") is none for x in xs]
    if v:
        print("learned over true,", "never seen open" if none else "offset found", len(v) // 4, "runs", min(v), "to", max(v))
