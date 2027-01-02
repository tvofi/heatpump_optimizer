"""Quarter-grid and DST-transition checks that need a real timezone.

Run by ``tests/features.py`` in a subprocess with
``HASTUB_TZ=Europe/Stockholm``: the stub's ``DEFAULT_TIME_ZONE`` is read
once at import, so the zone cannot be flipped inside a process that has
already imported ``homeassistant.util.dt``. Everything here exercises paths
where wall-clock time and the plan grid meet — the exact seam the main
suite's identity-timezone stub cannot see.
"""
from __future__ import annotations

import asyncio
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from harness import SEPARATE_TANK, LEARNERS_CODE, learners_of, CapturingOptimizer, FakeEntry, FakeHass, FakeState, Results, learn_lower
from profiles import solve_inputs  # noqa: E402

import numpy as np

from homeassistant.util import dt as dt_util

from heatpump_optimizer import const
import solve_state  # noqa: E402,F401  (setters for the pipeline's read-only names)
from heatpump_optimizer import (
    _handover_stamps,
    _plan_handovers,
    _take_fresh_handover,
)
from heatpump_optimizer.plan_step import PLAN_STEP_MINUTES, plan_step_start
from heatpump_optimizer.coordinator import (
    FORECAST_STEP,
    HeatPumpOptimizerCoordinator,
    utc_step_starts as _utc_step_starts,
)
from heatpump_optimizer.manual_plan import ManualOverride, PIN_OFF, PIN_ON
from heatpump_optimizer.disinfection import DisinfectionSwitch
from heatpump_optimizer.legionella import LegionellaGuard
from heatpump_optimizer.pump_signals import (
    MODE_SOURCE_EXPIRED,
    MODE_SOURCE_LAST_GOOD,
)
from heatpump_optimizer.optimizer import (
    HeatPumpOptimizer,
    OptimizationConfig,
    _Horizon,
    utc_step_starts as _opt_utc_step_starts,
)
from heatpump_optimizer.thermal_model import (
    ThermalModel,
    ThermalParameters,
    ThermalState,
)
from heatpump_optimizer.tariff import (
    CapacityTariff,
    PeakTracker,
    _window_slot,
    window_factors,
)

R = Results("DST / quarter-grid (subprocess, HASTUB_TZ)")

STHLM = ZoneInfo("Europe/Stockholm")

R.section("the stub honours HASTUB_TZ")
R.check(
    "dt_util carries the configured zone",
    dt_util.DEFAULT_TIME_ZONE is not None
    and dt_util.now().tzinfo is not None,
)

# ===========================================================================
# The quarter snap, through the coordinator path
# ===========================================================================
R.section("solve anchor snaps to the quarter grid (coordinator path)")

FROZEN = datetime(2026, 8, 26, 12, 7, 33, 123456, tzinfo=STHLM)
dt_util.freeze(FROZEN)

_data = {"tibber_token": "x", "weather_entity": "weather.home"}
coord = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=_data))

anchor = plan_step_start(dt_util.now())
R.check(
    "12:07:33 floors to 12:00:00 with tz and date intact",
    anchor == datetime(2026, 8, 26, 12, 0, tzinfo=STHLM)
    and anchor.tzinfo is FROZEN.tzinfo,
    f"got {anchor.isoformat()}",
)
R.check(
    "a boundary instant is its own anchor",
    plan_step_start(datetime(2026, 8, 26, 12, 45, tzinfo=STHLM))
    == datetime(2026, 8, 26, 12, 45, tzinfo=STHLM),
)

# Hourly price entries covering yesterday noon → tomorrow, value = hour of
# day in SEK so a step's price names the hour it was taken from.
coord._prices = [
    {
        "starts_at": (
            datetime(2026, 8, 25, 12, 0, tzinfo=STHLM) + timedelta(hours=i)
        ).isoformat(),
        "total": float(
            (datetime(2026, 8, 25, 12, 0, tzinfo=STHLM) + timedelta(hours=i)).hour
        ),
    }
    for i in range(48)
]

# The solve's optimizer, wrapped so the plan echoes the inputs it was handed.
from heatpump_optimizer.solve_pipeline import SolvePipeline as _DstPipeline  # noqa: E402

_dst_warm = _DstPipeline._optimizer
_DstPipeline._optimizer = lambda p, record: CapturingOptimizer(_dst_warm(p, record))
try:
    asyncio.run(coord.async_run_optimization())
finally:
    _DstPipeline._optimizer = _dst_warm
result = coord._optimization_result

R.check(
    "optimize() receives the snapped anchor, not the raw 12:07 instant",
    result is not None and result.timestamps[0] == anchor,
    f"got {result.timestamps[0] if result else None}",
)
R.check(
    "every published plan timestamp lands on a :00/:15/:30/:45 boundary",
    result is not None
    and all(
        ts.minute in (0, 15, 30, 45) and ts.second == 0 and ts.microsecond == 0
        for ts in result.timestamps
    ),
)
R.check(
    "step 0's price is the quarter in force at 12:07 — the 12:00 hour's",
    result is not None and result.prices[0] == 12.0,
    f"got {result.prices[0] if result else None}",
)
R.check(
    "the wall-clock action lookup lands on step 0, no pre-horizon clamp",
    coord._current_action.get("power") == 1.0
    and coord._current_action.get("mode") != "idle",
    f"got {coord._current_action}",
)
R.check(
    "filed lead promises mature on quarter boundaries",
    coord._accuracy.lead_pending
    and all(
        t.minute in (0, 15, 30, 45) and t.second == 0
        for t, _lead, _temp in coord._accuracy.lead_pending
    ),
    f"{len(coord._accuracy.lead_pending)} pending",
)

# --- override expiry at the snapped anchor: the documented edge ------------------
override = ManualOverride(
    space_slots=[
        (
            datetime(2026, 8, 26, 11, 0, tzinfo=STHLM),
            datetime(2026, 8, 26, 12, 5, tzinfo=STHLM),
        )
    ],
    dhw_slots=None,
    expires_at=datetime(2026, 8, 26, 12, 5, tzinfo=STHLM),
)
coord._manual_override = override
space_pins, dhw_pins = coord._manual_pins(anchor, 8)
R.check(
    "an override expiring 12:05 still pins the [12:00, 12:15) step at 12:07",
    space_pins is not None and space_pins[0] == PIN_ON,
    f"got {space_pins}",
)
R.check(
    "and frees every step starting at or past the expiry",
    space_pins is not None and bool(np.all(np.isnan(space_pins[1:]))),
)
R.check(
    "the not-yet-expired override is kept, not dropped eagerly",
    coord._manual_override is override,
)

dt_util.freeze(None)

# ===========================================================================
# Metering windows across the two Stockholm transitions
# ===========================================================================
R.section("window snap: day-anchored, across both DST transitions")

# Equality proof for every divisor-of-60 config: a full day, both a plain
# day and the two transition days, minute by minute. The old modulo snap is
# reproduced inline as the reference.
def _old_slot(when: datetime, window: int) -> datetime:
    slot = when.replace(second=0, microsecond=0)
    return slot.replace(minute=(slot.minute // window) * window % 60)


_days = (
    datetime(2026, 8, 26, tzinfo=STHLM),   # plain
    datetime(2026, 10, 25, tzinfo=STHLM),  # autumn fold
    datetime(2026, 3, 29, tzinfo=STHLM),   # spring gap
)
_mismatch = []
for window in (15, 30, 60):
    for day in _days:
        # Walk the day by REAL elapsed time (UTC instants converted back to
        # local), not by wall-clock timedelta: only the real walk visits the
        # autumn fold's second 02:xx pass with fold=1. That is the form
        # ``dt_util.now()`` actually returns there, and the one place a
        # fold-dropping snap silently merges two metered hours into one window
        # key. The first version of this check walked wall time and
        # stripped ``fold`` before comparing, which is precisely the
        # difference that was load-bearing.
        start_utc = day.astimezone(timezone.utc)
        for m in range(0, 26 * 60, 7):
            when = (start_utc + timedelta(minutes=m, seconds=41)).astimezone(
                STHLM
            )
            if when.date() != day.date():
                continue
            old = _old_slot(when, window)
            new = _window_slot(when, window)
            # The window key is the slot's isoformat — compare exactly that.
            if new.isoformat() != old.isoformat():
                _mismatch.append((window, when, old, new))
R.check(
    "15/30/60-minute snaps match the old keys exactly, fold included",
    not _mismatch,
    f"first: {_mismatch[:1]}",
)

# The autumn day has 25 real hours; a 60-minute tariff must meter 25
# distinct windows, or the repeated hour's burst is diluted across two real
# hours sharing one accumulator.
_fold_day_keys = set()
_start_utc = datetime(2026, 10, 25, tzinfo=STHLM).astimezone(timezone.utc)
for m in range(0, 26 * 60, 5):
    when = (_start_utc + timedelta(minutes=m)).astimezone(STHLM)
    if when.date() != datetime(2026, 10, 25).date():
        continue
    _fold_day_keys.add(_window_slot(when, 60).isoformat())
R.check(
    "the 25-hour autumn day meters 25 distinct 60-minute windows",
    len(_fold_day_keys) == 25,
    f"{len(_fold_day_keys)} distinct keys",
)

_slots_120 = [
    _window_slot(
        datetime(2026, 10, 25, h, 30, tzinfo=STHLM), 120
    )
    for h in range(24)
]
R.check(
    "120-minute windows advance the hour on the fold day (0,0,2,2,4,4,…)",
    [s.hour for s in _slots_120] == [h - h % 2 for h in range(24)]
    and all(s.minute == 0 for s in _slots_120),
    f"got {[s.hour for s in _slots_120]}",
)
R.check(
    "and on the gap day, straight through the missing wall hour",
    [
        _window_slot(datetime(2026, 3, 29, h, 30, tzinfo=STHLM), 120).hour
        for h in (1, 3, 4)
    ]
    == [0, 2, 4],
)

# The realised tracker and the guard's snapshot agree on windows > 60 min.
tariff_120 = CapacityTariff(
    enabled=True, price_per_kw=60.0, window_minutes=120
)
tracker = PeakTracker()
t0 = datetime(2026, 10, 25, 12, 10, tzinfo=STHLM)
tracker.observe(t0, 4.0, tariff_120)
tracker.observe(t0 + timedelta(minutes=80), 8.0, tariff_120)  # 13:30, same window
key, mean, elapsed, factor = tracker.window_snapshot(
    t0 + timedelta(minutes=80), tariff_120
)
R.check(
    "a 12:10 and a 13:30 sample share one 120-minute window",
    mean == 6.0 and key.startswith("2026-10-25T12:00:00"),
    f"key {key}, mean {mean}",
)
R.check(
    "elapsed inside a 120-minute window can exceed an hour",
    abs(elapsed - 90.0) < 1e-9,
    f"elapsed {elapsed}",
)
tracker.observe(t0 + timedelta(minutes=110), 8.0, tariff_120)  # 14:00 next window
R.check(
    "the window closes on the 2-hour boundary, not every wall hour",
    tracker.peaks == [6.0],
    f"peaks {tracker.peaks}",
)

# Factor masks anchor at the true window start: a 13:30 horizon start in a
# 120-minute tariff bills its first window under 12:00, and 12:00 sits
# outside a 13:00-14:00 peak-hours mask.
mask = CapacityTariff(
    enabled=True,
    window_minutes=120,
    # 13:00-14:00 is "peak", everything else half-rate.
    peak_hours=((13.0, 14.0),),
    offpeak_factor=0.5,
)
factors = window_factors(
    mask, datetime(2026, 10, 25, 13, 30, tzinfo=STHLM), 3
)
R.check(
    "window_factors samples 12:00/14:00/16:00, not 13:00/15:00/17:00",
    factors is not None and list(factors) == [0.5, 0.5, 0.5],
    f"got {None if factors is None else list(factors)}",
)

# ===========================================================================
# #243: the planning grid walks UTC, not wall-clock timedelta
# ===========================================================================
R.section("planning grid on DST days (#243)")

UTC = timezone.utc
EPOCH = datetime(2026, 1, 1, tzinfo=UTC)


def _price_for(instant: datetime) -> float:
    return float((instant.astimezone(UTC) - EPOCH).total_seconds() // 3600)


def _is_phantom(s: datetime) -> bool:
    back = s.astimezone(UTC).astimezone(STHLM)
    return back.replace(tzinfo=None) != s.replace(tzinfo=None)


def _dst_coord(day: datetime) -> HeatPumpOptimizerCoordinator:
    cfg = {
        "tibber_token": "x",
        "weather_entity": "weather.home",
        "target_temperature": 21.0,
        "min_temperature": 17.0,
        "max_temperature": 23.0,
    }
    built = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
    start_utc = (day - timedelta(days=1)).astimezone(UTC)
    entries = []
    wx = []
    for h in range(72):
        t = (start_utc + timedelta(hours=h)).astimezone(STHLM)
        entries.append(
            {"total": _price_for(t), "starts_at": t.isoformat(), "level": "NORMAL"}
        )
        wx.append(
            {
                "datetime": t.isoformat(),
                "temperature": -3.0,
                "wind_speed": 3.0,
                "precipitation": 0.0,
                "humidity": 80.0,
            }
        )
    built._prices = entries
    built._weather_forecast = wx
    built._solar_radiation_forecast = [0.0] * 72
    return built


_DST_DAYS = (
    ("plain", datetime(2026, 8, 26, tzinfo=STHLM)),
    ("spring", datetime(2026, 3, 29, tzinfo=STHLM)),
    ("autumn", datetime(2026, 10, 25, tzinfo=STHLM)),
    ("spring2025", datetime(2025, 3, 30, tzinfo=STHLM)),
    ("autumn2025", datetime(2025, 10, 26, tzinfo=STHLM)),
    ("spring2027", datetime(2027, 3, 28, tzinfo=STHLM)),
    ("autumn2027", datetime(2027, 10, 31, tzinfo=STHLM)),
)

_mis = {}
_n = 96
for _label, _day in _DST_DAYS:
    _now = _day.replace(hour=0, minute=7)
    dt_util.freeze(_now)
    _c = _dst_coord(_day)
    _midnight = _now.replace(hour=0, minute=0, second=0, microsecond=0)
    _priced = _c._price_series(_n, _midnight, 0)
    _arrays = _c._forecast_arrays(_now)
    _labels = _utc_step_starts(_midnight, _n, FORECAST_STEP)
    _t0 = _labels[0].astimezone(UTC)
    _real = [_t0 + timedelta(minutes=PLAN_STEP_MINUTES * i) for i in range(_n)]
    _expected = np.array([_price_for(r) for r in _real])
    _got = np.asarray(_priced[0] if _priced is not None else _arrays.prices)
    _mis[_label] = int(np.sum(_got != _expected))
    dt_util.freeze(None)

R.check(
    "all six transition days align prices to real instants",
    all(_mis[k] == 0 for k in _mis if k != "plain"),
    f"{_mis}",
)
R.check(
    "the plain day stays a zero null",
    _mis["plain"] == 0,
    f"{_mis['plain']}",
)
R.check(
    "_forecast_arrays and _price_series agree on the spring grid",
    _mis["spring"] == 0,
)

_spring = datetime(2026, 3, 29, tzinfo=STHLM)
_autumn = datetime(2026, 10, 25, tzinfo=STHLM)
_spring_ts = _Horizon.timestamps.fget(
    type("_H", (), {"start_time": _spring, "n_steps": _n, "dt": 0.25})()
)
_autumn_ts = _Horizon.timestamps.fget(
    type("_H", (), {"start_time": _autumn, "n_steps": _n, "dt": 0.25})()
)
_plain_ts = _Horizon.timestamps.fget(
    type(
        "_H",
        (),
        {"start_time": datetime(2026, 8, 26, tzinfo=STHLM), "n_steps": _n, "dt": 0.25},
    )()
)
R.check(
    "_Horizon.timestamps invents no spring phantom",
    not any(_is_phantom(t) for t in _spring_ts),
    f"phantoms={[t.isoformat() for t in _spring_ts if _is_phantom(t)]}",
)
# #1741: one clock. The coordinator's bridge to the optimizer's horizon
# (_horizon_step_starts) and _Horizon.timestamps both call the one
# drift.utc_step_starts with the configured step, so they agree on both
# transition days by construction, not because the config surface only offers
# whole-minute steps. A 7.5-minute step is the control the old two-clock pair
# failed: its minute-rounding bridge walked 8-minute steps.
_clk_fake = type("_C", (), {"_opt_config": type("_O", (), {"dt_hours": 0.25})()})()
_clk_odd = type("_C", (), {"_opt_config": type("_O", (), {"dt_hours": 0.125})()})()
R.check(
    "one horizon clock: the coordinator's import IS the optimizer's",
    _utc_step_starts is _opt_utc_step_starts,
)
for _clk_label, _clk_day, _clk_ts in (
    ("spring", _spring, _spring_ts), ("autumn", _autumn, _autumn_ts),
):
    R.check(
        f"coordinator and optimizer stamp the same {_clk_label} grid",
        HeatPumpOptimizerCoordinator._horizon_step_starts(_clk_fake, _clk_day, _n)
        == list(_clk_ts),
        "the two seams must not disagree by an hour on a transition day",
    )
    _clk_odd_ts = _Horizon.timestamps.fget(
        type("_H", (), {"start_time": _clk_day, "n_steps": _n, "dt": 0.125})()
    )
    R.check(
        f"and on a step that is not a whole number of minutes ({_clk_label})",
        HeatPumpOptimizerCoordinator._horizon_step_starts(_clk_odd, _clk_day, _n)
        == list(_clk_odd_ts),
    )
_spring_gaps = [
    (_spring_ts[i + 1].astimezone(UTC) - _spring_ts[i].astimezone(UTC)).total_seconds()
    / 60.0
    for i in range(_n - 1)
]
_autumn_gaps = [
    (_autumn_ts[i + 1].astimezone(UTC) - _autumn_ts[i].astimezone(UTC)).total_seconds()
    / 60.0
    for i in range(_n - 1)
]
R.check(
    "spring and autumn UTC gaps are 15 minutes, plain day too",
    max(_spring_gaps) == 15
    and max(_autumn_gaps) == 15
    and max(
        (
            _plain_ts[i + 1].astimezone(UTC) - _plain_ts[i].astimezone(UTC)
        ).total_seconds()
        / 60.0
        for i in range(_n - 1)
    )
    == 15,
    f"spring {max(_spring_gaps)} autumn {max(_autumn_gaps)}",
)

_params = ThermalParameters.from_config(
    {
        "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor",
    }
)
_params.dhw_enabled = False
_opt = HeatPumpOptimizer(
    ThermalModel(_params),
    OptimizationConfig(
        horizon_hours=24,
        time_step_minutes=15,
        target_temp=21.0,
        min_temp=17.0,
        max_temp=23.0,
    ),
)
_state = ThermalState(
    room_temperature=21.0,
    slab_temperature=22.0,
    outdoor_temperature=-3.0,
    upper_floor_temperature=21.0,
    lower_floor_temperature=21.0,
    dhw_temperature=50.0,
    buffer_tank_temperature=40.0,
)


def _plan_on(day: datetime):
    now = day.replace(hour=0, minute=7)
    dt_util.freeze(now)
    c = _dst_coord(day)
    arrays = c._forecast_arrays(now)
    midnight = now.replace(hour=0, minute=0, second=0, microsecond=0)
    labels = _utc_step_starts(midnight, _n, FORECAST_STEP)
    hours = np.array([(s.hour + s.minute / 60.0) for s in labels])
    shaped = np.where(
        (hours >= 0) & (hours < 5),
        0.6,
        np.where((hours >= 16) & (hours < 20), 2.8, 1.1),
    )
    res = _opt.optimize(inputs=solve_inputs(
        initial_state=_state,
        prices=shaped,
        outdoor_temps=np.asarray(arrays.outdoor_temps),
        wind_speeds=np.asarray(arrays.wind_speeds),
        precipitation=np.asarray(arrays.precipitation),
        solar_radiation=np.asarray(arrays.solar_radiation),
        start_time=plan_step_start(now),
    ))
    dt_util.freeze(None)
    return res


_spring_plan = _plan_on(_spring)
_autumn_plan = _plan_on(_autumn)
_spring_ph = [i for i, t in enumerate(_spring_plan.timestamps) if _is_phantom(t)]
_spring_kwh = (
    float(np.sum(np.asarray(_spring_plan.power_schedule)[_spring_ph]) * 0.25)
    if _spring_ph
    else 0.0
)
_autumn_utc = [t.astimezone(UTC) for t in _autumn_plan.timestamps]
_autumn_plan_gaps = [
    (_autumn_utc[i + 1] - _autumn_utc[i]).total_seconds() / 60.0
    for i in range(len(_autumn_utc) - 1)
]
R.check(
    "spring plan books no energy on a phantom step",
    _spring_kwh == 0.0 and not _spring_ph,
    f"phantom_kwh={_spring_kwh} steps={_spring_ph}",
)
R.check(
    "autumn plan max gap is one 15-minute step",
    max(_autumn_plan_gaps) == 15,
    f"max_gap_min={max(_autumn_plan_gaps)}",
)

# ===========================================================================
# #777: the billing mask walked the wall clock while the plan walks UTC
# ===========================================================================
R.section("window_factors across a transition INSIDE the horizon (#777)")

# The 120-minute case above starts at 13:30 on the fold day -- ten hours PAST
# the 03:00 transition -- so not one of its windows crosses one, which is why
# it could never have seen #777. These start the evening BEFORE, over the real
# 24 h default horizon, so the transition falls inside the horizon and every
# window after it is labelled by the walk under test.
_M777 = dict(
    enabled=True,
    price_per_kw=60.0,
    peak_hours=((7.0, 20.0),),
    offpeak_factor=0.0,
)
_DAYS777 = (
    ("autumn", datetime(2026, 10, 24, 21, 0, tzinfo=STHLM)),
    ("spring", datetime(2026, 3, 28, 21, 0, tzinfo=STHLM)),
    ("control", datetime(2026, 10, 17, 21, 0, tzinfo=STHLM)),
)


def _metered_factors(tariff: CapacityTariff, start: datetime, n: int) -> list[float]:
    """The factor PRODUCTION assigns each window, over real UTC-walked instants.

    Nothing here re-implements the mask: the instants come from the
    optimizer's own step clock (``drift.utc_step_starts``) and the factor is read
    back off ``PeakTracker`` after ``observe`` has attributed the window. That
    is exactly the quantity ``window_factors``' docstring promises the plan's
    cost term can never disagree with, so it is what the check compares to.
    """
    tracker = PeakTracker()
    slot0 = _window_slot(start, tariff.window_minutes)
    seen = []
    for when in _opt_utc_step_starts(slot0, n, timedelta(minutes=tariff.window_minutes)):
        tracker.observe(when, 1.0, tariff)
        seen.append(tracker._window_factor)
    return seen


_f777 = {}
for _label, _start in _DAYS777:
    for _wm in (60, 15):
        _t777 = CapacityTariff(window_minutes=_wm, **_M777)
        _n777 = int(round(24 * 60 / _wm))
        _planned = window_factors(_t777, _start, _n777)
        _metered = _metered_factors(_t777, _start, _n777)
        _f777[(_label, _wm)] = {
            "produced": _planned is not None,
            "bad": []
            if _planned is None
            else [i for i in range(_n777) if _planned[i] != _metered[i]],
            "rates": sorted(set(_metered)),
        }


def _agree777(label: str) -> bool:
    # `produced` guards the vacuous pass: a None return compares an empty
    # mismatch list against itself and would look like agreement.
    return all(
        _f777[(label, wm)]["produced"] and not _f777[(label, wm)]["bad"]
        for wm in (60, 15)
    )


def _detail777(label: str) -> str:
    return "; ".join(
        "%dmin produced=%s mismatched=%s"
        % (wm, _f777[(label, wm)]["produced"], _f777[(label, wm)]["bad"])
        for wm in (60, 15)
    )


# The guard against this case silently sliding off the transition again --
# the exact way the 13:30 case above stopped covering anything.
_offsets777 = {
    label: len({s.utcoffset() for s in _opt_utc_step_starts(start, 24, timedelta(hours=1))})
    for label, start in _DAYS777
}
R.check(
    "the transition really is inside the autumn and spring horizons",
    _offsets777["autumn"] == 2
    and _offsets777["spring"] == 2
    and _offsets777["control"] == 1,
    "distinct UTC offsets per 24 h horizon: %s" % (_offsets777,),
)
R.check(
    "autumn fold: every window bills under the hour the meter keys it at",
    _agree777("autumn"),
    _detail777("autumn"),
)
R.check(
    "spring gap: every window bills under the hour the meter keys it at",
    _agree777("spring"),
    _detail777("spring"),
)
R.check(
    "NULL CONTROL: the ordinary Saturday a week earlier never disagreed",
    _agree777("control"),
    _detail777("control"),
)
R.check(
    "and the comparison is not vacuous — both rates occur in every cell",
    all(cell["rates"] == [0.0, 1.0] for cell in _f777.values()),
    "; ".join(
        "%s/%dmin rates=%s" % (label, wm, _f777[(label, wm)]["rates"])
        for (label, wm) in _f777
    ),
)

# ===========================================================================
# #1299 (round-5 D1-08): the age seams subtract wall clocks across DST
# ===========================================================================
R.section("age seams across the DST transitions (#1299)")

# Every seam below subtracts two datetimes that carry Home Assistant's
# single process-wide ZoneInfo instance. CPython resolves subtraction of two
# aware datetimes that SHARE one tzinfo object as naive wall-clock subtraction,
# so an age spanning a transition is off by the offset delta (1 h here). A
# true 2 h fold-night outage therefore reads 60 min
# old, under the 90-minute stale floor, and a dead plan keeps actuating;
# the spring gap over-reads by the same hour; a backward clock step
# publishes negative weather staleness. The null control throughout is
# the same true 2 h on a plain night, where wall and true elapsed agree.
FOLD_NIGHT = (
    datetime(2026, 10, 25, 1, 30, tzinfo=STHLM),  # CEST, pre-fold
    datetime(2026, 10, 25, 2, 30, tzinfo=STHLM, fold=1),  # CET, post-fold
)
GAP_NIGHT = (
    datetime(2027, 3, 28, 1, 30, tzinfo=STHLM),  # CET, pre-gap
    datetime(2027, 3, 28, 4, 30, tzinfo=STHLM),  # CEST, post-gap
)
PLAIN_NIGHT = (
    datetime(2026, 10, 24, 1, 30, tzinfo=STHLM),
    datetime(2026, 10, 24, 3, 30, tzinfo=STHLM),
)


def _age_coord(extra=None):
    hass = FakeHass()
    hass.states.set("sensor.indoor", FakeState("21.4"))
    hass.states.set("sensor.outdoor", FakeState("5.0"))
    config = {
        const.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        const.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        const.CONF_DHW_TANK_VOLUME: 180.0,
    }
    config.update(extra or {})
    return HeatPumpOptimizerCoordinator(hass, FakeEntry(data=config))


def _seam_ages(night):
    """The published plan age / staleness / weather hours over a TRUE 2 h."""
    coord = _age_coord()
    start, end = night
    try:
        dt_util.freeze(start)
        coord._last_optimization = dt_util.now()
        coord._weather_fetch_failed("simulated outage")
        dt_util.freeze(end)
        plan_age = coord._plan_age_minutes()
        plan_stale = coord._plan_is_stale()
        weather_hours = coord.weather_stale_hours()
    finally:
        dt_util.freeze(None)
    true_minutes = (
        end.astimezone(timezone.utc) - start.astimezone(timezone.utc)
    ).total_seconds() / 60.0
    return plan_age, plan_stale, weather_hours, true_minutes


_fa, _fs, _fw, _ft = _seam_ages(FOLD_NIGHT)
R.check(
    "a 2 h fold-night outage reads its true age, not the wall clock's",
    _fa == _ft,
    f"published {_fa} min, true {_ft}",
)
R.check(
    "and crosses the 90-minute stale floor a 2 h outage must cross",
    _fs is True,
    f"stale flag {_fs} at published {_fa} min",
)
R.check(
    "weather staleness across the fold is the true 2 h",
    _fw == 2.0,
    f"published {_fw} h",
)
_ga, _gs, _gw, _gt = _seam_ages(GAP_NIGHT)
R.check(
    "spring gap: the plan age is the true 2 h, not 3 h of wall clock",
    _ga == _gt,
    f"published {_ga} min, true {_gt}",
)
R.check(
    "spring gap: weather staleness is the true 2 h",
    _gw == 2.0,
    f"published {_gw} h",
)
_pa, _ps, _pw, _pt = _seam_ages(PLAIN_NIGHT)
R.check(
    "NULL CONTROL: the plain night's ages were always true",
    _pa == _pt and _pw == 2.0,
    f"age {_pa} min (true {_pt}), weather {_pw} h",
)

# A backward clock step (NTP step, or the fold itself seen from the far
# side) puts ``now`` before the latch: staleness must clamp at 0, never
# publish a negative age. The plan-age seam already clamps; this is the
# weather seam's own arm.
_JMP = datetime(2026, 10, 24, 12, 0, tzinfo=timezone.utc)
_jc = _age_coord()
try:
    dt_util.freeze(_JMP)
    _jc._last_optimization = dt_util.now()
    _jc._weather_fetch_failed("simulated outage")
    dt_util.freeze(_JMP - timedelta(hours=2))
    _jw = _jc.weather_stale_hours()
    _ja = _jc._plan_age_minutes()
finally:
    dt_util.freeze(None)
R.check(
    "a backward clock step publishes 0 h staleness, not a negative age",
    _jw == 0.0,
    f"weather_stale_hours={_jw}",
)
R.check(
    "the plan age stays clamped at 0 after the same step",
    _ja == 0.0,
    f"plan age {_ja}",
)

# --- the siblings the sweep found carrying the identical shape ------------
# ``_take_fresh_handover`` stamps with ``dt_util.now()`` at unload and
# subtracts ``dt_util.now()`` at setup: across a fold the handover reads
# half its true age, and a 2 h-old plan is reborn as fresh against a
# 60-minute window. The plain-night arm is the null control.
_taken = {}
for _label, _night in (("fold", FOLD_NIGHT), ("plain", PLAIN_NIGHT)):
    _h = FakeHass()
    _plan_handovers(_h)["e1"] = {"plan": True}
    try:
        dt_util.freeze(_night[0])
        _handover_stamps(_h)["e1"] = dt_util.now()
        dt_util.freeze(_night[1])
        _taken[_label] = _take_fresh_handover(_h, "e1", 60.0)
    finally:
        dt_util.freeze(None)
R.check(
    "a fold-night handover 2 h old is refused against a 60-min window",
    _taken["fold"] is None,
    f"got {_taken['fold']}",
)
R.check(
    "NULL CONTROL: the plain-night 2 h handover is refused identically",
    _taken["plain"] is None,
    f"got {_taken['plain']}",
)

# ``LegionellaGuard.hours_since`` publishes the age of the last cycle;
# the live latch is ``dt_util.now()`` on both sides of the subtraction.
_lg = LegionellaGuard(
    FakeHass(),
    "dst",
    lambda _p=ThermalParameters.from_config({}): _p,
    {},
    action=lambda: {},
    disinfect=DisinfectionSwitch({}, None, None),
    dhw_blocked=lambda: False,
)
try:
    dt_util.freeze(FOLD_NIGHT[0])
    _lg.last_cycle = dt_util.now()
    dt_util.freeze(FOLD_NIGHT[1])
    _lh = _lg.hours_since()
finally:
    dt_util.freeze(None)
R.check(
    "legionella hours_since reads true elapsed across the fold",
    _lh == 2.0,
    f"published {_lh} h",
)


# The plan-step walk in ``_async_drive_pumps`` derives the pump's step
# index from ``now - timestamps[0]`` -- the same shared-ZoneInfo shape.
# The schedule is ON exactly for the steps the fold's 1 h wall error
# lands on (steps 4-7 of the quarter grid). The naive walk stops there while
# the true 2 h walk has left them, so at the bug the pump is commanded ON by
# an hour-old step. Warm zones and a mild outdoor keep
# every comfort rail out of the decision, so the command follows the plan.
async def _pump_command(night):
    coord = _age_coord({const.CONF_SPACE_PUMP_ENTITY: "switch.space"})
    coord.hass.states.set("switch.space", FakeState("on"))  # delivers_to: a stateless entity gets no write
    schedule = [1.0 if 4 <= i < 8 else 0.0 for i in range(96)]
    try:
        dt_util.freeze(night[0])
        coord._optimization_result = SimpleNamespace(
            timestamps=[dt_util.now()], power_schedule=schedule,
            dhw_power_schedule=[],
        )
        dt_util.freeze(night[1])
        await coord._async_drive_pumps()
    finally:
        dt_util.freeze(None)
    return [
        (service, data.get("entity_id"))
        for domain, service, data in coord.hass.services.calls
        if domain == "homeassistant"
    ]


_pf = asyncio.run(_pump_command(FOLD_NIGHT))
_pp = asyncio.run(_pump_command(PLAIN_NIGHT))
R.check(
    "the pump walks the plan by TRUE elapsed steps across the fold",
    _pf == _pp,
    f"fold {_pf} vs plain {_pp}",
)
R.check(
    "and that agreement is the OFF the true index commands",
    _pp == [("turn_off", "switch.space")],
    f"plain-night command {_pp}",
)

# The mode entity's last-good fallback is bounded by the age of the last
# live reading (MODE_LAST_GOOD_MAX_AGE_MINUTES = 180): the seam at
# coordinator.py's ``_pump_mode_last_good_at`` stamps ``dt_util.now()`` on
# a live read and ages it with the same shared-ZoneInfo subtraction. The
# fold reads a true-200-minute-old mode as 140 minutes -- inside the 180
# bound -- so a mode that stopped acting three and a half hours ago keeps
# suppressing channels it can no longer serve. Same shape as the plan-age
# seam, one whole method up.
MODE_STAMP_NIGHT = (
    datetime(2026, 10, 25, 0, 30, tzinfo=STHLM),  # CEST, pre-fold
    datetime(2026, 10, 25, 2, 50, tzinfo=STHLM, fold=1),  # CET, post-fold
)
MODE_PLAIN_NIGHT = (
    datetime(2026, 10, 24, 0, 30, tzinfo=STHLM),
    datetime(2026, 10, 24, 3, 50, tzinfo=STHLM),  # same TRUE 200 min
)


async def _mode_source_after_outage(night):
    """mode_source once the entity is stale, one outage-spanning window."""
    coord = _age_coord({const.CONF_HEAT_PUMP_MODE_ENTITY: "sensor.mode"})
    start, end = night
    try:
        dt_util.freeze(start)
        # "heating" alone is status-ambiguous for a plain sensor
        # (pump_mode._STATUS_AMBIGUOUS); a multi-duty spelling is accepted
        # from any domain, so this is a LIVE read.
        # Polled: the write re-reports an unchanged mode, so the silence
        # that follows is evidence (a source seen only on change is #2234's).
        coord.hass.states.set(
            "sensor.mode",
            FakeState(
                "heating + hot water",
                last_updated=dt_util.now() - timedelta(minutes=3),
                last_reported=dt_util.now(),
            ),
        )
        await coord._update_current_state()
        stamped = coord._pump_mode_last_good_at
        # The entity now goes quiet: its state never updates again, so at
        # ``end`` it is stale -- unreadable, which is exactly the state the
        # last-good fallback exists for.
        dt_util.freeze(end)
        await coord._update_current_state()
        source = coord._pump_signals.mode_source
    finally:
        dt_util.freeze(None)
    return stamped, source


_ms, _mf = asyncio.run(_mode_source_after_outage(MODE_STAMP_NIGHT))
_mp, _mpf = asyncio.run(_mode_source_after_outage(MODE_PLAIN_NIGHT))
R.check(
    "the fold-night outage stamped its last-good at the pre-fold instant",
    _ms is not None and _ms.utcoffset() == MODE_STAMP_NIGHT[0].utcoffset(),
    f"stamped {_ms}",
)
R.check(
    "a mode unreadable for a TRUE 3 h 20 min is expired, not held good",
    _mf == MODE_SOURCE_EXPIRED,
    f"fold-night mode_source={_mf!r}",
)
R.check(
    "NULL CONTROL: the plain night expires the same-age mode identically",
    _mpf == MODE_SOURCE_EXPIRED and _mp is not None,
    f"plain-night mode_source={_mpf!r}",
)

# The defrost duty window accumulates seconds through ``_elapsed``, the
# same shared-ZoneInfo subtraction with both stamps from ``dt_util.now()``:
# across the fold a true-2 h defrost settles as one hour of duty.
from heatpump_optimizer.defrost import DefrostWindow

_dw_fold = DefrostWindow()
_dw_plain = DefrostWindow()
try:
    dt_util.freeze(FOLD_NIGHT[0])
    _dw_fold.observe(dt_util.now(), True)
    dt_util.freeze(FOLD_NIGHT[1])
    _fold_seconds = _dw_fold.peek(dt_util.now()).seconds

    dt_util.freeze(PLAIN_NIGHT[0])
    _dw_plain.observe(dt_util.now(), True)
    dt_util.freeze(PLAIN_NIGHT[1])
    _plain_seconds = _dw_plain.peek(dt_util.now()).seconds
finally:
    dt_util.freeze(None)
R.check(
    "a defrost running the fold's true 2 h books 7200 s of duty",
    _fold_seconds == 7200.0,
    f"fold {_fold_seconds} s",
)
R.check(
    "NULL CONTROL: the plain night books the same 7200 s",
    _plain_seconds == 7200.0,
    f"plain {_plain_seconds} s",
)
R.check(
    "and a mixed naive/aware pair is still declined, not guessed",
    _dw_fold._elapsed(
        datetime(2026, 10, 25, 2, 30),  # naive
        datetime(2026, 10, 25, 2, 30, tzinfo=STHLM),
    )
    is None,
    "the unknown-length contract survives the normalisation",
)

# ===========================================================================
# Round 9 F1.1: the grid after the transition, naive stored stamps, and the
# DST tracer over replayed transition days
# ===========================================================================
R.section("the forecast grid after the transition (round-9 D14-s4-01)")

# The #243 grid checks above solve at 00:07, before either transition, so
# ``step_offset`` is 0 and the seam that measures it is never exercised.
# After the transition, ``now - midnight`` read as wall clock is an hour off
# the true elapsed time (spring 12:07 is 11 h 07 min after a CET midnight). The
# grid walked from midnight in UTC therefore starts four quarters off ``now``.
_post = {}
for _label, _day in _DST_DAYS:
    _now = _day.replace(hour=12, minute=7)
    dt_util.freeze(_now)
    try:
        _prices = list(_dst_coord(_day)._forecast_arrays(_now).prices)
    finally:
        dt_util.freeze(None)
    _q0 = _now.replace(minute=0).astimezone(UTC)
    _want = [
        _price_for(_q0 + timedelta(minutes=PLAN_STEP_MINUTES * i))
        for i in range(len(_prices))
    ]
    _post[_label] = sum(1 for g, w in zip(_prices, _want) if g != w)
R.check(
    "at noon on every transition day the grid starts at now's own quarter",
    all(_post[k] == 0 for k in _post if k != "plain") and len(_prices) > 0,
    f"{_post}",
)
R.check(
    "NULL CONTROL: the plain day's noon grid was always aligned",
    _post["plain"] == 0,
    f"{_post['plain']}",
)

R.section("naive stored stamps under the aware clock (round-9 D3-s1-91)")

# The main suite's identity-zone stub hands out a naive clock, where the
# tzinfo guards in ``_detect_outage`` and ``_immersion_dhw_margin`` never
# fire: deleting either left every check green. Here the clock is aware, a
# naive stored stamp is the user's wall time in the configured zone, and
# each guard decides the answer.
_AUG_NOON = datetime(2026, 8, 26, 12, 0, tzinfo=STHLM)


def _outage_after(minutes: float):
    coord = _age_coord({const.CONF_OUTAGE_RECOVERY_ENABLED: True})
    stamp = (_AUG_NOON - timedelta(minutes=minutes)).replace(tzinfo=None)
    dt_util.freeze(_AUG_NOON)
    try:
        coord._detect_outage(stamp.isoformat())
        return coord._outage_recovery_until
    except TypeError as err:
        return err
    finally:
        dt_util.freeze(None)


# 60 min past the gap floor as local wall time, but 60 min short of it if
# the stamp were read as UTC (Stockholm is UTC+2 in August).
_long = _outage_after(const.OUTAGE_GAP_MINUTES + 60.0)
_short = _outage_after(10.0)
R.check(
    "a naive last tick past the gap floor opens the outage window",
    isinstance(_long, datetime)
    and _long.astimezone(UTC)
    == _AUG_NOON.astimezone(UTC) + timedelta(hours=const.OUTAGE_RECOVERY_HOURS),
    f"recovery until {_long!r}",
)
R.check(
    "NULL CONTROL: a naive last tick 10 min ago opens nothing",
    _short is None,
    f"recovery until {_short!r}",
)

_ic = _age_coord({const.CONF_IMMERSION_FEEDBACK_ENABLED: True})
_ic._immersion_events = [
    (_AUG_NOON - timedelta(days=d)).replace(tzinfo=None).isoformat()
    for d in (1, 2, 3)
]
try:
    _margin = _ic._immersion_dhw_margin(_AUG_NOON)
except TypeError as err:
    _margin = err
R.check(
    "three naive immersion events inside 14 days ask for the readiness margin",
    _margin == 2.0,
    f"margin {_margin!r}",
)

# ``utc_elapsed_seconds`` reads a naive stamp as UTC, as Home Assistant's
# ``as_utc`` does. Under a UTC process zone ``astimezone`` does that anyway,
# so only a non-UTC process zone shows whether the naive-is-UTC line decides.
import os as _os  # noqa: E402
import time as _time  # noqa: E402

from heatpump_optimizer.accuracy import utc_elapsed_seconds  # noqa: E402

_saved_tz = _os.environ.get("TZ")
_os.environ["TZ"] = "Europe/Stockholm"
_time.tzset()
try:
    _zone_took = _time.localtime(1787270400).tm_gmtoff == 7200  # 2026-08-21
    _naive_gap = utc_elapsed_seconds(
        datetime(2026, 8, 26, 12, 0, tzinfo=UTC), datetime(2026, 8, 26, 12, 0)
    )
finally:
    if _saved_tz is None:
        _os.environ.pop("TZ", None)
    else:
        _os.environ["TZ"] = _saved_tz
    _time.tzset()
R.check(
    "a naive stamp is UTC to utc_elapsed_seconds under a non-UTC process zone",
    _zone_took and _naive_gap == 0.0,
    f"zone took {_zone_took}, gap {_naive_gap} s",
)

R.section("the UTC helpers themselves across both transitions (round-9 P7)")

# The tracer below judges arithmetic on zoned stamps. Once a helper has
# relabelled a stamp as UTC there is no zoned operation left to judge, so an
# error inside ``utc_elapsed_seconds`` or ``utc_shift`` is invisible to it. A
# fix review of #1722 noted that ``replace(tzinfo=UTC)`` for
# ``astimezone(UTC)`` put the P7 bug back with every check green. These pin the
# helpers directly.
from heatpump_optimizer.drift import utc_shift  # noqa: E402


_aut_a = datetime(2026, 10, 25, 1, 30, tzinfo=STHLM)  # 23:30Z, CEST
_aut_b = datetime(2026, 10, 25, 3, 30, tzinfo=STHLM)  # 02:30Z, CET
_spr_a = datetime(2026, 3, 29, 1, 30, tzinfo=STHLM)  # 00:30Z, CET
_spr_b = datetime(2026, 3, 29, 3, 30, tzinfo=STHLM)  # 01:30Z, CEST
_pln_a = datetime(2026, 10, 18, 1, 30, tzinfo=STHLM)
_pln_b = datetime(2026, 10, 18, 3, 30, tzinfo=STHLM)
_gaps_h = {
    "autumn": utc_elapsed_seconds(_aut_b, _aut_a) / 3600.0,
    "spring": utc_elapsed_seconds(_spr_b, _spr_a) / 3600.0,
    "plain": utc_elapsed_seconds(_pln_b, _pln_a) / 3600.0,
}
R.check(
    "utc_elapsed_seconds reads 01:30 to 03:30 as 3 h on the autumn day and 1 h on the spring day",
    _gaps_h["autumn"] == 3.0 and _gaps_h["spring"] == 1.0,
    f"{_gaps_h}",
)
R.check(
    "NULL CONTROL: on a plain day 01:30 to 03:30 is 2 h",
    _gaps_h["plain"] == 2.0,
    f"{_gaps_h['plain']}",
)
_shift_aut = utc_shift(_aut_a, timedelta(hours=2))
_shift_spr = utc_shift(_spr_a, timedelta(hours=1))
R.check(
    "utc_shift of 01:30 by 2 h lands on 02:30+01:00 (autumn) and by 1 h on 03:30+02:00 (spring)",
    (_shift_aut.hour, _shift_aut.minute, _shift_aut.utcoffset()) == (2, 30, timedelta(hours=1))
    and _shift_aut.astimezone(UTC) == datetime(2026, 10, 25, 1, 30, tzinfo=UTC)
    and (_shift_spr.hour, _shift_spr.minute, _shift_spr.utcoffset()) == (3, 30, timedelta(hours=2))
    and _shift_spr.astimezone(UTC) == datetime(2026, 3, 29, 1, 30, tzinfo=UTC)
    and _shift_aut.tzinfo is STHLM,
    f"autumn {_shift_aut.isoformat()} spring {_shift_spr.isoformat()}",
)

# ``_detect_outage``'s two windows across the autumn fold: 02:30 CEST (the
# first reading) plus 2 h recovery and 45 min DHW delay both land after the
# clocks go back, where a wall-clock ``+`` puts each an hour late.
_OUT_NOW = datetime(2026, 10, 25, 2, 30, tzinfo=STHLM)  # fold 0: 00:30Z


def _outage_windows():
    coord = _age_coord({const.CONF_OUTAGE_RECOVERY_ENABLED: True})
    last = (_OUT_NOW.astimezone(UTC)
            - timedelta(minutes=const.OUTAGE_GAP_MINUTES + 60.0)).astimezone(STHLM)
    dt_util.freeze(_OUT_NOW)
    try:
        coord._detect_outage(last.isoformat())
    finally:
        dt_util.freeze(None)
    return coord._outage_recovery_until, coord._outage_dhw_until


_rec_until, _dhw_until = _outage_windows()
_now_utc = _OUT_NOW.astimezone(UTC)
R.check(
    "an outage across the autumn fold opens both windows at their true instants",
    isinstance(_rec_until, datetime) and isinstance(_dhw_until, datetime)
    and _rec_until.astimezone(UTC) == _now_utc + timedelta(hours=const.OUTAGE_RECOVERY_HOURS)
    and _dhw_until.astimezone(UTC) == _now_utc + timedelta(minutes=const.OUTAGE_DHW_DELAY_MINUTES),
    f"now {_now_utc.isoformat()} recovery {_rec_until!r} dhw {_dhw_until!r}",
)

R.section("the DST tracer over replayed transition days (round-9 P7 barrier)")

# The class barrier for P7 (#1665): the committed replay day, shifted onto
# two transition days and a plain one, runs through ``replay.run_fixture``
# (the real ``_async_update_data`` and every published entity). The clock Home
# Assistant hands out is wrapped so every datetime it returns is traced. A
# subtraction of two stamps sharing the zone, or a ``+ timedelta``
# on one, whose result differs from the true (UTC) arithmetic is a wall-clock
# seam, keyed on (file, function). The static enumerator cannot see a site
# whose operands it does not name (``result.timestamps``); this reads what
# production computed. ``tariff._window_slot`` is exempt by definition: it
# labels a wall-clock tariff window, where the wall reading is the answer.
# The fixture's stamps are read in the zone (``replay._ts`` patched), the
# recorder export's own reading, so the lane's step walk is measured too:
# stepping a zoned clock by wall time drops the autumn day's repeated hour
# (round-9 D14-s4-02, G3-V2).
import json  # noqa: E402
import logging as _logging  # noqa: E402
import re  # noqa: E402
import tempfile  # noqa: E402
from pathlib import Path  # noqa: E402

import replay  # noqa: E402
from homeassistant.helpers.storage import _reset_store_disk  # noqa: E402
from heatpump_optimizer import coordinator as cm  # noqa: E402

_PKG = "/custom_components/heatpump_optimizer/"
_WALL_SEAMS: dict[tuple[str, str], int] = {}
_QUIET = [0]
_EXEMPT = {("tariff.py", "_window_slot")}


def _seam(err_s: float) -> None:
    if _QUIET[0] or abs(err_s) < 1e-6:
        return
    frame = sys._getframe(2)
    while frame is not None and frame.f_code.co_filename == __file__:
        frame = frame.f_back
    if frame is not None and _PKG in frame.f_code.co_filename.replace("\\", "/"):
        key = (Path(frame.f_code.co_filename).name, frame.f_code.co_name)
        _WALL_SEAMS[key] = _WALL_SEAMS.get(key, 0) + 1


def _judge_add(a: datetime, delta: timedelta, res: datetime) -> None:
    if isinstance(a.tzinfo, ZoneInfo):
        _seam(datetime.timestamp(res) - datetime.timestamp(a) - delta.total_seconds())


class _Traced(datetime):
    """A clock value whose arithmetic reports itself against the UTC truth."""

    def __sub__(self, other):
        res = datetime.__sub__(self, other)
        if isinstance(other, datetime) and res is not NotImplemented:
            if self.tzinfo is other.tzinfo and isinstance(self.tzinfo, ZoneInfo):
                true = datetime.timestamp(self) - datetime.timestamp(other)
                _seam(res.total_seconds() - true)
        elif isinstance(other, timedelta) and res is not NotImplemented:
            _judge_add(self, -other, res)
        return res

    def __rsub__(self, other):
        if not isinstance(other, datetime):
            return NotImplemented
        res = datetime.__sub__(other, self)
        if other.tzinfo is self.tzinfo and isinstance(self.tzinfo, ZoneInfo):
            true = datetime.timestamp(other) - datetime.timestamp(self)
            _seam(res.total_seconds() - true)
        return res

    def __add__(self, other):
        res = datetime.__add__(self, other)
        if isinstance(other, timedelta) and res is not NotImplemented:
            _judge_add(self, other, res)
        return res

    __radd__ = __add__

    def astimezone(self, tz=None):
        # ZoneInfo.fromutc adds its offset on the subclass: the conversion
        # itself, not production arithmetic.
        _QUIET[0] += 1
        try:
            return datetime.astimezone(self, tz)
        finally:
            _QUIET[0] -= 1


def _traced(value):
    if isinstance(value, datetime) and not isinstance(value, _Traced):
        return _Traced(
            value.year, value.month, value.day, value.hour, value.minute,
            value.second, value.microsecond, value.tzinfo, fold=value.fold,
        )
    return value


_ISO = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?[+-]\d{2}:\d{2}$")


def _shifted(node, delta: timedelta):
    """The committed day moved by one absolute delta, re-rendered in the zone."""
    if isinstance(node, str) and _ISO.match(node):
        moved = datetime.fromisoformat(node) + delta
        zone = UTC if moved.utcoffset() == timedelta(0) else STHLM
        return moved.astimezone(zone).isoformat()
    if isinstance(node, list):
        return [_shifted(x, delta) for x in node]
    if isinstance(node, dict):
        return {k: _shifted(v, delta) for k, v in node.items()}
    return node


_REPLAY_SRC = json.loads(Path("tests/replay/synthetic-dhw-only.json").read_text())
_REPLAY_DAY0 = datetime.fromisoformat(_REPLAY_SRC["window"]["start"])
_TRACE_HOURS = 5  # both transitions fall inside 00:00-05:00 true time
_TRACE_DAYS = (
    ("spring", datetime(2026, 3, 29, tzinfo=STHLM)),
    ("autumn", datetime(2026, 10, 25, tzinfo=STHLM)),
    ("plain", datetime(2026, 10, 18, tzinfo=STHLM)),
)
_saved_clock = {
    n: getattr(dt_util, n)
    for n in ("now", "utcnow", "as_local", "as_utc", "parse_datetime")
}
_saved_ts = replay._ts
# The lane's forecast walk and recorded price walk, captured per day: the
# cycle count alone does not see either walk or the price labels.
import harness  # noqa: E402

_saved_call = harness.FakeServices.async_call
_saved_update = cm.HeatPumpOptimizerCoordinator._async_update_data
_walks: dict[str, dict[str, list]] = {}
_walk_label = [""]


async def _capturing_call(self, domain, service, data=None, **kwargs):
    res = await _saved_call(self, domain, service, data, **kwargs)
    if (domain, service) == ("weather", "get_forecasts") and res:
        for body in res.values():
            _walks[_walk_label[0]]["forecasts"].append(
                [row["datetime"] for row in body.get("forecast", [])])
    return res


async def _capturing_update(self):
    fetch = self.__dict__.get("_fetch_tibber_prices")
    if fetch is not None and not getattr(fetch, "_captures", False):
        async def captured():
            await fetch()
            _walks[_walk_label[0]]["prices"] = [row["starts_at"] for row in self._prices]
        captured._captures = True
        self._fetch_tibber_prices = captured
    return await _saved_update(self)


def _traced_replay(
    options: dict | None = None,
    *,
    before_cycle=None,
    solve_fails: range = range(0),
    on_day=None,
) -> dict[str, tuple[int, int, list]]:
    """The three days through the traced clock: (cycles, failed, seams) each.

    ``options`` is laid over the fixture's entry options (a configured seam is
    reached only when its option is on). ``before_cycle(coordinator, day, n)``
    is awaited ahead of cycle ``n`` (a manual plan applied by the real
    service). ``solve_fails`` names the cycles whose solve raises, so the plan
    keeps its earlier stamps and the next cycles read them across the
    transition. A seam is keyed by (file, function), as the tracer reports it.
    """
    out: dict[str, tuple[int, int, list]] = {}
    cycle_no = [0]
    saved_update = cm.HeatPumpOptimizerCoordinator._async_update_data
    saved_process = cm._await_process

    async def counting_update(self):
        n = cycle_no[0]
        cycle_no[0] += 1
        if before_cycle is not None:
            await before_cycle(self, _day_now[0], n)
        return await saved_update(self)

    async def failing_process(*args, **kwargs):
        if cycle_no[0] - 1 in solve_fails:
            raise RuntimeError("the solve failed (the straddle arm)")
        return await saved_process(*args, **kwargs)

    _day_now = [None]
    with tempfile.TemporaryDirectory() as tmp:
        try:
            for n, f in _saved_clock.items():
                setattr(dt_util, n, (lambda f: lambda *a, **k: _traced(f(*a, **k)))(f))
            replay._ts = lambda raw: (
                datetime.fromisoformat(raw).astimezone(STHLM) if raw else None
            )
            cm.HeatPumpOptimizerCoordinator._async_update_data = counting_update
            if solve_fails:
                cm._await_process = failing_process
                _logging.disable(_logging.CRITICAL)  # the failed solves' tracebacks are the arm's input
            for label, day in _TRACE_DAYS:
                if on_day is not None:
                    on_day(label)
                cycle_no[0] = 0
                _day_now[0] = day
                fx = _shifted(_REPLAY_SRC, day.astimezone(UTC) - _REPLAY_DAY0.astimezone(UTC))
                fx["entry"]["options"].update(options or {})
                end = day.astimezone(UTC) + timedelta(hours=_TRACE_HOURS)
                fx["window"] = {
                    "start": day.isoformat(),
                    "end": end.astimezone(STHLM).isoformat(),
                }
                path = Path(tmp) / f"dst-{label}.json"
                path.write_text(json.dumps(fx))
                before = dict(_WALL_SEAMS)
                _reset_store_disk()  # each day is a home of its own, not the last one's next day
                run = replay.run_fixture(path, 30)
                out[label] = (
                    run["cycles"],
                    run["counts"]["cycle"],
                    sorted(
                        k for k, v in _WALL_SEAMS.items()
                        if v != before.get(k, 0) and k not in _EXEMPT
                    ),
                )
        finally:
            _logging.disable(_logging.NOTSET)
            cm.HeatPumpOptimizerCoordinator._async_update_data = saved_update
            cm._await_process = saved_process
            replay._ts = _saved_ts
            for n, f in _saved_clock.items():
                setattr(dt_util, n, f)
    return out


try:
    harness.FakeServices.async_call = _capturing_call
    cm.HeatPumpOptimizerCoordinator._async_update_data = _capturing_update
    _traced_days = _traced_replay(on_day=lambda label: (
        _walk_label.__setitem__(0, label),
        _walks.__setitem__(label, {"forecasts": [], "prices": []}),
    ))
finally:
    harness.FakeServices.async_call = _saved_call
    cm.HeatPumpOptimizerCoordinator._async_update_data = _saved_update

# The committed day prices from a price entity, so the lane's own recorded
# price walk (the Tibber path) never runs above. One hour of the same days
# with the Tibber source and the price entity as the recorded series reaches
# it, untraced: this pins the walk and its labels, not production.
with tempfile.TemporaryDirectory() as _tmp:
    try:
        harness.FakeServices.async_call = _capturing_call
        cm.HeatPumpOptimizerCoordinator._async_update_data = _capturing_update
        replay._ts = lambda raw: (
            datetime.fromisoformat(raw).astimezone(STHLM) if raw else None
        )
        for _label, _day in _TRACE_DAYS:
            _walk_label[0] = _label
            _fx = _shifted(_REPLAY_SRC, _day.astimezone(UTC) - _REPLAY_DAY0.astimezone(UTC))
            _fx["entry"]["data"]["price_source"] = const.PRICE_SOURCE_TIBBER
            _fx["price_series_entity"] = _fx["entry"]["data"]["price_entity"]
            _fx["window"] = {
                "start": _day.isoformat(),
                "end": (_day.astimezone(UTC) + timedelta(hours=1)).astimezone(STHLM).isoformat(),
            }
            # The recorded day is 24 hours long and the autumn one 25. A quarter past the
            # recording's last row has no known price, so the last price is recorded an hour on.
            _last = _fx["states"][_fx["price_series_entity"]]
            _last.append([(_day.astimezone(UTC) + timedelta(hours=25)).astimezone(STHLM).isoformat(),
                          *_last[-1][1:]])
            _path = Path(_tmp) / f"walk-{_label}.json"
            _path.write_text(json.dumps(_fx))
            _reset_store_disk()
            replay.run_fixture(_path, 30)
    finally:
        harness.FakeServices.async_call = _saved_call
        cm.HeatPumpOptimizerCoordinator._async_update_data = _saved_update
        replay._ts = _saved_ts

_want_cycles = _TRACE_HOURS * 2
R.check(
    "the replay lane steps a zoned clock in UTC: every day runs its true cycles",
    all(v[0] == _want_cycles and v[1] == 0 for v in _traced_days.values()),
    f"(cycles, cycle failures) per day "
    f"{ {k: v[:2] for k, v in _traced_days.items()} }, want {_want_cycles}",
)


def _walk_steps(stamps: list) -> set:
    """The distinct true steps, in seconds, between consecutive stamps."""
    ts = [datetime.fromisoformat(x).timestamp() for x in stamps]
    return {b - a for a, b in zip(ts, ts[1:])}


def _labels_in_zone(stamps: list) -> bool:
    return all(
        datetime.fromisoformat(x).utcoffset()
        == datetime.fromisoformat(x).astimezone(STHLM).utcoffset()
        for x in stamps
    )


_walk_facts = {
    k: (
        len(v["forecasts"]),
        set().union(*(_walk_steps(f) for f in v["forecasts"])) if v["forecasts"] else set(),
        len(v["prices"]),
        _walk_steps(v["prices"]),
        _labels_in_zone(v["prices"]),
    )
    for k, v in _walks.items()
}
R.check(
    "the replay lane's forecast walk steps one true hour, across both transitions",
    all(f[0] > 0 and f[1] == {3600.0} for f in _walk_facts.values()),
    f"(forecast calls, steps) {({k: f[:2] for k, f in _walk_facts.items()})}",
)
R.check(
    "the replay lane's price walk labels every true quarter of the day in the zone",
    _walk_facts["spring"][2:] == (92, {900.0}, True)
    and _walk_facts["autumn"][2:] == (100, {900.0}, True)
    and _walk_facts["plain"][2:] == (96, {900.0}, True),
    f"(quarters, steps, labels in zone) {({k: f[2:] for k, f in _walk_facts.items()})}",
)
R.check(
    "no production seam does wall-clock arithmetic across either transition",
    not _traced_days["spring"][2] and not _traced_days["autumn"][2],
    f"spring {_traced_days['spring'][2]} autumn {_traced_days['autumn'][2]}",
)
R.check(
    "NULL CONTROL: the plain day reads no seam, and the tracer did run",
    not _traced_days["plain"][2]
    and _WALL_SEAMS.get(("tariff.py", "_window_slot"), 0) > 0,
    f"plain {_traced_days['plain'][2]}, exempt label hits "
    f"{_WALL_SEAMS.get(('tariff.py', '_window_slot'), 0)}",
)


# ---------------------------------------------------------------------------
# The two arms the first tracer lacked (#1756). The run above replays one
# configuration with every solve succeeding, so it is blind in two ways its
# own barrier text did not name (RCA-BULK-1 section 1). One blind spot is a
# seam reached only through an option; the other is a seam that executes but
# whose operands never straddle the transition. Each arm answers one.
# ---------------------------------------------------------------------------
R.section("the manual override lasts its stated length in true time (#1756, D9)")

# ``now + timedelta(hours=20)`` on a zoned stamp adds wall clock: applied the
# evening before the autumn fold the override lasted 21 true hours, and the
# spring gap cut it to 19. The same sum clamps a far ``expires_at`` in
# ``build_override`` and ends each step in ``channel_pins``.
from harness import FakeServiceCall  # noqa: E402
from heatpump_optimizer import services as _services  # noqa: E402
from heatpump_optimizer.accuracy import utc_elapsed_seconds as _elapsed_s  # noqa: E402
from homeassistant.config_entries import ConfigEntryState  # noqa: E402
from heatpump_optimizer.manual_plan import build_override  # noqa: E402

_override_hours = {}
for _label, _evening in (
    ("autumn", datetime(2026, 10, 24, 23, 0, tzinfo=STHLM)),
    ("spring", datetime(2026, 3, 28, 23, 0, tzinfo=STHLM)),
    ("plain", datetime(2026, 10, 17, 23, 0, tzinfo=STHLM)),
):
    _hass = FakeHass()
    _entry = FakeEntry(data={}, entry_id=f"override-{_label}")
    _coord = HeatPumpOptimizerCoordinator(_hass, _entry)

    async def _no_refresh(*_a, **_k):
        return None

    _coord.async_request_refresh = _no_refresh
    _entry.state = ConfigEntryState.LOADED
    _entry.runtime_data = _coord
    _hass.config_entries.entries.append(_entry)
    dt_util.freeze(_evening)
    try:
        asyncio.run(
            _services.handle_apply_manual_plan(
                _hass,
                FakeServiceCall("heatpump_optimizer", "apply_manual_plan", {"dhw_slots": []}),
            )
        )
        _far = build_override(
            dhw_slots=[], space_slots=None, now=_evening,
            expires_at=_evening + timedelta(hours=48),
        )
    finally:
        dt_util.freeze(None)
    _override_hours[_label] = (
        _elapsed_s(_coord._manual_override.expires_at, _evening) / 3600.0,
        _elapsed_s(_far.expires_at, _evening) / 3600.0,
    )
R.check(
    "a default override applied the evening before either transition lasts 20 true hours",
    all(v[0] == const.MANUAL_PLAN_WINDOW_HOURS for v in _override_hours.values()),
    f"(default, clamped far expiry) hours {_override_hours}",
)
R.check(
    "a far expires_at is clamped to the same 20 true hours",
    all(v[1] == const.MANUAL_PLAN_WINDOW_HOURS for v in _override_hours.values()),
    f"{_override_hours}",
)
R.check(
    "NULL CONTROL: on a plain day the 20 hours were always right",
    _override_hours["plain"] == (20.0, 20.0),
    f"{_override_hours['plain']}",
)

# ``channel_pins`` judges a step by overlap with ``[ref, ref + step)``. The
# step 02:45 CEST on the autumn day ends at 02:00 CET, a true quarter hour
# later. Wall-added it ends at 03:00 CET, an hour and a quarter later, and a
# slot starting at 02:30 CET (30 true minutes after the step ended) then
# overlaps it and pins it on.
_pin_step = datetime(2026, 10, 25, 2, 45, tzinfo=STHLM)  # fold 0: 00:45Z
_pin_far = datetime(2026, 10, 25, 2, 30, fold=1, tzinfo=STHLM)  # 01:30Z
_pin_near = datetime(2026, 10, 25, 2, 50, tzinfo=STHLM)  # 00:50Z, inside the step


def _pin_for(slot_start: datetime):
    override = ManualOverride(
        space_slots=None,
        dhw_slots=[(slot_start, slot_start + timedelta(hours=1))],
        expires_at=datetime(2026, 10, 26, 2, 0, tzinfo=STHLM),
    )
    return override.channel_pins("dhw", [_pin_step], timedelta(minutes=15))


R.check(
    "a step ending at the autumn fold stays off for a slot that starts 30 true minutes after it",
    _pin_for(_pin_far) == [PIN_OFF],
    f"pins {_pin_for(_pin_far)}",
)
R.check(
    "NULL CONTROL: a slot that starts inside the step still pins it on",
    _pin_for(_pin_near) == [PIN_ON],
    f"pins {_pin_for(_pin_near)}",
)

R.section("the DST tracer: config arm and straddle arm (#1756)")

_CAPACITY_MASK = {
    const.CONF_PEAK_TARIFF_ENABLED: True,
    const.CONF_PEAK_TARIFF_HOURS: "07:00-19:00",
    const.CONF_PEAK_TARIFF_OFFPEAK_FACTOR: 0.5,
}
_MANUAL_PLAN_AT = 1  # cycle ahead of both transitions (00:30 true time)


async def _apply_plan_before_fold(coord, day, n):
    """The apply service, as the card calls it, once, ahead of the fold."""
    if n != _MANUAL_PLAN_AT:
        return

    async def no_refresh(*_a, **_k):
        return None

    coord.async_request_refresh = no_refresh
    coord.entry.state = ConfigEntryState.LOADED
    coord.entry.runtime_data = coord
    coord.hass.config_entries.entries.append(coord.entry)
    start = (day.astimezone(UTC) + timedelta(hours=1)).astimezone(STHLM)
    end = (day.astimezone(UTC) + timedelta(hours=6)).astimezone(STHLM)
    await _services.handle_apply_manual_plan(
        coord.hass,
        FakeServiceCall(
            "heatpump_optimizer", "apply_manual_plan",
            {"dhw_slots": [{"start": start.isoformat(), "end": end.isoformat()}]},
        ),
    )


_arm_runs = {
    f"tariff {w} min": _traced_replay(
        {**_CAPACITY_MASK, const.CONF_PEAK_TARIFF_WINDOW: w},
        before_cycle=_apply_plan_before_fold,
    )
    for w in (15, 60)
}
_arm_runs["straddle"] = _traced_replay(solve_fails=range(3, 7))


def _arm_seams(run: dict, days=("spring", "autumn")) -> dict:
    return {k: v[2] for k, v in run.items() if k in days and v[2]}


R.check(
    "every arm runs its true cycles on every day, none failing outright",
    all(
        v[0] == _want_cycles and v[1] == 0
        for run in _arm_runs.values() for v in run.values()
    ),
    f"(cycles, failed) { {a: {k: v[:2] for k, v in r.items()} for a, r in _arm_runs.items()} }",
)
for _arm, _run in _arm_runs.items():
    R.check(
        f"arm [{_arm}]: no production seam does wall-clock arithmetic across either transition",
        not _arm_seams(_run),
        f"{_arm_seams(_run)}",
    )
    R.check(
        f"NULL CONTROL arm [{_arm}]: the plain day reads no seam",
        not _run["plain"][2],
        f"{_run['plain'][2]}",
    )

R.section("rate limiters, retry stamps and manual-plan compares across the fold (round-9 F10.1d)")

# Every site below subtracted or compared two stamps that share the one
# ZoneInfo object, which CPython reads as wall clock. LAST/NOW are 02:55 on
# the autumn fold day, a true hour apart and a wall zero apart.
_FOLD_LAST = datetime(2026, 10, 25, 2, 55, tzinfo=STHLM)  # 00:55Z
_FOLD_NOW = datetime(2026, 10, 25, 2, 55, tzinfo=STHLM, fold=1)  # 01:55Z
_FOLD_NOW_10M = datetime(2026, 10, 25, 2, 5, tzinfo=STHLM, fold=1)  # 01:05Z
_FOLD_LAST_S = _FOLD_LAST.astimezone(UTC)
_PLAIN_LAST = datetime(2026, 10, 24, 2, 55, tzinfo=STHLM)
_PLAIN_NOW = datetime(2026, 10, 24, 3, 55, tzinfo=STHLM)


def _fold_coord(hass=None, **cfg):
    base = {
        "tibber_token": "x",
        "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor",
    }
    return HeatPumpOptimizerCoordinator(hass or FakeHass(), FakeEntry(data={**base, **cfg}))


from heatpump_optimizer import power_guard as _power_guard  # noqa: E402
from heatpump_optimizer import pump_arbiter as _arbiter  # noqa: E402
from heatpump_optimizer import whatif as _whatif_dst  # noqa: E402
from heatpump_optimizer.freq_control import FREQ_MIN_SAMPLES  # noqa: E402
from heatpump_optimizer.manual_plan import build_override  # noqa: E402

for _label, _l, _n in (
    ("the fold hour", _FOLD_LAST, _FOLD_NOW),
    ("NULL CONTROL: a plain hour", _PLAIN_LAST, _PLAIN_NOW),
):
    _guard = _power_guard.GuardState()
    _guard._last_event = _l
    R.check(f"{_label}: a meter event a true hour on is not throttled", not _guard.throttled(_n), "")

_arb_held = _arbiter.ArbiterState()
_real_issues = _arbiter.issues
_arbiter.issues = SimpleNamespace(create_issue=lambda *a, **k: None)
_arbiter._not_held(SimpleNamespace(hass=None, entry_id="dst"), _arb_held, "mode", {"entity": "x", "observed": "x", "value": "x"}, _FOLD_LAST)
_arbiter.issues = _real_issues
_retry_min = (_arb_held.retry["mode"].astimezone(UTC) - _FOLD_LAST_S).total_seconds() / 60.0
R.check(
    "a pump write retry set on the fold night waits a true 5 minutes",
    _retry_min == _arbiter.RETRY_MINUTES,
    f"{_retry_min} min",
)
R.check(
    "and is due once those 5 true minutes have passed, not an hour of wall clock later",
    utc_elapsed_seconds(_FOLD_NOW, _arb_held.retry["mode"]) >= 0,
    "",
)

# The arbiter's two other seams: the echo grace in ``hold`` and the retry gate
# in ``_write``. A write at 02:59 CEST read back at 02:00 CET is a true 60 s,
# past the 20 s grace, though the wall difference is -3540 s. A retry stamped
# 5 true minutes after a 02:58 CEST failure is labelled 02:03 CET, which the
# wall clock has already passed.
_arb_hass = FakeHass()
_arb_hass.states.set("number.dhw", FakeState("55"))


class _ArbCoord:  # weak-referenceable, as the arbiter's WeakKeyDictionary needs
    hass = _arb_hass
    _config = {const.CONF_DHW_SETPOINT_ENTITY: "number.dhw"}

    def arbiter_inputs(self):
        return _arbiter.ArbiterInputs(
            hass=self.hass,
            config=self._config,
            mode="auto",
            plan=None,
            plan_stale=False,
            entry_released=False,
            state=None,
            thermal=None,
            params=None,
            action={},
            measured_power_kw=None,
            disinfecting=False,
        )


_arb_coord = _ArbCoord()
_echo_at = datetime(2026, 10, 25, 2, 59, tzinfo=STHLM)
_echo_now = datetime(2026, 10, 25, 2, 0, tzinfo=STHLM, fold=1)
_echo_held = _arbiter.state_for(_arb_coord)
_echo_held.written["dhw_setpoint"] = (60.0, _echo_at)
_arbiter.hold(_arb_coord, _echo_now)
R.check(
    "a pump write read back a true 60 s later across the fold is past its 20 s echo grace",
    _echo_held.misses.get("dhw_setpoint") == 1,
    f"misses {dict(_echo_held.misses)}",
)
_echo_held.written.clear()
_echo_held.misses.clear()
_echo_held.written["dhw_setpoint"] = (60.0, _PLAIN_LAST)
_arbiter.hold(_arb_coord, _PLAIN_NOW)
R.check(
    "NULL CONTROL: a plain-hour write read back an hour later is past its grace",
    _echo_held.misses.get("dhw_setpoint") == 1,
    f"misses {dict(_echo_held.misses)}",
)
_gate_failed_at = datetime(2026, 10, 25, 2, 58, tzinfo=STHLM)
_echo_held.retry["dhw_setpoint"] = utc_shift(_gate_failed_at, timedelta(minutes=_arbiter.RETRY_MINUTES))
_echo_held.written.clear()
try:
    asyncio.run(_arbiter._write(_arb_coord, "dhw_setpoint", 60.0, _gate_failed_at))
except Exception:  # noqa: BLE001 - the write path past the gate is not under test
    pass
R.check(
    "a pump write retry stamped 5 true minutes after a 02:58 CEST failure still holds at 02:58 CEST",
    "dhw_setpoint" not in _echo_held.written and not _arb_hass.services.calls,
    f"written {dict(_echo_held.written)}, calls {len(_arb_hass.services.calls)}",
)
_spring_guard = _power_guard.GuardState()
_spring_guard._last_event = datetime(2026, 3, 29, 1, 59, 58, tzinfo=STHLM)
R.check(
    "spring gap: a meter event a true 5 s after the last is throttled, not 62 minutes of wall clock on",
    _spring_guard.throttled(datetime(2026, 3, 29, 3, 0, 3, tzinfo=STHLM)),
    "",
)

dt_util.freeze(_FOLD_NOW)
_c = _fold_coord(**{const.CONF_SNOW_ROOF_FACTOR_ENABLED: True})
# The heavy-snow hold: 2.5 true days after the last heavy fall it has lapsed
# (SNOW_ROOF_DAYS is 2), though the wall clock reads 1 day 23 h 30 min.
_c._last_heavy_snow = datetime(2026, 10, 23, 2, 55, tzinfo=STHLM)
_c._snow_accum_last = None
_hold_now = datetime(2026, 10, 25, 2, 25, tzinfo=STHLM, fold=1)
R.check(
    "the roof-snow hold has lapsed 2 days 30 true minutes after the last heavy fall",
    _c._update_snow_memory(_hold_now, np.zeros(4)) is False,
    "",
)
_c._last_heavy_snow = datetime(2026, 10, 23, 2, 55, tzinfo=STHLM)
R.check(
    "NULL CONTROL: the same hold is still on a true 1 day 23 h 30 min after",
    _c._update_snow_memory(datetime(2026, 10, 25, 2, 25, tzinfo=STHLM), np.zeros(4)) is True,
    "",
)
_c = _fold_coord(**{const.CONF_SNOW_ROOF_FACTOR_ENABLED: True})
_c._snow_accum_last, _c._snow_accum_cm = _FOLD_LAST, 10.0
_c._update_snow_memory(_FOLD_NOW, np.zeros(4))
R.check(
    "snow memory decays over the true hour of the fold, not the wall zero",
    abs(_c._snow_accum_cm - 10.0 * np.exp(-1 / 24)) < 1e-9,
    f"{_c._snow_accum_cm}",
)

_c = _fold_coord()
_whatif_dst.state_for(_c).last_at = _FOLD_LAST
_sim = asyncio.run(_c.async_simulate({}, limited=True))
R.check(
    "the what-if limiter lets a call a true hour after the last one through",
    _sim.get("rate_limited") is False,
    f"{_sim}",
)

dt_util.freeze(_FOLD_NOW_10M)
_c = _fold_coord(
    peak_guard_enabled=True,
    house_power_entity="sensor.house_power",
    main_fuse_amperes=16.0,
    main_fuse_phases=1,
    **{const.CONF_PEAK_TARIFF_ENABLED: True},
)
_seen: list = []
_c._peak_tracker.observe = lambda *a, **k: _seen.append(k.get("dt_hours"))
_c._guard_last_fold = _FOLD_LAST
_c._on_power_event(SimpleNamespace(data={"new_state": FakeState("6500", unit="W")}))
R.check(
    "the meter fold weighs a sample by its true 10 minutes across the fold",
    len(_seen) == 1 and _seen[0] is not None and abs(_seen[0] - 1 / 6) < 1e-9,
    f"{_seen}",
)

dt_util.freeze(_FOLD_NOW)
_hass = FakeHass()
_hass.states.set("number.freq", FakeState("45", attributes={"min": 20.0, "max": 120.0}))
_c = _fold_coord(_hass, compressor_freq_entity="number.freq", freq_control_mode="control")
_c._measured_power = 2.0
_c._current_action = {"power": 1.5, "dhw_power": 0.5}
for _ in range(FREQ_MIN_SAMPLES + 1):
    learners_of(_c).freq_map.observe(45.0, 2.0, 20.0, 120.0)
_c._freq_last_write = _FOLD_LAST
asyncio.run(_c._command_frequency())
R.check(
    "a compressor frequency write a true hour after the last one is not rate-limited",
    len(_hass.services.calls) == 1,
    f"{len(_hass.services.calls)} writes",
)

_mp_now = datetime(2026, 10, 24, 6, 30, tzinfo=STHLM)
_mp_exp = datetime(2026, 10, 25, 2, 15, tzinfo=STHLM, fold=1)  # 45 true min past the cap
_built = build_override(dhw_slots=[], space_slots=[], expires_at=_mp_exp, now=_mp_now)
R.check(
    "a far expiry applied the morning before the fold clamps to 20 true hours",
    (_built.expires_at.timestamp() - _mp_now.timestamp()) / 3600.0 == 20.0,
    f"{(_built.expires_at.timestamp() - _mp_now.timestamp()) / 3600.0} h",
)
_mp_over = ManualOverride(
    space_slots=[], dhw_slots=[],
    expires_at=datetime(2026, 10, 25, 2, 30, tzinfo=STHLM, fold=1), created_at=_mp_now,
)
R.check(
    "an override expiring 02:30 CET is still running at 02:45 CEST, a true 45 minutes before",
    not _mp_over.is_expired(datetime(2026, 10, 25, 2, 45, tzinfo=STHLM)),
    "",
)
try:
    build_override(
        dhw_slots=[], space_slots=[],
        expires_at=datetime(2026, 10, 25, 2, 30, tzinfo=STHLM, fold=1),
        now=datetime(2026, 10, 25, 2, 45, tzinfo=STHLM),
    )
    _past_refused = False
except Exception as _exc:  # ManualPlanError
    _past_refused = "not in the future" in str(_exc)
R.check(
    "an expiry 02:30 CET is in the future of 02:45 CEST, so it is accepted",
    not _past_refused,
    "",
)
_plain = build_override(
    dhw_slots=[], space_slots=[],
    expires_at=datetime(2026, 10, 24, 2, 15, tzinfo=STHLM) + timedelta(days=3),
    now=datetime(2026, 10, 20, 6, 30, tzinfo=STHLM),
)
R.check(
    "NULL CONTROL: on a plain day the same far expiry was always 20 hours",
    (_plain.expires_at.timestamp() - datetime(2026, 10, 20, 6, 30, tzinfo=STHLM).timestamp()) / 3600.0 == 20.0,
    "",
)


# ===========================================================================
# R9-F10.1e: the sites F10.1d's probes measured as misfiring, one check each
# ===========================================================================
R.section(
    "R9-F10.1e: the census-missed sites measure true time across the fold and the spring gap"
)

from dataclasses import replace  # noqa: E402

import heatpump_optimizer.away as _away  # noqa: E402
import heatpump_optimizer.boost as _boost  # noqa: E402
import heatpump_optimizer.sysid as _sysid  # noqa: E402
import heatpump_optimizer.wood_fuel as _wood_fuel  # noqa: E402
from heatpump_optimizer.comfort_learning import ComfortLearner  # noqa: E402
from heatpump_optimizer.drift import Cusum  # noqa: E402
from heatpump_optimizer.external_heat import ExternalHeatConfig, ExternalHeatDetector  # noqa: E402
from heatpump_optimizer.payload import REASON_LEGIONELLA  # noqa: E402

_F60_LAST = datetime(2026, 10, 25, 2, 59, 30, tzinfo=STHLM)  # true 60 s, wall -3540 s
_F60_NOW = datetime(2026, 10, 25, 2, 0, 30, tzinfo=STHLM, fold=1)
_SP_LAST = datetime(2026, 3, 29, 1, 59, tzinfo=STHLM)  # true 2 min, wall 62 min
_SP_NOW = datetime(2026, 3, 29, 3, 1, tzinfo=STHLM)
_NO_SWITCH = DisinfectionSwitch({}, None, None)


def _leg_guard(cfg=None, action=None):
    return LegionellaGuard(
        FakeHass(),
        "dst",
        lambda _p=ThermalParameters.from_config({}): _p,
        cfg or {},
        action=lambda: action or {},
        disinfect=_NO_SWITCH,
        dhw_blocked=lambda: False,
    )


async def _noop_drive(*_a, **_k):
    return None


_leg_target = float(ThermalParameters.from_config({}).dhw_legionella_temp)

# legionella hold minutes: 60 true seconds, not -59 wall minutes
_g = _leg_guard({const.CONF_DHW_FREE_DISINFECTION_ENABLED: True})
_g.hold_last, _g.hold_minutes = _F60_LAST, 0.0
dt_util.freeze(_F60_NOW)
asyncio.run(_g.async_track(_leg_target))
R.check(
    "legionella: a hot-to-hot gap across the fold adds its true 1 minute to the hold",
    abs(_g.hold_minutes - 1.0) < 1e-9,
    f"{_g.hold_minutes}",
)
# legionella refusal window: a credit a true hour after the last passes on the fold, and
# one a true 2 minutes after it is refused across the spring gap
_g = _leg_guard()
_g.last_cycle = _FOLD_LAST
dt_util.freeze(_FOLD_NOW)
asyncio.run(_g.async_track(_leg_target))
R.check(
    "legionella: a credit a true hour after the last is not refused across the fold",
    _g.last_cycle is not _FOLD_LAST,
    "",
)
_g = _leg_guard()
_g.last_cycle = _SP_LAST
dt_util.freeze(_SP_NOW)
asyncio.run(_g.async_track(_leg_target))
R.check(
    "legionella: a credit a true 2 minutes after the last is refused across the spring gap",
    _g.last_cycle is _SP_LAST,
    "",
)
# legionella boost bound: 12 true hours (11 wall hours) closes the window
_g = _leg_guard(action={"dhw_reason": REASON_LEGIONELLA})
_g.boost_active, _g.boost_started = True, datetime(2026, 10, 24, 22, 30, tzinfo=STHLM)
_g._drive_switch = _noop_drive
dt_util.freeze(datetime(2026, 10, 25, 9, 30, tzinfo=STHLM))
asyncio.run(_g.async_track_cycle(50.0))
R.check(
    "legionella: the 12 h boost bound closes at 12 true hours across the fold",
    _g.boost_active is False,
    "",
)
# legionella credited-since-start: a cycle credited 20 true minutes after the boost began
_g = _leg_guard({const.CONF_DHW_TEMP_ENTITY: "sensor.dhw"})
_g.boost_active = True
_g.cycle.peak = 60.0
_g.boost_started = datetime(2026, 10, 25, 2, 50, tzinfo=STHLM)
_g.last_cycle = datetime(2026, 10, 25, 2, 10, tzinfo=STHLM, fold=1)
_g._drive_switch = _noop_drive
dt_util.freeze(datetime(2026, 10, 25, 2, 20, tzinfo=STHLM, fold=1))
asyncio.run(_g.async_track_cycle(60.0))
R.check(
    "legionella: a cycle credited a true 20 minutes into the boost counts as credited",
    _g.attempt is None,
    f"{_g.attempt}",
)
dt_util.freeze(None)

# drift: the starvation window is a true hour on the fold, a true 2 minutes in the spring gap
for _label, _a, _b, _want in (
    ("fold", _FOLD_LAST, _FOLD_NOW, True),
    ("spring gap", _SP_LAST, _SP_NOW, False),
):
    _c = Cusum(threshold=3.0, drift=0.5)
    _c.tripped, _c.stat, _c.last_fed = True, 5.0, _a
    R.check(
        f"drift: a latch starved for a true hour releases on the {_label} only if the hour passed",
        _c.release_if_starved(_b, 1.0) is _want,
        "",
    )

# comfort_learning and external_heat decay by true elapsed time
_cl = ComfortLearner()
_cl.evidence, _cl.last_update = 4.0, _F60_LAST
_cl._decay(_F60_NOW)
R.check(
    "comfort learning: evidence decays over the true minute, not by a negative wall span",
    abs(_cl.evidence - 4.0 * 0.5 ** ((60.0 / 86400.0) / 21.0)) < 1e-9,
    f"{_cl.evidence}",
)
_det = ExternalHeatDetector(ExternalHeatConfig(enabled=True, decay_minutes=90.0))
_det.state.last_active = _FOLD_LAST
_det._decay(_FOLD_NOW)
R.check(
    "external heat: confidence fades over the fold's true hour, not its wall zero",
    abs(_det.state.confidence - (1.0 - 60.0 / 90.0)) < 1e-9,
    f"{_det.state.confidence}",
)

# sysid: the 30-day arm gap and the phase clock
_si = _sysid.SystemIdentification(_sysid.SysIdConfig())
_si.last_run = datetime(
    2026, 9, 25, 5, 0, tzinfo=STHLM
)  # 30 true days and 30 min, 29 d 23 h 30 min wall
R.check(
    "sysid: arming after a true 30 days is allowed across the autumn fold",
    _si.arm(datetime(2026, 10, 25, 4, 30, tzinfo=STHLM)) is True,
    "",
)


def _sysid_phase(started, now, phase):
    si = _sysid.SystemIdentification(_sysid.SysIdConfig())
    si.phase, si.phase_started, si._baseline_temp = phase, started, 20.0
    si.step(
        now=now,
        room_temp=20.0,
        outdoor_temp=0.0,
        price=1.0,
        price_horizon=np.ones(8),
        learner_samples=0,
        max_power_kw=5.0,
        cop=3.0,
    )
    return si.phase


R.check(
    "sysid: the 2 h step ends at 2 true hours across the fold, not the 1 h of wall clock",
    _sysid_phase(
        datetime(2026, 10, 25, 1, 30, tzinfo=STHLM),
        datetime(2026, 10, 25, 2, 30, tzinfo=STHLM, fold=1),
        _sysid.PHASE_STEP,
    )
    == _sysid.PHASE_RELAX,
    "",
)


# the learners' sample gaps: coordinator replays weigh the true hour on the fold
def _house_dt(prev, now, lower):
    cfg = {}
    if lower:
        cfg = {
            "upper_floor_thermal_mass": 3.0,
            "lower_floor_thermal_mass": 8.0,
            "lower_floor_temp_entity": "sensor.lower",
        }
    c = _fold_coord(**cfg)
    seen: list = []
    base = ThermalState(
        room_temperature=21.0,
        upper_floor_temperature=21.0,
        lower_floor_temperature=20.0,
        slab_temperature=27.0,
        outdoor_temperature=-5.0,
    )
    learners_of(c)._last_house_sample, learners_of(c)._last_house_sample_time = base, prev
    c._current_state = replace(
        base,
        lower_floor_temperature=19.9,
        room_temperature=20.9,
        upper_floor_temperature=20.9,
    )
    c._current_action = {"power": 2.0}
    c._learning_frozen = lambda *a, **k: None
    c._interval_space_power = lambda: 1.0
    c._current_weather = lambda: (0.0, 0.0)

    def _sim(prev_state, power, outdoor, **kw):
        seen.append(kw.get("dt_hours"))
        return replace(
            prev_state,
            room_temperature=20.9,
            upper_floor_temperature=20.9,
            lower_floor_temperature=19.9,
        )

    c._thermal_model.simulate_step = _sim
    dt_util.freeze(now)
    asyncio.run(
        learn_lower(c, learners_of(c)._close_interval()) if lower
        else learners_of(c)._async_learn_house(learners_of(c)._close_interval())
    )
    dt_util.freeze(None)
    return seen


for _lower, _name in ((False, "house"), (True, "lower-floor")):
    _fold_seen = _house_dt(_FOLD_LAST, _FOLD_NOW, _lower)
    R.check(
        f"{_name} learner: a replay across the fold weighs the true hour, not a wall zero",
        _fold_seen == [1.0],
        f"{_fold_seen}",
    )
    _spring_seen = _house_dt(_SP_LAST, _SP_NOW, _lower)
    R.check(
        f"NULL CONTROL: the {_name} learner takes no sample across the spring gap (a true 2 minutes, under its floor)",
        _spring_seen == [],
        f"{_spring_seen}",
    )

_c = _fold_coord()
_rates: list = []
learners_of(_c)._buffer_bounds = lambda: (0.0, 1e9)
learners_of(_c)._apply_buffer_rate = lambda r: _rates.append(r)


async def _no_save():
    return None


learners_of(_c).async_save = _no_save
_c._learning_frozen = lambda *a, **k: None
_c._current_action = {"power": 0.0}
learners_of(_c)._last_buffer_temp_sample, learners_of(_c)._last_buffer_sample_time = 50.0, _FOLD_LAST
learners_of(_c)._buffer_heating_since_sample = False
dt_util.freeze(_FOLD_NOW)
asyncio.run(learners_of(_c).async_learn_buffer(48.0))
dt_util.freeze(None)
R.check(
    "buffer cooling learner: a sample a true hour on across the fold is accepted",
    bool(_rates),
    "",
)


# the outage recovery window and the DHW queue hold
def _outage(at):
    c = _fold_coord(**{const.CONF_OUTAGE_RECOVERY_ENABLED: True})
    c._thermal_params.dhw_enabled = False
    dt_util.freeze(at)
    c._detect_outage("2020-01-01T00:00:00+00:00")
    dt_util.freeze(None)
    return c


_c = _outage(datetime(2026, 10, 25, 1, 30, tzinfo=STHLM))
R.check(
    "outage recovery: still active a true 45 minutes before its end across the fold",
    _c._outage_recovery_active(datetime(2026, 10, 25, 2, 45, tzinfo=STHLM)) is True,
    "",
)
_c = _outage(datetime(2026, 10, 25, 0, 50, tzinfo=STHLM))
R.check(
    "outage recovery: over once the true end has passed, though the wall clock reads before it",
    _c._outage_recovery_active(datetime(2026, 10, 25, 2, 20, tzinfo=STHLM, fold=1))
    is False,
    "",
)
_c = _outage(datetime(2026, 10, 25, 2, 20, tzinfo=STHLM))
R.check(
    "outage DHW hold: still queueing a true 35 minutes before its end across the fold",
    _c._outage_dhw_hold(datetime(2026, 10, 25, 2, 30, tzinfo=STHLM)) is True,
    "",
)
_c = _outage(datetime(2026, 10, 25, 2, 5, tzinfo=STHLM))
R.check(
    "outage DHW hold: released a true 30 minutes after its end",
    _c._outage_dhw_hold(datetime(2026, 10, 25, 2, 20, tzinfo=STHLM, fold=1)) is False,
    "",
)

# boost: a two-hour boost lasts two true hours, is active until its true end, and is clamped in true time
_set_at = datetime(2026, 10, 25, 1, 30, tzinfo=STHLM)
_held = _boost.BoostState()
_held.set(_boost.CHANNEL_DHW, True, _set_at)
R.check(
    "boost: set on the fold night lasts a true two hours",
    utc_elapsed_seconds(_held.until[_boost.CHANNEL_DHW], _set_at) / 3600.0 == 2.0,
    "",
)
_held = _boost.BoostState()
_held.until[_boost.CHANNEL_DHW] = datetime(2026, 10, 25, 2, 50, tzinfo=STHLM)
R.check(
    "boost: inactive once its true end has passed, though the wall clock reads before it",
    _held.active(
        _boost.CHANNEL_DHW, datetime(2026, 10, 25, 2, 20, tzinfo=STHLM, fold=1)
    )
    is False,
    "",
)
_held.until[_boost.CHANNEL_DHW] = datetime(2026, 10, 25, 2, 30, tzinfo=STHLM, fold=1)
_held.expire(datetime(2026, 10, 25, 2, 45, tzinfo=STHLM))
R.check(
    "boost: kept with a true 45 minutes still to run across the fold",
    _boost.CHANNEL_DHW in _held.until,
    "",
)
_held.until[_boost.CHANNEL_DHW] = datetime(2026, 10, 25, 4, 45, tzinfo=STHLM)
_exp_now = datetime(2026, 10, 25, 2, 45, tzinfo=STHLM)
_held.expire(_exp_now)
R.check(
    "boost: an end three true hours out is clamped to two true hours from now",
    utc_elapsed_seconds(_held.until[_boost.CHANNEL_DHW], _exp_now) / 3600.0 == 2.0,
    "",
)

# away: hours until a presence calendar's return, typed as local wall text across the fold
# (00:45 CEST is 22:45Z; 03:45 CET is 02:45Z, a true four hours)
async def _away_estimate(target_temp):
    return _away.estimate_recovery_hours(
        ThermalModel(ThermalParameters.from_config({})),
        ThermalState(room_temperature=21.0, outdoor_temperature=0.0),
        target_temp, 0.0,
    )


_away_state = asyncio.run(_away.resolve(
    _away.AwayConfig(presence_entity="calendar.holiday"),
    now=datetime(2026, 10, 25, 0, 45, tzinfo=STHLM),
    presence_raw="on",
    presence_attributes={"end_time": "2026-10-25 03:45:00"},
    return_raw=None,
    comfort_temp=21.0,
    comfort_at=lambda _at: 21.0,
    estimate_recovery=_away_estimate,
))
R.check(
    "away: hours until a presence end time typed across the fold are the true 4, not the wall 3",
    abs(_away_state.hours_until_return - 4.0) < 1e-9,
    f"{_away_state.hours_until_return}",
)
# sysid's sample series and the typed wood slots: the same instants are
# labelled in the shared zone across the fold (01:00Z falls between 02:45
# CEST and 02:00 CET). They must give the result the UTC-labelled stamps
# give, since those subtract as true time.
_SID_START = datetime(2026, 10, 24, 22, 30, tzinfo=timezone.utc)


def _sid_samples(label):
    """The v4.0.5 synthetic step response (C 6, UA 0.12, 0.5 kW free heat), every sample 10 true minutes on."""
    out, temp, when = [], 20.7, _SID_START
    for phase, power, steps in ((_sysid.PHASE_STEP, 3.0, 12), (_sysid.PHASE_RELAX, 0.0, 19)):
        for _ in range(steps):
            out.append(_sysid.SysIdSample(when.astimezone(label), temp, 0.0, power, phase))
            temp += (1.0 / 6.0) * (power + 0.5 - 0.12 * temp) / 6.0
            when += timedelta(minutes=10)
    return out


def _sid_with(label):
    si = _sysid.SystemIdentification(_sysid.SysIdConfig())
    si.samples = _sid_samples(label)
    return si


_sid_local, _sid_utc = _sid_with(STHLM), _sid_with(timezone.utc)
R.check(
    "sysid identify: samples straddling the fold fit as the same instants labelled in UTC",
    _sid_utc.identify().completed and repr(_sid_local.identify()) == repr(_sid_utc.identify()),
    f"{_sid_local.identify()} vs {_sid_utc.identify()}",
)
_ser_local = _sysid._slab_series(_sid_local.samples)
_ser_utc = _sysid._slab_series(_sid_utc.samples)
R.check(
    "sysid slab series: the interval lengths across the fold are the true quarters",
    _ser_local is not None
    and _ser_utc is not None
    and bool(np.array_equal(_ser_local[3], _ser_utc[3])),
    f"{None if _ser_local is None else _ser_local[3]}",
)
_hw_seen: list = []
_real_halfwidth = _sysid._declared_night_halfwidth
_sysid._declared_night_halfwidth = lambda *a: _hw_seen.append(a[4][2]) or 0.0
for _label in (STHLM, timezone.utc):
    _si = _sid_with(_label)
    _si.samples = [_s for _s in _si.samples if _s.phase == _sysid.PHASE_SETTLING]
    _si.samples[-2:] = [
        _sysid.SysIdSample(
            _FOLD_LAST.astimezone(_label), 20.0, -2.0, 0.0, _sysid.PHASE_SETTLING
        ),
        _sysid.SysIdSample(
            _FOLD_NOW.astimezone(_label), 20.0, -2.0, 0.0, _sysid.PHASE_SETTLING
        ),
    ]
    _si._slab_pair, _si._slab_prior, _si._baseline_temp = (8.0, 0.5), (0.2, 6.0), 20.0
    _si._unadoptable(1.0, -2.0)
_sysid._declared_night_halfwidth = _real_halfwidth
R.check(
    "sysid adoption gate: the settle interval across the fold is the true hour, as in UTC",
    _hw_seen == [1.0, 1.0],
    f"{_hw_seen}",
)

# wood_fuel: a typed slot 02:00 to 04:00 across the fold is three true hours
_wf_stamps = [
    (
        datetime(2026, 10, 25, 0, 0, tzinfo=timezone.utc) + timedelta(minutes=15 * i)
    ).astimezone(STHLM)
    for i in range(16)
]
_wf_typed = _wood_fuel.wood_slots_to_kw(
    [{"liters": 40.0, "start": "2026-10-25T02:00:00", "end": "2026-10-25T04:00:00"}],
    _wf_stamps,
    0.25,
    "birch",
    "packed",
    75.0,
)
R.check(
    "wood fuel: a typed slot across the fold spreads its liters over the true three hours",
    abs(max(_wf_typed) - _wood_fuel.liters_to_kwh(40.0, "birch", "packed", 75.0) / 3.0)
    < 1e-9,
    f"{max(_wf_typed)}",
)


# Standalone loaders: tests/open_meteo.py execs open_meteo.py and const.py under a stub with
# only homeassistant.core and helpers.aiohttp_client, so a true-time helper imported from
# accuracy (which needs homeassistant.util) breaks it at import (the F10.1d red). The
# loader's modules may import from the package only what it loads, and no unstubbed HA module.
import ast  # noqa: E402
from pathlib import Path  # noqa: E402

_PKG_DIR = Path(_sysid.__file__).parent
_LOADER_STUBS = {"homeassistant", "homeassistant.core", "homeassistant.helpers", "homeassistant.helpers.aiohttp_client", "aiohttp"}


def _imports_of(name):
    sibs, ext = set(), set()
    for node in ast.walk(ast.parse((_PKG_DIR / f"{name}.py").read_text())):
        if isinstance(node, ast.ImportFrom) and node.level:
            sibs.update([node.module] if node.module else [a.name for a in node.names])
        elif isinstance(node, ast.ImportFrom) and node.module:
            ext.add(node.module)
        elif isinstance(node, ast.Import):
            ext.update(a.name for a in node.names)
    return sibs, ext


_loaded = ("const", "drift", "replay_doc", "open_meteo")
_loader_sibs = set().union(*(_imports_of(m)[0] for m in _loaded))
_loader_ext = set().union(*(_imports_of(m)[1] for m in _loaded))
R.check(
    "open_meteo's loader finds every package module it imports among those it loads",
    _loader_sibs <= set(_loaded),
    f"{sorted(_loader_sibs - set(_loaded))}",
)
R.check(
    "and every Home Assistant module those import is one of the loader's stubs (stdlib and numpy aside)",
    all(m in _LOADER_STUBS or not m.startswith(("homeassistant", "aiohttp")) for m in _loader_ext),
    f"{sorted(m for m in _loader_ext if m.startswith(('homeassistant', 'aiohttp')) and m not in _LOADER_STUBS)}",
)



R.section("early cut-off: the minimum run and stop are true time across a DST change")

from heatpump_optimizer import early_cutoff as _ec  # noqa: E402
from heatpump_optimizer.boost import BoostState as _EcBoost  # noqa: E402
from heatpump_optimizer.pump_arbiter import ArbiterInputs as _EcInputs  # noqa: E402

_EC_UTC = timezone.utc
_EC_IDS = __import__("itertools").count()


def _ec_world(t0, switch_since):
    """A space-only plan step, a switch on since ``switch_since``, writes recorded."""
    plan = SimpleNamespace(
        timestamps=[t0 + timedelta(minutes=15 * i) for i in range(8)],
        power_schedule=[1.5] * 8, dhw_power_schedule=[0.0] * 8,
        room_temp_trajectory=[21.0] * 9, duty_floor_kw=None)
    hass = FakeHass({"switch.hp": FakeState("on", last_updated=switch_since),
                     "sensor.room": FakeState("21.0")})
    hass.async_create_task = lambda coro: asyncio.run(coro)
    inp = _EcInputs(
        hass=hass, entry=FakeEntry(data={}, entry_id=f"ec-world-{next(_EC_IDS)}"),  # the off write arms a restore, kept per entry
        config={"indoor_temp_entity": "sensor.room",
                           "heat_pump_switch_entity": "switch.hp", "optimization_interval": 30},
        mode=const.MODE_AUTO, plan=plan, plan_stale=False, entry_released=False,
        state=SimpleNamespace(dhw_temperature=50.0, lower_floor_temperature=21.0),
        thermal=None, params=SimpleNamespace(dhw_enabled=False, two_zone_enabled=False, **SEPARATE_TANK),
        action={"heat_pump_on": True}, measured_power_kw=None, disinfecting=False)
    return hass, inp


def _ec_cut_at(arm_at, switch_since, reading_at):
    """Arm at ``arm_at``, read 22.5 degC at ``reading_at``: (turn_off count, why held)."""
    held = _ec.CutoffState()
    hass, inp = _ec_world(arm_at - timedelta(minutes=5), switch_since)
    cfg = SimpleNamespace(zones=(), zone_bands=(), zone_shift_c=0.0, away_until=None, get_comfort_temp=lambda hour, when=None: 21.0)
    dt_util.freeze(arm_at)
    inp = replace(inp, opt_config=cfg)
    asyncio.run(_ec.arm(held, lambda: inp, _EcBoost(), lambda _f: None, dt_util.now(), entry=FakeEntry(), spawn=lambda coro, **_k: hass.async_create_task(coro)))
    dt_util.freeze(reading_at)
    _ec.on_room_event(held, held.wiring, SimpleNamespace(
        data={"new_state": FakeState("22.5", unit="°C")}))
    dt_util.freeze(None)
    return sum(1 for c in hass.services.calls if c[1] == "turn_off"), held.last_held


# Spring forward, 2026-03-29 01:00Z (02:00 CET -> 03:00 CEST). The switch went
# on at 00:55Z (01:55 CET); the reading is at 01:02Z (03:02 CEST): 7 minutes of
# true run, 67 on the wall clock. A wall-clock guard would cut.
_ec_spring = _ec_cut_at(datetime(2026, 3, 29, 0, 50, tzinfo=_EC_UTC),
                        datetime(2026, 3, 29, 0, 55, tzinfo=_EC_UTC),
                        datetime(2026, 3, 29, 1, 2, tzinfo=_EC_UTC))
R.check(
    "spring forward: a 7-minute true run (67 on the wall) is held by MIN_ON, not cut",
    dt_util.DEFAULT_TIME_ZONE is not _EC_UTC and _ec_spring == (0, "min_on"),
    f"(turn_off, held) {_ec_spring}",
)
# Fall back, 2026-10-25 01:00Z (03:00 CEST -> 02:00 CET). Armed 00:35Z, so the
# cycle ends 01:05Z; the reading at 01:03Z is 2 true minutes from it.
_ec_fall = _ec_cut_at(datetime(2026, 10, 25, 0, 35, tzinfo=_EC_UTC),
                      datetime(2026, 10, 25, 0, 0, tzinfo=_EC_UTC),
                      datetime(2026, 10, 25, 1, 3, tzinfo=_EC_UTC))
R.check(
    "fall back: 2 true minutes to the cycle end are held by MIN_OFF, not cut",
    _ec_fall == (0, "min_off"),
    f"(turn_off, held) {_ec_fall}",
)
# Null control: the same day, a 30-minute run and 20 minutes to the cycle end.
_ec_plain = _ec_cut_at(datetime(2026, 3, 29, 3, 0, tzinfo=_EC_UTC),
                       datetime(2026, 3, 29, 2, 30, tzinfo=_EC_UTC),
                       datetime(2026, 3, 29, 3, 10, tzinfo=_EC_UTC))
R.check(
    "NULL CONTROL: past both minimums on the transition day the warm room is cut",
    _ec_plain == (1, None),
    f"(turn_off, held) {_ec_plain}",
)


# R10-CLONE-2238 (#2238, class P2): one fact, one owner. Each check patches the
# owner to a sentinel and drives every production caller that decided the fact
# on its own copy; a caller that re-inlines its copy never reaches the sentinel.
from unittest import mock as _c2238_mock  # noqa: E402
from heatpump_optimizer import coordinator as _c2238_cmod  # noqa: E402
from heatpump_optimizer import tariff as _c2238_tmod  # noqa: E402


class _C2238Gate(Exception):
    """Raised by the patched residual gate: the learner consulted the owner."""


# P2: a fabric-loss residual too large to be a heat-loss error -- both loss
# learners consult loss_residual_rejected and nothing else.
_c2238_gated = []
for _lower, _name in ((False, "house"), (True, "lower-floor")):
    try:
        with _c2238_mock.patch.object(
            LEARNERS_CODE if _name == "house" else _c2238_cmod.zone_learning, "loss_residual_rejected",
            side_effect=_C2238Gate,
        ):
            _house_dt(_FOLD_LAST, _FOLD_NOW, _lower)
    except _C2238Gate:
        _c2238_gated.append(_name)
    finally:
        dt_util.freeze(None)
R.check(
    "R10-CLONE-2238 P2: the house and lower-floor loss learners both gate the "
    "residual through loss_residual_rejected",
    _c2238_gated == ["house", "lower-floor"],
    f"{_c2238_gated}",
)

# P2's bound itself: a residual exactly at HOUSE_LOSS_MAX_RESIDUAL is still a
# heat-loss error (the copies refused only ``>``); one ulp past it is refused.
_c2238_max = _c2238_cmod.HOUSE_LOSS_MAX_RESIDUAL
_c2238_past = float(np.nextafter(_c2238_max, np.inf))
R.check(
    "R10-CLONE-2238 P2: loss_residual_rejected keeps a residual at the bound "
    "(either sign) and refuses one just past it",
    not LEARNERS_CODE.loss_residual_rejected(_c2238_max, "house heat loss")
    and not LEARNERS_CODE.loss_residual_rejected(-_c2238_max, "house heat loss")
    and LEARNERS_CODE.loss_residual_rejected(_c2238_past, "house heat loss") is True
    and LEARNERS_CODE.loss_residual_rejected(-_c2238_past, "house heat loss") is True,
    f"bound {_c2238_max}, past {_c2238_past}",
)

# P9: each window's real local start -- the billing factors and the day labels
# are both read off tariff._window_starts.
_c2238_noon = datetime(2030, 1, 15, 12, 0, tzinfo=STHLM)
_c2238_autumn = datetime(2026, 10, 24, 21, 0, tzinfo=STHLM)
_c2238_mask = CapacityTariff(
    enabled=True, window_minutes=60, peak_hours=((7.0, 20.0),), offpeak_factor=0.0
)
with _c2238_mock.patch.object(
    _c2238_tmod, "_window_starts", create=True,
    side_effect=lambda _s, _w, n: [_c2238_noon] * int(n),
):
    _c2238_p9_f = window_factors(_c2238_mask, _c2238_autumn, 6)
    _c2238_p9_d = _c2238_tmod.plan_window_days(6, 60, _c2238_autumn)
R.check(
    "R10-CLONE-2238 P9: window_factors and plan_window_days both walk the "
    "windows through _window_starts",
    _c2238_p9_f is not None and list(_c2238_p9_f) == [1.0] * 6
    and list(_c2238_p9_d) == [_c2238_noon.toordinal()] * 6,
    f"factors {_c2238_p9_f}, days {_c2238_p9_d}",
)

R.section("a hot-water window binds from the quarter hour it opens in (#4242)")

# Each D12 row's off-grid window requires of the tank what its twin typed on
# the quarter hour at or before it requires. It differs from the window opened
# a step later (the binding before #4242), on every row but the suppressing
# holiday tier. The charge itself may differ: the
# draws stay at the minutes typed (thermal_model._windowed_draw_pattern).
from unittest import mock as _dl_mock  # noqa: E402
from profiles import house as _dl_house  # noqa: E402
from heatpump_optimizer import boost as _dl_boost  # noqa: E402
from heatpump_optimizer.dhw_draws import window_label as _dl_label  # noqa: E402
from heatpump_optimizer.dhw_planner import DhwPlanner as _DlPlanner  # noqa: E402
from heatpump_optimizer import dhw_schedule as _dl_sched  # noqa: E402
from heatpump_optimizer.dhw_schedule import binding_windows as _dl_bind, parse_windows as _dl_pw  # noqa: E402


def _dl_plan(spec: str, t0: datetime, row: str) -> list:
    """The tank requirement a 4 h horizon from ``t0`` plans for ``spec``, varied as ``row`` names."""
    cfg = _dl_house(two_zone=False, dhw=True)
    cfg["dhw_windows"] = "07:00-09:00" if row.startswith("5") else spec
    p = ThermalParameters.from_config(cfg)
    p.dhw_day_windows = [None] * 4 + [_dl_pw(spec)] + [None] * 2 if row.startswith("5") else None
    p.dhw_holiday_windows = [] if row.startswith("8 holiday") else None
    p.dhw_min_temp = p.dhw_idle_min_temp = 20.0 if row.startswith("8 away") else p.dhw_min_temp
    p.dhw_window_ready_energy = {spec: (0.1, 8)} if row.startswith("11") else p.dhw_window_ready_energy
    opt = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=4))
    ts = [(t0.astimezone(timezone.utc) + timedelta(minutes=15 * k)).astimezone(t0.tzinfo) for k in range(-1, 16)]
    n = 16
    horizon = _Horizon(
        initial_state=ThermalState(
            room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=-5.0,
            dhw_temperature=30.0 if row.startswith("3") else 48.0,
            dhw_hours_since_legionella=500.0 if row.startswith("7") else 20.0),
        prices=np.linspace(2.0, 0.5, n), outdoor_temps=np.full(n, -5.0), wind_speeds=np.zeros(n),
        precipitation=np.zeros(n), solar_radiation=np.zeros(n), start_time=t0, n_steps=n, dt=0.25,
        comfort_targets=np.full(n, 21.0), temp_min_bounds=np.full(n, 17.0), temp_max_bounds=np.full(n, 23.0),
        step_hours=np.array([t.hour + t.minute / 60.0 for t in ts[1:]]), solar_gains=np.zeros(n),
        heat_loss_factors=np.ones(n), forecast={}, t_start=0.0,
        step_weekdays=np.array([t.weekday() for t in ts]),
        holiday_flags=np.full(n + 1, True) if row.startswith("8 holiday") else None,
        humidity=None, dhw_pins=None,
    )
    planner = _DlPlanner(opt.model, opt.config, opt._pv_surplus, opt._price_known)
    plan, _ = planner._build_dhw_requirements(horizon, p_max=4.0)
    return [plan.floor_temps.tolist(), plan.ready_temps.tolist(), plan.in_window.tolist(),
            plan.legionella_step, plan.next_window_in_hours]


_DL_FRI = datetime(2026, 12, 4, 12, 0, tzinfo=STHLM)
_DL_ROWS = {  # row: (typed, its twin on the grid, opened a step later, the horizon's start)
    "2 opens inside a step": ("13:40-13:55", "13:30-13:55", "13:45-13:55", _DL_FRI),
    "3 another tank reading": ("13:40-13:55", "13:30-13:55", "13:45-13:55", _DL_FRI),
    "4 weekday selector": ("Fr 13:40-13:55", "Fr 13:30-13:55", "Fr 13:45-13:55", _DL_FRI),
    "5 weekday override": ("13:40-13:55", "13:30-13:55", "13:45-13:55", _DL_FRI),
    "6 wraps midnight": ("23:50-00:10", "23:45-00:10", "00:00-00:10", _DL_FRI.replace(hour=22)),
    "7 legionella due": ("13:40-13:55", "13:30-13:55", "13:45-13:55", _DL_FRI),
    "8 away floor": ("13:40-13:55", "13:30-13:55", "13:45-13:55", _DL_FRI),
    "8 holiday tier": ("13:40-13:55", "13:30-13:55", None, _DL_FRI),
    "9 spring forward": ("03:40-03:55", "03:30-03:55", "03:45-03:55", datetime(2026, 3, 29, 1, 0, tzinfo=STHLM)),
    "10 under a step": ("13:40-13:50", "13:30-13:50", "13:45-13:50", _DL_FRI),
    "11 learned ready energy": ("13:40-13:55", "13:30-13:55", "13:45-13:55", _DL_FRI),
}
_dl_bad = {}
for _dl_row, (_dl_typed, _dl_twin, _dl_late, _dl_t0) in _DL_ROWS.items():
    _dl_got, _dl_want = _dl_plan(_dl_typed, _dl_t0, _dl_row), _dl_plan(_dl_twin, _dl_t0, _dl_row)
    _dl_apart = _dl_got != _dl_plan(_dl_late, _dl_t0, _dl_row) if _dl_late else not any(_dl_got[2])
    _dl_apart = _dl_apart and (_dl_got[3] is not None or not _dl_row.startswith("7"))  # the cycle is due
    _dl_apart = _dl_apart and (not _dl_row.startswith("11") or _dl_got != _dl_plan(_dl_typed, _dl_t0, "2"))
    if _dl_got != _dl_want or not _dl_apart:
        _dl_bad[_dl_row] = (_dl_got[2], _dl_want[2], _dl_got[4], _dl_want[4], _dl_apart)
R.check(
    "an off-grid window requires what its twin started on the quarter hour at or before it does, every D12 row",
    not _dl_bad,
    f"{_dl_bad} -- in_window and the countdown, typed against twin; a window binding a step late "
    "readies the tank after the time typed",
)
R.check(
    "a schedule whose windows all start on the quarter hour binds as typed (the null control)",
    _dl_bind(_dl_pw("06:00-08:30, 13:30-13:45, 23:45-00:15")) == _dl_pw("06:00-08:30, 13:30-13:45, 23:45-00:15"),
    str(_dl_bind(_dl_pw("06:00-08:30, 13:30-13:45, 23:45-00:15"))),
)

R.check(
    "a learned window's label is the one typed, entered from the step it opens in, wrapping or not, "
    "and left at its end",
    [_dl_label(h, [w], 0.25) for h, w in ((13.5, (13 + 40 / 60, 13 + 55 / 60)), (23.75, (23 + 50 / 60, 10 / 60)),
                                          (13 + 55 / 60, (13 + 40 / 60, 13 + 55 / 60)), (10 / 60, (23 + 50 / 60, 10 / 60)))]
    == ["13:40-13:55", "23:50-00:10", "", ""] and _dl_label(13.5, [(13 + 40 / 60, 13 + 55 / 60)]) == "",
    "a label looked up at the step a window binds from missed it, or one typed off the grid was renamed",
)

# The plan's countdown from 12:00 to "13:40-13:55" is to 13:30, 1.5 h; to the
# minutes typed it would read 1.67 h. The circulation pump and the draw learner
# read windows_in_force unbound, at the minutes typed.
_dl_params = SimpleNamespace(dhw_demand_windows=_dl_pw("13:40-13:55"), dhw_weekly_windows=None,
                             dhw_holiday_windows=None, dhw_day_windows=None)
R.check(
    "the plan counts down to the step a window binds from; unbound readers keep the minutes typed",
    _dl_plan("13:40-13:55", _DL_FRI, "2")[4] == 1.5
    and _dl_sched.windows_in_force(_dl_params, None, _DL_FRI) == _dl_pw("13:40-13:55")
    and _dl_sched.windows_in_force(_dl_params, None, _DL_FRI, binding=True) == [(13.5, 13 + 55 / 60)],
    f"{_dl_plan('13:40-13:55', _DL_FRI, '2')[4]} {_dl_sched.windows_in_force(_dl_params, None, _DL_FRI)}",
)

# The readers holding a clock agree with the plan: the published in-window flag,
# the hours to the next window and boost's tank release. "13:40-13:55" at 13:35
# is in the step it binds from; 13:25 is the null control, five minutes before it.
_dl_c = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={
    "tibber_token": "x", "weather_entity": "weather.home",
    "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
    "dhw_enabled": True, "dhw_schedule_enabled": True, "dhw_windows": "13:40-13:55"}))
_dl_seen = {}
for _dl_t in (_DL_FRI.replace(hour=13, minute=35), _DL_FRI.replace(hour=13, minute=25)):
    with _dl_mock.patch.object(dt_util, "now", lambda _t=_dl_t: _t):
        _dl_seen[_dl_t.strftime("%H:%M")] = (
            _dl_c._dhw_in_demand_window(), _dl_c._dhw_next_window_in_hours(),
            _dl_boost._window_open(_dl_c.arbiter_inputs(), _dl_t))
R.check(
    "the in-window flag, the next-window hours and boost read the window from the step it binds from",
    _dl_seen == {"13:35": (True, 0.0, True), "13:25": (False, 0.08, False)},
    str(_dl_seen),
)

R.section("R12-SEAM-kernel-time: drift owns instants, DST arithmetic and overflow bounds")

from unittest import mock as _kt_mock  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    accuracy as _kt_acc,
    dhw_approach as _kt_app,
    drift as _kt_drift,
    draw_range as _kt_draw,
    duty_switch as _kt_duty,
    heat_curve as _kt_hc,
    manual_plan as _kt_mp,
    open_meteo as _kt_om,
    plan_slots as _kt_slots,
    price_tiles as _kt_tiles,
    pump_arbiter as _kt_arb,
    pump_slots as _kt_slotmod,
    slab_seed as _kt_slab,
    supply_hold as _kt_sup,
    tariff as _kt_tariff,
)
from heatpump_optimizer.coordinator import (  # noqa: E402
    _fabricated_forecast as _kt_fab,
    _outage_reading as _kt_outage,
    _stored_isoformat as _kt_stored_iso,
)

# 1. dhw_approach across spring gap and autumn fold (plus fold ordering of max(supply_at, tank_at)).
_kt_sp_ep = _kt_app.Episode(
    at=datetime(2026, 3, 29, 0, 50, tzinfo=timezone.utc).astimezone(STHLM),
    from_stop=False, served=5.0,
)
_kt_sp_now = datetime(2026, 3, 29, 1, 5, tzinfo=timezone.utc).astimezone(STHLM)
_kt_au_ep = _kt_app.Episode(
    at=datetime(2026, 10, 25, 0, 50, tzinfo=timezone.utc).astimezone(STHLM),
    from_stop=False, served=5.0,
)
_kt_au_now = datetime(2026, 10, 25, 1, 5, tzinfo=timezone.utc).astimezone(STHLM)
_kt_au_stamp = _kt_app.source_stamp(
    datetime(2026, 10, 25, 1, 30, tzinfo=timezone.utc).astimezone(STHLM), 60.0, True
)
# supply at 02:30+02 (00:30Z), tank at 02:15+01 (01:15Z): true later is tank (01:15Z), 25 min after 00:50Z.
_kt_fold_now = datetime(2026, 10, 25, 1, 30, tzinfo=timezone.utc).astimezone(STHLM)
_kt_fold_min = _kt_app.passed_minutes(_kt_au_ep, _kt_fold_now, (50.0, 60.0, True), (45.0, 15.0, True))
R.check(
    "dhw_approach: passed_minutes and source_stamp use true elapsed time across DST",
    _kt_app.passed_minutes(_kt_sp_ep, _kt_sp_now, (50.0, None, False), (45.0, None, False)) == 15.0
    and _kt_app.passed_minutes(_kt_au_ep, _kt_au_now, (50.0, None, False), (45.0, None, False)) == 15.0
    and _kt_au_stamp is not None
    and _kt_drift.utc_elapsed_seconds(_kt_fold_now, _kt_au_stamp) == 3600.0
    and _kt_fold_min == 25.0,
    f"sp={_kt_app.passed_minutes(_kt_sp_ep, _kt_sp_now, (50.0, None, False), (45.0, None, False))} "
    f"au={_kt_app.passed_minutes(_kt_au_ep, _kt_au_now, (50.0, None, False), (45.0, None, False))} "
    f"stamp={_kt_au_stamp} fold={_kt_fold_min}",
)

# 2. pump_arbiter._leased across spring gap (70 min <= 90) and autumn fold (100 min > 90).
_kt_lease_inp = SimpleNamespace(
    state=SimpleNamespace(outdoor_temperature=5.0),
    plan=None, mode="auto", action={},
)
_kt_l_sp = _kt_arb.ArbiterState(dhw_since=datetime(2026, 3, 29, 0, 30, tzinfo=timezone.utc).astimezone(STHLM))
_kt_l_sp_now = datetime(2026, 3, 29, 1, 40, tzinfo=timezone.utc).astimezone(STHLM)
_kt_l_au = _kt_arb.ArbiterState(dhw_since=datetime(2026, 10, 25, 0, 30, tzinfo=timezone.utc).astimezone(STHLM))
_kt_l_au_now = datetime(2026, 10, 25, 2, 10, tzinfo=timezone.utc).astimezone(STHLM)
with _kt_mock.patch.object(_kt_arb, "_below_plan", return_value=True):
    _kt_l_sp_got = _kt_arb._leased(_kt_lease_inp, _kt_l_sp, "dhw", _kt_l_sp_now)
    _kt_l_au_got = _kt_arb._leased(_kt_lease_inp, _kt_l_au, "dhw", _kt_l_au_now)
R.check(
    "pump_arbiter._leased: 90 min lease measures true elapsed minutes across DST",
    _kt_l_sp_got == "dhw" and _kt_l_au_got is None,
    f"sp={_kt_l_sp_got} au={_kt_l_au_got}",
)

# 3. price_tiles.take across spring DST: (STEADY_REFRESH_HOURS - 0.5) true hours stays throttled.
_kt_rot = _kt_tiles.Rotation(
    cursor=0,
    steady_taken=datetime(2026, 3, 29, 0, 0, tzinfo=timezone.utc).astimezone(STHLM),
)
_kt_t_in = _kt_drift.utc_shift(_kt_rot.steady_taken, timedelta(hours=_kt_tiles.STEADY_REFRESH_HOURS - 0.5))
_kt_t_got = _kt_tiles.take(_kt_rot, [("cap", {"power_cap_kw": 3.0})], _kt_t_in)
R.check(
    "price_tiles.take: steady tile clock uses true elapsed time across spring DST",
    _kt_t_got is None,
    f"got={_kt_t_got}",
)

# 4. draw_range._segment_row across spring DST: 2 true min after open is not settled.
_kt_dr_t0 = datetime(2026, 3, 29, 0, 59, tzinfo=timezone.utc).astimezone(STHLM)
_kt_dr_passes = [
    _kt_draw.PassRecord(
        at=_kt_drift.utc_shift(_kt_dr_t0, timedelta(minutes=i)),
        drawn_kw=1.5, outdoor_c=5.0, inlet_c=35.0, defrost=False,
        written_c=40.0, gate_c=None, ceiling_c=50.0, floor_c=25.0,
        level_kw=1.0, band_low_kw=0.5, band_high_kw=2.0, heat_ceiling_c=50.0,
        origin="live", duty="space", mode="heating",
    )
    for i in range(4)
]
_kt_dr_row = _kt_draw._segment_row(_kt_dr_passes)
R.check(
    "draw_range._segment_row: settle gate counts true elapsed minutes across spring DST",
    _kt_dr_row is None,
    f"row={_kt_dr_row}",
)

# 5. plan_slots end timestamp across autumn fold.
_kt_ps_last = datetime(2026, 10, 25, 0, 45, tzinfo=timezone.utc).astimezone(STHLM)
_kt_ps_out = _kt_slots.plan_slots([_kt_ps_last], [2.0], [1.0], 0.25)
_kt_ps_end = datetime.fromisoformat(_kt_ps_out[0]["end"])
R.check(
    "plan_slots: final slot end advances in UTC across the autumn fold",
    _kt_drift.utc_elapsed_seconds(_kt_ps_end, _kt_ps_last) == 900.0,
    f"last={_kt_ps_last.isoformat()} end={_kt_ps_end.isoformat()}",
)

# 6. wood_fuel.simulate_wood_slots uses utc_step_starts across DST.
_kt_wf_anchor = datetime(2026, 10, 25, 0, 0, tzinfo=timezone.utc).astimezone(STHLM)
_kt_wf_slot_start = _kt_drift.utc_shift(_kt_wf_anchor, timedelta(hours=2))
_kt_wf_slot_end = _kt_drift.utc_shift(_kt_wf_anchor, timedelta(hours=3))
_kt_wf_cfg = {"wood_type": "birch", "wood_packing": "packed", "wood_price_sek_m3": 1000.0, "wood_furnace_efficiency": 75.0}
_kt_wf_err, _kt_wf_kw, _ = _wood_fuel.simulate_wood_slots(
    {"wood_slots": [{"liters": 40.0, "start": _kt_wf_slot_start.isoformat(), "end": _kt_wf_slot_end.isoformat()}],
     **_kt_wf_cfg},
    {}, 20, 0.25, _kt_wf_anchor,
)
_kt_wf_expected_on = [8, 9, 10, 11]
# Autumn fold hour anchored at 00:00+02:00 (22:00Z): 02:15+01:00..02:45+01:00 = 01:15Z..01:45Z -> steps [13, 14].
_kt_wf_fold_anchor = datetime(2026, 10, 25, 0, 0, tzinfo=STHLM)
_kt_wf_fold_err, _kt_wf_fold_kw, _ = _wood_fuel.simulate_wood_slots(
    {"wood_slots": [{"liters": 40.0, "start": "2026-10-25T02:15:00+01:00", "end": "2026-10-25T02:45:00+01:00"}],
     **_kt_wf_cfg},
    {}, 16, 0.25, _kt_wf_fold_anchor,
)
_kt_wf_fold_on = [i for i, v in enumerate(_kt_wf_fold_kw or []) if v > 0.0]
# Cross-fold ZoneInfo slot: 02:45+02:00 (fold=0) .. 02:15+01:00 (fold=1) = 30 true min -> steps [11, 12] from 22:00Z.
_kt_wf_x_start = datetime(2026, 10, 25, 2, 45, tzinfo=STHLM, fold=0)
_kt_wf_x_end = datetime(2026, 10, 25, 2, 15, tzinfo=STHLM, fold=1)
_kt_wf_x_err, _kt_wf_x_kw, _ = _wood_fuel.simulate_wood_slots(
    {"wood_slots": [{"liters": 40.0, "start": _kt_wf_x_start, "end": _kt_wf_x_end}], **_kt_wf_cfg},
    {}, 16, 0.25, _kt_wf_fold_anchor,
)
_kt_wf_x_on = [i for i, v in enumerate(_kt_wf_x_kw or []) if v > 0.0]
# Spring gap: 00:00+01:00 anchor (23:00Z); 01:45+01:00..03:15+02:00 = 30 true min -> steps [7, 8].
_kt_wf_sp_anchor = datetime(2026, 3, 29, 0, 0, tzinfo=STHLM)
_kt_wf_sp_err, _kt_wf_sp_kw, _ = _wood_fuel.simulate_wood_slots(
    {"wood_slots": [{"liters": 40.0, "start": "2026-03-29T01:45:00+01:00", "end": "2026-03-29T03:15:00+02:00"}],
     **_kt_wf_cfg},
    {}, 12, 0.25, _kt_wf_sp_anchor,
)
_kt_wf_sp_on = [i for i, v in enumerate(_kt_wf_sp_kw or []) if v > 0.0]
R.check(
    "wood_fuel.simulate_wood_slots: steps across autumn fold and spring gap match UTC step grid",
    _kt_wf_err is None and _kt_wf_kw is not None
    and [i for i, v in enumerate(_kt_wf_kw) if v > 0.0] == _kt_wf_expected_on
    and _kt_wf_fold_err is None and _kt_wf_fold_on == [13, 14]
    and _kt_wf_x_err is None and _kt_wf_x_on == [11, 12]
    and _kt_wf_sp_err is None and _kt_wf_sp_on == [7, 8],
    f"err={_kt_wf_err} post={ [i for i, v in enumerate(_kt_wf_kw or []) if v > 0.0] } "
    f"fold=({_kt_wf_fold_err}, {_kt_wf_fold_on}) x=({_kt_wf_x_err}, {_kt_wf_x_on}) "
    f"sp=({_kt_wf_sp_err}, {_kt_wf_sp_on})",
)
# Also anchor at 00:00Z (02:00+02:00) so the fold hour is steps [4, 5, 6, 7] and slot lands on [5, 6].
_kt_wf_z_anchor = datetime(2026, 10, 25, 0, 0, tzinfo=timezone.utc).astimezone(STHLM)
_kt_wf_z_err, _kt_wf_z_kw, _ = _wood_fuel.simulate_wood_slots(
    {"wood_slots": [{"liters": 40.0, "start": "2026-10-25T02:15:00+01:00", "end": "2026-10-25T02:45:00+01:00"}],
     **_kt_wf_cfg},
    {}, 12, 0.25, _kt_wf_z_anchor,
)
_kt_wf_z_on = [i for i, v in enumerate(_kt_wf_z_kw or []) if v > 0.0]
R.check(
    "wood_fuel.wood_slots_to_kw: autumn fold hour [4, 5, 6, 7] activates steps [5, 6] only",
    _kt_wf_z_err is None and _kt_wf_z_on == [5, 6] and _kt_wf_z_kw[3] == 0.0,
    f"err={_kt_wf_z_err} on={_kt_wf_z_on} kw={_kt_wf_z_kw}",
)

# 6b. wood_fuel.detected_wood_slots, cheaper_windows, and _scan_wood_night across DST.
_kt_au_grid1 = _kt_drift.utc_step_starts(
    datetime(2026, 10, 25, 0, 45, tzinfo=timezone.utc).astimezone(STHLM), 4, timedelta(minutes=15),
)
_kt_au_grid2 = _kt_drift.utc_step_starts(
    datetime(2026, 10, 25, 0, 30, tzinfo=timezone.utc).astimezone(STHLM), 4, timedelta(minutes=15),
)
_kt_sp_grid = _kt_drift.utc_step_starts(
    datetime(2026, 3, 29, 0, 45, tzinfo=timezone.utc).astimezone(STHLM), 4, timedelta(minutes=15),
)
_kt_det1 = _wood_fuel.detected_wood_slots(_kt_au_grid1, [0, 2, 2, 2])
_kt_det2 = _wood_fuel.detected_wood_slots(_kt_au_grid2[:2], [2, 2])
_kt_det3 = _wood_fuel.detected_wood_slots(_kt_sp_grid, [2, 2, 2, 2])
R.check(
    "wood_fuel.detected_wood_slots: true UTC step width across autumn fold and spring gap",
    _kt_det1 == [{"start": "2026-10-25T02:00:00+01:00", "end": "2026-10-25T02:45:00+01:00", "source": "detected"}]
    and _kt_det2 == [{"start": "2026-10-25T02:30:00+02:00", "end": "2026-10-25T02:00:00+01:00", "source": "detected"}]
    and _kt_det3 == [{"start": "2026-03-29T01:45:00+01:00", "end": "2026-03-29T03:45:00+02:00", "source": "detected"}],
    f"det1={_kt_det1} det2={_kt_det2} det3={_kt_det3}",
)
_kt_cw1 = _wood_fuel.cheaper_windows(_kt_au_grid1, [True] * 4, STHLM)
_kt_cw2 = _wood_fuel.cheaper_windows(_kt_au_grid2, [True] * 4, STHLM)
_kt_cw3 = _wood_fuel.cheaper_windows(_kt_sp_grid, [True] * 4, STHLM)
R.check(
    "wood_fuel.cheaper_windows: contiguous runs stay merged with true UTC endpoints across DST",
    [(s.isoformat(), e.isoformat()) for s, e in _kt_cw1]
    == [("2026-10-25T02:45:00+02:00", "2026-10-25T02:45:00+01:00")]
    and [(s.isoformat(), e.isoformat()) for s, e in _kt_cw2]
    == [("2026-10-25T02:30:00+02:00", "2026-10-25T02:30:00+01:00")]
    and [(s.isoformat(), e.isoformat()) for s, e in _kt_cw3]
    == [("2026-03-29T01:45:00+01:00", "2026-03-29T03:45:00+02:00")],
    f"cw1={[(s.isoformat(), e.isoformat()) for s, e in _kt_cw1]} "
    f"cw2={[(s.isoformat(), e.isoformat()) for s, e in _kt_cw2]} "
    f"cw3={[(s.isoformat(), e.isoformat()) for s, e in _kt_cw3]}",
)
_kt_sn_now = datetime(2026, 10, 25, 2, 5, tzinfo=STHLM, fold=1)
_kt_sn_ts = [
    datetime(2026, 10, 25, 2, 45, tzinfo=STHLM, fold=0),
    datetime(2026, 10, 25, 2, 15, tzinfo=STHLM, fold=1),
]
_kt_sn_best, _ = _wood_fuel._scan_wood_night(_kt_sn_now, [10.0, 5.0], _kt_sn_ts, [2.0, 2.0], 1.0, 2)
R.check(
    "wood_fuel._scan_wood_night: autumn fold compares instants, skipping past fold=0 step",
    _kt_sn_best == 1,
    f"best={_kt_sn_best}",
)

# 6c. plan_step.covering_index compares and extends in UTC across DST (and keeps numeric inputs).
from heatpump_optimizer import debugger as _kt_dbg, plan_step as _kt_ps  # noqa: E402
_kt_ci_au = [
    datetime(2026, 10, 25, 2, 45, tzinfo=STHLM, fold=0),
    datetime(2026, 10, 25, 2, 0, tzinfo=STHLM, fold=1),
]
_kt_ci_sp = [
    datetime(2026, 3, 29, 1, 45, tzinfo=STHLM),
    datetime(2026, 3, 29, 3, 0, tzinfo=STHLM),
]
R.check(
    "plan_step.covering_index: UTC bisect and span across autumn fold and spring gap",
    _kt_ps.covering_index(_kt_ci_au, datetime(2026, 10, 25, 2, 5, tzinfo=STHLM, fold=1), timedelta(minutes=15)) == 1
    and _kt_ps.covering_index(_kt_ci_au, datetime(2026, 10, 25, 2, 20, tzinfo=STHLM, fold=1), timedelta(minutes=15)) is None
    and _kt_ps.covering_index(_kt_ci_au, datetime(2026, 10, 25, 2, 50, tzinfo=STHLM, fold=0), timedelta(minutes=15)) == 0
    and _kt_ps.covering_index(_kt_ci_sp, datetime(2026, 3, 29, 3, 10, tzinfo=STHLM), timedelta(minutes=15)) == 1
    and _kt_ps.covering_index(_kt_ci_sp, datetime(2026, 3, 29, 3, 30, tzinfo=STHLM), timedelta(minutes=15)) is None
    and _kt_ps.covering_index([0.0, 900.0], 1799.0, 3600.0) == 1
    and _kt_ps.covering_index([0.0, 900.0], 1800.0, 3600.0) is None
    and _kt_ps.covering_index([0.0, 900.0, 1800.0], 2699.0, 3600.0) == 2
    and _kt_ps.covering_index([0.0, 900.0, 1800.0], 2700.0, 3600.0) is None
    and _kt_ps.covering_index(_kt_ci_au[1:], datetime(2026, 10, 25, 2, 14, tzinfo=STHLM, fold=1), timedelta(minutes=15)) == 0
    and _kt_ps.covering_index(_kt_ci_au[1:], datetime(2026, 10, 25, 2, 15, tzinfo=STHLM, fold=1), timedelta(minutes=15)) is None,
    f"au_in={_kt_ps.covering_index(_kt_ci_au, datetime(2026, 10, 25, 2, 5, tzinfo=STHLM, fold=1), timedelta(minutes=15))} "
    f"sp_out={_kt_ps.covering_index(_kt_ci_sp, datetime(2026, 3, 29, 3, 30, tzinfo=STHLM), timedelta(minutes=15))}",
)

# 6c2. One lookup converts the entries its search touches, not the whole series: the coordinator
# asks once per plan step, and a conversion per row per step tripped cycle_lane's loop_calls (#4808).
_kt_ci_day = _kt_drift.utc_step_starts(datetime(2026, 1, 15, tzinfo=STHLM), 1024, timedelta(minutes=15))
with _kt_mock.patch.object(_kt_ps, "utc_instant", side_effect=_kt_drift.utc_instant) as _kt_ci_conv:
    _kt_ci_mid = _kt_ps.covering_index(_kt_ci_day, _kt_ci_day[700], timedelta(hours=1))
R.check(
    "plan_step.covering_index: a lookup in 1024 datetimes converts at most a bisection's worth",
    _kt_ci_mid == 700 and 1 < _kt_ci_conv.call_count <= 12,
    f"index={_kt_ci_mid} conversions={_kt_ci_conv.call_count}",
)

# 6c3. coordinator._current_humidity picks the nearest row by instant inside the autumn fold.
_kt_hum = SimpleNamespace(_weather_forecast=[
    {"datetime": datetime(2026, 10, 25, 2, 0, tzinfo=STHLM, fold=0), "humidity": 40.0},
    {"datetime": datetime(2026, 10, 25, 2, 0, tzinfo=STHLM, fold=1), "humidity": 80.0},
])
dt_util.freeze(datetime(2026, 10, 25, 2, 10, tzinfo=STHLM, fold=1))
try:
    _kt_hum_now = HeatPumpOptimizerCoordinator._current_humidity(_kt_hum)
finally:
    dt_util.freeze(None)
R.check(
    "coordinator._current_humidity: the nearest row is nearest in UTC across the autumn fold",
    _kt_hum_now == 80.0,
    f"humidity={_kt_hum_now}",
)

# 6d. debugger.replay_window, fit_download, and trace gap math across DST.
_kt_rw_sp_s = datetime(2026, 3, 28, 12, 0, tzinfo=STHLM)
_kt_rw_sp_start, _kt_rw_sp_end = _kt_dbg.replay_window(_kt_rw_sp_s, datetime(2026, 4, 10, 12, 0, tzinfo=timezone.utc))
_kt_rw_au_s = datetime(2026, 10, 24, 12, 0, tzinfo=STHLM)
_kt_rw_au_start, _kt_rw_au_end = _kt_dbg.replay_window(_kt_rw_au_s, datetime(2026, 11, 5, 12, 0, tzinfo=timezone.utc))
_kt_rw_fold_start, _kt_rw_fold_end = _kt_dbg.replay_window(
    datetime(2026, 10, 25, 2, 45, tzinfo=STHLM, fold=0),
    datetime(2026, 10, 25, 2, 5, tzinfo=STHLM, fold=1),
)
_kt_fd_bundle = {"manifest": {"dropped": []}, "payload_snapshots": [], "trace": []}
_kt_fd_sp_seen = []
_kt_fd_sp_end = datetime(2026, 3, 29, 4, 0, tzinfo=STHLM)
_kt_fd_sp_start = _kt_drift.utc_shift(_kt_fd_sp_end, -timedelta(hours=26))
_kt_dbg.fit_download(
    _kt_fd_bundle,
    lambda since: (_kt_fd_sp_seen.append(_kt_drift.utc_elapsed_seconds(_kt_fd_sp_end, since) / 3600.0) or {"window": {"start": since.isoformat(), "end": _kt_fd_sp_end.isoformat()}}),
    _kt_fd_sp_end, _kt_fd_sp_start, limit=10_000_000,
)
_kt_fd_au_seen = []
_kt_fd_au_end = datetime(2026, 10, 25, 4, 0, tzinfo=STHLM)
_kt_fd_au_start = _kt_drift.utc_shift(_kt_fd_au_end, -timedelta(hours=26))
_kt_dbg.fit_download(
    _kt_fd_bundle,
    lambda since: (_kt_fd_au_seen.append(_kt_drift.utc_elapsed_seconds(_kt_fd_au_end, since) / 3600.0) or {"window": {"start": since.isoformat(), "end": _kt_fd_au_end.isoformat()}}),
    _kt_fd_au_end, _kt_fd_au_start, limit=10_000_000,
)
_kt_tr_au = _kt_dbg.trace_open(datetime(2026, 10, 25, 2, 45, tzinfo=STHLM, fold=0))
_kt_dbg.trace_add(_kt_tr_au, datetime(2026, 10, 25, 2, 45, tzinfo=STHLM, fold=0), {"a": "1"})
_kt_dbg.trace_add(_kt_tr_au, datetime(2026, 10, 25, 2, 0, tzinfo=STHLM, fold=1), {"a": "2"})
_kt_tr_sp = _kt_dbg.trace_open(datetime(2026, 3, 29, 1, 55, tzinfo=STHLM))
_kt_dbg.trace_add(_kt_tr_sp, datetime(2026, 3, 29, 1, 55, tzinfo=STHLM), {"a": "1"})
_kt_dbg.trace_add(_kt_tr_sp, datetime(2026, 3, 29, 3, 5, tzinfo=STHLM), {"a": "2"})
_kt_tr_au_sum = _kt_dbg.trace_summary([_kt_dbg.trace_encode(_kt_tr_au)])
_kt_tr_sp_sum = _kt_dbg.trace_summary([_kt_dbg.trace_encode(_kt_tr_sp)])
R.check(
    "debugger: replay_window, fit_download, and trace gap math use true UTC instants across DST",
    _kt_drift.utc_elapsed_seconds(_kt_rw_sp_end, _kt_rw_sp_start) / 3600.0 == 168.0
    and _kt_drift.utc_elapsed_seconds(_kt_rw_au_end, _kt_rw_au_start) / 3600.0 == 168.0
    and _kt_drift.utc_elapsed_seconds(_kt_rw_fold_end, _kt_rw_fold_start) / 60.0 == 20.0
    and _kt_fd_sp_seen == [26.0, 24.0, 6.0]
    and _kt_fd_au_seen == [26.0, 24.0, 6.0]
    and _kt_tr_au["gap"] == ["0", "14"] and _kt_tr_au_sum["missing_minutes"] == 14
    and _kt_tr_sp["gap"] == ["0", "9"] and _kt_tr_sp_sum["missing_minutes"] == 9,
    f"rw_sp={_kt_drift.utc_elapsed_seconds(_kt_rw_sp_end, _kt_rw_sp_start) / 3600.0} "
    f"rw_au={_kt_drift.utc_elapsed_seconds(_kt_rw_au_end, _kt_rw_au_start) / 3600.0} "
    f"rw_fold={_kt_drift.utc_elapsed_seconds(_kt_rw_fold_end, _kt_rw_fold_start) / 60.0} "
    f"fd_sp={_kt_fd_sp_seen} fd_au={_kt_fd_au_seen} "
    f"tr_au={(_kt_tr_au['gap'], _kt_tr_au_sum['missing_minutes'])} "
    f"tr_sp={(_kt_tr_sp['gap'], _kt_tr_sp_sum['missing_minutes'])}",
)

# 7. coordinator._fabricated_forecast steps in UTC across spring DST.
_kt_ff_start = datetime(2026, 3, 29, 0, 0, tzinfo=timezone.utc).astimezone(STHLM)
with _kt_mock.patch.object(dt_util, "now", return_value=_kt_ff_start):
    _kt_ff_rows = _kt_fab(FakeState("sunny", attributes={"temperature": 5.0, "wind_speed": 2.0}))
_kt_ff_times = [datetime.fromisoformat(r["datetime"]) for r in _kt_ff_rows]
R.check(
    "coordinator._fabricated_forecast: hourly rows walk in UTC across spring DST",
    _kt_ff_times == _kt_drift.utc_step_starts(_kt_ff_start, 48, timedelta(hours=1)),
    f"row2={_kt_ff_times[2].isoformat()}",
)

# 8. OverflowError bounds in drift, callers, and pump_arbiter._observed (#4497, #4703, #4712).
_kt_edge_lo = "0001-01-01T00:00:00+05:00"
_kt_edge_hi = "9999-12-31T23:00:00-05:00"
_kt_mp_now = datetime(2026, 1, 15, 12, 0, tzinfo=STHLM)


def _kt_try(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception as exc:  # noqa: BLE001
        return exc


_kt_mp_edge_exc = _kt_try(
    _kt_mp.build_override,
    dhw_slots=None, space_slots=None,
    expires_at=datetime.fromisoformat(_kt_edge_hi), now=_kt_mp_now,
)
_kt_mp_from_edge = _kt_try(_kt_mp.ManualOverride.from_dict, {"expires_at": _kt_edge_lo})
_kt_om_rows = _kt_try(
    _kt_om._parse_block,
    {"time": [_kt_edge_lo, "2026-06-15T10:00:00Z", "2026-06-15T11:00:00Z"],
     "global_tilted_irradiance": [100.0, 200.0, 300.0]},
    "global_tilted_irradiance", 1500.0,
)
_kt_night_inp = SimpleNamespace(
    config={},
    hass=FakeHass({"number.night_start": FakeState("inf")}),
)
_kt_acc_padded = _kt_acc._stored_promise({
    "start": " 2026-03-15T00:05:00+00:00 ", "step_minutes": 15, "room": [20.0, 20.1], "cost": [0.0, 1.0],
})
_kt_acc_edge = _kt_try(_kt_acc._stored_promise, {
    "start": _kt_edge_lo, "step_minutes": 15, "room": [20.0, 20.1], "cost": [0.0, 1.0],
})
_kt_cmp_ok = (
    _kt_try(_kt_drift.stored_instant, _kt_edge_lo) is None
    and _kt_try(_kt_drift.stored_instant, _kt_edge_hi) is None
    and _kt_try(_kt_drift.stored_instant, "0001-01-01T00:00:00", STHLM) is None
    and _kt_drift.stored_instant("0001-01-01T00:00:00+00:00") is not None
    and _kt_drift.stored_instant("9999-12-31T23:59:59.999999+00:00") is not None
    and _kt_drift.stored_instant("0001-01-01T00:00:00", None) is not None
    and _kt_try(_kt_drift.comparable_ts, _kt_edge_lo, _kt_mp_now) is None
    and _kt_try(_kt_drift.comparable_ts, "0001-01-01T00:00:00", _kt_mp_now, naive_zone=STHLM) is None
    and _kt_try(_kt_drift.comparable_ts, "2026-01-01T06:00:00",
                datetime(2026, 1, 1, 12, 0, tzinfo=STHLM), naive_zone=STHLM)
    == datetime(2026, 1, 1, 6, 0, tzinfo=STHLM)
    and _kt_drift.comparable_ts("2026-01-01T06:00:00", datetime(2026, 1, 1, 12, 0, tzinfo=STHLM))
    == datetime(2026, 1, 1, 6, 0, tzinfo=timezone.utc)
)
R.check(
    "drift.stored_instant and comparable_ts bound overflow edge instants and preserve naive_zone",
    _kt_cmp_ok,
    "stored_instant / comparable_ts edge check failed",
)
_kt_s_iso_edge = _kt_try(_kt_stored_iso, _kt_edge_lo, _kt_mp_now)
_kt_s_iso_pad = _kt_stored_iso(" 2026-01-01T06:00:00+00:00 ", None)
_kt_out_edge = _kt_try(_kt_outage, _kt_edge_lo, _kt_mp_now, False)
_kt_slab_edge = _kt_try(
    _kt_slab.kept, {"slab_c": 25.0, "at": _kt_edge_lo}, "slab_c", None, False, _kt_mp_now,
    SimpleNamespace(room_temperature=21.0, lower_floor_temperature=19.0),
    None,
)
_kt_wf_edge = _kt_try(_wood_fuel._as_dt, _kt_edge_lo, [_kt_mp_now])
with _kt_mock.patch.object(_kt_slotmod, "slot_entity", return_value="number.night_start"):
    _kt_night_got = _kt_try(_kt_arb._observed, _kt_night_inp, "night_start_hour")
R.check(
    "external instant and number parsers reject unrepresentable edge values without OverflowError",
    _kt_s_iso_edge is None
    and _kt_s_iso_pad == datetime(2026, 1, 1, 6, 0, tzinfo=timezone.utc)
    and _kt_out_edge is None
    and _kt_slab_edge is None
    and isinstance(_kt_mp_edge_exc, _kt_mp.ManualPlanError)
    and _kt_mp_edge_exc.reason == "invalid_expires_at"
    and isinstance(_kt_mp_from_edge, _kt_mp.ManualPlanError)
    and _kt_wf_edge is None
    and not isinstance(_kt_om_rows, Exception) and len(_kt_om_rows.times) == 2
    and _kt_night_got is None
    and _kt_acc_padded is not None and _kt_acc_edge is None,
    f"iso={_kt_s_iso_edge!r} pad={_kt_s_iso_pad!r} outage={_kt_out_edge!r} slab={_kt_slab_edge!r} "
    f"mp_edge={_kt_mp_edge_exc!r} mp_from={_kt_mp_from_edge!r} wf={_kt_wf_edge!r} "
    f"om={_kt_om_rows!r} night={_kt_night_got!r} padded={_kt_acc_padded is not None} acc={_kt_acc_edge!r}",
)

# 9. Remaining P7 elapsed/shift sites across spring DST gap.
_kt_p7_t0 = datetime(2026, 3, 29, 0, 50, tzinfo=timezone.utc).astimezone(STHLM)
_kt_p7_t20 = _kt_drift.utc_shift(_kt_p7_t0, timedelta(minutes=20))
_kt_snaps_mod = __import__("heatpump_optimizer.snapshots", fromlist=["SnapshotRing", "SNAPSHOT_INTERVAL_DAYS"])
_kt_snaps = _kt_snaps_mod.SnapshotRing(snapshots=[{"taken_at": _kt_p7_t0.isoformat()}])
_kt_snap_due_at = _kt_drift.utc_shift(_kt_p7_t0, timedelta(days=_kt_snaps_mod.SNAPSHOT_INTERVAL_DAYS, minutes=-30))
_kt_hc_age = _kt_hc._age_s({"written_at": _kt_p7_t0.isoformat()}, _kt_p7_t20)
_kt_not_mod = __import__("heatpump_optimizer.notifier", fromlist=["floor_return_silence", "FLOOR_RETURN_SILENT_MINUTES"])
_kt_not_at = _kt_drift.utc_shift(_kt_p7_t0, timedelta(minutes=_kt_not_mod.FLOOR_RETURN_SILENT_MINUTES - 30))
_, _kt_not_alert = _kt_not_mod.floor_return_silence(
    [{"input": "floor_return_temp_entity", "entity_id": "sensor.fr"}], _kt_p7_t0, _kt_not_at,
)
_kt_fh = __import__("heatpump_optimizer.fault_hold", fromlist=["holding", "_latch", "FAULT_HOLD_AFTER"])
_kt_fh_at = _kt_drift.utc_shift(_kt_p7_t0, _kt_fh.FAULT_HOLD_AFTER - timedelta(minutes=30))
class _KtEntry:
    entry_id = "kt_fh"


_kt_fh_entry = _KtEntry()
_kt_fh._latch(_kt_fh_entry).since = _kt_p7_t0
_kt_fh_state = _kt_fh.holding(
    _kt_fh_entry, FakeHass({"binary_sensor.f": FakeState("on")}),
    {"heat_pump_fault_entity": "binary_sensor.f", "fault_hold": True},
    off=False, now=_kt_fh_at,
)
_kt_dis_mod = __import__("heatpump_optimizer.disinfection", fromlist=["DHW_DISINFECTION_LOST_MINUTES"])
_kt_dis_at = _kt_drift.utc_shift(_kt_p7_t0, timedelta(minutes=_kt_dis_mod.DHW_DISINFECTION_LOST_MINUTES - 30))
_kt_dis_sw = DisinfectionSwitch({}, lambda *_a, **_k: None, lambda *_a: (None, "missing_entity"))
_kt_dis_sw.owned = ["switch.dis"]
_kt_dis_sw._unreadable_since = {"switch.dis": _kt_p7_t0}
_kt_dis_sw._readings = {"switch.dis": (None, "missing_entity")}
asyncio.run(_kt_dis_sw.release(_kt_dis_at))
_kt_pt_obj = _kt_tariff.PeakTracker()
_, _, _kt_pt_elapsed, _ = _kt_pt_obj.window_snapshot(
    _kt_p7_t20, _kt_tariff.CapacityTariff(window_minutes=60),
)
_kt_dhw_wd = __import__("heatpump_optimizer.dhw_schedule", fromlist=["weekdays_before_steps"]).weekdays_before_steps(
    {"Mo": [(6.0, 8.0)]}, None, [datetime(2026, 3, 29, 1, 0, tzinfo=timezone.utc).astimezone(STHLM)], 1.0,
)
_kt_sup_t = datetime(2026, 3, 29, 0, 58, tzinfo=timezone.utc).astimezone(STHLM)
_kt_sup_inp = SimpleNamespace(plan=None, config={})
with _kt_mock.patch.object(_kt_sup, "step_supply", return_value=False):
    _kt_sup_soon = _kt_sup._ends_soon(_kt_sup_inp, None, _kt_sup_t)
_kt_dr_long = _kt_draw.MapRows()
_kt_dr_at = _kt_drift.utc_shift(_kt_p7_t0, timedelta(minutes=_kt_draw.SEGMENT_MAX_MIN - 10))
for _kt_t in (_kt_p7_t0, _kt_dr_at):
    _kt_dr_long.take_pass(_kt_draw.PassRecord(
        at=_kt_t, drawn_kw=1.5, outdoor_c=5.0, inlet_c=35.0, defrost=False,
        written_c=40.0, gate_c=None, ceiling_c=50.0, floor_c=25.0,
        level_kw=1.0, band_low_kw=0.5, band_high_kw=2.0, heat_ceiling_c=50.0,
        origin="live", duty="space", mode="heating",
    ))
R.check(
    "remaining P7 elapsed/shift sites measure true time across spring DST",
    abs(_kt_hc_age - 1200.0) < 1e-6
    and _kt_not_alert is None
    and not _kt_fh_state
    and "switch.dis" in _kt_dis_sw.owned
    and abs(_kt_pt_elapsed - 10.0) < 1e-6
    and _kt_sup_soon is True
    and len(_kt_dr_long.open) == 2
    and _kt_dhw_wd is not None and int(_kt_dhw_wd[0]) == 6
    and _kt_snaps.due(_kt_snap_due_at) is False,
    f"hc={_kt_hc_age} not={_kt_not_alert} fh={_kt_fh_state} dis={_kt_dis_sw.owned} "
    f"pt={_kt_pt_elapsed} sup={_kt_sup_soon} dr={len(_kt_dr_long.open)} "
    f"wd={_kt_dhw_wd} snap={_kt_snaps.due(_kt_snap_due_at)}",
)

# 10. Null controls: non-DST interval and in-range stamps behave normally.
_kt_plain_ep = _kt_app.Episode(
    at=datetime(2026, 10, 18, 0, 50, tzinfo=timezone.utc).astimezone(STHLM),
    from_stop=False, served=5.0,
)
_kt_plain_now = datetime(2026, 10, 18, 1, 5, tzinfo=timezone.utc).astimezone(STHLM)
_kt_plain_naive = datetime(2026, 10, 18, 2, 0)
R.check(
    "null control: plain non-DST dhw_approach and in-range stored_instant agree",
    _kt_app.passed_minutes(_kt_plain_ep, _kt_plain_now, (50.0, None, False), (45.0, None, False)) == 15.0
    and _kt_drift.stored_instant("2026-10-18T02:00:00+02:00") == datetime(2026, 10, 18, 0, 0, tzinfo=timezone.utc)
    and _kt_drift.stored_instant(_kt_plain_naive, naive_zone=None) is _kt_plain_naive
    and [_kt_drift.stored_instant(t) for t in (" 2026-10-18T02:00:00+02:00\n", " ", "no time")]
    == [datetime(2026, 10, 18, 0, 0, tzinfo=timezone.utc), None, None]
    and _kt_drift.stored_instant(_kt_plain_naive, timezone.utc).tzinfo is timezone.utc
    and _kt_stored_iso("2026-01-02T03:04:05", None) == datetime(2026, 1, 2, 3, 4, 5)
    and _kt_stored_iso("2026-01-02T03:04:05", None).tzinfo is None
    and _kt_stored_iso("2026-01-02T03:04:05+00:00", None).tzinfo is timezone.utc,
    "plain control failed",
)


def _kt_state_age(start_utc):
    """state_age in minutes, 60 minutes after ``start_utc``, both ends in one ZoneInfo."""
    from heatpump_optimizer.inputs import state_age
    stamp, now = (v.astimezone(STHLM) for v in (start_utc, start_utc + timedelta(minutes=60)))
    return state_age(FakeState("1", last_updated=stamp), now).total_seconds() / 60.0


_kt_ages = [_kt_state_age(datetime(2026, *at, 30, tzinfo=timezone.utc)) for at in ((3, 29, 0), (10, 25, 0), (1, 10, 0))]
from heatpump_optimizer.inputs import state_age as _kt_age_of  # noqa: E402

_kt_naive = _kt_age_of(FakeState("1", last_updated=datetime(2026, 1, 10, 0, 30)), datetime(2026, 1, 10, 1, tzinfo=STHLM))
R.check(
    "a state's age is 60 real minutes over both 2026 clock changes (D1-s2-79); null: over a January hour, and a naive "
    "stamp has no age",
    _kt_ages == [60.0, 60.0, 60.0] and _kt_naive is None, f"{_kt_ages} {_kt_naive}",
)

sys.exit(R.close("DST / QUARTER-GRID CHECKS"))
