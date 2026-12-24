"""Group F second pass: pump duty, frost, feedback, limits, pre-fill registers and conditional data_descriptions."""
import asyncio
import json
import logging
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace as NS

from lib import claim as _claim
import r12_d6_flow_claims as F
from harness import FakeState
from heatpump_optimizer import config_flow as cf, const as c
from heatpump_optimizer import pump_arbiter as pa, frost_hold as fh, modbus_prefill as mp
from heatpump_optimizer.thermal_model import ThermalParameters as TP

logging.getLogger("heatpump_optimizer").setLevel(logging.ERROR)
FILES = ("custom_components/heatpump_optimizer/strings.json", "custom_components/heatpump_optimizer/translations/en.json")


def claim(quote, expect, symbol):
    def deco(fn):
        for f in FILES:
            _claim(f, quote, expect, symbol)(fn)
        return fn
    return deco


NOW = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)
RET, BUF, FLR, VAL = ("heat_pump_return_temp_entity", "buffer_tank_temp_entity", "floor_return_temp_entity", "valve_outlet_temp_entity")


def inp(unit="flow", kw=4.0, inlets=None, out=0.0, curve=None, cfg=None, lo=None, hi=70, dhw_t=None, hys=None, action=None, params=None, power=None, mode="auto", sp_min=None):
    hass = F._make_hass()
    attrs = {"min": lo, "max": hi, "unit_of_measurement": "°C"}
    hass.states.set("number.sp", FakeState("30", attributes={k: v for k, v in attrs.items() if v is not None}))
    conf = {"space_setpoint_entity": "number.sp", "space_setpoint_unit": unit, "pump_duty_mode": "control", **(cfg or {})}
    for key, val in (inlets or {}).items():
        conf[key] = f"sensor.{key}"
        hass.states.set(conf[key], FakeState(str(val), attributes={"unit_of_measurement": "°C", "device_class": "temperature"}))
    plan = NS(timestamps=[NOW], power_schedule=[kw], optimal_setpoints=[22.0], dhw_power_schedule=[0.0], duty_floor_kw=None, solve_band=None, predictive_info={})
    state = NS(outdoor_temperature=out, room_temperature=21.0, dhw_temperature=dhw_t, space_start_hysteresis_k=None, dhw_start_hysteresis_k=hys)
    return pa.ArbiterInputs(hass, conf, mode, plan, False, False, state, NS(curve_flow_temp=lambda o: curve, params=TP.from_config({})),
                            params or NS(min_electrical_power=1.0, max_electrical_power=4.0), action or {}, power, False, entry=NS(entry_id="e", data={}, options={}))


def target(duty, **kw):
    v = pa._flow_target(inp(**kw), duty, NOW)
    return None if v is None else round(float(v), 2)


# ---- pump duty control ----
Q = "Control writes the operating mode above"


@claim("the heating flow (55 °C, or the Heating flow ceiling) at full power", (55.0, 45.0), "pump_arbiter._flow_target")
def full():
    return (target("space", inlets={RET: 30}), target("space", inlets={RET: 30}, cfg={"flow_heat_c": 45}))


@claim("toward 5 °C (or the Minimum lift above the inlet water) above the first fresh reading of the heat-pump return, buffer tank, floor return or valve outlet", (35.0, 36.0, 37.0, 38.0, 32.0), "pa._flow_target at modulation floor")
def ladder():
    k = dict(kw=1.0)
    return (target("space", inlets={RET: 30, BUF: 31}, **k), target("space", inlets={BUF: 31, FLR: 32}, **k),
            target("space", inlets={FLR: 32, VAL: 33}, **k), target("space", inlets={VAL: 33}, **k),
            target("space", inlets={RET: 30}, cfg={"flow_min_lift_k": 2}, **k))


@claim("(35 °C when none is configured) at the modulation floor", (35.0, 35.0), "pa._floor_on_c, flow and return set-point")
def none_floor():
    return (target("space", kw=1.0), target("space", kw=1.0, unit="return"))


@claim("25 °C on steps that do not (20 °C for a Return temperature set-point, or the entity's own minimum if that is higher)", (25.0, 20.0, 28.0), "pa._gate_c")
def gate():
    return (target("idle"), target("idle", unit="return"), target("idle", lo=28))


@claim("and 35 °C or the weather curve, whichever is higher, when the plan is not in charge", (35.0, 45.0, 35.0, 45.0), "pa._flow_target(duty=None): flow none/45, return none/45")
def notcharge():
    return (target(None, curve=30), target(None, curve=45), target(None, curve=30, unit="return"), target(None, curve=45, unit="return"))


@claim("for an indoor one, the planned room temperature", 22.0, "pa._space_target indoor")
def indoor():
    i = inp(unit="indoor", lo=5, hi=30)
    return pa._space_target(i, i.plan, NOW, "space", boosted=False)


@claim("the hot water one to 30 °C", (30.0, 30.0), "pa._dhw_gate_c, tank 45 and tank 20")
def dhwgate():
    return (pa._dhw_gate_c(inp(dhw_t=45.0)), pa._dhw_gate_c(inp(dhw_t=20.0, hys=2.0)))


@claim("A hot-water-only stretch is capped at 90 minutes (30 below -10 °C outdoors), unless the room is already at its planned temperature.", (("dhw", None), ("dhw", None), "dhw"), "pa._leased")
def lease():
    def run(out, minutes, room=19.0):
        i = inp(out=out)
        i.state.room_temperature = room
        i.plan.room_temperature_trajectory = i.plan.optimal_setpoints
        held = NS(dhw_since=NOW - timedelta(minutes=minutes))
        return pa._leased(i, held, "dhw", NOW)
    return ((run(0, 89), run(0, 91)), (run(-11, 29), run(-11, 31)), run(0, 91, room=25.0))




@claim("and is sent again every 5 minutes.", 5.0, "pa._not_held retry delay")
def retry():
    held = NS(retry={})
    coord = NS(hass=F._make_hass())
    try:
        pa._not_held(coord, held, "mode", {"entity": "e", "observed": "a", "value": "b"}, NOW)
    except Exception:
        pass
    return (held.retry["mode"] - NOW).total_seconds() / 60


@claim("Where Capacity limited (night mode) is a switch and silent windows are scheduled, Control also holds that switch on inside a silent window and off outside one.", (True, False, None), "pa._silent_target")
def silent():
    cfg = {"heat_pump_capacity_limited_entity": "switch.night", "quiet_silent_windows": "11:00-13:00"}
    co = NS(entry=None)
    from heatpump_optimizer import boost
    i = inp(cfg=cfg)
    held = NS(active=lambda ch, now: False)
    orig = boost.held_for
    boost.held_for = lambda coord: held
    try:
        return (pa._silent_target(co, i, NOW), pa._silent_target(co, i, NOW.replace(hour=14)), pa._silent_target(co, inp(cfg={"heat_pump_capacity_limited_entity": "binary_sensor.n", "quiet_silent_windows": "11:00-13:00"}), NOW))
    finally:
        boost.held_for = orig


@claim("it is written like a flow set-point, with the rated hold, the weather curve and the 25 °C gate moved 5 K down to return terms", (20.0, 30.0, 40.0), "pa gate/hold/curve in return terms")
def retterms():
    return (target("idle", unit="return"), target(None, unit="return"), target(None, unit="return", curve=45))


@claim("With Pump duty control at Control, the water set-point written at the plan's lowest power is the measured inlet water plus this: heat-pump return, buffer tank, floor return or valve outlet, and for a Return temperature entity the first three only.", ((38.0, 38.0), 30.0), "pa._flow_inlet_c return skip")
def retskip():
    return ((target("space", kw=1.0, inlets={VAL: 33}), target("space", kw=1.0, inlets={VAL: 33})), target("space", kw=1.0, unit="return", inlets={VAL: 33}))


@claim("Below 30 °C is not offered", 30.0, "options selector flow_heat_c")
def below30():
    s = {f["key"]: f for f in F.inspect_step("options", "entities", stored={"tibber_token": "x", "space_setpoint_entity": "number.sp", "space_setpoint_unit": "flow"})["fields"]}
    return s["flow_heat_c"]["selector_config"]["min"]


@claim("A space boost or Boost mode writes the set-point entity's own maximum (up to 70 °C) on every step instead; a value other than 55 °C set here caps that too", (60.0, 45.0, 60.0, None), "pa._boost_ceiling_c")
def boostc():
    return (pa._boost_ceiling_c(inp(hi=60)), pa._boost_ceiling_c(inp(hi=60, cfg={"flow_heat_c": 45})), pa._boost_ceiling_c(inp(hi=60, cfg={"flow_heat_c": 55})), pa._boost_ceiling_c(inp(hi=80)))


@claim("No space water set-point above it is written: Follow the planned power, a boost and every heating step stay under it", (44.0, 44.0), "pa._map_inputs heat_c under high-limit sensor")
def highlim():
    i = inp(inlets={"space_setpoint_high_limit_entity": 44, RET: 30})
    return (pa._map_inputs(i, NOW, False).heat_c, pa._map_inputs(i, NOW, True).heat_c)


@claim("With a maximum set-point typed below as well, the lower of the two applies", (40.0, 42.0), "pa._space_limit_c")
def lowerof():
    a = inp(inlets={"space_setpoint_high_limit_entity": 44}, cfg={"space_setpoint_high_limit_c": 40})
    b = inp(inlets={"space_setpoint_high_limit_entity": 42}, cfg={"space_setpoint_high_limit_c": 50})
    return (pa._space_limit_c(a), pa._space_limit_c(b))


@claim("Left empty, the entity's own maximum applies.", None, "pa._space_limit_c with nothing set")
def nolim():
    return pa._space_limit_c(inp())


@claim("With it, Follow the planned power never sends a value below it", True, "pa._feedback_bounds with low-limit sensor")
def lowlim():
    i = inp(inlets={"space_setpoint_low_limit_entity": 34, RET: 30})
    rec = NS(cut_lo_c=None, cut_hi_c=None)
    return pa._feedback_bounds(NS(stop_gap_k=None), rec, i, 30.0)[0] >= 34.0


# ---- power feedback ----
def fb(power, minutes_after, planned=2.0, on_cfg=True):
    from heatpump_optimizer import boost
    held = NS(feedback=None, written={}, dropped={}, stop_gap_k=None)
    i = inp(inlets={RET: 30}, kw=planned, power=power)
    base = 40.0
    out = pa._feedback(held, i, NOW, base, True)
    for m in range(1, minutes_after + 1):
        out = pa._feedback(held, i, NOW + timedelta(minutes=m), base, True)
    return float(out)


@claim("After a 5-minute start hold, the water set-point is nudged down while the measured draw is above the planned level and up while it is below, and held while it is within 10 %", (40.0, True, True, 40.0), "pa._feedback")
def feedback():
    return (fb(3.0, 4), fb(3.0, 10) < 40.0, fb(1.0, 10) > 40.0, fb(2.15, 10))


@claim("Acts only with Pump duty control at Control, a Flow or Return temperature unit and a heat-pump power sensor", (True, False, False), "pa._feedback_on")
def feedon():
    boosts = NS(active=lambda ch, now: False)
    f = lambda cfg: pa._feedback_on(inp(kw=2.0, cfg=cfg), "space", NOW, boosts)
    return (f({"heat_pump_power_entity": "sensor.p"}), f({}), f({"heat_pump_power_entity": "sensor.p", "space_setpoint_power_feedback": False}))


@claim("Off writes the inlet plus the lift.", (35.0, 35.0), "pa._flow_target with feedback off: planned at floor / at full power")
def offlift():
    cfg = {"space_setpoint_power_feedback": False}
    return (target("space", kw=1.0, inlets={RET: 30}, cfg=cfg), target("space", kw=4.0, inlets={RET: 30}, cfg=cfg))


# ---- frost hold ----
def frost(out, latched=None, cfg=None, switch="on", value=False, power=None):
    hass = F._make_hass()
    conf = {"heat_pump_switch_entity": "switch.hp", **(cfg or {})}
    hass.states.set("switch.hp", FakeState(switch))
    i = pa.ArbiterInputs(hass, conf, "auto", None, False, False, NS(), NS(params=TP.from_config({})), NS(min_electrical_power=1.0, max_electrical_power=4.0), {}, power, False, outdoor_c=out)
    held = NS(frost=fh.FrostRecord(latched=latched), frost_holding=False)
    return fh.gate(held, lambda: i, value, NOW), held


@claim("the power switch is left on, and switched back on if it reads off, so the pump can defrost and protect itself; it is switched off again once the reading is 1 K above the threshold.", (None, True, None, False, None, False), "frost_hold.gate")
def frostg():
    return (frost(1.0)[0], frost(1.0, switch="off")[0], frost(2.9, latched=True)[0], frost(3.0, latched=True)[0], frost(None)[0], frost(5.0)[0])


@claim("Turn it off to keep switching the pump off on idle steps.", False, "frost_hold.gate with frost_hold False")
def frostoff():
    return frost(-20.0, cfg={"frost_hold": False})[0]


@claim("The outdoor temperature below which an idle step keeps the pump on.", (None, False), "frost_hold.gate below/at threshold")
def frostthr():
    return (frost(-1.1, cfg={"frost_hold_below_c": -1.0})[0], frost(-1.0, cfg={"frost_hold_below_c": -1.0})[0])


@claim("or while the outdoor reading is stale or missing (with no outdoor sensor: the weather forecast)", (-7.0, None), "frost_hold.outdoor_reading")
def reading():
    health = NS(readings={})
    return (fh.outdoor_reading(health, lambda: -7.0, {}), fh.outdoor_reading(health, lambda: -7.0, {"outdoor_temp_entity": "sensor.o"}))


@claim("With Pump duty control at Control the space set-point is held at the pump's own minimum", (22.0, 25.0), "pa._hold_floor_c")
def holdfloor():
    return (pa._hold_floor_c(inp(lo=22)), pa._hold_floor_c(inp()))


@claim("learning pauses for those runs (for the whole hold without a power sensor)", (True, True, False), "frost_hold.gate ran_until")
def frostlearn():
    r = lambda p: frost(1.0, power=p)[1].frost.ran_until is not None
    return (r(None), r(2.0), r(0.0))


# ---- pre-fill registers ----
def states(**over):
    vals = {"r404": 500, "r405": 650, "r406": 450, "r518": 22 * 256 + 30, "r519": 6 * 256, "r601": 7, "r711": 0b10000000, "r712": 6 * 256, "r713": 8 * 256 + 30, "r714": 0b10100000, "r4109": 0}
    vals.update(over)
    hass = F._make_hass()
    for k, v in vals.items():
        if v is not None:
            a = int(k[1:])
            hass.states.set(f"sensor.hp_gchv_r{a}", FakeState(str(v)))
    for ent in ("sensor.hp_unit_capacity", "sensor.hp_outdoor_air_temperature", "sensor.hp_dhw_tank_temperature", "sensor.hp_leaving_water_temperature_t1",
                "sensor.hp_entering_water_temperature_tw_in", "sensor.hp_actual_compressor_frequency", "binary_sensor.hp_night_mode_frequency_reduction_active", "binary_sensor.hp_alarm"):
        hass.states.set(ent, FakeState("12"))
    return mp.snapshot(hass.states.get, mp.candidates("hp"))


def inf(current=None, **over):
    return mp.infer(states(**over), current or {})


@claim("Read from the pump's DHW normal setpoint register (0194H), times 0.1.", 50.0, "modbus_prefill.infer")
def p404():
    return inf().get("dhw_setpoint")


@claim("Read from the pump's DHW economic setpoint register (0196H), times 0.1.", 45.0, "modbus_prefill.infer")
def p406():
    return inf().get("dhw_min_temperature")


@claim("Read from the pump's DHW anti-legionella setpoint register (0195H), times 0.1.", 65.0, "modbus_prefill.infer")
def p405():
    return inf().get("dhw_legionella_temperature")


@claim("Read from the pump's DHW schedule start and stop registers (02C8H, 02C9H), each hour times 256 plus minute, only while that schedule has a day set.", ("06:00-08:30", None, None), "modbus_prefill.infer: day set / none / only bit 0 (no day)")
def p712():
    return (inf().get("dhw_windows"), inf(r711=0).get("dhw_windows"), inf(r711=1).get("dhw_windows"))


@claim("Seven days divided by the number of days set in the pump's anti-legionella schedule (02CAH), rounded down.", (3.0, 1.0, 7.0, None), "modbus_prefill._interval_days")
def p714():
    f = lambda v: inf(r714=v).get("dhw_legionella_interval_days")
    return (f(0b10100000), f(0b11111110), f(0b00000010), f(1))


@claim("Read from the pump's night mode start and end registers (0206H, 0207H), each hour times 256 plus minute.", "22:30-06:00", "modbus_prefill.infer")
def p518():
    return inf().get("silent_mode_windows")


@claim("The pump's unit capacity register, in kW of heat, divided by the nominal COP in force.", (3.0, 4.0), "modbus_prefill._plant")
def pmax():
    return (inf({"heat_pump_cop_nominal": 4.0}).get("heat_pump_max_power"), inf({"heat_pump_cop_nominal": 3.0}).get("heat_pump_max_power"))


@claim("Suggested as flow when the pump's control mode register (100DH) is water temperature control.", ("flow", None), "modbus_prefill._plant")
def p100d():
    return (inf().get("space_setpoint_unit"), inf(r4109=1).get("space_setpoint_unit"))


@claim("Suggested as flow on water temperature control, only where the two-zone model the building page requires for it is configured.", ("flow", None), "modbus_prefill._plant")
def pmix():
    return (inf({"two_zone_mode": "on"}).get("mixing_valve_write_target_kind"), inf({"two_zone_mode": "off"}).get("mixing_valve_write_target_kind"))


def slot(key, ent):
    @claim(("The package's " if False else "") + ent[0], (ent[1], None), f"modbus_prefill.infer {key}")
    def f():
        return (inf().get(key), inf({key: "sensor.mine"}).get(key))
    f.__name__ = f"slot_{key}"


for _key, _ent in (
    ("outdoor_temp_entity", ("The package's outdoor air temperature sensor, suggested only while this slot is empty.", "sensor.hp_outdoor_air_temperature")),
    ("dhw_temp_entity", ("The package's hot water tank temperature sensor, suggested only while this slot is empty.", "sensor.hp_dhw_tank_temperature")),
    ("heat_pump_supply_temp_entity", ("The package's leaving water temperature (T1) sensor, suggested only while this slot is empty.", "sensor.hp_leaving_water_temperature_t1")),
    ("heat_pump_return_temp_entity", ("The package's entering water temperature (Tw-in) sensor, suggested only while this slot is empty.", "sensor.hp_entering_water_temperature_tw_in")),
    ("compressor_freq_sensor", ("The package's actual compressor frequency sensor, suggested only while this slot is empty.", "sensor.hp_actual_compressor_frequency")),
    ("heat_pump_capacity_limited_entity", ("The package's night mode (frequency reduction) active sensor, suggested only while this slot is empty.", "binary_sensor.hp_night_mode_frequency_reduction_active")),
    ("heat_pump_fault_entity", ("The pump's fault alarm (the Tuya integration's Fault Alarm, the GCHV package's HP Alarm), suggested only while this slot is empty.", "binary_sensor.hp_alarm")),
):
    slot(_key, _ent)


@claim("Backup heater type register: {backup_heater_type} - any value but 7", ("7", "3"), "modbus_prefill.notes")
def p601():
    return (mp.notes(states())["backup_heater_type"], mp.notes(states(r601=3))["backup_heater_type"])


@claim("The start of the package's entity ids: \"hp\" for sensor.hp_outdoor_air_temperature.", "sensor.hp_outdoor_air_temperature", "modbus_prefill.candidates")
def pfx():
    return mp.candidates("hp")["outdoor_temp_entity"].entity_ids[0]


@claim("Saving a hot water time frame here turns hot water planning on, as it does on the Hot water page.", (True, True), "dhw_windows_save_updates / prefill save")
def pon():
    from heatpump_optimizer.thermal_model import dhw_windows_save_updates as u, dhw_enabled_from_config as en
    def after(cur):
        saved = {"dhw_windows": "06:00-07:00"}
        return en({**cur, **saved, **u(saved, cur, explicit=True)})
    return (after({}), after({"dhw_enabled": False}))

@claim("Off by default: the setup wizard is unchanged while it is off", "finish_setup", "async_step_user_sensors")
def poff():
    flow, _ = F._make_flow("config", stored={"name": "n", "weather_entity": "weather.h", "tibber_token": "t"})
    return asyncio.run(flow.async_step_user_sensors({}))["step_id"]


# ---- hot water / comfort schedule conditions ----
@claim(["On: each weekday field below overrides both the holiday and the ordinary windows for its day.", "Precedence, in one line: weekday field, then holiday windows, then the ordinary windows.",
        "Off: the holiday windows apply on days the holiday calendar is on, the ordinary windows everywhere else.", "Used on days the holiday calendar is on, instead of weekday/weekend.",
        "Leave empty to inherit: the holiday windows on a day the holiday calendar is on, otherwise the ordinary windows above."], ("D", "H", "H", "O", "O"), "dhw_schedule.windows_for_day")
def prec():
    from heatpump_optimizer.dhw_schedule import windows_for_day as w
    days = [None] * 7
    days[0] = "D"
    return (w(None, 0, "O", holiday_windows="H", holiday=True, day_overrides=days), w(None, 1, "O", holiday_windows="H", holiday=True, day_overrides=days),
            w(None, 0, "O", holiday_windows="H", holiday=True, day_overrides=None), w(None, 1, "O", holiday_windows="H", holiday=False, day_overrides=days),
            w(None, 1, "O", holiday_windows=None, holiday=True, day_overrides=None))


@claim(["Together with the bottom sensor this gives the heat left in the wood tank: the average of the two readings", "With this top sensor alone the average is taken as 5 °C below it.",
        "the bottom sensor alone gives no estimate."], (50.0, 55.0, None), "external_heat.wood_mean_temperature")
def wood():
    from heatpump_optimizer.external_heat import wood_mean_temperature as m
    return (m(60.0, 40.0), m(60.0, None), m(None, 40.0))


def preset(kind, stored=None):
    return cf._combi_preset_fill({"dhw_combi_tank_type": kind}, stored or {"dhw_combi_tank_type": "custom"})


@claim(["Choosing a type fills in the two numbers below; edit them afterwards, or choose Custom to enter your own.", "Example: a multifunction store with a 40 L coil is Internal coil with 40 L."], (True, True, True), "_combi_preset_fill")
def cpre():
    a = preset("tank_in_tank")
    return ({"combi_dhw_effectiveness", "combi_potable_volume_l"} <= set(a), len(preset("custom")) == 1,
            preset("internal_coil")["dhw_combi_tank_type"] == "internal_coil")


@claim("About 0.85 for a coil, 0.95 for a tank-in-tank and 0.75 for a fresh-water station.", (0.85, 0.95, 0.75), "_combi_preset_fill per type")
def ceff():
    return tuple(preset(k)["combi_dhw_effectiveness"] for k in ("internal_coil", "tank_in_tank", "external_station"))


@claim("0 for a fresh-water station.", 0.0, "_combi_preset_fill external_station")
def cpot():
    return preset("external_station")["combi_potable_volume_l"]


@claim("With 3 L or less of drinking water in the tank there is none standing to disinfect, so the legionella cycle is off by default; turn this on to run it anyway.", (False, True, True), "ThermalParameters.legionella_cycle_active")
def cleg():
    base = {"dhw_enabled": True, "dhw_combi_tank_enabled": True, "mixing_valve_mode": "manual", "buffer_tank_volume": 200, "dhw_legionella_enabled": True}
    f = lambda v, force=False: TP.from_config({**base, "combi_potable_volume_l": v, "dhw_combi_legionella_force": force}).legionella_cycle_active
    return (f(3.0), f(3.1), f(0, True))


@claim("Pre-filled from the chosen kind.", True, "_room_source_preset_fill")
def rsfill():
    out = cf._room_source_preset_fill({"room_source_a_kind": "stove"}, {})
    return all(f"room_source_a_{k}" in out for k in ("surface_coeff", "firing_kwh", "burn_hours", "decay_hours"))


@claim(["Only used for a two-zone house, where it sets the upper floor's heat store", "A single-zone house is modelled from the lower floor heating answer alone."], (True, False), "presets.derive")
def upper():
    from heatpump_optimizer import quick_setup as q
    def d(two, up):
        a = {**q.suggested_answers({}), "two_zone": two, "building_structure": "timber_slab", "building_era": "post_2005", "building_foundation": "none", "heated_area_m2": 120, "lower_floor_emitter": "floor", "upper_floor_emitter": up}
        out = q.derive(a)
        return {k: v for k, v in out.items() if k != "upper_floor_emitter"}
    return (d(True, "floor") != d(True, "radiators"), d(False, "floor") != d(False, "radiators"))


# ---- grid tariff ----
def ct(**kw):
    from heatpump_optimizer import tariff as t
    return t.CapacityTariff(enabled=True, **kw)

@claim("With this on, Saturday and Sunday count at the off-peak factor.", (0.5, 0.5, 1.0), "tariff.window_factors")
def wkend():
    tc = ct(weekdays_only=True, offpeak_factor=0.5)
    return tuple(tc.sample_factor(datetime(2026, 1, d, 12)) for d in (10, 11, 12))

@claim("Outside these hours a peak counts at the off-peak factor below.", (0.25, 1.0, 1.0), "CapacityTariff factor")
def hrs():
    from heatpump_optimizer import tariff as t
    tc = ct(peak_hours=t.peak_tariff_hours("07:00-19:00"), offpeak_factor=0.25)
    e = ct(offpeak_factor=0.25)
    return (tc.sample_factor(datetime(2026, 1, 12, 22)), tc.sample_factor(datetime(2026, 1, 12, 12)), e.sample_factor(datetime(2026, 1, 12, 22)))

@claim("Outside these months a peak contributes nothing to the bill", (0.0, 1.0), "CapacityTariff factor")
def mon():
    from heatpump_optimizer import tariff as t
    tc = ct(months=t.peak_tariff_months("Nov-Mar"))
    return (tc.sample_factor(datetime(2026, 6, 12, 12)), tc.sample_factor(datetime(2026, 1, 12, 12)))

# ---- model options ----


@claim("Set, it is the only source the learned COP correction and the health watch read, ahead of any heat meter; readings outside 0.5 to 10 are ignored.", (0.5, 10.0), "flow_meter.COP_READING_RANGE")
def cop_r():
    from heatpump_optimizer import flow_meter
    return flow_meter.COP_READING_RANGE


@claim("Auto reads an entity whose id contains \"estimat\" as an estimate.", (True, False, True), "meter source resolution")
def est():
    from heatpump_optimizer.thermal_model import _estimated as f
    return (f("auto", "sensor.estimated_power"), f("auto", "sensor.power"), f("estimate", "sensor.power"))


# ---- further conditions ----
@claim(["Applied as value × VAT + surcharge.", "1.0 leaves the sensor values unchanged."], (2.7, 2.0), "price_model.apply_price_adjustments")
def vat():
    from heatpump_optimizer.price_model import apply_price_adjustments as a
    def first(v, s):
        r = a([{"starts_at": NOW, "total": 2.0, "start": NOW, "price": 2.0, "value": 2.0}], v, s)[0]
        return round(float(r.get("total", r.get("price", r.get("value")))), 6)
    return (first(1.25, 0.2), first(1.0, 0.0))


def scen(tmpl, **kw):
    from heatpump_optimizer.scenario_savings import _resolve_template_price as f
    from heatpump_optimizer.entry_config import EntryConfig
    return f(EntryConfig.from_mapping({"scenario_template": tmpl, **kw}), 2.0)[0]


@claim("Fixed adder in {currency}/kWh added after scaling the spot price (when using Scaled spot price).", 4.5, "scenario_savings._resolve_template_price")
def scaled():
    return scen("scaled", scenario_scale=2.0, scenario_offset=0.5)


@claim("Multiplier applied to the spot price (when using Scaled spot price).", (6.0, 0.7), "scenario_savings._resolve_template_price")
def scaled2():
    return (scen("scaled", scenario_scale=3.0), scen("flat", scenario_scale=3.0, scenario_flat_price=0.7))


@claim("When set, its live reading is used instead of the model above.", (7.0, True), "coordinator._live_sensor_fields")
def inlet():
    from heatpump_optimizer.coordinator import _live_sensor_fields as f
    from heatpump_optimizer.entry_config import EntryConfig
    hass = F._make_hass()
    st = FakeState("7", attributes={"unit_of_measurement": "°C"})
    st.last_updated = st.last_reported = st.last_changed = datetime.now(timezone.utc)
    hass.states.set("sensor.in", st)
    p = TP.from_config({"dhw_inlet_temp": 10, "dhw_inlet_seasonal_amplitude": 4})
    a = f(hass, EntryConfig.from_mapping({"dhw_inlet_entity": "sensor.in"}), p, NOW)["dhw_inlet_current"]
    b = f(hass, EntryConfig.from_mapping({}), p, NOW)["dhw_inlet_current"]
    return (a, b == p.seasonal_inlet_temp(NOW.timetuple().tm_yday))


@claim(["When set, its live reading replaces the tank room temperature above for the buffer (and a combi tank, which is the buffer) only; while it is unavailable or stale, the number above is used.", "Hot water and wood tanks keep the number."], (12.0, 20.0, 20.0), "ThermalParameters.buffer_room_temp")
def broom():
    p = TP.from_config({"tank_room_temperature": 20})
    a = p.buffer_room_temp if setattr(p, "buffer_room_current", 12.0) else p.buffer_room_temp
    keep = p.tank_room_temp
    p.buffer_room_current = None
    return (a, keep, p.buffer_room_temp)


@claim("A room that is unavailable, stale or out of range is left out of the average, and never raises an input problem.", 21.0, "rooms.summarize")
def rmean():
    from heatpump_optimizer import rooms
    rd = lambda t, pr, e: NS(temperature_c=t, problem=pr, entity_id=e)
    return rooms.summarize([rd(20.0, None, "a"), rd(22.0, None, "b"), rd(40.0, "stale", "c")]).mean_c


@claim("The optimizer publishes their average and the spread between the coldest and the warmest room.", (21.0, 2.0), "rooms.summarize")
def rspread():
    from heatpump_optimizer import rooms
    s = rooms.summarize([NS(temperature_c=t, problem=None, entity_id=str(t)) for t in (20.0, 22.0)])
    return (s.mean_c, s.spread_c)


@claim("Most Swedish tariffs count the highest hour of each of three different days, so a cold morning with three high hours is one peak, not three.", [6.0, 4.0], "tariff._one_per_day")
def distinct():
    from heatpump_optimizer import tariff
    return sorted((kw for kw, _ in tariff._one_per_day([(6.0, "d1"), (5.0, "d1"), (4.0, "d2")])), reverse=True)


@claim("0 leaves it unconfigured, which keeps the fuse advisor and the fuse guard dormant", (None, 11.04), "EntryConfig.fuse_kw")
def fuse():
    from heatpump_optimizer.entry_config import EntryConfig
    f = lambda a: EntryConfig.from_mapping({"main_fuse_amperes": a, "main_fuse_phases": 3}).fuse_kw()
    return (f(0), round(f(16), 2))


@claim("the optimizer then writes Heating (or Heating + DHW) to it, at most once every 5 minutes", (True, False, True), "supply_hold.return_heating")
def cooling():
    from heatpump_optimizer import supply_hold as sh, pump_mode
    hass = F._make_hass()
    opts = ["Cooling", "Heating", "Heating + DHW", "DHW", "Cooling + DHW"]
    hass.states.set("select.m", FakeState("Cooling", attributes={"options": opts}))
    i = inp(cfg={"heat_pump_mode_entity": "select.m", "no_cooling_circuit": True})
    i.hass.states.set("select.m", FakeState("Cooling", attributes={"options": opts}))
    held = NS(cooling_returned=None, return_unheld=False)
    async def ok(*a):
        return True
    orig, orig_c = pump_mode.write_mode, sh.fault_hold.consult
    pump_mode.write_mode, sh.fault_hold.consult = ok, lambda *a: False
    try:
        run = lambda t: asyncio.run(sh.return_heating(i.entry, held, i, t))
        return (run(NOW), run(NOW + timedelta(minutes=4)), run(NOW + timedelta(minutes=6)))
    finally:
        pump_mode.write_mode, sh.fault_hold.consult = orig, orig_c


@claim("Nothing is written while Optimizer active is off or the fault hold holds, or to a mode entity that is a sensor.", (False, False), "supply_hold.return_heating")
def cooling_off():
    from heatpump_optimizer import supply_hold as sh
    opts = ["Cooling", "Heating"]
    out = []
    for ent, mode in (("select.m", "off"), ("sensor.m", "auto")):
        i = inp(cfg={"heat_pump_mode_entity": ent, "no_cooling_circuit": True}, mode=mode)
        i.hass.states.set(ent, FakeState("Cooling", attributes={"options": opts}))
        out.append(asyncio.run(sh.return_heating(i.entry, NS(cooling_returned=None, return_unheld=False), i, NOW)))
    return tuple(out)


@claim(["0 turns this off.", "A hot-water run is at least this long; a shorter one is lengthened."], (0.0, 10.0), "entry_config._leg_minutes")
def leg0():
    from heatpump_optimizer.entry_config import EntryConfig
    f = lambda v: EntryConfig.from_mapping({"mode_leg_dhw_min_minutes": v}).mode_leg_dhw_min_minutes
    return (f(0), f(None))

