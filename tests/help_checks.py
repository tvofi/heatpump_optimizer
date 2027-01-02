#!/usr/bin/env python3
"""The help page (ADR-R13-009): why is the house cold or dear, or the pump still.

The rows are judged over written evidence, and over a real coordinator that solved
one plan. What is held: a Fine rests on something that was read, a value from before
a failure is never shown, every sentence exists in six languages, and nothing that
names a thing in the home reaches a member.

    PYTHONPATH=tests/hastub python3 tests/help_checks.py
"""
from __future__ import annotations

import json
import pathlib
import sys
from datetime import timedelta
from types import SimpleNamespace

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

from harness import FakeEntry, FakeHass, FakeState, Results  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord  # noqa: E402

R = Results("The help page")
_HP_HOUSE = {"price_source": "entity", "price_entity": "sensor.prices", "weather_entity": "weather.home"}
R.section("ADR-R13-009: the help page says why, and never Fine without a reading")

import re as _hp_re
from contextlib import contextmanager as _hp_cm
import asyncio as _hp_asyncio
import copy as _hp_copy

from heatpump_optimizer import help_report as _hp_report, setup_check as _hp_setup
from heatpump_optimizer import config_flow as _hp_flow, help_checks as _hp_checks, help_page as _hp_page, plan_start as _hp_start
from dataclasses import replace as _hp_replace
from heatpump_optimizer import services as _hp_services, viewer as _hp_viewer, zone_groups as _hp_zone, zone_solver as _hp_solver
from homeassistant.util import dt as _hp_dt

_hp_E, _hp_run = _hp_checks.Evidence, _hp_checks.judge_page


@_hp_cm
def _hp_patch(owner, name, value):
    kept = getattr(owner, name)
    setattr(owner, name, value)
    try:
        yield
    finally:
        setattr(owner, name, kept)


def _hp_tree(**edits):
    """An evidence tree with every ``a__b`` edit set: the rows are pure over it."""
    tree = {"D": {}, "H": {}, "V": {}, "C": {}, "R": {}}
    for path, value in edits.items():
        *way, last = path.split("__")
        at = tree
        for step in way:
            at = at.setdefault(step, {})
        at[last] = value
    return tree


def _hp_says(row, symptom="A", **edits):
    parts = _hp_run(_hp_E(_hp_tree(**edits), symptom))[row][1]
    return [(p.result, p.code) for p in parts]


_HP_ON = {"D__mode": "auto", "D__plan_age_minutes": 5.0, "C__paths": {"power_switch": "commanded"}, "C__answers__power_switch": True, "C__commanded": True}
_HP_PLAN = {"D__mode": "auto", "D__optimization_status": "optimal", "D__plan_age_minutes": 5.0}
_HP_KEEPS = {"D__mode": "auto", "C__plan_start": {"house": True, "lower_floor": True, "tank": True},
             "C__notice_above_k": 0.5, "D__dhw_enabled": True}
_HP_DUTY = {"C__paths": {"pump_control": "commanded"}, "V__pump_duty__duty_mode": "control",
            "V__pump_duty__retrying": []}


def _hp_steps(*verdicts):
    return {**_HP_DUTY, "V__pump_duty__ledger__steps": [{"verdict": v} for v in verdicts], "C__dhw_start": 45.0}


_HP_FIRE = {"D__external_heat__source": "inferred"}
_HP_COP = {"D__measured_cop": 3.1, "D__measured_cop_at": "2026-01-15T10:00:00+00:00"}
_HP_BAC = {"D__dhw_enabled": True, "D__dhw_legionella_enabled": True}
_HP_CHECK = {"at": "2026-01-15T10:00:00+00:00", "findings": [], "judged": 3, "unjudged": 2}
_HP_STEP2 = [
    ("other_heat", "A", {}, [("not_in_this_house", "none")]),
    ("other_heat", "A", {"D__external_heat__source": "disabled", "D__external_heat__dhw_rise_c_per_h": 0.0}, [("not_in_this_house", "none")]),
    ("other_heat", "A", {**_HP_FIRE, "D__external_heat_suppressing": True}, [("look_here", "waits")]),
    ("other_heat", "A", {**_HP_FIRE, "D__external_heat__active": True}, [("shown", "ignored")]),
    ("other_heat", "A", {**_HP_FIRE, "D__external_heat__dhw_rise_c_per_h": 0.0}, [("fine", "none_seen")]),
    ("other_heat", "A", {**_HP_FIRE, "H__external_heat_entity__ok": True}, [("fine", "none_seen")]),
    ("other_heat", "A", {**_HP_FIRE, "D__hybrid_source": {"on": True}}, [("cannot_tell", "unread"), ("shown", "second")]),
    ("learned", "A", {"D__insight__model_restart__drift_alarm": True}, [("look_here", "changed")]),
    ("learned", "A", {"D__learners_frozen": True, "D__house_heat_loss_learned": True, "D__house_heat_loss_samples": 9}, [("shown", "paused"), ("shown", "as_learned")]),
    ("learned", "A", {"D__house_heat_loss_samples": 0}, [("shown", "learning")]),
    ("learned", "A", {}, [("cannot_tell", "unread")]),
    ("setup", "A", {"C__unanswered": ["a", "b"]}, [("shown", "assumed"), ("cannot_tell", "not_run")]),
    ("setup", "A", {"R__setup_check": {**_HP_CHECK, "findings": ["power", "order"]}}, [("look_here", "finding"), ("look_here", "finding")]),
    ("setup", "A", {"R__setup_check": {**_HP_CHECK, "judged": 0}}, [("cannot_tell", "too_little")]),
    ("setup", "A", {"R__setup_check": _HP_CHECK}, [("fine", "no_finding")]),
    ("starts", "E", {}, [("cannot_tell", "unread")]),
    ("starts", "E", {"D__insight__compressor_starts": {"month": 4, "wear_price_per_start": 0.0}, "D__optimization_status": "optimal", "D__compressor_starts": 2,
                     "D__dhw_enabled": True, "C__switch_price_learned": False}, [("shown", "month"), ("shown", "planned"), ("shown", "start_free"), ("shown", "switch_free")]),
    ("starts", "E", {"D__insight__compressor_starts": {"month": 4, "wear_price_per_start": 1.5}, "D__optimization_status": "not_run", "D__dhw_enabled": True}, [("shown", "month")]),
    ("electric", "E", {}, [("not_in_this_house", "no_sensor")]),
    ("electric", "E", {"H__heat_pump_backup_heater_entity__ok": True, "D__heat_pump_signals": {"backup_heater": True, "dhw_booster": False}, "H__heat_pump_dhw_booster_entity__ok": True}, [("look_here", "on"), ("shown", "off_now")]),
    ("electric", "E", {"H__heat_pump_backup_heater_entity__ok": False, "D__heat_pump_signals__backup_heater": True}, [("cannot_tell", "silent")]),
    ("valve", "A", {"D__mixing_valve_mode": "none"}, [("not_in_this_house", "none")]),
    ("valve", "A", {"D__mixing_valve_mode": "manual"}, [("cannot_tell", "no_plan")]),
    ("valve", "A", {"D__mixing_valve_mode": "manual", "D__plan_age_minutes": 1.0, "D__valve_target_recommendation": {"target": 23.0, "configured_target": 21.0}}, [("shown", "set")]),
    ("valve", "A", {"D__mixing_valve_mode": "manual", "D__plan_age_minutes": 1.0, "D__valve_target_recommendation": {"target": 23.0, "configured_target": None}}, [("shown", "best")]),
    ("bacteria", "D", {}, [("not_in_this_house", "no_tank")]),
    ("bacteria", "D", {"D__dhw_enabled": True}, [("not_in_this_house", "off")]),
    ("bacteria", "D", {**_HP_BAC, "D__dhw_disinfection_switch__reverted": True}, [("look_here", "switch")]),
    ("bacteria", "D", {**_HP_BAC, "D__dhw_disinfection_switch__write_failed": True}, [("look_here", "switch")]),
    ("bacteria", "D", {**_HP_BAC, "D__dhw_legionella_due_in_hours": -3.0}, [("look_here", "overdue")]),
    ("bacteria", "D", {**_HP_BAC, "D__dhw_legionella_due_in_hours": 0.0}, [("cannot_tell", "unseen")]),
    ("bacteria", "D", {**_HP_BAC, "D__dhw_legionella_due_in_hours": 0.0, "D__dhw_legionella_last_confirmed": "x"}, [("fine", "done")]),
    ("saving", "E", {}, [("cannot_tell", "none")]),
    ("saving", "E", {"D__savings_months": [{"savings_sek": 1.0, "savings_pct": 1.0}, {"savings_sek": None, "savings_pct": None}]}, [("cannot_tell", "not_comparable")]),
    ("saving", "E", {"D__savings_months": [{"savings_sek": -12.5, "savings_pct": -3.0}], "C__currency": "SEK"}, [("shown", "month")]),
    ("efficiency", "E", {"D__cop_observability": "no_electric_meter"}, [("not_in_this_house", "no_meter")]),
    ("efficiency", "E", {}, [("cannot_tell", "unmeasured")]),
    ("efficiency", "E", {**_HP_COP, "D__cop_refusal": "no_heat_reading", "D__cop_health__alarm": True}, [("cannot_tell", "unmeasured")]),
    ("efficiency", "E", {**_HP_COP, "D__cop_health__alarm": True}, [("look_here", "lower")]),
    ("efficiency", "E", {**_HP_COP, "D__cop_health__watched_buckets": 2, "D__cop_refusal": "duty_floor"}, [("shown", "last")]),
    ("efficiency", "E", {**_HP_COP, "D__cop_health__watched_buckets": 0}, [("shown", "last")]),
    ("efficiency", "E", {**_HP_COP, "D__cop_health__watched_buckets": 2}, [("fine", "as_before")]),
]
_hp_link = lambda last, fails=0: {"last": last, "fails": fails, "since": "2026-01-15T10:00:00+00:00" if fails else None, "error": "network" if fails else None}
_HP_STEP3 = [
    ("prices", "E", {}, [("cannot_tell", "no_record")]),
    ("prices", "E", {"R__links__price": _hp_link(None)}, [("cannot_tell", "no_record")]),
    ("prices", "E", {"R__links__price": _hp_link(None, 2)}, [("look_here", "price_failed")]),
    ("prices", "E", {"R__links__price": _hp_link("x", 1), "D__price_known_steps": 40, "C__update_failed": True}, [("look_here", "price_failing")]),
    ("prices", "E", {"R__links__price": _hp_link("x"), "D__price_known_steps": 0}, [("look_here", "none")]),
    ("prices", "E", {"R__links__price": _hp_link("x"), "D__price_known_steps": 40}, [("fine", "known")]),
    ("forecast", "A", {"R__links__weather": _hp_link("x"), "D__weather_forecast_available": 48}, [("fine", "reaches")]),
    ("forecast", "A", {"R__links__weather": _hp_link("x"), "D__weather_forecast_available": 0}, [("cannot_tell", "unproved")]),
    ("forecast", "A", {"R__links__weather": _hp_link("x", 3), "D__solar_source": "open_meteo"}, [("look_here", "weather_failing"), ("cannot_tell", "no_record")]),
    ("forecast", "A", {"R__links": {"weather": _hp_link(None, 3), "sun": _hp_link("x")}, "D__solar_source": "open_meteo"}, [("look_here", "weather_failed"), ("fine", "sun")]),
    ("forecast", "A", {"R__links__sun": _hp_link("x", 3), "D__solar_source": "open_meteo"}, [("cannot_tell", "no_record"), ("look_here", "sun_failing")]),
    ("forecast", "A", {"R__links__sun": _hp_link(None, 3), "D__solar_source": "open_meteo"}, [("cannot_tell", "no_record"), ("look_here", "sun_failed")]),
    ("notices", "K", {}, [("cannot_tell", "no_record")]),
    ("notices", "K", {"R__notices": {"at": "x", "open": {}}}, [("fine", "none")]),
    ("notices", "K", {"R__notices": {"at": "x", "open": {"solve_failures": ("solve_failures", {}), "grid_fee_sign": ("grid_fee_sign", {})}}}, [("look_here", "open")]),
]
_HP_ROOM = {"limit_source": "x", "baseline_source": "measured", "limit_kw": 11.0, "headroom_kw": 3.0, "available": True}
_HP_ACT = {"D__current_action": {"space_reason": "x"}, "D__plan_age_minutes": 5.0}
_HP_PROBLEM = {"entity_id": "sensor.in", "input": "indoor_temp_entity", "problem": "stale", "age_minutes": 90}

#: (row, symptom, edits, the (result, code) of every part)
_HP_CASES = [
    ("run_pump", "A", {"D__mode": "off"}, [("look_here", "off")]),
    ("run_pump", "A", {"D__mode": "auto"}, [("cannot_tell", "settings")]),
    ("run_pump", "A", {"D__mode": "auto", "C__paths": {"circulation": "commanded", "heat_curve": "watched"}}, [("look_here", "plans_only")]),
    ("run_pump", "A", {**_HP_ON, "D__plan_stale": True}, [("look_here", "stale")]),
    ("run_pump", "A", _HP_ON, [("fine", "commands")]),
    ("run_pump", "A", {**_HP_ON, "C__answers__power_switch": False}, [("cannot_tell", "path_silent")]),
    ("run_pump", "A", {**_HP_ON, "C__answers__power_switch": None}, [("shown", "path_unread")]),
    ("plan", "A", {"D__mode": "off"}, [("not_in_this_house", "mode")]),
    ("plan", "A", {"D__mode": "auto"}, [("cannot_tell", "none")]),
    ("plan", "A", {**_HP_PLAN, "D__optimization_status": "not_run"}, [("cannot_tell", "none")]),
    ("plan", "A", {**_HP_PLAN, "D__optimization_status": "failed: x"}, [("look_here", "failed")]),
    ("plan", "A", {**_HP_PLAN, "C__failures": 2}, [("look_here", "failed")]),
    ("plan", "A", {**_HP_PLAN, "D__plan_stale": True}, [("look_here", "stale")]),
    ("plan", "A", {**_HP_PLAN, "D__plan_shortened": True}, [("look_here", "short")]),
    ("plan", "A", _HP_PLAN, [("fine", "made")]),
    ("plan", "A", {**_HP_PLAN, "D__mode": "economy", "D__optimization_status": "user_limit"}, [("shown", "rough")]),
    ("sensors", "A", {}, [("cannot_tell", "unread")]),
    ("sensors", "A", {"D__input_health": "unknown"}, [("cannot_tell", "unread")]),
    ("sensors", "A", {"D__input_health": "ok"}, [("not_in_this_house", "none")]),
    ("sensors", "A", {"D__input_health": "ok", "H": {"a": {"ok": True, "quiet": False}}}, [("fine", "seen")]),
    ("sensors", "A", {"D__input_health": "ok", "H": {"a": {"ok": True}, "b": {"ok": False, "quiet": True}}}, [("shown", "quiet"), ("fine", "seen")]),
    ("sensors", "A", {"D__input_health": "ok", "H": {"b": {"ok": False, "quiet": False, "entity": "sensor.b"}}}, [("cannot_tell", "no_answer")]),
    ("sensors", "A", {"D__input_health": "problem", "D__input_problems": [_HP_PROBLEM],
                      "H": {"indoor_temp_entity": {"ok": False, "quiet": False, "entity": "sensor.in"}, "a": {"ok": True}}}, [("look_here", "problem")]),
    ("why_heat", "A", {}, [("cannot_tell", "no_plan")]),
    ("why_heat", "A", _HP_ACT, [("shown", "heat")]),
    ("why_water", "A", {}, [("not_in_this_house", "no_tank")]),
    ("why_water", "A", {"D__dhw_enabled": True}, [("cannot_tell", "no_plan")]),
    ("why_water", "A", {"D__dhw_enabled": True, **_HP_ACT}, [("shown", "water")]),
    ("obeyed", "A", {"C__paths": {}}, [("not_in_this_house", "plans_only")]),
    ("obeyed", "A", {}, [("cannot_tell", "not_checked")]),
    ("obeyed", "A", {**_HP_DUTY, "V__pump_duty__duty_mode": "off"}, [("cannot_tell", "not_checked")]),
    ("obeyed", "A", {**_HP_DUTY, "V__pump_duty__retrying": ["dhw"]}, [("look_here", "ignored")]),
    ("obeyed", "A", _hp_steps("delivered", "no-rise"), [("shown", "missed")]),
    ("obeyed", "A", _hp_steps("not-startable"), [("shown", "missed")]),
    ("obeyed", "A", _hp_steps("idle-instead"), [("shown", "missed")]),
    ("obeyed", "A", _hp_steps("unmeasured"), [("cannot_tell", "unmeasured")]),
    ("obeyed", "A", _hp_steps("delivered", "delivered"), [("fine", "delivered")]),
    ("pump", "A", {}, [("not_in_this_house", "no_sensor")]),
    ("pump", "A", {"H__heat_pump_online_entity__ok": True, "D__heat_pump_signals__online": True}, [("fine", "online_ok")]),
    ("pump", "A", {"H__heat_pump_online_entity__ok": True, "D__heat_pump_signals__online": False}, [("look_here", "online")]),
    ("pump", "A", {"H__heat_pump_online_entity__ok": False, "D__heat_pump_signals__online": True}, [("cannot_tell", "silent")]),
    ("pump", "A", {"H__heat_pump_fault_entity__ok": True}, [("cannot_tell", "silent")]),
    ("pump", "A", {"H__heat_pump_fault_entity__ok": True, "D__heat_pump_signals__fault": True}, [("look_here", "fault")]),
    ("pump", "A", {"H__heat_pump_fault_entity__ok": True, "D__heat_pump_signals__fault": False}, [("fine", "fault_ok")]),
    ("pump", "A", {"C__mode_sensor": True}, [("cannot_tell", "mode_silent")]),
    ("pump", "A", {"C__mode_sensor": True, "D__heat_pump_signals": {"mode_source": "live", "cooling": True}}, [("look_here", "cooling")]),
    ("pump", "A", {"C__mode_sensor": True, "D__heat_pump_signals": {"mode_source": "live", "space_blocked": True}}, [("look_here", "space_blocked")]),
    ("pump", "D", {"C__mode_sensor": True, "D__heat_pump_signals": {"mode_source": "live", "dhw_blocked": True}}, [("look_here", "dhw_blocked")]),
    ("pump", "F", {"C__mode_sensor": True, "D__heat_pump_signals": {"mode_source": "live", "dhw_blocked": True}}, [("look_here", "dhw_blocked")]),
    ("pump", "A", {"C__mode_sensor": True, "C__mode_live": True, "D__heat_pump_signals": {"mode_source": "live", "dhw_blocked": True}}, [("shown", "dhw_blocked")]),
    ("holds", "A", {}, [("not_in_this_house", "none_set")]),
    ("holds", "B", {"C__switch": True, "V__frost_hold": {"enabled": True, "holding": True, "reading_c": -9.0}}, [("look_here", "frost")]),
    ("holds", "A", {"C__switch": True, "V__frost_hold": {"enabled": True, "holding": True, "reading_c": None}}, [("shown", "frost_no_reading")]),
    ("holds", "A", {"C__switch": True, "V__frost_hold": {"enabled": True, "holding": False, "reading_c": None}}, [("cannot_tell", "frost_unread")]),
    ("holds", "A", {"C__switch": True, "V__frost_hold": {"enabled": True, "holding": False, "reading_c": 5.0}}, [("fine", "frost_off")]),
    ("holds", "A", {"C__switch": True, "V__frost_hold": {"enabled": False}}, [("not_in_this_house", "none_set")]),
    ("holds", "A", {"V__fault_hold__holding": True, "V__early_cutoff__cut_this_cycle": True}, [("look_here", "fault"), ("look_here", "warm_enough")]),
    ("holds", "A", {"C__quiet_set": True, "C__quiet": "silent"}, [("look_here", "quiet")]),
    ("holds", "A", {"C__quiet_set": True}, [("shown", "quiet_not_now")]),
    ("holds", "A", {"D__peak_guard_suppressing": True, "D__power_headroom": _HP_ROOM}, [("look_here", "limit")]),
    ("holds", "A", {"D__power_headroom": _HP_ROOM}, [("shown", "free")]),
    ("holds", "A", {"D__power_headroom": {**_HP_ROOM, "limit_source": "x, no peak reference yet"}}, [("shown", "no_peak_yet")]),
    ("holds", "A", {"D__power_headroom": {**_HP_ROOM, "baseline_source": "planned load"}}, [("cannot_tell", "no_meter")]),
    ("holds", "A", {"D__peak_tariff_enabled": True, "D__billed_peak_kw": 4.0}, [("shown", "peak")]),
    ("your_choice", "A", {}, [("cannot_tell", "no_plan")]),
    ("your_choice", "A", _HP_ACT, [("fine", "no_away"), ("fine", "no_own_plan"), ("fine", "none_asked"), ("fine", "no_test")]),
    ("your_choice", "J", _HP_ACT, [("shown", "no_away"), ("shown", "no_own_plan"), ("shown", "none_asked"), ("shown", "no_test")]),
    ("your_choice", "A", {"D__current_action": {"boost_dhw": True}, "D__away_active": True, "D__manual_plan": {"expires_at": "t"},
                          "D__system_identification__phase": "step"},
     [("look_here", "away"), ("look_here", "own_plan"), ("look_here", "asked"), ("look_here", "test")]),
    ("your_choice", "A", {"D__current_action": {"space_reason": "block"}, "D__plan_age_minutes": 1.0},
     [("fine", "no_away"), ("fine", "no_own_plan"), ("look_here", "asked"), ("fine", "no_test")]),
    ("rooms", "A", {}, [("cannot_tell", "no_sensor")]),
    ("rooms", "A", {"H__indoor_temp_entity__ok": False}, [("cannot_tell", "silent")]),
    ("rooms", "A", {"D__reading_ok__upper_floor_temperature": True, "D__upper_floor_temperature": 16.0, "C__room_floor": 18.0}, [("look_here", "below")]),
    ("rooms", "A", {"D__reading_ok__upper_floor_temperature": True, "D__upper_floor_temperature": 21.0, "C__room_floor": 18.0}, [("shown", "now")]),
    ("rooms", "A", {"D__rooms__average": 16.0, "C__room_floor": 18.0}, [("look_here", "average_low")]),
    ("rooms", "A", {"D__rooms": {"average": 20.0, "per_room": {"a": {"temperature": 20.0, "target": 21.0}}}}, [("shown", "average_only"), ("shown", "room")]),
    ("rooms", "A", {"D__two_zone_enabled": True, "D__reading_ok__upper_floor_temperature": True, "D__upper_floor_temperature": 21.0,
                    "D__reading_ok__lower_floor_temperature": True, "D__lower_floor_temperature": 20.0}, [("shown", "now"), ("shown", "now")]),
    ("hot_water", "D", {}, [("not_in_this_house", "no_tank")]),
    ("hot_water", "D", {"D__dhw_enabled": True}, [("cannot_tell", "no_sensor")]),
    ("hot_water", "D", {"D__dhw_enabled": True, "C__tank_set": True}, [("cannot_tell", "silent")]),
    ("hot_water", "D", {"D__dhw_enabled": True, "C__tank_read": True, "D__dhw_temperature": 50.0}, [("shown", "now_plain")]),
    ("hot_water", "D", {**{"D__dhw_enabled": True, "C__tank_read": True, "D__dhw_temperature": 50.0}, "D__dhw_mixed__shower_minutes": 12.0}, [("shown", "now")]),
    ("hot_water", "D", {"D__dhw_enabled": True, "C__tank_read": True, "D__mode": "auto", "D__dhw_temperature": 40.0,
                        "D__predictive_info__dhw_required_temperature_now": 48.0, "D__two_zone_enabled": True, "C__one_store": True,
                        "C__dhw_start": 45.0, "D__dhw_draw_stats": {"a": {"p90_kwh": 2.0}, "b": {"p90_kwh": None}}},
     [("look_here", "below"), ("look_here", "known_weakness"), ("shown", "start"), ("shown", "use")]),
    ("plan_cold", "C", {"D__mode": "auto"}, [("cannot_tell", "no_plan")]),
    ("plan_cold", "C", {**_HP_KEEPS, "D__mode": "off"}, [("cannot_tell", "no_plan")]),
    ("plan_cold", "C", _HP_KEEPS, [("shown", "no_limit")]),
    ("plan_cold", "C", {**_HP_KEEPS, "D__predictive_info__power_cap_breach_c": 0.0}, [("fine", "kept")]),
    ("plan_cold", "C", {**_HP_KEEPS, "D__predictive_info__power_cap_breach_c": 0.4, "D__predictive_info__power_cap_breach_causes": ["fuse"]}, [("shown", "breach")]),
    ("plan_cold", "C", {**_HP_KEEPS, "D__predictive_info__power_cap_breach_c": 0.6, "D__predictive_info__power_cap_breach_causes": ["fuse"]}, [("look_here", "breach")]),
    ("plan_cold", "A", {**_HP_KEEPS, "C__one_store": True}, [("shown", "no_limit"), ("shown", "combi_cooler")]),
    ("plan_cold", "C", {**_HP_KEEPS, "C__plan_start__house": False}, [("cannot_tell", "calculated")]),
    ("plan_cold", "C", {**_HP_KEEPS, "C__plan_start__house": False, "D__predictive_info__power_cap_breach_c": 2.0, "D__predictive_info__power_cap_breach_causes": ["fuse"]}, [("cannot_tell", "breach_calculated")]),
    ("plan_cold", "C", {**_HP_KEEPS, "D__two_zone_enabled": True, "C__plan_start__lower_floor": False,
                        "D__predictive_info__power_cap_breach_c": 0.0}, [("cannot_tell", "calculated")]),
    ("plan_cold", "C", {**_HP_KEEPS, "C__zone_groups": True, "D__predictive_info__power_cap_breach_c": 0.0}, [("cannot_tell", "groups")]),
    ("plan_cold", "C", {**_HP_KEEPS, "C__zone_groups": True, "C__plan_start__house": False,
                        "D__predictive_info__power_cap_breach_c": 2.0, "D__predictive_info__power_cap_breach_causes": ["fuse"]}, [("look_here", "breach")]),
    ("plan_dhw", "D", {}, [("not_in_this_house", "no_tank")]),
    ("sensors", "A", {"D__input_health": "ok", "C__health_read": False}, [("cannot_tell", "unread")]),
    ("hot_water", "D", {"D__dhw_enabled": True, "C__health_read": False, "C__tank_set": True}, [("cannot_tell", "unread")]),
    ("pump", "A", {"C__mode_sensor": True, "C__mode_live": True, "D__heat_pump_signals": {"mode_source": "live"}}, [("fine", "mode_ok")]),
    ("rooms", "A", {"D__rooms__average": 20.0, "H__indoor_temp_entity": {"ok": False}}, [("shown", "average")]),
    ("run_pump", "A", {**_HP_ON, "C__update_failed": True}, [("look_here", "update_failed")]),
    ("run_pump", "A", {"D__mode": "auto", "C__paths": {}}, [("look_here", "plans_only_bare")]),
    ("plan", "A", {**_HP_PLAN, "C__update_failed": True}, [("look_here", "update_failed")]),
    ("sensors", "A", {"D__input_health": "ok", "D__input_problems": [{"entity_id": "s", "input": "indoor_temp_entity", "problem": "unavailable", "age_minutes": None}]}, [("look_here", "problem_now")]),
    ("sensors", "A", {"D__input_health": "ok", "D__rooms__dropped": {"sensor.a": "unavailable"}}, [("look_here", "room_dead")]),
    ("rooms", "A", {"D__rooms": {"average": 20.0, "per_room": {"b": {"temperature": 20.0, "target": None}}, "dropped": {"a": "unavailable"}}}, [("shown", "average_only"), ("shown", "room_bare"), ("look_here", "room_dead")]),
    ("rooms", "A", {"D__upper_floor_temperature": 16.0, "D__reading_ok__upper_floor_temperature": True, "C__zone_groups": True}, [("shown", "zone_now"), ("cannot_tell", "groups_floor")]),
    ("rooms", "C", {"D__rooms__per_room": {"a": {"temperature": 16.0, "target": 21.0}}, "C__zone_groups": True, "C__room_floors": {"a": 16.5},
                    "C__groups": [{"n": 1, "sensor": "b", "c": 16.0, "lo": 16.0}, {"n": 2, "sensor": "c", "c": 15.9, "lo": 16.0}, {"n": 3, "sensor": "d", "c": None, "lo": 16.0}]},
     [("cannot_tell", "no_sensor"), ("look_here", "room_below"), ("shown", "group_now"), ("look_here", "group_below"), ("cannot_tell", "group_silent")]),
    ("sensors", "C", {"D__input_health": "ok", "C__groups": [{"n": 1, "sensor": "b", "c": None, "lo": 16.0}]}, [("cannot_tell", "group_silent")]),
    ("obeyed", "A", {"V__pump_duty": {"duty_mode": "control", "retrying": [], "ledger": {"steps": [{"verdict": "no-rise"}]}}, "C__paths": {"pump_control": "commanded"}}, [("shown", "missed_nostart")]),
    ("obeyed", "A", {"V__pump_duty": {"duty_mode": "control", "retrying": [], "ledger": {"steps": [{"verdict": "unmeasured"}]}}, "C__paths": {"pump_control": "commanded"}, "C__power_sensor": True}, [("cannot_tell", "unmeasured_wait")]),
    ("obeyed", "A", {"V__pump_duty": {"duty_mode": "control", "retrying": [], "ledger": {"steps": [{"verdict": "delivered"}, {"verdict": "unmeasured"}]}}, "C__paths": {"pump_control": "commanded"}}, [("shown", "delivered_part")]),
    ("plan_cold", "C", {**_HP_KEEPS, "D__predictive_info__power_cap_breach_c": 0.6, "D__predictive_info__power_cap_breach_causes": []}, [("look_here", "breach_unknown")]),
    ("plan_cold", "C", {**_HP_KEEPS, "C__plan_start__house": False, "D__predictive_info__power_cap_breach_c": 2.0, "D__predictive_info__power_cap_breach_causes": []}, [("cannot_tell", "breach_calculated_unknown")]),
    ("plan_cold", "C", {**_HP_KEEPS, "C__low_room": 19.0, "C__low_room_floor": 20.0}, [("look_here", "under")]),
    ("plan_cold", "C", {**_HP_KEEPS, "D__two_zone_enabled": True, "D__predictive_info__power_cap_breach_c": 0.0, "C__low_lower": 16.0, "C__low_lower_floor": 19.0}, [("look_here", "lower_under")]),
    ("plan_cold", "C", {**_HP_KEEPS, "D__two_zone_enabled": True, "D__predictive_info__power_cap_breach_c": 0.0}, [("shown", "kept_upper")]),
    ("plan_dhw", "D", {**_HP_KEEPS, "D__predictive_info__dhw_floor_breach_c": 2.0, "D__predictive_info__dhw_floor_breach_causes": []}, [("look_here", "breach_unknown")]),
    ("plan_dhw", "D", {**_HP_KEEPS, "C__plan_start__tank": False, "D__predictive_info__dhw_floor_breach_c": 2.0, "D__predictive_info__dhw_floor_breach_causes": []}, [("cannot_tell", "breach_calculated_unknown")]),
    ("plan_dhw", "D", {**_HP_KEEPS, "C__low_tank": 30.0, "C__low_tank_floor": 40.0}, [("look_here", "under")]),
    ("plan_dhw", "D", {"D__dhw_enabled": True, "D__mode": "auto"}, [("cannot_tell", "no_plan")]),
    ("plan_dhw", "D", _HP_KEEPS, [("shown", "no_limit")]),
    ("plan_dhw", "D", {**_HP_KEEPS, "D__predictive_info__dhw_floor_breach_c": 2.0, "D__predictive_info__dhw_floor_breach_causes": ["fuse"]}, [("look_here", "breach")]),
    *_HP_STEP2,
    *_HP_STEP3,
    ("refused", "J", {}, [("cannot_tell", "unread")]),
    ("refused", "J", {"R__refused": []}, [("shown", "none")]),
    ("refused", "J", {"R__refused": [{"key": "a", "given": {}, "action": "set_mode", "at": "x"}] * 5, "C__update_failed": True}, [("look_here", "refused")] * 3),
    ("plan_dhw", "D", {**_HP_KEEPS, "C__plan_start__tank": False, "D__predictive_info__dhw_floor_breach_c": 2.0, "D__predictive_info__dhw_floor_breach_causes": ["fuse"]}, [("cannot_tell", "breach_calculated")]),
    ("plan_dhw", "D", {**_HP_KEEPS, "D__predictive_info__dhw_floor_breach_c": 0.0}, [("fine", "kept")]),
    ("plan_dhw", "D", {**_HP_KEEPS, "C__plan_start__tank": False, "D__predictive_info__dhw_floor_breach_c": 0.0}, [("cannot_tell", "calculated")]),
]
_HP_WRONG = [(row, symptom, edits, got) for row, symptom, edits, want in _HP_CASES
             if (got := _hp_says(row, symptom, **_hp_copy.deepcopy(edits))) != want]
R.check(f"the {len(_HP_CASES)} evidence trees get the result and code written for each", not _HP_WRONG, f"{_HP_WRONG[:3]}")


def _hp_without(tree, path):
    tree = _hp_copy.deepcopy(tree)
    *way, last = path.lstrip("!+").split(".")
    at = tree
    for step in way:
        at = at[step]
    at[last] = None
    return tree


_HP_KEPT_PARTS = []
for _hp_row, _hp_symptom, _hp_edits, _hp_want in _HP_CASES:
    _hp_t = _hp_tree(**_hp_copy.deepcopy(_hp_edits))
    for _hp_p in _hp_run(_hp_E(_hp_t, _hp_symptom))[_hp_row][1]:
        for _hp_key in _hp_p.proof:
            _hp_after = _hp_run(_hp_E(_hp_without(_hp_t, _hp_key), _hp_symptom))[_hp_row][1]
            if any(q.code == _hp_p.code and q.result == "fine" and q.proof == _hp_p.proof for q in _hp_after):
                _HP_KEPT_PARTS.append((_hp_row, _hp_p.code, _hp_key))
R.check("each Fine part loses Fine when any one of its proofs is taken away", not _HP_KEPT_PARTS, f"{_HP_KEPT_PARTS[:5]}")

# the proof check itself: a part that names a proof the tree has not is demoted, whatever the row said
_hp_rows, _hp_checks.PAGE_ROWS = _hp_checks.PAGE_ROWS, (
    ("lies", "A", lambda ev: _hp_checks.one("fine", "made", ("D.nothing",))),
    ("raises", "A", lambda ev: ev.nothing),
    ("counts", "A", lambda ev: _hp_checks.one("fine", "x", ("+D.n",))),
    ("flags", "A", lambda ev: _hp_checks.one("fine", "x", ("!D.b",))),
    ("mixed", "A", lambda ev: [_hp_checks.part("shown", "s"), _hp_checks.part("look_here", "l"), _hp_checks.part("cannot_tell", "c", v=1.23456)]),
)
try:
    _hp_got = _hp_run(_hp_E({"D": {"n": 0, "b": 1}}))
finally:
    _hp_checks.PAGE_ROWS = _hp_rows
R.check("an unproved Fine and a row that raises are Cannot tell alone; a count of zero and a truthy flag prove nothing; the worst part names the row",
        [(r, _hp_got[r][0], _hp_got[r][1][0].code) for r in _hp_got] == [
            ("lies", "cannot_tell", "unproved"), ("raises", "cannot_tell", "check_failed"), ("counts", "cannot_tell", "unproved"),
            ("flags", "cannot_tell", "unproved"), ("mixed", "look_here", "s")] and _hp_got["mixed"][1][2].values == {"v": 1.23},
        f"{_hp_got}")

# --- the texts: every code a row can write has one in every language, and no text is unused
_HP_PKG = pathlib.Path(__file__).resolve().parent.parent / "custom_components" / "heatpump_optimizer"
_HP_ROWIDS = [r for r, _s, _j in _hp_checks.PAGE_ROWS]
_HP_CODES = {(row, code) for row, _sym, _edits, want in _HP_CASES for _res, code in want}
_HP_TEXTS = {lang: json.loads((_HP_PKG / name).read_text(encoding="utf-8"))["selector"]["help_check"]["options"]
             for lang, name in [("source", "strings.json")] + [(n, f"translations/{n}.json") for n in ("en", "sv", "da", "nb", "de", "fi")]}
_HP_ANY = {"unproved", "check_failed", "old"}  # these say the same whatever the row
_HP_WANTED = ({f"{r}_{c}" for r, c in _HP_CODES if c not in _HP_ANY} | {f"name_{r}" for r in _HP_ROWIDS} | {f"result_{r}" for r in _hp_checks.ORDER}
              | {f"symptom_{s.lower()}" for s in _hp_checks.SYMPTOMS} | _HP_ANY | {"not_loaded", "copy_report", "run_pump_commands"}
              | {f"word_{w}" for w in _hp_page.WORDS})
_HP_GAPS = {lang: sorted(_HP_WANTED - set(t)) for lang, t in _HP_TEXTS.items() if _HP_WANTED - set(t)}
_HP_EXTRA = sorted(set(_HP_TEXTS["source"]) - _HP_WANTED)
_HP_FIELDS = {lang: [k for k in t if sorted(_hp_re.findall(r"\{(\w+)\}", t[k])) != sorted(_hp_re.findall(r"\{(\w+)\}", _HP_TEXTS["source"][k]))]
              for lang, t in _HP_TEXTS.items()}
R.check("every part, row, result and symptom has a text in all six languages, none is left over, and each translation names the same values",
        not _HP_GAPS and not _HP_EXTRA and not any(_HP_FIELDS.values()), f"gaps={_HP_GAPS} extra={_HP_EXTRA} fields={_HP_FIELDS}")


# --- a real coordinator: what the plan started from, who sees what, the action and the options page
def _hp_house(tank="50.0", silent=(), **extra):
    states = {"sensor.in": FakeState("21.0"), "sensor.out": FakeState("1.0"), "sensor.tank": FakeState(tank),
              "sensor.prices": FakeState("0.5")}
    for entity in silent:
        states[entity] = FakeState("unavailable")
    hass = FakeHass(states)
    coord = Coord(hass, FakeEntry(data={**_HP_HOUSE, "indoor_temp_entity": "sensor.in", "outdoor_temp_entity": "sensor.out",
                                        "dhw_enabled": True, "dhw_temp_entity": "sensor.tank", **extra}))
    coord._snapshots_loaded = True

    async def _cycle():
        await coord._update_current_state()
        now = _hp_dt.now().replace(minute=0, second=0, microsecond=0)
        coord._prices = [{"total": 0.5 + (h % 12) / 24, "starts_at": (now + timedelta(hours=h)).isoformat(), "level": "NORMAL"} for h in range(48)]
        coord._weather_forecast = [{"datetime": (now + timedelta(hours=h)).isoformat(), "temperature": -5.0, "wind_speed": 3.0,
                                    "precipitation": 0.0, "humidity": 85.0} for h in range(48)]
        coord._solar_radiation_forecast = [0.0] * 48
        await coord.async_run_optimization()
        coord.data = coord._build_data_dict()

    _hp_asyncio.run(_cycle())
    return coord


def _hp_page_of(coord, symptom="D"):
    return {row: [(p.result, p.code) for p in parts] for row, (_r, parts) in _hp_run(_hp_page.gather(_hp_page.source_of(coord), symptom)).items()}


_hp_live, _hp_dead = _hp_house(), _hp_house(silent=("sensor.tank", "sensor.in"))
R.check("a plan keeps what was read when it was made: both sensors for a live house, neither where they were silent",
        tuple(_hp_live.plan_hub.start)[:3] == (True, False, True) and tuple(_hp_dead.plan_hub.start)[:3] == (False, False, False),
        f"{_hp_live.plan_hub.start} {_hp_dead.plan_hub.start}")
_hp_hub = _hp_live.plan_hub
R.check("the kept record says the lowest and wanted temperature of every step of its plan, and a house with no mixing valve publishes none",
        len(_hp_hub.start.asked.steps()) == len(_hp_hub.result.power_schedule) > 0 and _hp_live._mixing_valve_view() == {}, f"{len(_hp_hub.start.asked.steps())}")
_hp_dead.hass.states.set("sensor.tank", FakeState("50.0"))
_hp_asyncio.run(_hp_dead._update_current_state())
_hp_dead.data = _hp_dead._build_data_dict()
R.check("a sensor that answers again does not make the old plan's start a reading: plan_dhw stays Cannot tell",
        _hp_page_of(_hp_dead)["plan_dhw"][0][0] == "cannot_tell" and _hp_page_of(_hp_dead)["hot_water"][0][1] in ("now", "below"),
        f"{_hp_page_of(_hp_dead)['plan_dhw']} {_hp_page_of(_hp_dead)['hot_water']}")
_hp_fresh = Coord(FakeHass({}), FakeEntry(data=dict(_HP_HOUSE)))
_hp_fresh.data = _hp_fresh._build_data_dict()
_hp_fresh_page = _hp_page_of(_hp_fresh, "A")
R.check("a coordinator that has read nothing shows no Fine, and no row failed",
        list(_hp_fresh_page) == _HP_ROWIDS and not any(res == "fine" or code in ("unproved", "check_failed")
                                                       for parts in _hp_fresh_page.values() for res, code in parts),
        f"{_hp_fresh_page}")
_HP_LIVE_PAGE = _hp_page_of(_hp_live)
R.check("null: with the sensors live the plan rows are not calculated and no row fails",
        not any(code in ("unproved", "check_failed", "calculated") for parts in _HP_LIVE_PAGE.values() for _r, code in parts),
        f"{_HP_LIVE_PAGE}")
_hp_key = lambda one, dhw, buffer: _hp_start.tank_key(
    SimpleNamespace(dhw_temp_entity=dhw, buffer_tank_temp_entity=buffer),
    SimpleNamespace(one_store=one, combi_read_lower_probe=True))
R.check("the tank's sensor is the one the store reads: a combi's single sensor in the buffer's place counts, and none is None",
        [_hp_key(True, None, "sensor.b"), _hp_key(True, "sensor.d", "sensor.b"), _hp_key(False, None, "sensor.b"), _hp_key(False, "sensor.d", None)]
        == ["buffer_tank_temp_entity", "dhw_temp_entity", None, "dhw_temp_entity"],
        f"{_hp_key(True, None, 'sensor.b')}")
_HP_MODES = _hp_page.paths(_hp_page.EntryConfig.from_mapping(
    {"heat_pump_switch_entity": "switch.a", "heat_curve_displace_entity": "number.c",
     "pump_duty_mode": "observe", "heat_pump_mode_entity": "select.m", "compressor_freq_entity": "number.f",
     "freq_control_mode": "control", "mixing_valve_write_entity": "number.v",
     "space_circulation_pump_entity": "switch.s", "dhw_disinfection_switch_entity": "switch.d"}), "smart_write")
R.check("each way to the device is listed as commanded or watched with its target; one not set up is absent",
        _HP_MODES[0] == {"power_switch": "commanded", "heat_curve": "commanded", "pump_control": "watched", "compressor_speed": "commanded",
                         "mixing_valve": "commanded", "circulation": "commanded", "disinfection": "watched"}
        and _HP_MODES[1]["pump_control"] == "select.m" and _hp_page.paths(_hp_page.EntryConfig.from_mapping({}), "none") == ({}, {}), f"{_HP_MODES}")
R.check("an MQTT topic has no state to read; an entity answers only with a value",
        [_hp_page._has_state(_hp_live.hass, t) for t in ("home/pump/set", "sensor.in", "sensor.none")] == [None, True, False]
        and _hp_page._has_state(_hp_dead.hass, "sensor.in") is False, "")
R.check("only an administrator is one; no user reads as a member",
        [_hp_viewer.is_admin(u) for u in (None, SimpleNamespace(is_admin=False), SimpleNamespace(is_admin=True))] == [False, False, True], "")
_hp_admin = _hp_asyncio.run(_hp_page.troubleshoot(_hp_page.source_of(_hp_dead), "d", "en", True))
_hp_member = _hp_asyncio.run(_hp_page.troubleshoot(_hp_page.source_of(_hp_dead), "d", "en", False))
R.check("the answer lists every row with a result and text; only the administrator gets where, and an unknown symptom reads as A",
        [row["id"] for row in _hp_admin["rows"]] == _HP_ROWIDS and all(row["text"] and row["result"] in _hp_checks.ORDER for row in _hp_member["rows"])
        and all("where" in row for row in _hp_admin["rows"]) and not any("where" in row for row in _hp_member["rows"])
        and "sensor." in json.dumps(_hp_admin) and "sensor." not in json.dumps(_hp_member)
        and _hp_asyncio.run(_hp_page.troubleshoot(_hp_page.source_of(_hp_live), "zz", "en", False))["symptom"] == "a",
        f"{json.dumps(_hp_member)[:600]}")
_hp_say = _hp_page._Words({"why_heat_heat": "{reason}", "sensors_problem": "{role}: {problem}", "unproved": "U", "holds_asked": "{what}",
                           "x_y": "{missing}"}, {"indoor_temp_entity": "Indoor"}, {"cheap_price": "Cheap"})
R.check("a text names a plan reason and a setting in words, joins a list, dashes a missing value and survives an unknown name",
        [_hp_say.say("why_heat", _hp_checks.part("shown", "heat", reason="cheap_price"), False),
         _hp_say.say("sensors", _hp_checks.part("look_here", "problem", where="sensor.in", role="indoor_temp_entity", problem=None), True),
         _hp_say.say("any", _hp_checks.part("cannot_tell", "unproved"), False),
         _hp_say.say("holds", _hp_checks.part("look_here", "asked", what=["a", "b"]), False),
         _hp_say.say("x", _hp_checks.part("shown", "y"), False),
         _hp_say.label("other")] == ["Cheap", "Indoor: - (sensor.in)", "U", "a, b", "{missing}", "other"], "")
_hp_entry = _hp_live.entry
_hp_entry.runtime_data = _hp_live
with _hp_patch(_hp_services, "_manual_targets", lambda hass, entry_id: [(_hp_entry.entry_id, _hp_live)]):
    _hp_call = _hp_asyncio.run(_hp_services.handle_troubleshoot(
        _hp_live.hass, SimpleNamespace(data={"symptom": "d"}, context=SimpleNamespace(user_id=None))))
R.check("the troubleshoot action answers per entry, as a member where no user is named",
        _hp_call["help"][_hp_entry.entry_id]["symptom"] == "d" and "where" not in _hp_call["help"][_hp_entry.entry_id]["rows"][0], f"{_hp_call}"[:300])
_hp_options = _hp_flow.HeatPumpOptimizerOptionsFlow(_hp_entry)
_hp_options.hass = _hp_live.hass
_hp_shown = _hp_asyncio.run(_hp_options.async_step_help_page())
_hp_off = _hp_flow.HeatPumpOptimizerOptionsFlow(FakeEntry(data=dict(_HP_HOUSE)))
_hp_off.hass = _hp_live.hass
R.check("an entry that is not running shows the page saying so",
        _hp_asyncio.run(_hp_off.async_step_help_page())["description_placeholders"] == {"page": "not_loaded"}, "")
R.check("the options menu's help page shows the whole page as text",
        _hp_shown.get("step_id") == "help_page" and _hp_shown["description_placeholders"]["page"].count("**") == 2 * len(_HP_ROWIDS),
        f"{_hp_shown}"[:300])


# --- the review findings of step 1: each case is a house the page got wrong
def _hpr(rows, symptom="A", **tree):
    ev = _hp_checks.Evidence({"D": {}, "H": {}, "V": {}, "C": {}, "R": {}, **tree}, symptom)
    return {row: [(p.result, p.code) for p in _hp_checks.judge_page(ev)[row][1]] for row in rows}


def _hpr_codes(row, symptom="A", **tree):
    return [code for _r, code in _hpr((row,), symptom, **tree)[row]]


R.check("A2 a stale plan is an alarm only in a mode that solves: Comfort commands the pump without one",
        _hpr_codes("run_pump", D={"mode": "comfort", "plan_stale": True}, C={"paths": {"power_switch": "commanded"}, "answers": {"power_switch": True}, "commanded": True}) == ["commands"]
        and _hpr_codes("run_pump", D={"mode": "auto", "plan_stale": True}, C={"paths": {"power_switch": "commanded"}}) == ["stale"], "")
R.check("B1 while the last update fails the rows that read the payload say so, and no row is Fine",
        _hpr_codes("run_pump", D={"mode": "auto", "plan_age_minutes": 45.0}, C={"update_failed": True, "paths": {"power_switch": "commanded"}, "answers": {"power_switch": True}}) == ["update_failed"]
        and _hpr_codes("plan", D={"mode": "auto", "plan_age_minutes": 45.0, "optimization_status": "optimal"}, C={"update_failed": True}) == ["update_failed"]
        and "fine" not in [r for r, _c in _hpr(("pump",), D={"heat_pump_signals": {"online": True}}, H={"heat_pump_online_entity": {"ok": True}}, C={"update_failed": True})["pump"]], "")
R.check("B7 just after a restart, before the first plan, the pump's row is not Fine",
        "fine" not in [r for r, _c in _hpr(("run_pump",), D={"mode": "auto"}, C={"paths": {"power_switch": "commanded"}, "answers": {"power_switch": True}})["run_pump"]], "")
_hpr_plans_only = _hpr_codes("run_pump", D={"mode": "auto"}, C={"paths": {}})
R.check("A15 a house that only plans gets a sentence with nothing missing, and a dead sensor no dash for its age",
        _hpr_plans_only == ["plans_only_bare"]
        and _hpr_codes("sensors", D={"input_health": "ok", "input_problems": [{"entity_id": "s", "input": "indoor_temp_entity", "problem": "unavailable", "age_minutes": None}]}) == ["problem_now"]
        and _hpr_codes("obeyed", V={"pump_duty": {"duty_mode": "control", "retrying": [], "ledger": {"steps": [{"verdict": "no-rise"}]}}}, C={"paths": {"pump_control": "commanded"}}) == ["missed_nostart"], f"{_hpr_plans_only}")
_hpr_led = lambda *v: {"pump_duty": {"duty_mode": "control", "retrying": [], "ledger": {"steps": [{"verdict": x} for x in v]}}}
R.check("A note: two delivered steps among unmeasured ones are not Fine, and a set-up power sensor is not advised",
        _hpr(("obeyed",), V=_hpr_led("delivered", "unmeasured"), C={"paths": {"pump_control": "commanded"}})["obeyed"] == [("shown", "delivered_part")]
        and _hpr_codes("obeyed", V=_hpr_led("unmeasured"), C={"paths": {"pump_control": "commanded"}, "power_sensor": True}) == ["unmeasured_wait"], "")
R.check("A7 a blocked mode the symptom does not ask about is still named, never 'its mode allows it'",
        _hpr_codes("pump", "A", D={"heat_pump_signals": {"mode_source": "live", "dhw_blocked": True}}, C={"mode_sensor": True}) == ["dhw_blocked"]
        and _hpr_codes("pump", "A", D={"heat_pump_signals": {"mode_source": "live"}}, C={"mode_sensor": True, "mode_live": True}) == ["mode_ok"], "")
R.check("B9 a meter on the heat pump alone does not say how much of the fuse is free",
        _hpr_codes("holds", D={"power_headroom": {"available": True, "limit_source": "fuse", "baseline_source": "heat pump meter only (baseline load invisible)", "limit_kw": 13.8, "headroom_kw": 11.8}}) == ["no_meter"], "")
_hpr_plan = lambda gap, causes, **more: _hpr_codes("plan_cold", D={"mode": "auto", "predictive_info": {"power_cap_breach_c": gap, "power_cap_breach_causes": causes}, **more},
                                                  C={"plan_start": {"house": True, "lower_floor": False, "tank": True}, "notice_above_k": 0.1, "low_room": 20.0, "low_room_floor": 20.0})
R.check("A5 B3 a shortfall with no known cause names none, and no sentence has a hole",
        _hpr_plan(1.13, []) == ["breach_unknown"] and _hpr_plan(1.13, ["pump_mode"]) == ["breach"], f"{_hpr_plan(1.13, [])}")
R.check("A11 A note: with no shortfall figure a plan under its lowest is said to be under it",
        _hpr_plan(None, [], ) == ["no_limit"]
        and _hpr_codes("plan_cold", D={"mode": "auto", "predictive_info": {}}, C={"plan_start": {"house": True, "lower_floor": False, "tank": True}, "low_room": 19.18, "low_room_floor": 20.0}) == ["under"], "")
_hpr_two = lambda low: _hpr_codes("plan_cold", D={"mode": "auto", "two_zone_enabled": True, "predictive_info": {"power_cap_breach_c": 0.0}},
                                  C={"plan_start": {"house": True, "lower_floor": True, "tank": True}, "low_lower": low, "low_lower_floor": 19.5})
R.check("B2 with two floors the figure judges the upper one: a cold lower floor is never Fine",
        _hpr_two(16.7) == ["lower_under"] and _hpr_two(None) == ["kept_upper"] and _hpr_two(20.0) == ["kept"], f"{_hpr_two(16.7)}")
_hpr_rooms = lambda **c: _hpr_codes("rooms", D={"rooms": {"average": 20.0, "per_room": {}, "dropped": {}}}, H={}, C={"room_floor": 19.0, **c})
R.check("A12 with no house sensor set up the average does not claim one fell silent", _hpr_rooms() == ["average_only"], f"{_hpr_rooms()}")
_hpr_dead = _hpr(("rooms", "sensors"), D={"input_health": "ok", "rooms": {"average": 20.0, "per_room": {"sensor.b": {"temperature": 20.0, "target": None}}, "dropped": {"sensor.a": "unavailable"}}},
                 C={"room_order": ["sensor.a", "sensor.b"]})
R.check("A13 A15 a dead room thermometer is named in both rows, the rest keep their numbers, and a plain sensor wants nothing",
        ("look_here", "room_dead") in _hpr_dead["rooms"] and ("shown", "room_bare") in _hpr_dead["rooms"] and ("look_here", "room_dead") in _hpr_dead["sensors"]
        and [p.values["n"] for p in _hp_checks.judge_page(_hp_checks.Evidence({"D": {"rooms": {"per_room": {"sensor.b": {"temperature": 20.0, "target": None}}, "dropped": {"sensor.a": "x"}}}, "C": {"room_order": ["sensor.a", "sensor.b"]}}))["rooms"][1] if p.code in ("room_bare", "room_dead")] == [2, 1], f"{_hpr_dead}")
R.check("B5 with zone groups one lowest temperature is not judged against every sensor",
        _hpr_codes("rooms", D={"upper_floor_temperature": 16.0, "reading_ok": {"upper_floor_temperature": True}}, C={"zone_groups": True, "room_floor": 19.0}) == ["zone_now", "groups_floor"], "")
_hpr_water = lambda celsius, mode="auto", need=45.0: _hpr_codes("hot_water", "D", D={"dhw_enabled": True, "mode": mode, "dhw_temperature": celsius, "predictive_info": {"dhw_required_temperature_now": need}, "dhw_mixed": {"shower_minutes": 16.7}}, C={"tank_read": True})
R.check("A14 B4 a lukewarm tank promises no minutes of shower, and a mode with no plan states no need",
        _hpr_water(30.0, need=None) == ["now_plain"] and _hpr_water(48.0) == ["now"] and _hpr_water(44.0, "comfort") == ["now"] and _hpr_water(44.0) == ["below"], "")

R.check("B5 each zone group is judged against its own lowest: the house sensor by the group it stands for, a listed room by its group, a group's own thermometer by itself",
        _hpr("rooms sensors".split(), D={"input_health": "ok", "upper_floor_temperature": 16.0, "reading_ok": {"upper_floor_temperature": True},
                               "rooms": {"average": 19.0, "per_room": {"sensor.bath": {"temperature": 20.0, "target": None}, "sensor.hall": {"temperature": 20.0, "target": None}}}},
             H={"indoor_temp_entity": {"ok": True, "quiet": False, "entity": "sensor.in"}},
             C={"zone_groups": True, "room_floor": 19.0, "house_group_floor": 12.0, "room_floors": {"sensor.bath": 22.0, "sensor.hall": 19.0},
                "groups": [{"n": 2, "sensor": "sensor.attic", "c": 15.0, "lo": 17.0}, {"n": 3, "sensor": "sensor.barn", "c": None, "lo": 5.0}, {"n": 4, "sensor": "sensor.shed", "c": 9.0, "lo": 5.0}]})
        == {"rooms": [("shown", "zone_now"), ("look_here", "room_below"), ("shown", "room_bare"), ("look_here", "group_below"), ("cannot_tell", "group_silent"), ("shown", "group_now")],
            "sensors": [("cannot_tell", "group_silent"), ("fine", "seen")]}
        and _hpr_codes("rooms", D={"upper_floor_temperature": 11.0, "reading_ok": {"upper_floor_temperature": True}}, C={"zone_groups": True, "house_group_floor": 12.0}) == ["below"], "")
_hpr_old_d = {"mode": "auto", "current_action": {"space_reason": "x", "dhw_reason": "y"}, "dhw_enabled": True, "dhw_temperature": 50.0, "input_health": "ok",
              "upper_floor_temperature": 21.0, "reading_ok": {"upper_floor_temperature": True}, "plan_age_minutes": 5.0, "system_identification": {"phase": "idle"},
              "power_headroom": {"available": True, "limit_source": "fuse", "baseline_source": "measured", "limit_kw": 13.8, "headroom_kw": 11.8}, "predictive_info": {"power_cap_breach_c": 0.9}}
_hpr_old = {failed: _hpr(_HP_ROWIDS, D=_hpr_old_d, V={"fault_hold": {"holding": True}}, H={"indoor_temp_entity": {"ok": True, "quiet": False, "entity": "s"}},
                         C={"update_failed": failed, "tank_read": True, "plan_start": {"house": True, "tank": True}, "notice_above_k": 0.5}) for failed in (True, False)}
R.check("while updates fail no row shows an old value: one sentence says so once per row, and what is known now (a fault hold) stays",
        all(_hpr_old[True][row] == [("cannot_tell", "old")] for row in ("sensors", "why_heat", "why_water", "your_choice", "rooms", "hot_water", "plan_cold", "plan_dhw"))
        and _hpr_old[True]["holds"] == [("look_here", "fault"), ("cannot_tell", "old")]
        and not any(code == "old" for parts in _hpr_old[False].values() for _r, code in parts)
        and _hpr(("hot_water",), C={"update_failed": True})["hot_water"] == [("not_in_this_house", "no_tank")]
        and _hpr(("sensors",), D={"input_health": "ok", "input_problems": [{"entity_id": "s", "input": "indoor_temp_entity", "problem": "unavailable", "age_minutes": None}]}, C={"update_failed": True})["sensors"]
        == [("cannot_tell", "old")]
        and _hpr(("sensors",), H={"indoor_temp_entity": {"ok": False, "quiet": False, "problem": "unavailable", "entity": "s"}}, C={"update_failed": True, "health_live": True})["sensors"]
        == [("look_here", "problem_now"), ("cannot_tell", "old")], f"{_hpr_old[True]}")
_HP_UNSAID = {("your_choice", "away"), ("your_choice", "no_away"), ("holds", "quiet"), ("holds", "quiet_not_now")}  # they say when the home is quiet or empty
_HP_LISTED = {(row, code) for row, codes in _hp_report.REPORT.items() for code in codes}
R.check("the report's list and the rows name the same parts: each is printed by name or left out by name, and none of the two lists is longer",
        _HP_LISTED | _HP_UNSAID == _HP_CODES - {(row, code) for row, code in _HP_CODES if code in _HP_ANY} | {("run_pump", "commands")}
        and not _HP_LISTED & _HP_UNSAID, f"{sorted((_HP_LISTED | _HP_UNSAID) ^ _HP_CODES)}")
_hpr_planted = _hp_run(_hp_E({"D": {"mode": "auto", "input_health": "ok", "current_action": {"space_reason": "away", "dhw_reason": "my secret"}, "dhw_enabled": True, "away_active": True,
                                   "dhw_next_window_in_hours": 7.25, "manual_plan": {"expires_at": "2026-01-16T07:00"}, "plan_age_minutes": 5.0, "optimization_status": "optimal",
                                   "upper_floor_temperature": 17.5, "reading_ok": {"upper_floor_temperature": True},
                                   "input_problems": [{"entity_id": "sensor.annas_room", "input": "indoor_temp_entity", "problem": "Annas words", "age_minutes": 3.0}],
                                   "heat_pump_signals": {"fault": True}}, "H": {"heat_pump_fault_entity": {"ok": True}},
                             "C": {"fault_text": "E7 at Anna", "quiet_set": True, "quiet": "quiet_off"}}))
_hpr_text = _hp_report.report_text(_hpr_planted, {"indoor_temp_entity", "away", "house"}, "13.0.0")
R.check("the report prints numbers and the program's own words alone: a planted name, fault text, hour, window or away state never leaves",
        not any(word in _hpr_text for word in ("anna", "Anna", "secret", "E7", "07:00", "7.25", "your_choice.away", "holds.quiet", "reason=away"))
        and "why_heat.heat reason=other" in _hpr_text and "sensors.problem role=indoor_temp_entity problem=other age=3" in _hpr_text
        and "rooms.now zone=house c=17.5" in _hpr_text and "pump.fault" in _hpr_text and _hpr_text.startswith("Heat pump optimizer 13.0.0"), _hpr_text[:900])
_hp_dt.freeze(_hp_dt.utcnow())  # the report holds the plan's age: both answers are asked at one moment
try:
    _hpr_twice = (_hp_asyncio.run(_hp_page.troubleshoot(_hp_page.source_of(_hp_live), "a", "en", True))["report"],
                  _hp_asyncio.run(_hp_options.async_step_help_page())["description_placeholders"]["page"])
finally:
    _hp_dt.freeze(None)
R.check("only the administrator's answer holds the report, and the options page shows it to copy",
        "report" in _hp_admin and "report" not in _hp_member and "sensor." not in _hp_admin["report"]
        and "```\n" + _hpr_twice[0] in _hpr_twice[1], f"{_hp_admin.get('report')}"[:500])
_hpr_v = lambda rule, state: _hp_setup.Verdict(rule, ("x",), state)
_hpr_owner = FakeEntry(data={})
_hpr_before = _hp_setup.checked(_hpr_owner)
_hp_setup.note(_hpr_owner, [_hpr_v("same_sensor", "fits"), _hpr_v("order", "fits"), _hpr_v("power", "question"), _hpr_v("power", "question"), _hpr_v("building", "unchecked")], _hp_dt.now())
_hpr_rec = _hp_setup.checked(_hpr_owner)
_hpr_srcs = _hp_page.source_of(_hp_live)._replace(entry=_hpr_owner)
R.check("a set-up check is kept with what it asked once per rule; a rule that reads entries alone is no comparison, and the page reads the record",
        _hpr_before is None and (_hpr_rec.findings, _hpr_rec.judged, _hpr_rec.unjudged) == (("power",), 3, 1)
        and _hp_page.gather(_hpr_srcs).tree["R"]["setup_check"]["findings"] == ("power",) and _hp_page.gather(_hp_page.source_of(_hp_live)).tree["R"]["setup_check"] is None, f"{_hpr_rec}")
from heatpump_optimizer import issues as _hp_issues, link_log as _hp_link_log, open_meteo as _hp_meteo, price_model as _hp_price
_hpr_lo = FakeEntry(data={})
_hpr_l0 = _hp_link_log.links(_hpr_lo)
_hp_link_log.failed(_hpr_lo, "price", "no_token")
_hpr_l1 = _hp_link_log.links(_hpr_lo)["price"]
_hp_link_log.failed(_hpr_lo, "price", "network")
_hpr_l2 = _hp_link_log.links(_hpr_lo)["price"]
_hp_link_log.answered(_hpr_lo, "price")
_hpr_l3 = _hp_link_log.links(_hpr_lo)["price"]
_hp_link_log.failed(_hpr_lo, "price", "network")
_hpr_l4 = _hp_link_log.links(_hpr_lo)["price"]
_hp_link_log.adopt(_hpr_lo, "sun", "t", 0)
_hpr_l5 = _hp_link_log.links(_hpr_lo)["sun"]
_hp_link_log.adopt(_hpr_lo, "sun", "t", 2)
_hpr_l6 = _hp_link_log.links(_hpr_lo)["sun"]
R.check("a source's record keeps its last answer, counts failures in a row from the first one, and an answer clears them",
        _hpr_l0 == {} and (_hpr_l1.last, _hpr_l1.fails, _hpr_l1.error) == (None, 1, "no_token") and (_hpr_l2.fails, _hpr_l2.since, _hpr_l2.error) == (2, _hpr_l1.since, "network")
        and _hpr_l3.last and _hpr_l3[1:] == (0, None, None) and (_hpr_l4.last, _hpr_l4.fails) == (_hpr_l3.last, 1)
        and _hpr_l5 == ("t", 0, None, None) and (_hpr_l6.last, _hpr_l6.fails, _hpr_l6.error) == ("t", 2, "network") and _hpr_l6.since, f"{_hpr_l2} {_hpr_l3} {_hpr_l6}")
_hpr_h3 = _hp_house()
_hpr_h3._prices = [{"total": 1.0, "starts_at": (_hp_dt.now() + timedelta(hours=h - 1)).isoformat(), "level": "NORMAL"} for h in range(30)]
_hpr_h3._tibber_fetch_recovered()
_hpr_h3._weather_fetch_recovered()
_hpr_ok3 = {k: (v.last is not None, v.fails) for k, v in _hp_link_log.links(_hpr_h3.entry).items()}
_hpr_h3._tibber_fetch_failed(_hp_price.PriceFailure("secret url", _hp_price.NETWORK))
_hpr_h3._weather_fetch_failed("secret entity")
_hpr_3 = _hp_asyncio.run(_hp_page.troubleshoot(_hp_page.source_of(_hpr_h3), "e", "en", True))
R.check("a real house's price and weather fetches keep that record, and no error text reaches the page or the report",
        _hpr_ok3 == {"price": (True, 0), "weather": (True, 0)} and "prices.price_failing n=1 error=network" in _hpr_3["report"] and "forecast.weather_failing n=1" in _hpr_3["report"]
        and "secret" not in json.dumps(_hpr_3), f"{_hpr_ok3} {_hpr_3['report']}"[:900])
_hpr_sun = _hp_meteo.OpenMeteoSolar(_hpr_h3.hass, 60.0, 18.0)
_hpr_sun0 = _hpr_sun.standing
_hpr_sun._last_success, _hpr_sun._failures = _hp_dt.utcnow(), 3
R.check("the solar source says when it last answered and how often it failed since", _hpr_sun0 == (None, 0) and _hpr_sun.standing == (_hpr_sun._last_success.isoformat(), 3), "")
_hpr_nh = _hpr_h3.hass
_hpr_nid, _hpr_ne = _hpr_h3.entry.entry_id, FakeEntry(data={})
_hpr_ne.entry_id = "other-entry"
_hpr_nh.config_entries.async_entries = lambda domain=None: [_hpr_h3.entry, _hpr_ne]
_hpr_nh.issues = []
_hp_issues.create_issue(_hpr_nh, "heatpump_optimizer", "grid_fee_sign", _hpr_nid, translation_key="grid_fee_sign")
_hp_issues.create_issue(_hpr_nh, "heatpump_optimizer", "grid_fee_magnitude", "other-entry", translation_key="grid_fee_magnitude")
_hp_issues.create_issue(_hpr_nh, "heatpump_optimizer", "setup_check_x_other-entry", translation_key="x")
_hp_issues.create_issue(_hpr_nh, "heatpump_optimizer", "no_key")
_hp_issues.create_issue(_hpr_nh, "another_domain", "theirs", translation_key="y")
_hp_issues.create_issue(_hpr_nh, "heatpump_optimizer", "ignored", translation_key="z")
_hpr_nh.issues_ignored = {("heatpump_optimizer", "ignored")}
R.check("the open notices are this house's: not another entry's, another integration's or one the user ignored",
        _hp_issues.up_now(_hpr_nh, _hpr_nid) == {"grid_fee_sign": ("grid_fee_sign", {}), "no_key": ("no_key", {})}
        and [p.values["notice"] for p in _hp_run(_hp_page.gather(_hp_page.source_of(_hpr_h3)))["notices"][1]] == ["grid_fee_sign", "no_key"], f"{_hp_issues.up_now(_hpr_nh, _hpr_nid)}")
R.check("a notice is named by its own title with its values, and one without a title by its key",
        [_hp_page._Words({"notices_open": "{notice}!"}, {}, {}, {}, {"late": "{minutes} min late"}).say("notices", _hp_checks.part("look_here", "open", notice=k, given={"minutes": "9"}), False) for k in ("late", "odd")]
        == ["9 min late!", "odd!"], "")
from heatpump_optimizer import refusals as _hp_refusals
from homeassistant.exceptions import ServiceValidationError as _HpSVE
import functools as _hp_functools


async def _hpr_handler(hass, call):
    if call.data.get("bad"):
        raise _HpSVE("no", translation_domain="d", translation_key=call.data["bad"], translation_placeholders={"entry_id": "sensor.secret"})
    return "done"


_hpr_rh = _hpr_h3.hass
_hpr_kept = _hp_refusals.kept(_hpr_handler, _hpr_rh)
_hpr_told = []
for _hpr_data in ({}, {"bad": "k1"}, {"bad": "k2", "entry_id": "someone-else"}, {"bad": "config_entry_not_found", "entry_id": _hpr_nid}):
    try:
        _hpr_told.append(_hp_asyncio.run(_hpr_kept(SimpleNamespace(service="set_mode", data=_hpr_data))))
    except _HpSVE as _hpr_err:
        _hpr_told.append(_hpr_err.translation_key)
_hpr_of = _hp_refusals.of(_hpr_rh, _hpr_nid)
R.check("a refused action still refuses its caller, and is kept for the home it was for; a done one is not",
        _hpr_told == ["done", "k1", "k2", "config_entry_not_found"] and [r.key for r in _hpr_of] == ["k1", "config_entry_not_found"]
        and isinstance(_hpr_kept, _hp_functools.partial) and _hpr_kept.func is _hpr_handler, f"{_hpr_told} {_hpr_of}")
for _hpr_n in range(40):
    try:
        _hp_asyncio.run(_hpr_kept(SimpleNamespace(service="set_mode", data={"bad": "k"})))
    except _HpSVE:
        pass
R.check("the record is bounded", len(_hp_refusals.of(_hpr_rh, _hpr_nid)) == _hp_refusals.KEPT == 32, "")
_hpr_rsay = _hp_page._Words({"refused_refused": "{action}"}, {}, {}, actions={"set_mode": "Set mode"}, refusals={"k": "no {entry_id}"})
_hpr_rpart = _hp_checks.part("look_here", "refused", where=("k", {"entry_id": "sensor.x"}), action="set_mode", at="x")
R.check("a refusal is named to everyone by its action, and its own message, which may hold an id, to an administrator alone",
        (_hpr_rsay.say("refused", _hpr_rpart, False), _hpr_rsay.say("refused", _hpr_rpart, True)) == ("Set mode", "Set mode (no sensor.x)")
        and _hpr_rsay.where(_hpr_rpart._replace(where=(None, {}))) == "-", "")
R.check("the shipped languages are the six with a translation file",
        sorted(_hp_page.SHIPPED_LANGUAGES) == sorted(p.stem for p in (_HP_PKG / "translations").glob("*.json")), "")
R.check("C4 the page calls the pump's windows by the names their fields have, in every language",
        all((f := json.loads((_HP_PKG / f"translations/{lang}.json").read_text(encoding="utf-8"))["services"]["set_thermal_parameters"]["fields"])
            and t["word_quiet_off"] == f["quiet_off_windows"]["name"] and t["word_quiet_silent"] == f["quiet_silent_windows"]["name"]
            and all(f[k]["name"] in t["holds_quiet_not_now"] for k in ("quiet_off_windows", "quiet_silent_windows"))
            for lang, t in _HP_TEXTS.items() if lang != "source"), "")
_hpr_z = _hp_house()
_hpr_zinp = _hpr_z.arbiter_inputs()
_hpr_bath = _hp_zone.ZoneGroupSpec("bath", "Bath", ("sensor.bath",), comfort_min_c=22.0, sensor_entity="sensor.attic")
_hpr_cellar = _hp_zone.ZoneGroupSpec("cellar", "Cellar", comfort_min_c=12.0)
_hpr_zsrc = _hp_page.source_of(_hpr_z)._replace(inputs=_hp_replace(
    _hpr_zinp, params=_hp_replace(_hpr_zinp.params, zone_groups=(_hpr_cellar, _hpr_bath)),
    opt_config=_hp_replace(_hpr_zinp.opt_config, zones=_hp_solver.zone_comforts((_hpr_cellar, _hpr_bath)))))
_hpr_znow = _hp_dt.now()
_hpr_zd = round(_hpr_zinp.opt_config.min_temp - _hpr_zinp.opt_config.get_temp_bounds(_hpr_znow.hour + _hpr_znow.minute / 60, _hpr_znow)[0], 2)  # the night's allowed drop, by day 0
_hpr_zc = _hp_page.gather(_hpr_zsrc).tree["C"]
R.check("a real house with two groups: each group's own lowest in force reaches the page, and its thermometer is read",
        (_hpr_zc["house_group_floor"], _hpr_zc["room_floors"], _hpr_zc["groups"]) == (12.0 - _hpr_zd, {"sensor.bath": 22.0 - _hpr_zd}, [{"n": 2, "sensor": "sensor.attic", "c": None, "lo": 22.0 - _hpr_zd}])
        and _hp_page.gather(_hp_page.source_of(_hpr_z)).tree["C"]["groups"] == [], f"{_hpr_zc['house_group_floor']} {_hpr_zc['room_floors']} {_hpr_zc['groups']}")
_hpr_edge = lambda row, code, symptom="A", **tree: _hpr_codes(row, symptom, **tree)[0] == code
_hpr_up = lambda c, **more: {"upper_floor_temperature": c, "reading_ok": {"upper_floor_temperature": True}, **more}
_hpr_tk = lambda c, minutes=9.0: {"dhw_enabled": True, "mode": "auto", "dhw_temperature": c, "predictive_info": {"dhw_required_temperature_now": 45.0}, "dhw_mixed": {"shower_minutes": minutes}}
R.check("a value exactly at its limit is not under it: a room, the rooms' average, a grouped room, the tank, the shower's 40 C, the notice's gap",
        _hpr_edge("rooms", "now", D=_hpr_up(19.0), C={"room_floor": 19.0}) and _hpr_edge("rooms", "average_only", D={"rooms": {"average": 19.0}}, C={"room_floor": 19.0})
        and _hpr_codes("rooms", D={"rooms": {"per_room": {"a": {"temperature": 19.0, "target": None}}}}, C={"zone_groups": True, "room_floors": {"a": 19.0}}) == ["no_sensor", "room_bare"]
        and _hpr_codes("hot_water", "D", D={**_hpr_tk(45.0), "two_zone_enabled": True}, C={"tank_read": True, "one_store": True}) == ["now"]
        and _hpr_edge("hot_water", "now", D={**_hpr_tk(40.0), "mode": "off"}, C={"tank_read": True}) and _hpr_edge("hot_water", "now_plain", D={**_hpr_tk(39.9), "mode": "off"}, C={"tank_read": True})
        and _hpr(("plan_cold",), D={"mode": "auto", "predictive_info": {"power_cap_breach_c": 0.5}}, C={"plan_start": {"house": True}, "notice_above_k": 0.5})["plan_cold"][0][0] == "shown", "")
_hpr_under = lambda low: _hpr_codes("plan_cold", D={"mode": "auto", "predictive_info": {}}, C={"plan_start": {"house": True}, "low_room": low, "low_room_floor": 0.0})[0]
R.check("a plan is under its lowest from more than 0.05 K, on the lower floor too",
        (_hpr_under(-0.05), _hpr_under(-0.06)) == ("no_limit", "under")
        and [_hpr_codes("plan_cold", D={"mode": "auto", "two_zone_enabled": True, "predictive_info": {"power_cap_breach_c": 0.0}}, C={"plan_start": {"house": True, "lower_floor": True}, "low_lower": low, "low_lower_floor": 0.0})
             for low in (-0.05, -0.06)] == [["kept"], ["lower_under"]], f"{_hpr_under(-0.05)} {_hpr_under(-0.06)}")
R.check("a billed peak is shown only under a peak tariff, and a lower floor only in a house of two",
        _hpr_codes("holds", D={"billed_peak_kw": 4.0}) == ["none_set"] and _hpr_codes("holds", D={"peak_tariff_enabled": True}) == ["none_set"]
        and _hpr_codes("rooms", D={**_hpr_up(20.0), "reading_ok": {"upper_floor_temperature": True, "lower_floor_temperature": True}, "lower_floor_temperature": 20.0}) == ["now"]
        and _hpr_codes("rooms", D=_hpr_up(20.0, two_zone_enabled=True)) == ["now"], "")
_hpr_t0 = _hp_dt.utcnow()
_hpr_own = SimpleNamespace(get_temp_bounds=lambda hour, when: (15.0, 25.0), get_comfort_temp=lambda hour, when: 21.0)
_hpr_band = SimpleNamespace(in_force_at=lambda when: _hpr_own)
_hpr_steps = ((_hpr_t0, 18.0, 20.0), (_hpr_t0 + timedelta(minutes=15), 19.0, 22.0))
_hpr_low = lambda at, steps=_hpr_steps, **data: (lambda r: (r["room_floor"], r["room_wanted"]))(_hp_page._lowest_point(_hpr_band, data, None, steps, at))
R.check("the lowest and wanted temperature are the covering step's, from its first instant up to the next one's; with none, the settings', or what the payload says is in force",
        [_hpr_low(_hpr_t0), _hpr_low(_hpr_t0 + timedelta(minutes=15)), _hpr_low(_hpr_t0 - timedelta(minutes=1)), _hpr_low(_hpr_t0 + timedelta(hours=2), configured_min_temperature=17.0, min_temperature=16.0)]
        == [(18.0, 20.0), (19.0, 22.0), (15.0, 21.0), (16.0, 21.0)] and _hpr_low(_hpr_t0, _hpr_steps[:1]) == (18.0, 20.0) and _hpr_low(_hpr_t0 + timedelta(minutes=15), _hpr_steps[:1]) == (15.0, 21.0), "")
_hpr_fh = FakeHass({"sensor.a": FakeState("E7"), "sensor.b": FakeState("unknown"), "sensor.c": FakeState(""), "select.m": FakeState("heat"), "number.s": FakeState("unavailable")})
R.check("the pump's fault text is what its sensors say, and nothing where none does",
        _hp_page._fault_text(_hpr_fh, ("sensor.a", "sensor.b", "sensor.c", "sensor.none")) == "E7" and _hp_page._fault_text(_hpr_fh, ("sensor.b",)) is None, "")
_hpr_ans = _hp_page._ways_answer(_hpr_fh, {"heat_pump_mode_entity": "select.m", "space_setpoint_entity": "number.s", "pump_duty_mode": "control"}, {"pump_control": "select.m", "power_switch": "sensor.a"})
R.check("pump control answers only when every setting of it does, and names the one that does not",
        _hpr_ans == ({"pump_control": False, "power_switch": True}, ["number.s"]), f"{_hpr_ans}")
_hpr_age = lambda ago, limit: (lambda d: (round(d["plan_age_minutes"]), d.get("plan_stale")))(_hp_page.gather(_hp_page.source_of(_hp_live)._replace(
    data={**_hp_live.data, "plan_stale": None, "plan_age_minutes": 0.0, "last_optimization": _hp_dt.now() - timedelta(minutes=ago)}, stale_limit_min=limit)).tree["D"])
R.check("the plan's age and staleness are measured when asked: stale past the limit and not at it, without a limit not judged, and a time ahead has no age",
        [_hpr_age(45, 60.0), _hpr_age(61, 60.0), _hpr_age(-10, 60.0), _hpr_age(45, None)] == [(45, False), (61, True), (0, None), (45, None)], f"{_hpr_age(45, 60.0)} {_hpr_age(61, 60.0)}")
_hp_dt.freeze(_hpr_t0)
try:
    _hpr_exact = [_hpr_age(60, 60.0), _hpr_age(60.5, 60.0)]
finally:
    _hp_dt.freeze(None)
R.check("a plan exactly as old as it may be is not stale", [s for _a, s in _hpr_exact] == [False, True], f"{_hpr_exact}")
_hpr_bare = _hpr_zsrc._replace(inputs=_hp_replace(_hpr_zsrc.inputs, params=_hp_replace(_hpr_zinp.params, zone_groups=(_hpr_cellar, _hp_replace(_hpr_bath, sensor_entity=None)))))
R.check("a group with no thermometer of its own, beyond the first, is listed as none", _hp_page.gather(_hpr_bare).tree["C"]["groups"] == [], "")
_hpr_src = _hp_page.source_of(_hp_live)
_hpr_wd = lambda data: _hp_page.gather(_hpr_src._replace(data=data)).tree["D"].get("comfort_temp_day", "absent")
R.check("the wanted temperature is the one in force, where the payload has one at all",
        _hpr_wd({**_hp_live.data, "comfort_temp_day": 99.0}) == _hp_page.gather(_hpr_src).tree["C"]["room_wanted"] and _hpr_wd({k: v for k, v in _hp_live.data.items() if k != "comfort_temp_day"}) == "absent", "")
R.check("a plan of one point has no lowest tank temperature", _hp_page.gather(_hpr_src._replace(result=SimpleNamespace(dhw_temp_trajectory=[50.0], sensor_trajectory=lambda two: [20.0], zone_trajectories=lambda two: None))).tree["C"]["low_tank"] is None, "")
_hpr_w = _hp_page._Words({"word_lower": "the lower floor"}, {}, {})
R.check("a program code is said in words, and a time in the home's own clock",
        _hpr_w.word("zone", "lower") == "the lower floor" and _hpr_w.word("zone", "lowers") == "lowers"
        and _hpr_w.word("until", "2026-01-15T10:00:00+00:00") == _hp_dt.as_local(_hp_dt.parse_datetime("2026-01-15T10:00:00+00:00")).strftime("%Y-%m-%d %H:%M") and _hpr_w.word("until", "soon") == "soon", "")


async def _hpr_back(step):
    return f"menu of {step}"


_hp_options._parent_menu = _hpr_back
R.check("submitting the page goes back to its menu", _hp_asyncio.run(_hp_options.async_step_help_page({})) == "menu of help_page", "")
_hpr_lim = lambda mould: SimpleNamespace(config=SimpleNamespace(dt_hours=0.25, in_force_at=lambda when: _hpr_own),
                                         inputs=SimpleNamespace(start_time=_hpr_t0, limits=SimpleNamespace(min_temp_floors=mould)))
R.check("a plan's steps carry the mould guard's floor where it is the higher, for as many steps as it has",
        [[s[1] for s in _hp_start.PlanStart(True, True, True).with_plan_asked(_hpr_lim(m), 3).asked.steps()] for m in (None, [16.0, 14.0])] == [[15.0] * 3, [16.0, 15.0, 15.0]], "")


async def _hpr_user(user_id):
    return {"boss": SimpleNamespace(is_admin=True), "kid": SimpleNamespace(is_admin=False)}.get(user_id)


_hpr_asked = [_hp_asyncio.run(_hp_viewer.asked_by_admin(SimpleNamespace(auth=SimpleNamespace(async_get_user=_hpr_user)), SimpleNamespace(context=SimpleNamespace(user_id=u)))) for u in ("boss", "kid", "gone", None)]
R.check("an action answers as to an administrator only where one called it", _hpr_asked == [True, False, False, False], f"{_hpr_asked}")
R.check("step 2 edges: no planned starts before a plan or without a count; what was Fine on old readings is not known now, a proof the page keeps itself still stands; a yes or no is no figure",
        _hpr_codes("starts", D={"insight": {"compressor_starts": {"month": 1}}, "optimization_status": "not_run", "compressor_starts": 2}) == ["month"]
        and _hpr_codes("starts", D={"insight": {"compressor_starts": {"month": 1}}, "optimization_status": "optimal"}) == ["month"]
        and _hpr_codes("obeyed", V={"pump_duty": {"duty_mode": "control", "retrying": [], "ledger": {"steps": [{"verdict": "delivered"}]}}}, C={"paths": {"pump_control": "commanded"}, "update_failed": True}) == ["old"]
        and _hpr_codes("setup", R={"setup_check": _HP_CHECK}, C={"update_failed": True}) == ["no_finding"]
        and [_hp_report._shown("number", v, ()) for v in (True, None, 2, 2.50, "x")] == [None, None, "2", "2.5", None] and _hp_report._shown("code", True, {"True"}) is None, "")


async def _hpr_texts(hass, language, category, integrations=None):
    return {"services": {"component.heatpump_optimizer.services.set_mode.name": "Set Optimizer Mode", "component.heatpump_optimizer.services.set_mode.description": "no",
                         "component.heatpump_optimizer.services.set_mode.fields.mode.name": "no"},
            "exceptions": {"component.heatpump_optimizer.exceptions.k.message": "Refused."}}.get(category, {})


with _hp_patch(_hp_page, "async_get_translations", _hpr_texts):
    _hpr_own4 = _hp_asyncio.run(_hp_page._words(_hpr_rh, "en"))
R.check("an action is named by its own name, never by a field's, and a refusal by its message",
        _hpr_own4._own["action"] == {"set_mode": "Set Optimizer Mode"} and _hpr_own4._refusals == {"k": "Refused."}, f"{_hpr_own4._own['action']}")

# --- the fix review of step 1: a row states as present only what this cycle read
def _hp_fail(coord, **states):
    """Updates fail as the product's do: the reads run, then UpdateFailed."""
    for entity, value in states.items():
        coord.hass.states.set(entity.replace("__", "."), FakeState(value))
    _hp_asyncio.run(coord._update_current_state())
    coord.last_update_success = False
    return coord


def _hp_row(coord, row, symptom="A"):
    return [(p.result, p.code) for p in _hp_run(_hp_page.gather(_hp_page.source_of(coord), symptom))[row][1]]


def _hp_since(coord, row):
    return next((p.values.get("read") for p in _hp_run(_hp_page.gather(_hp_page.source_of(coord)))[row][1] if p.code == "old"), None)


_hpf = _hp_house()
_hp_early = _hp_page.early_cutoff.state_for(_hpf)
_hp_early.cut_this_cycle = True
_hp_cut, _hp_read = _hp_row(_hpf, "holds"), _hpf.data["input_ages_at"]
_hp_fail(_hpf, sensor__in="17.5")
R.check("F1a an early stop is not said while updates fail, and the row says since when it does not know",
        ("look_here", "warm_enough") in _hp_cut and _hp_row(_hpf, "holds") == [("cannot_tell", "old")]
        and _hp_since(_hpf, "holds") == _hp_read, f"{_hp_cut} {_hp_row(_hpf, 'holds')} {_hp_since(_hpf, 'holds')} {_hp_read}")
_hpf = _hp_house(silent=("sensor.in",))
_hp_before = _hp_row(_hpf, "sensors")
_hp_fail(_hpf, sensor__in="21.0")
R.check("F1b a sensor silent in the last good cycle and read in the failing one is not said to be unavailable",
        ("look_here", "problem_now") in _hp_before or ("look_here", "problem") in _hp_before, f"{_hp_before}")
R.check("F1b its row then is what cannot be known", _hp_row(_hpf, "sensors") == [("cannot_tell", "old")], f"{_hp_row(_hpf, 'sensors')}")
_hpf = _hp_fail(_hp_house(), sensor__in="unavailable")
R.check("F1b a sensor that stops answering while updates fail is named",
        _hp_row(_hpf, "sensors") == [("look_here", "problem_now"), ("cannot_tell", "old")], f"{_hp_row(_hpf, 'sensors')}")
_hp_room = Coord(FakeHass({"sensor.a": FakeState("unavailable"), "sensor.b": FakeState("20.0"), "sensor.out": FakeState("1.0")}),
                 FakeEntry(data={**_HP_HOUSE, "outdoor_temp_entity": "sensor.out", "room_temperature_entities": ["sensor.a", "sensor.b"]}))
_hp_room._snapshots_loaded = True
_hp_asyncio.run(_hp_room._update_current_state())
_hp_room.data = _hp_room._build_data_dict()
_hp_before = _hp_row(_hp_room, "sensors")
_hp_fail(_hp_room, sensor__a="20.5")
R.check("F1b a room thermometer dead in the last good cycle and read in the failing one is not named dead",
        ("look_here", "room_dead") in _hp_before and _hp_row(_hp_room, "sensors") == [("cannot_tell", "old")],
        f"{_hp_before} {_hp_row(_hp_room, 'sensors')}")
_hp_fail(_hp_room, sensor__b="unavailable")
R.check("F1b one that dies while updates fail is named", ("look_here", "room_dead") in _hp_row(_hp_room, "sensors"), f"{_hp_row(_hp_room, 'sensors')}")
_hpf = _hp_fail(_hp_house())
_hpf._mode = "off"
R.check("F1 the mode is the one in force, not the last good payload's", _hp_row(_hpf, "run_pump") == [("look_here", "off")], f"{_hp_row(_hpf, 'run_pump')}")
_hp_frostc = _hp_house()
_hp_frostc.entry.data.update(heat_pump_switch_entity="switch.pump", frost_hold=True)
_hp_frostc.hass.states.set("switch.pump", FakeState("on"))
_hp_page.pump_arbiter.state_for(_hp_frostc).frost_holding = True
_hp_frost_live = _hp_row(_hp_frostc, "holds")
_hp_fail(_hp_frostc)
R.check("F1 a frost hold written before the failure is not said to be in force", any(c == "frost" or c == "frost_off" for _r, c in _hp_frost_live) and _hp_row(_hp_frostc, "holds") == [("cannot_tell", "old")], f"{_hp_frost_live} {_hp_row(_hp_frostc, 'holds')}")
_hpf = _hp_house(pump_duty_mode="control", heat_pump_switch_entity="switch.pump")
_hp_held = _hp_page.pump_arbiter.state_for(_hpf)
_hp_held.log.extend({"verdict": "no-rise"} for _n in range(3))
_hp_before = _hp_row(_hpf, "obeyed")
_hp_fail(_hpf)
R.check("F1 the ledger's steps are not said as the last ones while updates fail",
        _hp_before == [("shown", "missed_nostart")] and _hp_row(_hpf, "obeyed") == [("cannot_tell", "old")],
        f"{_hp_before} {_hp_row(_hpf, 'obeyed')}")

_hp_blind = Coord(FakeHass({"sensor.prices": FakeState("0.5")}),
                  FakeEntry(data={**_HP_HOUSE, "heat_pump_switch_entity": "switch.pump", "frost_hold": True}))
_hp_blind._snapshots_loaded = True
_hp_asyncio.run(_hp_blind._update_current_state())
_hp_blind.data = _hp_blind._build_data_dict()
_hp_page.pump_arbiter.state_for(_hp_blind).frost_holding = True
_hp_sensor_word = {"source": "sensor", "en": "sensor", "sv": "givare", "da": "sensor", "nb": "sensor", "de": "sensor", "fi": "anturi"}
_hp_named = [lang for lang, t in _HP_TEXTS.items() if _hp_sensor_word[lang] in t["holds_frost_no_reading"].lower()]
R.check("F2 with no outdoor sensor set up a frost hold names no sensor that does not answer",
        _hp_row(_hp_blind, "holds")[0][1] == "frost_no_reading" and not _hp_named, f"{_hp_row(_hp_blind, 'holds')} {_hp_named}")

_hp_other = ("device-fault", "frost-hold", "incomplete", "baseline", "unmeasured")
R.check("F3 two delivered steps among others of any kind are not Fine",
        all(_hp_says("obeyed", **_hp_steps("delivered", "delivered", v))[0] == ("shown", "delivered_part") for v in _hp_other),
        f"{[_hp_says('obeyed', **_hp_steps('delivered', 'delivered', v)) for v in _hp_other]}")
R.check("F3 steps held for a fault or frost are not a pump that reports nothing",
        [_hp_says("obeyed", **_hp_steps(v))[0] for v in ("device-fault", "frost-hold", "incomplete", "baseline", "unmeasured")]
        == [("cannot_tell", "unmeasured_wait")] * 4 + [("cannot_tell", "unmeasured")], "")

_hp_comf = _hp_house()
_hp_comf.entry.data.update(heat_pump_switch_entity="switch.pump")
_hp_comf.hass.states.set("switch.pump", FakeState("off"))
_hp_comf._mode = "comfort"
_hp_comf._skip_solve_once = True
_hp_comf.data = _hp_asyncio.run(_hp_comf._async_update_data())
_hp_first = _hp_run(_hp_page.gather(_hp_page.source_of(_hp_comf), "K"))["run_pump"]
_hp_sent = [c for c in _hp_comf.hass.services.calls if c[0] != "weather"]
R.check("F4 in Comfort after a restart, before any command, the pump's row is not Fine",
        not _hp_sent and _hp_first[0] != "fine", f"{_hp_sent} {_hp_first}")
_hp_comf.data = _hp_asyncio.run(_hp_comf._async_update_data())
R.check("F4 null: after a cycle that commands, it is Fine", _hp_row(_hp_comf, "run_pump", "K")[-1] == ("fine", "commands"), f"{_hp_row(_hp_comf, 'run_pump', 'K')}")

R.check("the action answers in one of the six shipped codes, and in English for anything else",
        [_hp_page.language_of(asked, "sv") for asked in ("de", None, "", "xx", "../en", "DE", 5)] == ["de", "sv", "sv", "en", "en", "en", "en"]
        and _hp_page.language_of(None, "fr") == "en", "")

_hpf = _hp_house(silent=("sensor.in",))
_hpf.last_update_success = False
R.check("a cycle that failed before its reads names no sensor: the last readings are the good cycle's own",
        _hp_row(_hpf, "sensors") == [("cannot_tell", "old")], f"{_hp_row(_hpf, 'sensors')}")
_hp_since_say = _hp_page._Words({"old": "since {read}", "word_start": "the start"}, {}, {})
_hp_when = "2026-01-15T10:00:00+00:00"
R.check("the sentence says since when in the home's own clock, and says the start where nothing was ever published",
        [_hp_since_say.say("x", _hp_checks.part("cannot_tell", "old", read=v), False) for v in (None, _hp_when)]
        == ["since the start", f"since {_hp_dt.as_local(_hp_dt.parse_datetime(_hp_when)).strftime('%Y-%m-%d %H:%M')}"], "")
_hp_unplanned = _hp_page.source_of(_hp_fresh)._replace(data={"current_action": {"space_reason": "x"}}, mode="comfort")
_hp_comf_ans = _hp_asyncio.run(_hp_page.troubleshoot(_hp_unplanned, "a", "en", True))
_hp_yours = next(line for line in _hp_comf_ans["text"].split("\n\n") if "name_your_choice" in line)
R.check("a sentence that several parts of one row share is written once in the page's text",
        next(r for r in _hp_comf_ans["rows"] if r["id"] == "your_choice")["text"] == ["unproved"] * 4 and _hp_yours.count("unproved") == 1,
        _hp_yours)

R.check("while updates fail a sensor that reports only changes is said to be quiet, not faulty, and one with no reason stays unanswered",
        _hpr(("sensors",), H={"a": {"ok": False, "quiet": True, "problem": "stale", "entity": "s"}, "b": {"ok": False, "quiet": False, "problem": None, "entity": "t"}},
                C={"update_failed": True, "health_live": True})["sensors"] == [("shown", "quiet"), ("cannot_tell", "no_answer"), ("cannot_tell", "old")], "")

R.check("while updates fail the price row says a silent source, and nothing of the prices the last payload counted",
        _hpr_codes("prices", D={"price_known_steps": 0}, R={"links": {"price": {"last": "t", "fails": 0}}}, C={"update_failed": True}) == ["old"]
        and _hpr_codes("prices", D={"price_known_steps": 0}, R={"links": {"price": {"last": "t", "fails": 0}}}) == ["none"]
        and _hpr_codes("prices", R={"links": {"price": {"last": "t", "fails": 2, "since": "s", "error": "network"}}}, C={"update_failed": True}) == ["price_failing"], "")

sys.exit(R.close("HELP PAGE CHECKS"))
