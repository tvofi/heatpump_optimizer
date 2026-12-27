"""The store-load boundary: a ``Store`` whose loads cannot hand back a non-finite number.

Learned/live state is reconstituted by ~11 independent ``Store`` reads feeding
~18 hand-written loader seams, each over a ``float()`` coercion guarded by
``(TypeError, ValueError, OverflowError)``. That guard is blind to non-finite by
construction of the Python float type: ``float('nan')`` raises nothing, and
``np.clip`` propagates NaN onto the live model while *clamping* +-inf rather
than refusing it. So finiteness was enforced **per demonstrated field** — a
guard sat on the seam a harness happened to show, while its sibling in the same
store dict stayed open. The fifth seam of #1296/#1345 (``apply_cooling_rate``,
70 lines below the guarded ``normalize_profile`` in the same file) and its
sibling (``DefrostDerate.from_dict``'s ``duty`` grid) are the round-6 instances.

This module closes the class by construction instead of one more guard: every
store is a ``QuarantiningStore``, whose ``async_load`` scrubs poisoned numeric
leaves (non-finite, or of a magnitude no writer produces) to ``None`` — the
loaders' own absent-data default — so a poisoned leaf is quarantined at the
one persistence boundary and no per-seam guard can be forgotten, because no
seam decides finiteness or magnitude any more.

The rule that a store must be this type is enforced, not remembered: the
standing sweep ``tests/finite_boundary.py`` derives the boundary set from the
tree (every ``QuarantiningStore(...)`` construction, and zero raw ``Store(...)``
constructions outside it) and drives a non-finite leaf through each boundary.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import functools
import math
from collections.abc import Awaitable, Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone, tzinfo
from types import MappingProxyType
from typing import Any, NamedTuple, TypeVar, cast

from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.storage import Store
from homeassistant.util import dt as dt_util

from . import const as c
from .accuracy import LEAD_BUCKETS
from .comfort_learning import COMFORT_WEIGHT_MAX, COMFORT_WEIGHT_MIN
from .curve_learning import BIAS_MAX, BIAS_MIN
from .defrost import DERATE_MAX, DERATE_MIN, STORE_VERSION
from .draw_range import ASK_FOLLOWS, ASK_IGNORED, ASK_PENDING, MAP_COLUMNS, RUNNING_FLOOR_KW
from .price_tiles import TILE_NAMES
from .const import HISTORY_LENGTH
from .drift import REFERENCE_PRIOR_COV, STAT_CAP_FACTOR, stored_instant
from .duty_ledger import STORED_VERDICTS, WRITE_REASONS
from .plan_step import PLAN_STEP_MINUTES
from .pump_mode import MODE_DHW, MODE_HEAT, MODE_HEAT_DHW
from .flow_lift import FLOW_BIAS_CLAMP_K, FLOW_SUPPLY_MAX_C
from .freq_control import FREQ_DECILES, FREQ_MAX_KW_PER_HZ
from .ledger import BILLED_LINES, migrate_ledger_v1
from .price_model import (
    QUARTER_FACTOR_MAX, QUARTER_FACTOR_MIN, RESIDUAL_VAR_MAX, SHAPE_MAX, SHAPE_MIN, is_iso_day,
)
from .issues import create_issue
from .log_latch import log_held
from .zone_groups import is_valid_group_id

_LOGGER = logging.getLogger(__name__)

#: Home Assistant's ``Store`` bounds its payload to a JSON-shaped container
#: (a mapping or a sequence). The boundary never widens that; it scrubs leaves.
_StorePayload = TypeVar("_StorePayload", bound=Mapping[str, Any] | Sequence[Any])

#: Home Assistant's refusal of a downgrade, raised before the migration hook,
#: exists from 2026.3 only; the floor hacs.json declares has no such class and hands a
#: newer document to the hook instead, which surfaces it there. Imported only
#: where it exists: an unguarded import fails every store, and the
#: integration, on the floor (#1869). Empty, ``except`` catches nothing.
_DOWNGRADE: tuple[type[Exception], ...] = ()
try:
    from homeassistant.helpers.storage import UnsupportedStorageVersionError
except ImportError:  # the declared floor
    pass
else:
    _DOWNGRADE = (UnsupportedStorageVersionError,)

#: Store keys whose last load found a newer release's document. Keyed, not
#: per instance: a writer may build a fresh store to save (away's does), and
#: no store of the key may save over it (#1869).
_NEWER_ON_DISK: set[str] = set()

#: Store keys whose owner's last load was cancelled or raised: an unreadable
#: file, which Home Assistant re-raises as ``HomeAssistantError`` (only corrupt
#: JSON is moved aside and reads as none). The loader starts from its defaults
#: in memory, and a save of those would replace the intact document, so none
#: lands until the owner's read does (#4496). Keyed, as ``_NEWER_ON_DISK`` is;
#: the value is the WARNING that says so, held until a read lands.
_UNREAD: dict[str, str] = {}


def _unread_text(key: str, why: str) -> str:
    return (f"{key}: {why}; its loader starts afresh, and nothing is saved over the stored file until a "
            "restart reads it (delete the file to start over)")


#: No writer stores a number this large (an epoch in ms is 1.8e12), so one that
#: is -- ``2**64``, ``1e300``, a key of that size -- is a corrupt leaf, and is
#: quarantined here exactly as a non-finite one is (round-9 class P1).
ABSURD = 1e15


def _poisoned(value: Any) -> bool:
    """A leaf no writer produces: non-finite, or of magnitude ``ABSURD`` or more.

    A ``str`` counts by what ``float()`` makes of it (``"NaN"``, ``"Infinity"``,
    ``"1e300"`` …): those are the spellings a loader's coercion turns into a
    poisoned number without raising, which its ``(TypeError, ValueError)``
    guard cannot see. ``bool`` is an ``int`` to Python and never poisoned.
    """
    if isinstance(value, bool):
        return False
    if isinstance(value, str):
        try:
            value = float(value)
        except (TypeError, ValueError, OverflowError):
            return False
    if isinstance(value, int):
        return abs(value) >= ABSURD
    if isinstance(value, float):
        return not math.isfinite(value) or abs(value) >= ABSURD
    return False


def _sanitize(value: Any) -> Any:
    """Recursively scrub poisoned numeric leaves (``_poisoned``) to ``None``.

    A dict entry whose key is poisoned is dropped. Anything else -- a finite
    number below ``ABSURD``, a non-numeric string the loader will refuse on its
    own -- passes through untouched, so the boundary never rewrites a healthy
    payload.
    """
    if isinstance(value, dict):
        return {k: _sanitize(v) for k, v in value.items() if not _poisoned(k)}
    if isinstance(value, list):
        return [_sanitize(child) for child in value]
    if isinstance(value, tuple):
        return tuple(_sanitize(child) for child in value)
    return None if _poisoned(value) else value


def _rewritten(before: Any, after: Any, path: str = "") -> list[str]:
    """The ``/``-joined path of each leaf or key ``after``, a load's scrub of ``before``, does not carry over.

    The scrub keeps every container, so ``after`` is walked by ``before``'s shape.
    """
    if isinstance(before, dict):
        return [p for k, v in before.items() for p in (
            _rewritten(v, after[k], f"{path}/{k}") if k in after else [f"{path}/{k}"])]
    if isinstance(before, (list, tuple)):
        return [p for i, (v, w) in enumerate(zip(before, after)) for p in _rewritten(v, w, f"{path}/{i}")]
    return [] if after is before or after == before else [path]


def _bound_instants(
    value: Any,
    bound: datetime,
    where: str,
    naive_zone: tzinfo | None = None,
    hits: list[str] | None = None,
    path: tuple[str | int, ...] = (),
    node: Mapping[str, Any] = MappingProxyType({}),
) -> Any:
    """Bound every stored instant to ``bound``: none may lie beyond it.

    A stored instant was stamped by the clock that ran when it was written. A
    clock that ran ahead then (no RTC, NTP not yet synced) leaves a stamp the
    corrected clock has not reached, and every ``now - stamp`` window the
    stamp opens then holds for the clock's whole error -- a cooldown, a grace
    period, a disinfection timer, one sibling at a time (round 9). Bounded
    here, once, so no loader and no later parse of the string decides it.
    A leaf is an instant when it is a date *and* a time; a date-only day key
    is not one. A number is one where ``node`` declares its unit
    (``_bound_epoch``). A naive leaf is read in ``naive_zone``, the zone its loader
    reads it in, and bounded as a naive wall time there (``None``: a store whose
    fields are read in UTC or in Home Assistant's zone, so held to both). Only a leaf beyond the bound is rewritten, so a
    healthy payload comes back unchanged. ``hits`` collects the ``/``-joined
    path of every leaf it rewrote: a loader whose rule differs for a stamp
    ahead of the clock (the outage heartbeat, card C13) reads it there, since
    the bound leaves it equal to now. ``node`` is the store's ``DOMAINS``
    trie at ``path``: a field declaring ``ahead_h`` may lie that much past
    ``bound`` -- wherever it is stored, since an embedded payload's alias
    carries its writer's declaration with it (D1-s2-01).
    """
    if isinstance(value, dict):
        return {
            k: _bound_instants(v, bound, where, naive_zone, hits, path + (k,), _child(node, k, "*"))
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [
            _bound_instants(child, bound, where, naive_zone, hits, path + (i,), _child(node, str(i), "#"))
            for i, child in enumerate(value)
        ]
    domain = node.get("")
    kept = _bound_leaf(value, domain if isinstance(domain, Domain) else _UNDECLARED, bound, naive_zone)
    if kept != value:
        _LOGGER.warning("%s: stored instant %s is ahead of the clock; bounded to %s", where, value, kept)
        if hits is not None:
            hits.append("/".join(map(str, path)))
    return kept


def _bound_leaf(value: Any, domain: Domain, bound: datetime, naive_zone: tzinfo | None) -> Any:
    """One stored leaf held to ``bound``, as ``_bound_instants`` states; ``value`` itself when inside it."""
    if domain.epoch_s:
        return _bound_epoch(value, domain, bound)
    # A declared instant is parsed as its loader parses it, whatever its spelling (D1-s2-72).
    if not isinstance(value, str) or (
            domain.kind != "instant" and not (len(value) >= 16 and value[10:11] in ("T", " "))):
        return value
    when = stored_instant(value, None)
    if when is None:
        return value
    limit = bound + timedelta(hours=domain.ahead_h)  # undeclared: 0
    if when.tzinfo is not None:
        limit = limit.astimezone(when.tzinfo)
    else:
        # No stated zone: the smaller offset gives the earlier wall time.
        zone = naive_zone or min((timezone.utc, dt_util.DEFAULT_TIME_ZONE),
                                 key=lambda z: limit.astimezone(z).utcoffset() or timedelta(0))
        limit = limit.astimezone(zone).replace(tzinfo=None)
    if when <= limit:
        return value
    return limit.isoformat()


def _bound_epoch(value: Any, domain: Domain, bound: datetime) -> Any:
    """An epoch stamp, or a comma-joined column of them, held to ``bound`` (#4482).

    One ahead reads as the bound, or as ``None`` where its field declares
    ``ahead_unset``. A cell that is no number is its loader's to refuse.
    """
    if isinstance(value, str):
        # ``ABSURD``'s own width: a longer cell is no stamp, and past 4300 digits ``int`` raises.
        held = [str(_bound_epoch(int(cell), domain, bound)) if cell.isdecimal() and len(cell) < 16 else cell
                for cell in value.split(",")]
        return ",".join(held)
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return value
    limit = bound.timestamp() / domain.epoch_s
    if value <= limit:
        return value
    if domain.ahead_unset:
        return None
    return int(limit) if isinstance(value, int) else limit


class Domain(NamedTuple):
    """The domain one stored field's own update path writes (card C1).

    ``kind`` is ``real``/``int`` (bounded by ``lo``..``hi``, inclusive),
    ``flag``, ``text``, ``choice`` (one of ``choices``), ``instant`` (an ISO
    date-time), ``day``, ``month`` or ``slug`` (a zone group's id). ``null``: the writer also stores
    ``None`` (or ``""``) for "not yet". ``whole``: why one bad cell of this
    grid may change the rest of its row or grid; empty when a bad cell costs
    only itself. ``unread``: why the loader does not install the stored value
    (the saver re-derives it), for the few fields that are written, not read.
    ``ahead_h``: for an ``instant``, how far past its store's ``lead`` the
    writer may stamp it -- a promise falls due later -- so the load's bound
    (``_bound_instants``) keeps it in every store that embeds it.
    ``order_free``: for a flat list (``.../#``), the consumer that reads it as
    a multiset (a percentile, mean or ranking). A load that drops one bad
    element then keeps its neighbours, though they move. A list its loader
    pairs by index with a sibling list names it: zipped with `<sibling>`.
    ``required``: the consumer that indexes the field, for one a record must
    carry: ``admitted`` refuses a record lacking it, or stored as other than
    the mapping that holds it (#4480).
    ``epoch_s``: for an instant stored as a number, seconds per unit, so the
    load bounds it as it does an ISO one. ``ahead_unset``: one ahead of the
    clock reads as unset, where a consumer takes an age from it: an age from
    the bound would be 0, and the true one is unknowable. ``ahead_told``: its
    loader reads ``bounded`` for that instead, so the load never saves the
    bounded stamp, which the next boot would read as honest.
    """

    kind: str
    lo: float = -math.inf
    hi: float = math.inf
    null: bool = False
    choices: tuple[Any, ...] = ()
    whole: str = ""
    unread: str = ""
    ahead_h: float = 0.0
    order_free: str = ""
    required: str = ""
    epoch_s: float = 0.0
    ahead_unset: bool = False
    ahead_told: bool = False


def _parses(value: Any, parse: Any, size: int) -> bool:
    try:
        return isinstance(value, str) and len(value) >= size and bool(parse(value))
    except ValueError:
        return False


def _number(value: Any, domain: Domain) -> bool:
    return (
        isinstance(value, (int, float)) and not isinstance(value, bool)
        and math.isfinite(value) and domain.lo <= value <= domain.hi
    )


def _declares_number(domain: Domain) -> bool:
    """Whether a field so declared holds a number: a ``real``, an ``int``, or a
    ``choice`` whose members are all numbers (``LEAD_BUCKETS``), a flag none."""
    if domain.kind in ("real", "int"):
        return True
    real = Domain("real")
    return domain.kind == "choice" and bool(domain.choices) and all(_number(m, real) for m in domain.choices)


_KINDS: dict[str, Any] = {
    "real": _number,
    "int": lambda v, d: isinstance(v, int) and _number(v, d),
    "flag": lambda v, d: isinstance(v, bool),
    "text": lambda v, d: isinstance(v, str),
    "choice": lambda v, d: any(v == m and isinstance(v, bool) == isinstance(m, bool) for m in d.choices),
    "instant": lambda v, d: _parses(v, datetime.fromisoformat, 16) and v[10] in "T ",
    "day": lambda v, d: is_iso_day(v),
    "slug": lambda v, d: is_valid_group_id(v),
    "month": lambda v, d: len(str(v)) == 7 and _parses(f"{v}-01", date.fromisoformat, 10),
}


def in_domain(domain: Domain, value: Any, key: bool = False) -> bool:
    """Whether ``value`` lies in ``domain``. A map ``key`` is read as the number
    it spells, since JSON keys are text; a stored value never is, as no loader
    computes with text."""
    if value is None or value == "":
        return domain.null
    if key and domain.kind in ("int", "real") and isinstance(value, str):
        try:
            value = (int if domain.kind == "int" else float)(value)
        except ValueError:
            return False
    return bool(_KINDS[domain.kind](value, domain))


#: The declared domain of every stored field, per store (keyed by the store
#: key's suffix), per path: ``#`` is a list index, ``*`` a data-keyed map's
#: key and ``~`` that key's own domain (a list index names one position). A ``str`` value is an alias: the
#: subtree mirrors ``"<store>/<prefix>"``'s declaration (a snapshot holds the
#: learners' own payloads). The domains are the writers', read off the tree;
#: enforcement is each loader's (``tests/finite_boundary.py`` Arm 6 drives
#: every entry through the real loaders), so this table only declares.
#: Shorthands for the table below.
_POS = math.nextafter(0.0, 1.0)
_UNDECLARED = Domain("text")
_R, _Z, _N = Domain("real"), Domain("real", 0.0), Domain("real", null=True)
_Z0 = Domain("real", 0.0, null=True)
_COUNT, _FLAG, _TEXT = Domain("int", 0), Domain("flag"), Domain("text")
_LOSS_RATIO = Domain("real", c.LOWER_FLOOR_LOSS_RATIO_MIN, c.LOWER_FLOOR_LOSS_RATIO_MAX)
_AT, _AT0 = Domain("instant"), Domain("instant", null=True)
_EPOCH, _COUNT_AT = Domain("real", epoch_s=1.0), Domain("int", 0, epoch_s=1.0)
_DAY, _DAY0, _MONTH = Domain("day"), Domain("day", null=True), Domain("month")
_ABSENT = Domain("choice", null=True)  # ``None`` only: the channel is left automatic
#: ``DutySwitchLearner.from_record`` reads a record whole or not at all: a
#: half-kept row would be evidence nobody observed.
_DUTY_SWITCH = "one invalid field empties the duty-switch learner"
_DS_WEIGHT = Domain("real", 0.0, 1e6, whole=_DUTY_SWITCH)
_DS_DAY = Domain("day", null=True, whole=_DUTY_SWITCH)
#: ``dhw_approach.Approach.from_stored`` reads the approach whole or not at all.
_APPROACH = "one invalid field empties the learned hot-water approach"
_SHAPE = SHAPE_MAX / SHAPE_MIN
_QUARTER = QUARTER_FACTOR_MAX / QUARTER_FACTOR_MIN
_ROW = "the update path's cone repair clips and renormalises the whole row (observe_day)"
_PAIR = "an unreadable bin restarts the pair with a warning (_stored_rows/_stored_counts, #922)"
_PROFILE = "normalize_profile renormalises to mean 1, and quarantines a non-finite profile whole"
_REFIT = "Cusum.load drops a fit with any unreadable cell, and the detector re-seeds it"
_LEADS = tuple(str(h) for h in LEAD_BUCKETS)
#: R9-UX-6: a receipt's total and basis are re-derived from its lines on load.
_RESTATED = "ledger.restate_total re-derives them from the receipt's own lines on load"
#: The DHW profile: normalize_profile's clip is [0.2, 3.5], but a fresh
#: install stores the configured draw pattern verbatim (cells of 0.1) until
#: the first fold, so the writer's floor is zero. dhw_learning imports this
#: module, so the ceiling is a literal, held equal to its own by Arm 6.
_DHW_INTENSITY = Domain("real", 0.0, 3.5, whole=_PROFILE)

_WRITTEN = "an unreadable value or time drops the slot's (value, at) pair"
_LINE = "a line's kWh and SEK are one billed amount: an unreadable half drops the line"
_MEAN = "a meta mean's sum and count are one: an unreadable half drops the mean"
_RECEIPT = "a receipt's month, lines, reasons and totals reconcile together: one unreadable drops the receipt"
_COMPARISON = "the contract comparison is one computed result: one unreadable field drops it"
_BOOK_PAIR = "an unreadable half reads its accumulator pair as the absent-data zeros"
_BOUGHT = "a price's kWh and SEK are one purchase: an unreadable half drops that price"
_ADVICE = "the fuse advice is one computation, recomputed at its next run: one unreadable field drops it"
_TILE_DAY = "a tile day's sum and count are one record: an unreadable cell drops the day"
_TILE_READ = "price_tiles._within and published index every day row's day, sum and count"
_LINE_READ = "ledger.billed_total indexes a receipt line's sek"
_DRAW_KEY = "the configuration keys the record: unreadable, the samples and the latch are dropped with it"
#: ``DrawRange.from_dict`` keeps a record and drops an unreadable row: one
#: sample (drawn, asked) or one ceiling reading (drawn, when) is read whole,
#: and a command is its (written, ceiling) pair or none.
_DRAW_ROW = "an unreadable cell drops its row's sample, or its command pair, never the record"
#: A metered running draw: one at or below standby is not a running one, and is dropped.
_RUNNING_KW = Domain("real", math.nextafter(RUNNING_FLOOR_KW, math.inf))

_PROMISE = "an unreadable part drops its pending (due, lead, predicted) promise"
#: ``DefrostDerate.from_dict``: a bucket is its cell in each parallel grid.
_BUCKET_CELLS = "a bucket is its cell in each parallel grid: an unreadable one restarts the bucket"
#: ``PeakTracker.from_dict``: the open window's accumulators restart together.
_WINDOW = "the open window's accumulators are one state: an unreadable one restarts the window"
#: ``ComfortLearner.from_dict``: the estimator is the learned weight with its evidence.
_ESTIMATOR = "the comfort estimator is one state: an unreadable part restarts it, history kept"

#: ``_stored_peaks`` drops a bad peak with its label (``PeakTracker`` slices the labels to the peaks).
_PEAKS = "the billed-peak mean ranks the peaks, zipped with `peak_days`"

_ACCURACY: dict[str, Domain | str] = {
    # A sample is one interval's row: an unreadable stamp drops it (AccuracySample.from_dict).
    "samples/#/t": _AT._replace(whole="an unreadable stamp drops its sample row"),
    "samples/#/predicted_power_kw": _Z0,
    # predicted_cost: None for an interval no price covered (#2229).
    **{f"samples/#/{k}": _N for k in (
        "actual_power_kw", "predicted_temp", "actual_temp", "predicted_cost", "actual_cost",
        "outdoor_temp", "humidity", "solar_radiation", "cop_residual")},
    # #1935: whether a boost overlay governed the interval -- the exclusion
    # tag a post-drift recommendation reads.
    "samples/#/boost_space": _FLAG,
    "samples/#/interval_h": Domain("real", _POS, null=True),
    "lead_sigma/~": Domain("choice", choices=_LEADS), "lead_sigma/*": _Z,
    "lead_counts/~": Domain("choice", choices=_LEADS), "lead_counts/*": Domain("int", 1),
    # A promise falls due at its lead: up to the longest bucket ahead (D1-s2-01).
    # A pending promise is one (due, lead, predicted) triple, kept or dropped whole.
    "lead_pending/#/0": Domain("instant", ahead_h=max(LEAD_BUCKETS), whole=_PROMISE),
    "lead_pending/#/1": Domain("choice", choices=LEAD_BUCKETS, whole=_PROMISE),
    "lead_pending/#/2": _R._replace(whole=_PROMISE),
    # #1936: the last restore -- pairs before it never feed a refit.
    "evidence_since": _AT,
    # R9-UX-6: the plan's day-ahead promise per local date (plan_promise).
    "promises/~": _DAY, "promises/*/start": _AT, "promises/*/step_minutes": Domain("real", _POS),
    "promises/*/room/#": _R, "promises/*/cost/#": _R,
    # The metered running draw beside the space level asked (draw_range).
    "draw/samples/#/0": _RUNNING_KW._replace(whole=_DRAW_ROW),
    "draw/samples/#/1": _Z._replace(whole=_DRAW_ROW),
    # R10-SETPOINT-BOOST: the flow set-point held and its ceiling, null where
    # nothing commanded the draw; and the readings taken at the gate.
    "draw/samples/#/2": _N._replace(whole=_DRAW_ROW),
    "draw/samples/#/3": _N._replace(whole=_DRAW_ROW),
    "draw/idle/#": _Z._replace(order_free="DrawRange.idle_kw reads the idle readings as a multiset (their median)"),
    # R10-CEILING-PROBE: the experiment's ceiling-commanded draws, each beside
    # its interval's start in epoch seconds, and the overdraws since.
    "draw/ceiling/#/0": _RUNNING_KW._replace(whole=_DRAW_ROW),
    "draw/ceiling/#/1": _EPOCH._replace(whole=_DRAW_ROW, ahead_unset=True),
    # R10-DRAW-MAP-EVIDENCE part B: a sweep's band-top sample names itself in
    # a third cell (a probe's row keeps two), and the last sweep's record.
    "draw/ceiling/#/2": _TEXT._replace(whole=_DRAW_ROW),
    "draw/sweep/start_s": _EPOCH, "draw/sweep/last_s": _EPOCH, "draw/sweep/kwh": _Z,
    "draw/sweep/levels/#/#": _R,
    "draw/overdraws": _COUNT,
    # An unreadable latch reads disengaged (``from_dict``: ``is True``) and
    # costs only itself; the samples stay.
    "draw/engaged": _FLAG,
    # R10-DRAW-MAP-EVIDENCE: the steady-run map rows, one comma-separated
    # string per column, empty where one row's only cell is unread; a record
    # without them reads empty (draw_range._stored_map).
    **{f"draw/map_rows/{name}": Domain("text", null=True) for name in MAP_COLUMNS},
    "draw/map_rows/start_min": Domain("text", null=True, epoch_s=60.0),
    "draw/config/#": Domain("real", whole=_DRAW_KEY),
    # R11-OUTSIDE-HONEST-METERED-FLOOR: the learned floor (absent while
    # unset) and the samples appended since it last moved; a bad cell reads
    # unset or 0 (_stored_floor) and costs only itself, never the record.
    "draw/floor_kw": Domain("real", _POS),
    "draw/floor_since": _COUNT,
    # R11-OUTSIDE-START-APPROACH: the draw by age bin after a space-run entry
    # and after a run's end, the configuration it is keyed to, and the run's
    # clock; a bad cell or key costs only itself (ApproachProfile.from_dict).
    "draw/approach/entry/#/#": _Z, "draw/approach/ramp/#/#": _Z,
    "draw/approach/config/#": Domain("real", whole="the configuration keys the profile: unreadable, its evidence and clock are dropped with it"),
    **{f"draw/approach/{k}": _EPOCH._replace(ahead_unset=True) for k in ("entered_s", "ended_s", "seen_s")},
    "draw/approach/running": _FLAG,
}

#: The COP health watch's memory, keyed ``_measured``: a heat measurement
#: vouched for each sample. R10-HOTFIX-COP-UNMEASURED (85ee2bfb) moved it from
#: the unsuffixed keys and kept its shape. A document an earlier release wrote,
#: and the ring's snapshots of one for its eight weeks, holds the same fields
#: under the old keys.
_COP_WATCH: dict[str, Domain] = {
    # The cap, as Cusum.as_dict rounds it.
    "cop_health_cusum_measured/stat": Domain("real", 0.0, round(c.COP_HEALTH_THRESHOLD * STAT_CAP_FACTOR, 4)),
    **{f"cop_health_cusum_measured/{f}": d for f, d in (
        ("tripped", _FLAG), ("evidence/#", _TEXT), ("last_fed", _AT0))},
    "cop_baseline_measured/~": _TEXT, "cop_baseline_measured/*/0": Domain("real", _POS),
    "cop_baseline_measured/*/1": Domain("int", 1),
}
#: ``_learned_pair`` (coordinator.py) reads a bucket's [value, count] whole or drops it.
_BUCKET = "a bucket's value and its sample count are one entry: an unreadable half drops the pair"
_UNMEASURED = "an earlier release's COP watch, no sample of it measured: the loader reads only the _measured keys"
_READING = "the measurement is one reading: an unreadable time, COP or tank temperature drops it whole"
_FLOW_STATE = "the bias and its sample count are one estimator state: an unreadable half restarts the learner"
_EMITTERS = "the emitters' evidence is one set of scores between two end points: an unreadable part drops it whole"
_CHARGE_SAMPLE = Domain("real", 0.0, FLOW_SUPPLY_MAX_C,
                        whole="a charging offset's window is one median: an unreadable sample empties it to the prior")
#: ``debugger._repair`` keeps a stored cycle row whole or drops it: one bad
#: cell leaves a row no single cycle wrote.
_CYCLE_ROW = "a row with a cell outside its domain is dropped whole (debugger._repair)"
_SNAPSHOT_ROW = "a snapshot with a cell outside its domain is dropped whole (debugger._repair)"
_FORECAST_ROW = "an issued forecast row with a cell outside its domain is dropped whole (issued_forecasts.repair_row)"
#: ``off_restore._armed_of``: a baseline is the entity beside its value.
_COMMAND = "a manual plan is one user command: one unreadable field discards it whole"
_ARMED = "an entity without its baseline value, or a value without its entity, is dropped: nothing is restored"
#: The longest span two datetimes bound, in hours: a duration summed from runs
#: between stored instants is no longer, and a timedelta holds it with room
#: for the next run to be added (``timedelta.max`` is ~270 times as long).
_SPAN_MAX_H = (datetime.max - datetime.min) // timedelta(hours=1)

#: ``fabric_learning.SENSOR_LEARNERS``' keys: the sensors learned evidence is fitted on.
_LEARNER_SENSORS = (c.CONF_INDOOR_TEMP_ENTITY, c.CONF_LOWER_FLOOR_TEMP_ENTITY, c.CONF_OUTDOOR_TEMP_ENTITY,
                    c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, c.CONF_BUFFER_TANK_TEMP_ENTITY, c.CONF_DHW_TEMP_ENTITY,
                    c.CONF_WOOD_TANK_TOP_ENTITY, c.CONF_WOOD_TANK_BOTTOM_ENTITY)

#: The id of a sensor evidence was fitted on, "" where unset; null is an unreadable one, which voids nothing.
_SENSOR_ID = Domain("text", null=True)

DOMAINS: dict[str, dict[str, Domain | str]] = {
    "thermal_learning": {
        "buffer_cooling_rate": Domain("real", _POS),  # tank-dependent clamp inside this
        "house_heat_loss_anchor": Domain("real", _POS, unread=(
            "re-derived from the configured loss on save; the load reads it to re-anchor the scale")),
        "house_heat_loss_scale": Domain("real", c.HOUSE_HEAT_LOSS_SCALE_MIN, c.HOUSE_HEAT_LOSS_SCALE_MAX),
        "lower_floor_loss_ratio": _LOSS_RATIO,
        "lower_floor_loss_anchor": Domain("real", _POS, null=True, unread=(
            "re-derived from the configured lower loss on save, null for one zone; "
            "the load reads it to re-anchor the ratio")),
        "house_heat_loss_basis": Domain("choice", choices=c.HEAT_LOSS_BASES, unread=(
            "earned at the first measured-heat fold, else re-derived from the configured "
            "meters on save; the load reads it to void evidence on an earlier basis")),
        # R10-HOTFIX-LEARNER-INPUTS, D2-s3-04: the sensors the evidence here was fitted on.
        "heat_loss_zone_entities/~": Domain("choice", choices=_LEARNER_SENSORS),
        "heat_loss_zone_entities/*": _SENSOR_ID,
        # The zone groups' own learned splits, each map keyed by group id: the
        # lower floor's fields above, once per group.
        **{f"zone_loss_{k}/~": Domain("slug") for k in ("ratios", "samples", "anchors", "entities")},
        "zone_loss_ratios/*": _LOSS_RATIO,
        "zone_loss_samples/*": _COUNT,
        "zone_loss_anchors/*": Domain("real", _POS, null=True, unread=(
            "re-derived from the group's configured loss on save; the load reads it to re-anchor the ratio")),
        "zone_loss_entities/*": Domain("text", null=True, unread=(
            "re-derived from the group's configured sensor on save; the load reads it to void "
            "a ratio whose sensor changed")),
        c.CONF_COP_SCALE: Domain("real", c.COP_SCALE_MIN, c.COP_SCALE_MAX),
        **{f"{k}_samples": _COUNT for k in ("buffer_cooling", "house_heat_loss", "lower_floor_loss", "cop")},
        # MeasuredCop.from_dict: the learner refuses a COP at or under 0.1 before rounding.
        # The measurement (at, cop, and the tank temperature it was taken at)
        # is one reading: MeasuredCop.from_dict drops it whole on any bad part.
        "measured_cop/cop": Domain("real", 0.1, null=True, whole=_READING),
        "measured_cop/curve_dhw": _FLAG, "measured_cop/dhw_temp": _N._replace(whole=_READING),
        "measured_cop/at": _AT0._replace(whole=_READING),
        # R11-OUTSIDE-SELF-SETTING-PUMP: MeasuredCop.from_dict reads it apart from the measurement.
        "measured_cop/scale_response": Domain("choice", choices=(ASK_PENDING, ASK_FOLLOWS, ASK_IGNORED)),
        "measured_cop/scale_base": Domain("real", c.COP_SCALE_MIN, c.COP_SCALE_MAX, null=True),
        # The cap, as Cusum.as_dict rounds it (1.2 * 1.5 is 1.7999999999999998).
        "vent_cusum/stat": Domain("real", 0.0, round(c.VENT_CUSUM_THRESHOLD_C * STAT_CAP_FACTOR, 4)),
        **{f"vent_cusum/{f}": d for f, d in (("tripped", _FLAG), ("evidence/#", _TEXT), ("last_fed", _AT0))},
        **_COP_WATCH,
        **{k.replace("_measured", "", 1): d._replace(unread=_UNMEASURED) for k, d in _COP_WATCH.items()},
        **{f"cop_baseline_measured/*/{i}": _COP_WATCH[f"cop_baseline_measured/*/{i}"]._replace(whole=_BUCKET)
           for i in (0, 1)},
        # The open-window detector's fit (#2241, Cusum._departure): None
        # until seeded; a cell no fit can hold drops the whole fit, which
        # re-seeds at the next sample (Cusum.load).
        "vent_cusum/reference": _ABSENT, "vent_cusum/reference/#": Domain("real", whole=_REFIT),
        "vent_cusum/reference_cov": _ABSENT, "vent_cusum/reference_cov/#": Domain(
            "real", -REFERENCE_PRIOR_COV, REFERENCE_PRIOR_COV, whole=_REFIT),
        "immersion_events/#": _AT,
        "snow_accum_cm": _Z, "snow_accum_last": _AT0, "last_heavy_snow": _AT0,
        "capacity_envelope/~": Domain("int"), "capacity_envelope/*/0": Domain("real", _POS, whole=_BUCKET),
        # The capping samples: 0 for a bucket only a measured floor has
        # raised (#1955 fold e), which never counts towards capping.
        "capacity_envelope/*/1": _COUNT._replace(whole=_BUCKET),
        "solar_aperture/n": _Z, "solar_aperture/mx": _Z, "solar_aperture/my": _R,
        "solar_aperture/cov": _R, "solar_aperture/var": _Z,
        "solar_aperture/scale": Domain("real", c.SOLAR_APERTURE_MIN, c.SOLAR_APERTURE_MAX),
        "internal_gains_profile": _ABSENT, "internal_gains_profile/#": Domain(
            "real", 0.0, whole="an unreadable hour drops the learned profile whole to the fallback"),
        "curve_learner/bias": Domain("real", BIAS_MIN, BIAS_MAX),
        "curve_learner/comfortable_days": _COUNT, "curve_learner/resets": _COUNT,
        "curve_learner/last_day": _DAY0, "curve_learner/last_step_at": _AT0,
        "curve_learner/open_day": _DAY0, "curve_learner/open_worst": Domain("real", null=True),
        "freq_map/~": Domain("int", 0, FREQ_DECILES - 1),
        "freq_map/*/0": Domain("real", _POS, FREQ_MAX_KW_PER_HZ, whole=_BUCKET),
        "freq_map/*/1": _COUNT._replace(whole=_BUCKET),
        "freq_fallback": _FLAG,
        # The flow estimator's state: a bias without the evidence behind it is
        # no estimate, so an unreadable half restarts the inert learner.
        "flow_bias/bias_k": Domain("real", -FLOW_BIAS_CLAMP_K, FLOW_SUPPLY_MAX_C, whole=_FLOW_STATE),
        "flow_bias/samples": _COUNT._replace(whole=_FLOW_STATE),
        # The charging offsets' windows (supply over the store, K), written only once sampled.
        "flow_bias/charge_space": _ABSENT, "flow_bias/charge_space/#": _CHARGE_SAMPLE,
        "flow_bias/charge_dhw": _ABSENT, "flow_bias/charge_dhw/#": _CHARGE_SAMPLE,
        "flow_bias/coupling": _ABSENT, "flow_bias/coupling/#": Domain(
            "real", 0.0, 1.0, whole="the coupling share's window is one median: an unreadable sample empties it to the prior"),
        # The emitters' evidence (EmitterEvidence.load): read whole or not at all.
        "emitter_evidence/position": Domain("real", 0.0, 1.0, whole=_EMITTERS),
        "emitter_evidence/windows": _COUNT._replace(whole=_EMITTERS),
        "emitter_evidence/scores/#": Domain("real", hi=0.0, whole=_EMITTERS),
        "emitter_evidence/ends/#": Domain("real", 0.0, whole=_EMITTERS, unread=(
            "re-derived from the configured end points; the load reads it to restart evidence scored between others")),
        # Per-zone emitter learner (EmitterLearner.load): additive payload.
        "emitter_output/count": _COUNT._replace(whole=_EMITTERS),
        "emitter_output/prior_scales/#": Domain("real", 0.1, 5.0, whole=_EMITTERS),
        "emitter_output/precision/#/#": Domain("real", whole=_EMITTERS),
        "emitter_output/rhs/#": Domain("real", whole=_EMITTERS),
        "emitter_output/excess_sum": Domain("real", 0.0, whole=_EMITTERS),
        "emitter_output/excess_weight": Domain("real", 0.0, whole=_EMITTERS),
        "emitter_output/excess_max": Domain("real", 0.0, whole=_EMITTERS),
        "emitter_output/states_disagree": Domain("choice", choices=(True, False), whole=_EMITTERS),
        "emitter_output/on_residuals/#": Domain("real", whole=_EMITTERS),
        "emitter_output/off_residuals/#": Domain("real", whole=_EMITTERS),
        "emitter_output/seeded_from_evidence": Domain("choice", choices=(True, False), whole=_EMITTERS),
        "emitter_output/zones/*/value": Domain("real", 0.1, 5.0, whole=_EMITTERS),
        "emitter_output/zones/*/first_value": Domain("real", 0.0, whole=_EMITTERS),
        "emitter_output/zones/*/count": _COUNT._replace(whole=_EMITTERS),
        "emitter_output/zones/*/excess_max": Domain("real", 0.0, whole=_EMITTERS),
        "emitter_output/zones/*/fingerprint/#": Domain("real", 0.0, whole=_EMITTERS),
        "updated_at": _AT,
    },
    "price_model": {
        "model/shapes/#/#": Domain("real", 1 / _SHAPE, _SHAPE, whole=_ROW),
        "model/quarter_factors/#/#": Domain("real", 1 / _QUARTER, _QUARTER, whole=_ROW),
        "model/days/#": Domain("int", 0, whole=_PAIR),
        "model/quarter_days/#": Domain("int", 0, whole=_PAIR),
        "model/residual_var/#/#": Domain("real", 0.0, RESIDUAL_VAR_MAX, whole=_PAIR),
        # Sets of day keys: PriceShapeLearner.restore drops an unreadable day alone.
        **{f"{k}/#": _DAY._replace(order_free="_newest_days reads the days as a set, ranked by date")
           for k in ("days_seen", "quarter_days_seen")},
    },
    "accuracy": {
        **{f"accuracy/{k}": d for k, d in _ACCURACY.items()},
        "dhw_accuracy": "accuracy/accuracy",
        "learner_entities/~": Domain("choice", choices=_LEARNER_SENSORS), "learner_entities/*": _SENSOR_ID,
        "defrost/version": Domain("int", STORE_VERSION, STORE_VERSION),
        "defrost/factors/#/#": Domain("real", DERATE_MIN, DERATE_MAX, whole=_BUCKET_CELLS),
        "defrost/duty/#/#": Domain("real", 0.0, 1.0, whole=_BUCKET_CELLS),
        **{f"defrost/{k}/#/#": _COUNT._replace(whole=_BUCKET_CELLS) for k in ("counts", "duty_counts")},
        "defrost/duty_events/#/#": _COUNT,
        "peaks/month": Domain("month", null=True),
        "peaks/peaks/#": _Z._replace(order_free=_PEAKS),
        "peaks/peak_days/#": _DAY0, "peaks/window_key": Domain("text", null=True),
        "peaks/closed_month": Domain("month", null=True),
        "peaks/closed_peaks/#": _Z._replace(order_free="the closed month's billed-peak mean ranks its peaks"),
        **{f"peaks/{k}": _Z._replace(whole=_WINDOW) for k in ("window_sum", "window_wsum", "window_weight")},
        "peaks/window_samples": _COUNT._replace(whole=_WINDOW),
        "peaks/window_factor": Domain("real", 0.0, 1.0, whole=_WINDOW),
        # The stored configured weight keys the estimator: unreadable or since
        # changed, the estimator restarts.
        "comfort/configured_weight": Domain("real", COMFORT_WEIGHT_MIN, COMFORT_WEIGHT_MAX, unread=(
            "the configured weight is the options' on every load (ComfortLearner.from_dict)"),
            whole="the configured weight keys the comfort estimator: unreadable, the estimator restarts"),
        "comfort/learned_weight": Domain("real", COMFORT_WEIGHT_MIN, COMFORT_WEIGHT_MAX, whole=_ESTIMATOR),
        "comfort/evidence": _R._replace(whole=_ESTIMATOR),
        "comfort/overrides": _COUNT._replace(whole=_ESTIMATOR), "comfort/last_update": _AT0,
        # One override's row, as record_override writes it: kept or dropped whole.
        **{f"comfort/history/#/{k}": d._replace(whole="an unreadable cell drops its override's history row")
           for k, d in (("t", _AT), *((k, _R) for k in (
               "delta_c", "indoor_temp", "planned_setpoint", "relative_price")))},
        "mode": Domain("choice", choices=tuple(c.OPERATION_MODES)),
        "sysid/phase": Domain("choice", choices=("idle", "armed")),
        "sysid/kind": Domain("choice", choices=("fit", "ceiling_probe", "power_sweep")),
        "sysid/probe_missed": _FLAG,
        **{f"sysid/{k}": _AT0 for k in ("last_run", "probe_run", "last_attempt")},
    },
    "energy": {
        **{f"{k}_energy_kwh": _Z for k in ("space", "dhw", "total")},
        **{f"{k}_cost": _R for k in ("space", "dhw", "total")},
        "since": _DAY0, "last_tick": _AT._replace(ahead_told=True),
    },
    "ledger": {
        "ledger/months/~": _MONTH, "ledger/months/*/lines/~": _TEXT,
        # MonthlyLedger.add bounds a line to finite only: its kWh are unsigned.
        # A line and a meta mean are each one record (ledger._clean_month).
        "ledger/months/*/lines/*/kwh": _R._replace(whole=_LINE), "ledger/months/*/lines/*/sek": _R._replace(whole=_LINE),
        "ledger/months/*/meta/~": _TEXT, "ledger/months/*/meta/*/sum": _R._replace(whole=_MEAN),
        "ledger/months/*/meta/scenario_live_start/sum": _EPOCH._replace(whole=_MEAN),
        **{f"ledger/months/*/meta/{mean}/count": Domain("int", 1, whole=_MEAN) for mean in ("*", "scenario_live_start")},
        "starts/lifetime": _COUNT, "starts/months/~": _MONTH,
        "starts/months/*": Domain("int", 1), "starts/running": _FLAG,
        # A receipt's reconciling set is one record (ledger.stored_reports);
        # each other field of it is its own.
        "month_reports/~": _MONTH, "month_reports/*/month": _MONTH._replace(whole=_RECEIPT),
        **{f"month_reports/*/{k}/~": _TEXT for k in ("lines", "reasons")},
        **{f"month_reports/*/{k}/*/{e}": _R._replace(whole=_RECEIPT)
           for k in ("lines", "reasons") for e in ("kwh", "sek")},
        "month_reports/*/lines/*/sek": _R._replace(whole=_RECEIPT, required=_LINE_READ),
        "month_reports/*/total_kwh": _R._replace(whole=_RECEIPT),
        "month_reports/*/total_sek": Domain("real", unread=_RESTATED),
        "month_reports/*/compressor_starts": _COUNT,
        "month_reports/*/reasons_reconcile": Domain("flag", null=True, whole=_RECEIPT),
        "month_reports/*/mean_spot_price": _R,
        # R9-UX-6: the billed lines the total adds, and the peak the capacity line prices.
        "month_reports/*/basis/#": Domain("choice", choices=BILLED_LINES, unread=_RESTATED),
        "month_reports/*/capacity_peak_kw": _Z,
        # The contract comparison is one computed result within the receipt.
        "month_reports/*/contract_comparison/month": _MONTH._replace(whole=_COMPARISON),
        **{f"month_reports/*/contract_comparison/{k}": _R._replace(whole=_COMPARISON) for k in (
            "kwh", "hourly_spot_sek", "grid_fee_sek", "monthly_avg_spot_sek", "fixed_sek",
            "load_profile_value_per_kwh")},
        "month_reports/*/contract_comparison/cheapest": Domain(
            "choice", choices=("hourly_spot", "monthly_avg_spot", "fixed"), whole=_COMPARISON),
        # The day book (driving_grade.stored_book): the day keys it, and each
        # accumulator pair is one record.
        "score_day/day": _DAY._replace(whole="the day keys the book: unreadable, only the free-day streak stands"),
        "score_day/kwh": _R._replace(whole=_BOOK_PAIR), "score_day/sek": _R._replace(whole=_BOOK_PAIR),
        "score_day/spot_sum": _R._replace(whole=_BOOK_PAIR), "score_day/spot_h": _Z._replace(whole=_BOOK_PAIR),
        "score_day/free_streak": _Z,
        "operation_score": Domain("real", 0.0, 100.0, null=True),
        "score_day/bought/~": _R, "score_day/bought/*/0": Domain("real", 0.0, whole=_BOUGHT),
        "score_day/bought/*/1": _R._replace(whole=_BOUGHT),
        "operation_drivers/~": Domain("choice", choices=("cheap_hours", "dear_hours")),
        "operation_drivers/*": _R,
        # One computation, recomputed at its next run (_stored_fuse_advisor).
        **{f"fuse_advisor/{k}": d._replace(whole=_ADVICE) for k, d in (
            ("month", _MONTH), ("current_fuse_a", Domain("real", _POS)),
            ("candidate_fuse_a", Domain("real", _POS)), ("candidate_kw", Domain("real", _POS)),
            ("feasible", _FLAG), ("comfort_shortfall_c", _Z), ("worst_margin_kw", _R),
            ("cost_delta_sek_month", _N), ("error", _TEXT))},
        "fuse_advisor_at": _AT0,
        # The price tiles' horizon (price_tiles.py): the shadow solve's
        # overrides, and per local day the sum and count of its monthly figures.
        "price_tiles/~": Domain("choice", choices=TILE_NAMES),
        "price_tiles/*/overrides/~": _TEXT, "price_tiles/*/overrides/*": _R,
        # A day row is one record; price_tiles.restore drops it alone.
        "price_tiles/*/days/#/day": _DAY._replace(whole=_TILE_DAY, required=_TILE_READ),
        "price_tiles/*/days/#/sum": _R._replace(whole=_TILE_DAY, required=_TILE_READ),
        "price_tiles/*/days/#/count": Domain("int", 1, whole=_TILE_DAY, required=_TILE_READ),
        "price_tiles/*/min_room_temperature": _N, "price_tiles/*/computed_at": _AT,
    },
    "dhw_profile": {
        **{f"{k}/#": _DHW_INTENSITY for k in ("hourly_profile", "profile_weekday", "profile_weekend")},
        **{f"{k}_samples": _COUNT for k in ("profile_weekday", "profile_weekend", "cooling")},
        "cooling_rate": Domain("real", c.DHW_COOLING_RATE_MIN, c.DHW_COOLING_RATE_MAX),
        "tank_entity": _SENSOR_ID,
        "updated_at": _AT,
    },
    "dhw_draws": {
        "reservoirs/~": _TEXT, "open_label": Domain("text", null=True),
        "reservoirs/*/#": _Z._replace(order_free="DrawStats.quantile reads a window's events as a multiset"),
        "open_date": _DAY0, "open_kwh": _Z, "tank_entity": _SENSOR_ID,
    },
    "dhw_legionella": {
        # The attempt and its peak are one record: the peak is read only
        # beside a readable attempt (``DhwLegionella.async_load``).
        "last_cycle": _AT0, "last_attempt_peak": _R,
        "last_attempt": _AT0._replace(whole="an unreadable attempt drops its peak with it"),
        "disinfection_owned/#": _TEXT, "disinfection_lost/#": _TEXT, "disinfection_latched": _FLAG,
    },
    "boost": {
        "dhw/until": _AT, "space/until": _AT, "space/since": _AT,
        "block_dhw/until": _AT, "block_space/until": _AT,
        # boost.supply_link's mark: the block wrote OFF over cooling.
        "block_cool_off": _FLAG,
        # The heat-source veto's owner override, written only while on.
        "ignore_extheat_block": _FLAG,
        # The boost's length, written only when not the switch's two hours.
        **{f"{ch}/hours": Domain("real", 0.25, c.BOOST_MAX_HOURS)
           for ch in ("dhw", "space", "block_dhw", "block_space")},
        # #1935: the settling tail runs past the overlay's own window.
        "space_settle/until": Domain("instant", ahead_h=c.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS),
        "space_settle/boosted_h": Domain("real", 0.0, _SPAN_MAX_H, null=True),
    },
    "notifier": {"sent/~": _TEXT, "sent/*": _TEXT},
    # off_restore.py: each armed consumer and the baseline its restore writes,
    # null for a consumer with a fixed neutral (the heat-curve offset: 0).
    # An armed entry is the entity beside its baseline (async_arm); a bare
    # number is an earlier release's entry, which _armed_of still reads.
    "off_restore": {
        "armed/~": _TEXT, "armed/*": Domain("real", null=True),
        "armed/*/entity_id": _TEXT._replace(whole=_ARMED), "armed/*/value": _R._replace(whole=_ARMED),
    },
    "away": {"active": _FLAG, "return_time": _AT0, "migrated_helpers": _FLAG},
    "hybrid_source": {"enabled": _FLAG, "manual": _FLAG},
    "pump_duty": {
        # Each written slot is one (value, at) record: ``load_record`` keeps
        # the pair whole or drops it, a value without its time being no write.
        "written/mode/0": _TEXT._replace(whole=_WRITTEN),
        "written/dhw_setpoint/0": _R._replace(whole=_WRITTEN),
        "written/space_setpoint/0": _R._replace(whole=_WRITTEN),
        # The silent switch (#1911) and the GCHV night-mode registers (#1913)
        # are held slots on the same record (``arbiter_record.writable``).
        "written/silent/0": _FLAG._replace(whole=_WRITTEN),
        # A loop move's dropped space write (``pump_arbiter._note_sent``).
        "dropped/space_setpoint": _R,
        **{f"written/night_{e}_hour/0": Domain("int", 0, 23, whole=_WRITTEN) for e in ("start", "end")},
        **{f"written/night_{e}_minute/0": Domain("int", 0, 59, whole=_WRITTEN) for e in ("start", "end")},
        **{f"written/{k}/1": _AT._replace(whole=_WRITTEN) for k in (
            "mode", "dhw_setpoint", "space_setpoint", "silent",
            "night_start_hour", "night_start_minute", "night_end_hour", "night_end_minute",
        )},
        # Each night register's reading before the first write, the off
        # restore's baseline for it (D16-s3-01).
        "night_before/silent": _FLAG,
        **{f"night_before/night_{e}_hour": Domain("int", 0, 23) for e in ("start", "end")},
        **{f"night_before/night_{e}_minute": Domain("int", 0, 59) for e in ("start", "end")},
        # The duty ledger's closed rows (``duty_ledger.close``), each checked
        # again by ``duty_ledger.restored_row``.
        "log/#/start": _AT._replace(ahead_told=True), "log/#/verdict": Domain("choice", choices=STORED_VERDICTS),
        "log/#/planned": Domain("choice", null=True, choices=("dhw", "space", "both", "idle")),
        "log/#/actual": Domain("choice", null=True, choices=("dhw", "space", "idle")),
        "log/#/tank_open": Domain("real", null=True), "log/#/tank_close": Domain("real", null=True),
        "log/#/dhw_min": Domain("int", 0, PLAN_STEP_MINUTES), "log/#/seen_min": Domain("int", 0, PLAN_STEP_MINUTES),
        "log/#/writes/#/0": Domain("int", 0, PLAN_STEP_MINUTES - 1),
        "log/#/writes/#/1": Domain("choice", choices=("supply", "mode")),
        "log/#/writes/#/2": Domain("choice", choices=(True, False, MODE_HEAT, MODE_DHW, MODE_HEAT_DHW)),
        "log/#/writes/#/3": Domain("choice", choices=WRITE_REASONS),
    },
    # duty_switch.py: per direction the decayed counts, latch, off times and tallies;
    # and the learned hot-water approach (dhw_approach.py): kept legs, raised flag, short tally.
    "duty_switch": {
        **{f"directions/{d}/{leaf}": domain
           for d in ("dhw_space", "space_dhw") for leaf, domain in {
               "k": _DS_WEIGHT, "kept_w": _DS_WEIGHT,
               "decayed_at": Domain("instant", null=True, whole=_DUTY_SWITCH),
               "first_day": _DS_DAY, "last_day": _DS_DAY,
               "usable": Domain("flag", whole=_DUTY_SWITCH),
               "off_s/#": Domain("real", 0.0, 86400.0, whole=_DUTY_SWITCH),
               **{t: Domain("int", 0, 10**9, whole=_DUTY_SWITCH) for t in ("stopped", "kept", "void", "censored")},
           }.items()},
        "dhw_approach/samples/#/0": Domain("real", _POS, 1440.0, whole=_APPROACH),
        **{f"dhw_approach/{leaf}": Domain("flag", whole=_APPROACH)
           for leaf in ("samples/#/1", "samples/#/2", "raised")},
        "dhw_approach/short": Domain("int", 0, 10**9, whole=_APPROACH),
    },
    # slab_keep.py: each slab's last estimate and the instant they held (#4239).
    "slab_state": {"slab_c": _R, "upper_slab_c": _R, "at": _AT._replace(ahead_told=True)},
    # room_source.py: decayed stored mass heat and ignition clocks per slot (#4244), and the
    # learned surface coefficient and decay time with their sample counts (D3b).
    "room_source": {
        **{f"{s}/{k}": v for s in ("a", "b") for k, v in {
            "stored_kwh": Domain("real", 0.0, 500.0),
            "core_lead_kwh": Domain("real", 0.0, 500.0),
            "firing_since": _AT0,
            "ignition_surface_c": Domain("real", -20.0, 300.0, null=True),
            "at": _AT._replace(whole="bad room-source timestamp drops the slot's decayed charge"),
            "surface_coeff": Domain("real", 0.005, 2.0),
            "decay_hours": Domain("real", 0.25, 48.0),
            **{count: Domain("int", 0, 10**9) for count in ("coeff_samples", "tau_samples")},
        }.items()},
    },
    # room_history.py: comma-joined centi-unit columns, one per room and field and
    # one per house field; ``room_history.loaded`` checks each cell's range and length,
    # and drops the rows ahead of the clock itself: a row is a cell of every column.
    "room_history": {
        "times": Domain("text", whole="a bad row time empties the ring"),
        "rooms/~": _TEXT,
        **{f"rooms/*/{f}": Domain("text", whole="a bad cell drops that room's ring") for f in ("t", "target", "call")},
        **{f"house/{f}": Domain("text", whole="a bad cell nulls the house columns")
           for f in ("outdoor", "return", "power", "space")},
    },
    # fault_log.py: closed rows [start_s, end_s, code, late], the open row
    # [start_s, code] and the per-code tally [count, total_s, last_end_s].
    "fault_log": {
        path: domain._replace(whole="fault_log.loaded starts the record afresh on any field outside this")
        for path, domain in {
            "since_s": _COUNT_AT, "dropped": _COUNT,
            "source": Domain("choice", null=True, choices=("text", "bitmap", "flag")),
            "episodes/#/0": _COUNT_AT, "episodes/#/1": _COUNT_AT, "episodes/#/2": Domain("text", null=True),
            "episodes/#/3": _FLAG,
            "open": _ABSENT, "open/0": _COUNT_AT, "open/1": Domain("text", null=True),
            "codes/~": _TEXT, "codes/*/0": _COUNT, "codes/*/1": _COUNT, "codes/*/2": _COUNT_AT,
        }.items()
    },
    # A user command, executed as given or not at all: ``ManualOverride.from_dict``
    # raises on a bad expiry or slot and the loader discards the plan whole.
    "manual_plan": {
        **{f"{k}_slots": _ABSENT._replace(whole=_COMMAND) for k in ("space", "dhw")},
        **{f"{k}_slots/#/{e}": _AT._replace(whole=_COMMAND) for k in ("space", "dhw") for e in ("start", "end")},
        "expires_at": _AT._replace(whole=_COMMAND), "created_at": _AT0,
    },
    "snapshots": {
        # A factory reset's undo point holds whole documents (coordinator._FACTORY_VOID's stores).
        **{f"snapshots/#/before_reset/stores/{name}": name for name in (
            "thermal_learning", "dhw_profile", "dhw_draws", "price_model", "accuracy", "duty_switch", "room_source")},
        "snapshots/#/taken_at": _AT, "snapshots/#/healthy": _FLAG, "snapshots/#/accuracy": _ABSENT,
        "snapshots/#/alarmed_at_capture": _FLAG,
        "snapshots/#/unhealthy_input": Domain("text", null=True),
        "snapshots/#/accuracy/samples": Domain("int", 0, HISTORY_LENGTH),
        "snapshots/#/accuracy/temperature_mae": _Z0,
        **{f"snapshots/#/accuracy/{k}": _N for k in (
            "temperature_bias", "power_ratio", "cost_error_percent")},
        "snapshots/#/accuracy/realised_cost": _R, "snapshots/#/accuracy/predicted_cost": _R,
        "snapshots/#/accuracy/trust": Domain("real", 0.0, 1.0),
        "snapshots/#/accuracy/lead_sigma/~": Domain(
            "choice", choices=tuple(f"{h:g}h" for h in LEAD_BUCKETS)),
        "snapshots/#/accuracy/lead_sigma/*": _Z,
        **{f"snapshots/#/learners/{k}": k for k in (
            "thermal_learning", "dhw_profile", "dhw_draws", "duty_switch", "room_source")},
        "snapshots/#/learners/price_model": "price_model/model",
        **{f"snapshots/#/learners/{k}": f"accuracy/{k}" for k in ("accuracy", "comfort", "defrost")},
        "bias_days": _COUNT, "last_day": _DAY0, "streak_started": _DAY0,
        "drift_inputs_healthy": _FLAG, "alarmed": _FLAG,
    },
    # The debug collector's ring (#1939). A snapshot is the payload as JSON
    # text: its plan instants lie ahead of the clock by design.
    "debug": {
        "started_at": _AT, "final": _FLAG,
        **{f"rows/#/{k}": d._replace(whole=_CYCLE_ROW) for k, d in {
            "t": _AT, "mode": _TEXT, "action_mode": _TEXT, "heat_pump_on": _FLAG,
            **{k: _R for k in ("action_kw", "weather_stale_h", "indoor_temp", "outdoor_temp", "dhw_temp")},
            **{k: _Z for k in ("solve_wall_ms", "payload_solve_time_ms")},
            **{k: _COUNT for k in ("solve_failures", "prices_rows")},
            # The accuracy tracker's own sample declarations.
            **{f"accuracy_sample/{k[len('samples/#/'):]}": d
               for k, d in _ACCURACY.items() if k.startswith("samples/#/") and isinstance(d, Domain)},
            # #2271: the release that wrote the row (#2209's forward-carry).
            "version": _TEXT,
        }.items()},
        # A snapshot is one row (t, cycle, data): ``debugger._kept`` keeps it or drops it.
        **{f"snapshots/#/{k}": d._replace(whole=_SNAPSHOT_ROW)
           for k, d in (("t", _AT), ("cycle", _COUNT), ("data", _TEXT))},
        # #1940: the self-tests' results, as their JSON text (the snapshots' precedent).
        "self_tests": _TEXT,
        # #2814: when they ran, so a download can say how old they are.
        "self_tests_at": _AT,
        # Part F (R10-DRAW-MAP-EVIDENCE): each row's learner freeze and input
        # verdict; the minute trace's blocks, one text column per config key;
        # one row per collector load, close and start.
        "rows/#/learners_frozen": _FLAG, "rows/#/freeze_reason": _TEXT,
        "rows/#/input_health": _TEXT,
        "trace/#/start": _AT, "trace/#/n": _COUNT, "trace/#/gap": _TEXT,
        "trace/#/cols/~": _TEXT, "trace/#/cols/*": _TEXT,
        "lifecycle/#/t": _AT, "lifecycle/#/event": _TEXT, "lifecycle/#/version": _TEXT,
        **{f"issued_forecasts/#/{k}": d._replace(whole=_FORECAST_ROW) for k, d in {
            "t": _AT, "n": Domain("int", 1), "step_minutes": Domain("int", 1, 60),
            "price_source": Domain("choice", choices=c.PRICE_SOURCES),
            "weather_stale_h": _Z, "weather_fabricated": _FLAG,
        }.items()},
        "issued_forecasts/#/cols/~": _TEXT._replace(whole=_FORECAST_ROW),
        "issued_forecasts/#/cols/*": _TEXT._replace(whole=_FORECAST_ROW),
    },
    "scenario_offer": {
        "install_declined": _FLAG,
        "connect_offered": _FLAG,
        "connect_declined": _FLAG,
    },
}


@functools.cache
def _tries() -> dict[str, dict[str, Any]]:
    """``DOMAINS`` as one path trie per store, aliases linked in place; built
    once, as ``DOMAINS`` is fixed at import and no reader writes the trie."""
    tries: dict[str, dict[str, Any]] = {name: {} for name in DOMAINS}
    aliases = []
    for name, table in DOMAINS.items():
        for pattern, domain in table.items():
            node = tries[name]
            *head, last = pattern.split("/")
            for seg in head:
                node = node.setdefault(seg, {})
            if isinstance(domain, str):
                aliases.append((node, last, domain.split("/")))
            elif last == "~":
                node["~"] = domain
            else:
                node.setdefault(last, {})[""] = domain
    for node, last, (target, *prefix) in aliases:
        node[last] = tries[target]
        for seg in prefix:
            node[last] = node[last][seg]
    return tries


def _child(node: Mapping[str, Any], key: str, wildcard: str) -> dict[str, Any]:
    """The trie node a stored ``key`` descends to: its own, else the wildcard's.

    Never a declaration: ``""`` and ``"~"`` hold a node's ``Domain``s, so a
    stored key spelled so is a data key like any other, not a step into them
    (a corrupt leaf that did so raised out of the load and lost the store).
    """
    child = node.get(key)
    if not isinstance(child, dict):
        child = node.get(wildcard)
    return child if isinstance(child, dict) else {}


def _flags_apart(value: Any, node: Mapping[str, Any]) -> Any:
    """``value``, a store's document walked against its ``DOMAINS`` trie ``node``,
    with each ``bool`` where a number is declared, and anything but a ``bool``
    where a flag is, read as absent (``None``).

    Python counts a flag as an ``int``, so a loader's ``isinstance(x, (int,
    float))`` admits a stored ``true`` as 1.0 (round-11 sweep P1). No writer
    stores a flag where ``_declares_number`` holds (a real, an int or a choice
    of numbers), and ``in_domain`` refuses one there. A loader's ``bool(x)``
    likewise admits the text ``"false"`` as true (D1-s2-73). Read
    here, at the one load boundary, as the absent value each loader already
    defaults, so no loader repeats the exclusion. A field the trie does not
    declare passes untouched: the load never rewrites what it cannot name.
    """
    if isinstance(value, dict):
        return {k: _flags_apart(v, _child(node, k, "*")) for k, v in value.items()}
    if isinstance(value, list):
        return [_flags_apart(v, _child(node, str(i), "#")) for i, v in enumerate(value)]
    domain = node.get("")
    if not isinstance(domain, Domain):
        return value
    mistyped = _declares_number(domain) if isinstance(value, bool) else domain.kind == "flag"
    return None if mistyped else value


def _scalar_domain(node: dict[str, Any]) -> Domain | None:
    """The domain when this node declares one value, not a container of them.

    A container walked in place of that value yields no leaf -- an empty list
    has no element to check -- so the declaration would go unread and a list
    where a number belongs would be admitted.
    """
    domain = node.get("")
    return domain if isinstance(domain, Domain) and set(node) <= {""} else None


def _fields(node: dict[str, Any], value: Any, path: tuple[Any, ...], out: list[Any]) -> None:
    scalar = _scalar_domain(node)
    if scalar is not None and isinstance(value, (dict, list)):
        out.append((path, False, scalar, value))
        return
    if isinstance(value, dict):
        for key, child in value.items():
            if not isinstance(node.get(key), dict):
                out.append((path + (key,), True, node.get("~") if "*" in node else None, key))
            _fields(_child(node, key, "*"), child, path + (key,), out)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _fields(_child(node, str(index), "#"), child, path + (index,), out)
    else:
        out.append((path, False, node.get(""), value))


def stored_fields(name: str, payload: Any) -> list[tuple[tuple[Any, ...], bool, Domain | None, Any]]:
    """``(path, is_key, declared domain or None, value)`` per stored leaf and map key."""
    out: list[Any] = []
    _fields(_tries().get(name, {}), payload, (), out)
    return out


def _declared(domain: Domain | None, value: Any, key: bool) -> bool:
    """Whether a stored field is declared and inside its declaration: the one rule."""
    return domain is not None and in_domain(domain, value, key)


def _incomplete(node: Mapping[str, Any], value: Any) -> bool:
    """Whether ``value``, walked against trie ``node``, holds a record lacking
    a field declared ``required``, or a non-mapping where such a record belongs."""
    needed = {k for k, child in node.items() if isinstance(child, dict)
              and isinstance(child.get(""), Domain) and child[""].required}
    if needed and not (isinstance(value, dict) and needed <= value.keys()):
        return True
    if isinstance(value, dict):
        nested = [(_child(node, k, "*"), v) for k, v in value.items()]
    elif isinstance(value, list):
        nested = [(_child(node, str(i), "#"), v) for i, v in enumerate(value)]
    else:
        nested = []
    return any(_incomplete(child, v) for child, v in nested)


def admitted(name: str, payload: Any) -> bool:
    """Whether every field of ``payload`` -- store ``name``'s payload, or a
    fragment of it from its root -- is declared and inside its declaration,
    and every record in it carries each field declared ``required``.

    For a loader whose stored record is opaque to it (a presentation dict
    it republishes whole) and that drops the record rather than repair it.
    """
    return (all(_declared(d, v, k) for _p, k, d, v in stored_fields(name, payload))
            and not _incomplete(_tries().get(name, {}), payload))


def off_domain(key: str, payload: Any) -> list[str]:
    """The ``/``-joined path of every field of ``payload``, the document of the
    store keyed ``key``, that is undeclared or outside its declaration, in walk
    order (a map key and its value may both be listed). A key no ``DOMAINS``
    entry names declares nothing, so every field of its document is off.
    """
    return [
        "/".join(map(str, path)) for path, is_key, domain, value in stored_fields(store_name(key) or "", payload)
        if not _declared(domain, value, is_key)
    ]


def _saved_back(key: str, payload: Any, bounded: Sequence[str]) -> bool:
    """Whether a load of the store keyed ``key`` may save ``payload``, none of its ``bounded`` paths ``ahead_told``."""
    told = {"/".join(map(str, p)) for p, _k, d, _v in stored_fields(store_name(key) or "", payload) if d and d.ahead_told}
    return told.isdisjoint(bounded)


def quarantines(payload: Any) -> bool:
    """Whether the next load would scrub a poisoned leaf of ``payload`` (``_sanitize``)."""
    return bool(_sanitize(payload) != payload)


def _where(store: Any) -> str:
    """``store``'s key, as the log and the repairs name it."""
    return str(getattr(store, "key", None) or getattr(store, "_key", "store"))


def store_name(key: str) -> str | None:
    """The ``DOMAINS`` entry a store key names (its longest matching suffix)."""
    names = [name for name in DOMAINS if key.endswith("_" + name)]
    return max(names, key=len) if names else None


def _log_off_domain(store: Any, data: Any) -> None:
    """Name the stored fields no declaration covers, or that lie outside theirs.

    Diagnostic only: each loader enforces its fields' domains, and a field no
    entry in ``DOMAINS`` declares is refused by the standing sweep, not here.
    """
    where = str(getattr(store, "key", None) or getattr(store, "_key", "store"))
    off = off_domain(where, data) if store_name(where) else []
    if off:
        _LOGGER.debug("%s: %d stored field(s) off their declared domain: %s", where, len(off), off[:5])


async def load_mapping(store: Any, what: str) -> dict[str, Any] | None:
    """``store``'s payload when it is a dict, else ``None``; a failed load is logged and reads as none.

    The one prelude of every restore that starts from nothing on a bad read (boost, away, the pump arbiter).
    """
    try:
        raw = await store.async_load()
    except Exception as err:  # noqa: BLE001
        _LOGGER.debug("Could not load %s: %s", what, err)
        return None
    return raw if isinstance(raw, dict) else None


async def save_held(owner: Any, what: str, save: Callable[[], Awaitable[object]]) -> bool:
    """Run ``save``; whether it landed. A failure is held per ``(owner, what)``.

    D1-s3-05: every persist handler logged its failure at DEBUG, so a save that
    failed on every pass, or a payload builder that raised, stopped the store
    persisting with nothing above Home Assistant's default level. ``save``
    builds its payload inside the call, so a builder bug is held with the
    transport failures: an ERROR with its traceback when the outage starts,
    DEBUG while it holds, ``Resolved`` on the first save that lands
    (``log_held``). ``owner`` outlives the call, as ``log_held`` requires: the
    kept store, or the coordinator where a store is built per call; a record
    dataclass is unhashable and cannot key the latch.
    """
    key = "persist_" + what.replace(" ", "_")
    try:
        await save()
    except Exception as err:  # noqa: BLE001 - a lost save never breaks its caller
        log_held(owner, key, True, "Could not persist %s: %s", what, err, exc_info=err)
        return False
    log_held(owner, key, False)
    return True

class _Reads:
    """The reads of one store key in flight, whichever store object runs them (D1-s2-74).

    Keyed, as ``_UNREAD`` is: several modules build a store per call, so a
    save from one object must wait for the latest load another started.
    """

    #: The latest read, kept until the next one, and the tasks reading.
    latest: asyncio.Future[None] | None = None
    tasks: frozenset[asyncio.Task[Any] | None] = frozenset()


_READS: dict[str, _Reads] = {}


class QuarantiningStore(Store[_StorePayload]):
    """A ``Store`` whose ``async_load`` scrubs poisoned numeric leaves.

    The finiteness and magnitude properties live here, at the single
    persistence boundary, instead of at each loader seam. A corrupted store
    reaches a loader already sanitized, so a poisoned leaf becomes that
    loader's own absent-data default and nothing poisoned is reachable from
    the live model — whatever store, field or class the poison arrived in.
    """

    #: Digest of the payload the last ``async_save_if_changed`` saw accepted;
    #: ``None`` once anything else wrote the store, or before any write.
    _digest: str | None = None

    def __init__(
        self,
        hass: Any,
        version: int,
        key: str,
        *args: Any,
        lead: timedelta | None = timedelta(0),
        naive_zone: tzinfo | None = None,
        **kwargs: Any,
    ) -> None:
        """``lead``: how far ahead of the clock a stored instant may lie.

        Zero for a store of things that happened; the longest legitimate lead
        for one holding expiries (a boost's maximum); ``None`` only for a
        store of user-set instants no system bound governs. ``naive_zone``:
        the one zone the store's loader reads every naive instant in,
        the one it passes ``drift.stored_instant``; unstated, a naive instant
        is held to both that rule's zones, UTC and Home Assistant's.
        """
        super().__init__(hass, version, key, *args, **kwargs)
        #: Where a version mismatch is surfaced (``_surface_version``).
        self._issue_hass = hass
        self._major = version
        self._store_key = key
        self._reads = _READS.setdefault(key, _Reads())
        self._lead = lead
        self._naive_zone = naive_zone
        #: Paths of the instants the last load rewrote to the bound.
        self.bounded: list[str] = []

    @contextmanager
    def _in_flight(self) -> Iterator[None]:
        """Mark this task's read as the one a save waits for, until the block ends."""
        self._reads.latest = reading = asyncio.get_running_loop().create_future()
        task = asyncio.current_task()
        self._reads.tasks = self._reads.tasks | {task}
        try:
            yield
        finally:
            self._reads.tasks = self._reads.tasks - {task}
            reading.set_result(None)

    async def _async_read(self) -> tuple[_StorePayload | None, list[str]]:
        """The document scrubbed and bounded, and the paths bounded; no verdict on who may save."""
        where = _where(self)
        node = _tries().get(store_name(where) or "", {})
        data = self._scrubbed(await super().async_load(), node, where)
        hits: list[str] = []
        if self._lead is not None:
            bound = dt_util.as_utc(dt_util.now()) + self._lead
            data = _bound_instants(data, bound, where, self._naive_zone, hits, (), node)
        return cast(_StorePayload | None, data), hits

    async def async_load(self) -> _StorePayload | None:
        """The document, for the owner, which installs it: this read alone decides whether saves are blocked."""
        with self._in_flight():
            try:
                _NEWER_ON_DISK.discard(self._store_key)
                data, self.bounded = await self._async_read()
                _UNREAD.pop(self._store_key, None)
                if self.bounded and _saved_back(_where(self), data, self.bounded):
                    # Saved as bounded, so no later boot bounds it afresh and re-opens
                    # its window (#4481). A reader's save does not wait on its own load.
                    await save_held(self._issue_hass, f"the bounded {_where(self)}", lambda: self.async_save(data))
                _log_off_domain(self, data)
                for held in ("unread", "version"):
                    log_held(self._issue_hass, f"store_{held}_{self._store_key}", False)
                return data
            except _DOWNGRADE:
                _NEWER_ON_DISK.add(self._store_key)
                self._surface_version("store_version_newer", "it was saved by a newer release than this one")
                raise
            except NotImplementedError:  # read, at a version no migration reads: a reset, saved
                _UNREAD.pop(self._store_key, None)
                raise
            except asyncio.CancelledError:  # nothing installed: a save is refused, and says so (a shutdown makes none)
                _UNREAD.setdefault(self._store_key, _unread_text(self._store_key, "its read was cancelled"))
                raise
            except Exception as err:
                _UNREAD[self._store_key] = _unread_text(self._store_key, f"could not be read ({err})")
                # Latched on hass: a loader that reads again each cycle warns once.
                log_held(self._issue_hass, f"store_unread_{self._store_key}", True, _UNREAD[self._store_key])
                raise

    async def async_peek(self) -> _StorePayload | None:
        """The document, for a caller that does not install it as this store's state.

        Whether saves are blocked is the owner's read's to decide (#4496), so
        this one records no verdict, landed or failed. It starts once the read
        in flight is over: Home Assistant parks a second load on the first, so
        a cancelled peek would otherwise break the owner's read, or the reverse.
        """
        while self._reads.latest is not None and not self._reads.latest.done():
            await self.async_wait_for_read()
        with self._in_flight():
            return (await self._async_read())[0]

    def _scrubbed(self, raw: Any, node: Mapping[str, Any], where: str) -> Any:
        """``raw`` without its unreadable leaves; ``None`` for a declared store whose root is no mapping.

        Whatever that rewrites is named in one WARNING a load (#4483).
        """
        if node and raw is not None and not isinstance(raw, dict):
            _LOGGER.warning("%s: the stored document is a %s, not a mapping; read as none", where, type(raw).__name__)
            return None
        data = _flags_apart(_sanitize(raw), node)
        lost = _rewritten(raw, data)
        if lost:
            _LOGGER.warning("%s: %d stored field(s) unreadable, read as absent: %s", where, len(lost), lost[:5])
        return data

    async def _async_migrate_func(
        self, old_major_version: int, old_minor_version: int, old_data: Any
    ) -> Any:
        """Home Assistant's migration hook; this default migrates nothing.

        Home Assistant calls it when a stored document's version differs from
        this store's. A store whose version is bumped overrides it (a subclass),
        and the standing sweep refuses a version above 1 on a store that does
        not (``tests/finite_boundary.py``, #1740). Reached anyway -- an override
        handed a version it does not know -- a major mismatch is surfaced, where
        the loader would otherwise reset at DEBUG; then ``NotImplementedError``,
        the base hook's own answer, so the document is not re-saved unmigrated
        and a minor-only mismatch is read as stored, as Home Assistant does.
        """
        # The declared floor hands a downgrade here rather than refusing it.
        if old_major_version > self._major:
            _NEWER_ON_DISK.add(self._store_key)
        if old_major_version != self._major:
            self._surface_version(
                "store_version", f"it was saved at version {old_major_version} and this release reads "
                f"{self._major}", stored=str(old_major_version), reads=str(self._major))
        raise NotImplementedError

    def _surface_version(self, key: str, detail: str, **numbers: str) -> None:
        """A WARNING (``detail``) and a ``key`` repair from ``numbers``, never the prose (#3798).

        Latched on hass, as the unread one is: a loader that reads again each cycle warns once.
        """
        where = _where(self)
        log_held(
            self._issue_hass, f"store_version_{self._store_key}", True,
            "%s: %s; no migration reads it, so its loader starts afresh", where, detail,
        )
        create_issue(
            self._issue_hass, c.DOMAIN, f"store_version_{where}",
            is_fixable=False, severity=ir.IssueSeverity.WARNING,
            translation_key=key,
            translation_placeholders={"store": where, **numbers},
        )

    async def async_save(self, data: Any) -> None:
        """Save, once this store's read in flight, if any, has landed.

        A save of a whole payload built from memory that runs before the
        startup read lands replaces the persisted state with the fresh
        defaults that read is about to install (round 9, D1-s2-52: five
        coordinator writers lost persisted learned state this way; R6's
        mode setter hit it before them). Waiting here, in the store itself,
        is the property rather than a per-writer discipline: no save this
        type can express clobbers its own pending read. Nor a newer
        release's document the last load could not read: the loader starts
        afresh in memory, and reinstalling that release finds it intact
        (#1869). A reading task does not wait: Home Assistant saves a
        migration's result from inside the load, and waiting there would wait
        on itself (#1740) -- or on a second load, which Home Assistant parks
        on the first (#1869). Nor a document the last load could not read at
        all: the loader's defaults are not the state on disk (#4496).
        """
        self._digest = None
        if asyncio.current_task() not in self._reads.tasks:
            await self.async_wait_for_read()
        if self.keeps_document():
            if self._store_key in _UNREAD:  # said already after a failed read; first here after a cancelled one
                log_held(self._issue_hass, f"store_unread_{self._store_key}", True, _UNREAD[self._store_key])
            _LOGGER.debug("%s: a newer release's or an unread document is kept; not saved", self._store_key)
            return
        await super().async_save(data)

    def keeps_document(self) -> bool:
        """Whether the document on disk is one no save may replace: a newer release's, or one not read."""
        return self._store_key in _NEWER_ON_DISK or self._store_key in _UNREAD

    async def async_read_landed(self) -> bool:
        """Whether this store's document was read, once any read in flight is over.

        For a factory reset, whose undo point is the documents as read: with
        one unread it would keep defaults, so the reset is refused whole.
        """
        await self.async_wait_for_read()
        if self.keeps_document():
            _LOGGER.warning("%s: could not be read, so a factory reset would lose it and is refused; restart "
                            "Home Assistant, or delete the file to start over", self._store_key)
        return not self.keeps_document()

    async def async_replace(self, data: Any) -> None:
        """Save ``data`` over a document no read landed on: a user's undo, whole and deliberate."""
        _UNREAD.pop(self._store_key, None)
        await self.async_save(data)

    async def async_save_if_changed(self, data: Any) -> None:
        """``async_save``, unless this store last accepted exactly ``data``.

        For a writer that runs every cycle and mostly changes nothing: a
        rewrite is disk wear. The digest is the store's own, so it describes
        what this store holds and no other writer can go round it -- a plain
        ``async_save`` forgets it -- and it is recorded only after the save
        returned, so a failed write is retried, not skipped as written.
        """
        digest = hashlib.sha256(json.dumps(data, sort_keys=True, default=str).encode()).hexdigest()
        if digest == self._digest:
            return
        await self.async_save(data)
        self._digest = None if self.keeps_document() else digest

    async def async_wait_for_read(self) -> None:
        """Return once the read in flight, if any, has landed.

        A writer that saves its whole payload from memory waits here first: a
        write before a startup read lands replaces the stored state with the
        fresh defaults that read is about to overwrite (R6, round 9: a mode set
        during startup zeroed the comfort learner). Shielded, so a cancelled
        writer does not cancel the future another writer awaits.
        """
        if self._reads.latest is not None:
            await asyncio.shield(self._reads.latest)


class LedgerStore(QuarantiningStore[_StorePayload]):
    """The money store; v2 stamps what a v1 document holds as the old basis."""

    async def _async_migrate_func(
        self, old_major_version: int, old_minor_version: int, old_data: Any
    ) -> Any:
        if old_major_version == 1 and isinstance(old_data, dict):
            return migrate_ledger_v1(old_data)
        return await super()._async_migrate_func(old_major_version, old_minor_version, old_data)
