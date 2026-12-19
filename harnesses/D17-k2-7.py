# Lens-2 harness for D17-k2-7. Run from WT: PYTHONPATH=tests/hastub python3 OUT/D17-k2-7.py
# Promise (strings.json config.step.temperature.data_description.min_temperature): "at night
# the limit is 0.5 K lower. The Economy optimization mode lowers it by a further 1.5 K, and a
# detected open window by 1 K ..., never below 15 °C."  docs/configuration.md:1829-1830 economy
# "never below 15 °C".
# Own metric: the lowest per-step floor the optimizer actually prices (temp_min_bounds as passed
# to HeatPumpOptimizer._comfort_terms_batch, observed only) and the lowest planned room
# temperature, for: economy set through coordinator.async_set_mode at configured min 16.5 and
# 17.0; the open-window relax (option on, detector tripped) at configured min 15.5; auto at 16.5.
# House: manual thermal path, light leaky house (mass 6, loss 0.25), comfort = configured min, cw 1,
# prices 30 overnight (20-08) and 1.0 otherwise, so coasting at night pays.
import os, sys, asyncio
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
sys.path.insert(0, os.path.join(os.getcwd(), "dev/audit/rounds/round12/D17/k2"))
import c_rig as rig
import numpy as np
from datetime import timedelta
from unittest import mock
from heatpump_optimizer import const, optimizer as omod

seen = []
_orig = omod.HeatPumpOptimizer._comfort_terms_batch
def _observe(self, room, up, lo, targets, mins, maxs, band):
    seen.append(float(np.min(mins)))
    return _orig(self, room, up, lo, targets, mins, maxs, band)

def cell(cfg_min, mode, window):
    temp = {"min_temperature": cfg_min, "comfort_temp_day": max(16.0, cfg_min), "comfort_temp_night": max(16.0, cfg_min),
            "target_temperature": max(16.0, cfg_min), "max_temperature": 23.0}
    data, options = asyncio.run(rig.walk(path="thermal", temp=temp, thermal={"comfort_weight": 1.0, "house_thermal_mass": 6.0, "house_heat_loss_coefficient": 0.25}))
    if window:
        options[const.CONF_OPEN_WINDOW_RELAX_ENABLED] = True
    _h, _e, c = rig.build(data, options, indoor=str(cfg_min + 0.5), price_kind="flat")
    c._prices = [{"total": 30.0 if (rig.NOW + timedelta(hours=k - 2)).hour in (20, 21, 22, 23, 0, 1, 2, 3, 4, 5, 6, 7) else 1.0,
                  "starts_at": (rig.NOW + timedelta(hours=k - 2)).isoformat(), "level": "NORMAL"} for k in range(50)]
    asyncio.run(c.async_set_mode(mode, refresh=False))
    if window:
        c._vent_cusum.tripped = True
    seen.clear()
    _r, res, T, P, hrs, pr = rig.solve(c)
    return min(seen) if seen else float("nan"), float(T.min()), int((T < 14.99).sum()), c._floor_widening()

with mock.patch.object(omod.HeatPumpOptimizer, "_comfort_terms_batch", _observe):
    for cfg_min, mode, window, tag in ((16.5, const.MODE_ECONOMY, False, "economy_min16.5"),
                                       (17.0, const.MODE_ECONOMY, False, "economy_min17.0"),
                                       (15.5, const.MODE_AUTO, True, "window_min15.5"),
                                       (16.5, const.MODE_AUTO, False, "null_auto_min16.5")):
        fl, tmin, below, widen = cell(cfg_min, mode, window)
        print(f"RESULT {tag}: priced_floor_min={fl:.2f} C plan_Tmin={tmin:.3f} C steps_below_15={below} widen_by={widen}")
