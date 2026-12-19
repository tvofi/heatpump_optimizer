"""D17 k2 C: the daytime comfort temperature is left hours before day_end_hour, at any comfort_weight.

Metric: evening_sag = mean over the plan steps in [day_end_hour-4 h, day_end_hour)
  of (configured comfort target for the step - planned room temperature), K;
  keyed on the published plan (_optimization_result.room_temp_trajectory) and
  OptimizationConfig.get_comfort_temp (the target the plan itself states).
Oracle (written before reading the implementation):
  strings.json config.step.temperature.data_description.day_end_hour "Hour of
  the evening when the night-time temperature takes over"; .comfort_temp_day
  "Preferred temperature during waking hours"; config.step.thermal
  .data_description.comfort_weight "... 20 or more behaves almost like an
  ordinary thermostat". -> at flat prices (no money motive) and comfort_weight
  20 the plan holds the daytime comfort temperature until day_end_hour (sag ~0).
State: entry from the real flow (questionnaire, defaults: day 21 / night 19.5,
  07-22), comfort_weight 5 and 20 (options value as the thermal step stores it),
  flat price 1.0, floor-heated slab and radiator houses.
Null control: comfort_temp_night = comfort_temp_day (no night setback) -> ~0.05.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/c_evening_sag.py [--one-sided]
  --one-sided patches HeatPumpOptimizer._comfort_terms_batch in memory so the
  single-zone pull to target prices only a room BELOW its comfort target: the
  sag must fall (a still-warm room after the night switch is no longer a cost).
Expected at baseline: evening_sag_floor_cw20 ~0.7 K, _radiators_cw20 ~0.5 K;
  null control <0.1 K; with --one-sided both cw20 cells <0.2 K.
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
ONE_SIDED = "--one-sided" in sys.argv
_orig = omod.HeatPumpOptimizer._comfort_terms_batch


def _one_sided(self, room, upper, lower, targets, tmin, tmax, band):
    penalty, pull = _orig(self, room, upper, lower, targets, tmin, tmax, band)
    if self.model.params.two_zone_enabled:
        return penalty, pull
    w = self.config.comfort_weight
    dev = room[:, 1:] - targets
    full = omod._COMFORT_PULL_SINGLE_ZONE * w * row_sums((dev / band) ** 2)
    under = omod._COMFORT_PULL_SINGLE_ZONE * w * row_sums((np.minimum(dev, 0.0) / band) ** 2)
    return penalty, pull - full + under


def sag(quest, temp, cw):
    data, options = asyncio.run(rig.walk(path="describe", quest=quest, temp=temp))
    options["comfort_weight"] = cw
    _h, _e, c = rig.build(data, options, price_kind="flat")
    _r, res, T, P, hrs, pr = rig.solve(c)
    cfg = c._ctx._opt_config
    tgt = np.array([cfg.get_comfort_temp(t.hour + t.minute / 60.0, t) for t in res.timestamps])
    end = cfg.day_end_hour
    sel = (hrs >= end - 4) & (hrs < end)
    return float((tgt[sel] - T[sel]).mean()), float((tgt[sel] - T[sel]).max())


patch = mock.patch.object(omod.HeatPumpOptimizer, "_comfort_terms_batch", _one_sided) if ONE_SIDED else None
if patch:
    patch.start()
cells = []
try:
    for qtag, quest in (("floor", {}), ("radiators", {"lower_floor_emitter": "radiators"})):
        for cw in (5.0, 20.0):
            m, mx = sag(quest, {}, cw)
            cells.append(m)
            print(f"RESULT evening_sag_{qtag}_cw{int(cw)}={m:.3f} K")
            print(f"RESULT evening_sag_max_{qtag}_cw{int(cw)}={mx:.3f} K")
        m0, _ = sag(quest, {"comfort_temp_night": 21.0}, 20.0)
        print(f"RESULT null_no_setback_{qtag}_cw20={m0:.3f} K")
    # day_end_hour moved: the sag follows the switch, it is not a fixed clock hour
    m20, _ = sag({}, {"day_end_hour": 20}, 20.0)
    print(f"RESULT evening_sag_floor_cw20_end20={m20:.3f} K")
finally:
    if patch:
        patch.stop()
print(f"RESULT evening_sag_range={min(cells):.3f}..{max(cells):.3f} K")
print(f"RESULT evening_sag_drop_largest={sorted(cells)[-2]:.3f} K")
print(f"RESULT one_sided_patch={int(ONE_SIDED)}")
rig.footer(t0p, t0t)
