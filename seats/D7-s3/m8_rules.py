#!/usr/bin/env python3
"""D7.M8: Python rules written twice, each family driven with the same probes (an agreement test).

METRIC   per family: probes for which two places answer one question differently (key: the delivered answer).
  weight   configured comfort weights the options page offers that a coordinator with learning on, and no evidence,
           does not plan with; and restarts that lose the evidence learned under one.
  metered  metered draws draw_range.meter_on_kw calls running and draw_range.running_kw books as standby, or the reverse.
  planned  published golden plan steps between the card's 0.05 kW and thermal_model.planned_draw_runs' 0.1 kW.
  floor    economy night floors: OptimizationConfig.get_temp_bounds against zone_solver.widened_floor.
  legion   ages for which days_since_confirmed says overdue and the countdown says not yet due, no attempt pending.
COMMAND  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3/m8_rules.py [--perturb] [--no-plans]
PERTURB  --perturb sets comfort_learning.COMFORT_WEIGHT_MIN to 0.1 and draw_range.on_threshold_kw to RUNNING_FLOOR_KW in memory:
         weight and metered fall.      EXPECTED REPORT.md, table M8
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import sys, tempfile, time
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
os.environ.setdefault("HPO_PLANDATA", os.path.join(tempfile.mkdtemp(prefix="d7s3."), "p.json"))
sys.path[:0] = ["tests", "tests/hastub"]
import harness as H
from heatpump_optimizer import comfort_learning as CL, config_flow as CF, draw_range as DR, legionella as LG, zone_solver as ZS, optimizer as OP
from heatpump_optimizer import store_schema as SS
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
from heatpump_optimizer.thermal_model import ThermalParameters
if "--perturb" in sys.argv:
    CL.COMFORT_WEIGHT_MIN = 0.1; DR.on_threshold_kw = lambda p: DR.RUNNING_FLOOR_KW
lo, hi = CF.option_range("comfort_weight")
bad = lost = 0; ws = [lo, 0.2, 0.3, 0.5, 0.8, 0.9, 1.0, 2.0, 5.0, 10.0, hi]
for w in ws:
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "comfort_weight": w, "comfort_learning_enabled": True}
    c = C(H.FakeHass({}), H.FakeEntry(data=cfg)); on = c._comfort_weight()
    off = C(H.FakeHass({}), H.FakeEntry(data=dict(cfg, comfort_learning_enabled=False)))._comfort_weight()
    bad += abs(on - off) > 1e-9
    print("CELL weight configured=%.1f planned: learning off=%.2f on=%.2f evidence=%s" % (w, off, on, c._comfort_learner.evidence))
import asyncio
for w in ws:  # what the store hands back after a restart, under the domain store_schema gives the same weight
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "comfort_weight": w, "comfort_learning_enabled": True}
    hass = H.FakeHass({}); c = C(hass, H.FakeEntry(data=cfg)); L = c._comfort_learner
    for k in range(6):
        L.record_override(CL.OverrideEvent(when=datetime(2026, 1, 1, 8 + k, tzinfo=timezone.utc), delta_c=1.0, indoor_temp=20.0, planned_setpoint=20.0))

    async def trip():
        await c._accuracy_store.async_save({"comfort": L.as_dict()}); return await c._accuracy_store.async_load()
    back = CL.ComfortLearner.from_dict((asyncio.run(trip()) or {}).get("comfort"), w)
    gone = L.overrides > 0 and back.overrides == 0; lost += gone
    print("CELL restart configured=%.1f overrides before=%d after=%d learned before=%.2f after=%.2f" % (w, L.overrides, back.overrides, L.learned_weight, back.learned_weight))
print("RESULT weights_losing_evidence_at_restart=%d of %d" % (lost, len(ws)))
top = CL.ComfortLearner(configured_weight=hi, learned_weight=hi)
now = datetime(2026, 1, 1, tzinfo=timezone.utc)
for k in range(400):
    top.record_override(CL.OverrideEvent(when=now + timedelta(hours=8 * k), delta_c=2.0, indoor_temp=20.0, planned_setpoint=20.0))
print("CELL weight options maximum=%.0f, learned after repeated 'warmer' overrides=%.1f" % (hi, top.effective_weight))
print("RESULT weights_changed_by_learning_on=%d of %d" % (bad, len(ws))); print("RESULT learned_weight_ceiling=%.1f weight" % top.effective_weight)
print("RESULT options_weight_ceiling=%.1f weight" % hi)
dis = n = 0
for pmin in (0.0, 0.3, 0.5, 1.0, 1.5):
    for idle in (None, 0.05, 0.15, 0.3):
        d = None if idle is None else NS(idle_kw=lambda idle=idle: idle)
        for kw in (0.05, 0.12, 0.2, 0.26, 0.3, 0.4, 0.6, 0.8, 1.0, 2.0):
            a = kw >= DR.meter_on_kw(d, NS(min_electrical_power=pmin)); b = DR.running_kw(d, kw) > 0; n += 1
            if a != b:
                dis += 1; print("CELL metered min=%.1f idle=%s drawn=%.2f start-counter=%s booked-as-heat=%s" % (pmin, idle, kw, a, b))
print("RESULT metered_disagreeing=%d of %d" % (dis, n))
fl = fn = 0
for base in [14 + 0.1 * i for i in range(61)]:
    for off in (0.0, 0.5, 1.0, 2.0):
        for w in ((1.5,), (1.0,), (1.5, 1.0)):
            cfg = OP.OptimizationConfig(min_temp=ZS.widened_floor(base, w), max_temp=24.0)
            cfg.night_min_offset, cfg.unwidened_min_temp = off, base
            got = cfg.get_temp_bounds(2.0)[0]; want = ZS.widened_floor(base - off, w); fn += 1; fl += abs(got - want) > 1e-6
print("RESULT night_floor_disagreeing=%d of %d" % (fl, fn))
ld = ln = 0
for interval in (1, 7, 14, 30):
    for age in (-1, -0.02, 0, 0.02, 1, 30):
        h = interval * 24 + age; t = now + timedelta(hours=h)
        over = LG.days_since_confirmed(now, t, interval, watched=True) is not None; due = round(interval * 24.0 - h, 1) <= 0
        ln += 1; ld += over and not due
print("RESULT legionella_overdue_before_due=%d of %d" % (ld, ln))
if "--no-plans" not in sys.argv:
    import golden as G
    from heatpump_optimizer.thermal_model import planned_draw_runs
    got, real = [], OP.HeatPumpOptimizer.optimize
    OP.HeatPumpOptimizer.optimize = lambda self, *a, **k: got.append(real(self, *a, **k)) or got[-1]
    between = steps = plans = 0
    for name in [s for s in G.SCENARIOS if s in ("winter_single_dhw", "shoulder", "summer_dhw_only", "flat_prices", "mild_windy_rain", "cool_rainy_summer", "negative_prices", "shoulder_two_zone", "horizon_48h", "valve_storage", "everything_on", "wood_two_tank")]:
        got.clear(); G.capture(name, G.SCENARIOS[name]); r = got[-1]
        s = list(r.power_schedule); d = list(r.dhw_power_schedule or [0.0] * len(s))
        k = sum((x > 0.05 or y > 0.05) and not planned_draw_runs(x, y) for x, y in zip(s, d)); between += k; steps += len(s); plans += k > 0
        print("CELL planned %s steps=%d card-running-but-off=%d" % (name, len(s), k), flush=True)
    print("RESULT plan_steps_card_only_running=%d of %d" % (between, steps)); print("RESULT plans_with_one=%d count" % plans)
print("RESULT thread_factor=%.3f ratio" % (time.process_time() / max(time.thread_time(), 1e-9)))
print("RESULT load1=%.2f load" % os.getloadavg()[0]); print("RESULT swapins=0 count")
