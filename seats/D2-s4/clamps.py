"""D2.M5 learner-clamps: each learner at zero evidence and on its clamp.

Metric: per learner, (zero) the correction it applies with no evidence, (on_clamp) whether hostile evidence or stored
        values leave its bounds, and whether opposite evidence moves it back off the clamp.
Command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D2/s4/clamps.py
Expected: exact; violations 1 (a stored "nan" standby rate). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86-64.
Hooks: fabric_learning.fold_house_heat_loss, dhw_learning.StandbyCooling.apply, defrost.DefrostDerate, curve_learning.CurveLearner,
       emitter_learning.EmitterLearner, thermal_learning.ThermalLearning._load_scalars.
Perturbation: --noclip replaces fold_house_heat_loss's caller clamp (HOUSE_HEAT_LOSS_SCALE_MAX) by 1e9; violations must rise.
              --guard makes StandbyCooling.apply refuse a non-finite rate, as its thermal_learning siblings do; violations must fall to 0.
"""
import _pin
from _pin import result, close
import sys, math
from datetime import datetime, timedelta, timezone
import numpy as np
import _coord
from heatpump_optimizer import const as k, fabric_learning as fl, thermal_learning as tl, thermal_model as tm
from heatpump_optimizer.defrost import DefrostDerate
from heatpump_optimizer.curve_learning import CurveLearner
if "--noclip" in sys.argv: tl.HOUSE_HEAT_LOSS_SCALE_MAX = 1e9
if "--guard" in sys.argv:
    from heatpump_optimizer import dhw_learning as _dl
    _real = _dl.StandbyCooling.apply
    _dl.StandbyCooling.apply = lambda self, rate: _real(self, rate) if math.isfinite(rate) else None
bad = []; checks = 0
def ok(name, cond, val):
    global checks; checks += 1; print(f"  {'ok ' if cond else 'BAD'} {name}: {val}")
    if not cond: bad.append(name)
c = _coord.coord(dhw_enabled=True, dhw_tank_volume=300.0, dhw_temp_entity="sensor.t", indoor_temp_entity="sensor.i"); L = c._learned; p = c._thermal_params
ok("zero.house", L.house_heat_loss_scale == 1.0 and fl.house_loss_confidence(0) == 0.0, L.house_heat_loss_scale)
ok("zero.cop", L.cop_scale == 1.0, L.cop_scale)
ok("zero.gains", not L.internal_gains_profile or len(set(L.internal_gains_profile)) == 1, L.internal_gains_profile)
ok("zero.capacity", not L.capacity_envelope, L.capacity_envelope); ok("zero.flow_bias", L.flow_bias.samples == 0 and L.flow_bias.bias_k == 0.0, L.flow_bias.bias_k)
ok("zero.defrost", DefrostDerate().factor(1.0, 90.0) == 1.0, DefrostDerate().factor(1.0, 90.0))
ok("zero.curve", CurveLearner().bias == 0.0, 0.0); ok("zero.standby", c._dhw_learner.standby.rate == p.dhw_cooling_rate, p.dhw_cooling_rate)
ok("zero.emitter", all(s == 1.0 for _, s in L.emitter_learner.strengths(p)), L.emitter_learner.strengths(p))
def drive(res, n):
    for _ in range(n):
        f = fl.fold_house_heat_loss(L.house_heat_loss_scale, c._thermal_params, res, 20.0, 0.5)
        if f is None: return
        L._apply_house_scale(f[1])
drive(-0.99, 4000); hi = L.house_heat_loss_scale; ok("clamp.house.hi", k.HOUSE_HEAT_LOSS_SCALE_MIN <= hi <= k.HOUSE_HEAT_LOSS_SCALE_MAX, hi)
drive(0.99, 1); ok("clamp.house.leaves_hi", L.house_heat_loss_scale < hi, L.house_heat_loss_scale)
drive(0.99, 8000); lo = L.house_heat_loss_scale; ok("clamp.house.lo", k.HOUSE_HEAT_LOSS_SCALE_MIN <= lo, lo)
drive(-0.99, 1); ok("clamp.house.leaves_lo", L.house_heat_loss_scale > lo, L.house_heat_loss_scale)
for raw in (1e9, -5.0, "nan", "inf", None, "x", True):
    before = L.house_heat_loss_scale, L.cop_scale, L.buffer_cooling_rate
    L._load_scalars({"house_heat_loss_scale": raw, "house_heat_loss_samples": 5, "cop_scale": raw, "cop_samples": 5, "buffer_cooling_rate": raw, "buffer_cooling_samples": 5, "lower_floor_loss_ratio": raw, "lower_floor_loss_samples": 5})
    v = (L.house_heat_loss_scale, L.cop_scale, L.buffer_cooling_rate, L.splits[tl.LOWER].ratio)
    ok(f"stored {raw!r}", all(math.isfinite(x) for x in v) and .3 <= v[0] <= 3 and .5 <= v[1] <= 1.6 and .3 <= v[3] <= 3, v)
S = c._dhw_learner.standby
for raw in (1e9, -5.0, "inf", "nan"):
    S.rate = 0.3; S.load({"cooling_rate": raw, "cooling_samples": 5, "cooling_configured": S.configured}); result(f"standby.stored_{raw}.published_rate", c._thermal_params.dhw_cooling_rate) if raw == "nan" else None; ok(f"standby stored {raw!r}", math.isfinite(S.rate) and .05 <= S.rate <= 3, S.rate)
d = DefrostDerate()
for _ in range(500): d.observe(1.0, 90.0, 0.01); d.observe_duty(1.0, 90.0, 1.0, 5)
ok("clamp.defrost", k.DERATE_MIN <= d.factor(1.0, 90.0) <= k.DERATE_MAX, d.factor(1.0, 90.0)); f0 = d.factor(1.0, 90.0)
for _ in range(50): d.observe_duty(1.0, 90.0, 0.0, 0)
ok("clamp.defrost.leaves", d.factor(1.0, 90.0) > f0, d.factor(1.0, 90.0))
cl = CurveLearner(); t = datetime(2026, 1, 1, tzinfo=timezone.utc)
for i in range(400): cl.record_day(t + timedelta(days=i), 5.0)
ok("clamp.curve", -4.0 <= cl.bias <= 0.0, cl.bias); cl.record_miss(-1.0); ok("clamp.curve.leaves", cl.bias == 0.0, cl.bias)
result("checks", checks); result("violations", len(bad), str(bad)); close()
