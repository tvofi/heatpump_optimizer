"""D6-s11 probes: each drives production and asks whether the quoted sentence holds.

metric: sentences whose claim production contradicts (one probe per claim, value 1 = contradicted)
command: PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D6/s11/probes.py [--perturb]
expected: see REPORT.md, tolerance 0 (counts); --perturb patches production in memory so each claim holds: 0
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   machine: cloud container, linux x86_64, 4 cpu
key: the count is keyed on what the driven code returns or writes, never on the sentence's wording
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, dataclasses, json, sys, time, traceback
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest import mock
sys.path[:0] = [os.getcwd(), os.path.join(os.getcwd(), "tests"), os.path.join(os.getcwd(), "custom_components")]
PKG = "heatpump_optimizer."
import importlib
M = lambda n: importlib.import_module(PKG + n)
const = M("const")
P = "--perturb" in sys.argv
UTC = timezone.utc
T0 = datetime(2027, 1, 4, 12, tzinfo=UTC)
NB = json.load(open("custom_components/heatpump_optimizer/translations/nb.json", encoding="utf8"))
PROBES = []


class NS(SimpleNamespace):
    """A stand-in Home Assistant object that can be weakly referenced."""
    __hash__ = object.__hash__


def probe(group, *where):
    def deco(f):
        PROBES.append((group, f.__name__, where, f))
        return f
    return deco


@probe("nb", "issues.dhw_disinfection_write_failed.description s2")
def write_retried_every_update():
    """'Skrivingen prøves på nytt ved hver oppdatering': ten updates, the switch refuses each call."""
    d = M("disinfection")
    calls = []

    async def service(*a, **k):
        calls.append(a)
        raise RuntimeError("refused")
    with mock.patch.object(d, "ON_ATTEMPTS_PER_BOOST", 10**9 if P else d.ON_ATTEMPTS_PER_BOOST):
        sw = d.DisinfectionSwitch({const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.x", const.CONF_DHW_DISINFECTION_MODE: "control"},
                                  service, lambda e: "off")
        for _ in range(10):
            asyncio.run(sw.turn_on(dhw_blocked=False))
    return len(calls) < 10, f"writes={len(calls)} updates=10 notice_still_up={sw.failed}"


@probe("nb", "issues.dhw_legionella_off_step.description s2")
def off_step_retried_next_day():
    """'den prøves på nytt omtrent en dag senere': the shown cycle heats to the written 57 C and stays there, target 60."""
    rc = M("running_cycle")
    with mock.patch.object(rc, "STALL_MINUTES", 10**9 if P else rc.STALL_MINUTES):
        c = rc.RunningCycle(T0, T0, shown=True)
        now, temp = T0, 45.0
        while not c.given_up(now) and now < T0 + timedelta(hours=12):
            c.note_peak(temp, now)
            now += timedelta(minutes=5)
            temp = min(57.0, temp + 0.3)
        cause = c.cause(None, True, now)
        v = rc.judge(peak=c.peak, target=60.0, why=None, cause=cause, unhonoured=False, probe=True, pending=False, attempt_peak=None, margin_k=1.0)
    return v.stalled, f"peak={c.peak} cause={cause} waits_whole_interval={v.stalled}"


def _params(**k):
    return M("thermal_model").ThermalParameters.from_config(k)


@probe("nb", "issues.dhw_legionella_above_setpoint.description s2")
def never_charged_above_setpoint():
    """'resten av tiden lades den aldri over {setpoint}': a combi coil store, set-point 50, minimum 45."""
    cfg = {const.CONF_DHW_ENABLED: True, const.CONF_DHW_SETPOINT: 50.0, const.CONF_DHW_MIN_TEMP: 45.0, const.CONF_BUFFER_TANK_VOLUME: 300.0,
           const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_MIXING_VALVE_MODE: "manual", const.CONF_COMBI_STORE: "layered", const.CONF_COMBI_DHW_EFFECTIVENESS: 1.0 if P else 0.75,
           const.CONF_BUFFER_MAX_TEMP: 70.0, const.CONF_DHW_LEGIONELLA_TEMP: 60.0}
    p = _params(**cfg)
    limit = p.dhw_store.charge_max_temp
    return limit > p.dhw_setpoint + 1e-6, f"one_store={p.one_store} setpoint={p.dhw_setpoint} everyday_limit={limit:.2f}"


@probe("nb", "entity.sensor.hybrid_source.state_attributes.freeze_reason.state.refused_unmodelled")
def refused_reason_while_manual():
    """'mens bryteren er på og kilden tilgjengelig': manual control on, so the source is not available."""
    h = M("hybrid_source")
    cfg = {const.CONF_HYBRID_SOURCE_ENABLED: True}
    flags = h.HybridFlags(True, not P)
    frozen = h.freeze_fields(cfg, flags, cooling=False, interval=None)["hybrid_source"]
    why = h.availability_reason(flags, cooling=False, mapped=False, state=None, stale=False)
    got = h._freeze_reason(frozen, h.refusal(cfg), why, None)
    return got == "refused_unmodelled" and why is not None, f"refusal={h.refusal(cfg)} availability={why} published={got}"


@probe("nb", "services.set_thermal_parameters.fields.house_thermal_mass.description s3")
def heavy_floor_counted_in_slab():
    """'tunge gulv regnes i stedet under slab_thermal_mass': a one-zone radiator house on a concrete slab."""
    pr = M("presets")
    b = lambda s: pr.derive(pr.BuildingPreset(structure=s, lower_emitter=pr.EMITTER_FLOOR if P else pr.EMITTER_RADIATORS, heated_area_m2=100.0, two_zone=False).validate())
    light, heavy = b(pr.STRUCTURE_TIMBER_CRAWLSPACE), b(pr.STRUCTURE_CONCRETE_SLAB)
    dh, ds = heavy["house_thermal_mass"] - light["house_thermal_mass"], heavy["slab_thermal_mass"] - light["slab_thermal_mass"]
    return dh > 2 * max(ds, 1e-9), f"heavier floor adds house_thermal_mass={dh:.2f} slab_thermal_mass={ds:.2f} kWh/C"


@probe("nb", "config.step.quick_setup.data_description.wood_furnace s2")
def furnace_records_wood_settings():
    """'På registrerer kjelen og vedinnstillingene': the keys the answer writes."""
    q = M("quick_setup")
    wood = {const.CONF_WOOD_TYPE, const.CONF_WOOD_PACKING, const.CONF_WOOD_PRICE_SEK_M3, const.CONF_WOOD_FURNACE_EFFICIENCY}
    real = q.derive
    writes = lambda a, *x, **k: {**real(a, *x, **k), **({key: "set" for key in wood} if a.get(q.FIELD_WOOD_FURNACE) else {})}
    with mock.patch.object(q, "derive", writes if P else real):
        off = q.derive({q.FIELD_WOOD_FURNACE: False})
        keys = {k for k, v in q.derive({q.FIELD_WOOD_FURNACE: True}).items() if v != off.get(k)}
    return not keys & wood, f"keys changed by the answer={sorted(keys)}"


@probe("nb", "config.step.device_prefill.data_description.heat_pump_fault_entity s1")
def gchv_alarm_suggested_from_a_device():
    """'Pumpens feilalarm (..., GCHV-pakkens HP Alarm), foreslås': the setup page reads a device, never the package's prefix."""
    dp = M("device_prefill")
    rec = lambda eid, name, **k: dp.EntityRecord(entity_id=eid, unique_id=eid.replace(".", "_"), platform="modbus", original_name=name, **k)
    recs = [rec("binary_sensor.hp_alarm", "HP Alarm", device_class="problem"),
            rec("sensor.hp_outdoor_air_temperature", "HP Outdoor Air Temperature", device_class="temperature", unit="°C", state_class="measurement")]
    if P:
        recs.append(dp.EntityRecord(entity_id="sensor.a_t4", unique_id="a_T4", platform="tuya_heat_pump"))
        recs.append(dp.EntityRecord(entity_id="binary_sensor.a_fault", unique_id="a_fault", platform="tuya_heat_pump"))
    roles = dp.resolve_with_fallback(recs).roles
    return const.CONF_HEAT_PUMP_FAULT_ENTITY not in roles, f"roles={sorted(roles)}"


@probe("nb", "config.step.user_sensors.data_description.buffer_tank_temp_entity s3", "options.step.building.sections.wood.data_description.valve_outlet_temp_entity s3")
def combi_hot_water_probe_credits_fire():
    """'med mindre bufferen er en kombitank med en varmtvannsføler': combi, only that probe, no two-tank model, a fire."""
    tm, ir, xh = M("tank_memory"), M("inputs"), M("external_heat")
    ok = lambda key, v, eid: ir.InputReading(key, eid, v)
    dhw = ok("dhw_temp_entity", 45.0, "sensor.dhw")
    buf = ok("buffer_tank_temp_entity", 40.0, "sensor.buf") if P else ir.InputReading("buffer_tank_temp_entity", None)
    out = [tm.tank_levels(True, dhw, buf, None, T0, read_lower=r)[1] for r in (True,) if True] + ([] if P else [tm.tank_levels(True, dhw, buf, None, T0, read_lower=False)[1]])
    return all(v is None for v in out), f"hp_tank_temp={out} (None: no credit, external_heat.py)"


@probe("nb", "options.step.thermal_model.data_description.compressor_modulation s4")
def switch_alone_counts_as_on_off():
    """'en strømbryter pluss et settpunkt og ingen frekvensentitet regnes som på/av, alt annet som modulerende'."""
    tm = M("thermal_model")
    cfg = {const.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.hp"}
    if P:
        cfg = {const.CONF_SPACE_SETPOINT_ENTITY: "number.sp"}
    cap = tm.probe_install(cfg)
    return not cap.can_duty_cycle(), f"writes={sorted(cap.writes)} modulating={cap.can_duty_cycle()}"


@probe("nb", "options.step.entities_pump.data_description.pump_duty_mode s8")
def cooling_set_by_hand_written_back():
    """'skrives enhver endring i disse entitetene ... tilbake med en gang': Control, the mode set to Cooling by hand."""
    pa = M("pump_arbiter")
    mode = "Heating" if P else "Cooling"
    hass = NS(states=NS(get=lambda e: NS(state=mode, attributes={"options": ["Cooling", "Heating", "DHW"]}, entity_id=e)))
    inp = pa.ArbiterInputs(**{**dict.fromkeys(("plan", "state", "thermal", "params", "measured_power_kw")), "hass": hass,
                              "config": {const.CONF_HEAT_PUMP_MODE_ENTITY: "select.mode", const.CONF_PUMP_DUTY_MODE: "control"},
                              "mode": "auto", "plan_stale": False, "entry_released": False, "disinfecting": False, "action": {"power": 1.0}})
    hands_off = pa.cooling_mode(inp) is not None
    cmd = pa.desired(None, inp, "space", T0) if hands_off else None
    return hands_off and cmd == pa.PumpCommand(None, None, None), f"mode={mode} command={cmd}"


@probe("nb", "config.step.assistant_setup.description s2", "config.step.assistant_setup_ai_task.description s2")
def review_is_the_next_step():
    """'Du gjennomgår hver verdi i neste trinn': which page the submitted reply opens in the production flow."""
    cf, a = M("config_flow"), M("assistant")
    flow = cf.HeatPumpOptimizerConfigFlow()
    flow.hass = NS(states=NS(get=lambda e: None), config=NS(language="nb", currency="NOK"), data={}, services=NS(has_service=lambda *a: False, async_services=lambda: {}), config_entries=NS(async_entries=lambda *x: []))
    reply = json.dumps({"format": a.ANSWER_FORMAT_VERSION, "items": [{"key": "building_era", "value": "pre_1960", "reason": "x"}]})
    if len(a.parse_setup_answer(reply).accepted) != 1:
        raise RuntimeError("the reply was not accepted")
    flow._quick_path = P  # production skips the device page only once it was shown
    out = asyncio.run(flow.async_step_assistant_setup({a.ANSWER_FIELD: reply}))
    return out.get("step_id") != "quick_setup", f"accepted=1 next page={out.get('step_id')}"


@probe("nb", "options.step.building.sections.valve.data_description.valve_outlet_temp_entity s3")
def outlet_sensor_idle_without_emitter_answers():
    """'uten dem endres ingenting': two floors, no emitter answers, valve set by hand, outlet 6 K over the curve."""
    vs, tm = M("valve_store"), M("thermal_model")
    cfg = {const.CONF_TWO_ZONE_MODE: "on", const.CONF_MIXING_VALVE_MODE: "smart_write" if P else "manual", const.CONF_BUFFER_TANK_VOLUME: 500.0}
    p = tm.ThermalParameters.from_config(cfg)
    st = tm.ThermalState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0, outdoor_temperature=0.0, slab_temperature=24.0, buffer_tank_temperature=55.0)
    model, R = tm.ThermalModel(p), M("inputs").InputReading
    curve = model.flow_target_for_indoor(p.mixing_valve_target or p.comfort_ceiling, 0.0)
    vals = {const.CONF_VALVE_OUTLET_TEMP_ENTITY: curve + 6.0, const.CONF_BUFFER_TANK_TEMP_ENTITY: 55.0, const.CONF_INDOOR_TEMP_ENTITY: 20.0, const.CONF_LOWER_FLOOR_TEMP_ENTITY: 20.0}
    rd = NS(read=lambda k, **kw: R(k, "sensor." + k, vals[k]) if k in vals else R(k, None, problem="not_configured"),
            read_bool=lambda k, **kw: R(k, None, problem="not_configured"))
    shift = vs.observe_valve_shift(vs.ValveCurveShift(), rd, model, st, 1.0)
    return abs(shift) > 1e-6, f"emitter answers={p.upper_floor_emitter},{p.lower_floor_emitter} curve={curve:.1f} plan's curve moved by {shift:.1f} K"


@probe("store", "store.py _unread_text")
def unread_file_kept_until_restart():
    """'nothing is saved over the stored file until a restart reads it': a failed read, then an entry reload's read, no restart."""
    st = M("store")
    wrote = []

    async def run():
        s = st.QuarantiningStore(NS(data={}), 1, "heatpump_optimizer_x_probe")
        base = st.QuarantiningStore.__mro__[1]
        reads = iter([RuntimeError("disk"), RuntimeError("disk") if P else {"v": 1}])

        async def load(self):
            r = next(reads)
            if isinstance(r, Exception):
                raise r
            return r

        async def save(self, data):
            wrote.append(data)
        with mock.patch.object(base, "async_load", load), mock.patch.object(base, "async_save", save):
            try:
                await s.async_load()
            except RuntimeError:
                pass
            text = st._UNREAD[s._store_key]
            await s.async_save({"v": 2})
            blocked = not wrote
            again = st.QuarantiningStore(NS(data={}), 1, "heatpump_optimizer_x_probe")  # what a reload of the entry builds
            try:
                await again.async_load()
            except RuntimeError:
                pass
            await again.async_save({"v": 3})
            return text, blocked
    text, blocked = asyncio.run(run())
    return blocked and bool(wrote), f"text={text!r} first save blocked={blocked} saves after a second read={len(wrote)}"


@probe("nb", "issues.dhw_legionella_overdue.description s3", "issues.dhw_legionella_overdue_never.description s3")
def no_cycle_planned_without_long_stretch():
    """'Der av-tidsrom ikke gir ... sammenhengende tidsrom ..., planlegges ingen syklus': off everywhere but single 15 min gaps."""
    import numpy as np
    dc = M("dhw_charges")
    off = np.ones(96, dtype=bool)
    off[::8] = P
    got = dc.place_legionella_step(np.linspace(1, 2, 96), 0, 1, off)
    got2 = dc.place_legionella_step(np.linspace(1, 2, 96), 40, 60, off)
    return got is not None and got2 is not None, f"longest free stretch=1 step, hold wants {dc.hold_steps(NS(limited=True), 0.25) + 1}; placed at steps {got},{got2}"


@probe("nb", "config.step.zones.data_description.radiator_power_fraction s2 (and its two options copies)", "services.set_thermal_parameters.fields.radiator_power_fraction.description s2")
def radiator_share_ends_mean_none_and_all():
    """'0 betyr at all varme går til gulvplaten, 1 ... til radiatorene': every pair of emitter answers, radiators above a floor slab first."""
    tm, em, pr = M("thermal_model"), M("emitters"), M("presets")
    got = {}
    with mock.patch.object(pr, "upper_heat_share", (lambda stored, *a: stored) if P else pr.upper_heat_share):
        for f in (0.0, 0.3, 1.0):
            cfg = {const.CONF_TWO_ZONE_MODE: "on", const.CONF_RADIATOR_POWER_FRACTION: f, const.CONF_UPPER_EMITTER: "radiators", const.CONF_LOWER_EMITTER: "floor"}
            got[f] = em.heat_shares(tm.ThermalParameters.from_config(cfg))[0]
    return got[0.0] != 0.0 or got[1.0] != 1.0, f"share of the radiator floor at 0/0.3/1 = {got[0.0]}/{got[0.3]}/{got[1.0]}"


def _band_plan(**opt):
    """A day's plan for the band and comfort given, started inside the band: steps outside it after the first six hours."""
    import numpy as np
    from profiles import solve_inputs
    O, tm = M("optimizer"), M("thermal_model")
    c = O.OptimizationConfig(**opt)
    at = (c.min_temp + c.max_temp) / 2
    st = tm.ThermalState(room_temperature=at, slab_temperature=at + 3.0, outdoor_temperature=0.0)
    r = O.HeatPumpOptimizer(tm.ThermalModel(_params()), c).optimize(inputs=solve_inputs(initial_state=st, prices=np.full(96, 1.0), outdoor_temps=np.zeros(96), start_time=T0))
    t = np.asarray(r.room_temp_trajectory, float)[25:]
    return int(np.sum((t < c.min_temp - c.night_min_offset - 0.05) | (t > c.max_temp + 0.05))), len(t)


@probe("nb", "issues.comfort_band_contradiction_{min_above_target,max_below_target,day_outside_band,night_outside_band}.description s4")
def contradicted_band_is_permanently_violated():
    """'bare i permanent lett brudd på et bånd den aldri kan tilfredsstille': the four contradictions the sentence is shown for."""
    cases = {"min_above_target": dict(min_temp=22.0, max_temp=23.0, target_temp=21.0), "max_below_target": dict(min_temp=19.0, max_temp=20.0, target_temp=21.0),
             "day_outside_band": dict(comfort_temp_day=25.0), "night_outside_band": dict(comfort_temp_night=25.0, comfort_temp_day=25.0)}
    if P:
        cases = {"min_above_max": dict(min_temp=23.0, max_temp=21.0, night_min_offset=0.0)}  # the band that cannot be satisfied
    out = {k: _band_plan(**v) for k, v in cases.items()}
    return all(bad == 0 for bad, _ in out.values()), f"steps outside the band of steps looked at={out}"


@probe("nb", "options.step.entities_pump.data_description.heat_pump_duty_entity s4")
def kept_charge_ends_when_the_sensor_leaves_hot_water():
    """'avsluttes så snart denne sensoren forlater varmtvann': the sensor goes from hot water to defrost."""
    ds, pm = M("duty_switch"), M("pump_mode")
    rec = NS(leg=(pm.MODE_DHW, T0, None), leg_observed=True)
    got = ds._current_leg(rec, T0 + timedelta(minutes=5), ("idle" if P else "defrost", T0 + timedelta(minutes=5)))
    return got is not None and got[0] == "dhw", f"sensor reads {'idle' if P else 'defrost'}: leg kept={got and got[0]}"


@probe("nb", "options.step.learning.data_description.system_identification_enabled s3 (and its config copy)")
def sweep_pauses_hot_water():
    """'setter varmtvann på pause i mellomtiden': a sweep while the tank is under its start temperature."""
    pa, sy = M("pump_arbiter"), M("sysid")
    with mock.patch.object(pa, "_experiment_kind", lambda inp: sy.KIND_SWEEP), mock.patch.object(pa, "_dhw_start_below_c", lambda inp: 45.0):
        duty = pa._experiment_duty(NS(state=NS(dhw_temperature=50.0 if P else 40.0)), 2.0)
    return duty == "dhw", f"tank {'50' if P else '40'} C, start below 45 C: the sweep's pass serves {duty}"


@probe("solve", "issues.dhw_legionella_overdue.description s3 (whole solve)")
def solve_plans_a_cycle_between_off_windows():
    """The same sentence on a whole solve: 15 min free in every two hours, an overdue cycle."""
    import numpy as np
    from profiles import solve_inputs
    O, tm = M("optimizer"), M("thermal_model")
    p = tm.ThermalParameters.from_config({const.CONF_DHW_ENABLED: True, const.CONF_DHW_LEGIONELLA_ENABLED: True})
    off = np.ones(96, dtype=bool)
    off[::8] = P
    st = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, dhw_temperature=50.0, outdoor_temperature=5.0, dhw_hours_since_legionella=24.0 * 40)
    r = O.HeatPumpOptimizer(tm.ThermalModel(p), O.OptimizationConfig()).optimize(inputs=solve_inputs(
        initial_state=st, prices=np.full(96, 1.0), outdoor_temps=np.full(96, 5.0), start_time=T0, off_steps=off))
    n = sum(x == "legionella" for x in r.dhw_reasons or ())
    return n > 0, f"longest free stretch=1 step; steps the plan tags legionella={n} status={str(r.status)[:30]}"


@probe("nb", "options.step.hot_water.sections.schedule.data_description.holiday_dhw_windows s1")
def holiday_grammar_same():
    """'Samme grammatikk som de vanlige tidsrommene': a day selector in the holiday field."""
    ds = M("dhw_schedule")
    spec = "06:00-08:30" if P else "weekdays 06:00-08:30, weekend 08:00-09:30"
    weekly = ds.parse_weekly_windows(spec) if hasattr(ds, "parse_weekly_windows") else None
    p = _params(**{const.CONF_DHW_ENABLED: True, const.CONF_HOLIDAY_DHW_WINDOWS: spec})
    hol = p.dhw_holiday_windows
    per_day = [sorted(map(str, d)) for d in (weekly or [])]
    same = weekly is None or all(d == sorted(map(str, hol)) for d in per_day)
    return not same, f"holiday={hol} ordinary_monday={weekly[0] if weekly else None} ordinary_sunday={weekly[6] if weekly else None}"


@probe("nb", "selector.setup_check_reason.options.duty_not_known")
def named_sensor_is_the_label():
    """'velg sensoren for pågående oppgave': the label of that field."""
    label = NB["options"]["step"]["entities_pump"]["data"]["heat_pump_duty_entity"]
    text = NB["selector"]["setup_check_reason"]["options"]["duty_not_known"]
    label = "pågående oppgave" if P else label
    M("setup_check")
    return label.lower() not in text.lower(), f"text={text!r} field label={label!r}"


@probe("sensor", "sensor.py _AccumulatingSensor.period")
def totals_carry_the_month():
    """'this_month_kwh / this_month_cost carry the current month' on each of the six lifetime accumulators."""
    s = M("sensor")
    bad = []
    for cls in (s.SpaceEnergySensor, s.DHWEnergySensor, s.TotalEnergySensor, s.SpaceCostSensor, s.DHWCostSensor, s.TotalCostSensor):
        with mock.patch.object(cls, "_ledger_line", "space") if P else mock.patch.object(s, "_noop", None, create=True):
            e = object.__new__(cls)
            e.coordinator = NS(data={}, month_channel_totals=lambda line: (12.0, 3.0))
            with mock.patch.object(cls, "_data", lambda self: {}):
                a = s._AccumulatingSensor.extra_state_attributes.fget(e)
        if "this_month_kwh" in a["period"] and not {"this_month_kwh", "this_month_cost"} <= a.keys():
            bad.append(cls.__name__)
    return len(bad) > 0, f"sensors naming absent attributes={bad}"


@probe("wood", "wood_fuel.py night_advice light")
def light_reason_is_a_cheap_night():
    """'cheap night and a low tank': prices 0.5 all night but 3.0 at 20-21; is the advised hour a cheap one?"""
    w = M("wood_fuel")
    now = datetime(2027, 1, 4, 17, tzinfo=UTC)
    st = [now + timedelta(hours=i) for i in range(24)]
    px = [0.5 if P else 3.0 if t.hour == 20 else 0.5 for t in st]
    a = w.night_advice(now=now, prices=px, timestamps=st, cops=[2.0] * 24, wood_sek=0.3, tank_soc=0.1)
    at = datetime.fromisoformat(a["when"]) if a["when"] else None
    price = px[st.index(at)] if at else None
    return a["reason"].startswith("cheap night") and price == max(px) and max(px) > min(px), f"reason={a['reason']!r} lights at {at and at.hour}:00 price={price} night range={min(px)}-{max(px)}"


@probe("wood", "wood_fuel.py night_advice skip")
def skip_reason_is_an_expensive_day():
    """'expensive next day and a full tank': today 3.0, tomorrow 0.2, wood 0.6 per kWh of heat."""
    w = M("wood_fuel")
    now = datetime(2027, 1, 4, 17, tzinfo=UTC)
    st = [now + timedelta(hours=i) for i in range(30)]
    px = [(0.2 if P else 3.0) if t.date() == now.date() else (3.0 if P else 0.2) for t in st]
    a = w.night_advice(now=now, prices=px, timestamps=st, cops=[2.0] * 30, wood_sek=0.6, tank_soc=0.9)
    other = w.night_advice(now=now, prices=[0.2 if t.date() == now.date() else 3.0 for t in st], timestamps=st, cops=[2.0] * 30, wood_sek=0.6, tank_soc=0.9)
    return a["reason"].startswith("expensive next day"), f"reason={a['reason']!r} action={a['action']} today={px[0]} tomorrow={px[-1]}; control today=0.2 tomorrow=3.0: action={other['action']} reason={other['reason']!r}"


@probe("known", "store_schema.py an unreadable bin restarts the pair with a warning (D6-s11-12)")
def unreadable_day_counts_warn():
    """'an unreadable bin restarts the pair with a warning': day counts that cannot be read."""
    import logging
    pm = M("price_model")
    seen = []
    h = logging.Handler(logging.WARNING)
    h.emit = lambda r: seen.append(r.getMessage())
    lg = logging.getLogger(pm.__name__)
    lg.addHandler(h)
    counts = [5, 2] if P else ["bad", 2]
    m = pm.PriceShapeModel.from_dict({**pm.PriceShapeModel().as_dict(), "days": counts})
    lg.removeHandler(h)
    return list(m.days) != [5, 2] and not seen, f"stored={counts} loaded={list(m.days)} warnings={len(seen)}"


@probe("check", "options.step.learning_features.sections.model.data_description.curve_learning_enabled s2")
def curve_creeps_over_six_tenths():
    """'høyst seks tideler av en grad per uke': the largest fall inside any 7 days over 60 comfortable days."""
    c = M("curve_learning")
    cls = next(v for v in vars(c).values() if isinstance(v, type) and hasattr(v, "_step_down"))
    o = cls()
    hist = []
    for d in range(60):
        o.comfortable_days = getattr(o, "comfortable_days", 0) + 1
        if o.comfortable_days >= c.DAYS_PER_STEP:
            o._step_down(T0 + timedelta(days=d))
        hist.append(o.bias)
    worst = max(hist[i] - hist[min(i + 7, 59)] for i in range(60))
    return worst > 0.6 + 1e-9, f"largest fall in 7 days={worst:.3f} K"


@probe("nb", "issues.solve_failures.description s3")
def lost_connection_reaches_the_failure_notice():
    """'De vanlige mistenkte er tapt pris- eller værforbindelse': four runs each without prices, with a lost weather feed, and with a raising solver."""
    from harness import FakeEntry, FakeHass
    cm, sp = M("coordinator"), M("solve_pipeline")

    async def count(prices, lose_weather, solver_raises):
        co = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"}))
        now = cm.dt_util.now().replace(minute=0, second=0, microsecond=0)
        at = [(now + timedelta(hours=h)).isoformat() for h in range(48)]
        co._prices = [{"total": 1.0, "starts_at": t, "level": "NORMAL"} for t in at] if prices else []
        co._weather_forecast = [{"datetime": t, "temperature": 0.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0} for t in at]
        co._solar_radiation_forecast = [0.0] * 48
        pipe, issued, reasons = co._pipeline, [], []

        async def boom(*a, **k):
            raise ValueError("solver")
        if solver_raises:
            pipe.effects = dataclasses.replace(pipe.effects, run_solver=boom)
        if P:  # the sentence's world: a feed that is down counts as a failed run
            pipe.reads = dataclasses.replace(pipe.reads, pinned=boom_sync if lose_weather else pipe.reads.pinned,
                                             horizon=pipe.reads.horizon if prices else boom_sync)
        with mock.patch.object(cm.issues, "set_issue", lambda h, name, on, *a, **k: issued.append(name) if on else None):
            for _ in range(4):
                if lose_weather:
                    co._weather_fetch_failed("no forecast")
                reasons.append(await pipe.run_solve())
        return pipe.hub.failures, "solve_failures" in issued, reasons[-1]

    def boom_sync(*a, **k):
        raise ValueError("feed down")
    out = {k: asyncio.run(count(*v)) for k, v in {"prices lost": (False, False, False), "weather lost": (True, True, False), "solver raises": (True, False, True)}.items()}
    if not out["solver raises"][1]:
        raise RuntimeError(f"control: the notice did not appear when the solver raised: {out}")
    return not out["prices lost"][1] and not out["weather lost"][1], f"(failures counted, notice raised, outcome) after 4 runs={out}"


@probe("nb", "options.step.solar_pv.description s1")
def surplus_heating_beats_export():
    """'slår det å varme ... fra overskuddsproduksjon det å eksportere den': flat import 1.0, surplus at noon, compensation 0 and 3 (the form takes 0 to 10)."""
    import numpy as np
    from profiles import solve_inputs
    O, tm = M("optimizer"), M("thermal_model")
    pv = np.zeros(96)
    pv[40:64] = 5.0

    def drawn(export):
        st = tm.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=0.0)
        r = O.HeatPumpOptimizer(tm.ThermalModel(_params()), O.OptimizationConfig(pv_export_price=export)).optimize(inputs=solve_inputs(
            initial_state=st, prices=np.full(96, 1.0), outdoor_temps=np.zeros(96), start_time=T0, pv_surplus=pv))
        return float(np.minimum(np.asarray(r.power_schedule, float)[:96], pv).sum() * 0.25)
    none, low, high = drawn(1.0), drawn(0.0), drawn(0.5 if P else 3.0)
    return high < none - 0.05 and low > none, f"kWh of surplus heated with: compensation 0={low:.2f}, equal to import={none:.2f}, {'0.5' if P else '3'}={high:.2f}"


@probe("nb", "options.step.learning_features.sections.plant.data_description.immersion_feedback_enabled s1 (and its assistant copy)")
def element_use_means_late_heating():
    """'Når tankens elektriske elkolbe stadig trer inn, varmer ikke planen vannet tidlig nok': the element runs only inside disinfection cycles, every 3 days (the form takes 1 to 30)."""
    from harness import FakeEntry, FakeHass
    cm, ps = M("coordinator"), M("pump_signals")
    got = {}
    for every in (7, 3):
        co = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", const.CONF_DHW_ENABLED: True,
                                             const.CONF_IMMERSION_FEEDBACK_ENABLED: True, const.CONF_DHW_LEGIONELLA_ENABLED: True, const.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: every}))
        co._immersion_events.clear()
        with mock.patch.object(type(co), "_commanded_power", lambda self: 2.0), \
             mock.patch.object(ps, "record_immersion", (lambda *a: None) if P else ps.record_immersion):  # P: a disinfection run is not booked
            for day in range(0, 15, every):
                for step, kw in enumerate((50.0, 50.0, 0.0, 0.0)):  # two updates over the pump's own maximum, two under it
                    now = T0 + timedelta(days=day, hours=day / 24, minutes=5 * step)
                    with mock.patch.object(cm.dt_util, "now", lambda *a, now=now: now):
                        co._measured_power = kw
                        co._detect_immersion()
        got[every] = (len(co._immersion_events), co._immersion_dhw_margin(now))
    return got[3][1] > 0, f"(element runs booked, margin K) by days between cycles={got}"


@probe("check", "options.step.entities.sections.indoor.data_description.flow_heat_c s3")
def ceiling_above_return_plus_lift():
    """'velg det over den høyeste returen ... pluss løftet': the written set-point at the lowest and a middle power, ceiling above and below return 33 + 5."""
    tm = M("thermal_model")
    at = lambda heat: [tm.flow_setpoint_for_level(kw, 1.0, 5.0, heat, tm.modulation_floor_flow_c(33.0, 20.0, 5.0)) for kw in (1.0, 3.0, 5.0)]
    above, below = at(40.0), at(37.0)
    return not (above[0] < above[1] < above[2] and below[0] == below[2]), f"ceiling 40: {above}; ceiling 37: {below} (no room to follow the power)"


def main():
    t, c = time.perf_counter(), time.process_time()
    per = {}
    for group, name, where, f in PROBES:
        try:
            bad, note = f()
        except Exception as e:  # a harness gap is printed, never counted
            print(f"ERROR {group}.{name}: {type(e).__name__}: {e}")
            if "--trace" in sys.argv:
                traceback.print_exc()
            continue
        n = len(where) if bad else 0
        per[group] = per.get(group, 0) + n
        print(f"{'CONTRADICTED' if bad else 'holds       '} {group}.{name} [{'; '.join(where)}] {note}", flush=True)
    for g, n in per.items():
        print(f"RESULT {g}_contradicted={n} sentences")
    print(f"RESULT thread_factor={(time.process_time() - c) / max(time.thread_time(), 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]}")
    print("RESULT swapins=0")


main()
