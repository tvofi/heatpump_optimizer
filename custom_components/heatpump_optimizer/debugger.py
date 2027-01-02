"""The debug collector: a week of what the install saw and did (R9-DBG-1, #1939).

An owner who turns on the learning page's debug-collection option gets an
``hpo-debug/3`` bundle in Home Assistant's own Download diagnostics: one slim
row per published payload, one whole payload a day, and this entry's own store
documents -- what a maintainer needs to see a week the owner says went wrong.
Like the notifier it listens to the coordinator's updates, so the coordinator
carries no line of it; the solve's wall time is the span between the two
listener calls the coordinator makes when ``optimization_running`` flips.

The ring is a store of its own, saved once an hour and flushed at unload, so a
reload mid-week keeps every row. The collection stops itself after seven days
and stays final until it is started again; turning the option off deletes it.

Ending it -- the seven days, the stop action or the finalize button -- runs the
pre-study's five self-tests once (#1940): read-only, no actuation, no network,
fifteen minutes between them at most. Their results are saved with the ring and
ride the bundle's manifest. Download diagnostics carries the bundle inline while
the download stays within ``INLINE_CAP_BYTES`` and, past it, the manifest and
where the ring is stored.

The bundle's replay half (#2271) is an ``hpo-replay/1`` document built at
download time: the collection's own window, at most ``REPLAY_SPAN``, read
through the recorder's history API in the recorder's executor, through the one
allowlist and sanitiser ``tools/replay/export.py`` uses (``replay_doc``). A
household member's or calendar entity is left out of it, as diagnostics redacts
their ids (``PRIVATE_ENTITY_ID``).
A window too large for the inline cap gives way to the newest shorter one that
fits (``REPLAY_SPANS``); the manifest says which ran, or why there is none.

The minute trace (R10-DRAW-MAP-EVIDENCE part F) is what the replay half cannot
carry for a whole week: once a minute, each input the entry maps (household
members and calendars left out) and, where the arbiter publishes one, its pass record, one
text column per config key per day, an empty cell when unchanged. A number
leaves at two decimals, the replay half's coordinate precision; text only from
an on/off or selector entity, and only as ``replay_doc.text_ok`` passes it. It
rides inside the payload both diagnostics passes walk, so a value they redact
becomes a cell a reader decodes as a flagged gap. Version 2 adds it, a load and
close row per collector lifetime, and each cycle row's learner freeze and input
verdict; version 3 adds ``issued_forecasts``, the exogenous price and weather
horizon encoded per committed solve (``issued_forecasts.py``); the manifest names
each section's version and what the inline cap cut (``fit_download``).
"""
from __future__ import annotations

import asyncio
import dataclasses
import inspect
import json
import logging
import math
import statistics
import time
from bisect import bisect_right
from collections.abc import Callable, Coroutine, Iterator, Mapping
from datetime import date, datetime, timedelta
from functools import partial
from operator import itemgetter
from pathlib import Path
from typing import TYPE_CHECKING, Any
from weakref import WeakKeyDictionary

from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.util import dt as dt_util

from . import const, issued_forecasts, pump_arbiter, replay_doc, setup_history
from . import solve_gate
from .accuracy import AccuracyTracker
from .const import (
    CONF_DEBUG_COLLECT, DEFAULT_DEBUG_COLLECT, DOMAIN, LOCATION_KEYS, PRIVATE_ENTITY_ID,
    finite_float,
)
from .drift import stored_age_seconds, stored_instant, utc_elapsed_seconds, utc_instant, utc_shift
from .issued_forecasts import TRACE_GAP

if TYPE_CHECKING:
    from .coordinator import HeatPumpOptimizerConfigEntry
from .store import QuarantiningStore, load_mapping, quarantines, save_held
from .store_schema import DOMAINS, admitted, off_domain

DEBUG_STORE_VERSION = 1
BUNDLE_SCHEMA = "hpo-debug/3"
#: Each section's own shape version, so a reader can refuse one it does not
#: know while reading the rest. Version 2 rows carry the freeze and the verdict,
#: version 3 the cycle they belong to. A version 2 replay half says when a sensor last
#: reported and what a select offers, and keeps the settings written in a grammar.
SECTION_VERSIONS = {"cycle_rows": 3, "payload_snapshots": 1, "stores": 1, "replay": 2,
                    "trace": 1, "lifecycle": 1, "diagnostics": 1,
                    "issued_forecasts": issued_forecasts.SECTION_VERSION}
COLLECT_SPAN = timedelta(days=7)
SAVE_EVERY = timedelta(hours=1)
SNAPSHOT_EVERY = timedelta(days=1)
DEBUG_ACTIONS = ("start", "stop", "status")
#: The owner's ceiling over all the self-tests together (pre-study section 4).
SELF_TEST_BUDGET = timedelta(minutes=15)
#: The largest diagnostics download that carries the bundle inline (pre-study
#: section 3, "8 MB"). Home Assistant writes the download as
#: ``json.dumps(..., indent=2)`` with the entry's payload under ``data``, so the
#: bundle is measured that way, at that depth (``download_bytes``), and
#: ``DOWNLOAD_HEADROOM_BYTES`` stands for what is not measured: Home Assistant's
#: own system and custom-component sections, and what redaction adds to the
#: bundle. This entry's other keys are measured (``rest_bytes``) and taken off
#: the cap before the bundle is cut to it.
INLINE_CAP_BYTES = 8 * 1024 * 1024
DOWNLOAD_HEADROOM_BYTES = 256 * 1024
#: The replay half's window, newest first: the collection's week, then the
#: shorter ones tried when it does not fit the inline cap (#2271).
REPLAY_SPAN = COLLECT_SPAN
REPLAY_SPANS = (REPLAY_SPAN, timedelta(days=3), timedelta(days=1), timedelta(hours=6))
TRACE_EVERY = timedelta(minutes=1)
#: The domains whose text states the trace keeps; every other text is a gap.
TRACE_TEXT_DOMAINS = frozenset({"select", "input_select", "switch", "input_boolean",
                                "binary_sensor"})
_TRACE_WORDS = frozenset({"unavailable", "unknown"})
#: A pass record's columns are prefixed so no config key can collide with one.
#: No trace key holds a dot, so none is spelled like an entity id.
ARBITER_PREFIX = "arbiter/"
#: Why a traced week has no arbiter column: the record exists only on a flow
#: set-point install, from its first pass under Control.
_ARBITER_ABSENT = "absent: no arbitration pass under Control on a flow set-point install"
#: A reload storm cannot grow the lifecycle rows past this; the newest are kept.
LIFECYCLE_ROWS = 500
_INPUTS = ("indoor_temp", "outdoor_temp", "dhw_temp")
_HEALTH = ("problem_inputs", "input_ages_minutes", "learners_frozen")

#: Keyed by the coordinator, as ``pump_arbiter`` keeps its state: the
#: collector holds no reference back, or the entry would never be freed.
_COLLECTORS: WeakKeyDictionary[Any, DebugCollector] = WeakKeyDictionary()

_IDLE = {"active": False, "final": False, "rows": 0, "bytes": 0, "started_at": None}


_LOGGER = logging.getLogger(__name__)


def _store(hass: HomeAssistant, entry_id: str) -> QuarantiningStore[dict[str, Any]]:
    return QuarantiningStore(hass, DEBUG_STORE_VERSION, f"{DOMAIN}_{entry_id}_debug")


def store_keys(entry_id: str) -> dict[str, str]:
    """``DOMAINS`` name -> this entry's store key, the debug ring's own excluded."""
    return {name: f"{DOMAIN}_{entry_id}_{name}" for name in DOMAINS if name != "debug"}


def _wire(value: Any) -> Any:
    """The JSON form of what a payload carries that JSON has no type for."""
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, (set, frozenset, tuple)):
        return list(value)
    return str(value)


def _finite(value: Any) -> Any:
    """Replace non-finite floats with None recursively so JSON stays strict (#4466)."""
    if isinstance(value, float):
        return finite_float(value)
    if isinstance(value, Mapping):
        return {k: _finite(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set, frozenset)):
        return [_finite(v) for v in value]
    return value


def _dumps(value: Any) -> str:
    return json.dumps(_finite(value), default=_wire, allow_nan=False)


def _cycle(data: Any) -> Any:
    """The planning cycle a payload belongs to: when its inputs were read."""
    return _aware(data.get("input_ages_at")) if isinstance(data, dict) else None


def cycle_row(
    coordinator: Any, data: Any, now: datetime, solve_wall_ms: float | None
) -> dict[str, Any]:
    """The pre-study's slim row for one published payload; absent fields are omitted."""
    action = data.get("current_action") or {}
    samples = coordinator.accuracy.samples
    gate = solve_gate.peek(coordinator)
    row = {
        "t": now.isoformat(),
        # When this cycle read its inputs: it publishes again for each pump pass (D15-s3-08).
        "cycle": _cycle(data),
        "mode": data.get("mode"),
        "action_mode": action.get("mode"),
        "action_kw": action.get("power"),
        "heat_pump_on": action.get("heat_pump_on"),
        "solve_wall_ms": solve_wall_ms,
        "payload_solve_time_ms": data.get("solve_time_ms"),
        "work_budget": gate.work_budget if gate is not None else None,
        "work_spent": (gate.work_spent or None) if gate is not None else None,
        "work_dropped": (dict(gate.work_dropped) or None) if gate is not None else None,
        "solve_failures": coordinator.solve_failures,
        "prices_rows": coordinator.price_rows,
        "weather_stale_h": data.get("weather_forecast_stale_hours"),
        "indoor_temp": data.get("indoor_temperature"),
        "outdoor_temp": data.get("outdoor_temperature"),
        "dhw_temp": data.get("dhw_temperature"),
        "accuracy_sample": samples[-1].as_dict() if samples else None,
        # D15 M7: whether the learners were frozen this cycle, why, and the
        # input watchdog's verdict, as the payload published them.
        "learners_frozen": data.get("learners_frozen"),
        "freeze_reason": data.get("learner_freeze_reason"),
        "input_health": data.get("input_health"),
        # The release that wrote the row (#2209's forward-carry): attribution
        # by the gap a restart leaves needs no inference from it.
        "version": coordinator.integration_version,
    }
    return {key: value for key, value in row.items() if value is not None}


def _aware(raw: Any) -> str | None:
    """A stored instant as aware text, or ``None`` when it does not parse.

    The domain accepts a naive stamp (it parses), and a loader that keeps that
    text installs a naive instant the next ``now - stamp`` cannot subtract.
    """
    when = stored_instant(raw)
    return None if when is None else when.isoformat()


def _repair(item: dict[str, Any], field: str, needs: frozenset[str] | set[str]) -> dict[str, Any] | None:
    """``item`` inside its domain, instants rewritten aware; ``None`` when it is not.

    A sample that is not a sample dict is the same refusal as a row outside
    its domain. The stamp is stored aware so a naive one cannot reach a
    subtraction against ``now``.
    """
    if not needs <= item.keys() or not admitted("debug", {field: [item]}):
        return None
    stamp = _aware(item.get("t"))
    if stamp is None:
        return None
    fixed = {**item, "t": stamp}
    sample = fixed.get("accuracy_sample")
    if sample is None:
        return fixed
    if not isinstance(sample, dict):
        return None
    sample_t = _aware(sample.get("t"))
    if sample_t is None:
        return None
    fixed["accuracy_sample"] = {**sample, "t": sample_t}
    return fixed


def _kept(
    raw: dict[str, Any], field: str, needs: frozenset[str] | set[str] = frozenset(),
    repair: Callable[[Any], dict[str, Any] | None] | None = None,
) -> list[dict[str, Any]]:
    """The stored items of ``field``; each bad one dropped alone."""
    repair = repair or partial(_repair, field=field, needs=needs)
    items = raw.get(field)
    return [
        fixed for item in items
        if isinstance(item, dict) and (fixed := repair(item)) is not None
    ] if isinstance(items, list) else []


def _read_stores(folder: Path, keys: list[str]) -> dict[str, tuple[Any, Any]]:
    """``key -> (version, data)`` of each store document on disk (executor)."""
    found: dict[str, tuple[Any, Any]] = {}
    for key in keys:
        try:
            text = (folder / key).read_text(encoding="utf-8")
        except (OSError, ValueError) as err:
            _LOGGER.debug("Store %s not read for the bundle: %s", key, err)
            continue
        doc = _parsed(text)
        if isinstance(doc, dict):
            found[key] = (doc.get("version"), doc.get("data"))
    return found


def _parsed(text: str) -> Any:
    try:
        return _finite(json.loads(text))
    except (ValueError, RecursionError):
        return None


# -- the minute trace (part F): one column per config key, one block per day --
def trace_columns(config: Mapping[str, Any]) -> dict[str, str]:
    """Column key -> entity id for every value of ``config`` spelled as an entity id:
    its config key, ``key[i]`` inside a list, ``key/sub`` inside a mapping. A household
    member or a calendar is never one (``_public``), so no column reads either."""
    out: dict[str, str] = {}

    def walk(node: Any, key: str) -> None:
        if isinstance(node, str) and replay_doc.ENTITY_ID.match(node):
            out[key] = node
        elif isinstance(node, Mapping):
            for sub, value in node.items():
                walk(value, f"{key}/{sub}" if key else str(sub))
        elif isinstance(node, list):
            for index, value in enumerate(node):
                walk(value, f"{key}[{index}]")

    walk(_public(dict(config)), "")
    return out


def _trace_number(number: float) -> str:
    """At most two decimals (``replay_doc.MAX_COORDINATE_DECIMALS``), no trailing ``.0``."""
    if not math.isfinite(number):
        return TRACE_GAP
    text = repr(round(number, replay_doc.MAX_COORDINATE_DECIMALS) + 0.0)
    return text[:-2] if text.endswith(".0") else text


def _trace_text(text: str) -> str:
    """``text`` when it may leave the install as a cell, else a gap: the export's
    value rule, which also refuses a comma, the cell separator."""
    ok = text and replay_doc.text_ok(text) and not PRIVATE_ENTITY_ID.search(text)
    return text if ok else TRACE_GAP


def trace_cell(entity_id: str, state: str | None) -> str:
    """One minute's cell for ``entity_id`` reading ``state`` (``None``: no state)."""
    if state is None:
        return TRACE_GAP
    try:
        return _trace_number(float(state))
    except ValueError:
        pass
    if state in _TRACE_WORDS:
        return state
    return _trace_text(state) if entity_id.partition(".")[0] in TRACE_TEXT_DOMAINS else TRACE_GAP


def arbiter_cells(record: Any) -> dict[str, str]:
    """A pass record (a mapping or a dataclass instance) as prefixed cells; none for
    anything else, and the manifest then says the arbiter column is absent."""
    if dataclasses.is_dataclass(record) and not isinstance(record, type):
        record = dataclasses.asdict(record)
    if not isinstance(record, Mapping):
        return {}
    return {f"{ARBITER_PREFIX}{name}": _arbiter_cell(value) for name, value in record.items()}


def _arbiter_cell(value: Any) -> str:
    """A number (a flag reads 1 or 0) as ``_trace_number``, text as ``_trace_text``."""
    if isinstance(value, (int, float)):
        return _trace_number(float(value))
    return _trace_text(value) if isinstance(value, str) else TRACE_GAP


def trace_open(minute: datetime) -> dict[str, Any]:
    """An empty block starting at ``minute``; each block decodes alone."""
    return {"start": minute, "at": None, "n": 0, "gap": [], "cols": {}, "last": {}}


def trace_add(block: dict[str, Any], minute: datetime, cells: Mapping[str, str]) -> bool:
    """Append one minute; ``False`` when ``minute`` belongs to the next UTC day.

    A minute already written is skipped. The gap cell is the minutes skipped
    since the previous sample, empty for none, and ``0`` for the first (a
    stored text is never empty). A column new to the block is
    a gap until its first reading; one gone from it reads a gap from then on.
    """
    if minute.date() != block["start"].date():
        return False
    at = block["at"]
    if at is not None and utc_instant(minute) <= utc_instant(at):
        return True
    block["gap"].append("0" if at is None else str(int(utc_elapsed_seconds(minute, at) / TRACE_EVERY.total_seconds()) - 1 or ""))
    cols, last = block["cols"], block["last"]
    for key in cols.keys() | cells.keys():
        if key not in cols:
            cols[key] = [TRACE_GAP] + [""] * (block["n"] - 1) if block["n"] else []
            last[key] = TRACE_GAP if block["n"] else None
        cell = cells.get(key, TRACE_GAP)
        cols[key].append("" if cell == last[key] else cell)
        last[key] = cell
    block["at"], block["n"] = minute, block["n"] + 1
    return True


def trace_encode(block: dict[str, Any]) -> dict[str, Any]:
    """A block as stored and downloaded: one comma-joined string per column."""
    start = block["start"]
    return {"start": start.isoformat() if isinstance(start, datetime) else start,
            "n": block["n"], "gap": ",".join(block["gap"]),
            "cols": {key: ",".join(cells) for key, cells in sorted(block["cols"].items())}}


def _block_span(block: dict[str, Any]) -> tuple[datetime, datetime, int] | None:
    """The block's first and last sampled minute and its count, from its start, count
    and gap cells; ``None`` for a start that does not read."""
    start = stored_instant(block.get("start"))
    if start is None:
        return None
    skipped = sum(int(cell) for cell in block["gap"].split(",") if cell.isdigit())
    return start, utc_shift(start, TRACE_EVERY * (block["n"] - 1 + skipped)), block["n"]


def trace_summary(blocks: list[dict[str, Any]]) -> dict[str, Any]:
    """The manifest's account of the trace: its first minute, the minutes it holds,
    the minutes between its first and last that it does not, and its columns."""
    spans = [span for span in map(_block_span, blocks) if span is not None]
    minutes = sum(n for _f, _l, n in spans)
    keys = sorted({key for b in blocks for key in b["cols"]})
    if not spans:
        return {"first_minute": None, "minutes": 0, "missing_minutes": 0, "columns": [],
                "arbiter": "absent: no minute was traced"}
    first = min((f for f, _l, _n in spans), key=utc_instant)
    last = max((l for _f, l, _n in spans), key=utc_instant)
    arbiter = any(key.startswith(ARBITER_PREFIX) for key in keys)
    return {
        "first_minute": first.isoformat(), "minutes": minutes,
        "missing_minutes": int(utc_elapsed_seconds(last, first) / TRACE_EVERY.total_seconds()) + 1 - minutes, "columns": keys,
        "arbiter": "present" if arbiter else _ARBITER_ABSENT,
    }


def _blocks(raw: dict[str, Any]) -> list[dict[str, Any]]:
    """The stored trace blocks inside their domain, each bad one dropped alone."""
    items = raw.get("trace")
    return [
        {**item, "start": start.isoformat()} for item in (items if isinstance(items, list) else ())
        if isinstance(item, dict) and {"start", "n", "gap", "cols"} <= item.keys()
        and admitted("debug", {"trace": [item]}) and item["n"] > 0
        and (start := stored_instant(item["start"])) is not None
    ]


# -- the self-tests (pre-study section 4); each reads, none actuates -----------
def store_report(stores: dict[str, tuple[Any, Any]]) -> dict[str, Any]:
    """Per store document: its fields off their declared domain, and whether the
    quarantine would scrub a leaf of it on the next load."""
    report = {}
    for key, (version, data) in stores.items():
        off = list(dict.fromkeys(off_domain(key, data)))
        report[key] = {"version": version, "off_domain": off[:10], "off_count": len(off),
                       "quarantined": quarantines(data)}
    return report


def accuracy_report(document: Any, live: AccuracyTracker) -> dict[str, Any]:
    """The monitor re-derived from the accuracy store's window beside the live deque's."""
    stored = document.get("accuracy") if isinstance(document, dict) else None
    restored = AccuracyTracker.from_dict(stored if isinstance(stored, dict) else None)
    raw = stored.get("samples") if isinstance(stored, dict) else None
    return {
        "window": "the store keeps the newest 192 samples; the live tracker more",
        "stored_samples": len(raw) if isinstance(raw, list) else 0,
        "restored_samples": len(restored.samples),
        "store": _monitor(restored),
        "live": _monitor(live),
    }


def _monitor(tracker: AccuracyTracker) -> dict[str, Any]:
    summary = tracker.summary()
    return {"samples": summary["samples"], "temperature_bias": summary["temperature_bias"],
            "temperature_mae": summary["temperature_mae"], "trust": summary["trust"]}


def spread(values: list[float]) -> dict[str, Any] | None:
    if not values:
        return None
    return {"n": len(values), "min": min(values), "median": statistics.median(values),
            "max": max(values)}


def _longest_flat(values: list[Any]) -> int:
    """The longest run of one unchanged reading: a sensor that stopped updating."""
    longest = run = 0
    previous: Any = object()
    for value in values:
        run = run + 1 if value == previous else 1
        longest, previous = max(longest, run), value
    return longest


def sensor_sanity(rows: list[dict[str, Any]], data: Any) -> dict[str, Any]:
    """Per input, by planning cycle (``cycles_of``): readings missing and its longest unchanged
    run; and the live health view."""
    rows, out = cycles_of(rows), {}
    for field in _INPUTS:
        present = [row[field] for row in rows if field in row]
        out[field] = {"missing": len(rows) - len(present), "range": spread(present),
                      "longest_flat": _longest_flat(present)}
    view = data if isinstance(data, dict) else {}
    out["now"] = {key: view.get(key) for key in _HEALTH}
    return out


def cycles_of(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """The first row of each planning cycle: one naming the cycle of the row before it is
    that cycle published again. A row naming none (an older release's) is a cycle."""
    return [row for before, row in zip([{}, *rows], rows)
            if row.get("cycle") is None or row["cycle"] != before.get("cycle")]


def feed_health(
    rows: list[dict[str, Any]], outage_cycles: int | None = None
) -> dict[str, Any]:
    """Whether a feed starved the week: price rows, forecast staleness, solve
    failures, the holes the ring itself shows, and the outage streak it ended in.

    A failed fetch publishes no payload, so it adds no row: the silence of the
    feed is in the stamps, where every counter here reads clean, and the
    coordinator's own streak resets the moment the feed recovers. Both halves
    are needed, and neither is derivable from the other. Counted per planning
    cycle (``cycles_of``), however often each published.
    """
    rows = cycles_of(rows)
    stale = [row["weather_stale_h"] for row in rows if "weather_stale_h" in row]
    failures = [row.get("solve_failures", 0) for row in rows]
    stamps = [seen for row in rows if (seen := stored_instant(row.get("t"))) is not None]
    return {
        "cycles": len(rows),
        "no_prices": sum(1 for row in rows if not row.get("prices_rows")),
        "weather_stale_cycles": sum(1 for hours in stale if hours > 0),
        "weather_stale_h_max": max(stale, default=None),
        "solve_failures_added": max(failures) - min(failures) if failures else 0,
        "row_gaps_h": spread([
            utc_elapsed_seconds(later, earlier) / 3600.0
            for earlier, later in zip(stamps, stamps[1:])
        ]),
        "tibber_outage_cycles": outage_cycles,
    }


def collection_window(rows: list[dict[str, Any]], now: datetime) -> dict[str, Any]:
    """What the rows themselves cover, and how old the newest is at ``now`` (#2814).

    A finished collection stays as it ended until it is started again, so its
    rows can be days older than the download that carries them; the manifest's
    ``days`` is the configured length, not what the rows span.
    """
    stamps = [seen for row in rows if (seen := stored_instant(row.get("t"))) is not None]
    if not stamps:
        return {"first_row_at": None, "last_row_at": None, "span_hours": None, "age_hours": None}
    first, last = min(stamps), max(stamps)
    age = stored_age_seconds(last, now)
    return {
        "first_row_at": first.isoformat(),
        "last_row_at": last.isoformat(),
        "span_hours": round(utc_elapsed_seconds(last, first) / 3600.0, 1),
        "age_hours": round(age / 3600.0, 1) if age is not None else None,
    }


async def _solver_smoke(coordinator: Any, rows: list[dict[str, Any]]) -> dict[str, Any]:
    """One what-if solve with no override, which the live plan should equal.

    ``week_solve_ms`` spreads the rows where a solve ran: the not-run publish
    after a restart (``unsolved_payload``) carries ``solve_time_ms`` 0,
    an inert value and never a duration (D15-s3-01), so a row whose recorded
    time is not positive is left out. A cycle that published twice solved once.
    """
    began = time.monotonic()
    result = await coordinator.async_simulate({}, limited=False)
    return {
        "wall_ms": round((time.monotonic() - began) * 1000.0, 1),
        "error": result.get("error"),
        "cost_delta": result.get("cost_delta"),
        "week_solve_ms": spread(
            [row["payload_solve_time_ms"] for row in cycles_of(
                [row for row in rows if (row.get("payload_solve_time_ms") or 0) > 0])]),
    }


async def run_self_tests(
    checks: list[tuple[str, Callable[[], Any]]], budget: float
) -> dict[str, Any]:
    """Each check in turn inside what is left of ``budget`` seconds; one failing stops none.

    A check returns its result, or an awaitable of it; only an awaited one can
    be cut off at the budget.
    """
    deadline = time.monotonic() + budget
    out: dict[str, Any] = {}
    for name, check in checks:
        left = deadline - time.monotonic()
        if left <= 0:
            out[name] = {"skipped": "budget"}
            continue
        began = time.monotonic()
        try:
            async with asyncio.timeout(left):
                result = check()
                outcome = {"result": await result if inspect.isawaitable(result) else result}
        except TimeoutError:
            outcome = {"error": "timeout"}
        except Exception as err:  # noqa: BLE001 - one broken self-test must not hide the rest
            outcome = {"error": repr(err)}
        out[name] = {**outcome, "ms": round((time.monotonic() - began) * 1000.0, 1)}
    return out


def download_bytes(bundle: dict[str, Any]) -> int:
    """The bytes ``bundle`` takes in the diagnostics download, as that file writes it."""
    return len(json.dumps({"data": {"debug": bundle}}, indent=2, default=_wire).encode())


def rest_bytes(sections: Mapping[str, Any]) -> int:
    """The bytes the entry's other keys take in the download, measured as
    ``download_bytes`` measures the bundle: at their depth under ``data``, less
    the frame both share, so the two sum to the file before Home Assistant's
    own sections. ``debug`` is written last, as ``diagnostics`` writes it."""
    def frame(rest: Mapping[str, Any]) -> int:
        return len(json.dumps({"data": {**rest, "debug": None}}, indent=2, default=_wire).encode())
    return frame(sections) - frame({})


def capped(bundle: dict[str, Any], store_key: str, cap: int | None = None) -> dict[str, Any]:
    """``bundle`` when its download fits the inline cap; else its manifest and where
    the ring is stored."""
    limit = INLINE_CAP_BYTES if cap is None else cap
    size = download_bytes(bundle) + DOWNLOAD_HEADROOM_BYTES
    if size <= limit:
        return bundle
    return {"schema": bundle.get("schema"), "manifest": bundle.get("manifest"),
            "inline": False, "bytes": size, "cap_bytes": limit,
            "store_file": f".storage/{store_key}"}


# -- the replay half (#2271): ``replay_doc``'s document from the recorder ------
def replay_window(started_at: datetime | None, now: datetime) -> tuple[datetime, datetime]:
    """The collection's own window, at most ``REPLAY_SPAN`` long and ending by ``now``."""
    end = now if started_at is None else min(now, utc_shift(started_at, COLLECT_SPAN), key=utc_instant)
    start = utc_shift(end, -REPLAY_SPAN)
    return (start if started_at is None else max(start, started_at, key=utc_instant)), end


def _public(node: Any) -> Any:
    """``node`` with every value naming a household member or a calendar, and every location
    key (``LOCATION_KEYS``), dropped, at any depth."""
    if isinstance(node, str):
        return None if PRIVATE_ENTITY_ID.search(node) else node
    if isinstance(node, dict):
        return {key: _public(value) for key, value in node.items() if key not in LOCATION_KEYS}
    if isinstance(node, list):
        return [item for item in map(_public, node) if item is not None]
    return node


def registry_rows(registry: Any) -> list[dict[str, Any]]:
    """The entity registry as the rows ``replay_doc`` reads, the export's shape."""
    return [{"entity_id": e.entity_id, "platform": e.platform, "unique_id": e.unique_id,
             "config_entry_id": e.config_entry_id, "translation_key": e.translation_key,
             "disabled_by": e.disabled_by} for e in registry.entities.values()]


def replay_entities(entry: dict[str, Any], registry: list[dict[str, Any]]) -> dict[str, Any]:
    """What the replay half reads for ``entry``: its configuration with no household
    member or calendar in it, the inputs that names, what it publishes, and the Tibber price
    sensors to choose from when it fetches its own prices."""
    data, options = _public(entry["data"]), _public(entry["options"])
    config = {**data, **options}
    tibber = config.get("price_source") != replay_doc.PRICE_SOURCE_ENTITY
    return {
        "entry": {**entry, "data": data, "options": options}, "stored": entry, "config": config,
        "inputs": replay_doc.mapped_entities(data) | replay_doc.mapped_entities(options),
        "published": sorted(r["entity_id"] for r in registry if r["platform"] == DOMAIN
                            and r["config_entry_id"] == entry["entry_id"]),
        "candidates": replay_doc.tibber_price_candidates(registry) if tibber else None,
    }


@dataclasses.dataclass(frozen=True)
class Recorded:
    """What the recorder holds of the mapped entities, and what it does not keep."""

    history: dict[str, list[Any]]
    #: Entity -> ``(written, last reported)`` of each change (``setup_history.async_reported``).
    reported: Mapping[str, list[tuple[datetime, datetime]]] = dataclasses.field(default_factory=dict)
    #: Entity -> its state now: the last report of the row in force, and a select's options.
    live: Mapping[str, Any] = dataclasses.field(default_factory=dict)

    def records(self, entity_id: str, start: datetime) -> list[tuple[str, Any, dict[str, Any], str | None]]:
        """``replay_doc.state_rows``' records: the state in force at ``start``, then every one after it."""
        states = self.history[entity_id]
        before = [s for s in states if s.last_updated < start]
        kept = before[-1:] + [s for s in states if s.last_updated >= start]
        return [(s.last_updated.isoformat(), s.state, dict(s.attributes),
                 at.isoformat() if (at := self._reported(entity_id, s, s is states[-1])) else None) for s in kept]

    def _reported(self, entity_id: str, state: Any, newest: bool) -> datetime | None:
        """When ``state`` was last reported, where that is after it was written. The recorder
        stamps the state opening a span at the span's start, so its row is the last one written by then."""
        reported = self.reported.get(entity_id, [])
        by_then = bisect_right(reported, state.last_updated, key=itemgetter(0))  # oldest first, as the recorder gives them
        live = self.live.get(entity_id)
        seen = [getattr(state, "last_reported", None), *(at for _, at in reported[by_then - 1:by_then])]
        if newest and live is not None and live.state == state.state and live.last_updated <= state.last_updated:
            seen.append(live.last_reported)
        latest = max(filter(None, seen), default=state.last_updated, key=utc_instant)
        return latest if latest > state.last_updated else None


def replay_document(
    wants: dict[str, Any], registry: list[dict[str, Any]], recorded: Recorded,
    window: tuple[datetime, datetime], time_zone: str, schema: int | None,
    conf: frozenset[str],
) -> dict[str, Any]:
    """The sealed ``hpo-replay/1`` document over ``window``, and under ``withheld`` the
    name of each setting, state and option list it does not carry whole; ``replay_doc.Refused`` when it may
    not leave the install."""
    start, end = window
    offered = {eid: state.attributes.get("options") for eid, state in recorded.live.items()}
    states = {eid: replay_doc.with_options(
        replay_doc.state_rows(recorded.records(eid, start)), offered.get(eid)) for eid in recorded.history}
    inputs, price = set(wants["inputs"]), None
    if wants["candidates"] is not None:
        price = replay_doc.choose_price_entity(
            wants["config"], registry,
            lambda eid: any(replay_doc.numeric(row[1]) for row in states.get(eid, ())))
        inputs.add(price)
    raw = replay_doc.document(
        time_zone=time_zone, window=(start.isoformat(), end.isoformat()),
        recorder_schema=schema, entry=wants["entry"], inputs=inputs,
        published=wants["published"], price_series_entity=price,
        states={eid: states.get(eid, []) for eid in sorted(inputs | set(wants["published"]))},
        conf=conf,
    )
    sealed = replay_doc.seal(raw, conf)
    return {**sealed, "withheld": {
        "settings": replay_doc.withheld(wants["stored"], sealed, conf), **replay_doc.unread(raw, sealed)}}


async def _async_history(
    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, start: datetime, end: datetime
) -> tuple[Callable[[datetime], dict[str, Any]] | None, str | None]:
    """The replay half's builder over the recorder's history, or why there is none."""
    if "recorder" not in hass.config.components:
        return None, "no recorder is set up"
    registry = registry_rows(er.async_get(hass))
    wants = replay_entities({
        "entry_id": entry.entry_id, "version": entry.version,
        "minor_version": entry.minor_version,
        "data": dict(entry.data), "options": dict(entry.options)}, registry)
    entity_ids = sorted(wants["inputs"] | set(wants["published"])
                        | set(wants["candidates"] or ()))
    try:
        history, schema = await setup_history.async_history(hass, start, end, entity_ids)
        reported = await setup_history.async_reported(hass, start, end, entity_ids)
    except Exception as err:  # noqa: BLE001 - diagnostics never breaks
        return None, _unread(err)
    live = {eid: state for eid in entity_ids if (state := hass.states.get(eid)) is not None}
    build = partial(replay_document, wants, registry, Recorded(history, reported, live),
                    time_zone=hass.config.time_zone, schema=schema,
                    conf=replay_doc.conf_keys(vars(const)))
    return (lambda since: build((since, end))), None


_OVER_CAP = "over the inline cap at every window tried"


def _unread(err: Exception) -> str:
    """Why the replay half is missing, by the error's class alone: its text can
    carry the entity ids the recorder was asked for, which the bundle masks."""
    return f"the recorder could not be read: {type(err).__name__}"


def _fits(bundle: dict[str, Any], limit: int) -> bool:
    return download_bytes(bundle) + DOWNLOAD_HEADROOM_BYTES <= limit


def _placed(base: dict[str, Any], doc: dict[str, Any] | None, ran: str | None,
            dropped: list[str]) -> dict[str, Any]:
    """``base`` carrying ``doc`` as its replay half (none: as it is), and the cuts made."""
    manifest = {**base["manifest"], "dropped": dropped, **({"replay": ran} if ran else {})}
    return {**base, **({"replay": doc} if doc is not None else {}), "manifest": manifest}


def _ran(doc: dict[str, Any]) -> str:
    return f"{doc['window']['start']} .. {doc['window']['end']}"


def _attempts(bundle: dict[str, Any], docs: list[dict[str, Any]]) -> Iterator[dict[str, Any]]:
    """Every download in the drop order, each cut deeper than the one before."""
    snaps = bundle["payload_snapshots"]
    variants: list[tuple[dict[str, Any], list[str]]] = [(bundle, [])]
    if len(snaps) > 2:
        variants.append(({**bundle, "payload_snapshots": [snaps[0], snaps[-1]]},
                         [f"payload_snapshots: kept the first and the newest of {len(snaps)}"]))
    windows: list[tuple[Any, Any, list[str]]] = [
        (doc, _ran(doc), [f"replay: window cut to {_ran(doc)}"] if index else [])
        for index, doc in enumerate(docs)] or [(None, None, [])]
    for doc, ran, cut in windows:
        for base, notes in variants:
            yield _placed(base, doc, ran, [*notes, *cut])
    yield from _trace_cuts(variants[-1], windows[-1], bool(docs))


def _trace_cuts(variant: tuple[dict[str, Any], list[str]], window: tuple[Any, Any, list[str]],
                replayed: bool) -> Iterator[dict[str, Any]]:
    """The deepest cut so far, then without its replay half, each dropping the trace's
    oldest blocks one by one and, once trace is empty, issued_forecasts oldest rows."""
    (base, notes), (doc, ran, cut) = variant, window
    stages = [_placed(base, doc, ran, [*notes, *cut])]
    if replayed:
        stages.append(_placed({**base, "replay": None}, None, _OVER_CAP,
                              [*notes, f"replay: {_OVER_CAP}"]))
    for index, placed in enumerate(stages):
        if index:
            yield placed
        days = placed.get("trace") or []
        for gone in range(1, len(days) + 1):
            yield {**placed, "trace": days[gone:], "manifest": {
                **placed["manifest"], "dropped": [
                    *placed["manifest"]["dropped"], f"trace: the oldest {gone} of {len(days)} blocks"]}}
        rows = placed.get(issued_forecasts.SECTION_KEY) or []
        if rows:
            after_trace = (
                [*placed["manifest"]["dropped"], f"trace: the oldest {len(days)} of {len(days)} blocks"]
                if days else placed["manifest"]["dropped"]
            )
            base_fc = {**placed, "trace": []} if days else placed
            for gone in range(1, len(rows) + 1):
                yield {**base_fc, issued_forecasts.SECTION_KEY: rows[gone:], "manifest": {
                    **base_fc["manifest"], "dropped": [
                        *after_trace, f"{issued_forecasts.SECTION_KEY}: the oldest {gone} of {len(rows)} rows"]}}


def fit_download(bundle: dict[str, Any], build: Callable[[datetime], dict[str, Any]] | None,
                 end: datetime, start: datetime, limit: int | None = None) -> dict[str, Any]:
    """``bundle`` with its replay half, cut to ``limit`` (none: the inline cap) in the
    note's drop order (executor); the manifest's ``dropped`` lists each cut,
    ``replay`` what ran. ``capped`` judges the result against the same limit.

    Payload snapshots thinned to the first and the newest go before a shorter
    replay window, each window down ``REPLAY_SPANS`` before the trace's oldest
    blocks, then ``issued_forecasts`` oldest rows. Only then does the replay half
    itself go, with both of those whole again to start with. The cycle rows, the stores and the manifest are never cut; when even
    the deepest cut is over the cap, it is returned and ``capped`` makes it the summary.
    """
    docs = [] if build is None else [build(since) for since in dict.fromkeys(
        max(start, utc_shift(end, -span), key=utc_instant) for span in REPLAY_SPANS)]
    limit = INLINE_CAP_BYTES if limit is None else limit
    attempts = list(_attempts(bundle, docs))
    return next((attempt for attempt in attempts if _fits(attempt, limit)), attempts[-1])


class DebugCollector:
    """One entry's ring: its rows, its daily payload snapshots, its minute trace, its
    issued forecasts, its lifecycle rows, and whether it is final."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry_id: str,
        spawn: Callable[[Coroutine[Any, Any, None]], object],
    ) -> None:
        self._hass = hass
        self._entry_id = entry_id
        self._spawn = spawn
        self._store = _store(hass, entry_id)
        self.started_at: datetime | None = None
        self.final = False
        self.rows: list[dict[str, Any]] = []
        self.snapshots: list[dict[str, Any]] = []
        self._saved_at: datetime | None = None
        self._seen: Any = None
        self._solve_started: float | None = None
        self._solve_wall_ms: float | None = None
        self._closed = False
        self.self_tests: dict[str, Any] | None = None
        self.self_tests_at: datetime | None = None
        #: The unload cut its self-tests off (D1-s1-03); they run on what this coordinator has
        #: done itself: a solve, or a planning cycle after the first one heard of.
        self._owed = self._solved = False
        self._heard: Any = None
        #: The trace's closed blocks as stored, the open one, and what it reads.
        self.trace: list[dict[str, Any]] = []
        self._block: dict[str, Any] | None = None
        self.columns: dict[str, str] = {}
        self.issued_forecasts: list[dict[str, Any]] = []
        self.lifecycle: list[dict[str, Any]] = []
        self.version: str | None = None

    async def async_load(self) -> None:
        raw = await load_mapping(self._store, "the debug collection") or {}
        self.started_at = stored_instant(raw.get("started_at"))
        if self.started_at is None:  # a ring with no start cannot be bounded to a week
            return
        self.final = raw.get("final") is True
        self.rows = _kept(raw, "rows", {"t"})
        self.snapshots = _kept(raw, "snapshots", {"t", "cycle", "data"})
        self.trace = _blocks(raw)
        self.issued_forecasts = _kept(raw, issued_forecasts.SECTION_KEY, repair=partial(
            issued_forecasts.repair_row, price_sources=const.PRICE_SOURCES))
        self.lifecycle = _kept(raw, "lifecycle", {"t", "event"})
        tests = raw.get("self_tests")
        self.self_tests = _parsed(tests) if isinstance(tests, str) else None
        self.self_tests_at = stored_instant(raw.get("self_tests_at")) if self.self_tests else None
        self._owed = self.final and self.self_tests is None

    def as_dict(self) -> dict[str, Any]:
        start = {"started_at": self.started_at.isoformat()} if self.started_at else {}
        tests = {"self_tests": _dumps(self.self_tests)} if self.self_tests is not None else {}
        if self.self_tests_at is not None and tests:
            tests["self_tests_at"] = self.self_tests_at.isoformat()
        return {**start, "final": self.final, "rows": list(self.rows),
                "snapshots": list(self.snapshots), "trace": self.trace_blocks(),
                issued_forecasts.SECTION_KEY: list(self.issued_forecasts),
                "lifecycle": list(self.lifecycle), **tests}

    def trace_blocks(self) -> list[dict[str, Any]]:
        """Every block as stored, the open one encoded as it stands."""
        return self.trace + ([trace_encode(self._block)] if self._block else [])

    @property
    def _recording(self) -> bool:  # neither closed nor finished
        return not (self._closed or self.final)

    def record_forecast(self, row: dict[str, Any]) -> None:
        """Append one encoded issued-forecast row while collecting."""
        if not self._recording:
            return
        self.issued_forecasts.append(row)

    def record_solve(
        self, solve_now: datetime, horizon: Any, *, price_source: str, step_minutes: int,
        weather_stale_h: float | None = None, weather_fabricated: bool = False,
    ) -> None:
        """Record the horizon one committed solve was made from."""
        self._solved = True
        try:
            row = issued_forecasts.encode_horizon(
                solve_now, horizon, price_source=price_source, step_minutes=step_minutes,
                price_sources=const.PRICE_SOURCES, weather_stale_h=weather_stale_h,
                weather_fabricated=weather_fabricated,
            )
        except ValueError:  # a row the reader refuses (an unset clock's year) never fails the solve
            return
        if row is not None:
            self.record_forecast(row)

    def mark(self, event: str, now: datetime) -> None:
        """A lifecycle row while a collection runs: a load, a close or a start."""
        if self.started_at is None or self.final:
            return
        row = {"t": now.isoformat(), "event": event, "version": self.version}
        self.lifecycle = [*self.lifecycle, {k: v for k, v in row.items() if v is not None}
                          ][-LIFECYCLE_ROWS:]

    def begin(self, entry: HeatPumpOptimizerConfigEntry, version: str | None) -> None:
        """At setup: the release, the columns the entry maps, and the load row."""
        self.version = version
        self.columns = trace_columns({**entry.data, **entry.options})
        self.mark("load", dt_util.utcnow())

    def sample(self, now: datetime, extra: Mapping[str, str]) -> None:
        """One minute of the trace: each mapped input's cell, and ``extra``'s."""
        if not self._recording or self.started_at is None:
            return
        if utc_elapsed_seconds(now, self.started_at) >= COLLECT_SPAN.total_seconds():
            return
        minute = now.replace(second=0, microsecond=0)
        states = self._hass.states
        cells = {key: trace_cell(eid, getattr(states.get(eid), "state", None))
                 for key, eid in self.columns.items()}
        cells.update(extra)
        if self._block is None or not trace_add(self._block, minute, cells):
            if self._block is not None:
                self.trace.append(trace_encode(self._block))
            self._block = trace_open(minute)
            trace_add(self._block, minute, cells)

    async def async_save(self) -> None:
        await save_held(
            self._store, "the debug collection", lambda: self._store.async_save(self.as_dict),
        )  # a lost save costs at most an hour of rows

    def _due(self, data: Any, running: bool) -> bool:
        """Whether the self-tests an unload cut off can run now: this coordinator's first solve
        has ended, or in a mode that never solves its second cycle has."""
        if not self._owed or running:
            return False
        heard, self._heard = self._heard, _cycle(data)
        self._owed = not (self._solved or heard not in (None, self._heard))
        return not self._owed

    def observe(self, coordinator: Any) -> None:
        """One listener call: time a solve's edges, record a newly published payload. A finished
        collection records nothing, and runs the self-tests it still owes when they are due."""
        data, running = coordinator.data, coordinator.optimization_running
        if not self._recording:
            if self._due(data, running):
                self.finalize(coordinator)
            return
        if running and self._solve_started is None:
            self._solve_started = time.monotonic()
        elif not running and self._solve_started is not None:
            self._solve_wall_ms = round((time.monotonic() - self._solve_started) * 1000.0, 1)
            self._solve_started = None
        if data is None or data is self._seen:
            return
        self._seen = data
        self.record(coordinator, data, dt_util.utcnow())

    def record(self, coordinator: Any, data: Any, now: datetime) -> None:
        if self.started_at is None:
            self.started_at = now
            self.mark("start", now)
        if utc_elapsed_seconds(now, self.started_at) >= COLLECT_SPAN.total_seconds():
            self.finalize(coordinator)
            return
        last = stored_instant(self.snapshots[-1]["t"]) if self.snapshots else None
        if last is None or utc_elapsed_seconds(now, last) >= SNAPSHOT_EVERY.total_seconds():
            self.snapshots.append({"t": now.isoformat(), "cycle": len(self.rows), "data": _dumps(data)})
        self.rows.append(cycle_row(coordinator, data, now, self._solve_wall_ms))
        self._solve_wall_ms = None
        if self._saved_at is None or utc_elapsed_seconds(now, self._saved_at) >= SAVE_EVERY.total_seconds():
            self._saved_at = now
            self._spawn(self.async_save())

    async def async_close(self) -> None:
        self.mark("close", dt_util.utcnow())
        self._closed = True
        await self.async_save()

    def finalize(self, coordinator: Any) -> None:
        """Stop collecting now; the self-tests then run in the background and save."""
        self.final = True
        self._spawn(self._async_finish(coordinator, self.started_at))

    async def _async_finish(self, coordinator: Any, started_at: datetime | None) -> None:
        rows = list(self.rows)
        stores: dict[str, tuple[Any, Any]] = {}
        accuracy_key = store_keys(self._entry_id)["accuracy"]
        # The feed's outage streak, through the view the coordinator publishes
        # (#1739): this module names no private member, as ``diagnostics.py``
        # does not. A coordinator publishing no view -- a duck-typed harness --
        # has no streak to report.
        state = getattr(coordinator, "diagnostics_state", None)
        streak = state().tibber_outage_cycles if state is not None else None

        async def read_stores() -> dict[str, Any]:
            stores.update(await self._read())
            return store_report(stores)

        tests = await run_self_tests([
            ("stores", read_stores),
            ("accuracy", lambda: accuracy_report(
                stores.get(accuracy_key, (None, None))[1], coordinator.accuracy)),
            ("solver", lambda: _solver_smoke(coordinator, rows)),
            ("sensors", lambda: sensor_sanity(rows, coordinator.data)),
            ("setup", partial(setup_history.async_report, self._hass, self._entry_id)),
            ("feeds", lambda: feed_health(rows, streak)),
        ], SELF_TEST_BUDGET.total_seconds())
        # Unless the collection restarted meanwhile:
        if self.final and self.started_at == started_at:
            self.self_tests, self.self_tests_at = tests, dt_util.utcnow()
        await self.async_save()

    async def _read(self) -> dict[str, tuple[Any, Any]]:
        return await self._hass.async_add_executor_job(
            _read_stores, Path(self._hass.config.path(".storage")),
            list(store_keys(self._entry_id).values()),
        )

    def restart(self) -> None:
        self.started_at, self.final, self.rows, self.snapshots = None, False, [], []
        self._owed = False
        self._saved_at, self.self_tests, self.self_tests_at = None, None, None
        self.trace, self._block, self.lifecycle, self.issued_forecasts = [], None, [], []
        self._spawn(self.async_save())

    def status(self) -> dict[str, Any]:
        return {
            "active": not self.final, "final": self.final, "rows": len(self.rows),
            "bytes": len(_dumps(self.as_dict()).encode()),
            "started_at": self.started_at.isoformat() if self.started_at else None,
        }

    async def async_bundle(
        self, coordinator: Any, diagnostics: Any = None, entry: HeatPumpOptimizerConfigEntry | None = None,
        limit: int | None = None,
    ) -> dict[str, Any]:
        """The ``hpo-debug/3`` bundle; with ``entry``, its replay half filled and the
        whole cut to ``limit`` (none: the inline cap) by ``fit_download``."""
        stores = await self._read()
        now = dt_util.utcnow()
        try:
            fc_spread = issued_forecasts.price_spread(self.issued_forecasts, price_sources=const.PRICE_SOURCES)
        except ValueError:
            fc_spread = None
        fc_summary = {**issued_forecasts.horizon_summary(self.issued_forecasts), "price_spread": fc_spread}
        bundle = {
            "schema": BUNDLE_SCHEMA,
            "manifest": {
                "generated_at": now.isoformat(),
                "generator": __name__,
                "integration_version": coordinator.integration_version,
                "started_at": self.started_at.isoformat() if self.started_at else None,
                "final": self.final,
                "days": COLLECT_SPAN.days,
                **collection_window(self.rows, now),
                "cycles": len(cycles_of(self.rows)),
                "rows": len(self.rows),
                "replay_verdict": None,
                "replay": None,
                "store_versions": {key: version for key, (version, _d) in stores.items()},
                "self_tests": self.self_tests,
                "self_tests_at": self.self_tests_at.isoformat() if self.self_tests_at else None,
                "self_tests_age_hours": (
                    round(age / 3600.0, 1)
                    if (age := stored_age_seconds(self.self_tests_at, now)) is not None else None),
                "sections": dict(SECTION_VERSIONS),
                "trace": trace_summary(self.trace_blocks()),
                issued_forecasts.SECTION_KEY: fc_summary,
                "dropped": [],
            },
            "replay": None,
            "trace": self.trace_blocks(),
            issued_forecasts.SECTION_KEY: list(self.issued_forecasts),
            "lifecycle": list(self.lifecycle),
            "cycle_rows": list(self.rows),
            "payload_snapshots": [{**s, "data": _parsed(s["data"])} for s in self.snapshots],
            "stores": {key: data for key, (_v, data) in stores.items()},
            "diagnostics": diagnostics,
        }
        if entry is None:
            return bundle
        start, end = replay_window(self.started_at, now)
        build, bundle["manifest"]["replay"] = await _async_history(self._hass, entry, start, end)
        for attempt in (build, None):
            try:
                return await self._hass.async_add_executor_job(
                    fit_download, bundle, attempt, end, start, limit)
            except replay_doc.Refused as err:
                bundle["manifest"]["replay"] = str(err)
            except Exception as err:  # noqa: BLE001 - diagnostics never breaks
                bundle["manifest"]["replay"] = _unread(err)
        return bundle


def collector_for(coordinator: Any) -> DebugCollector | None:
    return _COLLECTORS.get(coordinator)


def attach(coordinator: Any, collector: DebugCollector) -> None:
    """Make ``collector`` the coordinator's own, and its listener for issued forecasts."""
    _COLLECTORS[coordinator] = collector
    issued_forecasts.listen(coordinator, collector.record_solve)


async def async_setup_debugger(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, coordinator: Any) -> None:
    """Start the entry's collection when its option is on; delete it when off."""
    if not entry.options.get(CONF_DEBUG_COLLECT, DEFAULT_DEBUG_COLLECT):
        await _store(hass, entry.entry_id).async_remove()
        return
    collector = DebugCollector(
        hass,
        entry.entry_id,
        lambda coro: entry.async_create_background_task(
            hass, coro, name="heatpump_optimizer_debug_save"
        ),
    )
    await collector.async_load()
    collector.begin(entry, coordinator.integration_version)
    attach(coordinator, collector)
    coordinator.tasks.at_end("the debug collection", lambda: async_unload_debugger(coordinator))
    entry.async_on_unload(coordinator.async_add_listener(lambda: collector.observe(coordinator)))
    # Each minute with the arbiter's newest pass record: none off a flow set-point install,
    # and before its first pass under Control.
    entry.async_on_unload(async_track_time_interval(hass, callback(lambda now: collector.sample(
        now, arbiter_cells(pump_arbiter.state_for(coordinator).last_pass))), TRACE_EVERY))


async def async_unload_debugger(coordinator: Any) -> None:
    """The collection's last save: the rows since the hourly one; record nothing more."""
    collector = _COLLECTORS.pop(coordinator, None)
    issued_forecasts.listen(coordinator, None)
    if collector is not None:
        await collector.async_close()


def async_command(hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, action: str) -> dict[str, Any]:
    """The ``debug_collect`` action for one entry: its status after ``action``."""
    collector = collector_for(entry.runtime_data)
    if collector is None and action == "start":
        # The options listener reloads the entry, and the reload starts it.
        hass.config_entries.async_update_entry(
            entry, options={**entry.options, CONF_DEBUG_COLLECT: True}
        )
        return {**_IDLE, "active": True}
    if collector is None or (action == "stop" and collector.final):
        if action == "status":
            return dict(_IDLE)
        raise ServiceValidationError(
            f"No debug collection is running for {entry.entry_id}",
            translation_domain=DOMAIN,
            translation_key="debug_collect_inactive",
            translation_placeholders={"entry_id": entry.entry_id},
        )
    if action == "stop":
        collector.finalize(entry.runtime_data)
    elif action == "start" and collector.final:
        collector.restart()
    return collector.status()
