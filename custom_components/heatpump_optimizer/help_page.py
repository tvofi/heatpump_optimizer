"""The help page: gathers what :mod:`help_checks` judges and says it in the user's words.

Reads and answers only: no solve, no recorder, no device write (ADR-R13-009). The
texts live once, in ``strings.json`` under ``selector.help_check``.
"""
from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

from homeassistant.helpers.translation import async_get_translations
from homeassistant.util import dt as dt_util

from . import (
    const,
    early_cutoff,
    fault_hold,
    frost_hold,
    plan_breach,
    plan_start,
    pump_arbiter,
    pump_slots,
    quick_setup,
    quiet_windows,
    rooms,
)
from .entry_config import EntryConfig
from .help_checks import PAGE_ROWS, SYMPTOMS, Evidence, Part, judge_page
from .plan_step import PLAN_STEP_MINUTES
from .schema_lib import vol

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerCoordinator

_WORDS = "help_check"
#: How a way to the device is set up: whether the program commands it or only reads it.
_HOW = {"control": "commanded", "smart_write": "commanded", "observe": "watched", "smart_read": "watched"}
_UNREAD = ("unavailable", "unknown")


def paths(cfg: EntryConfig, mixing_valve_mode: str) -> tuple[dict[str, str], dict[str, str]]:
    """Each way to the device: commanded or watched, and the entity or topic it goes to.

    A way that is not set up is absent. Pump control is one way of six.
    """
    how: dict[str, str] = {}
    to: dict[str, str] = {}

    def add(name: str, target: str | None, mode: str | None = "commanded") -> None:
        if target and mode:
            how[name], to[name] = mode, target

    add("power_switch", cfg.heat_pump_switch_entity)
    add(
        "heat_curve",
        cfg.heat_curve_displace_entity or cfg.ecl110_displace_set_topic or cfg.ecl110_command_topic,
    )
    slots = [entity for entity in pump_slots.entities(cfg).values() if entity]
    add("pump_control", slots[0] if slots else None, _HOW.get(cfg.pump_duty_mode))
    add("compressor_speed", cfg.compressor_freq_entity, _HOW.get(cfg.freq_control_mode))
    add("mixing_valve", cfg.mixing_valve_write_entity, _HOW.get(mixing_valve_mode))
    add("circulation", cfg.space_circulation_pump_entity or cfg.vvc_pump_entity)
    add("disinfection", cfg.dhw_disinfection_switch_entity, _HOW.get(cfg.dhw_disinfection_mode))
    return how, to


def _has_state(coord: HeatPumpOptimizerCoordinator, target: str) -> bool | None:
    """Whether ``target`` has a state; None for an MQTT topic, which has none to read."""
    if "." not in target or "/" in target:
        return None
    state = coord.hass.states.get(target)
    return state is not None and state.state not in _UNREAD


def _lowest_point(opt_config: Any, data: Mapping[str, Any], result: Any, now: datetime) -> dict[str, Any]:
    """The plan's step nearest its floor, and the floor in force then, on the series the breach figure is judged on."""

    def floor(when: datetime) -> float:
        bounds = opt_config.in_force_at(when).get_temp_bounds(when.hour + when.minute / 60, when)
        return round(float(bounds[0]), 2)

    planned = list(result.sensor_trajectory(bool(data.get("two_zone_enabled"))))[1:] if result else []
    pairs = [
        (round(float(c), 2), floor(now + timedelta(minutes=PLAN_STEP_MINUTES * i)))
        for i, c in enumerate(planned)
    ]
    near = min(pairs, key=lambda pair: pair[0] - pair[1], default=(None, None))
    return {"room_floor": floor(now), "low_room": near[0], "low_room_floor": near[1]}


def _facts(coord: HeatPumpOptimizerCoordinator) -> dict[str, Any]:
    """The ``C`` tree: what the payload does not carry."""
    inputs = coord.arbiter_inputs()
    cfg = {**coord.entry.data, **coord.entry.options}
    params, config, now = coord.thermal_params, inputs.config, dt_util.now()
    stored = EntryConfig.from_mapping(cfg)
    result, health = coord.plan_result, coord.input_health
    ways, targets = paths(stored, params.mixing_valve_mode)
    start = coord.plan_read
    reads = plan_start.of(health, config, params, rooms.readings_of(coord))
    trajectory = getattr(result, "dhw_temp_trajectory", None)
    signals = (coord.data or {}).get("heat_pump_signals") or {}
    return {
        "plan_start": start._asdict() if start else None,
        "tank_read": reads.tank,
        "tank_set": plan_start.tank_key(config, params) is not None,
        "paths": ways,
        "answers": {name: _has_state(coord, target) for name, target in targets.items()},
        "switch": bool(stored.heat_pump_switch_entity),
        "quiet_set": bool(stored.quiet_off_windows or stored.quiet_silent_windows),
        "quiet": quiet_windows.quiet_reason(cfg, now),
        "failures": coord.solve_failures,
        "dhw_start": pump_arbiter.next_charge_start_c(inputs),
        "notice_above_k": plan_breach.NOTICE_ABOVE_K,
        "low_tank": round(float(min(trajectory[1:])), 2)
        if trajectory is not None and len(trajectory) > 1
        else None,
        # the plan holds the tank to the tap's limit converted for the store, so beside the lowest point it must be the same scale
        "low_tank_floor": round(params.dhw_store.store_temp_for_tap(params.dhw_idle_min_temp), 2),
        "one_store": params.one_store,
        "zone_groups": bool(params.zone_groups),
        "unanswered": [q for q in quick_setup.FIELD_QUESTIONS if q not in quick_setup.stored_answers(cfg)],
        "mode_sensor": bool(stored.heat_pump_mode_entity),
        "mode_live": True if signals.get("mode_source") == "live" else None,
        **_lowest_point(inputs.opt_config, coord.data or {}, result, now),
    }


def gather(coord: HeatPumpOptimizerCoordinator, symptom: str = "A") -> Evidence:
    """One coordinator as the evidence tree of :mod:`help_checks`. Reads, and writes nothing."""
    health = coord.input_health
    readings = {
        key: {"ok": r.ok, "problem": r.problem, "quiet": r.quiet, "entity": r.entity_id}
        for key, r in (health.readings.items() if health else ())
        if r.entity_id
    }
    views = {
        "pump_duty": pump_arbiter.diagnostics_view(coord),
        "early_cutoff": early_cutoff.diagnostics_view(early_cutoff.state_for(coord)),
        "fault_hold": fault_hold.diagnostics_view(coord.entry),
        "frost_hold": frost_hold.diagnostics_view(pump_arbiter.state_for(coord), coord.arbiter_inputs()),
    }
    return Evidence(
        {"D": coord.data or {}, "H": readings, "V": views, "C": _facts(coord), "R": {}}, symptom
    )


def is_admin(user: Any) -> bool:
    """Who sees what is decided here: every signed-in member reads; only an administrator gets ``where``.

    No user reads as a member.
    """
    return bool(user is not None and user.is_admin)


class _Words:
    """``selector.help_check`` in one language, with the names the program already has for settings and plan reasons."""

    def __init__(
        self, words: Mapping[str, str], labels: Mapping[str, str], reasons: Mapping[str, str]
    ) -> None:
        self._words, self._labels, self._reasons = words, labels, reasons

    def __call__(self, key: str) -> str:
        return self._words.get(key, key)

    def label(self, field: str) -> str:
        return self._labels.get(field, field)

    def say(self, row_id: str, part: Part, admin: bool) -> str:
        values = {
            name: ", ".join(map(str, v)) if isinstance(v, list) else "-" if v is None else v
            for name, v in part.values.items()
        }
        if "reason" in values:
            values["reason"] = self._reasons.get(str(values["reason"]), values["reason"])
        if "role" in values:
            values["role"] = self.label(str(values["role"]))
        # these two say the same whatever the row
        text = self(part.code if part.code in ("unproved", "check_failed") else f"{row_id}_{part.code}")
        try:
            text = text.format_map(values)
        except (KeyError, ValueError, IndexError):
            pass  # a translation that names a value this part lacks still shows its words
        return f"{text} ({part.where})" if admin and part.where else text


async def _words(hass: Any, language: str) -> _Words:
    mine = await async_get_translations(hass, language, "selector", {const.DOMAIN})
    options = await async_get_translations(hass, language, "options", {const.DOMAIN})
    entity = await async_get_translations(hass, language, "entity", {const.DOMAIN})
    prefix = f"component.{const.DOMAIN}.selector.{_WORDS}.options."
    narrative = f"component.{const.DOMAIN}.entity.sensor.plan_narrative.state."
    labels = {
        key.rsplit(".", 1)[1]: text
        for key, text in options.items()
        if ".data." in key
    }
    return _Words(
        {k[len(prefix):]: v for k, v in mine.items() if k.startswith(prefix)},
        labels,
        {k[len(narrative):]: v for k, v in entity.items() if k.startswith(narrative)},
    )


async def troubleshoot(
    coord: HeatPumpOptimizerCoordinator, symptom: str, language: str, admin: bool
) -> dict[str, Any]:
    """The page for one symptom, every row listed, as data and as text."""
    symptom = symptom.upper() if symptom.upper() in SYMPTOMS else "A"
    say = await _words(coord.hass, language)
    page = judge_page(gather(coord, symptom))
    rows = []
    for row_id, symptoms, _judge in PAGE_ROWS:
        result, parts = page[row_id]
        row: dict[str, Any] = {
            "id": row_id,
            "name": say(f"name_{row_id}"),
            "result": result,
            "result_text": say(f"result_{result}"),
            "symptoms": [s.lower() for s in symptoms],
            "text": [say.say(row_id, p, admin) for p in parts],
        }
        if admin:
            row["where"] = [p.where for p in parts if p.where]
        rows.append(row)
    lines = [f"**{row['name']}**: {row['result_text']}. {' '.join(row['text'])}" for row in rows]
    return {"symptom": symptom.lower(), "rows": rows, "text": "\n\n".join(lines)}


async def options_step(flow: Any, user_input: dict[str, Any] | None = None) -> Any:
    """The options menu's read-only help page. The options menu is the
    administrator's; the ``troubleshoot`` action serves everyone else.
    """
    if user_input is not None:
        return await flow._parent_menu("help_page")
    if (coord := getattr(flow._entry, "runtime_data", None)) is None:
        text = (await _words(flow.hass, flow.hass.config.language))("not_loaded")
    else:
        text = (await troubleshoot(coord, "a", flow.hass.config.language, True))["text"]
    return flow.async_show_form(
        step_id="help_page", data_schema=vol.Schema({}), description_placeholders={"page": text}
    )
