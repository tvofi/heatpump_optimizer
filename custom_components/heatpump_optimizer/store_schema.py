"""What each persisted store may hold: the declared domain of every stored field.

``DOMAINS`` and the walk over a payload against it. ``store.py`` applies these
at the load boundary; a module that only asks whether a record is admitted
reads them here, without the ``Store`` class.
"""

from __future__ import annotations

import functools
import math
from collections.abc import Mapping
from datetime import date, datetime, timedelta
from typing import Any, NamedTuple

from . import const as c
from .comfort_learning import COMFORT_WEIGHT_MAX, COMFORT_WEIGHT_MIN
from .curve_learning import BIAS_MAX, BIAS_MIN
from .emitter_learning import SCALE_MAX, SCALE_MIN, START_MAX, START_MIN
from .draw_range import ASK_FOLLOWS, ASK_IGNORED, ASK_PENDING, MAP_COLUMNS, RUNNING_FLOOR_KW
from .price_tiles import TILE_NAMES
from .const import (
    DEFROST_STORE_VERSION,
    DERATE_MAX,
    DERATE_MIN,
    HISTORY_LENGTH,
    LEAD_BUCKETS,
)
from .drift import DRIFT_LEADS_H, REFERENCE_PRIOR_COV, STAT_CAP_FACTOR
from .duty_ledger import STORED_VERDICTS, WRITE_REASONS
from .plan_step import PLAN_STEP_MINUTES
from .pump_mode import MODE_DHW, MODE_HEAT, MODE_HEAT_DHW
from .flow_lift import FLOW_BIAS_CLAMP_K, FLOW_SUPPLY_MAX_C
from .fabric_learning import SENSOR_LEARNERS
from .freq_control import FREQ_DECILES, FREQ_MAX_KW_PER_HZ
from .ledger import BILLED_LINES
from .price_model import (
    QUARTER_FACTOR_MAX, QUARTER_FACTOR_MIN, RESIDUAL_VAR_MAX, SHAPE_MAX, SHAPE_MIN, is_iso_day,
)
from .zone_groups import is_valid_group_id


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
    epoch_s: float = 0.0
    ahead_unset: bool = False
    ahead_told: bool = False


def _parses(value: Any, parse: Any, size: int) -> bool:
    try:
        return isinstance(value, str) and len(value) >= size and bool(parse(value))
    except ValueError:
        return False


def _number(value: Any, domain: Domain) -> bool:
    return (number := c.typed_number(value)) is not None and domain.lo <= number <= domain.hi


def _declares_number(domain: Domain) -> bool:
    """Whether a field so declared holds a number: a ``real``, an ``int``, or a
    ``choice`` whose members are all numbers (``LEAD_BUCKETS``), a flag none."""
    if domain.kind in ("real", "int"):
        return True
    real = Domain("real")
    return domain.kind == "choice" and bool(domain.choices) and all(_number(m, real) for m in domain.choices)


_KINDS: dict[str, Any] = {
    "real": _number,
    "int": lambda v, d: c.typed_int(v) is not None and _number(v, d),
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
#: A completion is its time and its confirmation together.
_CONFIRMED = "a completion without both its time and its confirmation is not one"
UNDECLARED = Domain("text")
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
#: The DHW profile: normalize_profile's clip is [0.2, 3.5]. Fresh installs
#: seed via normalize_profile (dhw_learning.py); floor stays zero for stored
#: pre-projection records. dhw_learning imports this module, so the ceiling
#: is a literal, held equal to its own by Arm 6.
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
_DRAW_KEY = "the configuration keys the record: unreadable, the samples and the latch are dropped with it"
#: ``DrawRange.from_dict`` keeps a record and drops an unreadable row: one
#: sample (drawn, asked) or one ceiling reading (drawn, when) is read whole,
#: and a command is its (written, ceiling) pair or none.
_DRAW_ROW = "an unreadable cell drops its row's sample, or its command pair, never the record"
#: A metered running draw: one at or below standby is not a running one, and is dropped.
_RUNNING_KW = Domain("real", math.nextafter(RUNNING_FLOOR_KW, math.inf))

_TOLD = "an unreadable part drops its telling, and the message comes once more"
_COLD = "the cold watch is one state: an unreadable part restarts it, and the spell counts anew"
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
    # The drift watch's (lead hours, summed error, settled promises) rows per local date.
    "drift_days/~": _DAY, "drift_days/*/#/0": Domain("choice", choices=DRIFT_LEADS_H, whole="a row without its three cells is dropped"),
    "drift_days/*/#/1": _R._replace(whole="a row without its three cells is dropped"),
    "drift_days/*/#/2": Domain("int", 1, whole="a row without its three cells is dropped"),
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
    "draw/engaged": _FLAG, "draw/top_borne": _FLAG,
    # R10-DRAW-MAP-EVIDENCE: the steady-run map rows, one comma-separated
    # string per column, empty where one row's only cell is unread; a record
    # without them reads empty (draw_range._stored_map).
    **{f"draw/map_rows/{name}": Domain("text", null=True) for name in MAP_COLUMNS},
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
_RATIO = "a learned ratio and its sample count are one record: a ratio refused or superseded at the load takes its count along"
_EMITTERS = "the emitters' evidence is one set of scores between two end points: an unreadable part drops it whole"
#: How far the emitters stand between the nameplate and the first value: the earlier evidence's, and the learner's seed.
_POSITION = Domain("real", 0.0, 1.0, whole=_EMITTERS)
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

#: The sensors learned evidence is fitted on.
_LEARNER_SENSORS = tuple(SENSOR_LEARNERS)

#: The id of a sensor evidence was fitted on, "" where unset; null is an unreadable one, which voids nothing.
_SENSOR_ID = Domain("text", null=True)

DOMAINS: dict[str, dict[str, Domain | str]] = {
    "thermal_learning": {
        "buffer_cooling_rate": Domain("real", _POS, whole=_RATIO), "buffer_tank_volume_anchor": Domain("real", 0.0, whole=_RATIO, unread="re-derived from buffer_tank_volume on save; load resets cooling rate on size edit"),
        "house_heat_loss_anchor": Domain("real", _POS, unread=(
            "re-derived from the configured loss on save; the load reads it to re-anchor the scale")),
        "house_heat_loss_scale": Domain("real", c.HOUSE_HEAT_LOSS_SCALE_MIN, c.HOUSE_HEAT_LOSS_SCALE_MAX, whole=_RATIO),
        "lower_floor_loss_ratio": _LOSS_RATIO._replace(whole=_RATIO),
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
        c.CONF_COP_SCALE: Domain("real", c.COP_SCALE_MIN, c.COP_SCALE_MAX, whole=_RATIO),
        "cop_nominal_anchor": Domain("real", _POS, whole=_RATIO, unread=(
            "compared with the nominal COP in force, never installed (ThermalLearning._load_scalars)")),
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
        # PlanEcho.from_dict: the logs of the learned scale and of metered over asked power (#5133).
        **{f"measured_cop/echo/{k}": Domain("real") for k in ("scale", "ratio")}, "measured_cop/echo/rows": _COUNT,
        **{f"measured_cop/echo/{k}": Domain("real", null=True) for k in ("began_scale", "began_ratio", "echo")},
        **{f"measured_cop/echo/{k}": _FLAG for k in ("restore_due", "reseeded")},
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
        "solar_aperture_anchor": _Z._replace(whole=_RATIO, unread=(
            "compared with the configured solar aperture product, never installed (ThermalLearning._load_folds)")),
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
        "emitter_evidence/position": _POSITION,
        "emitter_evidence/windows": _COUNT._replace(whole=_EMITTERS),
        "emitter_evidence/scores/#": Domain("real", hi=0.0, whole=_EMITTERS),
        "emitter_evidence/ends/#": Domain("real", 0.0, whole=_EMITTERS, unread=(
            "re-derived from the configured end points; the load reads it to restart evidence scored between others")),
        # Per-zone emitter learner (EmitterLearner.load): additive payload.
        "emitter_output/count": _COUNT._replace(whole=_EMITTERS),
        "emitter_output/prior_scales/#": Domain("real", START_MIN, START_MAX, whole=_EMITTERS, unread=(
            "the start is derived from the configured nameplate; the load reads the stored one to part the samples from it, and keeps a seed's")),
        "emitter_output/seed_position": _POSITION,
        "emitter_output/precision/#/#": Domain("real", whole=_EMITTERS),
        "emitter_output/rhs/#": Domain("real", whole=_EMITTERS),
        "emitter_output/excess_sum": Domain("real", 0.0, whole=_EMITTERS),
        "emitter_output/excess_weight": Domain("real", 0.0, whole=_EMITTERS),
        "emitter_output/excess_max": Domain("real", 0.0, whole=_EMITTERS),
        **{f"emitter_output/{k}": Domain("choice", choices=(True, False), whole=_EMITTERS, unread="written True on save; _load_learner drops unconfirmed unmetered records" if k == "pump_off_confirmed" else "")
           for k in ("states_disagree", "seeded_from_evidence", "pump_off_confirmed")},
        "emitter_output/on_residuals/#": Domain("real", whole=_EMITTERS),
        "emitter_output/off_residuals/#": Domain("real", whole=_EMITTERS),
        "emitter_output/zones/~": _TEXT._replace(whole=_EMITTERS),
        "emitter_output/zones/*/value": Domain("real", SCALE_MIN * START_MIN, SCALE_MAX * START_MAX, unread="derived on save; _load_learner reconstructs scales from precision and rhs"),
        "emitter_output/zones/*/first_value": Domain("real", 0.0, unread="derived on save from zone specs"),
        "emitter_output/zones/*/count": _COUNT._replace(whole=_EMITTERS),
        "emitter_output/zones/*/excess_max": Domain("real", 0.0, unread="derived on save from learner excess_max"),
        "emitter_output/zones/*/fingerprint/#": Domain("real", 0.0, whole=_EMITTERS, unread="re-derived from zone specs; _sync_specs reads it to reset zones whose configured UA changed"),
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
        "defrost/version": Domain("int", DEFROST_STORE_VERSION, DEFROST_STORE_VERSION),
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
        "comfort/per_currency": _FLAG,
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
        "month_reports/*/lines/*/sek": _R._replace(whole=_RECEIPT),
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
        # "_at" is the last-asked stamp written before "_due": read, never written.
        "fuse_advisor_at": _AT0, "fuse_advisor_due": Domain("instant", null=True, ahead_h=7 * 24),
        # The price tiles' horizon (price_tiles.py): the shadow solve's
        # overrides, and per local day the sum and count of its monthly figures.
        "price_tiles/~": Domain("choice", choices=TILE_NAMES),
        "price_tiles/*/overrides/~": _TEXT, "price_tiles/*/overrides/*": _R,
        # A day row is one record; price_tiles.restore drops it alone.
        "price_tiles/*/days/#/day": _DAY._replace(whole=_TILE_DAY),
        "price_tiles/*/days/#/sum": _R._replace(whole=_TILE_DAY),
        "price_tiles/*/days/#/count": Domain("int", 1, whole=_TILE_DAY),
        "price_tiles/*/min_room_temperature": _N, "price_tiles/*/computed_at": _AT,
    },
    "dhw_profile": {
        **{f"{k}/#": _DHW_INTENSITY for k in ("hourly_profile", "profile_weekday", "profile_weekend")},
        **{f"{k}_samples": _COUNT for k in ("profile_weekday", "profile_weekend", "cooling")},
        "cooling_rate": Domain("real", c.DHW_COOLING_RATE_MIN, c.DHW_COOLING_RATE_MAX, whole=_RATIO),
        "cooling_configured": Domain("real", c.DHW_COOLING_RATE_MIN, c.DHW_COOLING_RATE_MAX, whole=_RATIO,
                                     unread="compared with the setting in force, never installed (StandbyCooling.superseded)"),
        "cooling_tank_volume": Domain("real", _POS, whole=_RATIO,
                                      unread="compared with the tank volume in force, never installed (StandbyCooling.superseded)"),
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
        # beside a readable attempt (``LegionellaGuard.async_load``).
        "last_cycle": _AT0._replace(whole=_CONFIRMED), "last_attempt_peak": _R,
        "last_attempt": _AT0._replace(whole="an unreadable attempt drops its peak with it"),
        "disinfection_owned/#": _TEXT, "disinfection_lost/#": _TEXT, "disinfection_latched": _FLAG,
        "confirmed": _FLAG._replace(whole=_CONFIRMED),
        "counted_from": _AT0,
        # A running boost, resumed while younger than its bound.
        "cycle_started": _AT0, "cycle_peak": _R, "cycle_programme_on": _FLAG, "cycle_programme_off": _FLAG,
        "overdue_periods": _COUNT, "last_attempt_stalled": _FLAG,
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
    "notifier": {
        "sent/~": _TEXT, "sent/*": _TEXT,
        # Outbox: each occurrence the owner was told of; null where it stood before an update.
        "told/~": _TEXT, "told/*/key": _TEXT._replace(whole=_TOLD), "told/*/at": _AT0,
        "told/*/times": Domain("int", 1, whole=_TOLD),
        "read/~": _TEXT, "read/*": _AT,
        # cold_watch.dump: the floors and readings by when they held, and the spell they make.
        **{f"cold/{series}/#/0": _AT._replace(whole=_COLD) for series in ("floors", "readings", "gained")},
        **{f"cold/{series}/#/1": _R._replace(whole=_COLD) for series in ("floors", "readings", "gained")},
        "cold/since": _AT0._replace(whole=_COLD), "cold/standing": _FLAG,
    },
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
    # What this entry's solves took and how many were killed (``work.Pace``).
    "solve_pace": {"need": _Z, "speed": _Z, "kills": _COUNT, "row": _COUNT, "waited": _COUNT},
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
        # The last stop on a value the power-feedback loop kept (``arbiter_record.ArbiterState.low_stop``).
        "low_stop": _AT0,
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
    # tank_memory.py: each tank's last real reading, its instant and its sensor.
    "tank_memory": {f"{tank}/{leaf}": domain for tank in ("dhw", "buffer") for leaf, domain in {
        "level_c": _R, "at": _AT._replace(ahead_told=True), "entity_id": _TEXT}.items()},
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
    # day_record.py: the newest settled quarter's number, the reason codes, how long each action
    # held that quarter, a comma-joined column per field.
    "day_record": {
        # Not an ``epoch_s``: a row ahead of the clock is out of the page's two weeks, and its quarter overwrites it.
        "last": Domain("int", 0, whole="the tally is of the quarter it names"),
        "codes/#": Domain("text", whole="a code is its place in the list, so a bad one empties the ring"),
        "tally": Domain("text", null=True),
        "columns/lap": Domain("text", whole="without it no row has a time"),
        **{f"columns/{name}": _TEXT for name in (
            "on", "space", "dhw", "cost", "price", "metered", "room", "lower", "outdoor", "tank", "buffer",
            "mode", "why_space", "why_dhw")},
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
            **{k: _Z for k in ("solve_wall_ms", "payload_solve_time_ms", "work_budget", "work_spent")},
            "work_dropped/~": _TEXT, "work_dropped/*": _COUNT,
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
        # D15-s3-08: when the row's cycle read its inputs, the same for each of its publishes.
        "rows/#/cycle": _AT,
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
def domain_tries() -> dict[str, dict[str, Any]]:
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


def trie_child(node: Mapping[str, Any], key: str, wildcard: str) -> dict[str, Any]:
    """The trie node a stored ``key`` descends to: its own, else the wildcard's.

    Never a declaration: ``""`` and ``"~"`` hold a node's ``Domain``s, so a
    stored key spelled so is a data key like any other, not a step into them
    (a corrupt leaf that did so raised out of the load and lost the store).
    """
    child = node.get(key)
    if not isinstance(child, dict):
        child = node.get(wildcard)
    return child if isinstance(child, dict) else {}


def flags_apart(value: Any, node: Mapping[str, Any]) -> Any:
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
        return {k: flags_apart(v, trie_child(node, k, "*")) for k, v in value.items()}
    if isinstance(value, list):
        return [flags_apart(v, trie_child(node, str(i), "#")) for i, v in enumerate(value)]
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
            _fields(trie_child(node, key, "*"), child, path + (key,), out)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _fields(trie_child(node, str(index), "#"), child, path + (index,), out)
    else:
        out.append((path, False, node.get(""), value))


def stored_fields(name: str, payload: Any) -> list[tuple[tuple[Any, ...], bool, Domain | None, Any]]:
    """``(path, is_key, declared domain or None, value)`` per stored leaf and map key."""
    out: list[Any] = []
    _fields(domain_tries().get(name, {}), payload, (), out)
    return out


def _declared(domain: Domain | None, value: Any, key: bool) -> bool:
    """Whether a stored field is declared and inside its declaration: the one rule."""
    return domain is not None and in_domain(domain, value, key)


def admitted(name: str, payload: Any) -> bool:
    """Whether every field of ``payload`` -- store ``name``'s payload, or a
    fragment of it from its root -- is declared and inside its declaration.

    For a loader whose stored record is opaque to it (a presentation dict
    it republishes whole) and that drops the record rather than repair it.
    """
    return all(_declared(d, v, k) for _p, k, d, v in stored_fields(name, payload))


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


def store_name(key: str) -> str | None:
    """The ``DOMAINS`` entry a store key names (its longest matching suffix)."""
    names = [name for name in DOMAINS if key.endswith("_" + name)]
    return max(names, key=len) if names else None
