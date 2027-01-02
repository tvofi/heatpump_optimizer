"""Six cells of this seat's own, two with a tank and two zones, none of these houses in the designer's 20. cells.py LABEL OUT; PYTHONPATH picks the tree."""
import json, os, sys
for n in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(n, "1")
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
SRC = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lived.py")).read().split("def main():")[0]
OLD = 'comfort_temp_day=a["day_temp"] + 0.01 * nudge * a["by_target"], **more))'
assert SRC.count(OLD) == 1
SRC = SRC.replace(OLD, 'comfort_temp_day=a["day_temp"], **more))\n    opt.config = AWAY(opt) if a["away"] else opt.config')
def AWAY(opt):
    from heatpump_optimizer import away
    f, _ = away.solve_bands(opt.config, opt.model.params, away.AwayState(active=True, target_temperature=16.0), ())
    c = replace(opt.config, **f)
    assert c.comfort_temp_day < 21, c.comfort_temp_day
    return c
CELLS = [("2z 35 l dhw", "cold"), ("2z 500 l set valve dhw", "moderate"), ("2z 500 l valve dhw", "tariff"), ("2z direct slab", "cold"), ("1z 500 l dhw", "moderate"), ("3 groups dhw", "cold")]
TEMPS = [21.0, 22.0, 23.0, 19.5, 20.0, 20.99, 22.01, 22.99, 20.98, 22.02, 22.98]
def run(j):
    (h, d), t, aw = j
    ns = {"AWAY": AWAY, "__name__": "x"}; exec(compile(SRC, "lived", "exec"), ns)
    r = ns["one"]((h, d, 0, dict(step=15, every=30, hours=24, mode="plan", by_target=False, label=sys.argv[1], day_temp=t, away=aw)))
    r["away"] = aw; return r
if __name__ == "__main__":
    J = [(c, 21.0, True) for c in CELLS] + [(c, t, False) for t in TEMPS for c in CELLS]
    done = {((r["house"], r["day"]), r["day_temp"], r["away"]) for r in map(json.loads, open(sys.argv[2]))} if os.path.exists(sys.argv[2]) else set()
    J = [j for j in J if j not in done]
    with ProcessPoolExecutor(2) as ex, open(sys.argv[2], "a") as g:
        for r in ex.map(run, J): g.write(json.dumps(r) + "\n"); g.flush()
    print("finished", len(J), flush=True)
