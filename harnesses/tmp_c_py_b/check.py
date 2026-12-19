#!/usr/bin/env python3
"""c_py_b executed checks. Run from the worktree root:
PYTHONPATH=tests/hastub:. python3 <scratch>/tmp_c_py_b/check.py <id>
Each check exercises the code that decides the behaviour (call or code-line read, never a comment)."""
import re, sys, inspect, asyncio
from pathlib import Path

P = "custom_components.heatpump_optimizer"
CC = Path("custom_components/heatpump_optimizer")


def code(mod, pat, n=1):
    """Code lines (comments stripped) of module file matching pat."""
    out = []
    for i, line in enumerate((CC / f"{mod}.py").read_text().splitlines(), 1):
        if line.strip().startswith("#"):
            continue
        if re.search(pat, line):
            out.append(f"{mod}.py:{i}:{line.strip()[:110]}")
    return " | ".join(out[:n]) if out else f"NO MATCH {pat}"


def imp(name):
    import importlib
    return importlib.import_module(f"{P}.{name}")


def err(fn, *a, **k):
    try:
        r = fn(*a, **k)
        return f"ok {r!r}"[:120]
    except Exception as e:  # noqa
        return f"{type(e).__name__}: {e}"[:140]


C = {}


def check(f):
    C[f.__name__] = f
    return f


@check
def init_downgrade():
    return code("__init__", r"entry.version > CONFIG_ENTRY_VERSION") + " ; " + code("__init__", r"^\s*return False")


@check
def init_number_repairs():
    e = imp("entry_config")
    return "number_repairs(day='3.5',night=None,weight='abc') -> " + repr(
        e.number_repairs({"comfort_temp_day": "3.5", "comfort_temp_night": None, "comfort_weight": "abc"})) + \
        " ; repaired drops None: " + repr(e.repaired_numbers({"comfort_temp_night": None, "x": 1}, {"comfort_temp_night": None}))


@check
def accuracy_samples():
    a = imp("accuracy")
    t = a.AccuracyTracker.from_dict({"samples": 5, "lead_sigma": {}})
    return f"from_dict(samples=5) -> samples={len(t.samples)} (no raise)"


@check
def accuracy_192():
    c = imp("const")
    return code("accuracy", r"samples\)\[-192:\]") + f" ; live deque maxlen HISTORY_LENGTH={c.HISTORY_LENGTH}"


@check
def assistant_nochange():
    return code("assistant_flow", r"if not \(item.key in stored and stored\[item.key\] is not None and same_fn")


@check
def button_four():
    return code("coordinator", r"if len\(prices\) < 4:") + " ; " + code("coordinator", r'return "no_prices"')


@check
def button_solvefailed():
    return code("coordinator", r'log_held\(coord, "solve_failure", True') + " ; " + code("coordinator", r'return "solve_failed"')


@check
def button_sysid():
    return code("button", r"refused == sysid.ARM_REFUSED_DISABLED")


@check
def comfort_band():
    cb = imp("comfort_band")
    src = inspect.getsource(cb)
    conds = [m for m in ("if pair_night > pair_day", "if pair_start >= pair_end", "pair_day > maximum",
                         "if minimum > target", "if target > maximum", "if night > day") if m in src]
    return f"conditions present: {len(conds)}/6 ({'; '.join(conds)})"


@check
def comfort_learning():
    return code("comfort_learning", r"self.evidence -= direction \* EVIDENCE_THRESHOLD")


@check
def cop_law():
    return code("cop_law", r"if not law_moved\(stored, cop_map\):") + " ; " + code("cop_law", r"^\s*return None$")


@check
def curve_bias_reset():
    cl = imp("curve_learning")
    obj = cl.CurveBias() if hasattr(cl, "CurveBias") else None
    src = inspect.getsource(cl)
    m = re.search(r"bias reset to 0\",\s*\n\s*worst_margin_c,\s*\n\s*self.bias,\s*\n\s*\)\s*\n\s*self.bias = 0.0", src)
    return "record_miss sets self.bias = 0.0 after the log: " + str(bool(m))


@check
def debugger_192():
    return accuracy_192()


@check
def defrost_clamp():
    d = imp("defrost")
    return f"DERATE_MAX={d.DERATE_MAX} DERATE_MIN={d.DERATE_MIN} ; " + code("defrost", r"min\(DERATE_MAX, max\(DERATE_MIN, f\)\)")


@check
def dhw_schedule():
    d = imp("dhw_schedule")
    rows = []
    for s in ["weekdays 06:00-08:30", "25:00-26:00", "06:61-07:00", "weekdays", "0600", "06:00-06:00", "ab:cd-01:00"]:
        try:
            r = d.parse_weekly_windows(s) if s.startswith("weekdays") else d.parse_windows(s)
            rows.append(f"{s}=>ok")
        except Exception as e:  # noqa
            rows.append(f"{s}=>{e}")
    return " ; ".join(rows)


@check
def dhw_perday():
    return code("dhw_schedule", r"days.append\(None\)") + " ; None entries inherit (windows_in_force)"


@check
def disinfection():
    return code("disinfection", r"self.lost.append\(owned\)") + " ; " + code("disinfection", r"if dhw_blocked:") + " ; " + code("disinfection", r"self.memo = None")


@check
def drift():
    return code("drift", r"self.tripped = True") + " ; " + code("drift", r"self.tripped = False", 2)


@check
def early_cutoff():
    return code("early_cutoff", r'switch_supply\(inp.hass, inp.entry, inp.config, switch, False, "early_cutoff"\)')


@check
def combi_fraction():
    he = imp("heat_energy")
    # 2 steps of tap draw 1 kW and space draw 1 kW from the store, dt 1 h
    f = he.combi_dhw_fraction([1.0, 1.0], [-1.0, -1.0], 1.0)
    return f"combi_dhw_fraction(tap=[1,1], space_net=[-1,-1]) = {f} ; called with the whole horizon: " + code(
        "optimizer", r"combi_dhw_fraction\(draw_rates, space_net, h.dt\)")


@check
def fuse_default():
    e = imp("entry_config")
    c = imp("const")
    cfg = e.EntryConfig.from_mapping({})
    return f"DEFAULT_MAIN_FUSE_A={c.DEFAULT_MAIN_FUSE_A}; EntryConfig.from_mapping({{}}).fuse_kw()={cfg.fuse_kw()} (None = no fuse guard)"


@check
def solar_default():
    c = imp("const")
    return f"DEFAULT_SOLAR_FORECAST_SOURCE={c.DEFAULT_SOLAR_FORECAST_SOURCE!r} SOLAR_SOURCES={c.SOLAR_SOURCES}"


@check
def two_zone():
    tm = imp("thermal_model")
    c = imp("const")
    f = sorted(tm.TWO_ZONE_FIELDS)[0]
    return f"two_zone_from_config({{{f}:1}})={tm.two_zone_from_config({f: 1.0})} ; ({{}})={tm.two_zone_from_config({})}"


@check
def presence():
    tm = imp("thermal_model")
    return f"dhw_enabled_from_config({{dhw_temp_entity:'sensor.x'}})={tm.dhw_enabled_from_config({'dhw_temp_entity': 'sensor.x'})}; ({{}})={tm.dhw_enabled_from_config({})}"


@check
def external_heat():
    return code("external_heat", r"if obs.outlet_temp > obs.wood_top \+ WOOD_TANK_MIN_MARGIN") + " ; " + code("external_heat", r"if rate > ceiling \* cfg.capacity_margin")


@check
def fabric():
    return code("fabric_learning", r"if ratio_reset:|if scale_reset:", 2) + " ; " + code("fabric_learning", r"scale_samples, phi = 0, \(0.0, phi\[1\]\)")


@check
def fault_hold():
    return code("fault_hold", r"issues.set_issue\(hass, ISSUE, True") + " ; " + code("fault_hold", r"def consult")


@check
def flow_meter():
    return code("flow_meter", r"if _separated\(saved\) and pump &") + " ; " + code("flow_meter", r"^\s*return page")


@check
def frontend_module():
    return code("frontend", r'"res_type": "module"', 2)


@check
def frost_hold():
    return code("frost_hold", r"def |return", 2)


@check
def grid_fee():
    g = imp("grid_fee")
    out = []
    for s in ["06:00-22:00 0.5", "06-22 = x", "06-22 07-08 = 1", "jan feb = 1", "mon tue = 1", "foo = 1", "= inf"]:
        out.append(f"{s!r}=>{err(g.parse_rules, s)[:50]}")
    return " ; ".join(out)


@check
def grid_catalog():
    g = imp("grid_fee")
    return " ; ".join(f"{k}: label={v['label']!r} dated={v['dated']!r}" for k, v in g.SWEDEN_CATALOG.items())


@check
def grid_invalid():
    g = imp("grid_fee")
    t = g.GridFee.from_config({"grid_fee_mode": g.MODE_RULES, "grid_fee_rules": "nonsense = x"}) if hasattr(g, "GridFee") else None
    return f"rules on invalid spec: {getattr(t, 'rules', '?')!r}" if t is not None else code("grid_fee", r"rules = \[\]")


@check
def heat_curve_offset():
    return code("heat_curve", r"per_k is None", 2) + " ; " + code("heat_curve", r"if range_excludes_zero\(reading\)")


@check
def heat_curve_caps():
    return code("heat_curve", r"now - held.writes\[0\] > _DAY_S") + " ; " + code("heat_curve", r"writes_today\(state, now\) \+ 2 > budget") + " ; " + code("heat_curve", r'state\["refused_day"\] = today')


@check
def heat_curve_misc():
    return code("heat_curve", r"retry = seen == \"missed\"") + " ; " + code("heat_curve", r"async_rebaseline\(hass, entry, CONSUMER, entity_id, baseline\)")


@check
def inputs_stale():
    return code("inputs", r'reading.problem = "stale"', 2) + " ; " + code("inputs", r'_set_problem\(reading, "implausible"\)')


@check
def issues_bridge():
    return code("issues", r"bridged = bool\(covering\)")


@check
def ledger_quarantine():
    return code("ledger", r"if month is not None:") + " ; " + code("ledger", r'kept\[month\] = \{"month": month, "lines": \{\}\}')


@check
def legionella():
    lg = imp("legionella")
    c = imp("const")
    return (f"DHW_LEGIONELLA_RETRY_HOURS={lg.DHW_LEGIONELLA_RETRY_HOURS} BOOST_MAX_H={c.DHW_LEGIONELLA_BOOST_MAX_HOURS} ; "
            + code("legionella", r"return min\(interval_h, DHW_LEGIONELLA_RETRY_HOURS\) if self._has_probe\(\)"))


@check
def legionella_overdue():
    return code("legionella", r"overdue_days = max\(1, int\(-due // 24.0\) \+ 1\)")


@check
def manual_plan():
    mp = imp("manual_plan")
    from datetime import datetime, timezone
    now = datetime(2026, 1, 1, 12, tzinfo=timezone.utc)
    out = [err(mp.parse_channel, x, now)[:60] for x in (
        "x", [{"start": 1}], [{"start": "2026-01-01T13:00", "end": "2026-01-01T12:30"}],
        [{"start": "2026-01-01T13:00", "end": "2026-01-01T14:00"}, {"start": "2026-01-01T13:30", "end": "2026-01-01T15:00"}],
        [{"start": 5, "end": 6}], [{"start": "bad", "end": "x"}])]
    return " ; ".join(out) + f" ; WINDOW_H={mp.MANUAL_PLAN_WINDOW_HOURS}"


@check
def manual_expiry():
    return code("manual_plan", r"if _instant\(expires_ref\) <= _instant\(now\)") + " ; " + code("manual_plan", r"if _slots and _slots\[-1\]\[0\] > cap")


@check
def mixing_valve():
    mv = imp("mixing_valve")
    rs = [mv.recommend_target(comfort_min=20, comfort_max=20.5), mv.recommend_target(comfort_min=20, comfort_max=23, price_ratio=0.95),
          mv.recommend_target(comfort_min=20, comfort_max=23, price_ratio=0.5)]
    return " ; ".join(f"target={r.target} reason={r.reason[:30]!r}" for r in rs)


@check
def off_restore():
    return code("off_restore", r"held.armed.pop\(key\)") + " ; " + code("off_restore", r"await store.async_remove\(\)")


@check
def open_meteo():
    return code("open_meteo", r"if self._failures == 1:") + " ; " + code("open_meteo", r"self._failures = 0")


@check
def optimizer_manual():
    return code("optimizer", r"pins\[i\] = float\(\"nan\"\)")


@check
def optimizer_greedy():
    return code("dhw_planner", r"return best", 3)


@check
def power_guard():
    pg = imp("power_guard")
    g = pg.GuardState(lever=pg.has_lever({}))
    return (f"has_lever({{}})={pg.has_lever({})}; dormant(None)={g.dormant_reason(None)!r}; dormant('m')={g.dormant_reason('m')!r} ; "
            + code("power_guard", r"return dhw_enabled_from_config\(config\) or any"))


@check
def power_guard_release():
    return code("power_guard", r"if floor_hold:") + " ; " + code("power_guard", r"projection_kw > threshold_kw - margin_kw")


@check
def tibber_reauth():
    return code("price_model", r"if status in \(401, 403\):") + " ; " + code("coordinator", r"self._tibber_start_reauth\(\)") + " ; " + code("coordinator", r"entry.async_start_reauth\(self.hass\)")


@check
def price_store():
    pm = imp("price_model")
    return code("price_model", r"if var is not None and max\(max\(s\) for s in var\) <= RESIDUAL_VAR_MAX") + f" ; default residual_var zeros={all(v == 0 for r in pm.PriceShapeModel().residual_var for v in r) if hasattr(pm, 'PriceShapeModel') else '?'}"


@check
def flow_unit_label():
    import json
    en = json.loads((CC / "translations/en.json").read_text())
    return "en selector space_setpoint_unit.flow=" + repr(en["selector"]["space_setpoint_unit"]["options"]["flow"]) + " ; " + code("pump_arbiter", r"misdeclared = room is not None and low is not None and low > room")


@check
def arbiter_rebaseline():
    return code("pump_arbiter", r"if await off_restore.async_rebaseline\(inp.hass, entry, CONSUMER, entity, baseline\)") + " ; " + code("pump_arbiter", r"baseline = _space_target\(inp, inp.plan, now, None, boosted=False\)")


@check
def pump_schedule():
    ps = imp("pump_schedule")
    rs = [ps.vvc_should_run(__import__("datetime").datetime(2026, 1, 1, 5, 45), [(6.0, 8.0)], 30),
          ps.vvc_should_run(__import__("datetime").datetime(2026, 1, 1, 12, 0), [(6.0, 8.0)], 30),
          ps.vvc_should_run(__import__("datetime").datetime(2026, 1, 1, 12, 0), None, 30),
          ps.space_pump_should_run(plan_heat_now=False, plan_heat_next=False, curve_driven=False, zone_temps=[21.0], floor_temp=20.0, outdoor_temp=-1.0),
          ps.space_pump_should_run(plan_heat_now=False, plan_heat_next=False, curve_driven=False, zone_temps=[25.0], floor_temp=20.0, outdoor_temp=5.0)]
    return " ; ".join(f"{a}:{b}" for a, b in rs)


@check
def pump_signals():
    return code("pump_signals", r"capability = FULL_CAPABILITY", 2)


@check
def replay_flag():
    src = Path("tools/replay/export.py").read_text()
    return "tools/replay/export.py add_argument('--price-entity'): " + str('"--price-entity",' in src)


@check
def scenario_repo():
    so = imp("scenario_offer")
    return f"EXTERNAL_REPO={so.EXTERNAL_REPO} domain={so.EXTERNAL_INTEGRATION_DOMAIN}; what it publishes is outside this repo"


@check
def sensor_month():
    s = imp("sensor")
    subs = [c for c in vars(s).values() if isinstance(c, type) and issubclass(c, s._AccumulatingSensor) and not c.__name__.startswith("_")]
    return " ; ".join(f"{c.__name__}:_ledger_line={c._ledger_line}" for c in subs)


@check
def sensor_projection():
    return code("sensor", r'"projection": _PROJECTION', 2)


@check
def sensor_split():
    he = imp("heat_energy")
    return "attribution(None,(0.7,0.3))=" + repr(he.attribution(None, (0.7, 0.3))) + " ; attribution((0.2,0.8),(0.7,0.3))=" + repr(he.attribution((0.2, 0.8), (0.7, 0.3)))


@check
def snapshots():
    return code("snapshots", r"continue", 2)


@check
def supply_hold():
    return code("supply_hold", r"if note_cooling\(held, inp, signals, on\) is None and") + " ; " + code("supply_hold", r"return await pump_mode.write_mode\(inp.hass, entity, key\)")


@check
def tariff():
    t = imp("tariff")
    return (f"peak_tariff_months('xx')={t.peak_tariff_months('xx')} peak_tariff_hours('xx')={t.peak_tariff_hours('xx')} ; "
            + code("tariff", r"offpeak = not hour_in_windows\(hour, list\(self.peak_hours\)\)") + " ; " + code("tariff", r"tracker._window_sum = 0.0"))


@check
def thermal_dhw_fallback():
    tm = imp("thermal_model")
    return code("thermal_model", r'values\["dhw_windows"\] = \[\]') + " ; " + code("thermal_model", r"return bool\(self.dhw_schedule_enabled and self.dhw_windows\)")


@check
def wood():
    w = imp("wood_fuel")
    return "wood_sek_per_kwh(efficiency=0) -> " + err(w.wood_sek_per_kwh, 500.0, "birch", sorted(w.WOOD_KWH_M3["birch"])[0], 0.0) + " ; " + code("wood_fuel", r"if tank_soc < 0.4 and best_i is not None") + " ; " + code("wood_fuel", r"if tank_soc > 0.8 and expensive_next")


@check
def quiet():
    return code("quiet_windows", r'what = "hot-water" if self.kind == "hot_water" else "silent"')


@check
def pv_forecast():
    return code("pv_forecast", r'reasons.append\("partial_coverage"\)')


@check
def arbiter_limit():
    return code("pump_arbiter", r'bool\(out.dropped\)')


@check
def assistant_utc():
    return code("assistant_flow", r"staged_at=now or dt_util.utcnow\(\)") + " ; " + code("services", r"assistant_flow.stage_proposal\(")


@check
def early_cutoff_cycle():
    return early_cutoff() + " ; " + code("early_cutoff", r"held.cut_last_cycle, held.cut_this_cycle = held.cut_this_cycle, False")


@check
def solar_sensor_read():
    import ast
    src = (CC / "coordinator.py").read_text()
    tree = ast.parse(src)
    hits = []
    class V(ast.NodeVisitor):
        def __init__(self):
            self.stack = []
        def generic_visit(self, node):
            self.stack.append(node)
            super().generic_visit(node)
            self.stack.pop()
        def visit_Call(self, node):
            if isinstance(node.func, ast.Attribute) and node.func.attr == "read" and node.args and isinstance(node.args[0], ast.Name) and node.args[0].id == "CONF_SOLAR_RADIATION_ENTITY":
                gated = any(isinstance(n, ast.If) and "solar_forecast_source" in ast.unparse(n.test) for n in self.stack)
                hits.append(f"coordinator.py:{node.lineno} read(CONF_SOLAR_RADIATION_ENTITY) gated_by_solar_source={gated}")
            self.generic_visit(node)
    V().visit(tree)
    return " ; ".join(hits) + " ; " + solar_default()


@check
def tibber_fail():
    return code("price_model", r'PriceFailure\("No Tibber token configured"') 



@check
def buffer_cap_count():
    return code("optimizer", r"int\(np.count_nonzero\(refused > 1e-9\)\)") + " ; " + code("optimizer", r"if new_cap < float\(power_caps\[i\]\) - 1e-9:")



@check
def boost_release():
    b = imp("boost")
    src = inspect.getsource(b)
    pairs = [("if snap.disinfecting:", "RELEASE_DISINFECTION"), ("if _due_inside_horizon(coord):", "RELEASE_LEGIONELLA"),
             ("and _window_open(snap, now)", "RELEASE_TANK"), ("ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C", "RELEASE_ROOM"),
             ("_cold_lease(snap, now", "RELEASE_COLD"), ('"system_identification"', "RELEASE_SYSID"), ("if snap.plan_stale:", "RELEASE_STALE")]
    ok = [r for c, r in pairs if re.search(re.escape(c) + r"[\s\S]{0,160}?return " + r, src)]
    return f"guard->reason pairs found {len(ok)}/7: {ok}"


@check
def problem_words():
    i = imp("inputs")
    src = "\n".join((CC / f).read_text() for f in ("inputs.py",))
    set_ = sorted(set(re.findall(r'_set_problem\(reading, "(\w+)"', src)) | set(re.findall(r'problem = "(\w+)"', src)))
    return f"codes set in inputs.py={set_} ; PROBLEM_WORDS keys={sorted(i.PROBLEM_WORDS)}"


@check
def quiet_reason():
    return code("quiet_windows", r'return \{ACTION_OFF: "inside a quiet off window", ACTION_SILENT: "inside a quiet silent window"\}')


if __name__ == "__main__":
    for name in sys.argv[1:]:
        try:
            print(C[name]())
        except Exception as e:  # noqa
            print(f"CHECK ERROR {type(e).__name__}: {e}")
