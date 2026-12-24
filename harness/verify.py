#!/usr/bin/env python3
"""D6.M2 catch-up verifier, round 12: an independent measurement per finding (the finder's findings*.py are not imported).

Metric: one number per finding, defined in the docstring of its function, read from what production delivers.
RUN (export root of d8af6f33 or of main):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/verify-catchup-m2/verify.py [NAME ...]
Perturbation (the judge's): the finder's --perturb, re-run by this seat; --null prints nothing extra, nulls are in each line.
Counts only, no timing. Expected values: verify.base.out, exact. Baseline: d8af6f3341834f62e33cd4fb592d1e2929ca4a17."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
import ast, asyncio, contextlib, dataclasses, functools, glob, io, itertools, json, logging, re, sys, time, traceback, types
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch
ROOT = Path.cwd()
for p in ("custom_components", "tests", "tests/hastub", "tools/audit", "dev/audit/harnesses", "tools/ci"):
    sys.path.insert(0, str(ROOT / p))
import numpy as np
import r12_d6_flow_claims as F
import r12_d6_coordinator_claims as C
import plants as P
from harness import FakeEntry, FakeState, ha_stop, ha_unload_entry
from homeassistant.util import dt as dt_util
from homeassistant.helpers import issue_registry as ir
import heatpump_optimizer as integ
from heatpump_optimizer import (accuracy, boost, config_flow as cf, const as c, coordinator as co, currency as cur, draw_range,
    duty_switch, entry_config as ec, external_heat, grid_fee, learning_freeze, narrative, optimizer as opt, price_model,
    pump_arbiter as pa, room_source as rs, sensor, setup_slots, sysid, thermal_model as tm, wood_fuel)
logging.disable(logging.CRITICAL)
PKG = ROOT / "custom_components/heatpump_optimizer"
STR = json.loads((PKG / "strings.json").read_text())
OUT = []


@contextlib.contextmanager
def clock():
    z = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(C.NOW)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            yield
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = z


def seed(cfg=None, states=None, preset="minimal"):
    return C._seed_coordinator(preset, cfg or {}, states)


def rec(hass):
    calls = []

    async def f(d, s, data=None, *a, **k):
        calls.append((d, s, data or {}))
    hass.services.async_call = f
    return calls


def solve(coord):
    async def go():
        await coord._update_current_state()
        await coord.async_run_optimization()
    asyncio.run(go())
    return coord._optimization_result


def fee_rules():
    """ordered pairs of 8 individually valid rules, one per line, that parse_rules refuses."""
    rules = ["06:00-22:00 = 0.25", "0.07", "Sat = 0,10", "Jan = 0.3", "Mon-Fri 07:00-19:00 = 0.4", "= 0.07", "Nov-Mar = 0.5", "22:00-06:00 = 0.05"]
    ok = []
    for r in rules:
        with contextlib.suppress(ValueError):
            if len(grid_fee.parse_rules(r)) == 1:
                ok.append(r)

    def bad(sep):
        n, wrong = 0, 0
        for a, b in itertools.permutations(ok, 2):
            try:
                n += len(grid_fee.parse_rules(a + sep + b)) != 2
            except ValueError:
                n += 1
        return n
    pred = sum(a[-1].isdigit() and b[0].isdigit() for a, b in itertools.permutations(ok, 2))
    return bad("\n"), f"valid rules {len(ok)}, pairs {len(ok)*(len(ok)-1)}; predicted by digit|digit {pred}; ';' {bad(';')}; null ', ' {bad(', ')}"


def lag():
    """effective displace after 3 h at a constant 12 command, delivered / documented closed form, 30 min interval."""
    def run(iv):
        with clock():
            hass, e, coord = seed({"optimization_interval": iv, "ecl110_pid_time_constant_hours": 1.5, "ecl110_displace_set_topic": "x/set"})
            rec(hass)
            n = 180 // iv
            for i in range(n):
                dt_util.freeze(C.NOW + timedelta(minutes=iv * i))
                coord.adopt_action({"mode": "idle", "heat_pump_on": False, "displace_value": 12.0})
                asyncio.run(coord._update_current_state())
            return coord._current_state.ecl110_effective_displace / (12 * (1 - (1 - iv / 90) ** n))
    got = {iv: round(run(iv), 3) for iv in (15, 30, 60)}
    return got[30], f"by interval {got}; 15 is the null"


def snapshot():
    """learned quantities a FRESH coordinator lacks after applying a snapshot taken from a trained one."""
    with clock():
        cfg = {"room_source_a_kind": "stove"}
        a = seed(cfg)[2]
        L = duty_switch.record_for(a).learner
        L.directions["dhw_space"].k = 7.77
        rs.states_for(a)["a"] = dataclasses.replace(rs.states_for(a).get("a") or rs.SlotState(), coeff_kw_per_k=0.33, coeff_samples=9, tau_h=5.5, tau_samples=9)
        a._cop_baseline = {(5, False): [3.3, 9]}
        a._house_heat_loss_scale, a._house_heat_loss_samples = 1.3, 40
        snap = json.loads(json.dumps(a._learner_snapshot_payloads()))
        b = seed(cfg)[2]
        b._apply_learner_payloads(snap)
        st = rs.states_for(b).get("a") or rs.SlotState()
        got = {"duty_direction": duty_switch.record_for(b).learner.directions["dhw_space"].k == 7.77, "room_coeff": st.coeff_kw_per_k == 0.33,
               "room_tau": st.tau_h == 5.5, "cop_baseline": bool(b._cop_baseline), "NULL_loss_scale": abs(b._house_heat_loss_scale - 1.3) < 1e-9}
    return sum(not v for k, v in got.items() if not k.startswith("NULL")), f"carried {got}; payload keys {sorted(snap)}; duty_switch/room_source key present {[k in snap for k in ('duty_switch', 'room_source')]}"


def _plant(kind):
    z = dt_util.DEFAULT_TIME_ZONE

    async def run():
        hass = P._r11ar_hass()
        hass.states.set("sensor.dhw", FakeState("44.0", unit="°C"))
        entry = FakeEntry(data={**P._r11ar_config(), "price_source": "entity", "price_entity": "sensor.prices", "dhw_temp_entity": "sensor.dhw"}, entry_id=f"v_{kind}")
        coord = P._r11ar_coord(hass, entry)
        await P._r11ar_drive(coord, duties="ssssssss", disinfect=True, idle=True)
        got, real = [], hass.services.async_call

        async def tap(d, sv, data=None, *a, **k):
            got.append((d, sv, data or {}))
            return await real(d, sv, data, *a, **k)
        hass.services.async_call = tap
        if kind == "stop":
            hass.config_entries.entries.append(entry)
            ha_stop(hass)
        else:
            await ha_unload_entry(integ, hass, entry)
        P._r11ar_settle(hass)
        if kind == "remove":
            await integ.async_remove_entry(hass, entry)
            P._r11ar_settle(hass)
        return got
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return asyncio.run(run())
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = z


def _targets(calls):
    return sorted({str(d.get("entity_id") or d.get("topic")) for _, s, d in calls if s not in ("get_forecasts",)})


def ha_stop_writes():
    """distinct actuators that receive any service call after a Home Assistant stop (documented: every one written)."""
    s, u = _targets(_plant("stop")), _targets(_plant("unload"))
    return len(s), f"stop {s}; control unload writes {len(u)}: {u}"


def removal():
    """distinct actuators written by unload + remove (README: only a heat-curve entity)."""
    r = _targets(_plant("remove"))
    return len(r), f"{r}"


def fuse():
    """plan steps over the entered 16 A x 1 phase ceiling, guard at its default."""
    def run(extra):
        with clock():
            coord = seed({"main_fuse_amperes": 16, "main_fuse_phases": 1, **extra}, preset="dhw")[2]
            r = solve(coord)
            t = np.array(r.power_schedule) + np.array(r.dhw_power_schedule)
        return int((t > 3.68 + 1e-3).sum()), round(float(t.max()), 2)
    return run({})[0], f"(steps over, max kW) default {run({})}; guard on {run({'fuse_guard_enabled': True})}; default flag {c.DEFAULT_FUSE_GUARD_ENABLED}"


def how_fire():
    """samples to release minus samples to activate, over buffer-tank evidence."""
    def run(cfg):
        d, t, temp, on, off = external_heat.ExternalHeatDetector(cfg), C.NOW, 40.0, 0, 0
        ob = lambda: external_heat.ExternalHeatObservation(now=t, dhw_temp=None, buffer_temp=temp, commanded_power_kw=0.0, measured_power_kw=0.0)
        d.update(ob())
        while not d.state.active and on < 40:
            t += timedelta(minutes=30); temp += 4; d.update(ob()); on += 1
        while d.state.active and off < 40:
            t += timedelta(minutes=30); d.update(ob()); off += 1
        return on, off
    a = run(external_heat.ExternalHeatConfig(enabled=True))
    return a[1] - a[0], f"(activate, release) {a}; documented release < activate"


def how_floor():
    """lowest draw accepted as % of a 3 kW minimum, after a 48-sample window of 1.9 kW draws."""
    p = tm.ThermalParameters(min_electrical_power=3.0, max_electrical_power=9.0)
    low = lambda w: next(round(i / 3) for i in range(1, 400) if accuracy.MeasuredCop.judge_floor(3.0, i / 100, p, w) != "duty_floor")
    d = draw_range.DrawRange()
    for i in range(48):
        d.observe(1.9 + 0.001 * i, 3.0, 3.0, 9.0)
    return low(d), f"no window {low(None)}; stated 80"


def how_steps():
    """plan steps acted on per solve at a 60 min interval (documented 1)."""
    def run(iv):
        with clock():
            hass, e, coord = seed({"ecl110_displace_set_topic": "x/set", "heat_pump_switch_entity": "switch.hp", "optimization_interval": iv}, {"switch.hp": "off"})
            calls, seen = rec(hass), set()

            async def go():
                await coord._update_current_state(); await coord.async_run_optimization()
                n = len(calls); await coord._actuate_plan()
                if len(calls) > n: seen.add(0)
                h = pa.state_for(coord)
                for k in range(1, iv // 15):
                    dt_util.freeze(C.NOW + timedelta(minutes=15 * k)); n = len(calls)
                    await pa.supply_tick(h, h.wiring, dt_util.now())
                    if len(calls) > n: seen.add(k)
            asyncio.run(go())
        return sorted(seen)
    g = {iv: run(iv) for iv in (15, 30, 60)}
    return len(g[60]), f"steps written {g}"


def how_starts():
    """distinct start profiles the space solve's own start builder returns on a two-zone house (stated 5)."""
    rng, n = np.random.default_rng(3), 96
    prices = 1 + rng.random(n)
    def run(two):
        a = opt._dhw_space_starts(np.full(n, 1.0), 2.0 / prices, np.full(n, 1.5), np.full(n, 5.0), prices, 5.0, 0.25, two)
        return len({np.asarray(x).round(6).tobytes() for x in a})
    return run(True), f"one-zone null {run(False)}"


def how_sun():
    """horizon steps (of the plan) that follow an 800 W/m2 roof sensor when a 50 W/m2 forecast is held."""
    def run(fc):
        with clock():
            hass, e, coord = seed({"solar_radiation_entity": "sensor.sun"})
            hass.states.set("sensor.sun", C.FakeState("800", attributes={"unit_of_measurement": "W/m²", "device_class": "irradiance"}))
            s = hass.states.get("sensor.sun"); s.last_updated = s.last_reported = s.last_changed = dt_util.utcnow()
            asyncio.run(coord._update_current_state())
            coord._weather_forecast = [{"datetime": (C.NOW + timedelta(hours=i)).isoformat(), "temperature": 0.0} for i in range(48)] if fc else []
            coord._solar_radiation_forecast = [50.0] * 48 if fc else []
            return np.array(coord._forecast_arrays(C.NOW).solar_radiation)
    a, b = run(True), run(False)
    return int((abs(a - 800) < 1).sum()), f"of {len(a)} steps; first {a[0]}; null no forecast {int((abs(b - 800) < 1).sum())}"


def how_price():
    """smallest evening-peak multiple (one hour, else flat) whose served factor exceeds the stated 3.0 after 10 days."""
    def top(x, hours=(18,)):
        m, d = price_model.PriceShapeModel(), datetime(2026, 1, 5, 12, tzinfo=timezone.utc)
        for i in range(14):
            m.observe_day(d + timedelta(days=i), [x if h in hours else 1.0 for h in range(24)])
        return float(np.max(m.shape_for(d)))
    x = next(i / 10 for i in range(10, 400) if top(i / 10) > 3.0)
    return x, f"served max at 2x {top(2):.2f}, 5x {top(5):.2f}, 10x {top(10):.2f}, 3 evening hours at 5x {top(5, (17, 18, 19)):.2f}"


def how_window():
    """sample kinds with no freeze reason while the open-window detector is on."""
    f = [s.name for s in learning_freeze.Sample if learning_freeze.reason(learning_freeze.Facts(ventilation=True), (), s) is None]
    return len(f), f"{f} of {len(learning_freeze.Sample)}"


def interval_learner():
    """smallest allowed interval (min) at which the house learner takes no sample in 12 h."""
    def run(m):
        with clock():
            hass, e, coord = seed({"optimization_interval": m, "heat_pump_power_entity": "sensor.p"})
            coord._solar_radiation_forecast = [0.0] * 48
            n = 0
            orig = coord._close_fabric_interval

            async def go():
                nonlocal n
                for i in range(720 // m):
                    dt_util.freeze(C.NOW + timedelta(minutes=m * i))
                    for en, v, u, k in (("sensor.indoor", 21.0, "°C", "temperature"), ("sensor.outdoor", -3.0, "°C", "temperature"), ("sensor.p", 2.0, "kW", "power")):
                        hass.states.set(en, C.FakeState(str(v), attributes={"unit_of_measurement": u, "device_class": k}))
                        s = hass.states.get(en); s.last_updated = s.last_reported = s.last_changed = dt_util.utcnow()
                    await coord._update_current_state()
                    coord._current_action = {"power": 2.0, "heat_pump_on": True, "mode": "normal"}
            asyncio.run(go())
            return coord._house_heat_loss_samples
    g = {m: run(m) for m in (10, 30, 60, 85, 90, 95, 100, 120)}
    return min(m for m, v in g.items() if v == 0), f"samples {g}; bound {co.HOUSE_LOSS_MAX_SAMPLE_HOURS} h"


def interval_sweep():
    """distinct power levels a 5-level sweep really holds at a 60 min cycle (30 min is the null)."""
    def run(m):
        e = sysid.SystemIdentification(sysid.SysIdConfig()); e.kind, e.phase = sysid.KIND_SWEEP, sysid.PHASE_ARMED
        e._sweep = tuple(enumerate(sysid.sweep_levels_kw(1.5, 6.0)))
        t, got = datetime(2026, 1, 15, 22, tzinfo=timezone.utc), []
        for i in range(60):
            v = e.step(t + timedelta(minutes=m * i), 21.0, -2.0, 0.1, np.full(96, 0.1), 0, 6.0, cop=2.5, house=sysid.HousePlant.of_params(tm.ThermalParameters()))
            if v is not None: got.append(round(v, 2))
            if not e.active: break
        return len(set(got)), len(got) * m
    g = {m: run(m) for m in (10, 15, 30, 45, 60, 90, 120)}
    return g[60][0], f"(levels, minutes) by interval {g}"


def steps_rows():
    """configuration.md rows whose 'N steps' cell belongs to an options field RENDERED as a box with step any (exact label match only)."""
    fields = {}
    for page in F.walk_menu_tree()["reachable_pages"]:
        for f in F.inspect_step("options", page, stored={"tibber_token": "x"})["fields"]:
            s = f["selector_config"] or {}
            if "step" in s: fields[f["key"]] = s
    box = sum(str(s.get("mode", "")).lower().endswith("box") and s["step"] == "any" for s in fields.values())
    sl = sum(str(s.get("mode", "")).lower().endswith("slider") for s in fields.values())
    lab = {}

    def walk(n):
        for k, v in (n.items() if isinstance(n, dict) else ()):
            if k == "data" and isinstance(v, dict):
                for a, b in v.items():
                    lab.setdefault(re.sub(r"\W+", " ", str(b).lower()).strip(), set()).add(a)
            walk(v)
    walk(STR)
    rows = [l.split("|")[1] for l in (ROOT / "docs/configuration.md").read_text().splitlines() if l.startswith("|") and re.search(r"\d steps\b", l)]
    kind = {"box": 0, "slider": 0, "unmatched": []}
    for x in rows:
        q = re.search(r"`(\w+)`", x)
        ks = {q.group(1)} if q else lab.get(re.sub(r"\W+", " ", x.lower()).strip(), set())
        got = [fields[k] for k in ks if k in fields]
        if not got: kind["unmatched"].append(x.strip())
        else: kind["box" if got[0]["step"] == "any" else "slider"] += 1
    return kind["box"], f"rows {len(rows)}: {kind}; rendered number fields box/any {box}, slider {sl}"


def hold():
    """degC the fallback hold asks of the flow set-point under a 32 degC ceiling (documented: the bare 35)."""
    ns = types.SimpleNamespace
    prm = tm.ThermalParameters.from_config({})
    model = tm.ThermalModel(prm)

    def run(ceil, curve=model.curve_flow_temp):
        hass = F._make_hass()
        hass.states.set("number.sp", FakeState("50", attributes={"min": 10, "max": 70, "unit_of_measurement": "°C"}))
        conf = {"space_setpoint_entity": "number.sp", "space_setpoint_unit": "flow", "pump_duty_mode": "control", "flow_heat_c": ceil}
        st = ns(outdoor_temperature=0.0, room_temperature=21.0, dhw_temperature=None, space_start_hysteresis_k=None, dhw_start_hysteresis_k=None)
        inp = pa.ArbiterInputs(hass, conf, "auto", None, False, False, st, ns(curve_flow_temp=curve, params=prm),
                               ns(min_electrical_power=1.0, max_electrical_power=4.0), {}, None, False, entry=ns(entry_id="e", data={}, options={}))
        return pa._flow_target(inp, None, C.NOW)
    none = sum(model.curve_flow_temp(float(t)) is None for t in range(-40, 41))
    return run(32), f"by ceiling { {x: run(x) for x in (30, 32, 34, 45)} }; no curve at all, ceiling 32: {run(32, lambda o: None)}; outdoor temps -40..40 without a curve {none} of 81"


def off_displace():
    """MQTT displace on the wire after auto -> off, minus the documented minimum."""
    with clock():
        hass, e, coord = seed({"ecl110_displace_set_topic": "x/set", "ecl110_command_topic": "x/cmd"})
        calls = rec(hass)
        coord.adopt_action({"mode": "heating", "heat_pump_on": True, "displace_value": 7.0})
        asyncio.run(coord.async_publish_current_action("cycle")); n = len(calls)
        asyncio.run(coord.async_set_mode(c.MODE_OFF, refresh=False))
        out = [(d["topic"], str(d["payload"])[:80]) for a, s, d in calls[n:] if a == "mqtt"]
        lo = coord._ecl110_displace_min
    v = float(next(p for t, p in out if t == "x/set"))
    return v - lo, f"written on off {out}; minimum {lo}"


def startup():
    """of the two README start-up states, those the sensors do not show on the setup refresh's own payload."""
    with clock():
        hass, e, coord = seed(preset="dhw")
        asyncio.run(coord._update_current_state())
        data = coord._build_data_dict()
        coord.data = data
        a = sensor.HeatPumpActionSensor.native_value.fget(types.SimpleNamespace(coordinator=coord))
        s = sensor.ScheduleStepsSensor.native_value.fget(types.SimpleNamespace(coordinator=coord))
    return int(a != "idle") + int(s is not None), f"action {a!r}, steps {s!r}; coordinator.data None would give {sensor.ScheduleStepsSensor.native_value.fget(types.SimpleNamespace(coordinator=types.SimpleNamespace(data=None)))!r}"


def finish():
    """menu entries of config.step.finish_setup that a new entry shows."""
    m = STR["config"]["step"]["finish_setup"]["menu_options"]
    live = asyncio.run(_finish())
    return len(live), f"live {live}; strings {list(m)}"


async def _finish():
    fl = cf.HeatPumpOptimizerConfigFlow(); fl.hass = F._make_hass()
    fl._data = {}
    r = await fl.async_step_finish_setup()
    return list(r["menu_options"])


def fallback():
    """switch writes in the five modes over 3 cycles while no solve has ever succeeded."""
    def run(mode):
        with clock():
            hass, e, coord = seed({"heat_pump_switch_entity": "switch.hp"}, {"switch.hp": "off"})
            calls = rec(hass); coord._mode = mode

            async def no(*a, **k): return "no"
            coord.async_run_optimization = no
            d = None
            for i in range(3):
                dt_util.freeze(C.NOW + timedelta(minutes=30 * i)); d = asyncio.run(coord._async_update_data())
        return [s for a, s, _ in calls if a == "switch"], bool(d.get("space_plan") or d.get("dhw_plan"))
    g = {m: run(m) for m in (c.MODE_AUTO, c.MODE_ECONOMY, c.MODE_BOOST, c.MODE_COMFORT, c.MODE_OFF)}
    return sum("turn_on" in v[0] for v in g.values()), f"(switch calls, has plan) {g}"


def configure():
    """sensor slots whose options page is not the page their diagram box names, by the option-row table."""
    card = (PKG / "www/heatpump-optimizer-card.js").read_text()
    body = re.search(r"SETUP_CONFIGURE_PAGE\s*=\s*\{(.*?)\}", card, re.S).group(1)
    pages = dict(re.findall(r"(\w+):\s*\"([^\"]+)\"", body))
    en = {k: v for k, v in re.findall(r"\"([\w.]+)\":\s*\"([^\"]*)\"", card[:card.index("status.fallback")])}
    titles = {v["title"]: k for k, v in STR["options"]["step"].items() if "title" in v}
    bad, n, pp = [], 0, {}
    for key, place, *_ in setup_slots.SLOTS:
        if place not in pages: continue
        n += 1; want = titles.get(en.get(pages[place], ""))
        have = {r.step for r in cf._OPTION_FIELDS if r.key == key}
        if want not in have: bad.append(key)
        pp.setdefault(place, set()).update(have)
    return len(bad), f"of {n}; pages per box { {k: len(v) for k, v in pp.items()} }"


def idle_reason():
    """production idle codes absent from the card doc's list."""
    from heatpump_optimizer import payload
    t = " ".join((ROOT / "docs/dashboard-card.md").read_text().split())
    s = re.search(r"the list is that reason: (.*?)\. Otherwise", t).group(1)
    return int("silent" not in s and "idle_silent_mode" in payload.IDLE_REASONS), f"codes {sorted(payload.IDLE_REASONS)}; sentence: {s[:400]}"


def currency_label():
    """money fields labelled in the feed's currency while the notice says they carry the configured one."""
    st = {"sensor.price": {"state": "0.1", "attributes": {"unit_of_measurement": "EUR/kWh"}}}
    hass = F._make_hass(st)
    stored = {"price_entity": "sensor.price", "price_source": "entity", "wood_furnace_enabled": True, "peak_tariff_enabled": True, "pv_enabled": True}
    with patch.object(ir, "async_create_issue") as mk:
        co._audit_price_units(hass, stored)
    ph = next((k.kwargs["translation_placeholders"] for k in mk.call_args_list if k.kwargs.get("translation_key") == "price_currency_mismatch"), None)
    conf = cur.resolve_currency(hass); lab = []
    for page in F.walk_menu_tree()["reachable_pages"]:
        for f in F.inspect_step("options", page, stored=stored, states=st)["fields"]:
            u = str((f["selector_config"] or {}).get("unit_of_measurement", ""))
            if re.match(r"(EUR|SEK)\b", u): lab.append(u[:3])
    txt = STR["issues"]["price_currency_mismatch"]["description"]
    return lab.count("EUR"), f"configured {conf}, labels {dict((x, lab.count(x)) for x in set(lab))}; text: {txt.format(**ph)[:420] if ph else None}"


def lower_floor():
    """pages under options.step whose strings carry the lower_floor_temp_entity label and that are zone pages."""
    pages = {s for s, v in STR["options"]["step"].items() if "lower_floor_temp_entity" in json.dumps(v)}
    r = {x.step for x in cf._OPTION_FIELDS if x.key == "lower_floor_temp_entity"}
    return int(not any(p.startswith("thermal_model") for p in pages | r)), f"label on {sorted(pages)}, rendered on {sorted(r)}"


def factory():
    """option keys kept by the reset that hold no entity and that the text does not name, a reader's strict list."""
    keys = {r.key for r in cf._OPTION_FIELDS if r.key}
    kept = [k for k in keys if k in ec.FACTORY_KEPT and not k.endswith(("_entity", "_entities"))]
    txt = STR["options"]["step"]["factory_reset"]["description"]
    un = sorted(k for k in kept if re.match(r"ecl110|solar_forecast_source|modbus_prefill", k))
    d, o = ec.factory_settings({}, {k: 1 for k in un}, two_zone=False, dhw=True, wood=False)
    un = [k for k in un if k in o or k in d]
    return len(un), f"{un}; other non-entity kept keys {sorted(set(kept) - set(un))}; text: {txt[:600]}"


def room_reset():
    """learned stores a coordinator owns that the learned-values reset does not list."""
    names = [n for n, _ in co._FACTORY_VOID]
    with clock():
        coord = seed({"room_source_a_kind": "stove"})[2]
        stores = {getattr(s, "key", getattr(s, "_key", str(s))) for s in co._restored_stores(coord)}
        room = boost._room_source_store(coord); rk = getattr(room, "key", getattr(room, "_key", str(room)))
    return int(rk not in stores), f"void {names}; room store {'in' if rk in stores else 'NOT in'} the reset's stores"


def comfort_band():
    """hours of the day (two mistaken configs) where the band is empty, i.e. impossible to satisfy (claimed: permanent)."""
    n, ev = 0, {}
    for nm, cfg in (("night_above_day", {"comfort_temp_day": 20.0, "comfort_temp_night": 22.0}), ("empty_window", {"day_start_hour": 22, "day_end_hour": 6}), ("CONTROL min>max", {"min_temperature": 25.0, "max_temperature": 22.0})):
        with clock():
            oc = seed(cfg)[2]._opt_config
        b = [oc.get_temp_bounds(h, C.NOW) for h in range(24)]
        ev[nm] = sum(lo > hi for lo, hi in b)
    return ev["night_above_day"] + ev["empty_window"], f"{ev}"


def flow_hint():
    """degC over inlet + lift written at full power with power feedback off (text: 0)."""
    lo, hi = pa.flow_setpoint_for_level(1.0, 1.0, 4.0, 55.0, 35.0), pa.flow_setpoint_for_level(4.0, 1.0, 4.0, 55.0, 35.0)
    ns = types.SimpleNamespace
    g = {t: pa._dhw_gate_c(ns(state=ns(dhw_temperature=t, dhw_start_hysteresis_k=5.0))) for t in (10.0, 20.0, 24.0, 25.0, 40.0, None)}
    return hi - lo, f"level map floor {lo} full {hi}; hot-water gate by tank {g} (stated 30)"


def wood():
    """currency code in the simulate_plan wood-price text vs the code the options page renders on a EUR feed."""
    t = STR["services"]["simulate_plan"]["fields"]["wood_price_sek_m3"]["description"]
    st = {"sensor.price": {"state": "0.1", "attributes": {"unit_of_measurement": "EUR/kWh"}}}
    u = {(f["selector_config"] or {}).get("unit_of_measurement") for p in F.walk_menu_tree()["reachable_pages"]
         for f in F.inspect_step("options", p, stored={"price_entity": "sensor.price", "price_source": "entity", "wood_furnace_enabled": True}, states=st)["fields"] if f["key"] == "wood_price_sek_m3"}
    return int("SEK" in t and not any("SEK" in str(x) for x in u)), f"text {t!r}; options unit {u}"


def setpoint():
    """tank sizes 150..500 L (5 sizes, everything else default) whose recommendation is flagged not covering."""
    g = {}
    with clock():
        for v in (None, 150, 180, 200, 300, 500):
            co_ = seed({"dhw_enabled": True, **({"dhw_tank_volume": v} if v else {})})[2]
            a = co_._dhw_setpoint_sweep(1.0)
            g[v or "default"] = (a["recommended_setpoint"], a["covers_heaviest_window"], a["heaviest_window_kwh"])
        cur_ = {s: seed({"dhw_enabled": True, "dhw_setpoint": s})[2]._dhw_setpoint_sweep(1.0)["recommended_setpoint"] for s in (50, 55, 60)}
    card = (PKG / "www/heatpump-optimizer-card.js").read_text()
    return sum(not v[1] for k, v in g.items() if k != "default"), f"(setpoint, covers, kWh) {g}; card reads the flag: {'covers_heaviest_window' in card}; recommended at current setpoint {cur_}"


def grade():
    """machine grade with only a COP sensor and a power meter (text: none); heat price / (price/COP) with a 0.25 loss."""
    with clock():
        co_ = seed({c.CONF_COP_ENTITY: "sensor.cop", c.CONF_POWER_ENTITY: "sensor.p"})[2]
        co_._cop_baseline = {(2, "space"): [2.4, 40]}
        m = co_._scores_view(co.model_restart_advice(co_))["machine"]
        co2 = seed({"heat_pump_cop_partload_derate": 0.25, "heat_pump_min_power": 1, "heat_pump_max_power": 5})[2]
        r = solve(co2); fc = co2._build_data_dict()["space_plan"]["forecast"]
        ratio = [fc[i]["heat_price"] / (r.prices[i] / r.space_cop[i]) for i in range(len(fc)) if r.power_schedule[i] > 1.2]
    s = m["score"] if isinstance(m, dict) else m
    return round(max(ratio), 3), f"machine score {s}; ratios over {len(ratio)} heating steps {min(ratio):.3f}..{max(ratio):.3f} (note's claim: 1.000)"


def _jobs(f):
    import yaml
    return list(yaml.safe_load((ROOT / f).read_text())["jobs"])


def dev_docs():
    """development-page statements re-derived here that the tree contradicts."""
    import closure, gate_lock, golden, prelude
    sel = lambda *f: closure.select(list(f))["run"]
    with contextlib.redirect_stdout(io.StringIO()):
        PF = "custom_components/heatpump_optimizer/"
        a = {"card.mjs (3)": len(sel("tests/card.mjs")), "card JS (5)": len(sel(PF + "www/heatpump-optimizer-card.js")), "optimizer (14)": len(sel(PF + "optimizer.py")), "config flow (4)": len(sel(PF + "config_flow.py", PF + "strings.json", PF + "translations/en.json", PF + "translations/sv.json")), "frontend.py in card JS": any("frontend.py" in s for s in sel(PF + "www/heatpump-optimizer-card.js"))}
    a["fixtures (55)"] = len(glob.glob("tests/golden/*.json")); a["scenarios (49)"] = len(golden.SCENARIOS)
    def lease(name):  # needs_lease takes the PATH of a scope file; a bare name is unreadable and always answers "lease"
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".scope") as t:
            t.write(name + "\n"); t.flush()
            return gate_lock.needs_lease(t.name)
    a["leases"] = {k: lease(k) for k in ("tests/stress.py", "tests/harness_headers.py", "tests/features.py", "tests/open_meteo.py")}
    a["bare name, unreadable"] = {k: gate_lock.needs_lease(k + "\n") for k in ("tests/harness_headers.py", "tests/open_meteo.py")}
    a["ci jobs"] = _jobs(".github/workflows/ci.yml"); a["refresh in any workflow"] = [os.path.basename(p) for p in glob.glob(".github/workflows/*.yml") if "refresh" in _jobs(p)]
    a["docs/decisions exists"] = Path("docs/decisions").exists(); a["0011 at governance"] = Path("dev/governance/decisions/0011-app-authored-identity.md").is_file()
    a["fixer cites old"] = Path("dev/governance/roles/fixer.md").read_text().count("docs/decisions/"); a["orchestrator cites old"] = Path("dev/governance/roles/orchestrator.md").read_text().count("docs/decisions/")
    seat = [p for p in glob.glob("tools/audit/seat/*") if p.endswith((".py", ".sh"))]
    a["seat without --self-test"] = sum("self-test" not in Path(p).read_text(errors="replace") and "selftest" not in Path(p).read_text(errors="replace") for p in seat); a["seat files"] = len(seat)
    ctx = prelude.context("push", {"before": "B"}, {"GITHUB_SHA": "H", "GITHUB_REF": "refs/heads/main", "GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "5"})
    for nm, fl in (("docs push", ["docs/usage.md"]), ("NULL product push", [PF + "optimizer.py"])):
        o = prelude.outputs(ctx, None, lambda p, q=None: (200, {}, {"workflow_runs": []}), push_range=lambda x, g, fl=fl: ("B", fl), selftests=lambda x: "none")[0]
        a[nm] = {"scope": o["scope"], "legs": json.loads(o["legs"])}
    a["browser stood down on docs PR"] = "browser" in prelude.stand_down(["docs/usage.md"], False)
    return int(a["card JS (5)"] != 5) + int(a["card.mjs (3)"] != 3) + int(a["optimizer (14)"] != 14) + int(a["config flow (4)"] != 4) + int(a["fixtures (55)"] != 55), json.dumps(a)


def preheat():
    """heating steps tagged 'pre-heating before colder weather' whose next 12 h get no colder, wind burst vs a real -15 K drop."""
    n = 96
    def run(temp, wind):
        with clock():
            hlf = np.array([1 + 0.05 * w for w in wind])
        room = np.full(n + 1, 21.0)
        return opt.classify_space_steps(np.full(n, 2.0), np.linspace(1, 2, n), room, np.full(n, 17.0), hlf, None, n)
    wind = np.zeros(n); wind[30:50] = 8
    drop = np.where(np.arange(n) < 48, 0.0, -15.0)
    a = run(np.zeros(n), wind); b = run(drop, np.zeros(n))
    import inspect
    return a.count("preheat_weather"), f"tagged steps are the windy ones: {[i for i, r in enumerate(a) if r == 'preheat_weather'] == list(range(30, 50))}; drop, calm: {b.count('preheat_weather')}; temperature a parameter: {any('outdoor' in p for p in inspect.signature(opt.classify_space_steps).parameters)}"


def solar():
    """kWh reported as covered by surplus over min(power, surplus), 3 kW heating under a PV day peaking at 1 kW."""
    n = 96
    s = np.clip(np.sin((np.arange(n) - 32) / 32 * np.pi), 0, None) * (np.arange(n) < 64); p = np.full(n, 3.0)
    r = opt.classify_space_steps(p, np.linspace(1, 2, n), np.full(n + 1, 21.0), np.full(n, 17.0), np.ones(n), s, n)
    k = narrative.group_by_reason(list(p), [1.0] * n, r, 0.25)["solar_surplus"]["kwh"]
    cov = float(np.minimum(p, s).sum() * .25)
    return round(k / cov, 2), f"reported {k} covered {cov:.2f}; surplus >= power null: {round(narrative.group_by_reason([0.5]*n, [1.0]*n, opt.classify_space_steps(np.full(n,.5), np.linspace(1,2,n), np.full(n+1,21.), np.full(n,17.), np.ones(n), np.where(s>0,2.,0.), n), .25)['solar_surplus']['kwh'] / float(np.where(s>0,.5,0).sum()*.25), 2)}"


def translations():
    """leaves of the six constraint keys with no mention of the constraint, by a word list read off the printed leaves."""
    keys = {"services/apply_topology/fields/tank_coupling/description": "omit", "services/apply_topology/fields/pump_inlet/description": "omit",
            "services/set_thermal_parameters/fields/house_thermal_mass/description": "zone", "services/set_thermal_parameters/fields/house_heat_loss_coefficient/description": "zone",
            "options/step/thermal_model/data_description/house_thermal_mass": "zone", "options/step/assistant/data_description/house_thermal_mass": "zone"}
    zone = {"sv": "två zoner|tvåzon", "de": "zwei Zonen|Zwei-Zonen|Zweizonen", "da": "to zoner|tozone", "nb": "to soner|tosone", "fi": "kahden vyöhyk|kaksivyöhyk"}
    omit = {"sv": "utelämna|utelämnas", "de": "weglassen|auslassen", "da": "udelad", "nb": "utelat", "fi": "jätä|pois"}
    tr = {l: json.loads((PKG / f"translations/{l}.json").read_text()) for l in ("en", *zone)}
    get = lambda d, k: functools.reduce(lambda a, b: a[b], k.split("/"), d)
    bad = [(l, k.split("/")[1], k.split("/")[-2] if k.endswith("description") else k.split("/")[-1]) for k, w in keys.items() for l in zone
           if not re.search((omit if w == "omit" else zone)[l], get(tr[l], k), re.I)]
    # names: the English leaf prints a label verbatim; the translation does not print that language's label verbatim
    refs = {"Two-zone model": "options/step/thermal_model_zones/title", "Pump duty control": "options/step/entities_pump/data/pump_duty_mode", "Room Temperature Spread": "entity/sensor/room_temperature_spread/name", "DHW Mixed Water": "entity/sensor/dhw_mixed_water/name"}
    leaves = {}

    def walk(n, p=""):
        for k, v in n.items():
            walk(v, p + k + "/") if isinstance(v, dict) else leaves.__setitem__(p + k, v)
    walk(tr["en"])
    nm = sorted({(l, k) for k, v in leaves.items() for n, ref in refs.items() if n in v and len(v) > len(n) + 15 for l in zone
                 if get(tr[l], ref).split(" (")[0].lower() not in str(get(tr[l], k)).lower()})
    return len(bad), f"{bad}; four labels not printed verbatim {len(nm)}: { {l: sum(a == l for a, _ in nm) for l in zone} } {[(l, k.split('/')[-1]) for l, k in nm]}"


ALL = [fee_rules, lag, snapshot, ha_stop_writes, removal, fuse, how_fire, how_floor, how_steps, how_starts, how_sun, how_price, how_window, interval_learner, interval_sweep, steps_rows, hold, off_displace, startup, finish, fallback, configure, idle_reason, currency_label, lower_floor, factory, room_reset, comfort_band, flow_hint, wood, setpoint, grade, dev_docs, preheat, solar, translations]
if __name__ == "__main__":
    want = sys.argv[1:]
    c0, t0 = time.process_time(), time.thread_time()
    for f in ALL:
        if want and f.__name__ not in want: continue
        try:
            v, n = f(); print(f"RESULT {f.__name__}={v}  | {f.__doc__}\n  NOTE {n}")
        except Exception:
            print(f"ERROR {f.__name__}: {traceback.format_exc(limit=-3)}")
    print(f"RESULT thread_factor={(time.process_time()-c0)/max(time.thread_time()-t0,1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}")
