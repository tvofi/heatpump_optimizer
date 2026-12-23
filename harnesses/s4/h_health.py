"""Backend checks for the health-page sentences. Run from the tree root:
PYTHONPATH=tests/hastub:tests:custom_components python3 <this file>"""
import asyncio, inspect
from types import SimpleNamespace as NS
from datetime import datetime, timedelta, timezone
from harness import FakeHass, FakeState, FakeEntry, minutes_ago
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C
from heatpump_optimizer import ledger as LG, accuracy as A, boost, learner_progress as LP, thermal_model as TM
from heatpump_optimizer import cop_law, heat_energy, defrost, flow_meter

def out(k, *v): print(k, "|", *v, flush=True)

# health.pill_ok
def inputs(states, extra):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
           "outdoor_temp_entity": "sensor.outdoor", **extra}
    c = C(FakeHass(states), FakeEntry(data=cfg))
    asyncio.run(c._update_current_state())
    return [sorted(d.items())[:2] for d in c._input_health_view()["input_problems"]]
base = {"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("3.0", unit="°C")}
for key, ent in (("external_heat_entity", "binary_sensor.stove"), ("valve_outlet_temp_entity", "sensor.valve"),
                 ("wood_tank_top_entity", "sensor.wood")):
    out("pill_ok", key, "unavailable -> problems", inputs({**base, ent: FakeState("unavailable")}, {key: ent}))
out("pill_ok control: indoor unavailable ->", inputs({**base, "sensor.indoor": FakeState("unavailable")}, {}))

# savings waits
def settle(led, when, pending, kwh, spot=1.0):
    return led.observe_spot_and_settle_savings(when, spot, pending, kwh, 1.0)
T0 = datetime(2026, 1, 10, tzinfo=timezone.utc)
led = LG.MonthlyLedger()
for i in range(30):
    settle(led, T0 + timedelta(hours=i), {"baseline_kw": 0.2, "power": 2.0}, 2.0)
row = led.savings_months(T0 + timedelta(hours=40))
out("below_floor", "settled with planned kWh as actual (no meter):", "reason=", LG.savings_wait_reason(row),
    "actual_line_kwh=", led.line("2026-01", "savings_actual")["kwh"], "est=", row and row[0]["estimated"])
for label, first_wood in (("wood configured from month start", True), ("wood enabled after first settlement", False)):
    led = LG.MonthlyLedger()
    for i in range(30):
        p = {"baseline_kw": 2.0, "power": 2.0}
        if first_wood or i > 5:
            p.update(wood_heated=False, fuel={})
        settle(led, T0 + timedelta(hours=i), p, 2.0)
    rows = led.savings_months(T0 + timedelta(hours=40), wood_configured=True)
    unpr = [n for n in led.months["2026-01"].get("meta", {}) if "unpriced" in n]
    out("fuel_unpriced", label, "reason=", LG.savings_wait_reason(rows), "unpriced_meta=", unpr,
        "wood_cost=", rows and rows[0].get("saving_wood_cost"))

# model_faster/slower/as_set, lower floor
for scale, ratio in ((0.8, 1.2), (1.2, 0.9), (0.8, 1.0), (1.0, 1.2)):
    p = TM.ThermalParameters() if hasattr(TM, "ThermalParameters") else None
    p.two_zone_enabled = True; p.lower_floor_loss_ratio = ratio; p.house_heat_loss_scale = scale
    dyn = p.lower_floor_heat_loss_learned * p.house_heat_loss_scale
    src = inspect.getsource(TM.ThermalModel)
    out("model_lower", f"scale={scale} ratio={ratio} effective/configured={dyn/p.lower_floor_heat_loss:.3f}",
        "card compares ratio", ratio)

# learner_frozen after Block
now = T0
ov = boost.Boost() if False else None
cls = [v for v in vars(boost).values() if isinstance(v, type) and hasattr(v, "freeze_end")][0]
o = cls()
o.blocked[boost.CHANNEL_SPACE] = now + timedelta(hours=2)
try:
    o.blocked_since = now
except Exception:
    pass
for attr in ("block_since", "blocked_at"):
    if hasattr(o, attr): getattr(o, attr)[boost.CHANNEL_SPACE] = now
try:
    end = o.freeze_end()
except Exception as e:
    end = f"ERR {e!r}"
coord = NS()
held = boost.held_for
boost.held_for = lambda c: o
try:
    frozen = boost.space_learning_frozen(coord, now)
finally:
    boost.held_for = held
out("learner_frozen", "space block only, no boost: space_learning_frozen=", frozen, "freeze_end=", end, "boost until=", o.until)
out("learner_frozen", "freeze reason constant", boost.FREEZE_REASON, "set from space_learning_frozen:", "boost=boost.FREEZE_REASON if boost.space_learning_frozen(coord) else None" in open("custom_components/heatpump_optimizer/coordinator.py").read())

# learner_frozen_other / eta
li = LP.LearnerInputs(True, 10, lambda n: n >= 30, lambda n: 0.0, None, 5.0)
r = LP.learner_progress(li, ("ventilation", None)); out("frozen_other", "ventilation ->", r["phase"], r["waiting_for"])
r = LP.learner_progress(li); out("eta", "counting", r["phase"], r["eta_days"])
r = LP.learner_progress(LP.LearnerInputs(True, 30, lambda n: n >= 30, lambda n: 0.0, None, 5.0))
out("eta", "at the gate", r["phase"], "progress", r["progress"])

# COP observability
def obs(cfg):
    p = TM.probe_install(cfg)
    return A.cop_observability(electric=p.cop_electric(), measured_heat=p.measured_heat,
                               estimated=p.cop_estimated, sensor=p.cop_sensor)
P, HE, TH, EE, CS = "heat_pump_power_entity", "heat_pump_heat_energy_entity", "heat_pump_thermal_power_entity", "heat_pump_energy_entity", "heat_pump_cop_entity"
for name, cfg in {"power": {P: 1}, "power+heat_energy": {P: 1, HE: 1}, "power+thermal": {P: 1, TH: 1},
                  "heat_energy+elec_energy": {HE: 1, EE: 1}, "energy only": {EE: 1}, "energy+thermal": {EE: 1, TH: 1},
                  "power+cop_sensor(measured)": {P: 1, CS: 1, "heat_pump_cop_source": "measured"}}.items():
    out("cop_obs", name, "->", obs(cfg))

# cop_reason_sensor_estimate with learning off: the code that runs
ran = []
fake = NS(_ctx=NS(_config={"cop_learning_enabled": False, P: "p", CS: "c"}), _measured_cop=NS(refusal=None),
          _fold_measured_cop=lambda d: ran.append(1))
C._learn_measured_cop(fake)
out("sensor_estimate", "learning off: refusal=", fake._measured_cop.refusal, "fold calls=", len(ran))
out("sensor_estimate", "obs still =", obs({P: 1, CS: 1, "heat_pump_cop_source": "estimated"}))

# cop map: defrost derate applied/learned on top
base_p = dict(cop_flow_reference_temp=35.0, cop_reference_temp=7.0, cop_scale=1.0, defrost_derate=object())
m = NS(includes_defrost=False)
real = cop_law.map_cop
cop_law.map_cop = lambda *a: 3.0
v = cop_law.priced(NS(cop_map=m, **base_p), 0.0, 35.0, False, lambda: 0.8)
cop_law.map_cop = real
out("cop_map", "map 3.0, scale 1, includes_defrost False, derate 0.8 -> priced", float(v))
d = defrost.DefrostModel() if hasattr(defrost, "DefrostModel") else [c for c in vars(defrost).values() if isinstance(c, type) and hasattr(c, "observe_duty")][0]()
c = C(FakeHass({}), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", "cop_learning_enabled": False}))
before = c._defrost.factor(1.0, 80.0)
for _ in range(40):
    c._settle_defrost(NS(outdoor_temp=1.0, humidity=80.0), NS(observed=True, seconds=c._ctx._config.optimization_interval * 60.0 if hasattr(c, "_ctx") else c._config.optimization_interval * 60.0, duty=0.2, events=1))
out("cop_map", "cop_learning_enabled=False: defrost factor before", before, "after 40 settles", round(c._defrost.factor(1.0, 80.0), 3))

# no_electric_meter shown to installs with a meter: see cop_obs rows above
# duty floor / draw off ask
prm = c._thermal_params
J = A.MeasuredCop.judge_floor
out("duty_floor", "asked 0 drawn 2.0 ->", J(0.0, 2.0, prm), "| asked 2 drawn 2 ->", J(2.0, 2.0, prm))
out("draw_off_ask", "experiment asked=drawn=2 ->", J(2.0, 2.0, prm, None, True), "| approach ->", J(2.0, 2.0, prm, None, False, True))

# counter rollover
def close(heat_kwh):
    s = heat_energy.HeatMeter.__new__(heat_energy.HeatMeter) if hasattr(heat_energy, "HeatMeter") else None
    cls = [v for v in vars(heat_energy).values() if isinstance(v, type) and "_close" in vars(v)][0]
    s = cls.__new__(cls)
    s.refusal = None; s.closed = None
    s.elec = NS(delta_over=lambda a, b: 1.0, rebase=lambda: None); s.heat = NS(rebase=lambda: None, quantum=0.1)
    s._dhw_kwh = 0; s._dhw_seen = False
    s._close(T0 + timedelta(hours=5.9), T0, heat_kwh, 0.25, (0.25, 6.0), 10.0)
    return s.refusal
out("rollover", "step +1000 kWh in 1 h ->", close(1000.0), "| step -1000 (wrap) ->", close(-1000.0))
p = TM.ThermalParameters(); p.two_zone_enabled = True; p.lower_floor_loss_ratio = 1.2; p.house_heat_loss_scale = 0.8
m = TM.ThermalModel(p)
out("model_lower", "executed effective_heat_loss_coefficient / configured =",
    round(m.effective_heat_loss_coefficient(p.lower_floor_heat_loss_learned) / p.lower_floor_heat_loss, 3))
