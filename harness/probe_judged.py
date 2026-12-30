"""Plant one leaf at a time in valve_storage_low_target and count judge_drift's unclaimed drifts; other fixture as null."""
import sys, io, contextlib
sys.path[:0] = [sys.argv[1] + "/tests"]
import env_drift as e
base = {"prices": [0.1], "outdoor_temps": [1.0], "price_known": [True], "baseline_cost": 5.0, "predicted_cost": 4.0}
new = {"prices": [0.2], "outdoor_temps": [2.0], "price_known": [False], "baseline_cost": 6.0, "predicted_cost": 4.1}
for name in ("valve_storage_low_target", "away_setback"):
    for k in new:
        with contextlib.redirect_stdout(io.StringIO()):
            n = e.judge_drift({name: dict(base, **{k: new[k]})}, {name: base}, {}, e._may_drift(sys.argv[1]), "ref")[0]
        print(name, k, "FAILS" if n else "exempt")
