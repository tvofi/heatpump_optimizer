"""D0.M1: does the priced hot-water shortfall make `_lowest_arm` ship a dearer arm for a trivial tank gain?

METRIC  regret = shipped arm's objective_value minus the lowest objective_value among the arms `_lowest_arm` ranked,
        with the difference in summed shortfall (K) that bought it; cells with a shipped shortfall in raw_dp/.
RUN     PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/arm_rank.py [HORIZON, default 24h] [SHARD i/m]
PERTURB `--unpriced` ranks by objective_value alone: every regret must go to zero.
SHA 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4 vCPU Linux container. No timing is claimed.
"""
import sys
sys.path.insert(0, "dev/audit/rounds/round13/D0/s1")
from cells import build, om  # noqa: E402  (pins threads before numpy)
import glob, json  # noqa: E402,E401
from unittest import mock  # noqa: E402
import numpy as np  # noqa: E402

args = [a for a in sys.argv[1:] if a != "--unpriced"]
unpriced = "--unpriced" in sys.argv
hz = args[0] if args else "24h"
i, m = map(int, (args[1] if len(args) > 1 else "0/1").split("/"))
cells = sorted(r["cell"] for f in glob.glob("dev/audit/rounds/round13/D0/s1/raw_dp/*.jsonl") for r in map(json.loads, open(f)) if r.get("gaps", 0) > 0 and r["cell"].endswith(hz))[i::m]
real = om._better_objective
n = worse = 0
for c in cells:
    arms = []

    def seen(a, b):
        for p in (a, b):
            if hasattr(p, "space") and not any(p is q for q in arms):
                arms.append(p)
        if unpriced:
            return b if b.objective_value < a.objective_value - 1e-9 else a
        return real(a, b)
    with mock.patch.object(om, "_better_objective", seen):
        opt, inp = build(c)
        r = opt.optimize(inputs=inp)
    if len(arms) < 2:
        continue
    n += 1
    ship = min(arms, key=lambda p: abs(p.objective_value - r.objective_value) + abs(p.dhw_breach_cost - r._ranked_dhw_breach_cost))
    low = min(arms, key=lambda p: p.objective_value)
    g = ship.objective_value - low.objective_value
    if g > 0.01:
        worse += 1
        print(json.dumps(dict(cell=c, regret=round(g, 3), shipped=round(ship.objective_value, 2), breach=[round(ship.dhw_breach_cost, 1), round(low.dhw_breach_cost, 1)], cost=round(r.predicted_cost, 2),
                              kwh=[round(float(np.sum(ship.space) * .25), 2), round(float(np.sum(low.space) * .25), 2)])), flush=True)
print(f"RESULT cells_with_two_arms={n} of {len(cells)}\nRESULT shipped_dearer_arm={worse}")
import os, time  # noqa: E402,E401
from cells import swapins  # noqa: E402
print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={swapins()}")
