"""S5, house with everything steered; S7 with an early cut-off and with a person's push on the relay itself."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent))
import r2; from r2 import *
for ff in (5, 20):
    for renew in (0, 1): print("S5 mixed refused", ff, "lend at renewal", renew, R.go(refused("mixed", 120, ff, 0, renew)), flush=True)
async def push(n=120):
    w = await World(house("switch only", **{OPT: n, "optimization_interval": 120}), timer=n, proof=n, cycle=120, plan="s" + "-" * 11).up()
    await w.run(90); w.order(True, timed=False); await w.show()      # on, no user in the context: the relay's own button
    await w.run(60); return [(m, s) for m, k, s, _ in w.calls if k == SW and m >= 60], [t[0] for t in w.trace[90:150]].count(True)
print("button, prototype", R.go(push()))
with owed(): print("button, owed off ", R.go(push()))
