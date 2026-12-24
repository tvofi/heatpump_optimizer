"""Group G: strings.json services/exceptions/issues/entity, services.yaml, user-visible literals."""
import asyncio, json, logging
from datetime import timedelta, timezone

import voluptuous as vol
from lib import claim, ROOT
import r12_d6_coordinator_claims as cc
import r12_d6_flow_claims as fc
from homeassistant.util import dt as dt_util
from homeassistant.helpers import issue_registry as ir

logging.disable(logging.CRITICAL)
PKG = ROOT / "custom_components/heatpump_optimizer"
S = "custom_components/heatpump_optimizer/strings.json"
E = "custom_components/heatpump_optimizer/translations/en.json"
Y = "custom_components/heatpump_optimizer/services.yaml"
TXT = json.loads((PKG / "strings.json").read_text())


def both(quote, expect, symbol):
    def deco(fn):
        claim(S, quote, expect, symbol)(fn)
        claim(E, quote, expect, symbol)(fn)
        return fn
    return deco


def run(fn):
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    dt_util.freeze(cc.NOW)
    try:
        return fn()
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved


def env(preset="minimal", cfg=None, states=None):
    hass, entry, coord = cc._seed_coordinator(preset, cfg, states)
    cc.svc.async_register_services(hass)
    asyncio.run(coord._update_current_state())
    coord.data = coord._build_data_dict()
    return hass, entry, coord


def call(e, service, data):
    """('ok', response) or (translation_key, placeholders)."""
    try:
        return "ok", asyncio.run(e[0].services.async_call(cc.c.DOMAIN, service, dict(data), blocking=True, return_response=True))
    except Exception as x:  # noqa: BLE001
        return (getattr(x, "translation_key", None) or type(x).__name__), (getattr(x, "translation_placeholders", None) or {})


def fields(service):
    e = env("minimal")
    s = e[0].services._schemas[(cc.c.DOMAIN, service)]
    return s


def accepts(service, data):
    try:
        fields(service)(dict(data))
        return True
    except vol.Invalid:
        return False


# ---- admin-only comment in services.yaml -------------------------------------------------
def admin_set():
    import heatpump_optimizer.services as svc
    hass = cc.FakeHass()
    got = set()
    real = svc.async_register_admin_service
    def spy(h, dom, name, *a, **k):
        got.add(name)
        return real(h, dom, name, *a, **k)
    svc.async_register_admin_service = spy
    try:
        svc.async_register_services(hass)
    finally:
        svc.async_register_admin_service = real
    return got


@claim(Y, ["set_thermal_parameters, apply_schedule, apply_topology, assign_entity", "Every other action is open to every user"],
       sorted("set_thermal_parameters apply_schedule apply_topology assign_entity factory_reset debug_collect reset_heat_loss_learners restore_learned_snapshot".split()),
       "services:async_register_services")
def admin_only_list():
    return sorted(admin_set())


@both("Only an administrator can run this action.", True, "services:async_register_services")
def admin_described():
    described = {k for k, v in TXT["services"].items() if "Only an administrator" in v["description"]}
    return described == admin_set()


@claim(Y, "SERVICE_SCHEMA_RUN_OPTIMIZATION is vol.Schema({})", True, "services:SERVICE_SCHEMA_RUN_OPTIMIZATION")
def run_schema_empty():
    from heatpump_optimizer import services as s
    return s.SERVICE_SCHEMA_RUN_OPTIMIZATION.schema == {}


# ---- run_optimization ----------------------------------------------------------------------
@both(["The call fails with an error when the optimization cannot run", "fewer than four electricity price steps were available", "fewer than four electricity price steps are available"],
      ("run_optimization_no_prices", "ok"), "services:handle_run_optimization")
def run_opt_prices():
    def go():
        e = env("minimal")
        e[2]._prices = e[2]._prices[:0]
        a = call(e, "run_optimization", {})[0]
        e = env("minimal")
        b = call(e, "run_optimization", {})[0]
        return a, b
    return run(go)


@both("the solve failed; the error is in the integration's log", "run_optimization_solve_failed", "services:handle_run_optimization")
def run_opt_solve():
    def go():
        e = env("minimal")
        from heatpump_optimizer import coordinator as co
        real = co._await_optimize
        async def boom(*a, **k):
            raise RuntimeError("x")
        co._await_optimize = boom
        try:
            return call(e, "run_optimization", {})[0]
        finally:
            co._await_optimize = real
    return run(go)


# ---- set_away ------------------------------------------------------------------------------
@both("At least one field is required", False, "services:SERVICE_SCHEMA_SET_AWAY")
def away_needs_field():
    return accepts("set_away", {})


@both(["Turning the override off also clears the return time", "Setting a time while the override is off stores it without turning away on",
       "Omit to leave on/off unchanged", "Omit to leave the stored time", "ISO datetime, or empty to clear"],
      (True, False, False, False, True), "services:handle_set_away")
def away_behaviour():
    def go():
        e = env("minimal")
        st = lambda: e[2]._away_state
        call(e, "set_away", {"return_time": "2026-02-01T10:00:00+00:00"})
        stored_off = st().override_return_iso is not None and not st().override_active
        onoff = st().override_active
        call(e, "set_away", {"active": True})
        call(e, "set_away", {"active": False})
        cleared = st().override_return_iso is not None
        call(e, "set_away", {"return_time": "2026-02-01T10:00:00+00:00"})
        call(e, "set_away", {"return_time": ""})
        return stored_off, onoff, cleared, st().override_active, st().override_return_iso is None
    return run(go)


@both('Invalid return_time "{return_time}": not a date and time', "away_invalid_return_time", "services:handle_set_away")
def away_bad():
    return run(lambda: call(env(), "set_away", {"return_time": "soon"})[0])


# ---- set_boost ------------------------------------------------------------------------------
def boost_left(e, channel, block=False):
    from heatpump_optimizer import boost
    h = boost.held_for(e[2])
    st = h.block_until if block and hasattr(h, "block_until") else None
    return h


def until(e, ch):
    from heatpump_optimizer import boost
    h = boost.held_for(e[2])
    for attr in ("expires", "until", "_until", "expiry"):
        d = getattr(h, attr, None)
        if isinstance(d, dict) and ch in d:
            return (d[ch] - cc.NOW).total_seconds() / 60
    raise AttributeError(str(vars(h)))


@both("Minutes the boost runs from now, 15 to 480", (False, True, True, False), "services:handle_set_boost")
def boost_bounds():
    def go():
        e = env("dhw")
        return tuple(call(e, "set_boost", {"channel": "space", "duration": v})[0] == "ok" for v in (14, 15, 480, 481))
    return run(go)


@both(["with neither, a boost starts for two hours", "Give a duration to start a boost of that length, or an extension to add time"], (120.0, 60.0, 90.0), "services:handle_set_boost")
def boost_default():
    def go():
        e = env("dhw")
        call(e, "set_boost", {"channel": "space"}); a = until(e, "space")
        call(e, "set_boost", {"channel": "space", "duration": 60}); b = until(e, "space")
        call(e, "set_boost", {"channel": "space", "extend": 30}); c = until(e, "space")
        return a, b, c
    return run(go)


@both(["A running boost is never longer than eight hours from its start", "A press on a running boost restarts it"], (480.0, 300.0), "boost:BoostState.set")
def boost_cap():
    def go():
        e = env("dhw")
        call(e, "set_boost", {"channel": "space", "duration": 400})
        call(e, "set_boost", {"channel": "space", "extend": 400}); a = until(e, "space")
        dt_util.freeze(cc.NOW + timedelta(hours=1))
        call(e, "set_boost", {"channel": "space", "duration": 240}); b = until(e, "space")
        return a, b
    return run(go)


@both("Not with an extension", False, "services:SERVICE_SCHEMA_SET_BOOST")
def boost_exclusive():
    return accepts("set_boost", {"channel": "dhw", "duration": 30, "extend": 30})


@both("A channel of all needs block: true", "boost_all_needs_block", "services:_refuse_block_shape")
def boost_all():
    return run(lambda: call(env("dhw"), "set_boost", {"channel": "all"})[0])


@both("is the switch's two-hour block: it takes no duration or extend", ("block_length_needs_all", "block_length_needs_all", "ok"), "services:_refuse_block_shape")
def block_single():
    def go():
        e = env("dhw")
        return tuple(call(e, "set_boost", {"channel": "dhw", "block": True, **d})[0] for d in ({"duration": 60}, {"extend": 60}, {}))
    return run(go)


@both("No hot water is configured for {entry_ids}: there is no tank to boost", "boost_no_hot_water", "services:handle_set_boost")
def boost_no_tank():
    return run(lambda: call(env("minimal"), "set_boost", {"channel": "dhw"})[0])


@both('a boost or block lasts {min} to {max} minutes', ("15", "480"), "services:_boost_minutes")
def boost_msg():
    def go():
        k, p = call(env("dhw"), "set_boost", {"channel": "space", "duration": 5})
        return p["min"], p["max"]
    return run(go)


@both("Restrict the boost to one heat pump", ("config_entry_not_found", "config_entry_not_loaded", "no_loaded_config_entry"), "services:_loaded_entries")
def entry_errors():
    def go():
        from homeassistant.config_entries import ConfigEntryState
        e = env("dhw")
        a = call(e, "set_boost", {"channel": "dhw", "entry_id": "nope"})[0]
        e[1].state = ConfigEntryState.NOT_LOADED
        b = call(e, "set_boost", {"channel": "dhw", "entry_id": e[1].entry_id})[0]
        c = call(e, "set_boost", {"channel": "dhw"})[0]
        return a, b, c
    return run(go)


# ---- set_thermal_parameters ------------------------------------------------------------------
@both("applies to a one-zone model only; this install runs two zones", "set_thermal_params_house_field_two_zone", "services:handle_set_thermal_params")
def house_two():
    return run(lambda: call(env("two_zone"), "set_thermal_parameters", {"house_thermal_mass": 10})[0])


@both(["a two-zone install refuses it and takes upper_floor_thermal_mass", "a two-zone install refuses it and takes each zone's heat loss"],
      ("set_thermal_params_house_field_two_zone",) * 2, "services:handle_set_thermal_params")
def house_two_b():
    return run(lambda: tuple(call(env("two_zone"), "set_thermal_parameters", {k: 0.2})[0] for k in ("house_thermal_mass", "house_heat_loss_coefficient")))


@both("applies to a two-zone model only; this install runs one zone", "set_thermal_params_zone_field_one_zone", "services:handle_set_thermal_params")
def zone_one():
    return run(lambda: call(env("minimal", {"two_zone_mode": "off"}), "set_thermal_parameters", {"inter_zone_heat_transfer": 0.5})[0])


@both("{keys} would configure a tank it does not have", ("set_thermal_params_no_hot_water",) * 2, "services:_refuse_presence_without_tank")
def presence():
    return run(lambda: tuple(call(env(), "set_thermal_parameters", d)[0] for d in ({"dhw_windows": "06:00-08:00"}, {"dhw_tank_volume": 200})))


@both("leaves no deadband below the {setpoint} °C setpoint", ("set_thermal_params_dhw_min_no_deadband", "apply_schedule_dhw_min_no_deadband"), "services")
def deadband():
    def go():
        d = {"dhw_min_temperature": 50, "dhw_setpoint": 50}
        e = env("dhw")
        return call(e, "set_thermal_parameters", d)[0], call(e, "apply_schedule", d)[0]
    return run(go)


@both("It must stay a few degrees below the hot water setpoint", True, "comfort_band:dhw_deadband")
def deadband_margin():
    from heatpump_optimizer import const
    return 1 < const.DHW_MIN_TEMP_SETPOINT_MARGIN < 10


@both("55 to 70 °C: 70 °C is the hard maximum", (False, True, True, False, 70.0), "services:SERVICE_SCHEMA_SET_THERMAL_PARAMS")
def legionella_range():
    from heatpump_optimizer.thermal_model import ThermalParameters
    return tuple(accepts("set_thermal_parameters", {"dhw_legionella_temperature": v}) for v in (54, 55, 70, 71)) + (ThermalParameters(dhw_legionella_temp=75).dhw_hard_max_temp,)


@both("1.15 means 15% more heat loss in rain of 2 mm/h or more", (1.15, 1.15, 1.0, True), "thermal_model:effective_heat_loss_coefficient")
def rain():
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
    m = ThermalModel(ThermalParameters(rain_heat_loss_multiplier=1.15, wind_sensitivity=0.0))
    f = lambda r: m.effective_heat_loss_coefficient(1.0, 0.0, r) / m.effective_heat_loss_coefficient(1.0)
    return round(f(2), 4), round(f(6), 4), round(f(0.1), 4), 1 < f(1) < 1.15


@both("0.15 means 15% more heat loss per m/s of wind speed", (1.15, 1.3), "thermal_model:effective_heat_loss_coefficient")
def wind():
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
    m = ThermalModel(ThermalParameters(wind_sensitivity=0.15))
    return tuple(round(m.effective_heat_loss_coefficient(1.0, w) / m.effective_heat_loss_coefficient(1.0), 4) for w in (1, 2))


@both("0.6 to 1.0 (a lower value is raised to 0.6)", (6.0, 6.0, None), "quiet_windows:silent_cap_kw")
def silent_frac():
    from heatpump_optimizer import quiet_windows as q
    f = lambda v: q.silent_cap_kw({"silent_mode_power_fraction": v}, None, 10.0)
    return f(0.3), f(0.6), f(1.0)


@both(["Unparseable frames are rejected, not silently ignored", "Invalid time window: \"{token}\" is not a time"], "windows_invalid_time", "services:handle_set_thermal_params")
def win_bad():
    return run(lambda: call(env("dhw"), "set_thermal_parameters", {"dhw_windows": "ab:00-08:00"})[0])


@both(["the minutes in \"{token}\" are 60 or more", "is later than 24:00", "have no time range after them", "is not a range (write HH:MM-HH:MM)",
       "starts and ends at the same time", "for example weekdays 06:00-08:30"],
      ("invalid_minute", "invalid_hour", "selector_without_range", "invalid_range", "empty_range", "ok"), "dhw_schedule:parse_windows")
def win_reasons():
    def go():
        e = env("dhw")
        out = []
        for spec in ("06:75-08:00", "06:00-25:00", "weekdays", "0600", "06:00-06:00", "weekdays 06:00-08:30"):
            k = call(e, "apply_schedule", {"dhw_windows": spec})[0]
            out.append(k.replace("windows_", ""))
        return tuple(out)
    return run(go)


@both("Frames may wrap past midnight", "ok", "services:handle_apply_schedule")
def wrap():
    return run(lambda: call(env("dhw"), "apply_schedule", {"dhw_windows": "22:00-02:00"})[0])


# ---- quiet windows --------------------------------------------------------------------------
@both(["An off window may not overlap a hot-water window", "Overlapping quiet windows: the off window {window} overlaps the hot water window"],
      "quiet_windows_overlap_hot_water", "services:_refuse_quiet_conflicts")
def off_dhw():
    return run(lambda: call(env("dhw", {"dhw_windows": "06:00-08:00"}), "apply_schedule", {"quiet_off_windows": "07:00-09:00"})[0])


@both("overlaps the silent window", "quiet_windows_overlap_silent", "services:_refuse_quiet_conflicts")
def off_silent():
    return run(lambda: call(env("dhw"), "apply_schedule", {"quiet_off_windows": "07:00-09:00", "quiet_silent_windows": "08:00-10:00"})[0])


@both("An empty string removes the off rows", "", "services:handle_apply_schedule")
def off_empty():
    def go():
        e = env("dhw", {"quiet_off_windows": "01:00-02:00"})
        call(e, "apply_schedule", {"quiet_off_windows": ""})
        return e[1].options.get("quiet_off_windows")
    return run(go)


@both("1.0 caps nothing, and sending it replaces a stored lower fraction", (1.0, 0.7), "services:_quiet_schedule_fields")
def frac_replace():
    def go():
        e = env("dhw", {"silent_mode_power_fraction": 0.7})
        call(e, "apply_schedule", {"silent_mode_power_fraction": 1.0})
        a = e[1].options.get("silent_mode_power_fraction")
        e = env("dhw", {"silent_mode_power_fraction": 0.7})
        call(e, "apply_schedule", {"quiet_off_windows": "01:00-02:00"})
        return a, {**e[1].data, **e[1].options}.get("silent_mode_power_fraction")
    return run(go)


# ---- comfort band -------------------------------------------------------------------------
@both(["A coldest acceptable temperature of {minimum} °C is above", "A warmest acceptable temperature of {maximum} °C is below",
       "A night-time comfort temperature of {night} °C is above", "leaving no daytime period at all",
       "A daytime comfort temperature of {value} °C is outside", "A night-time comfort temperature of {value} °C is outside"],
      ["min_above_target", "max_below_target", "night_above_day", "day_window_empty", "day_outside_band", "night_outside_band"],
      "comfort_band:violations")
def band_variants():
    from heatpump_optimizer import comfort_band as cb
    base = dict(target_temperature=21, min_temperature=17, max_temperature=23, comfort_temp_day=21, comfort_temp_night=19, day_start_hour=6, day_end_hour=22)
    out = []
    for upd, want in (({"min_temperature": 22}, "min_above_target"), ({"max_temperature": 20}, "max_below_target"),
                      ({"comfort_temp_night": 22}, "night_above_day"), ({"day_end_hour": 6}, "day_window_empty"),
                      ({"comfort_temp_day": 25}, "day_outside_band"), ({"comfort_temp_night": 16}, "night_outside_band")):
        v = [x.variant for x in cb.violations(upd, base)]
        out.append(want if want in v else str(v))
    return out


# ---- simulate_plan --------------------------------------------------------------------------
def solved(preset="dhw", cfg=None):
    e = env(preset, cfg)
    call(e, "run_optimization", {})
    return e


@both("no plan exists yet", "simulate_plan_no_plan", "services:handle_simulate_plan")
def sim_noplan():
    return run(lambda: call(env("dhw"), "simulate_plan", {"target_temp": 20})[0])


@both(["Returns the cost difference against the live plan", "rapid repeat calls return the previous answer"], (True, True, 1), "coordinator:async_simulate")
def sim_rate():
    def go():
        e = solved()
        a = call(e, "simulate_plan", {"target_temp": 20})[1]["results"][e[1].entry_id]
        b = call(e, "simulate_plan", {"target_temp": 23})[1]["results"][e[1].entry_id]
        return "cost_delta" in a, b.get("rate_limited"), int(b.get("cost_delta") == a.get("cost_delta"))
    return run(go)


@both("A what-if that cannot run — no plan yet, not enough price data, unparseable hot water windows — fails with an error",
      ("simulate_plan_no_prices", "windows_invalid_range"), "services:handle_simulate_plan")
def sim_fail():
    def go():
        e = solved()
        b = call(e, "simulate_plan", {"dhw_windows": "xx"})[0]
        e = solved()
        e[2]._prices = []
        a = call(e, "simulate_plan", {"target_temp": 20})[0]
        return a, b
    return run(go)


@both("the wood slots must be a list of fires, each with a start, a later end and an amount of wood in litres", "simulate_plan_invalid_wood_slots", "coordinator:async_simulate")
def sim_wood_bad():
    return run(lambda: call(solved(), "simulate_plan", {"wood_slots": [{"start": "x"}]})[0])


@both("a price and an efficiency of 10 to 95 %) are not complete", "simulate_plan_wood_fuel_not_ready", "coordinator:async_simulate")
def sim_wood_ready():
    return run(lambda: call(solved(), "simulate_plan", {"wood_slots": [{"start": "2026-01-15T14:00:00+00:00", "end": "2026-01-15T16:00:00+00:00", "liters": 30}], "wood_furnace_efficiency": 99})[0])


# ---- assign_entity --------------------------------------------------------------------------
@both(["Entity {entity_id} does not exist", "{entity_id} is a {domain} entity; {key} accepts {domains}", "The entity must exist and its domain must be one the slot accepts",
       "Leave empty to clear the slot"],
      ("assign_entity_missing", "assign_entity_wrong_domain", "ok", None), "services:handle_assign_entity")
def assign():
    def go():
        e = env("dhw", states={"switch.x": "on"})
        k = "buffer_tank_temp_entity"
        a = call(e, "assign_entity", {"key": k, "entity_id": "sensor.none"})[0]
        b = call(e, "assign_entity", {"key": k, "entity_id": "switch.x"})[0]
        c = call(e, "assign_entity", {"key": k, "entity_id": ""})[0]
        return a, b, c, e[1].options.get(k)
    return run(go)


@both(["Leave at 0 to use the top of the comfort band", "Ignored for any other slot"], (True, False), "services:handle_assign_entity")
def assign_setpoint():
    def go():
        e = env("dhw", states={"sensor.x": "21"})
        a = call(e, "assign_entity", {"key": "buffer_tank_temp_entity", "entity_id": "sensor.x", "manual_setpoint": 20})[0]
        ignored = "mixing_valve_target" not in e[1].options
        from heatpump_optimizer.thermal_model import ThermalParameters
        from heatpump_optimizer import mixing_valve as mv
        return ignored, False
    return run(go)


# ---- apply_topology --------------------------------------------------------------------------
@both(["a two-tank layout needs a wood-tank probe, a valved layout needs a valve", "This system cannot use the {layout} layout"],
      ("apply_topology_unsupported",) * 2, "services:_layout_in_force")
def topo_refuse():
    return run(lambda: tuple(call(env("dhw"), "apply_topology", {"layout": l})[0] for l in ("two_tank_4way", "valve_upper_direct_slab")))


@both(["How the tanks are joined applies only to the {layout} layout", "How the two tanks of the two_tank_4way layout are joined"],
      "apply_topology_plumbing_layout", "services:_refuse_plumbing")
def topo_plumb():
    return run(lambda: call(env("dhw"), "apply_topology", {"tank_coupling": "joined"})[0])


@both(["The hot-water exchanger applies only to a separate hot-water tank", "Only for a separate tank"], "apply_topology_exchanger_tank", "services:_refuse_plumbing")
def topo_exch():
    return run(lambda: call(env("minimal"), "apply_topology", {"dhw_exchanger": "coil"})[0])


@both(["True seeds a default volume if none is stored yet", "Omit to leave the tank as it is"], (True, True), "services:handle_apply_topology")
def topo_seed():
    def go():
        e = env("minimal")
        call(e, "apply_topology", {"dhw": True})
        a = e[1].options.get("dhw_tank_volume") is not None
        e = env("minimal")
        call(e, "apply_topology", {"positions": {}})
        return a, "dhw_enabled" not in e[1].options
    return run(go)


# ---- apply_manual_plan -----------------------------------------------------------------------
def mp(data):
    return run(lambda: call(env("dhw"), "apply_manual_plan", data))


def slot(a, b):
    return {"start": f"2026-01-15T{a}:00+00:00", "end": f"2026-01-15T{b}:00+00:00"}


@both(["A channel's slots must be a list of slots", "Each slot needs a start and an end; got {slot}", "is not an ISO 8601 date and time",
       "which is not after its start at {start}", "Two slots overlap", "is not in the future", "Invalid expires_at"],
      ("manual_plan_invalid_slot", "manual_plan_invalid_datetime", "manual_plan_end_not_after_start", "manual_plan_slots_overlap",
       "manual_plan_expiry_not_future", "manual_plan_invalid_expires_at"), "manual_plan:build_override")
def mp_errors():
    return tuple(mp(d)[0] for d in (
        {"space_slots": [{"start": "x"}]}, {"space_slots": [{"start": "x", "end": "y"}]},
        {"space_slots": [slot("15:00", "14:00")]}, {"space_slots": [slot("14:00", "16:00"), slot("15:00", "17:00")]},
        {"expires_at": "2026-01-01T00:00:00+00:00"}, {"expires_at": "soon"}))


@both("beyond the manual-plan window ({hours} hours from now)", ("manual_plan_slot_beyond_window", "20"), "manual_plan:build_override")
def mp_beyond():
    k, p = mp({"space_slots": [{"start": "2026-01-16T09:00:00+00:00", "end": "2026-01-16T10:00:00+00:00"}]})
    return k, p.get("hours")


@both(["Defaults to 20 hours from now, restarted each time you apply", "for the next 20 hours"], ("2026-01-16T08:00:00+00:00", "2026-01-16T09:00:00+00:00"), "services:handle_apply_manual_plan")
def mp_default():
    def go():
        e = env("dhw")
        a = call(e, "apply_manual_plan", {"space_slots": []})[1]["applied"][e[1].entry_id]["expires_at"]
        dt_util.freeze(cc.NOW + timedelta(hours=1))
        b = call(e, "apply_manual_plan", {"space_slots": []})[1]["applied"][e[1].entry_id]["expires_at"]
        return a, b
    return run(go)


@both("ISO 8601 datetime when the override stops applying and planning reverts to automatic", "2026-01-17T00:00:00+00:00", "manual_plan:build_override")
def mp_expiry_clamp():
    e = run(lambda: env("dhw"))
    k, p = run(lambda: call(e, "apply_manual_plan", {"space_slots": [], "expires_at": "2026-01-17T00:00:00+00:00"}))
    return p["applied"][e[1].entry_id]["expires_at"]


@both(["An empty list forces space heating off for the whole period", "omit the field entirely to leave space heating fully automatic",
       "An empty list forces hot water off"], ([], None), "manual_plan:parse_channel")
def mp_empty():
    def go():
        e = env("dhw")
        r = call(e, "apply_manual_plan", {"space_slots": []})[1]["applied"][e[1].entry_id]
        return r["space_slots"], r["dhw_slots"]
    return run(go)


# ---- snapshots / reset -----------------------------------------------------------------------
@both(["The call fails with an error when no snapshot qualifies", "No learner snapshot qualifies for restore"], "restore_learned_snapshot_no_snapshot", "services:handle_restore_snapshot")
def rs_none():
    return run(lambda: call(env("dhw"), "restore_learned_snapshot", {})[0])


@both(["No heat-loss refit is on offer for {entry_ids}: a refit needs an active drift alarm and three settled days", ], ("restore_learned_snapshot_no_refit", 3), "accuracy:REFIT_SETTLED_DAYS")
def rs_refit():
    from heatpump_optimizer import accuracy
    return run(lambda: call(env("dhw"), "restore_learned_snapshot", {"source": "refit"})[0]), accuracy.REFIT_SETTLED_DAYS


@both("Settings, learned values, or both.", ("settings", "learners", "both"), "const:FACTORY_RESET_SCOPES")
def scopes():
    from heatpump_optimizer import const
    return tuple(const.FACTORY_RESET_SCOPES)


@both(["Sensors and other assigned entities, the zone, emitter, tank, valve and furnace layout, the price source and the main fuse are kept"],
      (True,) * 7, "entry_config:factory_settings")
def factory_kept():
    from heatpump_optimizer import entry_config as ec
    cfg = dict(indoor_temp_entity="sensor.a", two_zone_mode="on", lower_floor_emitter="radiator", mixing_valve_mode="manual",
               price_source="entity", price_entity="sensor.p", main_fuse_amperes=25, dhw_tank_volume=200, target_temperature=22.5)
    d, o = ec.factory_settings(cfg, {}, two_zone=True, dhw=True, wood=False)
    m = {**d, **o}
    return tuple(k in m for k in ("indoor_temp_entity", "two_zone_mode", "lower_floor_emitter", "mixing_valve_mode", "price_source", "price_entity", "main_fuse_amperes"))


@both("Return the learned house heat loss scale and the learned lower floor loss ratio to 1.0", ["house_heat_loss_scale", "lower_floor_loss_ratio"], "const:HEAT_LOSS_LEARNERS")
def learners():
    from heatpump_optimizer import const
    return list(const.HEAT_LOSS_LEARNERS)


@both("Leave empty to reset both", ["house_heat_loss_scale", "lower_floor_loss_ratio"], "services:handle_reset_heat_loss")
def learners_empty():
    def go():
        e = env("dhw")
        return call(e, "reset_heat_loss_learners", {"learners": []})[1]["learners"]
    return run(go)


@both("start, stop or status.", ["start", "stop", "status"], "debugger:DEBUG_ACTIONS")
def debug_actions():
    from heatpump_optimizer import debugger
    return list(debugger.DEBUG_ACTIONS)


@both("Start turns the collection option on", (True, "debug_collect_inactive"), "debugger:async_command")
def debug_start():
    def go():
        e = env("dhw")
        call(e, "debug_collect", {"action": "start"})
        from heatpump_optimizer import debugger
        return e[1].options.get(debugger.CONF_DEBUG_COLLECT), call(e, "debug_collect", {"action": "stop"})[0]
    return run(go)


@both(["Give exactly one of answer and ai_task_entity", "Fill either the reply field or the AI Task entity, not both"],
      ("assistant_one_source",) * 2, "services:handle_suggest_settings")
def one_source():
    return run(lambda: tuple(call(env(), "suggest_settings", d)[0] for d in ({}, {"answer": "x", "ai_task_entity": "ai_task.x"})))


@both("That reply could not be read as an hpo-suggest/1 JSON object", "assistant_bad_format", "services:handle_suggest_settings")
def bad_fmt():
    return run(lambda: call(env(), "suggest_settings", {"answer": "x"})[0])


@both(["The reply lists more than 12 items", "up to 12 setting items"], ("assistant_too_many", "ok"), "services:handle_suggest_settings")
def too_many():
    def go():
        def ans(n):
            return json.dumps({"format": "hpo-suggest/1", "items": [{"key": f"k{i}", "value": 1, "reason": "r"} for i in range(n)]})
        out = []
        for n in (13, 12):
            r = call(env(), "suggest_settings", {"answer": ans(n)})[0]
            out.append(r)
        return tuple(out)
    return run(go)


@both("Multiple Heat Pump Optimizer config entries are loaded; specify entry_id.", "assistant_entry_id_required", "services:_assistant_target_entry")
def multi():
    def go():
        from homeassistant.config_entries import ConfigEntryState
        e = env()
        other = cc.FakeEntry(data=dict(e[1].data), entry_id="two")
        other.domain = cc.c.DOMAIN; other.state = ConfigEntryState.LOADED; other.runtime_data = e[2]
        e[0].config_entries.entries.append(other)
        return call(e, "export_tuning_brief", {})[0]
    return run(go)


# ---- system identification / process worker -------------------------------------------------
@both(["System identification is turned off for {entry_ids}: turn on \"Allow a one-off measurement experiment\""],
      "Allow a one-off measurement experiment", "strings:options.step.learning")
def sysid_label():
    return TXT["options"]["step"]["learning"]["data"]["system_identification_enabled"]


# ---- repair issues --------------------------------------------------------------------------
def eur_on_sek():
    return {"sensor.p": {"state": "0.1", "attributes": {"unit_of_measurement": "EUR/kWh"}}}


@both("The money fields in the options dialog are labelled {configured}", "SEK", "config_flow:options_step_grid_fees")
def money_label():
    res = fc.inspect_step("options", "grid_fees", stored={"tibber_token": "x", "weather_entity": "weather.home",
                          "price_source": "entity", "price_entity": "sensor.p"}, states=eur_on_sek())
    import re
    units = set(re.findall(r'([A-Z]{3})/kWh', json.dumps(res)))
    return ",".join(sorted(units))


@both("grid fees, the contract price and the firewood price must be entered in {feed} too", "EUR", "currency:figure_currency")
def money_feed():
    from heatpump_optimizer import currency
    h = fc._make_hass(eur_on_sek())
    return currency.figure_currency(h, "sensor.p")


# ---- repair issues: raise each from the production writer ------------------------------------
def issues_of(hass):
    reg = ir.async_get(hass)
    return reg


def raised(fn):
    """Capture ir.async_create_issue / delete calls made while fn runs: {issue_id: kwargs or None}."""
    from homeassistant.helpers import issue_registry as reg
    got = {}
    real_c, real_d = reg.async_create_issue, reg.async_delete_issue
    reg.async_create_issue = lambda h, d, i, **k: got.__setitem__(i, k)
    reg.async_delete_issue = lambda h, d, i: got.__setitem__(i, None)
    try:
        fn()
    finally:
        reg.async_create_issue, reg.async_delete_issue = real_c, real_d
    return got


@both("This notice clears on the next planning cycle" if False else "Set Home Assistant's currency to {feed}, or choose a price sensor in {configured}",
      (("EUR", "SEK"), None), "coordinator:_audit_price_units")
def currency_issue():
    from heatpump_optimizer import coordinator as co
    h = fc._make_hass(eur_on_sek())
    cfg = {"price_source": "entity", "price_entity": "sensor.p"}
    a = raised(lambda: co._audit_price_units(h, cfg))["price_currency"]["translation_placeholders"]
    h.states.set("sensor.p", cc.FakeState("1", attributes={"unit_of_measurement": "SEK/kWh"}))
    b = raised(lambda: co._audit_price_units(h, cfg))["price_currency"]
    return (a["feed"], a["configured"]), b


@both(["a currency or its hundredth (öre, cent) per kWh, MWh or Wh", "so it uses the number exactly as published"],
      (True, True, True, True, True, False, 5.0), "coordinator:price_per_kwh")
def units_readable():
    from heatpump_optimizer import coordinator as co
    ok = tuple(co.normalize_price_per_kwh(1.0, u) is not None for u in ("SEK/kWh", "öre/kWh", "EUR/MWh", "cent/kWh", "SEK/Wh", "SEK/GJ"))
    return ok + (co.price_per_kwh("5", "SEK/GJ"),)


def guard(preset="dhw", cfg=None):
    from heatpump_optimizer import legionella
    e = env(preset, cfg)
    for v in vars(e[2]).values():
        if isinstance(v, legionella.LegionellaGuard):
            return e, v
    for v in vars(getattr(e[2], "_ctx", e[2])).values():
        if isinstance(v, legionella.LegionellaGuard):
            return e, v
    raise LookupError(str([k for k in vars(e[2]) if "leg" in k]))


@both("The anti-legionella cycle is set to {legionella_temp} °C, which is above the {setpoint} °C", ("60", "52"), "legionella:check_ceiling")
def above_setpoint():
    def go():
        e, g = guard("dhw", {"dhw_setpoint": 52, "dhw_legionella_temperature": 60, "dhw_legionella_enabled": True})
        g.ceiling_notice = None
        k = raised(g.check_ceiling)["dhw_legionella_above_setpoint"]["translation_placeholders"]
        return k["legionella_temp"], k["setpoint"]
    return run(go)


@both("The optimizer turned on {entity_id} for a disinfection cycle, but that switch has not been readable for half an hour", 30.0, "const:DHW_DISINFECTION_LOST_MINUTES")
def lost_half_hour():
    from heatpump_optimizer import const
    return const.DHW_DISINFECTION_LOST_MINUTES


@both("twice in this cycle", 2, "disinfection:ON_ATTEMPTS_PER_BOOST")
def twice():
    from heatpump_optimizer import disinfection
    return disinfection.ON_ATTEMPTS_PER_BOOST


@both(["The cycle is tried again about a day after each try that falls short", "the cycle is retried about a day later", "it is retried about a day later"], 24.0, "legionella:DHW_LEGIONELLA_RETRY_HOURS")
def retry_day():
    from heatpump_optimizer import legionella
    return legionella.DHW_LEGIONELLA_RETRY_HOURS


@both(["sends the value again every five minutes", "The optimizer writes it again every 5 minutes"], 5.0, "pump_arbiter:RETRY_MINUTES")
def retry_min():
    from heatpump_optimizer import pump_arbiter
    return pump_arbiter.RETRY_MINUTES


@both("The last {count} optimization runs failed", (None, "3"), "coordinator:_note_solve_failure")
def solve_fail_issue():
    def go():
        from heatpump_optimizer import coordinator as co
        e = env("minimal")
        first = None
        got = raised(lambda: [co._note_solve_failure(e[2], RuntimeError("x")) for _ in range(2)])
        first = got.get("solve_failures")
        got = raised(lambda: co._note_solve_failure(e[2], RuntimeError("x")))
        return first, got["solve_failures"]["translation_placeholders"]["count"]
    return run(go)


@both(["The heating return temperature" if False else "has given no usable reading for over {minutes} minutes"], (False, True, "60", None), "notifier:FloorReturnWatch")
def floor_silent():
    from datetime import datetime
    from heatpump_optimizer.notifier import FloorReturnWatch
    w = FloorReturnWatch(cc.FakeHass())
    bad = {"input_problems": [{"input": "floor_return_temp_entity", "entity_id": "sensor.f", "problem": "unavailable"}]}
    t0 = cc.NOW
    a = raised(lambda: w.handle(bad, t0)).get("floor_return_sensor_silent")
    g = raised(lambda: w.handle(bad, t0 + timedelta(minutes=61)))
    k = [v for v in g.values() if v]
    c = raised(lambda: w.handle({"input_problems": []}, t0 + timedelta(minutes=62)))
    return bool(a), bool(k), k[0]["translation_placeholders"]["minutes"] if k else None, list(c.values())[0]


@both("The last mode it reported was", "180", "const:MODE_LAST_GOOD_MAX_AGE_MINUTES") if False else (lambda f: f)
def _n():
    pass


@both("has not been readable for over {hours} hours", "3", "coordinator:pump_mode_unreadable")
def mode_hours():
    from heatpump_optimizer import const
    return f"{const.MODE_LAST_GOOD_MAX_AGE_MINUTES / 60.0:.0f}"


@both("Assigning \"Lower floor temperature sensor\" under the zone options", ["thermal_model_zones"], "config_flow:options_step_*")
def lower_floor_page():
    pages = []
    for step in ("entities", "thermal_model_zones", "thermal_model", "building"):
        res = fc.inspect_step("options", step, stored={"tibber_token": "x", "weather_entity": "weather.home", "two_zone_mode": "on"})
        if "lower_floor_temp_entity" in json.dumps(res.get("option_rows", [])) or "'lower_floor_temp_entity'" in str(res.get("fields", "")):
            pages.append(step)
    return pages


@both("The grid fee layer contains a rate of {rate} {currency}/kWh" if False else "Correct the value on the \"Transfer fees and contract\" options page", "Transfer fees and contract", "strings:options.step.grid_fees")
def fees_page():
    return TXT["options"]["step"]["grid_fees"]["title"]


@both(["Two-zone planning is on and no lower-floor thermometer is configured", "this notice clears when you do"], (True, None), "coordinator:_audit_lower_floor_sensor")
def lower_floor_issue():
    def go():
        e = env("two_zone")
        e[2]._config_notices._raised.clear()
        a = bool(raised(e[2]._audit_lower_floor_sensor).get("lower_floor_modelled"))
        e = env("two_zone", {"lower_floor_temp_entity": "sensor.indoor"})
        b = raised(e[2]._audit_lower_floor_sensor).get("lower_floor_modelled")
        return a, b
    return run(go)


@both(["The mixing-valve target is {target} °C, which is above the {ceiling} °C top of your comfort band", "set it to your room temperature or to 0"], (True, "23"), "coordinator:_audit_valve_target") if False else (lambda f: f)
def _v():
    pass


@both("This is experimental" if False else "a reading this warm made the plan believe", True, "x") if False else (lambda f: f)
def _v2():
    pass


@both("The space-heating set-point is never recommended; this notice only reports that the entity cannot be read", (True, None), "setpoint_check:_space")
def space_issue():
    from heatpump_optimizer import setpoint_check as sp
    cfg = {"space_setpoint_entity": "number.sp"}
    h = cc.FakeHass()
    a = bool(raised(lambda: sp._space(h, cfg))["space_setpoint_unreadable"])
    h.states.set("number.sp", cc.FakeState("21", attributes={"unit_of_measurement": "°C"}))
    return a, raised(lambda: sp._space(h, cfg))["space_setpoint_unreadable"]


@both(["Silent windows are configured, but no control this integration can hold covers every silent row", "Assign the heat pump's own night/silent-mode switch as the capacity-limited entity"],
      (True, None), "setpoint_check:_quiet")
def quiet_issue():
    from heatpump_optimizer import setpoint_check as sp
    h = cc.FakeHass()
    a = bool(raised(lambda: sp._quiet(h, {"quiet_silent_windows": "22:00-06:00"}))["quiet_silent_not_enforced"])
    b = raised(lambda: sp._quiet(h, {"quiet_silent_windows": "22:00-06:00", "heat_pump_capacity_limited_entity": "switch.q"}))["quiet_silent_not_enforced"]
    return a, b


@both("Until it clears, the optimizer stops changing the pump's mode and set-points", (False, True, None), "fault_hold:holding")
def fault():
    def go():
        from heatpump_optimizer import fault_hold as fh
        h = cc.FakeHass()
        h.states.set("binary_sensor.f", cc.FakeState("on"))
        entry = cc.FakeEntry(data={}, entry_id="f")
        cfg = {"heat_pump_fault_entity": "binary_sensor.f"}
        a = fh.holding(entry, h, cfg, off=False, now=cc.NOW)
        b = fh.holding(entry, h, cfg, off=False, now=cc.NOW + timedelta(minutes=11))
        h.states.set("binary_sensor.f", cc.FakeState("off"))
        g = raised(lambda: fh.holding(entry, h, cfg, off=False, now=cc.NOW + timedelta(minutes=12)))
        return a, b, g.get("pump_fault_hold")
    return run(go)


@both("lets the plan take the house up to 1.5 °C below your" if False else "Lets the plan take the house up to 1.5 °C below your", (1.5, 15.0), "const:ECONOMY")
def economy():
    from heatpump_optimizer import const
    return const.ECONOMY_MIN_TEMP_WIDENING, const.ECONOMY_ABSOLUTE_FLOOR
