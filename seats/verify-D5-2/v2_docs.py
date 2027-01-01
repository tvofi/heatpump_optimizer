#!/usr/bin/env python3
"""V2 for D5-s2-01, -02, -04, -05, -68: each document statement against the production code, by this verifier's own check.
Metric: statements for which MY check, run on the live tree, returns a value the full sentence (its paragraph read) excludes.
Run from the tree root: PYTHONPATH=tests/hastub:custom_components:tests python3 <this file>"""
import ast, json, re, sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace as NS
sys.path[:0] = ["custom_components", "tests/hastub", "tests"]
import numpy as np
from heatpump_optimizer import (const, assistant_flow, entry_config, flow_anchor, thermal_model as tm, coordinator, rooms, external_heat as eh,
                                fuse_advisor, duty_switch, running_signal, pump_arbiter, sysid, heat_curve, topology)
C = Path("custom_components/heatpump_optimizer"); S = lambda f: (C / f).read_text(encoding="utf-8")
def func(f, name): return next(n for n in ast.walk(ast.parse(S(f))) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == name)
def calls(f, name):
    """Names called in a function, docstring-free (an AST walk, not a text search)."""
    return [getattr(n.func, "attr", getattr(n.func, "id", "")) for n in ast.walk(func(f, name)) if isinstance(n, ast.Call)]
ROWS = []
def row(i, what, fn, contradicts):
    try: v = fn(); bad = bool(contradicts(v))
    except Exception as e: v, bad = f"ERROR {type(e).__name__}: {e}", None
    ROWS.append((i, bad)); print(f"{i}\t{'CONTRADICTED' if bad else 'UNDECIDED' if bad is None else 'holds'}\t{what}\t{v}")

# --- README (01)
def conditional_entities():
    names = json.loads((C / "translations/en.json").read_text())["entity"]
    flat = {v["name"] for p in ("sensor", "switch") for v in names[p].values() if "name" in v}
    t = " ".join(Path("README.md").read_text().split()).split("Eight more exist only")[1].split("(a hybrid second heat source)")[0]
    t = t.replace("Second Heat Source Status sensor with the Second Heat Source and", "Second Heat Source Status | Second Heat Source |")
    want = ["Room Average Temperature", "Room Temperature Spread", "Room Separability", "Pump Duty Step", "Slab Temperature, Upper Floor", "Second Heat Source Status", "Second Heat Source |", "Second Heat Source Manual Control"]
    found = [w for w in want if w in t and any(n.startswith(w.rstrip(" |")) for n in flat)]
    print("   entity names:", sorted(n for n in flat if re.search("Slab Temp|Upper Floor", n)))
    return len(found)
row("01a", "'Eight more exist': entities the sentence names, matched to the translated names", conditional_entities, lambda v: v != 8)
row("01b", "'one sensor is set as both' notice: a live issue key return_sensor_shared", lambda: ("return_sensor_shared" in json.loads(S("strings.json")).get("issues", {})), lambda v: not v)
row("01c", "'a few writes a day': default cap and range", lambda: (const.DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY, const.HEAT_CURVE_PERSISTENT_WRITES_PER_DAY_RANGE), lambda v: v[0] > 5)
row("01d", "'the one field ... will not proceed without': Required calls on the price source's page", lambda: calls("config_flow.py", "_price_page").count("Required"), lambda v: v > 0)
# --- configuration (02)
def unchanged_form():
    items = [NS(key="wind_sensitivity", value=0.05), NS(key="heated_area", value=180.0)]
    return assistant_flow._approved_changes({i.key: i.value for i in items}, items, {"wind_sensitivity": 0.03, "heated_area": 140.0}, lambda a, b: a == b)
row("02a", "review form submitted unchanged 'writes nothing'", unchanged_form, lambda v: v)
row("02b", "Set-up check is 'read-only': config-entry writes its steps can make", lambda: sum("async_update_entry" in calls("setup_page.py", n.name) for n in ast.walk(ast.parse(S("setup_page.py"))) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))), lambda v: v)
row("02c", "'toward 35 C when no return sensor': inlet a buffer probe alone gives", lambda: [k for k in flow_anchor.FLOW_INLET_KEYS if k != const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY], lambda v: v)
row("02d", "'at least 5 K below the ceiling' with the lift option at 10 K and at 2 K", lambda: [tm.start_flow_min_lift_k({const.CONF_FLOW_MIN_LIFT_K: x}) for x in (10.0, 2.0, 5.0)], lambda v: v[0] != 5.0)
def experiment_duty():
    f = func("pump_arbiter.py", "_planned_duty")
    b = next(n for n in ast.walk(f) if isinstance(n, ast.If) and ast.unparse(n.test) == "experiment is not None")
    return ast.unparse(b.body[0])
row("02e", "an experiment 'gets the fallback row' (None)", experiment_duty, lambda v: v != "return None")
row("02f", "turning off: 'not even the fallback row': calls of the mode-off hook / of the release", lambda: ("async_restore" in calls("off_restore.py", "async_mode_change"), "baseline_row" in calls("pump_arbiter.py", "_release_row")), lambda v: all(v))
def level():
    r = [rooms.RoomReading(entity_id=f"climate.{i}", temperature_c=t, target_c=21.0, hvac_mode="heat") for i, t in enumerate((15.0, 16.0, 17.0))]
    now = datetime.now(timezone.utc)
    return [coordinator.house_level(NS(ok=ok, value=v), r, None, False, now, 22.0) for ok, v in ((False, None), (True, 20.5))]
row("02g", "'uses the rooms only with the setting below': level with [no indoor, indoor 20.5], lift unset, rooms 15-17, held 22", level, lambda v: v[0] not in (22.0,))
row("02h", "switch names the second source adds", lambda: [v["name"] for k, v in json.loads(S("translations/en.json"))["entity"]["switch"].items() if k.startswith("hybrid")], lambda v: "Manual Control" not in v)
row("02i", "'value x VAT': the multiplier at 0 / 0.5", lambda: [entry_config.EntryConfig.from_mapping({const.CONF_PRICE_VAT: x}).price_vat for x in (0.0, 0.5)], lambda v: v[0] != 0.0)
row("02j", "'if nothing is found, nothing is written at all': saving calls in the refusal", lambda: calls("config_flow.py", "_prefill_refused").count("_save_or_menu"), lambda v: v)
def caps():
    out = []
    for floor in (None, 4.0):
        p = tm.ThermalParameters(max_electrical_power=6.0, min_electrical_power=4.0)
        me = NS(_config=NS(capacity_curve_enabled=True), _thermal_params=p, _thermal_model=tm.ThermalModel(p), _learned=NS(capacity_envelope={0: (1.0, 999)})); me._ctx = me
        out.append(float(coordinator.HeatPumpOptimizerCoordinator._capacity_caps(me, np.array([1.0]), run_floor_kw=floor)[0]))
    return out
row("02k", "on/off pump, minimum 4 kW: the ceiling without / with the run floor the caller passes for it", caps, lambda v: v[1] >= 4.0 > v[0])
row("02l", "'on every layout the heat pump also feeds the hot water tank directly': source on a one-store plant", lambda: re.findall(r'"dhw_source": ("combi" if p\.one_store else "tank")', S("topology.py")), lambda v: v)
# --- how it works (04)
row("04a", "'perturbed by one kWh'", lambda: float(re.search(r"^\s+kwh = ([\d.]+)", Path("docs/img/model/make_model_figures.py").read_text(), re.M)[1]), lambda v: v != 1.0)
row("04b", "external clamp 'without draw relief': q_draw in the allowance", lambda: len([n for n in ast.walk(func("dhw_planner.py", "_clamp_dhw_to_capacity")) if isinstance(n, ast.Name) and n.id == "q_draw" and isinstance(n.ctx, ast.Load)]), lambda v: v)
row("04c", "draw quantiles 'weekdays and weekends separately': day-type names in the store", lambda: len(re.findall("week(?:end|day)", S("dhw_draws.py"))), lambda v: v == 0)
row("04d", "hot top over cold bottom ends the window: bulk surplus K at top 50 / bottom 15 / pump tank 35, and at 70 / 30 / 35", lambda: (eh.wood_surplus_k(50, 15, 35), eh.wood_surplus_k(70, 30, 35)), lambda v: v[0] > 0)
row("04e", "'calibrated by the data's own noise': the slab fit's prior width", lambda: (sysid.SLAB_INTERCEPT_PRIOR_SD_KW, "identify_slab" in calls("sysid.py", "_finish")), lambda v: v[1])
row("04f", "open window 'eases the heating target': the key lowered", lambda: [k.value for n in ast.walk(func("away.py", "_widened")) if isinstance(n, ast.Dict) for k in n.keys if k], lambda v: "target_temp" not in v)
def cop_gap():
    out = []
    for valve in ("none", "manual"):
        for supply in (False, True):
            from heatpump_optimizer import flow_lift
            p = tm.ThermalParameters(mixing_valve_mode=valve, buffer_tank_volume=500.0, dhw_enabled=True)
            p.charge_offset_space_k, p.charge_offset_dhw_k = flow_lift.charge_offset_priors(supply, p); m = tm.ThermalModel(p)
            out.append((valve, supply, round(float(m.marginal_cop(0.0, "buffer", store_temp=50.0) - m.marginal_cop(0.0, "dhw", store_temp=50.0)), 3)))
    return out
row("04g", "'the two tanks cost the same ... on every plant': COP gap at one 50 C water", cop_gap, lambda v: any(abs(x[2]) > 1e-6 for x in v))
row("04h", "lower zone 'carried forward by the model': value each cycle without a sensor", lambda: [ast.unparse(n.value) for n in ast.walk(func("coordinator.py", "_update_current_state")) if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "state.lower_floor_temperature"], lambda v: "state.room_temperature" in v)
row("04i", "buffer rate learned 'only when a buffer sensor is configured' (a necessary condition): learners of it that read no buffer temperature", lambda: [n.name for n in ast.walk(ast.parse(S("thermal_learning.py"))) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and "fold_buffer_cooling(" in ast.unparse(n) and "buffer_temp" not in ast.unparse(n)], lambda v: v)
row("04j", "'degrades to the two-column form': fits production can reach with a declared plant", lambda: (re.findall(r"self\.result = self\.(\w+)\(", ast.unparse(func("sysid.py", "_finish"))), "a[:, :2]" in ast.unparse(func("sysid.py", "identify_slab"))), lambda v: "identify_slab" in v[0] and not v[1])
def cusums():
    return sum(isinstance(n, ast.Call) and getattr(n.func, "id", getattr(n.func, "attr", "")) == "Cusum" for p in C.glob("[a-z_]*.py") for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))))
row("04k", "'All three detectors share one CUSUM'", cusums, lambda v: v != 3)
row("04l", "'once that is established': price after k=1,2,3 stops, not latched", lambda: (lambda D: [(k, round(float(D(k=float(k)).priced), 3), bool(D(k=float(k)).usable)) for k in (1, 2, 3)])(next(c for c in vars(duty_switch).values() if isinstance(c, type) and "priced" in vars(c))), lambda v: any(p > 0 and not u for _, p, u in v))
row("04m", "'counts realised starts from the power meter': source with both configured", lambda: running_signal.source(NS(states=NS(get=lambda e: None)), NS(compressor_freq_sensor="sensor.freq", heat_pump_power_entity="sensor.power"), lambda: 0.1, lambda x: False)[0], lambda v: v != "sensor.power")
row("04n", "'measured only where both sides are meters': a COP sensor and no meters", lambda: tm.probe_install({const.CONF_HEAT_PUMP_COP_ENTITY if hasattr(const, "CONF_HEAT_PUMP_COP_ENTITY") else next(getattr(const, k) for k in dir(const) if k.startswith("CONF_") and "COP" in k and k.endswith("ENTITY")): "sensor.cop"}).cop_measured(False), lambda v: v)
row("04o", "'monthly' fuse advisor", lambda: fuse_advisor.EVERY.days, lambda v: v < 28)
row("04p", "ThermalModel._zone_loss exists", lambda: hasattr(tm.ThermalModel, "_zone_loss"), lambda v: not v)
row("04q", "switching off inside a window 'undoes nothing': the release returns the silent switch", lambda: "_return_own" in calls("pump_arbiter.py", "_release_row"), lambda v: v)
row("04r", "meter/estimate setting does not change what learners train on", lambda: [tm.heat_loss_basis({const.CONF_THERMAL_POWER_ENTITY: "sensor.q", const.CONF_POWER_ENTITY: "sensor.p", const.CONF_THERMAL_POWER_SOURCE: m}, True) for m in ("meter", "estimate")], lambda v: v[0] != v[1])
def energy_readers():
    return sorted({p.name for p in C.glob("[a-z_]*.py") for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))) if (isinstance(n, ast.Attribute) and n.attr == "_measured_energy") or (isinstance(n, ast.Name) and n.id == "CONF_ENERGY_ENTITY") or (isinstance(n, ast.Attribute) and n.attr == "CONF_ENERGY_ENTITY")})
row("04s", "'cost accounting against a real meter': modules reading the energy meter", energy_readers, lambda v: "ledger.py" not in v)
row("04t", "'fits the first-order response': masses the production fit holds", lambda: "slab_mass" in ast.unparse(func("sysid.py", "identify_slab")), lambda v: v)
row("04u", "table: draw quantiles 'Weekday/weekend split'", lambda: len(re.findall("week(?:end|day)", S("dhw_draws.py"))), lambda v: v == 0)
row("04v", "'Everything below is built on those codes': reason codes read by the battery figures", lambda: sum(isinstance(n, (ast.Name, ast.Attribute)) and "reason" in (getattr(n, "id", "") + getattr(n, "attr", "")).lower() for n in ast.walk(ast.parse(S("battery.py")))), lambda v: v == 0)
def dropout():
    from unittest import mock
    from heatpump_optimizer import pump_signals as ps, pump_mode
    gone = NS(ok=False, problem="unavailable", entity_id="select.hp", text=None, flag=None)
    rd = NS(config={const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp"}, hass=NS(states=NS(get=lambda e: None)), read_state=lambda *a, **k: gone, read_bool=lambda *a, **k: gone)
    with mock.patch.object(ps, "read_duty", lambda r: (None, None)), mock.patch.object(ps, "read_electric_heat", lambda *a: None):
        return [ps.read(rd, last_good=pump_mode.capability("cooling", strict=False), last_good_age_minutes=m).freeze_reason for m in (10.0, 1e5)]
row("04w", "unavailable mode entity 'changes nothing': freeze at 10 min and long after", dropout, lambda v: v[0] is not None)
row("04x", "'no lower bound tighter than moves toward the truth'", lambda: re.findall(r"scale\[-1\] > scale\[0\] \+ ([\d.]+)", Path("tests/rolling.py").read_text()), lambda v: v and float(v[0]) > 0)
# --- setup (05), architecture (68)
row("05a", "Quick setup 'second page of the first group'", lambda: 1 + re.findall(r'_P\("(\w+)", "[^"]*", _OVERVIEW\)', S("config_flow.py")).index("quick_setup"), lambda v: v != 2)
for k in ("05b", "05c"): row(k, "the device page 'continues to the menu' on every path", lambda: [c for c in calls("config_flow.py", "_after_device_page") if c.startswith("async_step")], lambda v: len(set(v)) > 1)
row("68", "'each ... through a Home Assistant entity or service': HTTP requests in production", lambda: [(p.name, sum(isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ("get", "post") and "session" in ast.unparse(n.func.value) for n in ast.walk(ast.parse(p.read_text(encoding="utf-8"))))) for p in (C / "open_meteo.py", C / "price_model.py")], lambda v: sum(x[1] for x in v))
for f in ("01", "02", "04", "05", "68"):
    r = [b for i, b in ROWS if i.startswith(f)]
    print(f"RESULT D5-s2-{f} contradicted={sum(b is True for b in r)} holds={sum(b is False for b in r)} undecided={sum(b is None for b in r)} of {len(r)}")
