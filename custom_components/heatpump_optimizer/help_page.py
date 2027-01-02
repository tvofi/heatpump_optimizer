"""The help page: gathers what :mod:`help_checks` judges and says it in the user's words.

Reads and answers only: no solve, no recorder, no device write (ADR-R13-009). The
texts live once, in ``strings.json`` under ``selector.help_check``.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict
from datetime import datetime
from types import MappingProxyType
from typing import TYPE_CHECKING, Any, NamedTuple

from homeassistant.helpers.translation import async_get_translations
from homeassistant.loader import async_get_integration
from homeassistant.util import dt as dt_util

from . import (
    accuracy,
    boost,
    const,
    duty_switch,
    early_cutoff,
    fault_hold,
    frost_hold,
    issues,
    link_log,
    plan_breach,
    plan_start,
    pump_arbiter,
    pump_slots,
    quick_setup,
    quiet_windows,
    refusals,
    rooms,
    setup_check,
)
from .coordinator import plan_stale_limit_minutes
from .drift import stored_age_seconds
from .entry_config import EntryConfig
from .help_checks import PAGE_ROWS, SYMPTOMS, Evidence, Part, judge_page
from .help_report import report_text
from .inputs import entry_reader, read_room
from .plan_step import PLAN_STEP_MINUTES
from .schema_lib import vol
from .thermal_model import dhw_start_below_c
from .zone_solver import zone_configs

if TYPE_CHECKING:
    from homeassistant.core import HomeAssistant

    from .coordinator import HeatPumpOptimizerCoordinator
    from .inputs import InputHealth
    from .pump_arbiter import ArbiterInputs, ArbiterState

_WORDS = "help_check"
#: The languages the texts are shipped in.
SHIPPED_LANGUAGES = ("da", "de", "en", "fi", "nb", "sv")
#: These say the same whatever the row.
_ANY_ROW = ("unproved", "check_failed", "old")
#: Program codes that stand in a sentence, each with a ``word_`` text.
WORDS = frozenset((
    "armed auto backup_heater block boost boost_dhw boost_space circulation comfort comfort_mode compressor_speed dhw-instead dhw_booster "
    "dhw_reason dhw_setpoint disinfection economy fault heat_curve house idle-instead idle_capacity idle_fuse "
    "idle_silent_mode implausible lower missing_entity mixing_valve mode no-rise no_flow none not-startable "
    "not_boolean not_configured not_numeric off online power_switch pump_control pump_mode quiet_off quiet_silent "
    "relax settling silent space-instead space_reason space_setpoint stale start step system_identification unavailable "
    "unknown_unit unknown_value upper"
).split())
#: The values a sentence takes that may be such codes.
_CODED = ("path", "what", "slots", "watched", "others", "last", "causes", "mode", "kind",
          "problem", "zone", "sensor", "phase", "reason")
_WINDOW_WORDS = {"inside a quiet off window": "quiet_off", "inside a quiet silent window": "quiet_silent"}
#: How a way to the device is set up: whether the program commands it or only reads it.
_HOW = {"control": "commanded", "smart_write": "commanded", "observe": "watched", "smart_read": "watched"}
#: Why learning pauses and why an interval teaches no efficiency: codes for the report alone, no sentence holds one.
_REFUSALS = frozenset(v for k, v in vars(accuracy).items() if k.startswith("COP_REFUSED_"))
_PAUSES = frozenset((early_cutoff.FREEZE_CUT, frost_hold.FREEZE_FROST, boost.FREEZE_REASON))
#: The classes a failed fetch has (``price_model.PriceFailure.kind``).
_LINK_ERRORS = frozenset((
    "no_token", "http_status", "no_prices", "no_homes", "network", "entity_empty", "entity_no_series", "raw"))
_UNREAD = ("unavailable", "unknown")


class PageSource(NamedTuple):
    """One moment of one house: what was published, the plan and what was read for it.

    :func:`source_of` is the one reader of the coordinator; the page and its
    report are worked out from this alone.
    """

    hass: HomeAssistant
    entry: Any
    data: Mapping[str, Any]
    settings: Mapping[str, Any]
    health: InputHealth | None
    inputs: ArbiterInputs
    held: ArbiterState
    readings: tuple[rooms.RoomReading, ...]
    result: Any
    start: plan_start.PlanStart | None
    failures: int
    update_failed: bool
    stale_limit_min: float | None
    pump_duty: Mapping[str, Any]
    early_cutoff: Mapping[str, Any]
    switch_priced: bool
    currency: str | None
    mode: str | None = None


def source_of(coord: HeatPumpOptimizerCoordinator) -> PageSource:
    """Read ``coord`` once, writing nothing."""
    return PageSource(
        hass=coord.hass,
        entry=coord.entry,
        data=coord.data or {},
        settings={**coord.entry.data, **coord.entry.options},
        health=coord.input_health,
        inputs=coord.arbiter_inputs(),
        held=pump_arbiter.state_for(coord),
        readings=rooms.readings_of(coord),
        result=coord.plan_hub.result,
        start=coord.plan_hub.start,
        failures=coord.solve_failures,
        update_failed=not getattr(coord, "last_update_success", True),
        stale_limit_min=plan_stale_limit_minutes(coord.effective_config),
        pump_duty=pump_arbiter.diagnostics_view(coord),
        early_cutoff=early_cutoff.diagnostics_view(early_cutoff.state_for(coord)),
        switch_priced=duty_switch.record_for(coord).learner.directions["dhw_space"].usable,
        currency=coord.currency,
        mode=coord.mode,
    )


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


def _has_state(hass: HomeAssistant, target: str) -> bool | None:
    """Whether ``target`` has a state; None for an MQTT topic, which has none to read."""
    if "." not in target or "/" in target:
        return None
    state = hass.states.get(target)
    return state is not None and state.state not in _UNREAD


def _nearest(planned: Any, floors: list[float]) -> tuple[float | None, float | None]:
    """The step of ``planned`` nearest its floor, and that floor."""
    pairs = [(round(float(c), 2), floor) for c, floor in zip(list(planned)[1:], floors)]
    return min(pairs, key=lambda pair: pair[0] - pair[1], default=(None, None))


def _lowest_point(
    opt_config: Any, data: Mapping[str, Any], result: Any, steps: tuple[Any, ...], now: datetime
) -> dict[str, Any]:
    """The lowest and wanted temperature in force now, and each floor's step nearest it.

    From the plan's own steps, so away, holiday, economy, the weekend and the
    mould guard count and a clock change moves nothing. With no plan step
    covering now, from the settings.
    """
    at = now.timestamp()
    covering = [s for s in steps if s[0].timestamp() <= at < s[0].timestamp() + PLAN_STEP_MINUTES * 60]
    if covering:
        floor, wanted = covering[0][1], covering[0][2]
    else:
        own, hour = opt_config.in_force_at(now), now.hour + now.minute / 60
        floor = round(float(own.get_temp_bounds(hour, now)[0]), 2)
        wanted = round(float(own.get_comfort_temp(hour, now)), 2)
        if data.get("configured_min_temperature") is not None:
            floor = data["min_temperature"]
    two = bool(data.get("two_zone_enabled"))
    floors = [s[1] for s in steps]
    low = _nearest(result.sensor_trajectory(two), floors) if result else (None, None)
    zones = result.zone_trajectories(two) if result else None
    lower = _nearest(zones[1], floors) if zones else (None, None)
    return {"room_floor": floor, "room_wanted": wanted, "low_room": low[0], "low_room_floor": low[1],
            "low_lower": lower[0], "low_lower_floor": lower[1]}


def _group_facts(src: PageSource, cfg: EntryConfig, now: datetime) -> dict[str, Any]:
    """Each zone group's own lowest in force now: by listed room, for the house sensor, and by group thermometer.

    The house sensor stands for a first group without one of its own
    (``inputs.read_groups``). A group the solver's figures do not name is left out.
    """
    out: dict[str, Any] = {"house_group_floor": None, "room_floors": {}, "groups": []}
    groups, config, hour = src.inputs.params.zone_groups, src.inputs.opt_config, now.hour + now.minute / 60
    floors = {
        zone.group_id: round(float(own.in_force_at(now).get_temp_bounds(hour, now)[0]), 2)
        for zone, own in zip(config.zones, zone_configs(config))
    }
    reader, listed = entry_reader(src.hass, cfg), {r.entity_id for r in src.readings}
    for n, group in enumerate(groups, 1):
        if (low := floors.get(group.group_id)) is None:
            continue
        out["room_floors"].update(dict.fromkeys(group.rooms, low))
        sensor = group.sensor_entity or (cfg.indoor_temp_entity if n == 1 else None)
        if sensor and sensor == cfg.indoor_temp_entity:
            out["house_group_floor"] = low
        elif sensor and sensor not in listed:
            celsius = rooms.usable_c(read_room(reader, sensor))
            out["groups"].append({"n": n, "sensor": sensor, "c": celsius, "lo": low})
    return out


def _fault_text(hass: HomeAssistant, entities: tuple[str, ...]) -> str | None:
    states = [hass.states.get(entity) for entity in entities]
    said = [s.state for s in states if s is not None and s.state not in (*_UNREAD, "")]
    return "; ".join(said) or None


def _ways_answer(
    hass: HomeAssistant, cfg: Mapping[str, Any], targets: Mapping[str, str]
) -> tuple[dict[str, bool | None], list[str]]:
    """Whether each way answers, and pump control's settings that do not: it writes up to four."""
    answers = {name: _has_state(hass, target) for name, target in targets.items()}
    dead: list[str] = []
    if "pump_control" in targets:
        slots = [entity for entity in pump_slots.entities(cfg).values() if entity]
        dead = [entity for entity in slots if _has_state(hass, entity) is False]
        answers["pump_control"] = not dead
    return answers, dead


def _set_up(src: PageSource, stored: EntryConfig, now: datetime) -> dict[str, Any]:
    """What the home has set up, and what of it holds at ``now``."""
    cfg = src.settings
    quiet = quiet_windows.quiet_reason(cfg, now)
    return {
        "fault_text": _fault_text(src.hass, stored.heat_pump_fault_text_entities),
        "power_sensor": bool(stored.heat_pump_power_entity),
        "switch": bool(stored.heat_pump_switch_entity),
        "quiet_set": bool(stored.quiet_off_windows or stored.quiet_silent_windows),
        "quiet": None if quiet is None else _WINDOW_WORDS.get(quiet, quiet),
        "unanswered": [q for q in quick_setup.FIELD_QUESTIONS if q not in quick_setup.stored_answers(cfg)],
        # stopping between hot water and heating counts as nothing until learned, and only pump control learns it
        "switch_price_learned": src.switch_priced if stored.pump_duty_mode != "off" else None,
        "currency": src.currency,
        "mode_sensor": bool(stored.heat_pump_mode_entity),
    }


def _cycle_facts(src: PageSource) -> dict[str, Any]:
    """What the latest cycle did, which is newer than the payload while updates fail."""
    read_at, shown = getattr(src.health, "read_at", None), src.data.get("input_ages_at")
    return {
        "update_failed": src.update_failed,
        "read_at": shown,
        # whether a cycle has read the sensors since the payload was built
        "health_live": read_at is not None and (shown is None or read_at > shown),
        "rooms_dead": {r.entity_id: str(r.problem) for r in src.readings if rooms.usable_c(r) is None},
        "commanded": src.held.supply is not None,
    }


def _facts(src: PageSource) -> dict[str, Any]:
    """The ``C`` tree: what the payload does not carry."""
    inputs, cfg, result, health, start = src.inputs, src.settings, src.result, src.health, src.start
    params, now = inputs.params, dt_util.now()
    stored = EntryConfig.from_mapping(cfg)
    ways, targets = paths(stored, params.mixing_valve_mode)
    reads = plan_start.of(health, stored, params, src.readings)
    trajectory = getattr(result, "dhw_temp_trajectory", None)
    signals = src.data.get("heat_pump_signals") or {}
    answers, dead = _ways_answer(src.hass, cfg, targets)
    return {
        "plan_start": {"house": start.house, "lower_floor": start.lower_floor, "tank": start.tank} if start else None,
        "tank_read": reads.tank,
        "tank_set": plan_start.tank_key(stored, params) is not None,
        "paths": ways,
        "answers": answers,
        "dead": {"pump_control": ", ".join(dead)},
        **_cycle_facts(src),
        "room_order": [r.entity_id for r in src.readings],
        "failures": src.failures,
        "health_read": bool(health and health.readings),
        # from the set-point the PUMP has; with none known the program's target may not be its
        "dhw_start": dhw_start_below_c(
            pump_slots.observed(src.hass, cfg, "dhw_setpoint"),
            getattr(inputs.state, "dhw_start_hysteresis_k", None)),
        "notice_above_k": plan_breach.NOTICE_ABOVE_K,
        "low_tank": round(float(min(trajectory[1:])), 2)
        if trajectory is not None and len(trajectory) > 1
        else None,
        # the plan holds the tank to the tap's limit converted for the store, so beside the lowest point it must be the same scale
        "low_tank_floor": round(params.dhw_store.store_temp_for_tap(params.dhw_idle_min_temp), 2),
        "one_store": params.one_store,
        "zone_groups": bool(params.zone_groups),
        "mode_live": True if signals.get("mode_source") == "live" else None,
        **_set_up(src, stored, now),
        **_group_facts(src, stored, now),
        **_lowest_point(inputs.opt_config, src.data, result, start.asked.steps() if start and start.asked else (), now),
    }


def _kept(src: PageSource) -> dict[str, Any]:
    """The ``R`` tree: what the program keeps for this page since the start."""
    check = setup_check.checked(src.entry)
    # before the first finished reading no check has run, so an empty list says nothing
    read = src.health.read_at if src.health and src.health.readings else None
    return {
        "setup_check": asdict(check) if check else None,
        "links": {name: link._asdict() for name, link in link_log.links(src.entry).items()},
        "refused": [r._asdict() for r in refusals.of(src.hass, src.entry.entry_id)],
        "notices": {"at": read, "open": issues.up_now(src.hass, src.entry.entry_id)},
    }


def gather(src: PageSource, symptom: str = "A") -> Evidence:
    """One house as the evidence tree of :mod:`help_checks`. Reads, and writes nothing."""
    readings = {
        key: {"ok": r.ok, "problem": r.problem, "quiet": r.quiet, "entity": r.entity_id}
        for key, r in (src.health.readings.items() if src.health else ())
        if r.entity_id
    }
    views = {
        "pump_duty": src.pump_duty,
        "early_cutoff": src.early_cutoff,
        "fault_hold": fault_hold.diagnostics_view(src.entry),
        "frost_hold": frost_hold.diagnostics_view(src.held, src.inputs),
    }
    data = dict(src.data)
    if src.mode is not None:  # the mode in force, which the last published payload may be behind
        data["mode"] = src.mode
    # the payload's age is the age at its cycle: measure it when asked
    age = stored_age_seconds(data.get("last_optimization"), dt_util.now())
    if age is not None:
        data["plan_age_minutes"] = age / 60.0
        if src.stale_limit_min is not None:
            data["plan_stale"] = data["plan_age_minutes"] > src.stale_limit_min
    facts = _facts(src)
    if data.get("comfort_temp_day") is not None:
        data["comfort_temp_day"] = facts["room_wanted"]
    return Evidence({"D": data, "H": readings, "V": views, "C": facts, "R": _kept(src)}, symptom)


def _with_values(text: str, values: Mapping[str, Any]) -> str:
    """``text`` with its values; one that names a value missing here still shows its words."""
    try:
        return text.format_map(values)
    except (KeyError, ValueError, IndexError):
        return text


class _Words:
    """``selector.help_check`` in one language, with the names the program already has for settings and plan reasons."""

    def __init__(
        self, words: Mapping[str, str], labels: Mapping[str, str], reasons: Mapping[str, str],
        rules: Mapping[str, str] = MappingProxyType({}), notices: Mapping[str, str] = MappingProxyType({}),
        actions: Mapping[str, str] = MappingProxyType({}), refusals: Mapping[str, str] = MappingProxyType({}),
    ) -> None:
        self._words, self._labels, self._own = words, labels, {"reason": reasons, "rule": rules, "notice": notices, "action": actions}
        self._refusals = refusals

    def codes(self) -> frozenset[str]:
        """The program's own words: the only ones a report prints."""
        return frozenset((*WORDS, *_REFUSALS, *_PAUSES, *self._labels, *self._own["reason"], *self._own["rule"], *self._own["notice"], *self._own["action"], *self._refusals, *_LINK_ERRORS))

    def __call__(self, key: str) -> str:
        return self._words.get(key, key)

    def label(self, field: str) -> str:
        return self._labels.get(field, field)

    def word(self, name: str, value: Any) -> Any:
        """``value`` in the user's words: a plan reason or a program code has one; anything else stands."""
        if isinstance(value, list):
            return ", ".join(str(self.word(name, item)) for item in value)
        if str(value) in self._own.get(name, ()):
            return self._own[name][str(value)]
        if name in _CODED and str(value) in WORDS:
            return self(f"word_{value}")
        if name in ("until", "at", "read"):
            when = dt_util.parse_datetime(str(value))
            return value if when is None else dt_util.as_local(when).strftime("%Y-%m-%d %H:%M")
        return value

    def say(self, row_id: str, part: Part, admin: bool) -> str:
        values = {name: "-" if v is None else self.word(name, v) for name, v in part.values.items()}
        if "read" in part.values and part.values["read"] is None:
            values["read"] = self("word_start")
        if "role" in values:
            values["role"] = self.label(str(values["role"]))
        if "given" in part.values:  # a notice's title takes its own values
            values["notice"] = _with_values(str(values["notice"]), part.values["given"])
        text = self(part.code if part.code in _ANY_ROW else f"{row_id}_{part.code}")
        text = _with_values(text, values)
        return f"{text} ({self.where(part)})" if admin and part.where else text

    def where(self, part: Part) -> str:
        """What names the thing: an entity id, the pump's own words, or a refusal's own message."""
        if not isinstance(part.where, tuple):
            return str(part.where)
        key, given = part.where
        return _with_values(self._refusals.get(str(key), "-"), given)


def language_of(asked: Any, own: str) -> str:
    """The language an answer is given in: one of the shipped codes asked for, Home Assistant's ``own``
    where none was asked for, and English for anything else.
    """
    wanted = own if asked in (None, "") else asked
    return wanted if wanted in SHIPPED_LANGUAGES else "en"


async def _words(hass: Any, language: str) -> _Words:
    text = {
        category: await async_get_translations(hass, language, category, {const.DOMAIN})
        for category in ("selector", "options", "entity", "issues", "services", "exceptions")
    }

    def under(category: str, path: str) -> dict[str, str]:
        prefix = f"component.{const.DOMAIN}.{category}.{path}."
        return {key[len(prefix):]: words for key, words in text[category].items() if key.startswith(prefix)}

    return _Words(
        under("selector", f"{_WORDS}.options"),
        {key.rsplit(".", 1)[1]: words for key, words in text["options"].items() if ".data." in key},
        under("entity", "sensor.plan_narrative.state"),
        under("selector", "setup_check_rule.options"),
        {key.split(".")[-2]: words for key, words in text["issues"].items() if key.endswith(".title")},
        {key.split(".")[-2]: words for key, words in text["services"].items() if key.count(".") == 4 and key.endswith(".name")},
        {key.split(".")[-2]: words for key, words in text["exceptions"].items() if key.endswith(".message")},
    )


async def troubleshoot(
    src: PageSource, symptom: str, language: str, admin: bool
) -> dict[str, Any]:
    """The page for one symptom, every row listed, as data and as text."""
    symptom = symptom.upper() if symptom.upper() in SYMPTOMS else "A"
    say = await _words(src.hass, language)
    page = judge_page(gather(src, symptom))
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
            row["where"] = [say.where(p) for p in parts if p.where]
        rows.append(row)
    # a sentence that several parts of one row share is read once
    lines = [f"**{row['name']}**: {row['result_text']}. {' '.join(dict.fromkeys(row['text']))}" for row in rows]
    answer = {"symptom": symptom.lower(), "rows": rows, "text": "\n\n".join(lines)}
    if admin:
        integration = await async_get_integration(src.hass, const.DOMAIN)
        answer["report"] = report_text(page, say.codes(), str(integration.version if integration else "-"))
    return answer


async def options_step(flow: Any, user_input: dict[str, Any] | None = None) -> Any:
    """The options menu's read-only help page. The options menu is the
    administrator's; the ``troubleshoot`` action serves everyone else.
    """
    if user_input is not None:
        return await flow._parent_menu("help_page")
    if (coord := getattr(flow._entry, "runtime_data", None)) is None:
        text = (await _words(flow.hass, flow.hass.config.language))("not_loaded")
    else:
        answer = await troubleshoot(source_of(coord), "a", flow.hass.config.language, True)
        words = await _words(flow.hass, flow.hass.config.language)
        text = f"{answer['text']}\n\n{words('copy_report')}\n\n```\n{answer['report']}\n```"
    return flow.async_show_form(
        step_id="help_page", data_schema=vol.Schema({}), description_placeholders={"page": text}
    )
