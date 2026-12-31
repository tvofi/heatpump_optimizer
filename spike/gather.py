"""A coordinator to the evidence tree of page.py. In the product this is `help_page.gather`; the R tree is the new records."""
from datetime import timedelta
import plan_start
from page import Ev
from heatpump_optimizer.plan_step import PLAN_STEP_MINUTES
from heatpump_optimizer import diagnostics, duty_switch, plan_breach, rooms, pump_arbiter, pump_slots, quick_setup, quiet_windows
from homeassistant.util import dt as dt_util


def paths(cfg):
    """Each way to the device: commanded, watched, or absent where it is not set up. Pump control ("duty") is one way of six."""
    out, ents = {}, {}
    def add(name, entity, how="commanded"):
        if entity: out[name], ents[name] = how, entity
    word = {"control": "commanded", "smart_write": "commanded", "observe": "watched", "smart_read": "watched"}
    add("power_switch", cfg.get("heat_pump_switch_entity"))
    add("heat_curve", cfg.get("heat_curve_displace_entity") or cfg.get("ecl110_displace_set_topic") or cfg.get("ecl110_command_topic"))
    duty = word.get(cfg.get("pump_duty_mode", "off"))
    slots = [e for e in pump_slots.entities(cfg).values() if e] if duty else []
    if slots: add("pump_control", slots[0], duty)
    freq = word.get(cfg.get("freq_control_mode", "observe"))
    if cfg.get("compressor_freq_entity"): add("compressor_speed", cfg["compressor_freq_entity"], freq)
    if word.get(cfg.get("mixing_valve_mode")): add("mixing_valve", cfg.get("mixing_valve_write_entity"), word[cfg["mixing_valve_mode"]])
    add("circulation", cfg.get("space_circulation_pump_entity") or cfg.get("vvc_pump_entity"))
    add("disinfection", cfg.get("dhw_disinfection_switch_entity"), word.get(cfg.get("dhw_disinfection_mode", "observe")))
    return out, ents


def low(values): return round(float(min(values[1:])), 2) if values is not None and len(values) > 1 else None


def gather(coord, records, symptom="A", card=None):
    cfg, params = {**coord.entry.data, **coord.entry.options}, coord._ctx._thermal_params
    now, result, health = dt_util.now(), coord._optimization_result, coord._input_health
    ways, ents = paths(cfg)
    def answers(entity):
        if "." not in entity or "/" in entity: return None  # an MQTT topic: nothing to read
        state = coord.hass.states.get(entity)
        return state is not None and state.state not in ("unavailable", "unknown")
    views = {n: v(coord) for n, v in diagnostics._VIEWS if n in ("pump_duty", "early_cutoff", "fault_hold", "frost_hold")}
    # the price of stopping between hot water and heating is zero until this direction is learned (#3849); only pump control learns it
    learned = duty_switch.record_for(coord).learner.directions["dhw_space"].usable if cfg.get("pump_duty_mode", "off") != "off" else None
    def floor_at(when):  # the program's own floor for that hour: lower at night and in a holiday than the one in the settings
        return round(float(coord._opt_config.in_force_at(when).get_temp_bounds(when.hour + when.minute / 60, when)[0]), 2)
    # the plan's step nearest its floor, on the series the breach figure is judged on (what the indoor sensor would read)
    planned = list(result.sensor_trajectory(bool(coord.data.get("two_zone_enabled"))))[1:] if result else []
    pairs = [(round(float(c), 2), floor_at(now + timedelta(minutes=PLAN_STEP_MINUTES * i))) for i, c in enumerate(planned)]
    near = min(pairs, key=lambda p: p[0] - p[1], default=(None, None))
    # the plan's own start, kept with it; and the same question asked of this moment's readings
    start, tank = coord._pipeline.hub.start, plan_start.tank_key(coord._ctx._config, params)
    reads = plan_start.of(health, coord._ctx._config, params, rooms.readings_of(coord))
    facts = {
        "plan_start": start._asdict() if start else None, "tank_read": reads.tank, "tank_set": tank is not None,
        "paths": ways, "answers": {n: answers(e) for n, e in ents.items()}, "switch": bool(cfg.get("heat_pump_switch_entity")),
        "quiet_set": bool(cfg.get("quiet_off_windows") or cfg.get("quiet_silent_windows")), "quiet": quiet_windows.quiet_reason(cfg, now),
        "price_outage": coord._tibber_outage_cycles, "failures": coord._pipeline.hub.failures,
        "dhw_start": pump_arbiter._dhw_start_below_c(coord.arbiter_inputs()), "notice_above_k": plan_breach.NOTICE_ABOVE_K,
"room_floor": floor_at(now), "low_room": near[0], "low_room_floor": near[1], "low_tank": low(getattr(result, "dhw_temp_trajectory", None)),
        # the plan holds the tank to the tap's limit converted for the store; printed beside the tank's lowest point it must be the same scale
        "low_tank_floor": round(params.dhw_store.store_temp_for_tap(params.dhw_idle_min_temp), 2),
        "one_store": params.one_store, "zone_groups": bool(params.zone_groups),
        "unanswered": [q for q in quick_setup.FIELD_QUESTIONS if q not in quick_setup.stored_answers(cfg)],
        "detect": cfg.get("external_heat_detection_enabled", False), "mode_sensor": bool(cfg.get("heat_pump_mode_entity")),
        "mode_live": True if (coord.data.get("heat_pump_signals") or {}).get("mode_source") == "live" else None,
        "switch_price_learned": learned, "away_kind": None, "fault_text": None, "card": card, "program": "13.0.0"}
    readings = {k: {"ok": r.ok, "problem": r.problem, "quiet": r.quiet, "entity": r.entity_id} for k, r in health.readings.items() if r.entity_id} if health else {}
    if records["notices"]:  # the list is Home Assistant's own; its time is that of the first finished reading cycle, so an empty list at a start is no answer
        records = {**records, "notices": {**records["notices"], "at": records["since"] if health is not None else None}}
    return Ev({"D": coord.data, "H": readings, "V": views, "C": facts, "R": records}, symptom)
