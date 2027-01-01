"""D6-s10 s1: Finnish option-page sentences of /root/work/s1.txt, one check per stated fact."""
import asyncio, importlib.util, math
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import probelib
from probelib import check

# ---- earlier rigs: load b2/b3 with a collecting check(), reuse the facts that decide a sentence
_HELD, _real = {}, probelib.check


def _load(name):
    got = []
    probelib.check = lambda u, f, fn, kind="drive": got.append((u, f, kind, fn))
    try:
        spec = importlib.util.spec_from_file_location("s1_" + name, Path(__file__).parent / f"{name}.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        probelib.check = _real
    _HELD[name] = got
    return mod


b2, b3 = _load("b2"), _load("b3")

from harness import FakeHass, FakeState
from homeassistant.util import dt as dt_util
from custom_components.heatpump_optimizer import (
    accuracy, comfort_band, config_flow as cf, const as c, cop_law, debugger, emitters, heat_energy as he,
    mixing_valve as mv, optimizer as opt, price_model, setup_slots, sysid, tariff, thermal_learning as tl,
    thermal_model as tm, pv, room_source as rs, coordinator as co,
)

run = asyncio.run
NOW = datetime(2026, 1, 15, 12, tzinfo=timezone.utc)
TP = tm.ThermalParameters.from_config
T = "translations/fi.json#"


def reuse(uid, name, path_end, *facts):
    """Re-register earlier checks whose path ends in ``path_end`` and whose fact starts with one of ``facts``."""
    hit = [r for r in _HELD[name] if r[0].endswith(path_end) and (not facts or r[1].startswith(facts))]
    assert hit and len(hit) >= len(facts), (uid, path_end, facts)
    for _u, f, k, fn in hit:
        check(T + uid, f, fn, k)


# ---------------- entities ----------------
reuse("aa752890ca", "b2", "dd/space_setpoint_high_limit_entity", "sensor reading caps")
reuse("27ae4b1e6c", "b2", "dd/space_setpoint_high_limit_c", "typed limit caps")


def capped(option):
    from custom_components.heatpump_optimizer import pump_arbiter as pa
    inp = b2.AI(b2.flow_cfg(**{c.CONF_SPACE_SETPOINT_HIGH_LIMIT_C: option}), {b2.SP: b2.num(30, hi=65)})
    return pa._map_inputs(inp, b2.NOW, True).heat_c


check(T + "27ae4b1e6c", "limit applies only below the entity's own maximum (65)", lambda: capped(40) <= 40 and 40 < capped(80) <= 65)


# ---------------- comfort ----------------
def options(data=None, **states):
    h = FakeHass()
    for k, v in states.items():
        h.states.set(k, v)
    entry = b2.FakeEntry(data={"tibber_token": "x", **(data or {})})
    h.config_entries.entries.append(entry)
    flow = cf.HeatPumpOptimizerOptionsFlow(entry)
    flow.hass = h
    return h, entry, flow


def saved(choice):
    _h, entry, flow = options()
    res = run(flow._save_or_menu({c.CONF_TARGET_TEMP: 20.5, c.CONF_AFTER_SAVE: choice}, "comfort"))
    return entry.options.get(c.CONF_TARGET_TEMP), res


def menu_writes_now():
    stored, res = saved(cf.AFTER_SAVE_MENU)
    return stored == 20.5 and str(res["type"]).lower().endswith("menu")


check(T + "05c7eb40c6.1", "menu choice writes the entry at once and returns to a menu", menu_writes_now)
check(T + "05c7eb40c6.1", "close choice ends the dialog with the value saved",
      lambda: (lambda r: r["data"][c.CONF_TARGET_TEMP] == 20.5 and str(r["type"]).lower().endswith("create_entry"))(saved(cf.AFTER_SAVE_CLOSE)[1]))


def thermostat():
    from custom_components.heatpump_optimizer import climate
    got = []

    async def put(t, override=False):
        got.append(t)

    coord = NS(target_temperature=20.5, async_set_target_temperature=put, async_request_refresh=lambda: None)
    shown = climate.HeatPumpOptimizerClimate.native_target_temperature.fget(NS(coordinator=coord))
    _h, e, k = b2.coordinator({})
    run(k.async_set_target_temperature(21.5))
    ent = NS(coordinator=k)
    return (shown == 20.5 and climate.HeatPumpOptimizerClimate.native_target_temperature.fget(ent) == 21.5
            and e.options[c.CONF_TARGET_TEMP] == 21.5)


check(T + "abcad4a125.1", "climate entity shows the target and a set persists it", thermostat)
BAND = {c.CONF_MIN_TEMP: 18.0, c.CONF_MAX_TEMP: 23.0}
check(T + "eda0caff09.1", "target outside [min, max] is refused, inside accepted", lambda: (
    bool(comfort_band.violations({c.CONF_TARGET_TEMP: 17.0}, b2.EntryConfig.from_mapping(BAND)))
    and bool(comfort_band.violations({c.CONF_TARGET_TEMP: 24.0}, b2.EntryConfig.from_mapping(BAND)))
    and not comfort_band.violations({c.CONF_TARGET_TEMP: 21.0}, b2.EntryConfig.from_mapping(BAND))))
for uid, key in (("03ff785599", "day_start_hour_weekend"), ("8b8e5d815d", "day_start_hour_weekend")):
    reuse(uid, "b2", "weekend/dd/" + key, "weekend day temperature")
reuse("782609ccf7", "b2", "holiday/dd/holiday_day_start_hour", "holiday day temperature")


def away_beats_holiday():
    from custom_components.heatpump_optimizer import away
    cfg = opt.OptimizationConfig(holiday_comfort_day=22.0, holiday_comfort_night=21.0)
    day = datetime(2026, 1, 14, 12, tzinfo=timezone.utc)
    st = away.AwayState(active=True, setback_temperature=16.0, target_temperature=16.0)
    bands = away._setback_fields(cfg, st)
    planned = replace(cfg, holiday_dates=frozenset({day.date()}), **{k: v for k, v in bands.items() if k.startswith("holiday_comfort")})
    home = replace(cfg, holiday_dates=frozenset({day.date()}))
    return planned.get_comfort_temp(12, day) == 16.0 and home.get_comfort_temp(12, day) == 22.0


check(T + "3a93b81318", "with away active the setback replaces the holiday comfort", away_beats_holiday)


def mold_rh(rh):
    _h, _e, k = b2.coordinator({c.CONF_MOLD_GUARD_ENABLED: True, c.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.rh"}, {"sensor.rh": FakeState(rh, unit="%", last_updated=dt_util.utcnow())})
    run(k._update_current_state())
    k._current_state.room_temperature = 21.0
    f = k.mold_floor_series(np.array([-15.0]), target_cap=40.0)
    return -math.inf if f is None else float(f[0])


check(T + "63148e6a8a", "the sensor is read as relative humidity: a wetter room raises the mold floor", lambda: mold_rh("80") > mold_rh("60"))

# ---------------- hot water ----------------
reuse("8cf922667d", "b2", "schedule/dd/holiday_dhw_windows", "used on holiday days")


def same_grammar():
    def read(key, text):
        p = TP({c.CONF_DHW_ENABLED: True, key: text})
        return p.dhw_windows if key == c.CONF_DHW_WINDOWS else p.dhw_holiday_windows
    return all(read(c.CONF_DHW_WINDOWS, s) == read(c.CONF_HOLIDAY_DHW_WINDOWS, s)
               for s in ("06:00-07:00", "05:30-08:00, 17:00-22:00", "22:00-02:00"))


check(T + "60511d9a5b", "holiday windows parse as ordinary windows do", same_grammar)
for uid in ("3431bdc6cc", "b72f7c738c"):
    reuse(uid, "b2", "schedule/dd/dhw_windows_by_day", "on: weekday over holiday")
    reuse(uid, "b2", "by_day/dd/dhw_windows_mon", "set: applies that day")
for uid, d in zip(("467abb1adc", "ab9573bd3d", "8306ffe498", "8a4c8648f1", "09523ad214", "66c57b379b", "0407d2e6e7"),
                  ("mon", "tue", "wed", "thu", "fri", "sat", "sun")):
    reuse(uid, "b2", f"by_day/dd/dhw_windows_{d}", "set: applies that day")
check(T + "27634e8abe", "the slot takes exactly number, input_number, climate, water_heater",
      lambda: domains(c.CONF_DHW_SETPOINT_ENTITY) == {"number", "input_number", "climate", "water_heater"}, "value")


def domains(key):
    f = next(f for f in cf._OPTION_FIELDS if f.key == key)
    return set(f.widget.config["filter"][0]["domain"])


def solve(p, state, prices, start=NOW):
    from profiles import solve_inputs
    o = opt.HeatPumpOptimizer(tm.ThermalModel(p), opt.OptimizationConfig())
    n = len(prices)
    return o.optimize(inputs=solve_inputs(initial_state=state, prices=prices, outdoor_temps=np.full(n, 2.0), start_time=start))


def cycle_place(enabled, hours_since):
    from custom_components.heatpump_optimizer import legionella as lg
    p = TP({c.CONF_DHW_ENABLED: True, c.CONF_DHW_LEGIONELLA_ENABLED: enabled, c.CONF_DHW_LEGIONELLA_TEMP: 62.0,
            c.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 7.0, c.CONF_DHW_SETPOINT: 50.0, c.CONF_DHW_MIN_TEMP: 40.0})
    s = tm.ThermalState()
    s.dhw_temperature, s.dhw_hours_since_legionella = 45.0, hours_since
    return max(solve(p, s, np.ones(96)).dhw_temp_trajectory)


_CYC = {}


def cyc(enabled, hours):
    if (enabled, hours) not in _CYC:
        _CYC[enabled, hours] = cycle_place(enabled, hours)
    return _CYC[enabled, hours]


check(T + "acbd99918c.1", "an overdue cycle heats the tank to the cycle temperature; off never does",
      lambda: cyc(True, 200.0) >= 61.5 and cyc(False, 200.0) < 60.0)
check(T + "acbd99918c.1", "a cycle just run is not repeated at once", lambda: cyc(True, 1.0) < 60.0)
check(T + "efa1d4a69d.1", "the cycle takes the tank to the configured temperature (62)", lambda: 61.5 <= cyc(True, 200.0) < 66.0)

# ---------------- building ----------------
check(T + "9aee3de8b2", "building page carries valve, buffer, wood furnace tank and its probes", lambda: {
    c.CONF_MIXING_VALVE_MODE, c.CONF_BUFFER_TANK_VOLUME, c.CONF_WOOD_FURNACE_ENABLED, c.CONF_WOOD_TANK_TOP_ENTITY,
    c.CONF_WOOD_TANK_BOTTOM_ENTITY} <= b2._wood_schema({c.CONF_WOOD_FURNACE_ENABLED: True}))
reuse("b1f3966a73", "b2", "valve/dd/flow_curve_cop_enabled", "on: a hotter supply", "not available behind")
reuse("5c6499ec8e", "b2", "valve/dd/mixing_valve_target", "0 uses the top")
reuse("5c6499ec8e", "b2", "valve/dd/mixing_valve_write_entity", "only the commanded")


def read_mode():
    _h, _e, k = b2.coordinator({c.CONF_MIXING_VALVE_MODE: mv.MODE_SMART_READ, c.CONF_MIXING_VALVE_TARGET_ENTITY: "sensor.v",
                                c.CONF_MIXING_VALVE_WRITE_ENTITY: "number.v"}, {"sensor.v": "23.5", "number.v": "18"})
    wrote = []

    async def call(*a, **kw):
        wrote.append(1)

    _h.services.async_call = call
    run(k._update_current_state())
    k._mode = "auto"
    k._in_step = lambda: True
    k._pipeline.hub.action = {"valve_target": 21.0}
    run(k._command_valve_target())
    return k._thermal_params.mixing_valve_target == 23.5 and not wrote


check(T + "79c6eb40a3", "read-from-sensor reads the target and writes nothing", read_mode)
reuse("588f9bac9b", "b2", "valve/dd/mixing_valve_write_entity", "writes to the entity", "only the commanded")
reuse("5772a2452c", "b2", "valve/dd/mixing_valve_target", "0 uses the top")
check(T + "5772a2452c", "the field is bounded as a room temperature, below any flow temperature",
      lambda: next(f for f in cf._OPTION_FIELDS if f.key == c.CONF_MIXING_VALVE_TARGET).widget.config["max"] <= 30, "value")


def two_floor_evidence(answered):
    cfg = {c.CONF_MIXING_VALVE_MODE: mv.MODE_MANUAL, c.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0, c.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0}
    if answered:
        cfg.update({c.CONF_UPPER_EMITTER: c.EMITTER_RADIATORS, c.CONF_LOWER_EMITTER: c.EMITTER_FLOOR})
    return TP(cfg)


check(T + "85e9aa5620", "two floors: without both emitter answers outlet evidence changes nothing", lambda: (
    emitters.evidence_stay(two_floor_evidence(False)) == "emitters_unanswered"
    and emitters.evidence_stay(two_floor_evidence(True)) is None
    and emitters.emitter_circuits(replace(two_floor_evidence(False), emitter_evidence=1.0))
    == emitters.emitter_circuits(two_floor_evidence(False))
    and emitters.emitter_circuits(replace(two_floor_evidence(True), emitter_evidence=1.0))
    != emitters.emitter_circuits(two_floor_evidence(True))))
reuse("af2d3b68b2", "b2", "buffer/dd/buffer_tank_volume", "combi store")
reuse("4788f6a8bc", "b2", "", "hot water tank keeps the number", "a colder probe raises")


def standing_all():
    def buf(room, wood):
        cfg = {c.CONF_MIXING_VALVE_MODE: mv.MODE_MANUAL, c.CONF_BUFFER_TANK_VOLUME: 500, c.CONF_TANK_ROOM_TEMP: room}
        s = tm.ThermalState()
        s.buffer_tank_temperature = 60.0
        return tm.ThermalModel(TP(cfg)).simulate_step(s, 0.0, 15.0, dt_hours=1.0).buffer_tank_temperature

    def wood(room):
        p = TP({c.CONF_MIXING_VALVE_MODE: mv.MODE_MANUAL, c.CONF_TANK_ROOM_TEMP: room, c.CONF_WOOD_FURNACE_ENABLED: True,
                c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w", c.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0, c.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0})
        s = tm.ThermalState()
        s.wood_tank_temperature = 60.0
        return tm.ThermalModel(p).simulate_step(s, 0.0, 15.0, dt_hours=1.0).wood_tank_temperature

    return buf(5.0, False) < buf(25.0, False) and wood(5.0) < wood(25.0)


check(T + "4788f6a8bc", "buffer and wood tanks lose more to a colder room", standing_all)


def dhw_loss(room):
    p = TP({c.CONF_DHW_ENABLED: True, c.CONF_TANK_ROOM_TEMP: room})
    return tm.ThermalModel(p).simulate_dhw_step(55.0, 0.0, 5.0, dt_hours=4.0, draw_power=0.0)


check(T + "4788f6a8bc", "the hot water tank loses more to a colder room", lambda: dhw_loss(5.0) < dhw_loss(25.0) < 55.0)
for uid in ("65a2df9ea4",):
    reuse(uid, "b2", "buffer/dd/buffer_tank_volume", "combi store")
reuse("5e386f7c78", "b2", "combi/dd/combi_store", "layered: lower part")
check(T + "05ad0def76", "the two-separate-tanks answer is no combi store", lambda: (
    not TP({**b2.COMBI, c.CONF_COMBI_STORE: c.COMBI_STORE_SEPARATE}).one_store
    and TP(b2.COMBI).one_store))


def coil_preheat():
    on = b2.coil(**{c.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w"})
    hot, _ = tm.dhw_coil_draw_reduction(1.0, 70.0, 55.0, 8.0)
    cold, _ = tm.dhw_coil_draw_reduction(1.0, 8.0, 55.0, 8.0)
    return on and hot < cold == 1.0


check(T + "6c75e51cf5", "coil on a modelled wood tank cuts the refill heat when that tank is hot", coil_preheat)
reuse("53a34cd8aa", "b2", "wood/dd/external_heat_decay_minutes")


def dhw_held_in_plan(active):
    p = TP({c.CONF_DHW_ENABLED: True, c.CONF_DHW_SETPOINT: 55.0, c.CONF_DHW_MIN_TEMP: 40.0, c.CONF_DHW_LEGIONELLA_ENABLED: False})
    s = tm.ThermalState()
    s.dhw_temperature, s.external_heat_active = 47.0, active
    r = solve(p, s, np.r_[np.full(8, 0.01), np.ones(88)])
    return float(sum(r.dhw_power_schedule[:8]))


check(T + "05f15980e9", "with external heat active the plan holds back near-term hot water",
      lambda: dhw_held_in_plan(False) > 0.0 and dhw_held_in_plan(True) < dhw_held_in_plan(False))
reuse("41ffe79b9c", "b2", "wood/dd/external_heat_entity", "the entity can say", "switch stays", "flue probe")
reuse("43b1ce37b2", "b2", "wood/dd/valve_outlet_temp_entity", "outlet with tank probes")
reuse("182027ab41", "b2", "wood/dd/wood_lighting_lead_minutes")


def species():
    from custom_components.heatpump_optimizer import wood_fuel as wf
    keys = [k for k in c.WOOD_TYPES] if hasattr(c, "WOOD_TYPES") else ["birch", "spruce"]
    return len({round(wf.wood_sek_per_kwh(500, k, "packed", 75), 6) for k in keys}) > 1


check(T + "007a48a721", "the billed species changes the price per kWh", species)
check(T + "2886c2e0e0", "default wood type is mixed", lambda: c.DEFAULT_WOOD_TYPE == "mixed", "value")


def source_cost():
    from custom_components.heatpump_optimizer import hybrid_source as hy
    _h, _e, k = b2.coordinator({c.CONF_HYBRID_SOURCE_ENABLED: True, c.CONF_MIXING_VALVE_MODE: mv.MODE_MANUAL,
                                c.CONF_HYBRID_SOURCE_COST: 0.5, c.CONF_BUFFER_TANK_VOLUME: 300})
    fields, _r = hy.forecast(k._ctx._config if hasattr(k, "_ctx") else k._config, hy.flags_of(k), co._live_reader(k), 4, cooling=False)
    return list(fields["source_cost"]) == [0.5] * 4


check(T + "97c5f666b2", "the configured price is used as the per-heat-kWh cost, no further efficiency applied", source_cost)
reuse("789abacaeb", "b2", "hybrid/dd/hybrid_source_availability_entity", "on means available", "not set means")
reuse("e6cad3988c", "b2", "hybrid/dd/hybrid_source_hold_temp")
check(T + "972b28fe75", "the slot takes a switch",
      lambda: "switch" in domains("space_circulation_pump_entity"), "value")
reuse("972b28fe75", "b2", "circulation/dd/space_circulation_pump_entity", "paused in idle")
reuse("ad5937c575", "b2", "circulation/dd/upper_fan_entity")
reuse("d0190cbf6b", "b2", "circulation/dd/upper_fan_entity")


def lower_fans(flag, ok=True):
    p = TP({c.CONF_ZONE_EMITTERS: {"lower": [{"kind": c.EMITTER_FAN_CONVECTORS}]}, c.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0,
            c.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0})
    return emitters.still_fans(NS(read_bool=lambda k: NS(ok=ok and k == c.CONF_LOWER_FAN_ENTITY, flag=flag)), p)


for uid in ("ad5937c575.1", "d0190cbf6b.1"):
    check(T + uid, "lower fan: off reads as still; on or unreadable reads as running",
          lambda: "lower" in lower_fans(False) and not lower_fans(True) and not lower_fans(False, ok=False))


def plan_counts_on(zone):
    ent = c.CONF_UPPER_FAN_ENTITY if zone == "upper" else c.CONF_LOWER_FAN_ENTITY
    _h, _e, k = b2.coordinator({c.CONF_ZONE_EMITTERS: {zone: [{"kind": c.EMITTER_FAN_CONVECTORS}]}, ent: "switch.fan",
                                c.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0, c.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0}, {"switch.fan": "off"})
    run(k._update_current_state())
    live = k._thermal_params.still_fans
    _cfg, params, _state = k._solve_hubs(96, banded=False)
    return zone in live and params.still_fans == ()


check(T + "e810997dc8", "fans read off are still planned on", lambda: plan_counts_on("upper"))
check(T + "e810997dc8.1", "lower fans read off are still planned on", lambda: plan_counts_on("lower"))

# ---------------- room source B ----------------
B = {c.CONF_ROOM_SOURCE_B_KIND: "air-to-air", c.CONF_ROOM_SOURCE_B_POWER_ENTITY: "sensor.p",
     c.CONF_ROOM_SOURCE_B_FLAG_ENTITY: "switch.f", c.CONF_ROOM_SOURCE_B_SURFACE_ENTITY: "sensor.s"}


def spec_b(**kw):
    got = [s for s in rs.specs({**B, **kw}) if s.slot == "b"]
    return got[0]


STOVE = {c.CONF_ROOM_SOURCE_B_KIND: "stove", c.CONF_ROOM_SOURCE_B_FLAG_ENTITY: None}


def observe(cfg, states, dt_h=1.0, prev=None):
    from custom_components.heatpump_optimizer.inputs import InputReader
    hass = FakeHass({k: FakeState(v, unit=u, last_updated=dt_util.utcnow()) for k, (v, u) in states.items()})
    held = dict(prev or {})
    ec = b2.EntryConfig.from_mapping(cfg)
    return rs.observe_cycle(held, InputReader(hass, ec), dt_util.utcnow(), 21.0, ec, dt_h=dt_h)["b"]


P, S, F = ("1.0", "kW"), ("60", "°C"), ("on", None)
check(T + "477d932f5e", "B surface probe feeds a stored source's heat", lambda: observe({**B, **STOVE}, {"sensor.s": S}).release_kw > 0.0
      and observe({**B, **STOVE}, {"sensor.s": ("22", "°C")}).release_kw < observe({**B, **STOVE}, {"sensor.s": S}).release_kw)
check(T + "a89d5a38a4", "B power meter drives the instant source's heat", lambda: (
    observe({**B, c.CONF_ROOM_SOURCE_B_FLAG_ENTITY: None}, {"sensor.p": P}).release_kw > 0.0
    and observe({**B, c.CONF_ROOM_SOURCE_B_FLAG_ENTITY: None}, {"sensor.p": ("2.0", "kW")}).release_kw
    == 2 * observe({**B, c.CONF_ROOM_SOURCE_B_FLAG_ENTITY: None}, {"sensor.p": P}).release_kw))
NOP = {**B, c.CONF_ROOM_SOURCE_B_POWER_ENTITY: None}
check(T + "95ecdc79ed", "B on/off flag (switch or binary sensor) turns the source on at rated output", lambda: (
    observe(NOP, {"switch.f": F}).release_kw > 0.0 and observe(NOP, {"switch.f": ("off", None)}).release_kw == 0.0
    and {"switch", "binary_sensor"} <= set(setup_slots.ASSIGNABLE_KEYS[c.CONF_ROOM_SOURCE_B_FLAG_ENTITY])))
check(T + "2ff53f2abc", "B burn hours is stored in hours and sets the charge rate", lambda: (
    spec_b(**STOVE, **{c.CONF_ROOM_SOURCE_B_BURN_HOURS: 3.0}).burn_hours == 3.0
    and rs._integrate_flag_stored(spec_b(**STOVE, **{c.CONF_ROOM_SOURCE_B_BURN_HOURS: 1.0}), 0.0, NOW, NOW, NOW, 0.5)[0]
    > rs._integrate_flag_stored(spec_b(**STOVE, **{c.CONF_ROOM_SOURCE_B_BURN_HOURS: 4.0}), 0.0, NOW, NOW, NOW, 0.5)[0]))
check(T + "be05566035", "B decay hours is the exponential time constant", lambda: abs(rs._integrate_flag_stored(
    spec_b(**STOVE, **{c.CONF_ROOM_SOURCE_B_DECAY_HOURS: 3.0}), 10.0, None, None, NOW, 3.0)[0] - 10.0 / math.e) < 1e-9)
check(T + "01990c57a5", "B factor multiplies metered electrical kW into heat kW (a COP)", lambda: (
    observe({**B, c.CONF_ROOM_SOURCE_B_FACTOR: 4.0, c.CONF_ROOM_SOURCE_B_FLAG_ENTITY: None}, {"sensor.p": P}).release_kw == 4.0))
check(T + "f6d8e60209", "B rated kW is the heat assumed while the flag is on with no meter", lambda: observe(
    {**NOP, c.CONF_ROOM_SOURCE_B_RATED_KW: 3.5}, {"switch.f": F}).release_kw == 3.5)


# ---------------- tuning ----------------
def interval(minutes):
    _h, _e, k = b2.coordinator({c.CONF_OPTIMIZATION_INTERVAL: minutes})
    return k.update_interval


check(T + "1a8e3b46ef.1", "the coordinator refreshes every configured interval",
      lambda: interval(15) == timedelta(minutes=15) and interval(60) == timedelta(minutes=60))
check(T + "68ffc1f96a.1", "a shorter interval means more refreshes (solves) per day",
      lambda: timedelta(days=1) / interval(15) > timedelta(days=1) / interval(60))


def starts(power):
    o = NS(config=NS(start_price=1.0), model=NS(params=NS(min_electrical_power=1.0)))
    return opt._start_cost_fn(o, False)(np.array(power), None)


check(T + "93ee1d0254", "the objective charges a cycling plan more than a steady one of equal energy",
      lambda: starts([2.0, 0.0, 2.0, 0.0, 2.0, 0.0]) > starts([2.0, 2.0, 2.0, 0.0, 0.0, 0.0]) > 0)
reuse("476ab7a119", "b2", "risk/dd/price_risk_lambda", "premium only beyond")


# ---------------- heat curve ----------------
def both():
    got = []
    hass, _e, k = b2.coordinator({c.CONF_ECL110_DISPLACE_SET_TOPIC: "a/set", c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.n"},
                                 {"number.n": FakeState("0", attributes={"min": -10, "max": 10, "step": 1}, unit="°C")})

    async def call(domain, service, data, *a, **kw):
        got.append((domain, service))

    hass.services.async_call = call
    k._mode = "auto"
    run(k.async_publish_ecl110_command(displace_value=3.0, heat_pump_on=True))
    return ("mqtt", "publish") in got and any(d == "number" for d, _ in got)


check(T + "89b921dc10", "one command goes to the MQTT topic and the number entity", both)
check(T + "31d9ee95d9", "with topics and entity empty nothing is commanded", lambda: (
    not b2.hc.commanded({}) and b2.pub("", "") == [] and b2.hc.commanded({c.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.n"})))
reuse("c52b285997", "b2", "heat_curve_displace_entity", "offset kind restores", "persistent kind restores")
check(T + "c52b285997", "the slot takes number entities",
      lambda: "number" in domains(c.CONF_HEAT_CURVE_DISPLACE_ENTITY), "value")
check(T + "0a95d5d25e", "default 12 writes a day is under 7000 a year", lambda: (
    b2.EntryConfig.from_mapping({}).heat_curve_persistent_writes_per_day == 12 and 12 * 366 < 7000), "value")

# ---------------- building preset ----------------
reuse("761ec6aad5", "b3", "emitters/dd/lower_emitter_kinds", "several kinds per floor")
reuse("9d9070cd79", "b3", "emitters/dd/lower_emitter_kinds", "none picked")


def floor_answer_applies():
    p = TP({c.CONF_UPPER_EMITTER: c.EMITTER_FLOOR, c.CONF_LOWER_EMITTER: c.EMITTER_RADIATORS,
            c.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0, c.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0})
    return [z[0].kind for z in emitters.told_entries(p)] == [c.EMITTER_FLOOR, c.EMITTER_RADIATORS]


check(T + "9d9070cd79", "with no kinds listed each floor runs its floor-heating answer", floor_answer_applies)


def at_rating(kind, size=5.0):
    law = emitters.LAWS[kind]
    return emitters.bent(size * law.per_size * 50.0, 50.0, law.bend) / size


for uid, kind in (("e5df8dd1bd", c.EMITTER_RADIATORS), ("e5df8dd1bd.1", c.EMITTER_RADIATORS),
                  ("c40592994f", c.EMITTER_FAN_CONVECTORS), ("c40592994f.1", c.EMITTER_FAN_CONVECTORS)):
    check(T + uid, "a kW size is the output at 50 K excess (75/65/20)", lambda kind=kind: abs(at_rating(kind) - 1.0) < 0.01)


def sized(kind, loss, zone):
    p = TP({c.CONF_ZONE_EMITTERS: {zone: [{"kind": kind}]}, c.CONF_UPPER_FLOOR_THERMAL_MASS: 3.0,
            c.CONF_LOWER_FLOOR_THERMAL_MASS: 8.0, c.CONF_UPPER_FLOOR_HEAT_LOSS: loss, c.CONF_LOWER_FLOOR_HEAT_LOSS: loss,
            c.CONF_UPPER_EMITTER: c.EMITTER_RADIATORS, c.CONF_LOWER_EMITTER: c.EMITTER_RADIATORS})
    return emitters.emitter_ends(p)[1][0 if zone == "upper" else 1]


for uid, kind, zone in (("b463d99707", c.EMITTER_RADIATORS, "upper"), ("b463d99707.1", c.EMITTER_FLOOR, "upper"),
                        ("b463d99707.2", c.EMITTER_RADIATORS, "lower"), ("b463d99707.3", c.EMITTER_FLOOR, "lower")):
    check(T + uid, "empty size: conductance follows the house's heat loss",
          lambda kind=kind, zone=zone: sized(kind, 0.2, zone) > sized(kind, 0.1, zone) > 0.0)


def room_after(wind, sens=0.1):
    p = TP({c.CONF_WIND_SENSITIVITY: sens})
    return tm.ThermalModel(p).simulate_step(tm.ThermalState(), 0.0, -15.0, wind_speed=wind, dt_hours=1.0).room_temperature


def per_ms():
    base = tm.ThermalState().room_temperature
    d0, d5, d10 = (base - room_after(w) for w in (0.0, 5.0, 10.0))
    return d5 > d0 and abs((d10 - d5) - (d5 - d0)) < 0.05 * (d5 - d0) and room_after(5.0, 0.0) == room_after(0.0, 0.0)


check(T + "0a1e1c6514.1", "extra loss grows linearly per m/s and scales with the setting", per_ms)
reuse("b20b385abb.1", "b3", "climate/dd/window_area", "more of it")


def thermal_subset():
    page = b3.page_fields({})
    return {c.CONF_HOUSE_THERMAL_MASS, c.CONF_SLAB_HEAT_TRANSFER} <= page


check(T + "d41b3e9dcc", "the page offers the setup-flow thermal numbers", thermal_subset)


def only_here_and_setup():
    seen = {}
    for name in ("comfort", "building", "tuning", "entities", "hot_water", "entities_metering", "grid"):
        _h, _e, flow = options()
        res = run(getattr(flow, f"async_step_{name}")())
        seen[name] = {x["key"] for x in b3.fl._flatten_schema(res.get("data_schema"))}
    numbers = {c.CONF_HOUSE_THERMAL_MASS, c.CONF_HOUSE_HEAT_LOSS_COEFFICIENT, c.CONF_SLAB_THERMAL_MASS, c.CONF_SLAB_HEAT_TRANSFER}
    return not any(numbers & keys for keys in seen.values())


check(T + "d41b3e9dcc", "no other options page asks the raw house numbers", only_here_and_setup)
reuse("0fe8b93b6b", "b3", "dd/heat_pump_max_outlet_temp")
reuse("36b35f7dc5", "b3", "dd/compressor_modulation", "On/off declared overrides", "Modulating: the plan may book",
      "On/off: every planned step")


def heat_at(derate, power, **cfg):
    p = TP({c.CONF_HEAT_PUMP_MIN_POWER: 1.0, c.CONF_HEAT_PUMP_MAX_POWER: 3.0, **cfg})
    p.cop_partload_derate = derate
    return tm.heat_per_cop_kw(p, power)


check(T + "2a46265a40", "a configured derate applies with no heat meter mapped", lambda: TP(
    {c.CONF_HEAT_PUMP_COP_PARTLOAD_DERATE: 0.1}).cop_partload_derate == 0.1 and heat_at(0.1, 3.0) < 3.0)
check(T + "35778bf751", "below band/(band+max)=0.4 heat rises with power; above it falls near max", lambda: (
    abs(tm.partload_derate_limit(1.0, 3.0) - 0.4) < 1e-9 and heat_at(0.38, 3.0) > heat_at(0.38, 2.95)
    and heat_at(0.45, 3.0) < heat_at(0.45, 2.95)))
CM = "-10 10\n35 2.0 5.0\n45 1.5 4.0\n"


def cop_of(text, t=-10.0):
    return tm.ThermalModel(TP({c.CONF_COP_MAP: text})).compute_cop(t)


check(T + "31e9a89fed", "with a map the COP is the map's, not the nameplate curve's",
      lambda: cop_of(CM, -10.0) == 2.0 and cop_of(CM, 10.0) == 5.0 and cop_of("", -10.0) != 2.0)
check(T + "ebbc8bb737", "first line is the outdoor axis", lambda: cop_law.parse_map(CM).outdoor == (-10.0, 10.0)
      if hasattr(cop_law.parse_map(CM), "outdoor") else tuple(cop_law.parse_map(CM).grid[0]) == (-10.0, 10.0))
check(T + "2fcffbbacb", "each later line: supply then one COP per outdoor point",
      lambda: tuple(cop_law.parse_map(CM).grid[1]) == (35.0, 45.0) and cop_law.parse_map(CM).grid[2].tolist() == [[2.0, 5.0], [1.5, 4.0]]
      and b2.raised(lambda: cop_law.parse_map("-10 10\n35 2.0\n")) is not None)
check(T + "0a07f808c6", "spaces, tabs and semicolons separate", lambda: all(
    cop_law.parse_map(CM.replace(" ", sep)) == cop_law.parse_map(CM) for sep in ("\t", ";", "   ")))


def derated(includes):
    p = TP({c.CONF_COP_MAP: CM, c.CONF_COP_MAP_INCLUDES_DEFROST: includes})
    p.defrost_derate = NS(factor=lambda *a: 0.8)
    return tm.ThermalModel(p).compute_cop(0.0)


check(T + "20a5ebd6b0", "off (steady-state table): the learned defrost derate is applied; on: not",
      lambda: derated(False) < derated(True))


def learner(on):
    stub = NS(_ports=NS(config=lambda: {c.CONF_COP_LEARNING_ENABLED: on}), measured_cop=NS(refusal=None), _fold_cop=lambda d: None)
    tl.ThermalLearning._learn_cop(stub)
    return stub.measured_cop.refusal, tl._cop_load_key(stub, {}, TP({}))


check(T + "9330b559df", "off: no evidence folds and no stored scale is loaded", lambda: (
    learner(False) == (accuracy.COP_REFUSED_LEARNING_OFF, None) and learner(True)[0] is None and learner(True)[1] is not None))
check(T + "9330b559df", "off: plan prices the map/nominal at the configured scale", lambda: (
    b2.coordinator({c.CONF_COP_SCALE: 0.9, c.CONF_COP_LEARNING_ENABLED: False})[2]._thermal_params.cop_scale == 0.9))


def relearns():
    _h, e, k = b2.coordinator({c.CONF_COP_LEARNING_ENABLED: False, c.CONF_COP_SCALE: 0.9})
    lr = getattr(k, "_thermal_learning", None) or k._learned
    lr._load_scalars({tl.COP_STORE_KEY: 1.2, "cop_samples": 40})
    return lr.cop_samples == 0 and lr.payload()["cop_samples"] == 0 and lr.payload()[tl.COP_STORE_KEY] != 1.2


check(T + "9330b559df", "turned back on, the saved learning starts from zero samples", relearns)


# ---------------- grid ----------------
def tracker(distinct, peaks_n=2):
    t = tariff.CapacityTariff(enabled=True, price_per_kw=50.0, peaks_averaged=peaks_n, distinct_days=distinct)
    tr = tariff.PeakTracker()
    for day, hour, kw in ((5, 8, 9.0), (5, 10, 8.0), (6, 8, 3.0), (7, 8, 1.0)):
        tr.observe(datetime(2026, 1, day, hour, tzinfo=timezone.utc), kw, t)
    return tr.billed_peak_kw(t)


check(T + "c3367f3b90", "off averages the two highest hours even on one day; on takes one per day",
      lambda: tracker(False) == 8.5 and tracker(True) == 6.0)
check(T + "d9088e243f", "'Nov-Mar' parses to Nov..Mar", lambda: tariff.peak_tariff_months("Nov-Mar") == frozenset({11, 12, 1, 2, 3}))
check(T + "1bcaf013c7", "'07:00-19:00' parses and marks those hours peak", lambda: (
    (lambda t: t.sample_factor(datetime(2026, 1, 14, 12)) == 1.0 and t.sample_factor(datetime(2026, 1, 14, 20)) == 0.0)(
        tariff.CapacityTariff(peak_hours=tariff.peak_tariff_hours("07:00-19:00"), offpeak_factor=0.0))))


def outside_months():
    t = tariff.CapacityTariff(enabled=True, price_per_kw=50.0, months=tariff.peak_tariff_months("Nov-Mar"))
    tr = tariff.PeakTracker()
    for h in (8, 9, 10):
        tr.observe(datetime(2026, 6, 5, h, tzinfo=timezone.utc), 9.0, t)
    return t.sample_factor(datetime(2026, 6, 5, 8)) == 0.0 and t.sample_factor(datetime(2026, 1, 5, 8)) == 1.0 and tr.billed_peak_kw(t) == 0.0


def plan_knows():
    t = tariff.CapacityTariff(enabled=True, price_per_kw=50.0, months=tariff.peak_tariff_months("Nov-Mar"))

    def cost(month):
        f = tariff.window_factors(t, datetime(2026, month, 5, tzinfo=timezone.utc), 8)
        return float(np.sum(f))

    return cost(6) == 0.0 and cost(1) > 0.0


check(T + "59ae5ab6c3", "outside the months a window bills nothing", outside_months)
check(T + "59ae5ab6c3", "the plan's window factors are zero outside the months", plan_knows)

# ---------------- solar ----------------
reuse("1ac7e4137c", "b3", "dd/pv_export_price", "surplus-covered")
reuse("52ce3ecfdc", "b3", "dd/pv_export_price", "surplus-covered")
reuse("da777af503", "b3", "dd/pv_peak_kw")


def pv_out(eff):
    return float(pv.forecast_production_kw(np.array([500.0]), pv.PVConfig(enabled=True, peak_kw=10.0, system_efficiency=eff))[0])


check(T + "e384cd186b", "one factor scales irradiance to metered production", lambda: pv_out(0.8) == 4.0 and pv_out(0.4) == 2.0)


def house_solar(entities):
    cfg = {"pv_enabled": True, "pv_peak_kw": 5.0}
    if entities:
        cfg[c.CONF_PV_FORECAST_ENTITIES] = ["sensor.fc"]
    _h, _e, k = b2.coordinator(cfg, {"sensor.fc": "999"} if entities else {})
    now = dt_util.now()
    start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    k._weather_forecast = [{"datetime": (start + timedelta(hours=i)).isoformat(), "temperature": 1.0,
                            "solar_irradiance": 321.0} for i in range(72)]
    k._prices = [{"starts_at": (start + timedelta(hours=i)).isoformat(), "total": 1.0} for i in range(48)]
    return [float(x) for x in k._forecast_arrays(now).solar_radiation[:16]]


check(T + "ab22fe4ea5", "forecast sensors leave house solar on the weather irradiance",
      lambda: house_solar(True) == house_solar(False) == [321.0] * 16)

# ---------------- away / quick setup ----------------
reuse("0f8b901c1b", "b3", "dd/away_presence_entity", "toggle (override)")


def toggle_persists():
    from custom_components.heatpump_optimizer import away
    cfg = away.AwayConfig(presence_entity="person.a")

    async def est(_t):
        return 1.0

    def go(on, when):
        return run(away.resolve(cfg, now=when, presence_raw="home", presence_attributes=None, return_raw=None,
                                comfort_temp=21.0, estimate_recovery=est, override_active=on)).active

    return go(True, NOW) and go(True, NOW + timedelta(days=30)) and not go(False, NOW)


check(T + "0f8b901c1b", "the toggle stays over a home reading until turned off", toggle_persists)


def no_prefill():
    keys = b3.qs_fields("options")
    return bool(keys) and not any("device" in k for k in keys) and hasattr(cf.HeatPumpOptimizerOptionsFlow, "async_step_modbus_prefill")


check(T + "d9d2290e50", "options quick setup has no device field; prefill has its own page", no_prefill)


def dhw_default():
    from custom_components.heatpump_optimizer import quick_setup as q
    schema = cf._quick_setup_schema({}, suggest_stored=False)
    got = {x["key"]: x for x in b3.fl._flatten_schema(schema)}[q.FIELD_DHW_TANK]
    return got.get("default") is True


check(T + "98f4189b50.1", "the hot-water tank answer is on by default", dhw_default)


# ---------------- learning ----------------
def learned_shown():
    from custom_components.heatpump_optimizer import button, sensor
    _h, _e, k = b2.coordinator({c.CONF_COMFORT_LEARNING_ENABLED: True})
    k._comfort_learner.learned_weight = k._comfort_learner.configured_weight * 2
    run(k.async_reset_comfort_weight())
    return (issubclass(sensor.ComfortWeightSensor, sensor.HeatPumpOptimizerSensorBase)
            and sensor.ComfortWeightSensor._payload_path == ("comfort_weight",) and hasattr(button, "ResetComfortWeightButton")
            and k._comfort_learner.learned_weight == k._comfort_learner.configured_weight)


check(T + "b816ad1d6c", "sensor publishes the learned weight and reset returns it", learned_shown)


def drift_stops(phase, room):
    s = sysid.SystemIdentification()
    s.phase, s.phase_started, s._baseline_temp = phase, NOW, 21.0
    s.step(NOW + timedelta(minutes=5), room, -5.0, 1.0, np.ones(8), 0, 3.0, cop=3.0)
    return s.phase == sysid.PHASE_ABORTED


check(T + "1603fd4039", "a running experiment aborts when the room drifts, in settle and step", lambda: (
    drift_stops(sysid.PHASE_SETTLING, 25.0) and drift_stops(sysid.PHASE_STEP, 17.0) and not drift_stops(sysid.PHASE_SETTLING, 21.0)))


def shaped():
    m = price_model.PriceShapeModel()
    for d in range(1, 40):
        m.observe_day(datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(days=d), [1.0] * 12 + [3.0] * 12)
    return m


def tail(model):
    start = datetime(2026, 2, 12, tzinfo=timezone.utc)
    times = [start + timedelta(hours=i) for i in range(30)]
    return price_model.extend_price_series([1.0] * 12 + [3.0] * 12, 30, times, model)


check(T + "ae7c8555ca", "the tail follows the learned daily shape and is marked estimated", lambda: (
    (lambda p, mask, s: bool(p[24] < p[23] and not mask[24:].any() and mask[:24].all()))(*tail(shaped()))))


def prior(on):
    _h, _e, k = b2.coordinator({c.CONF_PRICE_PRIOR_ENABLED: on})
    return k._price_prior()


check(T + "2946df28aa", "off: no model, and the tail repeats the last price", lambda: (
    prior(False) is None and prior(True) is not None and set(tail(prior(False))[0][24:]) == {3.0}))


def debug_names():
    cols = debugger.trace_columns({c.CONF_POWER_ENTITY: "sensor.my_meter", "nested": {"x": ["sensor.a"]}})
    return set(cols) == {c.CONF_POWER_ENTITY, "nested/x[0]"}


check(T + "7c65e5b20e", "trace columns are setting names, not entity ids", debug_names)
check(T + "7c65e5b20e", "a sensor's text is dropped; switch/select text is kept", lambda: (
    debugger.trace_cell("sensor.x", "Kitchen") == debugger.TRACE_GAP and debugger.trace_cell("switch.x", "on") == "on"
    and debugger.trace_cell("select.x", "Heating") == "Heating"))
check(T + "7c65e5b20e", "no text but on/off or selector states (a sensor's 'unavailable')",
      lambda: debugger.trace_cell("sensor.x", "unavailable") == debugger.TRACE_GAP)


# ---------------- metering ----------------
reuse("835b4d3121", "b3", "dd/heat_pump_heat_energy_entity", "counter replaces")
def split():
    d = he.ModeDwell()
    d.observe(NOW, he.SPACE, NOW)
    d.observe(NOW + timedelta(minutes=45), he.DHW, NOW + timedelta(minutes=45))
    d.observe(NOW + timedelta(hours=1), he.DHW, NOW + timedelta(minutes=45))
    a = he.attribution(d.shares(NOW, NOW + timedelta(hours=1)), (1.0, 0.0))
    return abs(he.space_heat_kw(4.0, a, True) - 3.0) < 1e-9


def unsplit():
    from custom_components.heatpump_optimizer import pump_mode as pm
    d = he.ModeDwell()
    d.observe(NOW, None, NOW)
    d.observe(NOW + timedelta(hours=1), None, NOW)
    a = he.attribution(d.shares(NOW, NOW + timedelta(hours=1)), (0.6, 0.4))
    return he.space_heat_kw(4.0, a, True) is None and set(pm.SINGLE_DUTY) == {pm.MODE_HEAT, pm.MODE_DHW}


check(T + "f3db71233c", "a counter span is split by time in each mode", split)
check(T + "f3db71233c", "combined or no mode: an hour that heated the tank is not read as space", unsplit)
reuse("d1fd72f5e7", "b3", "dd/heat_pump_power_entity", "watts or kilowatts")
reuse("50eed52422", "b3", "dd/heat_pump_power_entity", "without it efficiency")


def no_meter():
    _h, _e, k = b2.coordinator({c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p"}, {"switch.p": "on"})
    run(k._update_current_state())
    return k._measured_power is None


check(T + "50eed52422", "without a power meter no measured draw exists", no_meter)
reuse("cd30ccdb59", "b3", "dd/heat_pump_thermal_power_entity", "watts read as kW")
check(T + "1f47d97a1b", "the choice offers a real meter or an estimate",
      lambda: {c.METER_SOURCE_METER, c.METER_SOURCE_ESTIMATE} <= set(cf._METER_SOURCES), "value")
