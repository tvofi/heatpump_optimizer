"""Diagnostics for the Heat Pump Optimizer config entry (audit D10-12).

``Download diagnostics`` in Home Assistant produces this JSON, and the file
routinely ends up attached to a public issue or forum post.

The rule the Gold-scale item set was "no credential ever leaves the
instance". #509 found that rule narrower than the risk: ``entry.data`` was
emitted verbatim apart from the token, and ``CONF_SOLAR_LOCATION`` is seeded
by ``config_flow._default_location`` from ``hass.config.latitude`` -- so the
usual install, which accepts the pre-filled field, published its home to
building precision. The rule is now **no credential and no personal
location**: coordinates are redacted outright, not rounded. An earlier version
kept them to one decimal so support could spot swapped or wrong-country
values; the owner decided that this is not worth publishing any part of a
home location. Redaction uses Home Assistant's own ``async_redact_data``, so
it holds at any depth rather than only over the top-level keys of ``entry.data``.

The debug bundle's sealed replay half (``debug.replay``) is built without
any location key (``debugger._public``), because ``replay_doc`` would keep a
coordinate to two places and its shape check refuses a redaction marker; so
both passes run over the whole payload and no section is held out of them.

What is kept, and why, because over-redaction makes a diagnostics file
useless for the support it exists for: the entity ids, which say which
sensors the install was reading; the MQTT topics, which are the usual cause
of an ECL110 control fault; and the building and tariff parameters, which are
the thermal model a "my plan is wrong" report is about. None of those is
pre-filled from anything private.

``config`` is the live configuration -- ``entry.options`` laid over
``entry.data``, exactly what the coordinator runs on -- under the same
redaction. It used to be ``entry.data`` alone, so a live install's dump showed
setup-time limits where the running ones had been changed through options.
The setup data stays beside it as ``config_setup``, and
``config_overridden_by_options`` names the keys whose live value is not the
setup one.

R9-UX-7 (#1795) adds what the published payload says about the last cycle:
the last diagnosis, the input states, a plan summary (counts and totals, no
per-step series) and the learning view. Two kinds of entity id are an
exception to "ids are kept": a ``person.*`` or ``device_tracker.*`` id names
a member of the household and a ``calendar.*`` id a family calendar, and the
away and holiday options hold them (``PRIVATE_ENTITY_ID``). They are redacted wherever they appear, inside a
message string too, because an input problem echoes the id it is about.

R10-DIAG-REDACT: a keyed pass removes a value only under its key, and D15's
production triage found redacted credential values elsewhere in the same
payload. So each value the entry's keyed passes remove -- the token, the entry
name, each coordinate at full precision -- is searched for in the whole
payload afterwards and redacted wherever it is: inside a message, as a key,
or as the number under a key the keyed pass does not name. A value shorter
than ``replay_doc.LEAK_MIN_CHARS`` is not searched for, as the replay's own
leak check does not, so a two-letter name cannot blank every word holding it.

#2814: the download says when it was taken (``exported_at``), and the plan
summary's ``plan_age_minutes`` is measured at that instant from
``last_optimization``. The published value is the age when the payload was
built, up to one optimisation interval earlier, so a 14-minute-old plan read
0.8 in the live bundle.

Its residue: the input watchdog's view is judged at the export -- every age,
including the age its problem messages render, and both verdicts beside them,
``input_health`` and ``stale_inputs``; ``plan_stale`` is judged at the export by
the coordinator's own limit; and the debug manifest states when the stored
self-tests ran.
"""
from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from datetime import datetime
from functools import reduce
from typing import Any

from homeassistant.components.diagnostics import REDACTED, async_redact_data
from homeassistant.const import CONF_NAME
from homeassistant.core import HomeAssistant
from homeassistant.util import dt as dt_util

from . import heat_curve
from . import accuracy, boost, debugger, draw_range, early_cutoff, fault_hold, fault_log, flow_anchor, frost_hold
from . import plan_rows, pump_arbiter, replay_doc, room_record, solve_gate
from .const import (
    CONF_AWAY_PRESENCE_ENTITY, CONF_AWAY_RETURN_ENTITY, CONF_COP_SCALE, CONF_HOLIDAY_CALENDAR_ENTITY,
    CONF_TIBBER_ACCOUNT, CONF_TIBBER_TOKEN, DOMAIN, LOCATION_KEYS, PRIVATE_ENTITY_ID,
    typed_number,
)
from .drift import stored_age_seconds
from .inputs import OUTRANKS_STALE, describe_problem, health_summary
from .thermal_model import probe_install
from .coordinator import (
    CoordinatorDiagnostics,
    HeatPumpOptimizerConfigEntry,
    HeatPumpOptimizerCoordinator,
    plan_stale_limit_minutes,
)
from .payload import LearningView

_LOGGER = logging.getLogger(__name__)

#: The options holding the household's away entities. The presence picker admits
#: a binary_sensor, which away.py reads by a presence device class or as a generic
#: away toggle, and either can follow one person. PRIVATE_ENTITY_ID keys on the
#: domain and keeps every other binary_sensor, so these go by key. The keyed
#: passes then remove each value wherever else it appears.
AWAY_ENTITY_KEYS = frozenset({
    CONF_AWAY_PRESENCE_ENTITY, CONF_AWAY_RETURN_ENTITY, CONF_HOLIDAY_CALENDAR_ENTITY})

#: Keys whose values never leave the instance, at any depth: the Tibber
#: credential, the location (``LOCATION_KEYS``), and the entry name, which is
#: free text the user typed and
#: which nothing outside the config flow's entry title reads. Redacting
#: ``name`` at any depth is deliberate even though it is a common key --
#: blanking an internal label a future summary adds is a far cheaper failure
#: than publishing a household name, and a privacy control fails safe. The away
#: options' entities go by key whatever their domain (``AWAY_ENTITY_KEYS``).
TO_REDACT = {CONF_TIBBER_TOKEN, CONF_TIBBER_ACCOUNT, CONF_NAME, *LOCATION_KEYS, *AWAY_ENTITY_KEYS}

#: The input watchdog's published keys (the coordinator's input health view).
INPUT_KEYS = (
    "input_health",
    "stale_inputs",
    "input_problems",
    "problem_inputs",
    "problem_messages",
    "input_ages_minutes",
    "input_ages_at",
    "learners_frozen",
    "learner_freeze_reason",
)


def _without_private_ids(value: Any) -> Any:
    """``value`` with every ``PRIVATE_ENTITY_ID`` entity id redacted, at any depth."""
    if isinstance(value, str):
        return PRIVATE_ENTITY_ID.sub(REDACTED, value)
    if isinstance(value, Mapping):
        return {key: _without_private_ids(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_without_private_ids(item) for item in value]
    return value


def _private_values(node: Any, under: str | None = None) -> set[str]:
    """The text of every value the keyed passes remove from ``node``: each one
    under a ``TO_REDACT`` key.

    A leaf's text is ``str(leaf)`` whatever its type, as ``_without_values``
    reads it: the keyed pass blanks a value of any type.
    """
    if isinstance(node, Mapping):
        return set().union(*(_private_values(item, key) for key, item in node.items()))
    if isinstance(node, list):
        return set().union(*(_private_values(item, under) for item in node))
    removed = under in TO_REDACT
    text = str(node)
    return {text} if removed and len(text) >= replay_doc.LEAK_MIN_CHARS else set()


def _without_values(value: Any, private: frozenset[str]) -> Any:
    """``value`` with each of ``private`` redacted wherever it appears, at any depth."""
    if isinstance(value, str):
        return reduce(lambda text, secret: text.replace(secret, REDACTED), private, value)
    if isinstance(value, Mapping):
        return {_without_values(key, private): _without_values(item, private)
                for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_without_values(item, private) for item in value]
    # Any other leaf is matched whole, by its text. A flag's, "True", and
    # None's are shorter than any value searched for.
    return REDACTED if str(value) in private else value


def redacted(payload: dict[str, Any], sources: Any) -> dict[str, Any]:
    """``payload`` through every pass an export takes: person and calendar ids,
    each ``TO_REDACT`` key at any depth, then every value ``sources`` holds
    under such a key wherever else it appears. The one composition the
    download and the settings text (``settings_index``) share, so the two
    cannot redact differently."""
    out: dict[str, Any] = _without_values(
        async_redact_data(_without_private_ids(payload), TO_REDACT),
        frozenset(_private_values(sources)))
    return out


def _over_age(problem: Any) -> bool:
    """Whether this problem's re-based age has passed its own published limit.

    A class in :data:`~.inputs.OUTRANKS_STALE` is never relabelled: the reader
    records the age before it finds the fault, so the entry carries both an age
    and a limit, and the reader's own precedence keeps it over ``stale``.
    """
    age, limit = typed_number(problem.get("age_minutes")), typed_number(problem.get("max_age_minutes"))
    return (
        problem.get("problem") not in OUTRANKS_STALE
        and age is not None
        and limit is not None
        and age > limit
    )


def _aged_problem(problem: Mapping[str, Any], aged: Callable[[Any], Any]) -> dict[str, Any]:
    """One published problem, its age re-based and its staleness re-judged at the export.

    An input the publication called stale stays stale, its age only grows; one
    whose age now passes its own limit joins it.
    """
    entry = {**problem, "age_minutes": aged(problem.get("age_minutes"))}
    return {**entry, "problem": "stale"} if _over_age(entry) else entry


def _aged_problems(problems: list[Any], aged: Callable[[Any], Any]) -> list[Any]:
    """Every published problem re-based and re-judged, non-mappings left as found."""
    return [
        _aged_problem(problem, aged) if isinstance(problem, Mapping) else problem
        for problem in problems
    ]


def _judged_inputs(inputs: Mapping[str, Any], entries: list[Any]) -> dict[str, Any]:
    """The published watchdog keys re-judged at the export, from the re-based entries.

    ``stale_inputs`` is the publication's own verdict plus every input whose
    re-based age has passed its published limit; an input it already held keeps
    its place. ``missing`` is the reader's rule -- a failing reading with an
    entity behind it that is not stale -- so a class ``stale`` entry is counted
    once, by ``stale`` alone. ``problem_messages`` and ``input_health`` are
    rendered from those same entries and sets, so one payload states one age.
    """
    over_age = {entry.get("input") for entry in entries if _over_age(entry)}
    stale = {key for key in (inputs.get("stale_inputs") or []) if isinstance(key, str)}
    stale.update(over_age)
    missing = {
        entry.get("input") for entry in entries
        if entry.get("entity_id") and entry.get("input") not in stale
        and entry.get("problem") != "stale"
    }
    return {
        "input_problems": entries,
        "stale_inputs": sorted(stale),
        "problem_messages": [
            describe_problem(entry) for entry in entries if entry.get("entity_id")
        ],
        "input_health": health_summary(stale, missing),
    }


def _inputs_at(data: Mapping[str, Any], now: datetime) -> dict[str, Any]:
    """The input watchdog's keys, each age re-based from ``input_ages_at`` to ``now``.

    With no read instant, or one ahead of ``now``, the ages stay as published.

    An age is half a field. ``problem_messages`` renders a second, and
    ``input_health`` / ``stale_inputs`` are verdicts about a third. Re-basing
    only the numbers let one payload state a 20-minute age in the message and
    a 60-minute age beside it, with an age twice its own ``max_age_minutes``
    still reported healthy (#2873's fix review). So every age-bearing field
    and both verdicts are judged at ``now`` -- the export the rest of this
    module dates its ages at (the module docstring) -- and no third time base
    is invented. Staleness is the one class the export can re-judge, being
    this age against this limit with both published (:func:`_over_age`).
    """
    inputs = {key: data[key] for key in INPUT_KEYS if key in data}
    elapsed = stored_age_seconds(data.get("input_ages_at"), now)
    if elapsed is None:
        return inputs

    def aged(minutes: Any) -> Any:
        return minutes if (age := typed_number(minutes)) is None else round(age + elapsed / 60.0, 1)

    if isinstance(ages := inputs.get("input_ages_minutes"), Mapping):
        inputs["input_ages_minutes"] = {key: aged(age) for key, age in ages.items()}
    if isinstance(problems := inputs.get("input_problems"), list):
        judged = _judged_inputs(inputs, _aged_problems(problems, aged))
        inputs.update({
            key: value for key, value in judged.items() if key in inputs
        })
    return inputs


def _plan_summary(
    data: Mapping[str, Any], now: datetime, stale_limit: float | None = None
) -> dict[str, Any]:
    """What the current plan is, in counts and totals: no per-step series.

    Its age is measured at ``now``, the export, not copied from the payload,
    and so is ``plan_stale`` wherever the export can date the plan and the
    coordinator's limit is readable; a plan the export cannot date keeps the
    verdict it was published with.
    """
    age = stored_age_seconds(data.get("last_optimization"), now)
    stale = (data.get("plan_stale") if stale_limit is None or age is None
             else age / 60.0 > stale_limit)

    def channel(plan: Any) -> dict[str, Any]:
        plan = plan if isinstance(plan, Mapping) else {}
        return {
            "steps": len(plan_rows.horizon_of(data).get("t") or []),
            "slots": len(plan.get("slots") or []),
            "total_energy_kwh": plan.get("total_energy_kwh"),
            "total_cost": plan.get("total_cost"),
            "active_now": plan.get("active_now"),
        }

    return {
        **{
            key: data.get(key)
            for key in (
                "mode",
                "optimization_status",
                "last_optimization",
                "next_optimization",
                "current_action",
            )
        },
        "plan_stale": stale,
        "plan_age_minutes": round(age / 60.0, 1) if age is not None else None,
        "space": channel(data.get("space_plan")),
        "dhw": channel(data.get("dhw_plan")),
    }


def _published_sections(coord: Any, now: datetime) -> dict[str, Any]:
    """The last cycle as the entities saw it: diagnosis, inputs, plan, learning."""
    data = getattr(coord, "data", None)
    data = data if isinstance(data, Mapping) else {}
    insight = data.get("insight")
    return {
        "last_diagnosis": (
            insight.get("last_diagnosis") if isinstance(insight, Mapping) else None
        ),
        "inputs": _inputs_at(data, now),
        "plan": _plan_summary(
            data, now, plan_stale_limit_minutes(getattr(coord, "effective_config", None))
        ),
        "learning": {key: data[key] for key in LearningView.__annotations__ if key in data},
    }


def redacted_published_sections(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, now: datetime
) -> dict[str, Any]:
    """Published coordinator sections filtered through diagnostics redaction."""
    coord = getattr(entry, "runtime_data", None)
    home = {"latitude": hass.config.latitude, "longitude": hass.config.longitude}
    return redacted(_published_sections(coord, now), [dict(entry.data), dict(entry.options), home])



def config_view(
    data: Mapping[str, Any], options: Mapping[str, Any]
) -> dict[str, Any]:
    """The live config, the setup data under it, and what options changed."""
    return {
        "config": {**data, **options},
        "config_setup": dict(data),
        "config_overridden_by_options": sorted(
            k for k in options if k not in data or options[k] != data[k]
        ),
    }


def _coordinator_snapshot(coord: HeatPumpOptimizerCoordinator) -> dict[str, Any]:
    """The runtime state a bug report actually needs.

    Deliberately small and plain: the learners' own summary() dictionaries,
    the outage latches and the staleness flags -- the things that explain
    WHY a plan looks wrong -- without the 200-key published payload
    (reproducible from the entities) or any trajectory array (large, and
    derivable). The counters and learner summaries arrive through the
    coordinator's published ``diagnostics_state`` view (#1739); a
    coordinator that cannot produce one (a duck-typed harness) reports the
    fields as ``None``, exactly as the per-field ``getattr`` fallbacks did.
    """
    try:
        state: CoordinatorDiagnostics | None = coord.diagnostics_state()
    except Exception:  # noqa: BLE001 -- diagnostics never breaks
        _LOGGER.debug("Diagnostics state unavailable", exc_info=True)
        state = None
    snap: dict[str, Any] = {
        "mode": state.mode if state else None,
        "tibber_outage_cycles": state.tibber_outage_cycles if state else None,
        "tibber_reauth_started": state.tibber_reauth_started if state else None,
        "weather_stale_hours": coord.weather_stale_hours()
        if hasattr(coord, "weather_stale_hours")
        else None,
        "optimization_running": getattr(coord, "optimization_running", None),
        "solve_failures": state.solve_failures if state else None,
        CONF_COP_SCALE: state.cop_scale if state else None,
        "cop_samples": state.cop_samples if state else None,
        "house_heat_loss_scale": state.house_heat_loss_scale if state else None,
        "last_update_success": bool(
            getattr(coord, "last_update_success", False)
        ),
    }
    if state:
        snap.update(state.learner_summaries)
    snap.update({key: _never_breaks(view, coord) for key, view in _VIEWS})
    if room_record.record_of(coord) is not None:  # only an install with a room list keeps one (#3616)
        snap["room_history"] = _never_breaks(room_record.report_of, coord)
    return snap


def _never_breaks(view: Callable[[Any], Any], coord: Any) -> Any:
    """One module's view, or ``"unavailable"``: diagnostics never breaks."""
    try:
        return view(coord)
    except Exception:  # noqa: BLE001 -- diagnostics never breaks
        _LOGGER.debug("Diagnostics view %s unavailable", view, exc_info=True)
        return "unavailable"


#: Each module's own ``diagnostics_view``, one ``(key, view)`` row per module.
#: A row reads the coordinator's public views and hands its module values.
def _solve_pace_view(coord: Any) -> dict[str, Any]:
    """The entry's solve pace and last solve's work figures (``work_budget``, ``work_spent``, ``work_dropped``)."""
    gate = solve_gate.peek(coord)
    if gate is None:
        return {"work_budget": None, "work_spent": 0.0, "work_dropped": {}, "refused": None, "shortened": 0, "pace": {}}
    return {
        "work_budget": gate.work_budget,
        "work_spent": gate.work_spent,
        "work_dropped": dict(gate.work_dropped),
        "refused": gate.refused or None,
        "shortened": gate.shortened,
        "pace": gate.pace._asdict(),
    }


_VIEWS: tuple[tuple[str, Callable[[Any], Any]], ...] = (
    ("pump_duty", pump_arbiter.diagnostics_view),
    ("solve_pace", _solve_pace_view),
    ("early_cutoff", lambda c: early_cutoff.diagnostics_view(early_cutoff.state_for(c))),
    ("fault_hold", lambda c: fault_hold.diagnostics_view(c.entry)),
    ("frost_hold", lambda c: frost_hold.diagnostics_view(pump_arbiter.state_for(c), c.arbiter_inputs())),
    ("swap_passes", lambda c: flow_anchor.diagnostics_view(pump_arbiter.state_for(c).swaps)),
    ("draw_range", lambda c: draw_range.diagnostics_view(
        c.accuracy.draw, c.thermal_params,
        probe_install(c.arbiter_inputs().config), dt_util.utcnow().timestamp())),
    # Why the observed-COP sensor has nothing yet: it is unavailable then, and
    # Home Assistant hides an unavailable entity's attributes.
    ("cop_learner", lambda c: accuracy.diagnostics_view(c.measured_cop, c.thermal_params, c.accuracy.draw)),
    # What the emitters behind a valve were found to take, and why that stands still.
    ("emitters", lambda c: c._learned.emitter_diagnostics()),
    # The pump's fault codes, start and end: null with no fault source configured.
    ("fault_log", lambda c: fault_log.diagnostics_view(c.entry)),
    # #3862: the switch as held, and whether it lifts the block (False with detection off).
    ("external_heat_block_ignore", lambda c: {
        "switch_on": boost.extheat_block_ignored(c),
        "block_ignored": bool(((c.data or {}).get("external_heat") or {}).get("block_ignored")),
    }),
)


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry
) -> dict[str, Any]:
    """Return diagnostics for a config entry."""
    now = dt_util.utcnow()
    coord = entry.runtime_data if hasattr(entry, "runtime_data") else None
    snapshot = _coordinator_snapshot(coord) if coord else None
    collector = debugger.collector_for(coord) if coord else None
    # Both passes run over the whole payload rather than over ``entry.data``
    # alone, so a coordinate or a credential that a future coordinator
    # summary starts carrying is covered without a second decision here --
    # the debug bundle's payload snapshots and store documents included. The
    # value pass then finds what they removed under any other key.
    sources = [dict(entry.data), dict(entry.options)]

    def redact(payload: dict[str, Any]) -> dict[str, Any]:
        return redacted(payload, sources)

    # Every key but the debug bundle, redacted first: the passes are idempotent,
    # so the last one over the whole file cannot grow what is measured here.
    sections = redact({
        "exported_at": now.isoformat(),
        "entry": {
            "version": entry.version,
            "options_keys": sorted(entry.options.keys()),
        },
        **config_view(entry.data, entry.options),
        "coordinator": snapshot,
        # The heat-curve entity arm and its off restore.
        "heat_curve": heat_curve.diagnostics(entry, coord.effective_config) if coord is not None else None,
        **_published_sections(coord, now),
        "domain": DOMAIN,
    })
    if collector is None:
        return {**sections, "debug": None}
    # #1940: the bundle is cut, and then judged, against the cap less what the
    # other sections measure; a week still too large to inline is its summary.
    limit = debugger.INLINE_CAP_BYTES - debugger.rest_bytes(sections)
    bundle = debugger.capped(
        await collector.async_bundle(coord, snapshot, entry, limit),
        f"{DOMAIN}_{entry.entry_id}_debug", limit,
    )
    return redact({**sections, "debug": bundle})
