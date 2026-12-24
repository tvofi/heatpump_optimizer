"""D17 k2 C: max_temperature is documented as priced like the minimum and as firm at any real price.

Metric: ceiling_over = max over the published plan's room trajectory of
  (room temperature - configured max_temperature), K, clipped at 0; keyed on
  the plan the coordinator publishes (_optimization_result.room_temp_trajectory).
Oracle (written before reading the implementation): strings.json
  config.step.temperature.data_description.max_temperature: "Priced the same
  way as the minimum, and just as firm at any real price." -> the plan never
  books a room temperature above max_temperature when prices are real.
State: one-zone radiator house entered on the thermal (expert) step with the
  questionnaire's radiator figures, max_temperature 21.5, prices 1.0 with
  seven negative hours a day (-0.5 / -2 / -5), comfort_weight 1 and 5.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/c_ceiling_pricing.py [--symmetric]
  --symmetric patches HeatPumpOptimizer._comfort_terms_batch in memory so the
  overshoot is priced exactly like the undershoot (10*w*o^2 + w*L1*o instead of
  5*w*o^2): the number must fall.
Expected at baseline: ceiling_over_neg2_cw1 ~0.3 K (>0.05); null control
  (no negative hours) 0.000. With --symmetric: ceiling_over_neg2_cw1 smaller.
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_rig as rig  # noqa: E402
import numpy as np  # noqa: E402
from unittest import mock  # noqa: E402
from heatpump_optimizer import optimizer as omod  # noqa: E402
from heatpump_optimizer.batchmath import row_sums  # noqa: E402

t0p, t0t = time.process_time(), time.thread_time()
SYMMETRIC = "--symmetric" in sys.argv
_orig = omod.HeatPumpOptimizer._comfort_terms_batch


def _symmetric(self, room_temps, upper_temps, lower_temps, comfort_targets,
               temp_min_bounds, temp_max_bounds, comfort_band):
    penalty, pull = _orig(self, room_temps, upper_temps, lower_temps, comfort_targets,
                          temp_min_bounds, temp_max_bounds, comfort_band)
    if self.model.params.two_zone_enabled:
        return penalty, pull
    w = self.config.comfort_weight
    over = np.maximum(0, room_temps[:, 1:] - temp_max_bounds)
    return penalty + w * (row_sums(over ** 2) * 5.0 + row_sums(over) * omod._COMFORT_FLOOR_L1), pull


# The radiator one-zone figures the questionnaire itself derives.
d0, o0 = asyncio.run(rig.walk(path="describe", quest={"lower_floor_emitter": "radiators"}))
RAD = {k: o0[k] for k in ("house_thermal_mass", "house_heat_loss_coefficient",
                          "slab_thermal_mass", "slab_heat_transfer")}

cells = []
patch = mock.patch.object(omod.HeatPumpOptimizer, "_comfort_terms_batch", _symmetric) if SYMMETRIC else None
if patch:
    patch.start()
try:
    for kind, neg, tag in (("flat", 0.0, "null_flat"), ("neg", -0.5, "neg0.5"),
                           ("neg", -2.0, "neg2"), ("neg", -5.0, "neg5")):
        for cw in (1.0, 5.0):
            data, options = asyncio.run(rig.walk(
                path="thermal", temp={"max_temperature": 21.5},
                thermal={**RAD, "comfort_weight": cw}))
            assert options["max_temperature"] == 21.5 and options["comfort_weight"] == cw
            _h, _e, c = rig.build(data, options, price_kind=kind, neg=neg)
            reason, res, T, P, hrs, pr = rig.solve(c)
            over = max(0.0, float(T.max()) - c._ctx._opt_config.max_temp)
            print(f"RESULT ceiling_over_{tag}_cw{int(cw)}={over:.3f} K")
            if tag != "null_flat":
                cells.append(over)
finally:
    if patch:
        patch.stop()
print(f"RESULT ceiling_over_cells_breaching={sum(1 for x in cells if x > 0.05)}/{len(cells)} count")
print(f"RESULT ceiling_over_range={min(cells):.3f}..{max(cells):.3f} K")
print(f"RESULT ceiling_over_max_drop_best={sorted(cells)[-2]:.3f} K")
print(f"RESULT symmetric_patch={int(SYMMETRIC)}")
rig.footer(t0p, t0t)
