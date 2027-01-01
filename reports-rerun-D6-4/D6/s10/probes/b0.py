"""Numbers fi.json states, read out of the Finnish text at run time and compared with the production value that decides them."""
import json, re
from probelib import check
from custom_components.heatpump_optimizer import (accuracy, assistant, assistant_flow, boost, const, curve_learning, debugger,
    external_heat, fault_hold, flow_meter, freq_control, frost_hold, legionella, price_tiles, pump_arbiter, pv_forecast, quick_setup, rooms,
    setup_history, slab_seed, sysid, thermal_model, wood_fuel, work)
T = json.load(open("custom_components/heatpump_optimizer/translations/fi.json", encoding="utf-8"))
SHORT = {"O": ["options", "step"], "C": ["config", "step"], "dd": ["data_description"], "§": ["sections"], "D": ["description"]}


def text(path):
    node = T
    for part in path.split("/"):
        for key in SHORT.get(part, [part]):
            node = node["fields"][key] if key not in node and "fields" in node else node[key]
    return node


def num(path, rx, want, fact):
    def fn():
        m = re.search(rx, text(path))
        if not m:
            raise LookupError("pattern not in text")
        return [float(g.replace(",", ".").replace("−", "-")) for g in m.groups()] == [float(w) for w in (want() if isinstance(want(), (list, tuple)) else [want()])]
    check(path, fact, fn, kind="value")


S = "O/entities/§/indoor/dd/"
num("C/temperature/dd/min_temperature", r"\((\d,\d) K, ellei", lambda: const.DEFAULT_NIGHT_MIN_OFFSET, "night drop default")
num("C/temperature/dd/min_temperature", r"vielä (\d,\d) K, ja havaittu avoin ikkuna (\d) K.*alle (\d+) °C", lambda: [const.ECONOMY_MIN_TEMP_WIDENING, const.OPEN_WINDOW_RELAX_C, const.ECONOMY_ABSOLUTE_FLOOR], "economy, open window, floor")
num("O/learning_features/§/weather/dd/open_window_relax_enabled", r"lämpötilaa (\d) °C, ei koskaan alle (\d+) °C", lambda: [const.OPEN_WINDOW_RELAX_C, const.ECONOMY_ABSOLUTE_FLOOR], "relax and floor")
num("O/learning_features/§/weather/dd/outage_recovery_enabled", r"jonottaa (\d+) minuuttia", lambda: const.OUTAGE_DHW_DELAY_MINUTES, "hot water queue")
num("O/learning_features/§/model/dd/capacity_curve_enabled", r"vähintään (\d+) %", lambda: const.CAPACITY_FLOOR_FRACTION * 100, "capacity floor")
num("O/learning_features/§/model/dd/solar_aperture_learning_enabled", r"välillä (\d,\d)–(\d,\d)", lambda: [const.SOLAR_APERTURE_MIN, const.SOLAR_APERTURE_MAX], "aperture bounds")
num("O/learning_features/§/model/dd/internal_gains_learning_enabled", r"0–(\d) kertaa", lambda: const.INTERNAL_GAINS_MAX_FACTOR, "gains upper bound")
num("O/tuning/§/risk/dd/confidence_margins_enabled", r"enintään (\d,\d) °C", lambda: const.CONFIDENCE_MARGIN_CAP_C, "margin cap")
num("O/tuning/§/risk/dd/price_tiles_enabled", r"(\d+) päivältä", lambda: price_tiles.HORIZON_DAYS, "tile horizon")
num("O/entities_pump/dd/fault_hold", r"päällä (\d+) minuuttia", lambda: fault_hold.FAULT_HOLD_AFTER.total_seconds() / 60, "fault hold delay")
num("C/user_sensors/dd/heat_pump_fault_entity", r"(\d+) minuuttia päällä", lambda: fault_hold.FAULT_HOLD_AFTER.total_seconds() / 60, "fault hold delay")
num("C/device_prefill/dd/heat_pump_fault_entity", r"(\d+) minuuttia päällä", lambda: fault_hold.FAULT_HOLD_AFTER.total_seconds() / 60, "fault hold delay")
num("O/heat_curve/dd/heat_curve_persistent_writes_per_day", r"(\d+) \(kuusi", lambda: const.DEFAULT_HEAT_CURVE_PERSISTENT_WRITES_PER_DAY, "default writes a day")
num("O/heat_curve/dd/heat_curve_persistent_min_dwell_minutes", r"(\d+) minuuttia on", lambda: const.DEFAULT_HEAT_CURVE_PERSISTENT_MIN_DWELL_MINUTES, "default dwell")
num("O/heat_curve/dd/heat_curve_persistent_band_k", r"(\d) K on arvio", lambda: const.DEFAULT_HEAT_CURVE_PERSISTENT_BAND_K, "default band")
num(S + "space_setpoint_power_feedback", r"±(\d,\d) K", lambda: pump_arbiter.FEEDBACK_OFFSET_K, "sensor offset bound")
num(S + "space_setpoint_power_feedback", r"sekä (\d) K per kW", lambda: pump_arbiter.FEEDBACK_K_PER_KW, "K per kW")
num(S + "space_setpoint_power_feedback", r"rajattuna (\d,\d) K", lambda: pump_arbiter.FEEDBACK_DOWN_K, "lower bound")
num(S + "space_setpoint_power_feedback", r"käynnistysnostoa (\d) minuutin", lambda: pump_arbiter.FEEDBACK_START_HOLD.total_seconds() / 60, "start lift time")
num(S + "flow_heat_c", r"(\d+) °C sopii", lambda: const.DEFAULT_FLOW_HEAT_C, "ceiling default")
num(S + "flow_heat_c", r"Alle (\d+) °C:ta ei", lambda: const.FLOW_LIMIT_C_MIN, "lowest offered")
num(S + "flow_heat_c", r"raja on (\d+) °C menoveden tavoitteelle ja (\d+) °C", lambda: [pump_arbiter.FLOW_GATE_C, pump_arbiter.FLOW_GATE_C - pump_arbiter.RETURN_SUPPLY_OFFSET_K], "off gates")
num(S + "flow_heat_c", r"enintään (\d+) °C\) joka", lambda: const.FLOW_HEAT_C_MAX, "boost cap")
num(S + "space_setpoint_unit", r"raja siirretään (\d) K", lambda: pump_arbiter.RETURN_SUPPLY_OFFSET_K, "return shift")
num(S + "frost_hold_below_c", r"\+(\d) °C", lambda: const.DEFAULT_FROST_HOLD_BELOW_C, "frost threshold")
num(S + "frost_hold", r"on (\d) K kynnyksen", lambda: frost_hold.CLEAR_K, "frost release")
num("O/solar_pv/dd/pv_forecast_entities", r"Enintään (\d) anturia.*yli (\d+) min", lambda: [pv_forecast.MAX_PV_FORECAST_ENTITIES, const.INPUT_MAX_AGE_MINUTES[const.CONF_PV_FORECAST_ENTITIES]], "sensor cap and age")
num("options/error/too_many_pv_forecast_entities", r"enintään (\d)", lambda: pv_forecast.MAX_PV_FORECAST_ENTITIES, "sensor cap")
num("O/rooms/dd/room_temperature_entities", r"Enintään (\d+)", lambda: rooms.ROOMS_MAX, "room cap")
num("config/error/too_many_rooms", r"enintään (\d+)", lambda: rooms.ROOMS_MAX, "room cap")
num("options/error/too_many_fault_text_entities", r"enintään (\d)", lambda: const.FAULT_TEXT_ENTITIES_MAX, "fault text cap")
num("O/entities_pump/dd/heat_pump_fault_text_entities", r"Enintään (\d) entiteettiä", lambda: const.FAULT_TEXT_ENTITIES_MAX, "fault text cap")
num("config/error/assistant_too_many", r"yli (\d+) kohtaa", lambda: assistant._MAX_SUGGESTIONS, "suggestion cap")
num("O/assistant/dd/assistant_answer", r"enintään (\d+) kohtaa", lambda: assistant._MAX_SUGGESTIONS, "suggestion cap")
num("C/assistant_setup/dd/assistant_answer", r"enintään (\d+) kohtaa", lambda: assistant._MAX_SUGGESTIONS, "suggestion cap")
num("config/error/assistant_ai_task_failed", r"vastausta (\d+) sekunnissa", lambda: assistant_flow.AI_TASK_TIMEOUT_SECONDS, "AI task timeout")
num("issues/solve_shortened/D", r"(\d+) minuutissa", lambda: work.DEADLINE_S / 60, "full solve limit")
num("services/set_boost/duration/D", r"(\d+)–(\d+)", lambda: [boost.BOOST_MIN.total_seconds() / 60, boost.BOOST_MAX.total_seconds() / 60], "boost range")
num("services/set_boost/extend/D", r"(\d+)–(\d+)", lambda: [boost.BOOST_MIN.total_seconds() / 60, boost.BOOST_MAX.total_seconds() / 60], "extend range")
num("services/set_boost/block/D", r"(\d+)–(\d+)", lambda: [boost.BOOST_MIN.total_seconds() / 60, boost.BOOST_MAX.total_seconds() / 60], "block range")
num("C/quick_setup/dd/buffer_tank", r"\((\d+) litraa; toimitettu oletus (\d+) litraa", lambda: [quick_setup.QUICK_SETUP_BUFFER_VOLUME, const.DEFAULT_BUFFER_TANK_VOLUME], "buffer volumes")
num("O/building/§/buffer/dd/buffer_tank_volume", r"vähintään (\d+) litran", lambda: const.BUFFER_STORE_MIN_VOLUME, "store minimum")
num("C/thermal/dd/buffer_tank_volume", r"vähintään (\d+) litran", lambda: const.BUFFER_STORE_MIN_VOLUME, "store minimum")
num("options/error/combi_needs_store", r"vähintään (\d+) l", lambda: const.BUFFER_STORE_MIN_VOLUME, "store minimum")
num("C/quick_setup/dd/wood_tank_top_entity", r"plus (\d) °C", lambda: const.WOOD_TANK_MIN_MARGIN, "usable margin")
num("C/user_sensors/dd/floor_return_temp_entity", r"yli (\d+) K", lambda: slab_seed.SLAB_SEED_MAX_ABOVE_ROOM_K, "return limit")
check("O/learning/dd/system_identification_enabled", "sweep holds five levels", lambda: "viidellä tasolla" in text("O/learning/dd/system_identification_enabled") and len(sysid.SWEEP_FRACTIONS) == 5, kind="value")
check("O/setup_check/D", "history of ten days", lambda: "kymmenen päivän" in text("O/setup_check/D") and setup_history.SPAN.days == 10, kind="value")
check("O/learning/dd/debug_collect_enabled", "seven days", lambda: "seitsemän päivän" in text("O/learning/dd/debug_collect_enabled") and debugger.COLLECT_SPAN.days == 7, kind="value")
num("O/learning/dd/debug_collect_enabled", r"enintään (\d+) minuuttia", lambda: debugger.SELF_TEST_BUDGET.total_seconds() / 60, "self-test budget")
num("O/entities_metering/§/meters/dd/heat_pump_cop_entity", r"välin (\d,\d)–(\d+) ulko", lambda: list(flow_meter.COP_READING_RANGE), "COP reading range")
num("config/error/dhw_min_too_close", r"vähintään (\d) °C", lambda: const.DHW_MIN_TEMP_SETPOINT_MARGIN, "minimum margin")
check("issues/accuracy_drift/D", "three settled days", lambda: "kolmen vakiintuneen päivän" in text("issues/accuracy_drift/D") and accuracy.REFIT_SETTLED_DAYS == 3, kind="value")
num("O/comfort/§/mold/dd/mold_guard_enabled", r"yli (\d+) %", lambda: const.MOLD_SURFACE_RH_LIMIT * 100, "mould humidity")
num("O/comfort/§/mold/dd/thermal_bridge_frsi", r"(\d,\d+) on", lambda: const.DEFAULT_THERMAL_BRIDGE_FRSI, "fRsi default")
num("O/building/§/combi/dd/dhw_combi_legionella_force", r"enintään (\d) l", lambda: const.COMBI_LEGIONELLA_POTABLE_LIMIT_L, "no-cycle volume")
num("C/dhw/dd/dhw_cooling_rate", r"mitattuna (\d+) °C:ssa (\d+) °C", lambda: [const.DHW_COOLING_REFERENCE_TANK_TEMP, const.DHW_COOLING_REFERENCE_AMBIENT_TEMP], "cooling reference")
num("options/error/partload_derate_above_limit", r"enintään (\d,\d+) 1–5", lambda: int(thermal_model.partload_derate_limit(1, 5) * 100) / 100, "1-5 kW limit")
num("options/error/partload_derate_above_limit", r"enintään (\d,\d+) 4–5", lambda: int(thermal_model.partload_derate_limit(4, 5) * 100) / 100, "4-5 kW limit")
check("O/entities_metering/§/compressor/dd/freq_control_mode", "one write per five minutes, three ticks", lambda: "viidessä minuutissa" in text("O/entities_metering/§/compressor/dd/freq_control_mode") and freq_control.FREQ_WRITE_MIN_INTERVAL_S == 300 and freq_control.FREQ_WATCHDOG_TICKS == 3, kind="value")
check("issues/dhw_disinfection_switch_lost/D", "half an hour unreadable", lambda: "puoleen tuntiin" in text("issues/dhw_disinfection_switch_lost/D") and const.DHW_DISINFECTION_LOST_MINUTES == 30, kind="value")
check("issues/pump_write_ignored/D", "sent again every five minutes", lambda: "viiden minuutin välein" in text("issues/pump_write_ignored/D") and pump_arbiter.RETRY_MINUTES == 5, kind="value")
num("O/entities_pump/dd/pump_duty_mode", r"uudelleen (\d) minuutin välein", lambda: pump_arbiter.RETRY_MINUTES, "retry cadence")
num("O/building/§/wood/dd/wood_packing", r"(\d,\d+):llä", lambda: wood_fuel.WOOD_KWH_M3["birch"]["loose"] / wood_fuel.WOOD_KWH_M3["birch"]["packed"], "loose share of packed")
