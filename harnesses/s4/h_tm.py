"""D5-s4-15: thermal_model.py, one executed check per unit."""
from h_lib import *
import math, re, types, inspect, dataclasses, datetime as dt, numpy as np
F = "thermal_model.py"
tm = mod("thermal_model"); c = mod("const"); NS = types.SimpleNamespace
S = lambda q=None: src(F, q)
P = tm.ThermalParameters
def c1():
    """CALL effective_heat_loss_coefficient at 0.5 mm/h with rain multiplier 1.2"""
    p = P(); p.rain_heat_loss_multiplier = 1.2; p.wind_sensitivity = 0.0; m = tm.ThermalModel(p)
    a = m.effective_heat_loss_coefficient(1.0, 0.0, 0.0); b = m.effective_heat_loss_coefficient(1.0, 0.0, 0.5)
    return abs(b / a - 1.2) > 0.01, f"factor at 0.5 mm/h = {b / a:.4f} (multiplier 1.2)"
def c1515():
    """CALL declared_modulation with junk modulation and clamp true"""
    g = tm.declared_modulation({"compressor_modulation": "junk", "clamp_planned_levels": True})
    return g is not None, f"declared_modulation(junk, clamp=True) = {g}"
def c1547():
    """CALL flow_setpoint_driven with each flow unit"""
    units = [getattr(c, n) for n in dir(c) if n.startswith("SPACE_SETPOINT_UNIT_") and isinstance(getattr(c, n), str)]
    got = {}
    for u in units:
        cfg = {"space_setpoint_entity": "number.x", "space_setpoint_unit": u, "pump_duty_control": "control"}
        for k in dir(c):
            pass
        cfg = {c.CONF_SPACE_SETPOINT_ENTITY: "number.x", c.CONF_SPACE_SETPOINT_UNIT: u, c.CONF_PUMP_DUTY_MODE: c.PUMP_DUTY_MODE_CONTROL} if hasattr(c, "CONF_PUMP_DUTY_MODE") else cfg
        got[u] = tm.flow_setpoint_driven(cfg)
    b = S("flow_setpoint_driven")
    return "RETURN" in b.upper() or "WATER" in b.upper(), f"body: {b.splitlines()[-4:]}; per unit {got}"
def c1819():
    """import FLOW_INLET_KEYS: the ladder's order"""
    k = mod("flow_anchor").FLOW_INLET_KEYS
    return k[0] == c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY and k[1] == c.CONF_BUFFER_TANK_TEMP_ENTITY and "mixing" not in src("pump_arbiter.py", "_flow_inlet_c"), f"ladder {k}; no valve condition in _flow_inlet_c"
def c2034():
    """count caller functions of is_sunlit_interval"""
    n = sorted({(f, fn) for f, fn, _ in calls("is_sunlit_interval")})
    return len(n) != 4, f"{len(n)} caller functions: {n}"
def c2690():
    """callers of power_for_heat_per_cop_kw"""
    n = sorted({(f, fn) for f, fn, _ in calls("power_for_heat_per_cop_kw")})
    return any(f == "coordinator.py" for f, _ in n), f"callers {n}"
def c2768():
    """CALL saturation_vapor_pressure vs NIST steam table (73.85 hPa at 40 C, 42.47 at 30 C, 6.11 at 0)"""
    e = {t: tm.saturation_vapor_pressure(t) for t in (0, 30, 40)}; ref = {0: 6.112, 30: 42.47, 40: 73.85}
    err = {t: round(e[t] - ref[t], 3) for t in e}
    return max(abs(v) for v in err.values()) > 0.09, f"error hPa {err}"
def c2818():
    """CALL wood_share in region 2"""
    fn = tm.wood_share; a = list(inspect.signature(fn).parameters)
    kw = dict(wood_temp=35.0, hp_temp=55.0, flow_set=45.0, floor_temp=20.0)
    v = fn(**{k: kw[k] for k in a if k in kw}); fw = (55 - 45) / (55 - 35)
    return abs(v - fw) > 0.01, f"share {v:.3f} vs f_w {fw:.3f}; params {a}"
def c2923():
    """does the savings baseline call dhw_coil_draw_reduction"""
    n = sorted({(f, fn) for f, fn, _ in calls("dhw_coil_draw_reduction")})
    return not any("baseline" in fn for _, fn in n), f"callers {n}"
def _writes():
    got = []
    for f in prodfiles():
        if f == F: continue
        for n in ast.walk(ast.parse(text(f))):
            for t in (n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AugAssign) else []):
                if isinstance(t, ast.Attribute) and t.attr in P.__dataclass_fields__ and re.search(r"(params|_thermal_params|\bp)$", ast.unparse(t.value)):
                    got.append((f, n.lineno, ast.unparse(t)))
    return got
def c664():
    """ast: attribute writes to ThermalParameters fields outside thermal_model; _publish_params uses replace"""
    w = _writes(); r = "replace(" in src("coordinator.py", "_publish_params")
    return not any(f == "coordinator.py" for f, *_ in w) and r, f"in-place writes: {w[:5]}; _publish_params replaces: {r}"
def c3581():
    """callers of dhw_hold_hours in the planner"""
    n = sorted({(f, fn) for f, fn, _ in calls("dhw_hold_hours")})
    return "max_lead_steps" in src("dhw_planner.py") and any(f == "dhw_planner.py" for f, _ in n), f"callers {n}; max_lead_steps derived in planner"
def c4201():
    """CALL _substeps_and_loss: the buffer row does not move when the buffer's standing loss is huge"""
    res = []
    for rate in (0.1, 50.0):
        p = P(); p.two_zone_enabled = True; p.mixing_valve_mode = "manual"; p.buffer_cooling_rate = rate
        res.append(tm.ThermalModel(p)._substeps_and_loss(0.0, 0.0, 0.25)[0])
    b = S("ThermalModel._substeps_and_loss")
    return "buffer_tank_heat_loss_coefficient" not in b and "wood" not in b, f"n_sub at buffer cooling rate 0.1/50: {res}; no standing loss or wood row in the count"
def c245():
    """count clamp() call sites in production"""
    n = sorted({(f, fn) for f, fn, _ in calls("clamp")})
    return n == [(F, "__post_init__")], f"clamp() callers {n}"
def c344():
    """CALL from_config with only the wood tank BOTTOM entity and the furnace on"""
    base = {c.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.b", c.CONF_WOOD_TANK_VOLUME: 500}
    for k in dir(c):
        if k in ("CONF_WOOD_FURNACE_ENABLED", "CONF_WOOD_FURNACE_ENTITY", "CONF_WOOD_BOILER_ENABLED", "CONF_WOOD_FURNACE_TEMP_ENTITY", "CONF_WOOD_FURNACE_ACTIVE_ENTITY"):
            base[getattr(c, k)] = True if k.endswith("ENABLED") else "sensor.f"
    p = P.from_config(base)
    return p.wood_tank_configured, f"wood_tank_configured={p.wood_tank_configured} with only the bottom entity"
def c577():
    """coordinator: counter-only installs fold COP (comment at the fold site's caller)"""
    b = src("coordinator.py"); m = "coord._measured_power is not None else MeasuredCop.judge_floor" in b
    folds = "coord._fold_cop_evidence(close.asked_kw, close.elec_kw, close.heat_kw" in b
    return m and folds, "span close folds COP evidence with _measured_power None (counter deltas)"
def c587():
    """does a per-step humidity array flow through the walks"""
    n = S().count("_step_humidity(humidity, i)")
    return n >= 2 and "def _step_humidity" in S(), f"_step_humidity(humidity, i) used at {n} walk sites"
def c722():
    """ast: inline floors max(<param>, const) in optimizer"""
    got = []
    for f in ("optimizer.py",):
        for n in ast.walk(ast.parse(text(f))):
            if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "max" and len(n.args) == 2:
                a = [ast.unparse(x) for x in n.args]
                if any(x.endswith(("heat_loss_coefficient", "min_electrical_power")) for x in a) and any(isinstance(x, ast.Constant) for x in n.args):
                    got.append((f, n.lineno, ast.unparse(n)))
    return bool(got), f"{got}"
def c784():
    """same ast write search"""
    w = _writes()
    return not any(f == "coordinator.py" for f, *_ in w), f"coordinator in-place parameter writes: {[x for x in w if x[0] == 'coordinator.py']}"
def c1504():
    """CALL probe_install with an electric counter and an estimated power entity, no heat counter"""
    cfg = {c.CONF_ENERGY_ENTITY: "sensor.energy", c.CONF_POWER_ENTITY: "sensor.p_estimated", c.CONF_POWER_SOURCE: c.METER_SOURCE_ESTIMATE}
    cap = tm.probe_install(cfg)
    return cap.electric_counter and cap.cop_estimated, f"electric_counter={cap.electric_counter} cop_estimated={cap.cop_estimated}"
def c1574():
    """const defines CONF_FLOW_METER_ENTITY and feedback_gaps({}) offers it"""
    g = tm.feedback_gaps({})
    return hasattr(c, "CONF_FLOW_METER_ENTITY") and any(x.get("class", x.get("sensor")) == "flow" or "flow" in str(x) for x in g), f"{g}"
def c2054():
    """CALL a two-zone step: room_temperature vs upper and lower"""
    p = P(); p.two_zone_enabled = True; m = tm.ThermalModel(p)
    s = tm.ThermalState(room_temperature=21, slab_temperature=30, upper_floor_temperature=24, lower_floor_temperature=18)
    r = m.simulate_step(s, 0.0, 0.0, 0.0, 0.0)
    return abs(r.room_temperature - r.upper_floor_temperature) > 0.1, f"room={r.room_temperature:.3f} upper={r.upper_floor_temperature:.3f} lower={r.lower_floor_temperature:.3f}"
def c3931():
    """CALL two_tank_coupling_kw with joined tanks and pump heat: flux into wood"""
    v = mod("valve_store"); p = P(); p.tank_coupling = c.TANK_COUPLING_JOINED; p.pump_inlet = c.PUMP_INLET_JOINING_PIPE
    a = v.two_tank_coupling_kw(p, 0.0, 50.0, 30.0, (0.6, 0.6), 0.25); b = v.two_tank_coupling_kw(p, 8.0, 50.0, 30.0, (0.6, 0.6), 0.25)
    used = "two_tank_coupling_kw(" in S("ThermalModel._simulate_step_two_zone")
    return used and float(b) != float(a), f"coupling flux at pump heat 0 kW: {a}, 8 kW: {b}"
def c4069():
    """CALL _substeps_and_loss on a default 35 L buffer behind a throttling valve"""
    p = P(); p.mixing_valve_mode = "manual"; n = tm.ThermalModel(p)._substeps_and_loss(0.0, 0.0, 0.25)[0]
    return n > 1, f"n_sub={n} at volume {p.buffer_tank_volume} L"
def c4393():
    """CALL _derate_factor: returns a float"""
    p = P(); p.defrost_derate = NS(factor=lambda o, h: 0.9); m = tm.ThermalModel(p); v = m._derate_factor(0.0, 90.0)
    return not isinstance(v, np.ndarray), f"_derate_factor -> {type(v).__name__}"
def c4709():
    """CALL dataclasses.astuple on a WeatherSeries: is the array the same object"""
    z = np.zeros(4); w = tm.WeatherSeries(outdoor_temps=z, wind_speeds=z, precipitation=z, solar_radiation=z) if hasattr(tm, "WeatherSeries") else mod("optimizer").WeatherSeries(outdoor_temps=z, wind_speeds=z, precipitation=z, solar_radiation=z)
    t = dataclasses.astuple(w)
    return t[0] is not z, f"same object: {t[0] is z}"
run("D5-s4-15", F, [
 (1, "Rain effect: U_eff = U_base * rain_multiplier when raining", c1),
 (1515, "any other value of either is undeclared", c1515),
 (1547, "Control duty, the flow unit, and a plan that does not write", c1547),
 (1819, "The measured inlet (the buffer tank behind a mixing valve, else the return)", c1819),
 (2034, "One question, four readers", c2034),
 (2690, "takes it through the three functions below and nowhere else", c2690),
 (2768, "good to a few hundredths of a hPa across the -40..+50 °C span", c2768),
 (2818, "the model reproduces exactly the blend fraction", c2818),
 (2923, "Pure and module-level so the savings baseline prices the same coil the simulation runs", c2923),
 (664, "anything else mutating the parameters in place, which the coordinator does", c664),
 (3581, "the cost planner itself does not need a lead-time cap", c3581),
 (4201, "where a_ii is its total conductance -- loss plus every coupling", c4201),
 (245, "Attribute # writes after construction (the set_thermal_parameters service) call # clamp again", c245),
 (344, "Whether a wood-tank probe is configured (CONF_WOOD_TANK_TOP_ENTITY)", c344),
 (577, "only when # a measured power entity makes real efficiency observable", c577),
 (587, "Threading a per-step array through the whole simulation", c587),
 (722, "Every positive floor on a parameter lives here, once", c722),
 (784, "keeps the learner's and the #: coordinator's in-place writes visible", c784),
 (1504, "a counter outranks the entity on its side, and is read as metered", c1504),
 (1574, "which is how the #: water mass-flow meter waits for its config key", c1574),
 (2054, "upper floor temp in two-zone", c2054),
 (3931, "nothing the optimizer commands charges that tank", c3931),
 (4069, "for every sane configuration; the fixtures prove it", c4069),
 (4393, "optional batch-mode factors (defrate, Carnot)", c4393),
 (4709, "astuple: the arrays by reference", c4709),
])
