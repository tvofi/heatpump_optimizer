#!/usr/bin/env python3
"""D6.M2 catch-up, round 12, second set (findings 21-45): claims production contradicts. Shared helpers: findings.py.

Metric: per finding, a count (or the value named in its unit) keyed on what production DELIVERS when driven; the quoted
sentence is asserted present first (else GONE <name> and RESULT <name>=0; no live finding has value 0).
RUN (export root):  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/catchup-m2/findings2.py [--only NAME ...] [--perturb]
--perturb applies an IN-MEMORY change of production (restored in finally); PERTURB <name>: <base> -> <new> OK|NOT-MOVED.
Needs node (card findings, run through tests/card_rig.mjs).
Expected (RESULT, baseline): configure_button_slots=26; nonadmin_assign_hint=1; grade_without_heat_reading=100;
dhw_setpoint_covers=9; comfort_band_never=2; feedback_off_lift=2; solar_tag=2000; wood_price_currency=100.0;
room_source_survives_reset=2; sweep_levels=3; long_interval_learner=1; price_factor_guard=9.47; open_window_freeze=4;
startup_states=2; dhw_gate_low=22; dev_doc_claims_{tests_readme=8, contributing=1, web_fragments=1, orchestrator=2,
fixer=1, dev_readme=1, audit_readme=14}; translation_constraints=18; translated_names=17; removal_handed_back=10;
ha_stop_writes_missing=9; fuse_ceiling_without_guard=5.0 (kW, limit 3.68); irradiance_sensor_horizon=100;
start_profiles=2; ceiling_probe_length=5.
Baseline: d8af6f3341834f62e33cd4fb592d1e2929ca4a17."""
import asyncio, contextlib, dataclasses, glob, importlib, io, itertools, json, os, pathlib, re, subprocess, sys, types
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import findings as f1
from findings import (C, F, c, cf, co, boost, np, patch, say, norm, clock, seed, record, note, ir, lib, STR, STRF, CARD,
                      CFG, HIW, PKG, timedelta, timezone, dt_util, opt, pa)

f1.FINDINGS.clear()
finding = f1.finding
for _p in ("tools/ci", "tools/pr"):
    sys.path.insert(0, str(lib.ROOT / _p))
from datetime import datetime
import yaml
import plants as P
from harness import FakeEntry, FakeState, ha_stop, ha_unload_entry
import heatpump_optimizer as integ
from heatpump_optimizer import (comfort_band, learning_freeze, narrative, off_restore, price_model, services as svc,
                                setup_slots, sysid, thermal_model as tm, wood_fuel)

ENF = "custom_components/heatpump_optimizer/translations/en.json"


@contextlib.contextmanager
def quiet():
    with clock(), contextlib.redirect_stdout(io.StringIO()):
        yield


@contextlib.contextmanager
def patches(*ps):
    with contextlib.ExitStack() as s:
        for p in ps:
            s.enter_context(p)
        yield


# ---- card (node) --------------------------------------------------------------
JS = r"""
import fs from "fs"; import vm from "vm";
import { makeCardContext, loadCard, buildCard, frozenDateClass, qaTopologies, DEFAULT_SPACE as S, DEFAULT_DHW as D, CARD_PATH } from "./tests/card_rig.mjs";
let src = fs.readFileSync(CARD_PATH, "utf8");
for (const [a, b] of JSON.parse(process.env.REPL || "[]")) { if (!src.includes(a)) throw new Error("perturbation anchor gone: " + a); src = src.replace(a, b); }
const NOW = Date.parse("2026-01-15T12:00:00Z");
const x = makeCardContext(); const Card = loadCard(x.ctx, src); x.ctx.Date = frozenDateClass(Date, NOW);
const topo = { ...qaTopologies().base };
const fc = Array.from({ length: 96 }, (_, i) => ({ t: new Date(NOW + i * 900000).toISOString(), price: 0.5, outdoor: 1, room: 21, space_power: 0, dhw_power: 0, dhw_temp: 50, price_known: true, reason: "idle" }));
const states = { [S]: { state: "3", attributes: { plan_kind: "space", forecast: fc, setup_topology: topo } }, [D]: { state: "3", attributes: { plan_kind: "dhw", forecast: fc } } };
const page = (admin) => { const el = buildCard(Card, states, {}, { user: { is_admin: admin } }); const h = el._setupPageHtml(); return [/Click any sensor to assign it/.test(h), el.setup.openPicker("indoor_temp_entity", true)]; };
const ev = (e) => vm.runInContext(e, x.ctx);
console.log("@@" + JSON.stringify({ admin: page(true), user: page(false), pages: ev("SETUP_CONFIGURE_PAGE"), en: ev("STRINGS.en") }));
"""


def card(repl=()):
    out = subprocess.run(["node", "--input-type=module", "-e", JS], cwd=lib.ROOT, capture_output=True, text=True, timeout=40,
                         env={**os.environ, "REPL": json.dumps(list(repl))})
    assert out.returncode == 0, out.stderr[-400:]
    return json.loads(next(line for line in out.stdout.splitlines() if line.startswith("@@"))[2:])


# 21 --------------------------------------------------------------------------
@finding("configure_button_slots", "box_slots_on_another_page")
def configure_button():
    say("docs/dashboard-card.md", "Every card ends with a **Configure** button naming the options page")
    say(CARD, "→ the page named on the button.")
    d = card()
    titles = {v["title"]: k for k, v in STR["options"]["step"].items() if "title" in v}
    box = {place: titles[d["en"][key]] for place, key in d["pages"].items()}
    slots = [(key, place) for key, place, *_ in setup_slots.SLOTS if place in box]

    def measure():
        wrong = [k for k, place in slots if not any(r.key == k and r.step == box[place] for r in cf._OPTION_FIELDS)]
        note(f"{len(slots)} setup slots in card boxes; field not on the named page: {len(wrong)}")
        return len(wrong)
    extra = []
    for k, place in slots:
        row = next((r for r in cf._OPTION_FIELDS if r.key == k), None)
        if row is not None:
            extra.append(row._replace(step=box[place]))
    return measure, lambda: patch.object(cf, "_OPTION_FIELDS", (*cf._OPTION_FIELDS, *extra))


# 22 --------------------------------------------------------------------------
@finding("nonadmin_assign_hint", "hints_that_do_nothing")
def nonadmin():
    say(CARD, "Click any sensor to assign it, or to clear it.")
    repl = [()]

    def measure():
        d = card(repl[0])
        note(f"(hint shown, picker opens) null admin {d['admin']}; non-admin {d['user']}")
        return int(d["user"][0] and not d["user"][1])

    @contextlib.contextmanager
    def perturb():
        repl[0] = [("if (!isAdmin(this.host.hass)) return false;\n    this.pickerKey", "this.pickerKey")]
        try:
            yield
        finally:
            repl[0] = ()
    return measure, perturb


# 23 --------------------------------------------------------------------------
@finding("grade_without_heat_reading", "machine_grade")
def grade():
    say(CARD, "metered heat reading there is no grade at all.")

    def measure():
        def score(cfg):
            with quiet():
                hass, entry, coord = seed(cfg)
                coord._cop_baseline = {(2, "space"): [3.0, 25]}
                s = coord._scores_view(co.model_restart_advice(coord))
            m = s["machine"]
            return m["score"] if isinstance(m, dict) else m
        got = score({c.CONF_COP_ENTITY: "sensor.cop", c.CONF_POWER_ENTITY: "sensor.p"})
        note(f"COP sensor + power meter, no heat reading: machine grade {got}; null power meter only: {score({c.CONF_POWER_ENTITY: 'sensor.p'})}")
        return 0 if got is None else round(got)
    cap = tm.InstallCapability
    orig = cap.cop_measured
    return measure, lambda: patch.object(cap, "cop_measured", lambda self, dhw: self.measured_heat and orig(self, dhw))


# 24 --------------------------------------------------------------------------
@finding("dhw_setpoint_covers", "uncovering_recommendations")
def dhw_covers():
    say(CARD, "Cheapest setpoint that still covers your heaviest draw.")
    cls = co.HeatPumpOptimizerCoordinator

    def measure():
        cells, bad = 0, []
        for tank, use in itertools.product((100, 200, 300, 500), (100, 300, 500)):
            with quiet():
                hass, entry, coord = seed({"dhw_tank_volume": tank, "dhw_enabled": True, "dhw_daily_consumption": use, "dhw_setpoint": 55})
                a = coord._dhw_setpoint_sweep(1.0)
            cells += 1
            if a.get("recommended_setpoint") is not None and not a["covers_heaviest_window"]:
                bad.append((tank, use, a["recommended_setpoint"]))
        note(f"{cells} (tank L, L/day) cells; recommended but not covering: {bad}; null cells (covering): {cells - len(bad)}")
        return len(bad)
    orig = cls._dhw_setpoint_sweep

    def honest(self, *a, **k):
        r = orig(self, *a, **k)
        return r if r.get("covers_heaviest_window") else {**r, "recommended_setpoint": None}
    return measure, lambda: patch.object(cls, "_dhw_setpoint_sweep", honest)


# 25 --------------------------------------------------------------------------
@finding("comfort_band_never", "variants_of_2")
def comfort():
    say(STRF, "the plan keeps running, just in permanent slight violation of a band it can never satisfy")

    def run(cfg):
        with quiet():
            hass, entry, coord = seed(cfg)
            with patch.object(ir, "async_create_issue") as made:
                coord._audit_comfort_band()

            async def go():
                await coord._update_current_state()
                await coord.async_run_optimization()
            asyncio.run(go())
            t = np.array(coord._optimization_result.room_temp_trajectory)
            lo, hi = coord._opt_config.min_temp, coord._opt_config.max_temp
        return made.called, int(((t < lo - 1e-6) | (t > hi + 1e-6)).sum())

    def measure():
        got = {n: run(cfg) for n, cfg in (("night_above_day", {"comfort_temp_day": 20.0, "comfort_temp_night": 22.0}),
                                          ("day_window_empty", {"day_start_hour": 22, "day_end_hour": 6}))}
        note(f"(issue raised, steps outside band) {got}; control min 22 above target 21: {run({'min_temperature': 22.0})}")
        return sum(raised and out == 0 for raised, out in got.values())
    orig = comfort_band.violations
    return measure, lambda: patch.object(comfort_band, "violations", lambda a, b: [
        v for v in orig(a, b) if v.variant not in ("night_above_day", "day_window_empty")])


# 26 --------------------------------------------------------------------------
@finding("feedback_off_lift", "levels_not_inlet_plus_lift")
def feedback_off():
    say(STRF, "Off writes the inlet plus the lift.")
    now = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)
    ns = types.SimpleNamespace

    def target(kw):
        hass = F._make_hass()
        hass.states.set("number.sp", FakeState("30", attributes={"max": 70, "unit_of_measurement": "°C"}))
        hass.states.set("sensor.ret", FakeState("30", attributes={"unit_of_measurement": "°C", "device_class": "temperature"}))
        conf = {"space_setpoint_entity": "number.sp", "space_setpoint_unit": "flow", "pump_duty_mode": "control",
                "heat_pump_return_temp_entity": "sensor.ret", "space_setpoint_power_feedback": False}
        plan = ns(timestamps=[now], power_schedule=[kw], optimal_setpoints=[22.0], dhw_power_schedule=[0.0], duty_floor_kw=None,
                  solve_band=None, predictive_info={})
        state = ns(outdoor_temperature=0.0, room_temperature=21.0, dhw_temperature=None, space_start_hysteresis_k=None,
                   dhw_start_hysteresis_k=None)
        inp = pa.ArbiterInputs(hass, conf, "auto", plan, False, False, state,
                               ns(curve_flow_temp=lambda o: None, params=tm.ThermalParameters.from_config({})),
                               ns(min_electrical_power=1.0, max_electrical_power=4.0), {}, None, False,
                               entry=ns(entry_id="e", data={}, options={}))
        return round(float(pa._flow_target(inp, "space", now)), 2)

    def measure():
        got = {kw: target(kw) for kw in (1.0, 2.5, 4.0)}
        lift = got[1.0] - 30.0
        note(f"return 30, written at floor/mid/full kW {got}; inlet+lift {30 + lift} (floor is the null)")
        return sum(abs(v - (30 + lift)) > 0.01 for v in got.values())
    orig = pa._map_inputs

    def floor_only(*a, **k):
        m = orig(*a, **k)
        return dataclasses.replace(m, level_kw=m.low_kw) if dataclasses.is_dataclass(m) else m._replace(level_kw=m.low_kw)
    return measure, lambda: patch.object(pa, "_map_inputs", floor_only)


# 27 --------------------------------------------------------------------------
@finding("solar_tag", "tagged_over_covered_kwh")
def solar():
    say("custom_components/heatpump_optimizer/narrative.py", "{kwh} kWh covered by solar surplus ({cost} {currency})")

    def measure():
        n = 96
        power, surplus = np.zeros(n), np.zeros(n)
        power[3], surplus[3] = 2.0, 0.001
        reasons = opt.classify_space_steps(power, np.linspace(1, 2, n), np.full(n + 1, 21.0), np.full(n, 17.0), np.ones(n), surplus, n)
        tagged = narrative.group_by_reason(list(power), [1.0] * n, reasons, 0.25).get("solar_surplus", {}).get("kwh", 0.0)
        covered = float(np.minimum(power, surplus).sum() * 0.25)
        note(f"tagged solar_surplus {tagged} kWh, surplus actually available {covered} kWh")
        return round(tagged / covered)
    orig = opt.classify_space_steps

    def strict(power, prices, rooms, floor, hlf, surplus, n, *a, **k):
        return orig(power, prices, rooms, floor, hlf, np.where(surplus >= power, surplus, 0.0), n, *a, **k)
    return measure, lambda: patch.object(opt, "classify_space_steps", strict)


# 28 --------------------------------------------------------------------------
@finding("wood_price_currency", "added_to_eur_total_per_100_entered")
def wood_price():
    say(STRF, "What-if firewood price in SEK per billed cubic metre.")

    def measure():
        with quiet():
            hass, entry, coord = seed({"price_source": "entity", "price_entity": "sensor.p", "wood_type": "birch",
                                       "wood_packing": "packed", "wood_price_sek_m3": 100.0, "wood_furnace_efficiency": 80},
                                      {"sensor.p": {"state": "0.1", "attributes": {"unit_of_measurement": "EUR/kWh"}}})
            hass.states.set("sensor.p", FakeState("0.1", attributes={"unit_of_measurement": "EUR/kWh"}))
            asyncio.run(coord._update_current_state())
            overrides = {"wood_slots": [{"start": C.NOW.isoformat(), "end": (C.NOW + timedelta(hours=2)).isoformat(), "liters": 1000}],
                         "wood_price_sek_m3": 100.0}
            money = wood_fuel.simulate_wood_slots(overrides, coord.effective_config, 96, 0.25, C.NOW)[2]
        note(f"currency {coord.currency}; 1 m3 at 100 entered adds {money} {coord.currency}")
        return round(money, 2)
    orig = wood_fuel.simulate_wood_slots

    def converted(*a, **k):
        err, kw, money = orig(*a, **k)
        return err, kw, money * 0.09  # any SEK->EUR rate: the sentence says the entry is SEK
    return measure, lambda: patch.object(wood_fuel, "simulate_wood_slots", converted)


# 29 --------------------------------------------------------------------------
@finding("room_source_survives_reset", "learned_values_left")
def room_reset():
    say(STRF, "everything the optimizer has learned about your house is forgotten")
    say(CFG, "**Learned values**: every learner starts again from the settings")
    from heatpump_optimizer import room_source as rs

    def measure():
        with quiet():
            hass, entry, coord = seed({"room_source_a_kind": "stove"})
            svc.async_register_services(hass)

            async def go():
                await coord._update_current_state()
                slots = rs.states_for(coord)
                slots["a"] = dataclasses.replace(slots.get("a") or rs.SlotState(), coeff_kw_per_k=0.2, coeff_samples=20, tau_h=4.0, tau_samples=10)
                coord._house_heat_loss_scale, coord._house_heat_loss_samples = 1.2, 20
                await boost.persist_room_source(coord, coord._ctx._config.raw, throttle=False)
                await coord._async_save_thermal_learning()
                await hass.services.async_call(c.DOMAIN, "factory_reset", {"entry_id": entry.entry_id, "scope": "learners"},
                                               blocking=True, return_response=True)
                new = entry.runtime_data
                stored = await boost._room_source_store(new).async_load() or {}
                return new, [k for k in ("surface_coeff", "decay_hours") if (stored.get("a") or {}).get(k) is not None]
            new, left = asyncio.run(go())
        note(f"room-source values left in the store after scope=learners: {left}; control loss scale 1.2 -> {new._house_heat_loss_scale}")
        return len(left)
    stores, void = co._restored_stores, co._FACTORY_VOID

    def perturb():
        return patches(patch.object(co, "_restored_stores", lambda coord: (*stores(coord), boost._room_source_store(coord))),
                       patch.object(co, "_FACTORY_VOID", (*void, ("room_source", None))))
    return measure, perturb


# 30 --------------------------------------------------------------------------
@finding("sweep_levels", "intervals_not_5_levels_of_30_min")
def sweep():
    say(HIW, "then commands up to five levels across the configured power range, half an hour each, lowest first")
    cls = co.HeatPumpOptimizerCoordinator

    def drive(minutes):
        with quiet():
            coord = seed({"optimization_interval": minutes})[2]
        cadence = coord.update_interval.total_seconds() / 60  # one experiment step per coordinator cycle
        e = sysid.SystemIdentification(sysid.SysIdConfig())
        e.kind, e.phase = sysid.KIND_SWEEP, sysid.PHASE_ARMED
        e._sweep = tuple(enumerate(sysid.sweep_levels_kw(1.0, 5.0)))
        start, cmds = datetime(2026, 1, 15, 22, 0, tzinfo=timezone.utc), []
        for i in range(120):
            v = e.step(start + timedelta(minutes=cadence * i), 21.0, -2.0, 0.1, np.full(96, 0.1), 0, 5.0, cop=2.5,
                       house=sysid.HousePlant.of_params(tm.ThermalParameters()))
            if v is not None:
                cmds.append(round(v, 2))
            if e.phase == sysid.PHASE_DONE or not e.active:
                break
        return [(k, round(len(list(g)) * cadence)) for k, g in itertools.groupby(cmds)]

    def measure():
        got = {m: drive(m) for m in (15, 30, 60, 120)}
        for m, v in got.items():
            note(f"sweep at interval {m} min, (kW, minutes held): {v}")
        return sum(not (len(v) == 5 and all(mins == 30 for _, mins in v)) for v in got.values())
    init = cls.__init__

    def half_hour(self, *a, **k):
        init(self, *a, **k)
        self.update_interval = timedelta(minutes=30)
    return measure, lambda: patch.object(cls, "__init__", half_hour)


# 31 --------------------------------------------------------------------------
@finding("long_interval_learner", "intervals_taking_no_house_samples")
def long_interval():
    say(HIW, "each update replays the interval that just elapsed through the same model")

    def samples(minutes):
        with quiet():
            hass, entry, coord = seed({"optimization_interval": minutes, "heat_pump_power_entity": "sensor.p"})
            coord._solar_radiation_forecast = [0.0] * 48

            def put(entity, value, unit, cls_):
                hass.states.set(entity, C.FakeState(str(value), attributes={"unit_of_measurement": unit, "device_class": cls_}))
                st = hass.states.get(entity)
                st.last_updated = st.last_reported = st.last_changed = dt_util.utcnow()

            async def go():
                for i in range(int(16 * 60 / minutes)):
                    dt_util.freeze(C.NOW + timedelta(minutes=minutes * i))
                    put("sensor.indoor", 21.0 - 0.02 * (i % 3), "°C", "temperature")
                    put("sensor.outdoor", -3.0, "°C", "temperature")
                    put("sensor.p", 2.0, "kW", "power")
                    await coord._update_current_state()
                    coord._current_action = {"power": 2.0, "heat_pump_on": True, "mode": "normal"}
            asyncio.run(go())
        return coord._house_heat_loss_samples

    def measure():
        got = {m: samples(m) for m in (30, 60, 90, 120)}
        note(f"house heat-loss samples after 16 h by interval: {got} (30 min is the null)")
        return sum(v == 0 for v in got.values())
    return measure, lambda: patch.object(co, "HOUSE_LOSS_MAX_SAMPLE_HOURS", 3.0)


# 32 --------------------------------------------------------------------------
@finding("price_factor_guard", "max_normalised_factor")
def price_guard():
    text = norm(say(HIW, "normalised factors are guard-railed to"))
    lo, hi = map(float, re.search(r"guard-railed to \[([\d.]+), ([\d.]+)\]", text).groups())

    def measure():
        def run(spike):
            m = price_model.PriceShapeModel()
            day = datetime(2026, 1, 12, 12, 0, tzinfo=timezone.utc)
            for week in range(5):
                m.observe_day(day + timedelta(weeks=week), [spike if h == 18 else 1.0 for h in range(24)])
            return max(m.shapes[0] + m.shapes[1]), float(np.max(m.shape_for(day)))
        stored, served = run(100.0)
        note(f"stated [{lo}, {hi}]; after 5 spiky weekdays stored max {stored:.2f}, served max {served:.2f}; null spike 1.5x: {run(1.5)[1]:.2f}")
        return round(served, 2)
    cls = price_model.PriceShapeModel
    orig = cls.observe_day

    def railed(self, when, prices):
        used = orig(self, when, prices)
        for i in range(2):
            self.shapes[i] = [min(max(v, lo), hi) for v in self.shapes[i]]
        return used
    return measure, lambda: patch.object(cls, "observe_day", railed)


# 33 --------------------------------------------------------------------------
@finding("open_window_freeze", "sample_kinds_not_frozen")
def open_window():
    say(HIW, "and pauses all learning while it lasts")

    def measure():
        free = [s.value for s in learning_freeze.Sample
                if learning_freeze.reason(learning_freeze.Facts(ventilation=True), (), s) is None]
        note(f"sample kinds still learning with the window detector on: {free} of {len(learning_freeze.Sample)}")
        return len(free)
    orig = learning_freeze.reason
    return measure, lambda: patch.object(learning_freeze, "reason", lambda facts, keys, sample: orig(facts, keys, sample) or (
        "ventilation" if facts.ventilation else None))


# 34 --------------------------------------------------------------------------
@finding("startup_states", "states_unlike_readme")
def startup():
    say("README.md", "`idle` before there is a plan to run or once it is empty",
        "Diagnostic; unknown until the first solve, 0 for an empty one")
    classes = {}

    def measure():
        with quiet():
            hass, entry, coord = seed(preset="dhw")
            asyncio.run(coord._update_current_state())
            coord._skip_solve_once = True
            coord._async_read_inputs = coord._update_current_state  # the stub has no HTTP
            coord.data = asyncio.run(coord._async_update_data())
            found = {}
            for plat, mod in C.PLATFORMS:
                added = []
                asyncio.run(mod.async_setup_entry(hass, entry, lambda es, *a, **k: added.extend(es)))
                for e in added:
                    e.hass = hass
                    name = STR["entity"].get(plat, {}).get(e._attr_translation_key, {}).get("name")
                    found[name] = e
            steps, action = found["Optimization Schedule Steps"], found["Heat Pump Action"]
            classes.update(steps=type(steps), action=type(action))
            got = (steps.native_value, action.native_value)
        note(f"before the first solve: Schedule Steps {got[0]!r} (README: unknown), Heat Pump Action {got[1]!r} (README: idle)")
        return int(got[0] is not None) + int(got[1] != "idle")

    def perturb():
        return patches(patch.object(classes["steps"], "native_value", property(lambda self: None)),
                       patch.object(classes["action"], "native_value", property(lambda self: "idle")))
    return measure, perturb


# 35 --------------------------------------------------------------------------
@finding("dhw_gate_low", "degC_written_with_20_degC_tank")
def dhw_gate():
    text = norm(say(STRF, "the hot water one to 30 °C"))
    stated = int(re.search(r"the hot water one to (\d+) °C", text).group(1))

    def measure():
        def run(tank):
            co_ = P._PaCoord(P._PA_MODBUS, "s")
            co_.hass.states.get("number.dhw_set").attributes = {"min": 5, "max": 63}
            co_._current_state = types.SimpleNamespace(outdoor_temperature=2.0, dhw_temperature=tank,
                                                       dhw_start_hysteresis_k=2.0, space_start_hysteresis_k=None, room_temperature=21.0)
            P._pa_run(co_, 1)
            return [d.get("value") for _, _, d in co_.hass.services.calls if d["entity_id"] == "number.dhw_set"][-1]
        got = run(20.0)
        note(f"stated {stated}; written on a space-only step with a 20 degC tank: {got}; null tank 45: {run(45.0)}")
        return got
    return measure, lambda: patch.object(pa, "_dhw_gate_c", lambda inp: float(stated))


# 36 --------------------------------------------------------------------------
TR, CON, WEB, ORC, DEVR, FIX, AUD = ("tests/README.md", "docs/CONTRIBUTING.md", ".claude/workflows/web-fragments.md",
    "dev/governance/roles/orchestrator.md", "dev/README.md", "dev/governance/roles/fixer.md", "dev/audit/README.md")


def _selected(*files):
    import closure
    with contextlib.redirect_stdout(io.StringIO()):
        return closure.select(list(files))["run"]


def _prelude(event, ev, rng=None):
    import prelude
    ctx = prelude.context(event, ev, {"GITHUB_SHA": "H", "GITHUB_REF": "refs/heads/main", "GITHUB_REPOSITORY": "o/r", "GITHUB_RUN_ID": "50"})
    return prelude.outputs(ctx, None, lambda p, q=None: (200, {}, {"workflow_runs": []}),
                           push_range=lambda cx, g: rng, selftests=lambda cx: "none")[0]


def _lease(script):
    import gate_lock
    return gate_lock.needs_lease(script + "\n")


def _count(name, checks, perturb):
    """checks: {label: (file, quote, callable -> True when the sentence holds)}."""
    @finding(name, "stale_claims")
    def build():
        for file, quote, _ in checks.values():
            say(file, quote)

        def measure():
            stale = [label for label, (_, _, holds) in checks.items() if not holds()]
            note(f"{name}: stale {stale} of {list(checks)}")
            return len(stale)
        return measure, perturb


PF = "custom_components/heatpump_optimizer/"
CCK = PF + "www/heatpump-optimizer-card.js"
ROWS = {  # label: (quote, changed files, stated count)
    "card.mjs row": ("| a change to `tests/card.mjs` | 3 —", ("tests/card.mjs",), 3),
    "card JS row": ("| a change to the card's JavaScript | 5 —", (CCK,), 5),
    "config-flow row": ("| a config-flow change", tuple(PF + x for x in ("config_flow.py", "strings.json", "translations/en.json", "translations/sv.json")), 4),
    "optimizer row": ("14 — everything but `frontend.py` and `open_meteo.py`", (PF + "optimizer.py",), 14),
}


def _golden_counts():
    import golden
    names = [os.path.basename(p) for p in glob.glob(str(lib.ROOT / "tests/golden/*.json"))]
    return len(names), len(golden.SCENARIOS), sum(n.startswith("coord_") for n in names)


def _scoped_events():
    got = []
    if _prelude("merge_group", {"merge_group": {"head_sha": "H", "base_ref": "refs/heads/main", "head_ref": "x"}})["scope"] == "auto":
        got.append("merge_group")
    if _prelude("push", {"before": "B"}, ("B", ["docs/usage.md"]))["scope"] == "auto":
        got.append("light push")
    return got


def _stood_down():
    import prelude
    return "browser" in prelude.stand_down(["docs/usage.md"], False)


def _readme_perturb():
    """A closure selection, prelude and fixture directory that agree with the page."""
    import closure, golden, prelude
    select, outputs, files = closure.select, prelude.outputs, glob.glob

    def agreeing(changed, base=None):
        plan = select(changed, base)
        for _, fs, n in ROWS.values():
            if tuple(changed) == fs:
                pool = sorted(set(plan["run"]) | set(closure.selectable_scripts()),
                              key=lambda s: ("frontend" not in s, s not in plan["run"], s))
                plan["run"] = pool[:n]
        return plan

    def only_pr(ctx, *a, **k):
        out = outputs(ctx, *a, **k)
        out[0]["scope"] = "full"
        return out

    def fixtures(p, **k):
        got = files(p, **k)
        if not p.endswith("tests/golden/*.json"):
            return got
        coord = [x for x in got if os.path.basename(x).startswith("coord_")][:5]
        return coord + [x for x in got if not os.path.basename(x).startswith("coord_")][:50]
    return patches(patch.object(closure, "select", agreeing), patch.object(prelude, "outputs", only_pr),
                   patch.object(prelude, "stand_down", lambda *a, **k: []), patch.object(glob, "glob", fixtures),
                   patch.object(golden, "SCENARIOS", type(golden.SCENARIOS)(list(golden.SCENARIOS.items())[:49])
                                if isinstance(golden.SCENARIOS, dict) else golden.SCENARIOS[:49]))


_count("dev_doc_claims_tests_readme", {
    **{k: (TR, quote, (lambda fs=fs, n=n: len(_selected(*fs)) == n)) for k, (quote, fs, n) in ROWS.items()},
    "card needs frontend.py": (TR, "genuinely needs `card.mjs`, `plan_view.py` and `frontend.py`",
                               lambda: any("frontend.py" in s for s in _selected(CCK))),
    "55 fixtures": (TR, "it pins 55 fixtures (49 plan scenarios, 5", lambda: _golden_counts() == (55, 49, 5)),
    "scoped on PRs only": (TR, "On **pull requests only**, the gate runs just the scripts", lambda: _scoped_events() == []),
    "browser never scoped": (TR, "is run by its own `tests / browser` job", lambda: not _stood_down())}, _readme_perturb)


def _codeql_perturb():
    import prelude
    outputs = prelude.outputs

    def analyze(ctx, *a, **k):
        out = outputs(ctx, *a, **k)
        out[0]["legs"] = json.dumps({x: "analyze" for x in json.loads(out[0]["legs"])})
        return out
    return patch.object(prelude, "outputs", analyze)


_count("dev_doc_claims_contributing", {"push always runs CodeQL": (CON, "Once merged, the push to `main` always runs the CodeQL analysis",
    lambda: all(v == "analyze" for v in json.loads(_prelude("push", {"before": "B"}, ("B", ["docs/usage.md"]))["legs"]).values()))},
    _codeql_perturb)


def _lease_perturb():
    import gate_lock
    real = gate_lock.needs_lease
    return patch.object(gate_lock, "needs_lease", lambda s: real(s) if "stress" in s else "none")


_count("dev_doc_claims_web_fragments", {"others unleased": (WEB, "so every other script runs unleased",
    lambda: [_lease("tests/harness_headers.py"), _lease("tests/features.py")] == ["none", "none"])}, _lease_perturb)


def _paths_exist():
    real = pathlib.Path.is_file
    moved = ("0010-merge-commits-on-main.md", "0011-app-authored-identity.md")
    return patch.object(pathlib.Path, "is_file", lambda self: self.name in moved or real(self))


_count("dev_doc_claims_orchestrator", {
    "lease only for stress": (ORC, "Take it only when `MODE: FULL` or `scope.run` names `tests/stress.py`",
                              lambda: _lease("tests/harness_headers.py") != "lease"),
    "decision 0010 path": (ORC, "docs/decisions/0010-merge-commits-on-main.md",
                           lambda: (lib.ROOT / "docs/decisions/0010-merge-commits-on-main.md").is_file())},
    lambda: patches(_lease_perturb(), _paths_exist()))
_count("dev_doc_claims_fixer", {"decision 0011 path": (FIX, "`docs/decisions/0011-app-authored-identity.md`",
    lambda: (lib.ROOT / "docs/decisions/0011-app-authored-identity.md").is_file())}, _paths_exist)

DRAWN = {"prelude", "tests", "codeql", "governance", "hassfest", "validate", "kernel-points", "arch-score", "budget-raise-gate", "pr-contract", "gate"}


def _jobs_perturb():
    real = yaml.safe_load

    def load(text):
        doc = real(text)
        if "sweep-self" in doc.get("jobs", {}):
            doc["jobs"]["refresh"] = {}
        return doc
    return patch.object(yaml, "safe_load", load)


_count("dev_doc_claims_dev_readme", {"three more ci jobs": (DEVR, "`ci.yml` carries three more jobs: `cancel-superseded`",
    lambda: sorted(set(yaml.safe_load((lib.ROOT / ".github/workflows/ci.yml").read_text())["jobs"]) - DRAWN)
    == ["cancel-superseded", "refresh", "sweep-self"])}, _jobs_perturb)


@finding("dev_doc_claims_audit_readme", "seat_files_without_self_test")
def selftests():
    say(AUD, "the stateless seat instruments; each carries --self-test")

    def measure():
        files = glob.glob(str(lib.ROOT / "tools/audit/seat/*.py")) + glob.glob(str(lib.ROOT / "tools/audit/seat/*.sh"))
        bad = sorted(os.path.basename(p) for p in files if not re.search("self-?test", pathlib.Path(p).read_text(errors="replace")))
        note(f"{len(files)} seat .py/.sh files, without a self-test: {bad}")
        return len(bad)
    real = pathlib.Path.read_text
    return measure, lambda: patch.object(pathlib.Path, "read_text", lambda self, *a, **k: real(self, *a, **k) + (
        "\n# --self-test" if self.parent.name == "seat" else ""))


# 37 (+41), 40 ----------------------------------------------------------------
LANGS = ("sv", "de", "da", "nb", "fi")
TRDIR = PKG / "translations"


def import_lang_facts():
    if "lang_facts" not in sys.modules:  # it prints its own report on import
        cwd = os.getcwd()
        os.chdir(lib.ROOT)
        with patch.object(sys, "argv", ["lang_facts.py"]), contextlib.redirect_stdout(io.StringIO()):
            importlib.import_module("lang_facts")
        os.chdir(cwd)


def load_lang(lang):
    import_lang_facts()
    return {"/".join(k): v for k, v in sys.modules["lang_facts"].leaves(json.loads((TRDIR / f"{lang}.json").read_text()))}


def served(full):
    """(loader box, perturbation swapping the served translations for ``full``)."""
    box = [load_lang]

    @contextlib.contextmanager
    def perturb():
        box[0] = full
        try:
            yield
        finally:
            box[0] = load_lang
    return box, perturb


TOKENS = ("two_tank_4way", "upper_floor_thermal_mass", "lower_floor_thermal_mass")
OMIT = {"sv": r"utelämn|lämna", "de": r"weglass|leer", "da": r"udelad|lad ", "nb": r"utelat|la ", "fi": r"jätä"}
ONE = {"sv": r"en zon|enzon", "de": r"Ein-Zonen|eine Zone|einer Zone", "da": r"én zone|en zone", "nb": r"én sone|en sone|én zone", "fi": r"yksi vyöhyke|yhde"}
ONLY = {"sv": r"bara för en zon|endast|med två zoner", "de": r"Zwei-Zonen|nur für eine", "da": r"to zoner|to-zoner|kun for",
        "nb": r"to soner|tosone|bare for", "fi": r"Kaksivyöhyk|vain yhdelle"}
SAMPLE = {"omit": {"sv": "utelämna", "de": "weglassen", "da": "udelad", "nb": "utelat", "fi": "jätä"},
          "one": {"sv": "en zon", "de": "eine Zone", "da": "én zone", "nb": "én sone", "fi": "yksi vyöhyke"},
          "only": {"sv": "endast", "de": "Zwei-Zonen", "da": "to zoner", "nb": "to soner", "fi": "Kaksivyöhyke"}}


def constraint_leaves():
    """(kind, marker table, leaf, the production behaviour that makes the English constraint true)."""
    def omit_keeps():
        stored = {"tank_coupling": "joined", "pump_inlet": "joining_pipe"}
        entry = FakeEntry(data={}, options=dict(stored))
        hass = types.SimpleNamespace(config_entries=types.SimpleNamespace(async_update_entry=lambda e, options: setattr(e, "options", options)))
        with patch.object(svc, "_loaded_entries", lambda h, t: [entry]):
            asyncio.run(svc.handle_apply_topology(hass, types.SimpleNamespace(data={"dhw": False})))
        return all(entry.options.get(k) == v for k, v in stored.items())

    def refuses(field):
        coord = types.SimpleNamespace(effective_config={"two_zone_mode": "on"})
        try:
            svc._refuse_house_fields_on_two_zones([("e", coord)], {field: 0.2})
        except Exception as err:  # noqa: BLE001
            return type(err).__name__ == "ServiceValidationError"
        return False

    def hidden():
        one, two = ([x["key"] for x in F.inspect_step("options", "thermal_model", stored={"two_zone_mode": m})["fields"]] for m in ("off", "on"))
        return "house_thermal_mass" in one and "house_thermal_mass" not in two
    for x in ("tank_coupling", "pump_inlet"):
        yield "omit", OMIT, f"services/apply_topology/fields/{x}/description", omit_keeps
    for x in ("house_thermal_mass", "house_heat_loss_coefficient"):
        yield "one", ONE, f"services/set_thermal_parameters/fields/{x}/description", lambda x=x: refuses(x)
    for x in ("thermal_model", "assistant"):
        yield "only", ONLY, f"options/step/{x}/data_description/house_thermal_mass", hidden


@finding("translation_constraints", "translated_leaves_dropping_a_constraint")
def constraints():
    say(ENF, "two_tank_4way")

    def full(lang):
        en, got = load_lang("en"), load_lang(lang)
        for k in got:
            got[k] += "".join(" " + t for t in TOKENS if t in en.get(k, ""))
        for kind, _, key, _ in constraint_leaves():
            got[key] += " " + SAMPLE[kind][lang]
        return got
    load, perturb = served(full)

    def measure():
        en = load_lang("en")
        tr = {l: load[0](l) for l in LANGS}
        tokens = sorted({(l, k) for l in LANGS for k, v in en.items() for t in TOKENS if t in v and t not in tr[l].get(k, "")})
        words = []
        for _, table, key, delivered in constraint_leaves():
            assert delivered() is True, f"production no longer enforces {key}"
            words += [(l, key) for l in LANGS if not re.search(table[l], tr[l][key], re.I)]
        note(f"token drops {len(tokens)}: {tokens}")
        note(f"constraint-sentence drops {len(words)}: {words}")
        return len(set(tokens) | set(words))
    return measure, perturb


REFS = {  # English name printed in a leaf -> the leaf holding that page's or entity's rendered name
    "DHW Mixed Water": "entity/sensor/dhw_mixed_water/name", "Prediction Accuracy": "entity/sensor/prediction_accuracy/name",
    "Model Restart Advisor": "entity/sensor/model_restart_advisor/name",
    "Room Temperature Spread": "entity/sensor/room_temperature_spread/name",
    "Pump duty control": "options/step/entities_pump/data/pump_duty_mode", "Quick setup": "config/step/quick_setup/title",
    "Two-zone model": "options/step/thermal_model_zones/title", "Slab floor thermal mass": "options/step/thermal_model/data/slab_thermal_mass",
    "Cold water inlet temperature": "options/step/hot_water_tank/sections/inlet/data/dhw_inlet_temp",
    "Hot water tank and inlet": "options/step/hot_water_tank/title",
    "Lower floor temperature sensor": "options/step/entities/sections/plant/data/lower_floor_temp_entity",
    "Price the supply temperature lift": "options/step/building/sections/valve/data/flow_curve_cop_enabled",
    "Restore learned snapshot": "services/restore_learned_snapshot/name",
    "Scaled spot price": "selector/scenario_template/options/scaled", "Flat price": "selector/scenario_template/options/flat",
}


def names(text, label):
    """Does the text use the label (parenthetical tail dropped; inflected word endings allowed)?"""
    head = label.split(" (")[0]
    squash = lambda s: re.sub(r"[\s\-:]", "", s.lower())
    stem = [w[:max(4, len(w) - 3)].lower() for w in head.split()]
    return squash(head) in squash(text) or bool(re.search(r"\W+".join(re.escape(s) + r"\w*" for s in stem), text.lower()))


@finding("translated_names", "translated_leaves_naming_an_unrendered_label")
def translated_names():
    say(ENF, "Pump duty control")

    def full(lang):
        en, got = load_lang("en"), load_lang(lang)
        for k, v in en.items():
            got[k] = got.get(k, "") + "".join(" " + got[ref] for n, ref in REFS.items() if n in v and len(v) > len(n) + 15)
        return got
    load, perturb = served(full)

    def measure():
        en = load_lang("en")
        tr = {l: load[0](l) for l in LANGS}
        bad = sorted({(l, k, n) for k, v in en.items() for n, ref in REFS.items() if n in v and len(v) > len(n) + 15
                      for l in LANGS if not names(tr[l][k], tr[l][ref])})
        for x in bad:
            note(f"unrendered name: {x}")
        return len({(l, k) for l, k, _ in bad})
    return measure, perturb


# 38, 39 ----------------------------------------------------------------------
ENT = ["select.pump_mode", "number.dhw_set", "number.water_set", "switch.hp", "number.freq", "number.valve", "switch.vvc",
       "number.offset", "switch.dis", "mqtt:ecl110/displace/set", "mqtt:ecl110/command"]
ARBITER = {"select.pump_mode": dict(duties="dddddddd", idle=False, disinfect=False),
           **{e: {} for e in ("number.dhw_set", "number.water_set", "number.freq", "number.valve", "switch.vvc", "switch.dis",
                              "number.offset", "mqtt:ecl110/displace/set", "mqtt:ecl110/command")}}


async def _stop(hass, entry):
    ha_stop(hass)


STOP = [_stop]


def scenario(kind, duties="ssssssss", idle=True, disinfect=True):
    """(before, held after the optimizer wrote, after ``kind``) on tests/plants' arbiter plant."""
    saved = dt_util.DEFAULT_TIME_ZONE

    async def run():
        hass = P._r11ar_hass()
        hass.states.set("sensor.dhw", FakeState("44.0", unit="°C"))
        snap = lambda: {e: hass.states.get(e).state for e in ENT}
        base = snap()
        data = {**P._r11ar_config(), "price_source": "entity", "price_entity": "sensor.prices", "dhw_temp_entity": "sensor.dhw"}
        entry = FakeEntry(data=data, entry_id=f"f2_{next(P._R11AR_IDS)}")
        coord = P._r11ar_coord(hass, entry)
        await P._r11ar_drive(coord, duties=duties, disinfect=disinfect, idle=idle)
        held = snap()
        hour = dt_util.now().replace(minute=0, second=0, microsecond=0)
        hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
            {"start": (hour + timedelta(hours=h)).isoformat(), "value": 0.5} for h in range(48)]}))
        if kind == "remove":
            await ha_unload_entry(integ, hass, entry)
            P._r11ar_settle(hass)
            await integ.async_remove_entry(hass, entry)
        else:
            hass.config_entries.entries.append(entry)
            await STOP[0](hass, entry)
        P._r11ar_settle(hass)
        return base, held, snap()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return asyncio.run(run())
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved


@finding("removal_handed_back", "actuators_changed_back")
def removal():
    say("README.md", "Nothing else is restored on removal: a heat-curve entity is the one exception")

    def measure():
        back = []
        for e, kw in ARBITER.items():
            base, held, after = scenario("remove", **kw)
            moved, returned = held[e] != base[e], held[e] != base[e] and after[e] == base[e]
            note(f"removal {e}: before {base[e]} written {held[e]} after {after[e]}{' RESTORED' if returned else '' if moved else ' (not moved)'}")
            back += [e] if returned else []
        return len(back)

    async def nothing(*a, **k):
        return None
    return measure, lambda: patch.object(off_restore, "async_unload", nothing)


@finding("ha_stop_writes_missing", "moved_actuators_not_written_back_on_stop")
def stop_writes():
    say(CFG, "stopping), writes that value back")
    say("docs/heat-curve.md", "disable, or Home Assistant stopping), so the curve is back where the",
        "after an options change, a disable, Home Assistant stopping), writes the")

    def measure():
        base, held, after = scenario("stop")
        moved = [e for e in ENT if held[e] != base[e]]
        back = [e for e in moved if after[e] == base[e]]
        note(f"HA stop: actuators moved by the optimizer {len(moved)}, written back {back} (restoring writes delivered: {len(back)})")
        return len(moved) - len(back)

    async def stop_with_restore(hass, entry):
        ha_stop(hass)
        await off_restore.async_unload(hass, entry, entry.runtime_data.effective_config, final=True)  # stands for a stop listener running the unload restore

    @contextlib.contextmanager
    def perturb():
        STOP[0] = stop_with_restore
        try:
            yield
        finally:
            STOP[0] = _stop
    return measure, perturb


# 42 --------------------------------------------------------------------------
@finding("fuse_ceiling_without_guard", "max_planned_total_kW")
def fuse_ceiling():
    say(HIW, "becomes a hard per-step ceiling on planned space heating *plus* hot water together")
    from heatpump_optimizer.entry_config import EntryConfig

    def peak(guard):
        cfg = {"main_fuse_amperes": 16, "main_fuse_phases": 1, **({"fuse_guard_enabled": True} if guard else {})}
        with quiet():
            coord = seed(cfg, preset="dhw")[2]

            async def go():
                await coord._update_current_state()
                await coord.async_run_optimization()
            asyncio.run(go())
            r = coord._optimization_result
            return max(a + b for a, b in zip(r.power_schedule, r.dhw_power_schedule)), coord._fuse_kw()

    def measure():
        off, limit = peak(False)
        note(f"16 A single phase = {limit} kW; max planned space+DHW: guard off (default) {off:.2f}, null guard on {peak(True)[0]:.2f}")
        return round(off, 2)
    orig = EntryConfig.from_mapping.__func__

    def guarded(cls, mapping, *a, **k):
        return orig(cls, {"fuse_guard_enabled": True, **dict(mapping)}, *a, **k)
    return measure, lambda: patch.object(EntryConfig, "from_mapping", classmethod(guarded))


# 43 --------------------------------------------------------------------------
@finding("irradiance_sensor_horizon", "first_step_W_per_m2")
def irradiance():
    say(HIW, "A real measurement at the actual site beats a model, so this wins outright.")
    cls = co.HeatPumpOptimizerCoordinator

    def first(forecast):
        with quiet():
            hass, entry, coord = seed({"solar_radiation_entity": "sensor.sun"})
            hass.states.set("sensor.sun", C.FakeState("500", attributes={"unit_of_measurement": "W/m²", "device_class": "irradiance"}))
            st = hass.states.get("sensor.sun")
            st.last_updated = st.last_reported = st.last_changed = dt_util.utcnow()
            asyncio.run(coord._update_current_state())
            coord._weather_forecast = [] if forecast is None else [
                {"datetime": (C.NOW + timedelta(hours=i)).isoformat(), "temperature": 0.0, "solar_irradiance": forecast} for i in range(48)]
            coord._solar_radiation_forecast = [] if forecast is None else [float(forecast)] * 48
            return float(coord._forecast_arrays(C.NOW).solar_radiation[0]), coord._current_state.solar_radiation

    def measure():
        got, state = first(100)
        note(f"sensor 500 (state reads {state}), forecast 100: first plan step {got}; null no forecast: {first(None)[0]}")
        return round(got)
    orig = cls._forecast_arrays

    def sensor_first(self, *a, **k):
        arr = orig(self, *a, **k)
        sun = np.array(arr.solar_radiation, dtype=float)
        sun[0] = self._solar_radiation
        return arr._replace(solar_radiation=sun) if hasattr(arr, "_replace") else dataclasses.replace(arr, solar_radiation=sun)
    return measure, lambda: patch.object(cls, "_forecast_arrays", sensor_first)


# 44 --------------------------------------------------------------------------
@finding("start_profiles", "configurations_not_five")
def start_profiles():
    say(HIW, "So each space solve scores five candidate profiles cheaply")
    import r12_d6_golden_claims as g
    limit = [None]

    def scored(name):
        seen, orig = [], opt._multi_start_minimize

        def rec(objective, candidates, *a, move_starts=lambda cands, maxiter: cands, **k):
            def moved(cands, maxiter):
                out = list(move_starts(cands, maxiter))[:limit[0]]
                seen.append(len(out))
                return out
            return orig(objective, candidates, *a, move_starts=moved, **k)
        with patch.object(opt, "_multi_start_minimize", rec), contextlib.redirect_stdout(io.StringIO()):
            g.run_scenario(name, None)
        return seen[0]

    def measure():
        got = {n: scored(n) for n in ("winter_single_no_dhw", "winter_single_dhw", "winter_two_zone_no_dhw", "winter_two_zone_dhw")}
        note(f"starts scored in the first space solve: {got} (single zone is the null)")
        return sum(v != 5 for v in got.values())

    @contextlib.contextmanager
    def perturb():
        limit[0] = 5
        try:
            yield
        finally:
            limit[0] = None
    return measure, perturb


# 45 --------------------------------------------------------------------------
@finding("ceiling_probe_length", "cells_commanded_unlike_sized")
def probe_length():
    say(HIW, "for the longest step of at most two hours that keeps the room inside the comfort bound")
    cls = co.HeatPumpOptimizerCoordinator

    def commanded(minutes, sized):
        with quiet():
            cadence = seed({"optimization_interval": minutes})[2].update_interval.total_seconds() / 60
        e = sysid.SystemIdentification(sysid.SysIdConfig())
        start = datetime(2026, 1, 15, 23, 0, tzinfo=timezone.utc)
        e.kind, e.phase, e.phase_started = sysid.KIND_PROBE, sysid.PHASE_STEP, start
        e._step_hours, e._step_power, e._baseline_temp = sized, 4.0, 21.0
        n = 0
        for i in range(1, 60):
            if e.step(start + timedelta(minutes=cadence * i), 21.0, 0.0, 0.1, np.full(96, 0.1), 0, 4.0) is None:
                break
            n += 1
            if e.phase != sysid.PHASE_STEP:
                break
        return n * cadence / 60

    def measure():
        got = {(m, h): commanded(m, h) for m in (30, 60, 120) for h in (0.5, 1.0, 1.5, 2.0)}
        for m in (30, 60, 120):
            note(f"interval {m} min, sized hours -> commanded hours: {({h: got[m, h] for h in (0.5, 1.0, 1.5, 2.0)})}")
        return sum(abs(v - h) > 1e-9 for (_, h), v in got.items())
    init = cls.__init__

    def half_hour(self, *a, **k):
        init(self, *a, **k)
        self.update_interval = timedelta(minutes=30)
    return measure, lambda: patch.object(cls, "__init__", half_hour)


if __name__ == "__main__":
    sys.exit(f1.main())
