"""Zone groups: the group's room gets 1.5 to 3 times what its share says (other groups' valves shut), beside the intervals of 20 to 90 minutes on well placed
and bad thermometers. Same simulator and judge as houses2.py. COMMAND: groups.py groups | intervals"""
import sys
import numpy as np
import own, run5
M = dict()
if sys.argv[1] == "groups":
    K = {f"group gets {s} times its share": dict(M, share=s, a=(.1, .25)) for s in (1.5, 2., 2.5, 3.)}; cyc = (30.,)
else:
    K = {"well placed": dict(M), "well placed, light": dict(heavy=(0., .1), ua=(.7, 2.)), "bad +.1": dict(M, near=.1)}; cyc = (15., 20., 30., 31., 45., 60., 90.)
names, n, o = own.sim(K, 40, 21, seed=77); rng = np.random.default_rng(3)
for c in cyc:
    for i, k in enumerate(names):
        offs = [(float(rng.uniform(0, c)), float(rng.uniform(3 / 60, 15 / 60))) for _ in range(n)]
        got = {ceil: [run5.judge((o["read"][:, i * n + h], o["sun"], o["kw"][:, i * n + h], None, 1., ceil, off, late, c)) for h, (off, late) in enumerate(offs)] for ceil in (.14, .21)}
        print(f"{c:.0f} min | {k:34s} warned at .14: {sum(bool(x[0]) for x in got[.14]):2d}, at .21: {sum(bool(x[0]) for x in got[.21]):2d} | judged {sum(x[1] is not None for x in got[.14])}", flush=True)
