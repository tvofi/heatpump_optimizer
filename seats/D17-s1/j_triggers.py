"""D17-s1 j_triggers: options that act only on a named event or state: that state built, the option at two values.

METRIC: per option, the number of observable keys (published data, writes, issues) that differ between its two values
once its documented trigger holds; 0 = the option does nothing in the state it is for.
RUN: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/j_triggers.py [--only re]
NULL CONTROL: the same option without its trigger is SILENT in b_sweep.py. PERTURBATION: --blind (option dropped): 0.
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rig, asyncio, re, traceback
from datetime import datetime, timedelta, timezone
from concurrent.futures import ProcessPoolExecutor
from ctx import METER as M_, METER_ST as MS, VALVE as V, VALVE_ST as VS, WOOD as W, WOOD_ST as WS, CTX
from b_sweep import flat, diff, VOL
from homeassistant.helpers import issue_registry as ir, storage
import d_oracle as o
NOW = rig.NOW
def tab(*rows): return lambda i: next(({**r} for n, r in reversed(rows) if i >= n), {})
def mild(co):
    for w in co._weather_forecast: w["temperature"] = 9.0
def seq(*fs):
    def g(co):
        for f in fs: f(co)
    return g
def setp(path, val):
    def g(co):
        obj = co; ps = path.split(".")
        for p in ps[:-1]: obj = getattr(obj, p)
        assert hasattr(obj, ps[-1]), (path, [a for a in dir(obj) if not a.startswith("__")]); setattr(obj, ps[-1], val)
    return g
def T(*a, **k): return a, k
WATER = {**M_, "wood_furnace_enabled": True}
A = {
 "flow_curve_cold": T("building", "flow_curve_cop_enabled", False, True, {**M_, "lower_floor_emitter": "radiators"}, {**MS, "sensor.outdoor": "-12"}, lambda co: [w.update(temperature=-12.0) for w in co._weather_forecast]),
 "flow_curve_plain": T("building", "flow_curve_cop_enabled", False, True, {}, {}),
 "hybrid_dhw": T("building", "hybrid_source_owns_dhw", False, True, CTX["hybrid"]["options"], CTX["hybrid"]["states"]),
 "scen_scale": T("scenario_savings", "scenario_scale", 1.0, 3.0, {**M_, "scenario_savings_enabled": True, "scenario_source": "template", "scenario_template": "scaled"}, MS, cycles=3),
 "scen_offset": T("scenario_savings", "scenario_offset", 0.0, 1.0, {**M_, "scenario_savings_enabled": True, "scenario_source": "template", "scenario_template": "scaled"}, MS, cycles=3),
 "scen_entity": T("scenario_savings", "scenario_entity", "sensor.alt", "sensor.alt2", {**M_, "scenario_savings_enabled": True, "scenario_source": "template", "scenario_template": "price_entity", "scenario_entity": "sensor.alt"}, MS, cycles=3, alt=True),
 "scen_factor": T("scenario_savings", "scenario_currency_factor", 1.0, 3.0, {**M_, "scenario_savings_enabled": True, "scenario_source": "template", "scenario_template": "price_entity", "scenario_entity": "sensor.alt"}, MS, cycles=3, alt=True),
 "scen_source": T("scenario_savings", "scenario_source", "template", "external_integration", {**M_, "scenario_savings_enabled": True, "scenario_template": "flat", "scenario_flat_price": 2.0, "scenario_entity": "sensor.alt"}, MS, cycles=3, alt=True),
 "cop_map": T("thermal_model", "heat_pump_cop_map", "", "-15 -5 5\n35 2.0 2.4 3.0\n50 1.5 1.8 2.2", {}, {}),
 "cop_map_defrost": T("thermal_model", "heat_pump_cop_map_includes_defrost", True, False, {"heat_pump_cop_map": "-15 -5 5\n35 2.0 2.4 3.0\n50 1.5 1.8 2.2"}, {"sensor.outdoor": "1.0"}, lambda co: [w.update(temperature=0.0, humidity=95.0) for w in co._weather_forecast], defrost=True),
 "rated_a": T("building", "room_source_a_rated_kw", 1.0, 6.0, {"room_source_a_kind": "electric-panel", "room_source_a_flag_entity": "binary_sensor.fire"}, {"binary_sensor.fire": "on"}, cycles=2),
 "rated_b": T("building", "room_source_b_rated_kw", 1.0, 6.0, {"room_source_b_kind": "electric-panel", "room_source_b_flag_entity": "binary_sensor.fire"}, {"binary_sensor.fire": "on"}, cycles=2),
 "house_flow": T("entities_metering", "house_flow_meter_entity", None, "sensor.x_house_flow_meter", {**M_}, {**MS, "sensor.x_house_flow_meter": "15", "sensor.hs": "40", "sensor.hr": "33"}, mild, cycles=3, extra={"house_supply_temp_entity": "sensor.hs", "house_return_temp_entity": "sensor.hr"}),
 "house_supply": T("entities_metering", "house_supply_temp_entity", "sensor.hs", "sensor.hs2", {**M_, "house_flow_meter_entity": "sensor.x_house_flow_meter", "house_supply_temp_entity": "sensor.hs", "house_return_temp_entity": "sensor.hr"}, {**MS, "sensor.x_house_flow_meter": "15", "sensor.hs": "40", "sensor.hs2": "48", "sensor.hr": "33"}, cycles=3),
 "house_return": T("entities_metering", "house_return_temp_entity", "sensor.hr", "sensor.hr2", {**M_, "house_flow_meter_entity": "sensor.x_house_flow_meter", "house_supply_temp_entity": "sensor.hs", "house_return_temp_entity": "sensor.hr"}, {**MS, "sensor.x_house_flow_meter": "15", "sensor.hs": "40", "sensor.hr2": "25", "sensor.hr": "33"}, cycles=3),
 "pump_return": T("entities_pump", "heat_pump_return_temp_entity", None, "sensor.ret", {k: v for k, v in M_.items() if "return" not in k and "thermal" not in k} | {"flow_meter_entity": "sensor.x_flow_meter"}, {**MS, "sensor.x_flow_meter": "20"}, cycles=3),
 "elastic": T("hot_water_tank", "dhw_elastic_legionella_enabled", False, True, M_, {**MS, "sensor.dhw": "50"}, seq(o.swing, lambda co: setattr(co._legionella, "last_cycle", NOW - timedelta(days=5, hours=12)))),
 "elastic_min": T("hot_water_tank", "dhw_legionella_min_interval_days", 5, 6.9, {**M_, "dhw_elastic_legionella_enabled": True}, {**MS, "sensor.dhw": "50"}, seq(o.swing, lambda co: setattr(co._legionella, "last_cycle", NOW - timedelta(days=5, hours=12)))),
 "free_disinf": T("hot_water_tank", "dhw_free_disinfection_enabled", False, True, M_, {**MS, "sensor.pw": "0.0", "sensor.th": "0.0"}, lambda co: setattr(co._legionella, "last_cycle", NOW - timedelta(days=3)), cycles=6, mins=15, dyn=tab((0, {"sensor.dhw": "50"}), (1, {"sensor.dhw": "64"}))),
 "stale_dog": T("learning", "staleness_watchdog_enabled", True, False, M_, MS, cycles=1, age=30),
 "stale_scale": T("learning", "staleness_max_age_scale", 1.0, 5.0, M_, MS, cycles=1, age=8),
 "margins": T("tuning", "confidence_margins_enabled", False, True, {}, {}, o.swing, cycles=6, mins=30, dyn=lambda i: {"sensor.indoor": str(21 + (1.2 if i % 2 else -0.8))}),
 "tiles": T("tuning", "price_tiles_enabled", False, True, {}, {}, cycles=3),
 "curve_learn": T("learning_features", "curve_learning_enabled", False, True, CTX["curve"]["options"], CTX["curve"]["states"], setp("_learned.curve_learner.bias", -1.5)),
 "window_relax": T("learning_features", "open_window_relax_enabled", False, True, {"comfort_weight": 1.0}, {}, seq(o.PREP["coast"], setp("_learned.vent_cusum.tripped", True))),
 "outage": T("learning_features", "outage_recovery_enabled", False, True, {**M_, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 100.0}, MS, cycles=3, mins=300),
 "ext_entity": T("building", "external_heat_entity", None, "binary_sensor.stove", {**M_, **W, "external_heat_detection_enabled": True}, {**WS, "binary_sensor.stove": "on"}, cycles=3, mins=15),
 "ext_detect": T("building", "external_heat_detection_enabled", False, True, {**M_, **W}, {**WS, "sensor.pw": "0.0", "sensor.th": "0.0"}, cycles=5, mins=15, dyn=lambda i: {"sensor.dhw": str(40 + 3 * i), "sensor.buf": str(40 + 4 * i), "sensor.wt": str(60 + 5 * i), "sensor.wb": str(50 + 5 * i)}),
 "ext_rise": T("building", "external_heat_min_rise", 1.0, 8.0, {**M_, **W, "external_heat_detection_enabled": True}, {**WS, "sensor.pw": "0.0", "sensor.th": "0.0"}, cycles=5, mins=15, dyn=lambda i: {"sensor.dhw": str(40 + 1.0 * i), "sensor.buf": str(40 + 1.5 * i), "sensor.wt": str(60 + 1.5 * i), "sensor.wb": str(50 + 1.5 * i)}),
 "ext_decay": T("building", "external_heat_decay_minutes", 15, 240, {**M_, **W, "external_heat_detection_enabled": True, "external_heat_entity": "binary_sensor.stove"}, {**WS, "binary_sensor.stove": "on"}, cycles=6, mins=15, dyn=tab((0, {"binary_sensor.stove": "on"}), (3, {"binary_sensor.stove": "off"}))),
 "wood_lead": T("building", "wood_lighting_lead_minutes", 0, 180, {**M_, **W}, WS, o.swing, cycles=2),
 "outlet_valve": T("building", "valve_outlet_temp_entity", None, "sensor.out", {**M_, **V}, {**VS, "sensor.out": "33"}, cycles=4, mins=15, dyn=lambda i: {"sensor.buf": str(48 - 2 * i)}),
 "outlet_wood": T("building", "valve_outlet_temp_entity", None, "sensor.out", {**M_, **W, "external_heat_detection_enabled": True, "external_heat_entity": "binary_sensor.stove"}, {**WS, "sensor.out": "60", "binary_sensor.stove": "on"}, cycles=3),
 "contract": T("grid_fees", "contract_fixed_price", 0.0, 1.5, M_, MS, cycles=3),
 "cop_learn": T("thermal_model", "cop_learning_enabled", True, False, M_, {**MS, "sensor.outdoor": "9.0"}, cycles=4, mins=15),
 "topic_state": T("heat_curve", "ecl110_state_topic", "", "ecl/state", CTX["mqtt"]["options"], {}),
 "peak_guard": T("grid_connection", "peak_guard_enabled", False, True, {**M_, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 100.0, "heat_curve_displace_entity": "number.curve"}, {**MS, "sensor.house": "9.0", "number.curve": "0"}, o.PREP["tariffp"], cycles=4, mins=5, guard=True),
 "peak_margin": T("grid_connection", "peak_guard_margin_kw", 0.0, 3.0, {**M_, "peak_guard_enabled": True, "peak_tariff_enabled": True, "peak_tariff_price_per_kw": 100.0, "heat_curve_displace_entity": "number.curve"}, {**MS, "sensor.house": "2.0", "number.curve": "0"}, o.PREP["tariffp"], cycles=4, mins=5, guard=True),
 "sees_dhw": T("entities_metering", "heat_meter_sees_dhw", False, True, {**M_, "heat_pump_mode_entity": "select.mode"}, {**MS, "sensor.outdoor": "9.0", "select.mode": "Hot water"}, cycles=5, mins=15, dyn=lambda i: {"sensor.dhw": str(40 + i)}),
 "cop_sees_dhw": T("entities_metering", "heat_pump_cop_sees_dhw", False, True, {**M_, "heat_pump_cop_entity": "sensor.x_heat_pump_cop", "heat_pump_mode_entity": "select.mode"}, {**MS, "sensor.outdoor": "9.0", "sensor.x_heat_pump_cop": "3.1", "select.mode": "Hot water"}, cycles=5, mins=15, dyn=lambda i: {"sensor.dhw": str(40 + i)}),
}
def arm(name, which):
    (step, field, a, b, opts, states, *rest), k = A[name]; prep = rest[0] if rest else None; v = (a, b)[which]
    try:
        st = dict(states); rig.FLOW_STATES = {**st, **({"sensor.alt": "1"} if k.get("alt") else {})}
        if k.get("alt"):
            mk = lambda p: rig.FakeState(str(p), attributes={"unit_of_measurement": "SEK/kWh", "raw_today": [{"start": (NOW.replace(hour=0) + timedelta(hours=h)).isoformat(), "end": (NOW.replace(hour=0) + timedelta(hours=h + 1)).isoformat(), "value": p} for h in range(24)]})
            st.update({"sensor.alt": mk(1.0), "sensor.alt2": mk(2.5)}); rig.FLOW_STATES = st
        res, e = asyncio.run(rig.save_option(step, field if v is not None else None, v, rig.BASE_DATA, opts, extra=k.get("extra") if v is not None else None))
        if res.get("errors"): return "REFUSED " + repr(res["errors"]), None, None
        if "--blind" in sys.argv: e.options = dict(opts)
        storage._reset_store_disk(); h, c = rig.build_coord(e, st)
        if prep: prep(c)
        if k.get("defrost"):
            for n in ("scale", "derate"): pass
        if k.get("guard"): asyncio.run(c._async_setup_peak_guard()) if asyncio.iscoroutinefunction(c._async_setup_peak_guard) else c._async_setup_peak_guard()
        for i in range(k.get("cycles", 1)):
            t = NOW + timedelta(minutes=k.get("mins", 30) * i); rig.dt_util.freeze(t); c._prices = c._prices if prep else rig.prices(t) if i == 0 else c._prices
            for q, val in {**rig.BASE_STATES, **st, **(k["dyn"](i) if "dyn" in k else {})}.items():
                if i or k.get("age") or "dyn" in k: h.states.set(q, rig.as_state(q, val, t - timedelta(hours=k.get("age", 0))))
            if k.get("guard") and hasattr(c, "_peak_guard_tick"): c._peak_guard_tick(t)
            d = rig.run_cycles(c, 1)
        s = {f"data.{q}": x for q, x in flat(d).items() if not VOL.search(q)}
        s["writes"] = repr(h.services.calls); s["issues"] = repr(sorted(map(str, getattr(ir.async_get(h), "issues", {}))))
        return "ok", s, {m: round(o.M[m](d), 3) for m in ("space_kwh", "dhw_kwh", "cost", "room_min", "tank_max")}
    except Exception as x: return f"RAISED {type(x).__name__}: {x} " + traceback.format_exc()[-220:], None, None
if __name__ == "__main__":
    names = [n for n in A if "--only" not in sys.argv or re.search(sys.argv[sys.argv.index("--only") + 1], n)]
    with ProcessPoolExecutor(4) as ex: fs = {(n, w): ex.submit(arm, n, w) for n in names for w in (0, 1)}; rs = {q: f.result() for q, f in fs.items()}
    acts = 0
    for n in names:
        (e0, s0, m0), (e1, s1, m1) = rs[n, 0], rs[n, 1]
        if s0 is None or s1 is None: print("ERR ", n, (e0 if s0 is None else e1)[:420]); continue
        f = A[n][0][1]; df = diff(s0, s1, f); acts += bool(df)
        print("ACTS" if df else "NONE", n, len(df), [q for q in df][:7], {q: (m0[q], m1[q]) for q in m0 if m0[q] != m1[q]}); print(f"RESULT keys_{n}={len(df)} count")
    print(f"RESULT acting={acts} count"); print(f"RESULT rows={len(names)} count"); print(f"RESULT thread_factor={rig.thread_factor()}"); print(f"RESULT load1={rig.load1()}")
