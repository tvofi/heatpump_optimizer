"""verify-D6-2, D6-s4-01, producer half (own harness), JSON on stdout: reason codes and energy drivers over grids. Run by v_s4_card.mjs."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v, "1")
import itertools, json, sys
from datetime import datetime, timedelta, timezone
sys.path[:0] = [".", "custom_components", "tests"]
import harness, numpy as np  # noqa
from profiles import solve_inputs
from heatpump_optimizer import const, heat_energy as he, learner_progress as lp, thermal_model as tm, coordinator as co, accuracy as ac, ledger as L
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
T0 = datetime(2026, 1, 15, 11, tzinfo=timezone.utc); n = 48; en = []
for price, pv, export in itertools.product((0.3, 1.0), (0.0, 8.0), (-0.3, 0.0, 0.3)):
    o = HeatPumpOptimizer(tm.ThermalModel(tm.ThermalParameters()), OptimizationConfig(horizon_hours=12, time_step_minutes=15, target_temp=21.0, min_temp=19.0, max_temp=23.0, pv_export_price=export))
    r = o.optimize(inputs=solve_inputs(initial_state=tm.ThermalState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0, slab_temperature=22.0, outdoor_temperature=-2.0, dhw_temperature=55.0),
        prices=np.where(np.arange(n) < 8, price, 2.0), outdoor_temps=np.full(n, -2.0), start_time=T0, pv_surplus=np.full(n, pv)))
    w = o.get_current_action(r, T0).get("why_now") or {}
    en.append([price, pv, export, sorted({d["direction"] for x in w.get("channels", []) for d in x.get("drivers", []) if d["code"] == "energy"})])
def jump(k):
    m = he.HeatEnergyMeter(); out = []
    for i, x in enumerate([100.0, 101.0, 101.0 + k, 102.0 + k]):
        m.observe_counters(T0 + timedelta(minutes=30 * i), x, 100.0 + i, configured=True, cadence_h=0.5, bounds_h=(0.25, 2.0), max_heat_kw=12.0); out.append(m.refusal)
    return next((x for x in out if x), None)
inp = lp.LearnerInputs(enabled=True, samples=10, **{k: None for k in lp.LearnerInputs.__dataclass_fields__ if k not in ("enabled", "samples")})
fz = {w: lp.learner_progress(inp, (w, None)) for w in ("ventilation", "boost_space", "stale:indoor_temp_entity")}
cop = {name: [tm.probe_install(cfg).measured_heat, co.machine_score({(0, 0): (3.0, const.COP_BASELINE_MIN_SAMPLES)}, 0.0, tm.probe_install(cfg).cop_measured(False))[0]] for name, cfg in
       {"cop sensor only": {const.CONF_COP_ENTITY: "sensor.c"}, "cop sensor + power": {const.CONF_COP_ENTITY: "sensor.c", const.CONF_POWER_ENTITY: "sensor.p"}, "power only": {const.CONF_POWER_ENTITY: "sensor.p"}}.items()}
def months(pattern):
    led = L.MonthlyLedger()
    for i, cost in enumerate(pattern): led.observe_spot_and_settle_savings(datetime(2026, 1, 15, 1, tzinfo=timezone.utc) + timedelta(hours=i), 1.0, {"baseline_kw": 2.0, "wood_heated": True, "fuel": {"wood": [1.0, cost]}}, 1.0, 1.0)
    return led.savings_months(datetime(2026, 3, 1, tzinfo=timezone.utc), wood_configured=True, hybrid_configured=False)[0]
mo = {k: {x: v for x, v in months(p).items() if x in ("month", "savings_sek", "saving_wood_cost", "baseline_sek", "actual_sek")} for k, p in {"all unpriced": [None] * 4, "one of four unpriced": [.5, .5, .5, None], "priced": [.5] * 4}.items()}
ask = {f"drawn {d} asked 2.0": ac.MeasuredCop.judge_floor(2.0, d, tm.ThermalParameters(), None, True) for d in (2.0, 1.9, 1.0)}
json.dump({"energy": en, "jump": {k: jump(k) for k in (5.0, 50.0, 500.0, -50.0)}, "frozen": fz, "cop": cop, "months": mo, "ask": ask}, sys.stdout, default=str)
