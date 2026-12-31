"""D17-s1 m_last: the last options: price entity, set-point limits, frost hold, circulation, scenario, emitters, reset, suggestions.

METRIC: per option, the documented quantity at two values in the state it is for; ACTS when it differs.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/m_last.py [--only re]
NULL CONTROL: first value of each pair. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio, re, json
from datetime import datetime, timedelta, timezone
from unittest import mock
import l_seeded as L, e_writes as EW, d_oracle as o
from l_seeded import entry, go, NOW, M_, MS, V, VS, W, WS, CTX, C
from b_sweep import flat, find
from f_pages import step, opts, filled
from ctx import DUTY, DUTY_ST
from harness import FakeState
def raw(scale, unit="SEK/kWh"):
    day = NOW.replace(hour=0); mk = lambda d: [{"start": (d + timedelta(hours=h)).isoformat(), "end": (d + timedelta(hours=h + 1)).isoformat(), "value": scale * (0.5 + h / 24)} for h in range(24)]
    return FakeState(str(scale), attributes={"unit_of_measurement": unit, "raw_today": mk(day), "raw_tomorrow": mk(day + timedelta(days=1))}, last_updated=NOW)
def x_price(v, field="price_entity"):
    st = {"sensor.np": raw(1.0), "sensor.np2": raw(2.0)}; data = {"price_source": "entity"}; op = {} if field == "price_entity" else {"price_entity": "sensor.np"}
    e = entry("entities", field, v, op, st, data=data); h, c = rig.build_coord(e, st); c.__dict__.pop("_fetch_tibber_prices", None); c._prices = []
    d = rig.run_cycles(c, 1); return dict(price0=round(d["current_price"], 4) if d["current_price"] is not None else None, n=d["prices_available"])
def x_vat(v): return x_price(v, "price_vat")
def x_sur(v): return x_price(v, "price_surcharge")
def w(step_, field, v, op, st, **k):
    r = EW.arm("x", step_, field, v, "base", op, st, **k); return [r[1] if r[1] in ("REFUSED", "RAISED") else "", r[2][-300:], [q.split(":", 1)[1] for q in r[3]]]
def x_low(v): return [q for q in w("entities", "space_setpoint_low_limit_entity", v, {**DUTY, **{k: q for k, q in CTX["tariff"]["options"].items() if "peak" in k}}, {**DUTY_ST, "sensor.lim": "42", "sensor.pw": "4.0", "sensor.dhw": "54"}, prep="tariffp", cycles=6)[2] if "number.sp" in q]
def x_high(v): return w("entities", "space_setpoint_high_limit_entity", v, DUTY, {**DUTY_ST, "sensor.lim": "36"}, cycles=6)
IDLE = {**M_, "dhw_legionella_enabled": False, "heat_pump_switch_entity": "switch.hp"}; IST = {**MS, "switch.hp": "on", "sensor.indoor": "23.0", "sensor.dhw": "54"}
def x_frost(v, field="frost_hold", od="-3"): return [q for q in w("entities", field, v, IDLE, {**IST, "sensor.outdoor": od}, prep="swing", cycles=3)[2] if "switch" in q]
def x_frost_below(v): return x_frost(v, "frost_hold_below_c")
def x_circ(v): return w("building", "space_circulation_pump_entity", v, {k: q for k, q in IDLE.items() if "switch" not in k}, {**IST, "sensor.outdoor": "8", "switch.circ": "on"}, prep="mildswing", cycles=4)[2]
def x_kind(v): return w("building", "mixing_valve_write_target_kind", v, {**M_, **V, "two_zone_mode": "on", "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "lower_floor_temp_entity": "sensor.low"}, {**VS, "sensor.low": "20", "number.valve": "20.5"}, cycles=1)
def x_flowcurve(v):
    e = entry("building", "flow_curve_cop_enabled", v, {"house_heat_loss_coefficient": 0.7, "slab_heat_transfer": 0.6}, {"sensor.outdoor": "-15"}); h, c, d = go(e, {"sensor.outdoor": "-15"})
    return dict(supply=round(c._thermal_model.curve_flow_temp(-15.0), 1), cop=round(float(c._thermal_model.compute_cop(-15.0)), 3), room=round(o.M["room_mean"](d), 2), cost=round(d["predicted_cost"], 2))
SC = {**M_, "scenario_savings_enabled": True, "scenario_source": "template"}
def scen(field, v, tmpl="scaled", src=None):
    """The month row's counterfactual cost after the coordinator's own booking of settled intervals."""
    from heatpump_optimizer import scenario_savings as ss
    st = {**MS, "sensor.alt": raw(1.0), "sensor.alt2": raw(3.0)}; op = {**SC, "scenario_template": tmpl, "scenario_entity": "sensor.alt", "scenario_flat_price": 9.0}
    e = entry("scenario_savings", field, v, op, st); h, c, d = go(e, st, cycles=6, mins=15); now = rig.dt_util.now()
    ln = c._ledger.months["2026-01"]["lines"] if isinstance(c._ledger.months, dict) else {}; return dict(own=round(ln["savings_baseline"]["sek"], 3), scenario=round(ln.get("scenario_baseline", {}).get("sek", 0.0), 3))
def x_sscale(v): return scen("scenario_scale", v)
def x_soff(v): return scen("scenario_offset", v)
def x_sent(v): return scen("scenario_entity", v, "price_entity")
def x_sfac(v): return scen("scenario_currency_factor", v, "price_entity")
def x_ssrc(v): return scen("scenario_source", v)
def x_supply(v, f="house_supply_temp_entity"):
    op = {**M_, "house_flow_meter_entity": "sensor.x_house_flow_meter", "house_supply_temp_entity": "sensor.hs", "house_return_temp_entity": "sensor.hr"}; st = {**MS, "sensor.x_house_flow_meter": "15", "sensor.hs": "40", "sensor.hs2": "48", "sensor.hr": "33", "sensor.hr2": "25"}
    e = entry("entities_metering", f, v, op, st); h, c, d = go(e, st, cycles=2, mins=15); return round(c._learned.flow_bias.house_heat_kw, 2)
def x_return(v): return x_supply(v, "house_return_temp_entity")
def pre(field, v, zone):
    op = {"building_preset_enabled": True, "two_zone_mode": "on", "upper_floor_emitter": "floor", "lower_floor_emitter": "floor"}
    kinds = {f"{zone}_emitter_kinds": ["floor", "radiators", "fan_convectors"]}; form = step(rig.new_flow(rig.BASE_DATA, op)[0], "building_preset"); out = {}
    for k in ("radiators", "floor", "fan_convectors"):
        key, s = find(form, f"{zone}_{k}_size")
        if key is not None: lo, hi = float(s.config["min"]), float(s.config["max"]); out[f"{zone}_{k}_size"] = max(lo, min(hi / 2, {"floor": 50}.get(k, 4 if hi <= 100 else 3000)))
    if field.endswith("kinds"): e = entry("building_preset", field, v, op, {}, extra={k: q for k, q in out.items() if k.split("_", 1)[1][:-5] in (v or [])} if v else None)
    else: e = entry("building_preset", field, out[field] * v, op, {}, extra={**kinds, **{k: q for k, q in out.items() if k != field}})
    h, c, d = go(e, {}); return dict(space=round(o.M["space_kwh"](d), 3), cost=round(d["predicted_cost"], 3), up=round(sum(x or 0 for x in d["horizon"]["upper"]), 2))
for z in ("upper", "lower"):
    globals()[f"x_{z}_kinds"] = lambda v, z=z: pre(f"{z}_emitter_kinds", v, z)
    for k in ("radiators", "floor", "fan_convectors"): globals()[f"x_{z}_{k}"] = lambda v, z=z, k=k: pre(f"{z}_{k}_size", v, z)
def x_pvent(v):
    f = FakeState("1", attributes={"forecast": [{"start": (NOW + timedelta(minutes=15 * i)).isoformat(), "end": (NOW + timedelta(minutes=15 * i + 15)).isoformat(), "value": 5.0} for i in range(120)], "unit": "kW", "kind": "period"}, last_updated=NOW)
    f2 = FakeState("1", attributes={"detailedForecast": [{"period_start": (NOW + timedelta(minutes=30 * i)).isoformat(), "period_end": (NOW + timedelta(minutes=30 * i + 30)).isoformat(), "pv_estimate": 5.0} for i in range(60)]}, last_updated=NOW)
    st = {"sensor.fc": f2}; e = entry("solar_pv", "pv_forecast_entities", v, {"pv_enabled": True, "pv_peak_kw": 8.0}, st); h, c, d = go(e, st); return dict(cost=round(d["predicted_cost"], 2), surplus=sum(1 for q in d["horizon"]["pv_surplus"] if q))
def x_quantile(v):
    e = entry("hot_water_tank", "dhw_quantile_targets_enabled", v, {"dhw_setpoint": 65.0, "dhw_daily_consumption": 60}, {})
    def seed(co):
        ds = co._dhw_learner.draw_stats
        for i in range(16):
            day = NOW - timedelta(days=17 - i)
            for lab, hr in (("06:00-08:30", 7), ("17:00-22:00", 18)): ds.fold(day.replace(hour=hr), lab, 8.0); ds.fold(day.replace(hour=hr + 5), "", 0.0)
    h, c, d = go(e, {}, seed); return dict(dhw=round(o.M["dhw_kwh"](d), 2), tank=round(max(x for x in d["horizon"]["dhw_temp"] if x), 1))
def x_moldmargin(v):
    from heatpump_optimizer import binary_sensor as bs
    st = {"sensor.rh": "78", "sensor.indoor": "19.6"}; e = entry("comfort", "mold_floor_breach_margin", v, {"mold_guard_enabled": True, "indoor_humidity_entity": "sensor.rh"}, st); h, c, d = go(e, st); c.data = d
    K = next(k for n, k in vars(bs).items() if isinstance(k, type) and "Mold" in n); s = K(c, e); return dict(on=s.is_on, attrs=str(s.extra_state_attributes)[:200])
def x_faulttext(v):
    st = {**MS, "sensor.ft": "E12 high pressure", "binary_sensor.f": "on"}; st["sensor.ft"] = FakeState("E12 high pressure", last_updated=NOW)
    e = entry("entities_pump", "heat_pump_fault_text_entities", v, {**M_, "heat_pump_fault_entity": "binary_sensor.f"}, st); h, c, d = go(e, st, cycles=2)
    from heatpump_optimizer import fault_log
    from heatpump_optimizer.entry_config import EntryConfig
    async def run():
        await fault_log.async_setup(h, e, EntryConfig.from_mapping({**e.data, **e.options}), lambda q, **k: asyncio.ensure_future(q)); await asyncio.sleep(0)
    asyncio.run(run()); return str(fault_log.diagnostics_view(e))[:300]
def x_heatermeter(v):
    from heatpump_optimizer import setup_history as sh; import inspect
    e = entry("entities_pump", "heater_on_power_meter", v, M_, MS); s = inspect.getsource(sh); i = s.find("heater_metered"); return dict(stored=e.options.get("heater_on_power_meter"), fn=re.findall(r"def (\w+)", s[:i])[-1])
def x_debug(v):
    from heatpump_optimizer import debugger; import inspect
    e = entry("learning", "debug_collect_enabled", v, {}, {}); h, c = rig.build_coord(e, {}); d = rig.run_cycles(c, 1); c.data = d; e.runtime_data = c; f = debugger.async_setup_debugger
    try: r = f(*[{"hass": h, "entry": e, "coordinator": c, "coord": c}[p] for p in inspect.signature(f).parameters])
    except KeyError as x: return f"ERR {inspect.signature(f)}"
    if inspect.isawaitable(r):
        async def aw(): return await r
        r = asyncio.run(aw())
    return dict(collector=debugger.collector_for(c) is not None)
def x_reset(v, scope="settings"):
    rig.FLOW_STATES = {}; flow, e, h = rig.new_flow(rig.BASE_DATA, {"price_weight": 3.0, "comfort_weight": 9.0}); hh, c = rig.build_coord(e, {}); rig.run_cycles(c, 1); e.runtime_data = c; flow.hass = hh; c._learned.cop_scale = 0.7; c._learned.cop_samples = 50; asyncio.run(c._learned.async_save())
    step(flow, "factory_reset"); r = step(flow, "factory_reset", {"scope": scope, "confirm": v}); return dict(type=r.get("type"), reason=r.get("reason"), price_weight=e.options.get("price_weight"), cop_after_restart=rig.build_coord(e, {})[1]._learned.cop_scale)
def x_scope(v): return x_reset(True, v)
def x_apply(v):
    from heatpump_optimizer import setup_check as sc, setup_history as sh
    async def told(hass, entry): return sc.Evidence(c={}, entity={}, max_kw=5.0, heater_unseen=False, heater_metered=False), sc.LiveFigures()
    ver = tuple(sc.Verdict(rule="r", roles=("heat_pump_power_entity",), state=s, why="", value=3.5, key="heat_pump_max_power") for s in (sc.QUESTION,)) if False else (sc.Verdict("power", ("power",), sc.QUESTION, "", 7.9),); rig.FLOW_STATES = MS
    flow, e, h = rig.new_flow(rig.BASE_DATA, {**M_, "heat_pump_max_power": 5.0})
    states = [n for n in dir(sc) if n.isupper()][:40]
    with mock.patch.object(sh, "async_check_inputs", told), mock.patch.object(sc, "review", lambda *_a, **_k: ver):
        r0 = step(flow, "setup_check"); r1 = step(flow, "setup_check", {}); f = getattr(flow, "async_step_take_over_heat_pump_max_power"); r2 = asyncio.run(f(None)); r3 = asyncio.run(f({"confirm": v}))
    return dict(form=(r0.get("type"), r2.get("type"), r3.get("type")), saved=opts(e, r3).get("heat_pump_max_power"), states=states if r2.get("type") != "form" else "")
def x_orient(v):
    op = {"two_zone_mode": "on"}; rig.FLOW_STATES = {}; flow, e, h = rig.new_flow(rig.BASE_DATA, op); step(flow, "assistant"); r = step(flow, "assistant", {"assistant_answer": json.dumps({"format": "hpo-suggest/1", "items": [{"key": "solar_orientation_factor", "value": v, "reason": "w"}]})})
    ph = str(r.get("description_placeholders"))[-260:]; r = step(flow, "assistant", filled(r)); return dict(saved=opts(e, r).get("solar_orientation_factor"), ph=ph if opts(e, r).get("solar_orientation_factor") is None else "")
def x_fan(v, z="upper"):
    op = {"two_zone_mode": "on", "building_preset_enabled": True, f"{z}_floor_emitter": "radiators", f"{z}_emitter_kinds": ["fan_convectors", "radiators"]}; f1 = step(rig.new_flow(rig.BASE_DATA, op)[0], "building_preset"); flow, e, h = rig.new_flow(rig.BASE_DATA, op)
    r = step(flow, "building_preset", filled(f1) | {**{}}); e = entry("building_preset", f"{z}_emitter_kinds", ["fan_convectors", "radiators"], {k: q for k, q in op.items() if "kinds" not in k}, {}); op = dict(e.options)
    st = {**MS, "binary_sensor.fan": "off"}; rig.FLOW_STATES = st; form = step(rig.new_flow(rig.BASE_DATA, op)[0], "building"); k, s = find(form, f"{z}_fan_entity")
    if k is None: return "ERR not rendered " + str({q: x for q, x in op.items() if "emit" in q})
    e = entry("building", f"{z}_fan_entity", v, {**M_, **op}, st); h, c, d = go(e, st, cycles=3, mins=15); return dict(freeze=d["learner_freeze_reason"], prog=str({q: x.get("waiting_for") for q, x in d["learner_progress"].items()})[:300], n=len(flat(d)), hash=hash(str(sorted(flat(d).items()))) if False else 0)
def x_fanl(v): return x_fan(v, "lower")
X = {"price_entity": (x_price, "sensor.np", "sensor.np2"), "price_vat": (x_vat, 1.0, 1.25), "price_surcharge": (x_sur, 0.0, 0.5), "low_limit": (x_low, None, "sensor.lim"), "high_limit": (x_high, None, "sensor.lim"), "frost": (x_frost, True, False), "frost_below": (x_frost_below, 2, -10),
     "circ": (x_circ, None, "switch.circ"), "valve_kind": (x_kind, "indoor", "flow"), "flow_curve": (x_flowcurve, False, True), "scen_scale": (x_sscale, 1.0, 3.0), "scen_offset": (x_soff, 0.0, 2.0), "scen_entity": (x_sent, "sensor.alt", "sensor.alt2"), "scen_factor": (x_sfac, 1.0, 5.0),
     "scen_source": (x_ssrc, "template", "external_integration"), "house_supply": (x_supply, "sensor.hs", "sensor.hs2"), "house_return": (x_return, "sensor.hr", "sensor.hr2"), "pv_forecast": (x_pvent, None, ["sensor.fc"]), "quantile": (x_quantile, False, True), "mold_margin": (x_moldmargin, 0.1, 3.0),
     "fault_text": (x_faulttext, None, ["sensor.ft"]), "heater_meter": (x_heatermeter, "no", "yes"), "debug": (x_debug, False, True), "reset": (x_reset, False, True), "reset_scope": (x_scope, "learners", "settings"), "apply": (x_apply, False, True), "assistant_orientation": (x_orient, 0.3, 0.8),
     "upper_fan": (x_fan, None, "binary_sensor.fan"), "lower_fan": (x_fanl, None, "binary_sensor.fan"), **{f"{z}_kinds": (globals()[f"x_{z}_kinds"], ["floor"], ["floor", "radiators"]) for z in ("upper", "lower")},
     **{f"{z}_{k}": (globals()[f"x_{z}_{k}"], 1.0, 2.0) for z in ("upper", "lower") for k in ("radiators", "floor", "fan_convectors")}}
L.X = X
def run(n, i): L.X = X; return L.run(n, i)
if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    ns = [n for n in X if "--only" not in sys.argv or re.search(sys.argv[sys.argv.index("--only") + 1], n)]
    with ProcessPoolExecutor(4) as ex: fs = {(n, i): ex.submit(run, n, i) for n in ns for i in (0, 1)}; rs = {k: f.result() for k, f in fs.items()}
    act = 0
    for n in ns: a, b = rs[n, 0], rs[n, 1]; ok = a != b and "ERR" not in str(a)[:4] + str(b)[:4]; act += ok; print("ACTS" if ok else "CHECK", n, X[n][1:], str(a)[:330], "->", str(b)[:330]); print(f"RESULT acts_{n}={int(ok)} bool")
    print(f"RESULT last_acting={act} count"); print(f"RESULT rows={len(ns)} count"); print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
