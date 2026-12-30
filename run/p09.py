"""P09 before/after: per scenario, the shipped plan, breach cost booked and reported floor breach. argv: worktree."""
import sys, os, hashlib, json, multiprocessing as mp
wt = sys.argv[1]; os.chdir(wt)
sys.path[:0] = [wt + "/tests", wt + "/tests/hastub", wt + "/custom_components"]
def one(name):
    import golden, numpy as np
    from heatpump_optimizer import optimizer as om
    from unittest import mock
    kept = []
    real = om.HeatPumpOptimizer.optimize
    def cap(self, *a, **k):
        r = real(self, *a, **k); kept.append((self, r)); return r
    with mock.patch.object(om.HeatPumpOptimizer, "optimize", cap):
        try: golden.capture(name, golden.SCENARIOS[name])
        except SystemExit: pass
        except Exception as e: return name, "ERR " + repr(e)[:150]
    out = []
    for o, r in kept:
        h = hashlib.sha256(np.round(np.r_[np.asarray(r.power_schedule, float), np.asarray(r.dhw_power_schedule or [], float)], 9).tobytes()).hexdigest()[:10]
        out.append((h, round(float(r.objective_value), 6), round(float(r.dhw_breach_cost), 4), r.predictive_info.get("dhw_floor_breach_c"), r.predictive_info.get("dhw_floor_breach_causes"), r.status))
    return name, out
if __name__ == "__main__":
    import golden
    names = [n for n in golden.SCENARIOS]
    if len(sys.argv) > 2: names = names[:int(sys.argv[2])]
    with mp.get_context("spawn").Pool(2) as p:
        for n, o in p.imap(one, names): print(json.dumps([n, o], default=str), flush=True)
