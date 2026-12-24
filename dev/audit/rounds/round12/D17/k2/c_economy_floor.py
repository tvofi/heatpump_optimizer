"""D17 k2 C: in Economy (or window relax) the plan takes the house below the documented 15 C floor at night.

Metric: econ_night_min = lowest planned room temperature over the night steps
  (outside day_start_hour..day_end_hour) of the published plan, C; and
  steps_below_15 = count of plan steps (all hours) below 15.0 C - 0.01.
  Keyed on _optimization_result.room_temp_trajectory and on the floor the solve
  itself uses (OptimizationConfig.get_temp_bounds on the _solve_hubs copy).
Oracle (written before reading the implementation): strings.json
  config.step.temperature.data_description.min_temperature "...at night the
  limit is 0.5 K lower. The Economy optimization mode lowers it by a further
  1.5 K, and a detected open window by 1 K ..., never below 15 C." -> with
  Economy on, no plan step books the house below 15 C.
State: questionnaire entry (radiators, pre-1960 so the floor binds), min/
  comfort/target 16 C, prices 30 except two cheap noon hours, coordinator mode
  economy; null control: mode auto (floor 16, night 15.5, never under 15).
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/c_economy_floor.py [--clamp-night]
  --clamp-night wraps OptimizationConfig.get_temp_bounds in memory so a floor the
  solve copy widened below the configured one is held at ECONOMY_ABSOLUTE_FLOOR
  after the night offset too: econ_night_min must rise to >= 14.99 and
  steps_below_15 fall (measured 32->1 at cw5, 39->5 at cw1; the residue is
  daytime soft-penalty dips of <0.15 K, not the night offset).
Expected at baseline: econ_solve_night_bound=14.5, econ_night_min ~14.5,
  steps_below_15 > 0; auto null control steps_below_15 = 0.
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from datetime import timedelta  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_rig as rig  # noqa: E402
from unittest import mock  # noqa: E402
from heatpump_optimizer import const, optimizer as omod  # noqa: E402

t0p, t0t = time.process_time(), time.thread_time()
CLAMP = "--clamp-night" in sys.argv
CONFIGURED_MIN = 16.0
_orig = omod.OptimizationConfig.get_temp_bounds


def _clamped(self, hour, when=None):
    lo, hi = _orig(self, hour, when)
    if self.min_temp < CONFIGURED_MIN:  # this solve copy's floor was widened
        lo = max(lo, const.ECONOMY_ABSOLUTE_FLOOR)
    return lo, hi


def cell(mode, cw):
    temp = {"min_temperature": CONFIGURED_MIN, "comfort_temp_night": 16.0,
            "comfort_temp_day": 16.0, "target_temperature": 16.0}
    data, options = asyncio.run(rig.walk(
        path="describe", quest={"lower_floor_emitter": "radiators", "building_era": "pre_1960"}, temp=temp))
    options["comfort_weight"] = cw
    _h, _e, c = rig.build(data, options, indoor="16.0", price_kind="flat")
    c._prices = [{"total": 30.0 if (rig.NOW + timedelta(hours=k - 2)).hour not in (12, 13) else 0.5,
                  "starts_at": (rig.NOW + timedelta(hours=k - 2)).isoformat(), "level": "NORMAL"}
                 for k in range(50)]
    c._mode = mode
    cfg, _p, _s = c._solve_hubs(96, banded=True)
    _r, res, T, P, hrs, pr = rig.solve(c)
    night = (hrs < cfg.day_start_hour) | (hrs >= cfg.day_end_hour)
    return cfg.get_temp_bounds(2.0)[0], float(T[night].min()), int((T < 15.0 - 0.01).sum())


patch = mock.patch.object(omod.OptimizationConfig, "get_temp_bounds", _clamped) if CLAMP else None
if patch:
    patch.start()
try:
    for mode in (const.MODE_ECONOMY, const.MODE_AUTO):
        tag = "econ" if mode == const.MODE_ECONOMY else "null_auto"
        for cw in (5.0, 1.0):
            bound, nmin, below = cell(mode, cw)
            print(f"RESULT {tag}_solve_night_bound_cw{int(cw)}={bound:.2f} C")
            print(f"RESULT {tag}_night_min_cw{int(cw)}={nmin:.3f} C")
            print(f"RESULT {tag}_steps_below_15_cw{int(cw)}={below} count")
finally:
    if patch:
        patch.stop()
print(f"RESULT clamp_night_patch={int(CLAMP)}")
rig.footer(t0p, t0t)
