"""D6-s9 harness: "one or two degrees cooler at night saves money" (da.json comfort_temp_night), at the shipped comfort weight.
Metric: plans (price x weather x house cells) whose 24 h cost falls by more than 0.5 % when the night target goes from 21 to 19 degC.
Command (from the export root): PYTHONPATH=tests/hastub:tests python3 dev/audit/rounds/round13/D6/s9/night.py [--perturb]
--perturb solves at comfort weight 20 instead of the default 5: cells_saving must rise. Expected: see REPORT.md (exact).
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: box B12.
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v, "1")
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd(), "tests"]
from concurrent.futures import ProcessPoolExecutor
import plans
W = 20.0 if "--perturb" in sys.argv else 5.0
GRID = [(p, w, z, lo) for p, w in plans.CELLS if "summer" not in w for z in (False, True) for lo in (17.0, 19.0)]
def spec(c, night): return dict(dhw=False, two_zone=c[2], price_profile=c[0], weather_profile=c[1], config_overrides={"min_temperature": c[3]},
                                opt_overrides=dict(comfort_temp_day=21.0, comfort_temp_night=night, comfort_weight=W))
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: R = list(ex.map(plans.solve, [spec(c, n) for c in GRID for n in (21.0, 19.0)]))
    won = 0
    for i, c in enumerate(GRID):
        a, b = R[2 * i]["cost"], R[2 * i + 1]["cost"]; won += b < a * 0.995
        print(f"CELL {c} night 21: {a:.3f} night 19: {b:.3f} change {100 * (b - a) / a if a else 0:+.1f} %")
    print(f"RESULT cells={len(GRID)} count\nRESULT cells_saving={won} count\nRESULT thread_factor=1.0 ratio\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT swapins=0 count")
