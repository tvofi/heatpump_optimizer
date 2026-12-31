"""D17-s1 l_seeded: options that act through a learner, an event or a forecast the generic house has none of.

METRIC: per option, the documented quantity with the option off and on once its learned state, event or forecast is seeded.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/l_seeded.py [--only re]
NULL CONTROL: the off arm. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio, re, traceback, inspect
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from unittest import mock
from concurrent.futures import ProcessPoolExecutor
from ctx import METER as M_, METER_ST as MS, VALVE as V, VALVE_ST as VS, WOOD as W, WOOD_ST as WS, CTX, DUTY, DUTY_ST
from b_sweep import flat, diff
from homeassistant.helpers import storage
import d_oracle as o
from heatpump_optimizer import coordinator as C
NOW = rig.NOW
def entry(step, field, v, opts, st, extra=None, data=None):
    rig.FLOW_STATES = st
    res, e = asyncio.run(rig.save_option(step, field if v is not None else None, v, {**rig.BASE_DATA, **(data or {})}, opts, extra=extra if v is not None else None))
    if res.get("errors"): raise RuntimeError("REFUSED " + repr(res["errors"]))
    storage._reset_store_disk(); return e
def model(co, days=30):
    m = co._price_learner.model; f = m.observe_day
    ps = [0.3 if h < 6 else 1.4 if 16 <= h < 20 else 0.8 for h in range(24)]
    for i in range(days):
        day = NOW - timedelta(days=days - i); a = [x * (1 + 0.1 * (i % 3)) for x in ps]
        try: f(day, a)
        except TypeError: f(day.date(), a)
def go(e, st, prep=None, cycles=1, mins=30, now=NOW, dyn=None, prices=None):
    h, c = rig.build_coord(e, st, now=now)
    if prices: c._prices = prices(c._prices)
    if prep: prep(c)
    for i in range(cycles):
        t = now + timedelta(minutes=mins * i); rig.dt_util.freeze(t)
        for k, v in {**rig.BASE_STATES, **st, **(dyn(i) if dyn else {})}.items():
            if i or dyn: h.states.set(k, rig.as_state(k, v, t))
        d = rig.run_cycles(c, 1)
    return h, c, d
def cost(d): return round(d["predicted_cost"], 3)
def price_shape(d): p = d["horizon"]["price"]; return round(sum(p[60:]) / len(p[60:]), 4), round(max(p[60:]) - min(p[60:]), 4)
def x_elastic(v):
    e = entry("hot_water_tank", "dhw_elastic_legionella_enabled", v, {**M_}, {**MS, "sensor.dhw": "50"})
    h, c, d = go(e, {**MS, "sensor.dhw": "50"}, lambda co: (model(co), o.swing(co), setattr(co._legionella, "last_cycle", NOW - timedelta(days=5, hours=6))))
    return dict(tank_max=round(max(x for x in d["horizon"]["dhw_temp"] if x), 1), ceiling=c._thermal_params.dhw_legionella_price_ceiling)
def x_elastic_min(v):
    e = entry("hot_water_tank", "dhw_legionella_min_interval_days", v, {**M_, "dhw_elastic_legionella_enabled": True}, {**MS, "sensor.dhw": "50"})
    h, c, d = go(e, {**MS, "sensor.dhw": "50"}, lambda co: (model(co), o.swing(co), setattr(co._legionella, "last_cycle", NOW - timedelta(days=5, hours=6))))
    return dict(tank_max=round(max(x for x in d["horizon"]["dhw_temp"] if x), 1))
def x_prior(v):
    e = entry("learning", "price_prior_enabled", v, {}, {}); h, c, d = go(e, {}, model, prices=lambda p: p[:12]); return dict(tail_mean_spread=price_shape(d), known=d["price_known_steps"])
def x_risk(v):
    def seed(co): model(co); co._price_learner.model.residual_var = [[0.09] * 24 for _ in co._price_learner.model.residual_var]
    e = entry("tuning", "price_risk_lambda", v, {}, {}); h, c, d = go(e, {}, seed, prices=lambda p: p[:12]); return dict(late_kwh=round(sum(d["horizon"]["space_power"][44:]) / 4, 2), cost=cost(d))
def snowed(fn):
    def ov(meteo, hum, snow, *a, **k): snow[:] = [2.0] * len(snow)
    with mock.patch.object(C, "overlay_humidity_snow", ov): return fn()
def x_precip(v):
    e = entry("learning_features", "precip_type_enabled", v, {"rain_heat_loss_multiplier": 1.4}, {})
    h, c, d = snowed(lambda: go(e, {}, lambda co: [w.update(precipitation=2.0) for w in co._weather_forecast])); return dict(space_kwh=round(o.M["space_kwh"](d), 2))
def x_snowroof(v):
    e = entry("learning_features", "snow_roof_factor_enabled", v, {}, {}); h, c, d = go(e, {}, lambda co: (o.sun(co), setattr(co, "_last_heavy_snow", NOW - timedelta(hours=6)))); return dict(solar=round(o.M["solar"](d), 2))
def x_capacity(v):
    e = entry("learning_features", "capacity_curve_enabled", v, {}, {})
    def seed(co):
        for b in range(-6, 4): co._learned.capacity_envelope[b] = [7.0, 99]
    h, c, d = go(e, {}, seed); return dict(power_max=round(o.M["power_max"](d), 2))
def x_guard(v, field="peak_guard_enabled"):
    opts = {**M_, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 100.0, "heat_curve_displace_entity": "number.curve"}; st = {**MS, "number.curve": "0", "sensor.house": "3.0" if field.endswith("kw") else "9.0", "sensor.dhw": "50"}
    if field.endswith("kw"): opts["peak_guard_enabled"] = True
    e = entry("grid_connection", field, v, opts, st); h, c, d = go(e, st, o.PREP["tariffp"])
    asyncio.run(c._async_setup_peak_guard()); on = c._unsub_peak_guard is not None; kw = 2.6 if field.endswith("kw") else 9.0
    if on:
        for i in range(1, 9):
            t = NOW + timedelta(minutes=5 * i); rig.dt_util.freeze(t); s = rig.as_state("sensor.house", kw, t); h.states.set("sensor.house", s); c._on_power_event(NS(data={"new_state": s}))
    return dict(listening=on, suppressing=c._peak_guard.suppressing)
def x_guard_margin(v): return x_guard(v, "peak_guard_margin_kw")
def x_outage(v):
    opts = {**M_, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 100.0}; e = entry("learning_features", "outage_recovery_enabled", v, opts, MS)
    go(e, MS); h, c, d = go(e, MS, now=NOW + timedelta(hours=6)); return dict(active=d["outage_recovery_active"], hour_max=round(o.M["hour_max"](d), 2))
def x_house_flow(v):
    st = {**MS, "sensor.outdoor": "0.0", "sensor.x_house_flow_meter": "15", "sensor.hs": "40", "sensor.hr": "33"}
    e = entry("entities_metering", "house_flow_meter_entity", v, M_, st, {"house_supply_temp_entity": "sensor.hs", "house_return_temp_entity": "sensor.hr"})
    h, c, d = go(e, st, cycles=8, mins=15); return dict(house_kw=c._learned.flow_bias.house_heat_kw and round(c._learned.flow_bias.house_heat_kw, 2), scale=d["house_heat_loss_scale"], samples=d["house_heat_loss_samples"], freeze=d["learner_freeze_reason"])
def x_topic(v):
    from heatpump_optimizer import coordinator as cc
    subs = []
    async def sub(hass, topic, cb, **k): subs.append((topic, cb)); return lambda: None
    e = entry("heat_curve", "ecl110_state_topic", v, CTX["mqtt"]["options"], {})
    with mock.patch.object(cc.mqtt, "async_subscribe", sub):
        h, c, d = go(e, {}); asyncio.run(c._async_setup_ecl110_state_subscription())
    for t, cb in subs[-1:]: 
        r = cb(NS(payload='{"displace": 4, "effective_displace": 4}', topic=t)); 
        if inspect.isawaitable(r): asyncio.run(r)
    return dict(topics=sorted({t for t, _ in subs}), effective=c._ecl110_effective_displace if hasattr(c, "_ecl110_effective_displace") else rig.run_cycles(c, 1)["ecl110_effective_displace"])
def x_comfort(v):
    e = entry("learning", "comfort_learning_enabled", v, {}, {}); h, c, d = go(e, {}); sig = str(inspect.signature(c.record_setpoint_override))
    for i in range(6):
        rig.dt_util.freeze(NOW + timedelta(days=i))
        n = len(inspect.signature(c.record_setpoint_override).parameters); c.record_setpoint_override(*([21.0, 23.0][2 - n:] if n < 3 else [21.0, 23.0]))
    d = rig.run_cycles(c, 1); return dict(learned=d["comfort_learning"]["learned"], overrides=d["comfort_learning"]["overrides"], sig=sig)
def x_wood_lead(v):
    st = WS; e = entry("building", "wood_lighting_lead_minutes", v, {**M_, **W, "wood_price_sek_m3": 700.0}, st)
    h, c, d = go(e, st, prices=lambda p: [{**q, "total": 4.0 if datetime.fromisoformat(q["starts_at"]).hour in range(16, 21) else 0.3} for q in p]); f = d["wood_fuel"]
    return {k: f.get(k) for k in ("ready", "lighting_start", "lighting_end")} | {"windows": len(f.get("cheaper_windows") or [])}
def x_defrost_map(v):
    e = entry("thermal_model", "heat_pump_cop_map_includes_defrost", v, {"heat_pump_cop_map": "-15 -5 5\n35 2.0 2.4 3.0\n50 1.5 1.8 2.2"}, {"sensor.outdoor": "0.0"})
    h, c = rig.build_coord(e, {"sensor.outdoor": "0.0"}); m = c._thermal_model; m.params.defrost_derate = 0.8 if not isinstance(m.params.defrost_derate, dict) else m.params.defrost_derate
    try: return dict(cop=round(float(m.compute_cop(0.0, humidity=95.0)), 3))
    except Exception:
        tab = c._defrost; tab.factors[:] = [[0.8 for _ in r] if isinstance(r, list) else 0.8 for r in tab.factors] if isinstance(tab.factors, list) else tab.factors
        m.params.defrost_derate = tab; return dict(cop=round(float(m.compute_cop(0.0, humidity=95.0)), 3))
def x_flowcurve(v):
    e = entry("building", "flow_curve_cop_enabled", v, {"house_heat_loss_coefficient": 0.45}, {"sensor.outdoor": "-12"})
    h, c, d = go(e, {"sensor.outdoor": "-12"}, lambda co: [w.update(temperature=-12.0) for w in co._weather_forecast]); return dict(cost=cost(d), supply=round(c._thermal_model.curve_flow_temp(-12.0), 1), cop=round(float(c._thermal_model.compute_cop(-12.0)), 3))
def x_margins(v):
    e = entry("tuning", "confidence_margins_enabled", v, C and o.C["coast"]["options"], {"sensor.outdoor": "-15"})
    def seed(co): co._accuracy.lead_sigma.update({k: 0.7 for k in co._accuracy.lead_sigma} or {1: 0.7}) if isinstance(co._accuracy.lead_sigma, dict) else None
    h, c, d = go(e, {"sensor.outdoor": "-15"}, o.PREP["coast"], cycles=7, dyn=lambda i: {"sensor.indoor": str(20.5 + (1.0 if i % 2 else -0.6))}); m = c._confidence_margins(96); return dict(room_min=round(o.M["room_min"](d), 2), margin_max=None if m is None else round(float(m.max()), 2))
X = {"elastic": (x_elastic, False, True), "elastic_min": (x_elastic_min, 5, 6), "prior": (x_prior, False, True), "risk": (x_risk, 0.0, 1.0), "precip": (x_precip, False, True), "snowroof": (x_snowroof, False, True),
     "capacity": (x_capacity, False, True), "peak_guard": (x_guard, False, True), "guard_margin": (x_guard_margin, 0.0, 3.0), "outage": (x_outage, False, True), "house_flow": (x_house_flow, None, "sensor.x_house_flow_meter"),
     "topic": (x_topic, "", "ecl/state"), "comfort_learn": (x_comfort, False, True), "wood_lead": (x_wood_lead, 0, 120), "defrost_map": (x_defrost_map, True, False), "flow_curve": (x_flowcurve, False, True), "margins": (x_margins, False, True)}
def run(n, i):
    f, *v = X[n]
    try: return f(v[i])
    except Exception as x: return f"ERR {type(x).__name__}: {x} @ " + traceback.format_exc().strip().splitlines()[-3].strip()[:150]
if __name__ == "__main__":
    ns = [n for n in X if "--only" not in sys.argv or re.search(sys.argv[sys.argv.index("--only") + 1], n)]
    with ProcessPoolExecutor(3) as ex: fs = {(n, i): ex.submit(run, n, i) for n in ns for i in (0, 1)}; rs = {k: f.result() for k, f in fs.items()}
    act = 0
    for n in ns: a, b = rs[n, 0], rs[n, 1]; ok = a != b and not str(a).startswith("ERR") and not str(b).startswith("ERR"); act += ok; print("ACTS" if ok else "CHECK", n, X[n][1:], a, "->", b); print(f"RESULT acts_{n}={int(ok)} bool")
    print(f"RESULT seeded_acting={act} count"); print(f"RESULT rows={len(ns)} count"); print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
