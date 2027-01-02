"""Behavioural tests for the manual plan override (pinning when the pump runs).

These drive three layers directly, because the whole point of the feature is a
set of interactions no outcome assertion elsewhere would catch:

* ``manual_plan`` — parsing, the omitted-vs-empty distinction, expiry, and the
  serialisation a restart depends on. Home Assistant-free, so exercised bare.
* ``optimizer`` — that pins actually move the solved schedule, and that the
  safety release fires exactly when forcing a channel off would breach a hard
  floor (comfort, tank minimum, legionella) and stays quiet when it would not.
* ``coordinator`` — the persistence round-trip, discarding an expired plan on
  restore, dropping one that expires mid-flight, and that a rejected apply
  leaves an override already in force untouched.

Deliberately plain scripts, matching the rest of the suite. Run directly:

    PYTHONPATH=tests/hastub python tests/manual_plan.py
"""
from __future__ import annotations

import asyncio
import math
import sys
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import numpy as np

from harness import (
    FakeEntry,
    FakeHass,
    FakeState,
    Results,
    ha_setup_entry,
)
from profiles import solve_inputs  # noqa: E402

# #924: the fixed first refresh fetches through the base class, and a token
# config has no HTTP under the stub. The entity feed is a real production
# source that works offline. Local rather than shared through harness.py:
# harness.py is a capture source, and a diff touching it makes every
# inherited claim list this branch's to rewrite -- the corner card_drift
# reports and the claims bot refuses to repair (#743/#747).
# The light first refresh CONSUMES ``_skip_solve_once`` at setup -- arm it
# after setup if a test wants it.
_OFFLINE_PRICES = {
    "price_source": "entity",
    "price_entity": "sensor.prices",
}


def _seed_prices(hass, entity_id="sensor.prices", hours=48, base=0.5):
    """A Nord-Pool-style sensor with ``hours`` fresh hourly rows."""
    from datetime import timedelta

    from homeassistant.util import dt as dt_util

    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    hass.states.set(
        entity_id,
        FakeState(
            str(base),
            attributes={
                "raw_today": [
                    {
                        "start": (now + timedelta(hours=h)).isoformat(),
                        "value": round(base + 0.1 * (h % 4), 3),
                    }
                    for h in range(hours)
                ]
            },
        ),
    )

from profiles import house, prices, weather

import heatpump_optimizer as integ
import solve_state  # noqa: E402,F401  (setters for the pipeline's read-only names)
import homeassistant.util.dt as dt_util
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers.storage import _reset_store_disk
from homeassistant.util import dt as _dt_stub

from heatpump_optimizer.const import (
    CAPACITY_FLOOR_FRACTION,
    CONF_COMPRESSOR_FREQ_ENTITY,
    CONF_COMPRESSOR_FREQ_MAX_HZ,
    CONF_COMPRESSOR_FREQ_SENSOR,
    CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY,
    CONF_POWER_ENTITY,
    CONF_QUIET_OFF_WINDOWS,
    CONF_QUIET_SILENT_WINDOWS,
    CONF_SILENT_MODE_FRACTION,
    DEFAULT_SILENT_MODE_FRACTION,
    MANUAL_PLAN_WINDOW_HOURS,
)
from heatpump_optimizer.coordinator import (
    HeatPumpOptimizerCoordinator,
    _record_manual_release,
)
from heatpump_optimizer.dhw_charges import forced_off_with, legionella_charge, place_legionella_step
from heatpump_optimizer import optimizer, quiet_windows as _qw
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.sensor import MonthlyPeakSensor, _quiet_windows_attributes
from heatpump_optimizer.services import (
    _canonical_quiet_spec,
    _canonical_quiet_updates,
    _refuse_quiet,
)
from heatpump_optimizer.manual_plan import (
    CHANNEL_DHW,
    CHANNEL_SPACE,
    PIN_ON,
    ManualOverride,
    ManualPlanError,
    build_override,
    parse_channel,
)
from heatpump_optimizer.optimizer import (
    HeatPumpOptimizer,
    OptimizationConfig,
)
from heatpump_optimizer.payload import REASON_LEGIONELLA, REASON_MANUAL
from heatpump_optimizer.thermal_model import (
    ThermalModel,
    ThermalParameters,
    ThermalState,
)

START = datetime(2026, 1, 15, 0, 0)
N = 96


def _slot(start_h: float, end_h: float, base: datetime = START) -> dict:
    return {
        "start": (base + timedelta(hours=start_h)).isoformat(),
        "end": (base + timedelta(hours=end_h)).isoformat(),
    }


def _build_optimizer(price_profile, weather_profile, dhw=True, **state_over):
    cfg = house()
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = dhw
    opt = OptimizationConfig(
        horizon_hours=24,
        time_step_minutes=15,
        target_temp=cfg["target_temperature"],
        min_temp=cfg["min_temperature"],
        max_temp=cfg["max_temperature"],
    )
    p = prices(price_profile, START)
    outdoor, wind, rain, solar = weather(weather_profile, START)
    base = dict(
        room_temperature=21.0,
        slab_temperature=22.0,
        outdoor_temperature=float(outdoor[0]),
        upper_floor_temperature=21.0,
        lower_floor_temperature=21.0,
        dhw_temperature=50.0,
        dhw_hours_since_legionella=20.0,
        buffer_tank_temperature=40.0,
    )
    base.update(state_over)
    state = ThermalState(**base)
    opt_obj = HeatPumpOptimizer(ThermalModel(params), opt)
    return opt_obj, state, p, outdoor, wind, rain, solar


def _solve(bundle, **kwargs):
    opt_obj, state, p, outdoor, wind, rain, solar = bundle
    return opt_obj.optimize(inputs=solve_inputs(
        initial_state=state, prices=p, outdoor_temps=outdoor, wind_speeds=wind,
        precipitation=rain, solar_radiation=solar, start_time=START, **kwargs
    ))


def _last_planned_dhw(plan):
    """The last planned DHW run, and how many runs the plan has.

    The step this names is the one nothing downstream can be counting on, so
    forcing it off is the case the safety release must NOT fire for. Named
    rather than searched: a helper that tries every run until one happens to
    need no release proves only that some step somewhere was dispensable —
    which is nearly always true and says nothing about which — and it costs a
    full solve per rejected candidate. Naming it means a plan where even the
    last run has become load-bearing fails the check loudly instead of
    quietly moving on to another step.

    Hard-coding an index instead is what this replaces: v5.1.5's `active[0]`
    stopped being dispensable once the charge limit, rather than the
    disinfection temperature, set how much slack a summer plan carries.
    """
    powers = np.asarray(plan.dhw_power_schedule)
    runs = [j for j, v in enumerate(powers) if v > 0.01]
    return (runs[-1] if runs else None), len(runs)


def _last_safe_dhw_off(bundle, plan):
    """Force the last planned DHW run off, and solve once."""
    k, _n = _last_planned_dhw(plan)
    if k is None:
        return None, None
    off = np.full(N, np.nan)
    off[k] = 0.0
    return k, _solve(bundle, dhw_pins=off)


def _mk_coordinator() -> HeatPumpOptimizerCoordinator:
    return HeatPumpOptimizerCoordinator(
        FakeHass(),
        FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"}),
    )


# ---------------------------------------------------------------------------


def test_parsing(R: Results) -> None:
    R.section("Slot parsing and validation")
    ref = START

    R.check(
        "omitted channel stays None (fully automatic)",
        parse_channel(None, ref) is None,
    )
    R.check(
        "explicit empty list stays [] (off for the whole period)",
        parse_channel([], ref) == [],
    )

    parsed = parse_channel([_slot(6, 8), _slot(2, 3)], ref)
    R.check(
        "slots are sorted by start time",
        parsed is not None and parsed[0][0] < parsed[1][0],
    )

    def rejects(name, raw, **kw):
        try:
            if "expires_at" in kw:
                build_override(
                    dhw_slots=None,
                    space_slots=raw,
                    expires_at=kw["expires_at"],
                    now=ref,
                )
            else:
                parse_channel(raw, ref)
        except ManualPlanError:
            R.check(name, True)
        else:
            R.check(name, False, "no ManualPlanError raised")

    rejects("rejects end == start", [_slot(3, 3)])
    rejects("rejects end < start", [_slot(4, 3)])
    rejects("rejects overlapping slots", [_slot(2, 5), _slot(4, 6)])
    rejects("rejects unparseable datetime", [{"start": "not-a-date", "end": "x"}])
    rejects("rejects a non-object slot", ["06:00-08:00"])
    rejects(
        "rejects expires_at in the past",
        None,
        expires_at=ref - timedelta(hours=1),
    )

    R.check("ManualPlanError is a ValueError", issubclass(ManualPlanError, ValueError))


def test_channel_semantics(R: Results) -> None:
    R.section("Channel pin semantics")
    now = START
    expires = START + timedelta(hours=6)
    step_starts = [START + timedelta(hours=i * 0.25) for i in range(N)]

    # Space omitted, DHW pinned to 02:00-03:00.
    ov = build_override(
        dhw_slots=[_slot(2, 3)],
        space_slots=None,
        expires_at=expires,
        now=now,
    )
    space_pins = ov.channel_pins(CHANNEL_SPACE, step_starts)
    dhw_pins = ov.channel_pins(CHANNEL_DHW, step_starts)
    R.check("omitted channel yields no pins", space_pins is None)
    R.check("supplied channel yields a pin array", dhw_pins is not None)
    on = [i for i, v in enumerate(dhw_pins) if v == 1.0]
    R.check("pins on inside the slot", on == [8, 9, 10, 11])
    R.check(
        "pins off outside the slot but before expiry",
        dhw_pins[0] == 0.0 and dhw_pins[7] == 0.0,
    )
    R.check(
        "free at and beyond expiry",
        all(v != v for v in dhw_pins[24:]),  # NaN past 6h
    )
    R.check("pinned_step_count counts the on steps", ov.pinned_step_count(CHANNEL_DHW, step_starts) == 4)

    # Empty list means off for the whole period, never free before expiry.
    off = build_override(
        dhw_slots=[], space_slots=None, expires_at=expires, now=now
    )
    off_pins = off.channel_pins(CHANNEL_DHW, step_starts)
    R.check(
        "empty list forces off up to expiry",
        all(off_pins[i] == 0.0 for i in range(24)),
    )
    R.check(
        "empty list still frees steps past expiry",
        all(v != v for v in off_pins[24:]),
    )

    # Overlap, not start-containment: the solve anchor snaps to the quarter
    # grid, so a service call's "from now" slot starts mid-step. Judging
    # only the step's start turned that command into a force-OFF of the
    # very step it landed in — a boost that switched the channel off.
    mid = build_override(
        dhw_slots=[_slot(7.5 / 60.0, 1.0 + 7.5 / 60.0)],
        space_slots=None,
        expires_at=expires,
        now=now,
    )
    mid_pins = mid.channel_pins(CHANNEL_DHW, step_starts)
    R.check(
        "a slot starting mid-step pins the step it lands in ON",
        mid_pins[0] == 1.0,
        f"step 0 pin = {mid_pins[0]}",
    )
    R.check(
        "and the partially covered trailing step stays ON too",
        [i for i, v in enumerate(mid_pins) if v == 1.0] == [0, 1, 2, 3, 4],
        f"on steps = {[i for i, v in enumerate(mid_pins) if v == 1.0]}",
    )
    # Grid-aligned slots — everything the card produces — are untouched:
    # overlap and containment agree exactly there (asserted above by the
    # 02:00-03:00 slot's [8, 9, 10, 11]).


def _raises_plan_error(call) -> str:
    """'ManualPlanError', 'none', or the other exception's type name."""
    try:
        call()
    except ManualPlanError:
        return "ManualPlanError"
    except Exception as err:  # noqa: BLE001 - named in the check's detail
        return type(err).__name__
    return "none"


def test_boundaries(R: Results) -> None:
    """Each edge the parser, expiry and window clamp decide on, from both sides."""
    R.section("Boundaries: slot shape, adjacency, expiry instant, window edge")
    ref = START
    two, three, four = (START + timedelta(hours=h) for h in (2, 3, 4))

    # Slots given as datetime objects (a coordinator restore, a test caller)
    # are taken as-is, not refused for not being ISO strings.
    try:
        objs = parse_channel([{"start": two, "end": three}], ref)
    except ManualPlanError as err:
        objs = f"refused: {err}"
    R.check("datetime slot bounds are accepted unchanged", objs == [(two, three)], f"got {objs!r}")

    # A non-sequence is refused, never iterated: an empty mapping or string
    # iterates to nothing and would read as "off for the whole period".
    for label, raw in (("an empty mapping", {}), ("an empty string", ""), ("a number", 5)):
        got = _raises_plan_error(lambda raw=raw: parse_channel(raw, ref))
        R.check(f"{label} as a channel is a ManualPlanError", got == "ManualPlanError", f"got {got}")

    # Back-to-back slots share an instant without overlapping.
    try:
        adjacent = parse_channel([_slot(3, 4), _slot(2, 3)], ref)
    except ManualPlanError as err:
        adjacent = f"refused: {err}"
    R.check(
        "back-to-back slots (one ends where the next starts) are accepted",
        adjacent == [(two, three), (three, four)],
        f"got {adjacent!r}",
    )

    # Expiry is inclusive: at the expiry instant the override no longer applies.
    ov = ManualOverride(space_slots=None, dhw_slots=[], expires_at=four)
    R.check("is_expired at the expiry instant", ov.is_expired(four) is True)
    R.check("not expired one second before it", ov.is_expired(four - timedelta(seconds=1)) is False)

    # A single step with no step_length falls back to a 15-minute step.
    try:
        one = ov.channel_pins(CHANNEL_DHW, [two])
    except Exception as err:  # noqa: BLE001 - the regression is a crash
        one = f"{type(err).__name__}: {err}"
    R.check("a one-step horizon gets one pin, forced off", one == [0.0], f"got {one!r}")

    # build_override refuses an expiry equal to now; one second later is kept.
    got = _raises_plan_error(
        lambda: build_override(dhw_slots=None, space_slots=None, expires_at=ref, now=ref)
    )
    R.check("expires_at == now is refused as not in the future", got == "ManualPlanError", f"got {got}")
    later = build_override(
        dhw_slots=None, space_slots=None, expires_at=ref + timedelta(seconds=1), now=ref
    )
    R.check("expires_at one second after now is kept", later.expires_at == ref + timedelta(seconds=1))

    # An expiry exactly on the window edge is kept as the caller wrote it (its
    # own offset, which to_dict persists); only one past the edge is clamped.
    utc_now = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
    plus1 = timezone(timedelta(hours=1))
    edge = (utc_now + timedelta(hours=MANUAL_PLAN_WINDOW_HOURS)).astimezone(plus1)
    on_edge = build_override(dhw_slots=None, space_slots=None, expires_at=edge, now=utc_now)
    R.check(
        "an expiry on the window edge keeps the caller's offset",
        on_edge.to_dict()["expires_at"] == edge.isoformat(),
        f"stored {on_edge.to_dict()['expires_at']} for {edge.isoformat()}",
    )
    past = build_override(
        dhw_slots=None, space_slots=None, expires_at=edge + timedelta(seconds=1), now=utc_now
    )
    R.check(
        "an expiry one second past the edge is clamped to the edge",
        past.expires_at == edge and past.expires_at.utcoffset() == timedelta(0),
        f"stored {past.expires_at.isoformat()}",
    )


def test_serialization(R: Results) -> None:
    R.section("Serialisation round-trip")
    now = START
    expires = START + timedelta(hours=8)
    ov = build_override(
        dhw_slots=[_slot(2, 3)],
        space_slots=[],
        expires_at=expires,
        now=now,
    )
    restored = ManualOverride.from_dict(ov.to_dict())
    R.check(
        "space channel empty-list survives the round-trip",
        restored.space_slots == [],
    )
    R.check(
        "dhw channel slots survive the round-trip",
        restored.dhw_slots is not None and len(restored.dhw_slots) == 1,
    )
    R.check("expiry survives the round-trip", restored.expires_at == expires)

    try:
        ManualOverride.from_dict({"space_slots": None})
    except ManualPlanError:
        R.check("from_dict rejects a missing expiry", True)
    else:
        R.check("from_dict rejects a missing expiry", False)


def test_pins_change_schedule(R: Results) -> None:
    R.section("Pins change the solved schedule")

    # Forcing space heating ON at an expensive morning step the optimizer would
    # otherwise skip must add a real run there and label it manual.
    winter = _build_optimizer("winter_typical", "winter_cold")
    base = _solve(winter)
    sp = np.full(N, np.nan)
    sp[36] = 1.0
    pinned = _solve(winter, space_pins=sp)
    R.check(
        "forcing space on adds a run the optimizer skipped",
        base.power_schedule[36] < 0.05 and pinned.power_schedule[36] > 0.5,
        f"base={base.power_schedule[36]:.3f} pinned={pinned.power_schedule[36]:.3f}",
    )
    R.check(
        "a manual-on step is labelled manual_plan",
        pinned.space_reasons[36] == REASON_MANUAL,
    )
    R.check("the override is flagged active", pinned.manual_pins_active)

    # Forcing hot water ON in a step the plan skipped adds DHW power there.
    # The step is picked from the plan, not hard-coded: a pin can only add a
    # run where the tank has room for one, and since v5.1.10 "room" is measured
    # against the user's charge limit rather than the disinfection
    # temperature, so an evening tank runs out of headroom sooner.
    _base_dhw = np.asarray(base.dhw_power_schedule)
    _base_tank = np.asarray(base.dhw_temp_trajectory)
    _ceiling = winter[0].model.params.dhw_max_temp
    _on_idx = next(
        i
        for i in range(N)
        if _base_dhw[i] < 0.05 and _base_tank[i] < _ceiling - 2.0
    )
    dp = np.full(N, np.nan)
    dp[_on_idx] = 1.0
    pinned_dhw = _solve(winter, dhw_pins=dp)
    R.check(
        "forcing hot water on adds a DHW run",
        base.dhw_power_schedule[_on_idx] < 0.05
        and pinned_dhw.dhw_power_schedule[_on_idx] > 0.3,
        f"step {_on_idx}: {base.dhw_power_schedule[_on_idx]:.3f} -> "
        f"{pinned_dhw.dhw_power_schedule[_on_idx]:.3f}",
    )
    R.check(
        "a manual DHW step is labelled manual_plan",
        pinned_dhw.dhw_reasons[_on_idx] == REASON_MANUAL,
    )

    # Forcing hot water OFF when it is safe (hot tank in summer) removes a run.
    summer = _build_optimizer(
        "summer_typical", "summer_warm", dhw_temperature=54.0
    )
    sbase = _solve(summer)
    k, pinned_off = _last_safe_dhw_off(summer, sbase)
    _, nruns = _last_planned_dhw(sbase)
    R.check(
        "the summer plan has several runs, so the last one is a real choice",
        nruns >= 2,
        f"{nruns} planned DHW runs",
    )
    R.check(
        "forcing hot water off removes a run when safe",
        k is not None
        and sbase.dhw_power_schedule[k] > 0.1
        and pinned_off.dhw_power_schedule[k] < 0.01,
        f"step {k}",
    )
    R.check(
        "a safe forced-off step is not released",
        k is not None and not pinned_off.manual_released_dhw,
        f"step {k} released {getattr(pinned_off, 'manual_released_dhw', None)}",
    )


def test_off_window_over_pins(R: Results) -> None:
    R.section("A quiet Off window outranks a force-on pin (#1910)")

    # The one place the Off mask is fitted to the horizon: a short mask is
    # padded False and, with nothing else forced off, is the whole result.
    try:
        fitted = forced_off_with(None, [True, False], 4)
    except TypeError as err:
        fitted = err
    R.check(
        "an Off mask shorter than the horizon is padded off-free to its length",
        isinstance(fitted, np.ndarray)
        and fitted.tolist() == [True, False, False, False],
        f"got {fitted!r}",
    )
    merged = forced_off_with(np.array([False, True, False, False]), [True], 4)
    R.check(
        "an Off mask is OR'd into the steps pins already forced off",
        isinstance(merged, np.ndarray)
        and merged.tolist() == [True, True, False, False],
        f"got {merged!r}",
    )

    # A force-on pin inside the window must not reopen it: the overlay runs
    # after the planners, so only the restated invariant keeps the steps
    # empty. The pinned step is one the pin alone does fill (the null
    # control), so the zeros are the window's.
    winter = _build_optimizer("winter_typical", "winter_cold")
    base = _solve(winter)
    _base_dhw = np.asarray(base.dhw_power_schedule)
    _base_tank = np.asarray(base.dhw_temp_trajectory)
    _ceiling = winter[0].model.params.dhw_max_temp
    _on_idx = next(
        i
        for i in range(2, N - 2)
        if _base_dhw[i] < 0.05 and _base_tank[i] < _ceiling - 2.0
    )
    dp = np.full(N, np.nan)
    dp[_on_idx] = 1.0
    off = np.zeros(N, dtype=bool)
    off[_on_idx - 2 : _on_idx + 2] = True
    free = _solve(winter, dhw_pins=dp.copy())
    held = _solve(winter, dhw_pins=dp.copy(), off_steps=off)
    in_window = np.asarray(held.dhw_power_schedule)[off]
    R.check(
        "a force-on hot-water pin inside an Off window plans nothing in its steps",
        free.dhw_power_schedule[_on_idx] > 0.3 and float(np.max(in_window)) == 0.0,
        f"step {_on_idx}: pin alone {free.dhw_power_schedule[_on_idx]:.3f}, "
        f"inside the window {float(np.max(in_window)):.3f}",
    )


def _legionella_steps(plan) -> list[int]:
    """Steps whose reason is the anti-legionella cycle itself."""
    return [i for i, reason in enumerate(plan.dhw_reasons) if reason == REASON_LEGIONELLA]


def _contiguous(steps: list[int]) -> bool:
    """The labelled run is one unbroken block of steps."""
    return bool(steps) and steps == list(range(steps[0], steps[-1] + 1))


def test_legionella_outside_off_window(R: Results) -> None:
    """An Off window must not delete an anti-legionella cycle placed in it (#1910).

    The cycle is due (200 h since the last one, interval 7 days) on a 50 °C
    tank whose disinfection target is 60 °C. With no window the plan puts the
    cycle at step 1. A window over that step used to zero the slot and leave
    the tank at the everyday ceiling; the cycle has to be bought on a step
    the window leaves free. A window that does not cover step 1 leaves the
    cycle there, and still buys no hot water inside itself.
    """
    R.section("An Off window plans the anti-legionella cycle outside itself (#1910)")
    winter = _build_optimizer(
        "winter_typical", "winter_cold", dhw_hours_since_legionella=200.0,
    )
    params = winter[0].model.params
    bare = _solve(winter)
    bare_steps = _legionella_steps(bare)
    bare_max = float(np.max(bare.dhw_temp_trajectory))
    R.check(
        "with no Off window the overdue cycle is at step 1 and the tank reaches 60 C",
        params.dhw_legionella_temp == 60.0
        and params.dhw_legionella_interval_days == 7.0
        and winter[1].dhw_temperature == 50.0
        and _contiguous(bare_steps)
        and bare_steps[-1] == 1
        and bare_max == 60.0,
        f"steps {bare_steps} max {bare_max} "
        f"target {params.dhw_legionella_temp} interval {params.dhw_legionella_interval_days}",
    )

    cover = np.zeros(N, dtype=bool)
    cover[0:3] = True
    covered = _solve(winter, off_steps=cover)
    covered_steps = _legionella_steps(covered)
    covered_max = float(np.max(covered.dhw_temp_trajectory))
    covered_in = float(np.max(np.asarray(covered.dhw_power_schedule)[cover]))
    R.check(
        "an Off window covering the placed step plans the cycle outside it",
        _contiguous(covered_steps)
        and all(not cover[i] for i in covered_steps)
        and covered_in == 0.0
        and covered_max == params.dhw_legionella_temp,
        f"steps {covered_steps} in-window DHW {covered_in} max {covered_max}",
    )

    elsewhere = np.zeros(N, dtype=bool)
    elsewhere[40:52] = True
    left = _solve(winter, off_steps=elsewhere)
    left_steps = _legionella_steps(left)
    left_max = float(np.max(left.dhw_temp_trajectory))
    left_in = float(np.max(np.asarray(left.dhw_power_schedule)[elsewhere]))
    R.check(
        "an Off window elsewhere leaves the cycle at step 1 and buys no hot water inside it",
        _contiguous(left_steps)
        and left_steps[-1] == 1
        and left_max == 60.0 and left_in == 0.0,
        f"steps {left_steps} in-window DHW {left_in} max {left_max}",
    )

    # The overdue cycle's window is one step, so the reach simulation is what
    # moves it. A deadline that still has hours left shops the cheapest step
    # in that span, and an elastic cycle shops the horizon: both can land on
    # an Off step the reach never needed. Step 10 is made strictly cheapest
    # so the placement is that step and not the tied night price.
    def cheap(hours: float):
        bundle = _build_optimizer(
            "winter_typical", "winter_cold", dhw_hours_since_legionella=hours,
        )
        opt, state, priced, outdoor, wind, rain, solar = bundle
        priced = np.array(priced, dtype=float)
        priced[10] = 0.01
        return (opt, state, priced, outdoor, wind, rain, solar)

    def outside(bundle, index: int, name: str) -> None:
        bare_at = _legionella_steps(_solve(bundle))
        mask = np.zeros(N, dtype=bool)
        mask[index] = True
        moved = _solve(bundle, off_steps=mask)
        moved_at = _legionella_steps(moved)
        moved_in = float(np.max(np.asarray(moved.dhw_power_schedule)[mask]))
        R.check(
            name,
            _contiguous(bare_at)
            and _contiguous(moved_at)
            and bare_at[-1] == index
            and moved_at[-1] == 1
            and moved_at != bare_at
            and not mask[moved_at].any()
            and moved_in == 0.0
            and float(np.max(moved.dhw_temp_trajectory)) == 60.0,
            f"bare {bare_at} moved {moved_at} in-window DHW {moved_in} "
            f"max {float(np.max(moved.dhw_temp_trajectory))}",
        )

    outside(
        cheap(158.0), 10,
        "an Off window on the deadline's cheap hour plans the cycle elsewhere",
    )
    elastic = cheap(140.0)
    elastic[0].model.params.dhw_elastic_legionella_enabled = True
    elastic[0].model.params.dhw_legionella_price_ceiling = float(
        np.max(elastic[2])
    )
    outside(
        elastic, 10,
        "an elastic cycle shops the hour outside an Off window",
    )


def test_legionella_arms_a_solve_horizon_never_builds(R: Results) -> None:
    """The Off-window arms a solve's horizon does not build (#1910).

    A placement slice that is entirely off still has a later free step, or
    it does not. A charge with no window is the other arm: every step runs.
    """
    R.section("Legionella placement when the slice is entirely off (#1910)")
    prices = np.array([9.0, 8.0, 7.0, 0.2, 3.0])
    covered = np.array([True, True, True, False, True])
    placed = place_legionella_step(prices, 0, 3, covered)
    R.check(
        "a slice the Off window covers entirely is bought at the next free step",
        placed == 3,
        f"got {placed}",
    )
    blocked = np.ones(5, dtype=bool)
    blocked[0] = False
    nowhere = place_legionella_step(prices, 1, 4, blocked)
    R.check(
        "no free step left places no anti-legionella cycle",
        nowhere is None,
        f"got {nowhere}",
    )
    open_charge = legionella_charge(4, 1.5, None)
    R.check(
        "no Off window charges every step of the reach",
        isinstance(open_charge, np.ndarray) and bool(np.allclose(open_charge, 1.5)),
        f"got {open_charge!r}",
    )
    masked = legionella_charge(4, 1.5, np.array([True, False, True, False]))
    R.check(
        "an Off step contributes nothing to the reach",
        isinstance(masked, np.ndarray)
        and bool(np.allclose(masked, [0.0, 1.5, 0.0, 1.5])),
        f"got {masked!r}",
    )


class _QuietCoord:
    def __init__(self, specs: dict) -> None:
        self._specs = specs

    def configured_quiet_windows(self) -> dict:
        return self._specs

    @property
    def effective_config(self) -> EntryConfig:
        return EntryConfig()


class _PowerState:
    def __init__(self, state: str, unit: str | None = "W") -> None:
        self.state = state
        self.attributes = {} if unit is None else {"unit_of_measurement": unit}


def _quiet_get(mapping: dict):
    def get_state(entity_id):
        if not isinstance(entity_id, str):
            raise TypeError(entity_id)
        # The pump is in silent mode: a draw measures the ceiling only then.
        return mapping.get(entity_id, _PowerState("on", None) if entity_id == "switch.n" else None)
    return get_state


def test_quiet_window_arms(R: Results) -> None:
    """The quiet-window arms a full solve never reaches (#1910).

    Each check is the value the production function returns on a degenerate
    or boundary input. A guard deleted, a bound widened, or a return
    removed changes that value or raises; the count drive's survivors are
    the arms these inputs are the first to name.
    """
    R.section("Quiet-window arms the solve does not reach (#1910)")
    start = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)

    def call(fn, *args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (TypeError, ValueError, ZeroDivisionError, AttributeError) as err:
            return err

    neg = call(_qw.step_actions, start, -1, 0.25, "01:00-02:00", "")
    R.check(
        "a negative horizon is no actions, not an error",
        neg is None,
        f"got {neg!r}",
    )
    R.check(
        "a zero horizon is no actions",
        _qw.step_actions(start, 0, 0.25, "01:00-02:00", "") is None,
    )
    bad = call(_qw.step_actions, start, 4, 0.25, "not-a-window", "")
    R.check(
        "an unreadable spec is no actions",
        bad is None,
        f"got {bad!r}",
    )
    R.check(
        "a non-string control and a switch control are domain verdicts",
        _qw.silent_control_usable(None) is False
        and _qw.silent_control_usable("not-an-entity") is False
        and _qw.silent_control_usable("switch.night") is True,
    )
    missing = call(_qw._power_entity_kw, "sensor.hp", lambda _e: None)
    R.check(
        "a power entity with no state is no reading",
        missing is None,
        f"got {missing!r}",
    )
    zero_kw = call(
        _qw._power_entity_kw, "sensor.hp",
        _quiet_get({"sensor.hp": _PowerState("0", "W")}),
    )
    R.check(
        "a zero power reading is no reading",
        zero_kw is None,
        f"got {zero_kw!r}",
    )
    bad_unit = call(
        _qw._power_entity_kw, "sensor.hp",
        _quiet_get({"sensor.hp": _PowerState("3500", "furlong")}),
    )
    R.check(
        "an unrecognised power unit is no reading",
        bad_unit is None,
        f"got {bad_unit!r}",
    )
    # D7-s2-61 (#2236): a non-finite state ("inf", or a number past the
    # float range) and a finite one past the nameplate both made the silent
    # ceiling the nameplate itself -- no cap -- and skipped the frequency
    # and fraction fallbacks. A measured figure outside (0, p_max] is no
    # measurement; the configured fraction (0.7 of 5.0) answers instead.
    out_of_range = {
        raw: call(
            _qw.silent_cap_kw,
            {CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n", CONF_POWER_ENTITY: "sensor.hp", CONF_SILENT_MODE_FRACTION: 0.7},
            _quiet_get({"sensor.hp": _PowerState(raw, "kW")}),
            5.0,
        )
        for raw in ("inf", "1e400", "100", "5.001")
    }
    R.check(
        "a non-finite or over-nameplate power reading is no measurement",
        all(v is not None and abs(v - 3.5) < 1e-9 for v in out_of_range.values()),
        f"got {out_of_range!r}",
    )
    at_plate = call(
        _qw.measured_ceiling_kw,
        {CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n", CONF_POWER_ENTITY: "sensor.hp"},
        _quiet_get({"sensor.hp": _PowerState("5", "kW")}),
        5.0,
    )
    R.check(
        "a power reading at the nameplate is a measurement",
        at_plate == 5.0,
        f"got {at_plate!r}",
    )
    hz_over = call(
        _qw.measured_ceiling_kw,
        {CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n", CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz", CONF_COMPRESSOR_FREQ_MAX_HZ: 100.0},
        _quiet_get({"sensor.hz": _PowerState("150", None)}),
        5.0,
    )
    R.check(
        "a frequency past its configured maximum measures nothing",
        hz_over is None,
        f"got {hz_over!r}",
    )
    R.check(
        "no state callable and a non-positive nameplate measure nothing",
        _qw.measured_ceiling_kw({CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n", CONF_POWER_ENTITY: "sensor.hp"}, None, 5.0) is None
        and call(
            _qw.measured_ceiling_kw,
            {CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n", CONF_POWER_ENTITY: "sensor.hp"},
            _quiet_get({"sensor.hp": _PowerState("3500", "W")}),
            0.0,
        ) is None,
    )
    odd_id = call(
        _qw.measured_ceiling_kw,
        {CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n", CONF_POWER_ENTITY: 12},
        _quiet_get({}),
        5.0,
    )
    R.check(
        "a non-string power entity id is not read",
        odd_id is None,
        f"got {odd_id!r}",
    )
    hz_zero = call(
        _qw.measured_ceiling_kw,
        {
            CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n",
            CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz",
            CONF_COMPRESSOR_FREQ_MAX_HZ: 120.0,
        },
        _quiet_get({"sensor.hz": _PowerState("0", None)}),
        5.0,
    )
    R.check(
        "a zero hertz reading measures nothing",
        hz_zero is None,
        f"got {hz_zero!r}",
    )
    _hz_number = _PowerState("40", None)
    _hz_number.attributes = {"min": 0.0, "max": 0.0}
    hz_ceiling = call(
        _qw.measured_ceiling_kw,
        {CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n", CONF_COMPRESSOR_FREQ_ENTITY: "number.hz"},
        _quiet_get({"number.hz": _hz_number}),
        5.0,
    )
    R.check(
        "a frequency entity whose range max is zero measures nothing",
        hz_ceiling is None,
        f"got {hz_ceiling!r}",
    )
    R.check(
        "a non-positive nameplate has no silent cap, and fraction 1.0 caps nothing",
        _qw.silent_cap_kw({CONF_SILENT_MODE_FRACTION: 0.7}, None, 0.0) is None
        and _qw.silent_cap_kw({CONF_SILENT_MODE_FRACTION: 0.7}, None, -1.0) is None
        and _qw.silent_cap_kw({CONF_SILENT_MODE_FRACTION: 1.0}, None, 5.0) is None,
    )
    floored = _qw.silent_cap_kw(
        {CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n", CONF_POWER_ENTITY: "sensor.hp", CONF_SILENT_MODE_FRACTION: 0.9},
        _quiet_get({"sensor.hp": _PowerState("1000", "W")}),
        5.0,
    )
    R.check(
        "a measured figure below the floor is raised to the floor",
        floored is not None
        and abs(floored - CAPACITY_FLOOR_FRACTION * 5.0) < 1e-9,
        f"got {floored!r}",
    )
    fraction_cap = _qw.silent_cap_kw({CONF_SILENT_MODE_FRACTION: 0.7}, None, 5.0)
    R.check(
        "the configured fraction is the cap when nothing is measured",
        fraction_cap is not None and abs(fraction_cap - 3.5) < 1e-9,
        f"got {fraction_cap!r}",
    )
    at_nameplate = _qw.compose(
        None,
        {
            CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n",
            CONF_QUIET_SILENT_WINDOWS: "00:00-01:00",
            CONF_POWER_ENTITY: "sensor.hp",
        },
        _quiet_get({"sensor.hp": _PowerState("5000", "W")}),
        start, 4, 0.25, 5.0,
    )
    R.check(
        "a measured ceiling equal to nameplate does not install a cap array",
        at_nameplate.caps is None,
        f"caps {at_nameplate.caps!r}",
    )
    dropped = call(
        _qw.compose,
        None,
        {
            CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n",
            CONF_QUIET_SILENT_WINDOWS: "00:00-01:00",
            CONF_SILENT_MODE_FRACTION: 1.0,
        },
        _quiet_get({}),
        start, 4, 0.25, 5.0,
    )
    R.check(
        "fraction 1.0 resolves the rows and installs no cap",
        not isinstance(dropped, Exception)
        and dropped.caps is None
        and dropped.actions is not None,
        f"got {dropped!r}",
    )
    unreachable = call(
        _qw.compose,
        None,
        {
            CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n",
            CONF_QUIET_SILENT_WINDOWS: "03:00-04:00",
        },
        _quiet_get({}),
        start, 4, 0.25, 5.0,
    )
    R.check(
        "a window the horizon never reaches leaves the caller's cap alone",
        not isinstance(unreachable, Exception) and unreachable.caps is None,
        f"got {unreachable!r}",
    )
    extra = np.full(4, 4.0)
    folded = _qw.compose(
        extra,
        {
            CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "switch.n",
            CONF_QUIET_SILENT_WINDOWS: "00:00-01:00",
            CONF_SILENT_MODE_FRACTION: 0.5,
        },
        _quiet_get({}),
        start, 4, 0.25, 5.0,
    )
    R.check(
        "a silent cap is the elementwise minimum with the caller's extra cap",
        folded.caps is not None
        and abs(float(folded.caps[0]) - CAPACITY_FLOOR_FRACTION * 5.0) < 1e-9
        and float(folded.caps[0]) < float(extra[0]),
        f"caps {None if folded.caps is None else folded.caps.tolist()}",
    )
    folded_frac = _qw.overridden_config(
        {"a": 1}, {CONF_SILENT_MODE_FRACTION: 0.4},
    )
    R.check(
        "a what-if fraction off the default is folded into the config",
        folded_frac.get(CONF_SILENT_MODE_FRACTION) == 0.4
        and folded_frac.get("a") == 1,
        f"got {folded_frac!r}",
    )
    folded_key = _qw.overridden_config(
        {"a": 1}, {CONF_QUIET_SILENT_WINDOWS: "01:00-02:00"},
    )
    R.check(
        "a what-if spec key is folded and an absent one is not",
        folded_key.get(CONF_QUIET_SILENT_WINDOWS) == "01:00-02:00"
        and "a" in folded_key
        and _qw.overridden_config({"a": 1}, {}) == {"a": 1},
        f"got {folded_key!r}",
    )
    empty_pair = _qw._parse_spec_pair("", "")
    one_pair = _qw._parse_spec_pair("", "08:00-09:00")
    R.check(
        "two empty specs parse as nothing; one empty spec does not drop the other",
        empty_pair is None and one_pair is not None and one_pair[1][0],
        f"empty {empty_pair!r}, one {one_pair!r}",
    )
    R.check(
        "windows that only touch at an endpoint do not overlap, from either side",
        _qw._overlaps((1.0, 2.0), (2.0, 3.0)) is False
        and _qw._overlaps((2.0, 3.0), (1.0, 2.0)) is False,
    )
    R.check(
        "an off window overlapping a silent window is refused even with no hot water",
        _qw.overlap_problem("06:00-07:30", "05:00-07:00", "") is not None,
    )
    R.check(
        "an off window overlapping hot water is refused",
        _qw.overlap_problem("", "05:00-07:00", "06:00-08:30") is not None,
    )
    weekly = _canonical_quiet_spec("weekdays 08:00-09:00")
    R.check(
        "a weekly quiet spec keeps its day selector through canonicalisation",
        "weekdays" in weekly and "08:00" in weekly,
        f"got {weekly!r}",
    )
    updates = call(_canonical_quiet_updates, {})
    one_update = call(
        _canonical_quiet_updates, {CONF_QUIET_OFF_WINDOWS: "08:00-09:00"},
    )
    R.check(
        "absent quiet specs canonicalise to nothing, and a present one round-trips",
        updates == {}
        and isinstance(one_update, dict)
        and "08:00" in one_update.get(CONF_QUIET_OFF_WINDOWS, ""),
        f"empty {updates!r}, one {one_update!r}",
    )
    try:
        _refuse_quiet(
            {CONF_QUIET_OFF_WINDOWS: "05:00-07:00"},
            {"dhw_windows": "06:00-08:30"},
        )
        refused = False
    except ServiceValidationError:
        refused = True
    R.check(
        "a service call whose off window overlaps hot water is refused",
        refused,
    )

    opt = _build_optimizer("winter_typical", "winter_cold")[0]
    off = np.zeros(8, dtype=bool)
    off[1:3] = True
    _throttling, caps, _extra = opt._build_space_power_caps(8, None, False, off)
    R.check(
        "an Off mask with no other cap still zeroes exactly its own space steps",
        caps is not None and np.array_equal(caps[off] == 0.0, np.ones(2))
        and float(np.min(caps[~off])) > 0.0,
        f"caps {None if caps is None else np.asarray(caps).tolist()}",
    )

    specs = {
        "quiet_silent_windows_spec": "22:00-06:00",
        "quiet_off_windows_spec": "",
        "quiet_silent_not_enforced": "true",
    }
    published = _quiet_windows_attributes(
        _QuietCoord(specs),
        {"predictive_info": {"quiet_actions": [0, 2, 2]}},
    )
    R.check(
        "the plan sensor publishes the not-enforced marker and the resolved actions",
        published.get("quiet_silent_not_enforced") is True
        and published.get("quiet_actions") == [0, 2, 2],
        f"got {published!r}",
    )
    # The sensor check above feeds a stub, so it never executes
    # configured_specs. This one calls that function: deleting its return
    # makes the check fail.
    produced = _qw.configured_specs({
        CONF_QUIET_SILENT_WINDOWS: "22:00-06:00",
        CONF_QUIET_OFF_WINDOWS: "09:00-09:30",
        CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY: "binary_sensor.gchv_night",
    })
    R.check(
        "configured_specs returns the stored rows and the not-enforced marker",
        produced == {
            "quiet_silent_windows_spec": "22:00-06:00",
            "quiet_off_windows_spec": "09:00-09:30",
            "quiet_silent_not_enforced": "true",
        },
        f"got {produced!r}",
    )
    peak_coord = _mk_coordinator()
    peak_coord.data = {
        "peak_month": "2026-01",
        "peak_threshold_kw": 3.0,
        "projected_peak_kw": 2.0,
        "projected_peak_cost": 10.0,
        "billed_peak_kw": 4.0,
        "fuse_advisor": {"ok": 1},
    }
    peak_attrs = MonthlyPeakSensor(peak_coord, FakeEntry(data={})).extra_state_attributes
    R.check(
        "the monthly peak sensor publishes the tariff fields it was given",
        isinstance(peak_attrs, dict)
        and peak_attrs.get("month") == "2026-01"
        and peak_attrs.get("fuse_advisor") == {"ok": 1},
        f"got {peak_attrs!r}",
    )
    # The default fraction is the one an absent field leaves in force.
    R.check(
        "the default silent fraction is 1.0, the value an absent field leaves in force",
        DEFAULT_SILENT_MODE_FRACTION == 1.0,
    )


def test_safety_release(R: Results) -> None:
    R.section("Safety release fires only when a hard floor binds")

    # Space: a cold winter house forced fully off must be rescued — the comfort
    # floor is a soft penalty, so only the release actually protects it.
    winter = _build_optimizer("winter_typical", "winter_cold")
    pinned = _solve(winter, space_pins=np.zeros(N))
    R.check(
        "forcing space off in the cold releases pins for the comfort floor",
        len(pinned.manual_released_space) > 0,
    )
    R.check(
        "released space steps actually run again",
        sum(pinned.power_schedule) > 1.0,
    )

    # Space: a warm summer house needs no space heating, so forcing it off must
    # NOT trigger a release.
    summer = _build_optimizer(
        "summer_typical", "summer_warm", room_temperature=23.0, dhw_temperature=54.0
    )
    quiet = _solve(summer, space_pins=np.zeros(N))
    R.check(
        "forcing space off when it is not needed releases nothing",
        len(quiet.manual_released_space) == 0,
    )

    # DHW: a low tank forced off must be released to protect the tank minimum.
    low_tank = _build_optimizer(
        "winter_typical", "winter_cold", dhw_temperature=40.0
    )
    tank = _solve(low_tank, dhw_pins=np.zeros(N))
    R.check(
        "forcing hot water off with a low tank releases pins",
        len(tank.manual_released_dhw) > 0 and sum(tank.dhw_power_schedule) > 0.1,
    )

    # DHW: a due legionella cycle must survive being forced off even when the
    # tank is otherwise warm enough for daily use.
    legio = _build_optimizer(
        "winter_typical",
        "winter_cold",
        dhw_temperature=50.0,
        dhw_hours_since_legionella=200.0,
    )
    base = _solve(legio)
    legio_steps = [i for i, r in enumerate(base.dhw_reasons) if r == REASON_LEGIONELLA]
    forced = _solve(legio, dhw_pins=np.zeros(N))
    R.check(
        "a due legionella cycle is released when forced off",
        len(legio_steps) > 0
        and any(s in forced.manual_released_dhw for s in legio_steps),
    )

    # DHW: a hot summer tank forced off for a single step needs no release.
    summer_dhw = _build_optimizer(
        "summer_typical", "summer_warm", dhw_temperature=54.0
    )
    sbase = _solve(summer_dhw)
    _k, quiet_dhw = _last_safe_dhw_off(summer_dhw, sbase)
    R.check(
        "forcing hot water off when the tank is hot releases nothing",
        quiet_dhw is not None and len(quiet_dhw.manual_released_dhw) == 0,
        f"step {_k}",
    )


def test_naive_expiry(R: Results) -> None:
    R.section("A timezone-less expiry is handled, not crashed on")

    # The service UI's expires_at field is free text, so a user typing
    # "2026-08-23T06:00:00" produces a naive datetime while `now` is aware.
    # Coercing each operand towards the other gives them opposite awareness and
    # the comparison raises TypeError -- which is not a ManualPlanError, so it
    # escapes the service handler as an opaque crash instead of a clear message.
    # An explicitly aware `now`: real Home Assistant hands out aware local
    # times, while the test stub's clock is naive, and it is precisely the
    # aware-now/naive-expiry pairing that raises.
    now = dt_util.now().replace(tzinfo=timezone(timedelta(hours=2)))
    naive_expiry = (now + timedelta(hours=9)).replace(tzinfo=None)
    slot_start = now + timedelta(hours=1)
    slot_end = now + timedelta(hours=2)

    try:
        override = build_override(
            dhw_slots=[{
                "start": slot_start.isoformat(),
                "end": slot_end.isoformat(),
            }],
            space_slots=None,
            expires_at=naive_expiry,
            now=now,
        )
        built = True
        error = ""
    except TypeError as err:  # pragma: no cover - the bug being guarded
        override = None
        built = False
        error = f"raised TypeError: {err}"

    R.check("a naive expiry does not raise TypeError", built, error)

    if override is not None:
        # The stored expiry has to be comparable with the slots, which were
        # parsed against an aware `now` -- otherwise every later refresh raises
        # inside channel_pins instead, which is worse than failing up front.
        try:
            override.expires_at > override.dhw_slots[0][0]
            comparable = True
            detail = ""
        except TypeError as err:  # pragma: no cover - the bug being guarded
            comparable = False
            detail = f"raised TypeError: {err}"
        R.check(
            "the stored expiry is comparable with the parsed slots",
            comparable,
            detail,
        )
        try:
            pins = override.channel_pins(
                CHANNEL_DHW,
                [now + timedelta(minutes=15 * i) for i in range(8)],
            )
            usable = pins is not None and any(p == PIN_ON for p in pins)
            detail = ""
        except TypeError as err:  # pragma: no cover - the bug being guarded
            usable = False
            detail = f"raised TypeError: {err}"
        R.check("and the override can still be applied to the horizon", usable, detail)

    # A naive expiry in the past must still be rejected cleanly.
    stale = (now - timedelta(hours=1)).replace(tzinfo=None)
    try:
        build_override(
            dhw_slots=None, space_slots=None, expires_at=stale, now=now
        )
        rejected = False
    except ManualPlanError:
        rejected = True
    except TypeError:  # pragma: no cover - the bug being guarded
        rejected = False
    R.check("a naive expiry in the past is rejected as a plan error", rejected)


def test_release_rule(R: Results) -> None:
    R.section("The steps a breach frees: the fewest that keep the line, latest first")
    from heatpump_optimizer.manual_plan import pinned_off, pinned_on, release_for

    on, off, free = 1.0, 0.0, float("nan")
    R.check("a pin is on, off or neither, one by one and as a row",
            [pinned_on(on), pinned_off(off), pinned_on(free), pinned_off(free)] == [True, True, False, False]
            and pinned_off(np.array([on, off, free])).tolist() == [False, True, False])

    def freed(pins, short, lag, *, gain=3.0, start=4.5, run_on=0):
        """What goes for the steps ``short`` in a house ``start`` K over its floor that loses 1 K a step, and has
        the ``gain`` K of a heated step ``lag`` steps later."""
        n = len(pins)

        def over(ran):
            return start - np.arange(1, n + 1) + gain * np.r_[np.zeros(lag), np.cumsum(ran)][:n]
        return release_for(np.array(pins), np.isin(np.arange(n), short), over, run_on).tolist()

    allday, cold = [off] * 10, range(4, 10)
    for what, got, want in (
        ("a house that answers within the step needs no run-up", freed(allday, cold, 0), [4, 5, 6, 7, 8, 9]),
        ("one that answers a step later needs one step", freed(allday, cold, 1), [3, 4, 5, 6, 7, 8, 9]),
        ("a slow floor needs a longer one", freed(allday, cold, 3), [1, 2, 3, 4, 5, 6, 7, 8, 9]),
        ("where no run-up keeps the line, every step before it goes", freed(allday, cold, 1, gain=0.5), list(range(10))),
        ("a breach after the off steps frees the last of them", freed([off] * 4 + [free] * 6, [6], 0, start=5.5), [3]),
        ("a run-up that just reaches the line is long enough", freed([off] * 4 + [free] * 6, [6], 0, start=4.0), [3]),
        ("as many as it takes", freed([off] * 4 + [free] * 6, [6, 7, 8], 0, start=5.5), [2, 3]),
        ("a step forced on is never freed, and the run-up goes on before it",
         freed([off, off, off, on, free, free], [5], 1, start=0.5), [1, 2]),
        ("each breach has its own run-up, judged without the other's heat", freed(allday, [3, 8], 1, start=3.5), [2, 3, 6, 7, 8]),
        ("a breach no off step comes before frees nothing", freed([free, free, off, off], [0, 1], 1, start=0.5), []),
        ("no breach frees nothing", freed(allday, [], 1), []),
        ("a running pump runs on into a run-up that soon begins", freed(allday, cold, 1, run_on=3), list(range(10))),
        ("one further ahead does not keep it running", freed(allday, cold, 1, run_on=2), [3, 4, 5, 6, 7, 8, 9]),
        ("only forced-off steps go", freed([off, free, on] + [off] * 7, cold, 1, run_on=3), [0, 3, 4, 5, 6, 7, 8, 9]),
        ("no breach, and a running pump stops as ordered", freed(allday, [], 1, run_on=10), []),
    ):
        R.check(what, got == want, f"{got}, not {want}")


def test_release_is_the_run_up(R: Results) -> None:
    R.section("A breach frees the run-up it needs, not the whole off block")
    # The coast to the floor is the user's: the steps before the need stay off.
    for what, channel, bundle in (
        ("space heating", "space", _build_optimizer("winter_typical", "winter_cold")),
        ("hot water", "dhw", _build_optimizer("winter_typical", "winter_cold", dhw_temperature=54.0)),
    ):
        ordered = _solve(bundle, **{f"{channel}_pins": np.zeros(N)})
        gone = getattr(ordered, f"manual_released_{channel}")
        power = ordered.power_schedule if channel == "space" else ordered.dhw_power_schedule
        held = gone[0] if gone else 0
        R.check(f"{what}: the hours before the run-up stay off", held >= 8 and sum(power[:held]) == 0.0,
                f"first freed step {held}, {sum(power[:held]) / 4:.1f} kWh before it")
    R.check("hot water: and the tank is as warm as it is owed",
            bool(np.all(np.array(ordered.dhw_temp_trajectory[1:]) >= np.array(ordered._dhw_requirement) - 0.5)))


def test_release_leaves_room_for_a_faster_house(R: Results) -> None:
    R.section("A run-up is long enough for a house that cools 15 % faster than the model")
    from dataclasses import replace
    from heatpump_optimizer.thermal_model import WeatherSeries

    bundle = _build_optimizer("winter_typical", "winter_cold", dhw=False)
    opt, state, _, outdoor, wind, rain, solar = bundle
    params = opt.model.params
    plant = ThermalModel(replace(params, house_heat_loss_scale=params.house_heat_loss_scale * 1.15))

    def lowest(ordered):
        """The coldest room, K over the floor, of the faster house with the pump at full power in the steps freed."""
        heat = np.where(np.isin(np.arange(N), ordered.manual_released_space), params.max_electrical_power, 0.0)
        walk = plant.simulate_trajectory_batch(state, heat[None], WeatherSeries(
            outdoor_temps=outdoor, wind_speeds=wind, precipitation=rain, solar_radiation=solar), dt_hours=0.25)
        return float(np.min(walk["zone_air"])) - opt.config.min_temp

    low = lowest(_solve(bundle, space_pins=np.zeros(N)))
    R.check("the faster house keeps its floor through the coast and the run-up", low >= 0.0, f"{low:+.3f} K")
    with mock.patch.object(optimizer, "_RUN_UP_LOSS", 0.0), mock.patch.object(optimizer, "_HELD_AT_FLOOR_K", 0.0):
        bare = lowest(_solve(bundle, space_pins=np.zeros(N)))
    R.check("NULL CONTROL: a run-up with nothing to spare leaves it under", bare < 0.0, f"{bare:+.3f} K")

    with mock.patch.object(optimizer, "_RUN_ON_H", 24.0):
        given = solve_inputs(
            initial_state=state, prices=bundle[2], outdoor_temps=outdoor, wind_speeds=wind, precipitation=rain,
            solar_radiation=solar, start_time=START, space_pins=np.zeros(N))
        first = [opt.optimize(inputs=replace(given, compressor_running=runs)).manual_released_space[0] for runs in (True, False)]
    R.check("a pump that runs now runs on into a run-up within reach, one that stands does not start for it",
            first[0] == 0 and first[1] >= 8, str(first))


def test_release_is_asked_with_its_margins(R: Results) -> None:
    R.section("What a run-up is judged by: weather 15 % harder, an hour a running pump bridges")
    from dataclasses import replace

    opt, state, prices_, outdoor, wind, rain, solar = _build_optimizer("winter_typical", "winter_cold", dhw=False)
    given = solve_inputs(
        initial_state=state, prices=prices_, outdoor_temps=outdoor, wind_speeds=wind, precipitation=rain,
        solar_radiation=solar, start_time=START, space_pins=np.zeros(N))
    bridged, weathers, walks = [], [], opt._solve_objectives

    def asked(pins, _short, over, run_on):
        """Frees nothing, and has the run-up walked once."""
        bridged.append(run_on)
        with mock.patch.object(opt, "_solve_objectives", lambda h: weathers.append(h) or walks(h)):
            over(pins == 0.0)
        return np.zeros(0, dtype=int)

    with mock.patch.object(optimizer, "release_for", asked):
        for runs in (True, False):
            opt.optimize(inputs=replace(given, compressor_running=runs))
        floor = opt.config.min_temp
        mixed = np.where(np.arange(N) < N // 2, floor - 20.0, floor + 10.0)
        opt.optimize(inputs=replace(given, forecast=replace(given.forecast, outdoor_temps=mixed)))
    R.check("an hour of quarters for a pump that runs, none for one that stands", bridged[:2] == [4, 0], str(bridged))
    harder, line = weathers[-1].outdoor_temps, weathers[-1].temp_min_bounds
    R.check("the house loses 15 % more where it loses heat, and no less where it gains",
            np.allclose(harder, np.where(mixed < floor, mixed - 0.15 * (line - mixed), mixed)), str(harder))


def test_only_the_pin_module_reads_a_pin(R: Results) -> None:
    R.section("What a pin value means is asked of manual_plan, never compared")
    import ast
    from pathlib import Path

    def comparisons(tree):
        """Lines that compare something with 0.5 inside a function that handles pins."""
        found = set()
        for fn in (n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))):
            names = (getattr(n, "id", getattr(n, "attr", getattr(n, "arg", None))) for n in ast.walk(fn))
            if any("pin" in name for name in names if name):
                found |= {c.lineno for c in ast.walk(fn) if isinstance(c, ast.Compare)
                          and any(isinstance(v, ast.Constant) and v.value == 0.5 for v in (c.left, *c.comparators))}
        return sorted(found)

    R.check("the reading finds a comparison", comparisons(ast.parse("def f(pins):\n    return pins[0] < 0.5")) == [2])
    package = Path(integ.__file__).parent
    found = {path.name: lines for path in sorted(package.glob("*.py"))
             if path.name != "manual_plan.py" and (lines := comparisons(ast.parse(path.read_text())))}
    R.check("no other module compares a pin with 0.5", not found, str(found))


def test_give_up_is_per_channel(R: Results) -> None:
    R.section("Abandoning an unsafe plan does not discard the safe channel")

    # When one channel cannot be made safe, only that channel's pins may be
    # abandoned. Discarding the other one would free the optimizer to heat in
    # exactly the expensive hours the user excluded, and would then report those
    # slots as released for safety -- which would not be true.
    winter = _build_optimizer("winter_typical", "winter_cold")

    def dhw_never_satisfied(pins, short, over, run_on):
        """Insist hot water is always breaching, and space never is."""
        return np.flatnonzero(pins < 0.5)[:1 if over.func is optimizer._tank_over else 0]

    with mock.patch.object(optimizer, "release_for", dhw_never_satisfied):
        out = _solve(winter, space_pins=np.zeros(N), dhw_pins=np.zeros(N))

    R.check(
        "the breaching channel is abandoned",
        len(out.manual_released_dhw) == N,
        f"released {len(out.manual_released_dhw)} of {N}",
    )
    R.check(
        "the channel that was never unsafe keeps its pins",
        len(out.manual_released_space) == 0,
        f"released {len(out.manual_released_space)} space steps",
    )
    R.check(
        "so the space plan the user asked for still holds",
        sum(out.power_schedule) < 1e-6,
        f"total space power {sum(out.power_schedule):.3f}",
    )


def test_release_always_resolves(R: Results) -> None:
    R.section("A released pin is never reported without being planned around")

    # The repair loop is bounded, so the interesting case is what happens when
    # it runs out of rounds. Releasing a pin and then handing back the plan that
    # was solved *with* it would be the worst possible outcome: a schedule known
    # to be unsafe, reported as if the unsafe part had been dropped.
    winter = _build_optimizer("winter_typical", "winter_cold")

    calls: list[int] = []

    def never_satisfied(pins, short, over, run_on):
        """Insist on one more release every round, so the cap is always hit."""
        calls.append(1)
        return np.flatnonzero(pins < 0.5)[:1]

    with mock.patch.object(optimizer, "release_for", never_satisfied):
        stubborn = _solve(winter, space_pins=np.zeros(N))

    R.check("a plan that never converges still terminates", len(calls) > 0)
    # Having given up, every forced-off step must have been abandoned, not just
    # the handful the rounds got through.
    R.check(
        "giving up releases every forced-off slot",
        len(stubborn.manual_released_space) == N,
        f"released {len(stubborn.manual_released_space)} of {N}",
    )
    # And the returned plan must be the one solved *after* that release. The
    # property that matters is not that some power was scheduled, but that the
    # house ends up as warm as it would have been with no override at all --
    # returning the plan solved before the release would leave it colder.
    auto = _solve(winter)
    R.check(
        "the abandoned plan is as warm as planning freely",
        min(stubborn.room_temp_trajectory) >= min(auto.room_temp_trajectory) - 0.05,
        f"pinned {min(stubborn.room_temp_trajectory):.2f} vs "
        f"auto {min(auto.room_temp_trajectory):.2f}",
    )
    R.check(
        "and it heats about as much as planning freely",
        abs(sum(stubborn.power_schedule) - sum(auto.power_schedule))
        <= 0.05 * max(sum(auto.power_schedule), 1e-6),
        f"pinned {sum(stubborn.power_schedule):.3f} vs "
        f"auto {sum(auto.power_schedule):.3f}",
    )


def test_no_override_identical(R: Results) -> None:
    R.section("No override leaves behaviour unchanged")
    for name, (pp, wp, dhw) in {
        "winter_dhw": ("winter_typical", "winter_cold", True),
        "summer": ("summer_typical", "summer_warm", True),
        "no_dhw": ("winter_typical", "winter_cold", False),
    }.items():
        bundle = _build_optimizer(pp, wp, dhw=dhw)
        a = _solve(bundle)
        b = _solve(bundle, space_pins=None, dhw_pins=None)
        same = (
            a.power_schedule == b.power_schedule
            and a.dhw_power_schedule == b.dhw_power_schedule
            and a.space_reasons == b.space_reasons
            and a.dhw_reasons == b.dhw_reasons
        )
        R.check(f"{name}: passing no pins is byte-for-byte identical", same)
        R.check(
            f"{name}: no pins means the override is inactive",
            not b.manual_pins_active
            and b.manual_released_space == []
            and b.manual_released_dhw == [],
        )


def test_coordinator(R: Results) -> None:
    R.section("Coordinator wiring, persistence and expiry")
    now = dt_util.now()
    expires = now + timedelta(hours=MANUAL_PLAN_WINDOW_HOURS)

    _reset_store_disk()
    coord = _mk_coordinator()
    ov = build_override(
        dhw_slots=[_slot(0, 2, base=now)],
        space_slots=None,
        expires_at=expires,
        now=now,
    )
    result = asyncio.run(coord.async_apply_manual_plan(ov))
    R.check("apply reports the pinned DHW step count", result["pinned_dhw_steps"] == 8)

    # The step count has to be measured over the whole optimisation horizon.
    # Measuring it in price entries instead -- which are hourly, not per step --
    # covers only a quarter of the day, so a late slot is reported as pinning
    # nothing at all and the user is told their plan did not take.
    #
    # "Late" now means late *within the manual-plan window*. This used to sit at
    # 20-22 h against a 26 h expiry, which the 20 h window would free -- so the
    # check would have gone on passing for entirely the wrong reason.
    late = asyncio.run(
        coord.async_apply_manual_plan(
            build_override(
                dhw_slots=[_slot(17, 19, base=now)],
                space_slots=None,
                expires_at=now + timedelta(hours=MANUAL_PLAN_WINDOW_HOURS),
                now=now,
            )
        )
    )
    R.check(
        "a slot late in the horizon is still counted",
        late["pinned_dhw_steps"] == 8,
        f"reported {late['pinned_dhw_steps']} steps",
    )

    # And the other side of that boundary: past the window nothing is pinned,
    # because `channel_pins` frees every step at or after the expiry. The card's
    # edit ceiling exists to stop a user arranging slots there and being shown
    # them as pinned while they quietly do nothing.
    beyond = asyncio.run(
        coord.async_apply_manual_plan(
            build_override(
                dhw_slots=[
                    _slot(
                        MANUAL_PLAN_WINDOW_HOURS,
                        MANUAL_PLAN_WINDOW_HOURS + 2,
                        base=now,
                    )
                ],
                space_slots=None,
                expires_at=now + timedelta(hours=MANUAL_PLAN_WINDOW_HOURS),
                now=now,
            )
        )
    )
    R.check(
        "a slot past the window pins nothing, rather than pretending to",
        beyond["pinned_dhw_steps"] == 0,
        f"reported {beyond['pinned_dhw_steps']} steps",
    )

    # The window has to stay shorter than the horizon, or an override re-applied
    # each day would cover every step at every moment and leave the optimizer
    # nothing to decide -- switching it off while appearing to leave it on.
    R.check(
        "the manual-plan window is shorter than the optimisation horizon",
        MANUAL_PLAN_WINDOW_HOURS < 24,
        f"window {MANUAL_PLAN_WINDOW_HOURS} h",
    )
    asyncio.run(coord.async_apply_manual_plan(ov))

    space_pins, dhw_pins = coord._manual_pins(now, N)
    R.check("an omitted channel produces no pins", space_pins is None)
    R.check(
        "a supplied channel produces aligned pins",
        dhw_pins is not None and int((dhw_pins == 1.0).sum()) == 8,
    )

    state = coord._manual_plan_state()
    R.check(
        "the coordinator exposes the active override to the sensors",
        state is not None and state["active"] and state["dhw_slots"] is not None,
    )

    # A restart: a fresh coordinator restores the same plan from the Store.
    coord2 = _mk_coordinator()
    asyncio.run(coord2._async_load_manual_plan())
    R.check(
        "an override survives a restart within the day",
        coord2._manual_override is not None
        and coord2._manual_override.expires_at == expires,
    )

    # Discard-if-expired on restore.
    _reset_store_disk()
    stale = {
        "space_slots": None,
        "dhw_slots": [],
        "expires_at": (now - timedelta(hours=1)).isoformat(),
        "created_at": (now - timedelta(hours=3)).isoformat(),
    }
    asyncio.run(coord2._manual_plan_store.async_save(stale))
    coord3 = _mk_coordinator()
    asyncio.run(coord3._async_load_manual_plan())
    R.check(
        "an already-expired override is discarded on restore",
        coord3._manual_override is None,
    )

    # An override that expires mid-flight is inert and dropped by the pin build.
    _reset_store_disk()
    coord4 = _mk_coordinator()
    soon = now + timedelta(minutes=5)
    ov_soon = build_override(
        dhw_slots=[_slot(0, 1, base=now)],
        space_slots=None,
        expires_at=soon,
        now=now,
    )
    asyncio.run(coord4.async_apply_manual_plan(ov_soon))
    later = now + timedelta(minutes=10)
    sp, dp = coord4._manual_pins(later, N)
    R.check(
        "an expired override yields no pins",
        sp is None and dp is None,
    )
    R.check(
        "an expired override is dropped from the coordinator",
        coord4._manual_override is None,
    )

    # A rejected apply must leave an override already in force untouched. This
    # mirrors the service handler, which validates via build_override before it
    # ever calls the coordinator.
    _reset_store_disk()
    coord5 = _mk_coordinator()
    good = build_override(
        dhw_slots=[_slot(0, 2, base=now)],
        space_slots=None,
        expires_at=expires,
        now=now,
    )
    asyncio.run(coord5.async_apply_manual_plan(good))
    before = coord5._manual_override
    try:
        build_override(
            dhw_slots=[_slot(2, 1, base=now)],  # end before start
            space_slots=None,
            expires_at=expires,
            now=now,
        )
    except ManualPlanError:
        pass
    R.check(
        "a rejected apply leaves the existing override intact",
        coord5._manual_override is before and before is not None,
    )

    # A .storage file that is not a mapping at all -- corrupted, or hand-edited
    # by someone poking at their config -- must cost the user their override and
    # nothing more. Letting it raise would abort the whole integration's setup.
    for junk in ([], "nonsense", 7):
        _reset_store_disk()
        coord6 = _mk_coordinator()
        asyncio.run(coord6._manual_plan_store.async_save(junk))
        try:
            asyncio.run(coord6._async_load_manual_plan())
            survived = True
            detail = ""
        except Exception as err:  # noqa: BLE001 - the bug being guarded
            survived = False
            detail = f"{type(err).__name__}: {err}"
        R.check(
            f"a stored {type(junk).__name__} payload is discarded, not raised",
            survived and coord6._manual_override is None,
            detail,
        )

    # The data dict only carries the manual_plan key while one is active.
    R.check(
        "the data dict omits manual_plan when none is active",
        _mk_coordinator()._manual_plan_state() is None,
    )


def test_reload_handover_expiry(R: Results) -> None:
    """#774: a reload handover older than one update interval is dropped.

    The published payload object stays the stash so the existing identity
    pin in features.py still holds; the stamp lives beside it. Ages on a
    fresh handover are recomputed in ``_async_first_refresh_light``.
    """
    R.section("#774 — reload handover expiry")
    payload = {"mode": "auto", "sentinel": "the pre-reload plan"}
    interval = 30.0

    from heatpump_optimizer.slab_keep import SlabKeep

    class _StashCoord:
        def __init__(self) -> None:
            self.data = payload
            # Unload hands the coordinator's own config to the off restore;
            # nothing was written here, so no consumer reads it.
            self.effective_config = None
            # The unload flushes the kept slab estimate (#4239); nothing noted, nothing written.
            self.slab_keep = SlabKeep(hass, "ho_expire")

        async def async_shutdown(self, restore=None) -> None:
            return None

    hass = FakeHass()
    entry = FakeEntry(
        data={"tibber_token": "x", "weather_entity": "weather.home"},
        entry_id="ho_expire",
    )
    entry.runtime_data = _StashCoord()
    asyncio.run(integ.async_unload_entry(hass, entry))
    R.check(
        "unload keeps the published payload object identity",
        integ._plan_handovers(hass).get(entry.entry_id) is payload,
    )
    R.check(
        "unload stamps the handover",
        entry.entry_id in integ._handover_stamps(hass),
    )

    fresh = integ._take_fresh_handover(hass, entry.entry_id, interval)
    R.check("a stamp inside one interval is handed over", fresh is payload)
    R.check(
        "take always pops the handover",
        entry.entry_id not in integ._plan_handovers(hass)
        and entry.entry_id not in integ._handover_stamps(hass),
    )

    integ._plan_handovers(hass)[entry.entry_id] = payload
    integ._handover_stamps(hass)[entry.entry_id] = dt_util.now() - timedelta(days=7)
    R.check(
        "a seven-day stamp is dropped",
        integ._take_fresh_handover(hass, entry.entry_id, interval) is None,
    )

    integ._plan_handovers(hass)[entry.entry_id] = payload
    integ._handover_stamps(hass)[entry.entry_id] = dt_util.now() - timedelta(minutes=1)
    R.check(
        "a one-minute stamp is still handed over",
        integ._take_fresh_handover(hass, entry.entry_id, interval) is payload,
    )

    integ._plan_handovers(hass)[entry.entry_id] = payload
    R.check(
        "an unstamped leftover is dropped",
        integ._take_fresh_handover(hass, entry.entry_id, interval) is None,
    )

    integ._plan_handovers(hass)[entry.entry_id] = payload
    integ._handover_stamps(hass)[entry.entry_id] = dt_util.now()
    asyncio.run(integ.async_remove_entry(hass, entry))
    R.check(
        "async_remove_entry clears the leftover handover",
        entry.entry_id not in integ._plan_handovers(hass)
        and entry.entry_id not in integ._handover_stamps(hass),
    )

    expired_hass = FakeHass()
    _seed_prices(expired_hass)  # #924: no handover means the first
    # refresh runs the fetch path, which needs a working offline source
    expired_entry = FakeEntry(
        data={**_OFFLINE_PRICES, "weather_entity": "weather.home"},
        entry_id="ho_setup_expired",
    )
    integ._plan_handovers(expired_hass)[expired_entry.entry_id] = payload
    integ._handover_stamps(expired_hass)[expired_entry.entry_id] = (
        dt_util.now() - timedelta(days=7)
    )
    asyncio.run(ha_setup_entry(integ, expired_hass, expired_entry))
    R.check(
        "setup does not hand an expired plan to the first refresh",
        expired_entry.runtime_data._reload_handover is None,
    )

    fresh_hass = FakeHass()
    _seed_prices(fresh_hass)  # #924
    fresh_entry = FakeEntry(
        data={**_OFFLINE_PRICES, "weather_entity": "weather.home"},
        entry_id="ho_setup_fresh",
    )
    integ._plan_handovers(fresh_hass)[fresh_entry.entry_id] = payload
    integ._handover_stamps(fresh_hass)[fresh_entry.entry_id] = (
        dt_util.now() - timedelta(minutes=1)
    )
    asyncio.run(ha_setup_entry(integ, fresh_hass, fresh_entry))
    # #924 re-cut: the first refresh now RUNS through the base class, so it
    # does not leave the handover latched -- it publishes it. The payload
    # dict is handed through by identity, which is the stronger form of the
    # property this check always pinned: the fresh plan reached the entities.
    R.check(
        "setup's first refresh publishes the one-minute plan, by identity",
        fresh_entry.runtime_data.data is payload
        and fresh_entry.runtime_data._reload_handover is None,
        f"data is payload: {fresh_entry.runtime_data.data is payload}, "
        f"handover consumed: "
        f"{fresh_entry.runtime_data._reload_handover is None}",
    )


def test_reload_handover_republish_ages(R: Results) -> None:
    """#774 residual: a still-fresh handover must not republish frozen ages.

    #880 expires a stash older than one update interval. A stamp inside that
    window still handed the pre-unload payload back verbatim, so
    ``plan_age_minutes`` / ``plan_stale`` stayed at the values frozen at
    unload. The light refresh must recompute both from ``last_optimization``.
    """
    R.section("#774 — handover republish ages")
    last = dt_util.now() - timedelta(minutes=120)
    payload = {
        "mode": "auto",
        "sentinel": "frozen-age",
        "last_optimization": last,
        "plan_age_minutes": 0.0,
        "plan_stale": False,
    }
    coord = _mk_coordinator()
    coord._reload_handover = payload
    out = asyncio.run(coord._async_first_refresh_light())
    R.check(
        "republish keeps the payload object so the features.py identity pin holds",
        out is payload,
    )
    R.check(
        "republish recomputes plan_age_minutes from last_optimization",
        out.get("plan_age_minutes") == 120.0,
        f"published {out.get('plan_age_minutes')}",
    )
    R.check(
        "republish recomputes plan_stale from the live age",
        out.get("plan_stale") is True,
        f"published {out.get('plan_stale')}",
    )

    just_now = dt_util.now()
    fresh_payload = {
        "mode": "auto",
        "last_optimization": just_now,
        "plan_age_minutes": 0.0,
        "plan_stale": False,
    }
    fresh = _mk_coordinator()
    fresh._reload_handover = fresh_payload
    fresh_out = asyncio.run(fresh._async_first_refresh_light())
    R.check(
        "a just-solved handover still publishes age 0.0 (null control)",
        fresh_out.get("plan_age_minutes") == 0.0
        and fresh_out.get("plan_stale") is False,
        f"published age={fresh_out.get('plan_age_minutes')} "
        f"stale={fresh_out.get('plan_stale')}",
    )


def test_first_solve_marker(R: Results) -> None:
    """The setup-time light refresh marks its payload as first-solve pending."""
    R.section("first-solve pending marker")
    import json

    from heatpump_optimizer import sensor as _sensor

    keys = ("first_solve_pending_since", "first_solve_pending_bound_s")

    def _coord() -> HeatPumpOptimizerCoordinator:
        c = _mk_coordinator()

        async def _prices() -> None:
            c._prices = [{"total": 1.0, "starts_at": "2026-03-28T00:00:00Z"}] * 24

        async def _solve() -> None:
            return None

        c._fetch_tibber_prices = _prices
        c.async_run_optimization = _solve
        return c

    coord = _coord()
    coord._skip_solve_once = True
    light = asyncio.run(coord._async_update_data())
    since = light.get(keys[0])
    bound = light.get(keys[1])
    R.check(
        "light branch payload carries both first-solve markers",
        all(k in light for k in keys),
        f"keys: {[k for k in keys if k in light]}",
    )
    R.check(
        "marker bound is the update interval and the longest a solve may take",
        bound == coord.update_interval.total_seconds() + 1800.0,
        f"bound={bound}",
    )
    R.check(
        "marker since is timezone-aware and within 60 s of the real clock",
        isinstance(since, datetime)
        and since.tzinfo is not None
        and abs((datetime.now(timezone.utc) - since).total_seconds()) < 60,
        f"since={since}",
    )

    full = asyncio.run(coord._async_update_data())
    R.check(
        "a full cycle after the light refresh carries neither marker",
        not any(k in full for k in keys),
        f"keys: {[k for k in keys if k in full]}",
    )

    hand = _mk_coordinator()
    hand._reload_handover = {
        "mode": "auto",
        "last_optimization": dt_util.now(),
        "plan_age_minutes": 0.0,
        "plan_stale": False,
    }
    hout = asyncio.run(hand._async_first_refresh_light())
    R.check(
        "a handover without a marker publishes none",
        not any(k in hout for k in keys),
        f"keys: {[k for k in keys if k in hout]}",
    )

    old = datetime.now(timezone.utc) - timedelta(minutes=10)
    hand2 = _mk_coordinator()
    hand2._reload_handover = {
        "mode": "auto",
        "last_optimization": dt_util.now(),
        "plan_age_minutes": 0.0,
        "plan_stale": False,
        keys[0]: old,
        keys[1]: 1800.0,
    }
    h2 = asyncio.run(hand2._async_first_refresh_light())
    R.check(
        "a handover that already carries a marker keeps since and bound unchanged",
        h2.get(keys[0]) == old and h2.get(keys[1]) == 1800.0,
        f"since={h2.get(keys[0])} bound={h2.get(keys[1])}",
    )

    coord.data = light
    attrs = _sensor.SpaceHeatingPlanSensor(
        coord, FakeEntry(data={})
    ).extra_state_attributes
    sub = {k: attrs[k] for k in keys if k in attrs}
    back = json.loads(json.dumps(sub, default=lambda o: o.isoformat()))
    parsed = (
        datetime.fromisoformat(back[keys[0]]) if keys[0] in back else None
    )
    R.check(
        "markers survive JSON: since parses to the same aware instant, bound equal",
        parsed is not None
        and parsed == since
        and parsed.utcoffset() is not None
        and back.get(keys[1]) == bound,
        f"back={back}",
    )


#: Overrides now expire a fixed number of hours from the moment they are
#: applied, so the old reason for freezing the clock -- a midnight cap that
#: silently truncated "two hours from now" when the suite ran at 22:30 -- no
#: longer applies. The clock stays frozen anyway: several checks below assert on
#: hour-of-day arithmetic, and a frozen clock keeps a failure meaning the code
#: changed rather than that the suite ran at an awkward time.
_TEST_CLOCK = datetime(2026, 1, 15, 9, 0, 0)

def test_reads_publish_before_slow_solve(R: Results) -> None:
    """A cycle whose reads change which readings stand publishes them before its solve.

    Field case (2026-12-18): the indoor sensor was missing at the setup-time
    light refresh, so the climate published unavailable; the first full cycle
    read it fresh but published only once its 808 s solve ended. The solve
    hook below stands in for that solve and records what was published while
    it is in flight; a solve that returns at once would hide the defect.
    """
    R.section("reads publish before a slow solve")
    keys = ("first_solve_pending_since", "first_solve_pending_bound_s")

    def _cycle(indoor_at_setup: bool, key: str = "indoor_temp_entity",
               configured: bool = True, after: bool = True,
               mode: str = "", then_drop: bool = False) -> tuple[list, list, dict, dict]:
        hass = FakeHass()
        data = {"tibber_token": "x", "weather_entity": "weather.home"}
        if configured:
            data[key] = "sensor.probe"
        c = HeatPumpOptimizerCoordinator(hass, FakeEntry(data=data))
        c._mode = mode or c._mode
        probe = FakeState("21.3", unit="°C", last_updated=dt_util.utcnow())
        if indoor_at_setup:
            hass.states.set("sensor.probe", probe)

        async def _prices() -> None:
            c._prices = [{"total": 1.0, "starts_at": "2026-03-28T00:00:00Z"}] * 24

        seen: list = []
        pushes: list = []

        async def _slow_solve() -> None:
            seen.append(dict(c.data))
            return None

        c._fetch_tibber_prices = _prices
        c.async_run_optimization = _slow_solve
        c.async_update_listeners = lambda: pushes.append(dict(c.data))
        c._skip_solve_once = True
        light = asyncio.run(c._async_update_data())
        c.data = light
        hass.states.set("sensor.probe", probe if after else FakeState("unavailable"))
        full = asyncio.run(c._async_update_data())
        if then_drop:  # a steady cycle: published without the marker, then the input drops
            c.data = full
            hass.states.set("sensor.probe", FakeState("unavailable"))
            seen.clear()
            pushes.clear()
            full = asyncio.run(c._async_update_data())
        return seen, pushes, light, full

    seen, pushes, light, full = _cycle(indoor_at_setup=False)
    R.check(
        "setup without the indoor sensor publishes it unread",
        light["reading_ok"]["upper_floor_temperature"] is False,
        f"light reading_ok={light['reading_ok']['upper_floor_temperature']}",
    )
    R.check(
        "the returned indoor reading is published before the solve runs",
        len(seen) == 1 and seen[0]["reading_ok"]["upper_floor_temperature"] is True
        and len(pushes) == 1,
        f"at solve={[d['reading_ok']['upper_floor_temperature'] for d in seen]} "
        f"pushes={len(pushes)}",
    )
    R.check(
        "the early publish keeps the setup refresh's first-solve marker",
        len(seen) == 1 and all(seen[0].get(k) == light[k] for k in keys),
        f"at solve={[{k: d.get(k) for k in keys} for d in seen]}",
    )
    R.check(
        "the cycle's own payload still carries no marker",
        not any(k in full for k in keys)
        and full["reading_ok"]["upper_floor_temperature"] is True,
        f"keys={[k for k in keys if k in full]}",
    )

    seen0, pushes0, light0, _ = _cycle(indoor_at_setup=True)
    R.check(
        "null control: reads that change nothing publish nothing before the solve",
        len(seen0) == 1 and seen0[0] == light0 and pushes0 == [],
        f"pushes={len(pushes0)} same={bool(seen0) and seen0[0] == light0}",
    )

    # D12 census: every input READING_SOURCES gates on, each configured and
    # returning, configured and dropping out, and unconfigured.
    from heatpump_optimizer.coordinator import READING_SOURCES
    rows = []
    for key in sorted(set(READING_SOURCES.values())):
        fields = [f for f, k in READING_SOURCES.items() if k == key]
        back = _cycle(False, key)
        gone = _cycle(True, key, after=False)
        unset = _cycle(False, key, configured=False)
        rows.append((key,
                     len(back[1]) == 1 and all(back[0][0]["reading_ok"][f] for f in fields),
                     len(gone[1]) == 1 and not any(gone[0][0]["reading_ok"][f] for f in fields)
                     and all(gone[2]["reading_ok"][f] for f in fields),
                     unset[1] == [] and unset[0][0] == unset[2]))
    R.check(
        f"every reading source ({len(rows)}) returning or dropping publishes ahead; unconfigured publishes nothing",
        len(rows) == len(set(READING_SOURCES.values())) >= 6 and all(all(r[1:]) for r in rows),
        f"rows={[r for r in rows if not all(r[1:])]}",
    )
    steady = _cycle(True, then_drop=True)
    R.check(
        "a steady cycle's dropped input publishes ahead, with no marker to keep",
        len(steady[1]) == 1 and steady[0][0]["reading_ok"]["upper_floor_temperature"] is False
        and not any(k in steady[0][0] for k in keys),
        f"pushes={len(steady[1])} at solve={[(d['reading_ok']['upper_floor_temperature'], [k for k in keys if k in d]) for d in steady[0]]}",
    )
    from heatpump_optimizer.const import MODE_COMFORT, MODE_ECONOMY
    eco = _cycle(False, mode=MODE_ECONOMY)
    fixed = _cycle(False, mode=MODE_COMFORT)
    R.check(
        "economy publishes ahead; a fixed mode, which solves nothing, publishes once at its end",
        len(eco[1]) == 1 and fixed[0] == [] and fixed[1] == []
        and fixed[3]["reading_ok"]["upper_floor_temperature"] is True,
        f"economy pushes={len(eco[1])} comfort solves={len(fixed[0])} pushes={len(fixed[1])}",
    )


def test_notify_blueprint_once_per_override(R: Results) -> None:
    """The notify_on_manual_plan blueprint fires once per override (#4459).

    Its state trigger watches the whole manual_override attribute, which also
    changes at every solve while safety releases a slot: released_space carries
    solve-relative step indices. The transitions below are the attribute the
    coordinator publishes (``_manual_plan_state``) as an override appears, as two
    solves fold different releases onto it (``_record_manual_release``), as a
    second override replaces it, and as it ends. One notification is owed per
    override, so two over the sequence.
    """
    import pathlib
    import re
    from types import SimpleNamespace

    import yaml

    R.section("The notify_on_manual_plan blueprint: one notification per override")
    root = pathlib.Path(__file__).resolve().parent.parent

    class _BpLoader(yaml.SafeLoader):
        pass

    _BpLoader.add_constructor("!input", lambda loader, node: loader.construct_scalar(node))
    bp = yaml.load(
        (root / "blueprints/automation/notify_on_manual_plan.yaml").read_text(),
        Loader=_BpLoader,
    )
    doc = (root / "docs/automations.md").read_text()
    block = re.search(
        r"## Automation example: know when a manual plan is pinned.*?```yaml\n(.*?)```",
        doc,
        re.S,
    )
    doc_conditions = (
        yaml.safe_load(block.group(1))["automation"][0]["condition"] if block else None
    )
    # Source equality, not a render, so it runs where jinja2 is absent (CI's
    # fast lane): the docs example is the blueprint's own trigger and condition.
    R.check(
        "the docs/automations.md example carries the blueprint's conditions verbatim",
        doc_conditions == bp["condition"],
        repr((doc_conditions, bp["condition"])),
    )

    now = dt_util.now()
    _reset_store_disk()
    coord = _mk_coordinator()
    asyncio.run(
        coord.async_apply_manual_plan(
            build_override(
                space_slots=[_slot(1, 2, base=now)],
                dhw_slots=None,
                expires_at=now + timedelta(hours=MANUAL_PLAN_WINDOW_HOURS),
                now=now,
            )
        )
    )
    states = [None, coord._manual_plan_state()]
    for released in ([0, 1, 2, 3], [0, 1, 6, 7]):
        _record_manual_release(
            SimpleNamespace(manual_released_space=released, manual_released_dhw=[],
                            timestamps=[], power_schedule=[], dhw_power_schedule=[]),
            coord._manual_override,
        )
        states.append(coord._manual_plan_state())
    asyncio.run(
        coord.async_apply_manual_plan(
            build_override(
                space_slots=[_slot(3, 4, base=now)],
                dhw_slots=None,
                expires_at=now + timedelta(hours=MANUAL_PLAN_WINDOW_HOURS - 1),
                now=now,
            )
        )
    )
    states.append(coord._manual_plan_state())
    states.append(None)
    # Precondition: every transition changes the attribute, so Home
    # Assistant's attribute state trigger fires on each; the two solves differ
    # only in released_space.
    changed = [k for k in states[2] if states[2][k] != states[3][k]]
    R.check(
        "the attribute changes at every transition, between solves only in released_space",
        all(a != b for a, b in zip(states, states[1:])) and changed == ["released_space"],
        f"keys changed between solves: {changed}",
    )

    try:
        from jinja2.nativetypes import NativeEnvironment
    except ImportError:
        R.section(
            "The blueprint's conditions against the published attribute"
            " -- NOT RENDERED: jinja2 is not installed"
        )
        return
    env = NativeEnvironment()

    # The sensor exists throughout; only its attribute is null outside an override.
    def _st(attr):
        return SimpleNamespace(attributes={"manual_override": attr})

    sent = []
    for k, (old, new) in enumerate(zip(states, states[1:])):
        trigger = {"from_state": _st(old), "to_state": _st(new)}
        if all(env.from_string(c).render(trigger=trigger) is True for c in bp["condition"]):
            sent.append(k)
    R.check(
        "the blueprint notifies when an override appears and when another replaces it,"
        " not when a solve changes its releases or when it ends",
        sent == [0, 3],
        f"notified at transitions {sent} of {len(states) - 1}",
    )


def test_kernel_time_overflow_guards(R: Results) -> None:
    """Kill mutation survivors in R12-SEAM-kernel-time manual_plan guards."""
    from heatpump_optimizer.manual_plan import (
        MANUAL_PLAN_WINDOW_HOURS,
        _coerce_awareness,
        _parse_dt,
    )

    edge_lo = "0001-01-01T00:00:00+05:00"
    edge_hi = "9999-12-31T23:00:00-05:00"
    ref = _TEST_CLOCK

    def _err(fn, *args, **kwargs):
        try:
            fn(*args, **kwargs)
        except ManualPlanError as exc:
            return exc
        return None

    e_coerce = _err(_coerce_awareness, datetime.fromisoformat(edge_lo), ref)
    e_type = _err(_parse_dt, 123, ref)
    e_from = _err(ManualOverride.from_dict, {"expires_at": edge_lo})
    e_exp = _err(
        build_override,
        dhw_slots=None,
        space_slots=None,
        expires_at=datetime.fromisoformat(edge_hi),
        now=ref,
    )
    far_start = ref + timedelta(hours=MANUAL_PLAN_WINDOW_HOURS + 1)
    far_end = far_start + timedelta(hours=1)
    e_cap = _err(
        build_override,
        dhw_slots=None,
        space_slots=[{"start": far_start.isoformat(), "end": far_end.isoformat()}],
        expires_at=ref + timedelta(hours=2),
        now=ref,
    )
    R.check(
        "overflow and beyond-window manual_plan guards raise ManualPlanError",
        (e_coerce is not None and e_coerce.reason == "invalid_datetime")
        and (e_type is not None and e_type.reason == "invalid_datetime" and "expected an ISO 8601 datetime" in str(e_type))
        and (e_from is not None and e_from.reason == "invalid_datetime")
        and (e_exp is not None and e_exp.reason == "invalid_expires_at")
        and (e_cap is not None and e_cap.reason == "slot_beyond_window"),
        f"coerce={e_coerce!r} type={e_type!r} from={e_from!r} exp={e_exp!r} cap={e_cap!r}",
    )


def test_fixed_modes(R: Results) -> None:
    """P2 census (#4452): every mode skipping the solve honours or hides manual pins."""
    from dataclasses import replace as _replace
    from types import SimpleNamespace
    from heatpump_optimizer import boost, pump_arbiter
    from heatpump_optimizer.coordinator import plan_step_start
    from heatpump_optimizer.const import (
        MODE_AUTO, MODE_BOOST, MODE_COMFORT, MODE_ECONOMY, MODE_OFF, OPERATION_MODES,
    )
    R.section("Manual plan pins in fixed modes (#4452)")
    R.check(
        "fixed_mode_manual_pins census: every operation mode is classified solving or fixed",
        set(OPERATION_MODES) == {MODE_AUTO, MODE_ECONOMY, MODE_COMFORT, MODE_BOOST, MODE_OFF},
        f"{OPERATION_MODES!r}",
    )
    now = dt_util.now()
    expires = now + timedelta(hours=4)

    def _coord(mode, *, room=21.0, dhw=50.0, space_slots=None, dhw_slots=None, dhw_enabled=True):
        c = _mk_coordinator()
        c._mode = mode
        c._opt_config.min_temp = 19.0
        c._thermal_params = _replace(c._thermal_params, dhw_enabled=dhw_enabled, dhw_min_temp=42.0)
        c._current_state = _replace(
            c._current_state, room_temperature=room, dhw_temperature=dhw, outdoor_temperature=0.0,
        )
        c._manual_override = build_override(
            space_slots=space_slots, dhw_slots=dhw_slots, expires_at=expires, now=now,
        )
        return c

    # Comfort and boost: space pinned off above floor stops pump and reports no release.
    off_above = {}
    for mode in (MODE_COMFORT, MODE_BOOST):
        c = _coord(mode, room=21.0, space_slots=[])
        c._manual_override.released_space = [{"step": 0, "reason": "safety"}]  # stale auto release
        act = c._fixed_mode_action()
        c._current_action = act
        st = c._manual_plan_state()
        duty = pump_arbiter._planned_duty(c, c.arbiter_inputs(), now)
        off_above[mode] = (
            act["heat_pump_on"], act["power"], {act["space_reason"], act["dhw_reason"]}, st, duty)
    R.check(
        "fixed_mode_manual_pins: comfort and boost honour space pinned off above floor without stale release",
        all(
            on is False and pwr == 0.0 and rsn == {REASON_MANUAL}
            and st is not None and st["active"] is True and st["released_space"] == []
            and (m != MODE_BOOST or duty == "idle")
            for m, (on, pwr, rsn, st, duty) in off_above.items()
        ),
        f"{off_above!r}",
    )

    # Comfort and boost: space pinned off below delivered floor releases step 0 for safety.
    off_below = {}
    for mode in (MODE_COMFORT, MODE_BOOST):
        c = _coord(mode, room=18.0, space_slots=[])
        act = c._fixed_mode_action()
        st = c._manual_plan_state()
        off_below[mode] = (act["heat_pump_on"], act["power"] > 0.0, st)
    R.check(
        "fixed_mode_manual_pins: comfort and boost release space pin-off below comfort floor",
        all(
            on is True and pos and st is not None
            and st["released_space"] == [{"step": 0, "reason": "safety"}]
            for on, pos, st in off_below.values()
        ),
        f"{off_below!r}",
    )

    # Comfort and boost: space pinned on marks REASON_MANUAL and stays running.
    pinned_on = {}
    for mode in (MODE_COMFORT, MODE_BOOST):
        c = _coord(mode, room=21.0, space_slots=[_slot(0, 1, base=now)])
        act = c._fixed_mode_action()
        pinned_on[mode] = (act["heat_pump_on"], act["space_reason"])
    R.check(
        "fixed_mode_manual_pins: comfort and boost mark active space pin-on as manual_plan",
        all(on is True and rsn == REASON_MANUAL for on, rsn in pinned_on.values()),
        f"{pinned_on!r}",
    )

    # Boost: DHW pinned off above tank min runs space only; below tank min releases DHW.
    b_dhw_ok = _coord(MODE_BOOST, room=21.0, dhw=50.0, dhw_slots=[])
    b_dhw_ok._current_action = b_dhw_ok._fixed_mode_action()
    b_dhw_ok_duty = pump_arbiter._planned_duty(b_dhw_ok, b_dhw_ok.arbiter_inputs(), now)
    b_dhw_ok_st = b_dhw_ok._manual_plan_state()
    b_dhw_cold = _coord(MODE_BOOST, room=21.0, dhw=38.0, dhw_slots=[])
    b_dhw_cold._current_action = b_dhw_cold._fixed_mode_action()
    b_dhw_cold_duty = pump_arbiter._planned_duty(b_dhw_cold, b_dhw_cold.arbiter_inputs(), now)
    b_dhw_cold_st = b_dhw_cold._manual_plan_state()
    R.check(
        "fixed_mode_manual_pins: boost honours dhw pin-off above min and releases below min",
        b_dhw_ok._current_action["heat_pump_on"] is True
        and b_dhw_ok._current_action["dhw_reason"] == REASON_MANUAL
        and b_dhw_ok_duty == "space" and b_dhw_ok_st is not None and b_dhw_ok_st["released_dhw"] == []
        and b_dhw_cold_duty == "both" and b_dhw_cold_st is not None
        and b_dhw_cold_st["released_dhw"] == [{"step": 0, "reason": "safety"}],
        f"ok=({b_dhw_ok_duty}, {b_dhw_ok_st}) cold=({b_dhw_cold_duty}, {b_dhw_cold_st})",
    )

    # Space pinned off: a tank under its minimum, or a hot-water slot pinned on,
    # still runs as hot water only; a house with no tank stays off. Two zones:
    # either floor under the comfort floor releases the space pin.
    def _served(mode, *, two_zone=False, upper=21.0, combi=False, **kw):
        c = _coord(mode, **kw)
        if combi:
            c._thermal_params = _replace(c._thermal_params, **COMBI)
            assert c._thermal_params.one_store
        c._thermal_params = _replace(c._thermal_params, two_zone_enabled=two_zone)
        c._current_state = _replace(
            c._current_state, upper_floor_temperature=upper, lower_floor_temperature=21.0)
        c._current_action = act = c._fixed_mode_action()
        st = c._manual_plan_state()
        assert (act["mode"] == "hot_water") == (act.get("dhw_power", 0.0) > 0.1) == act.get("dhw_heating_active", False)
        return (act["heat_pump_on"], act["power"] > 0.0, act["mode"],
                pump_arbiter._planned_duty(c, c.arbiter_inputs(), now),
                len(st["released_space"]), len(st["released_dhw"]))

    COMBI = dict(one_store=True, buffer_tank_volume=150.0, dhw_tank_volume=150.0,
                 dhw_effectiveness=0.8, mixing_valve_mode="manual")
    on_now = [_slot(0, 1, base=now)]
    (_room, floor), = _coord(MODE_COMFORT)._floor_rails(now)
    hot, idle = (True, False, "hot_water", "dhw"), (False, False)
    for mode, free in ((MODE_COMFORT, None), (MODE_BOOST, "both")):
        cells = {
            "tank cold, hot water free": (_served(mode, dhw=38.0, space_slots=[]), (*hot, 0, 0)),
            "tank cold, both pinned off": (_served(mode, dhw=38.0, space_slots=[], dhw_slots=[]), (*hot, 0, 1)),
            "tank warm, both pinned off": (_served(mode, space_slots=[], dhw_slots=[]), (*idle, "off", "idle", 0, 0)),
            "tank warm, hot water pinned on": (_served(mode, space_slots=[], dhw_slots=on_now), (*hot, 0, 0)),
            "no hot water, stale tank and pin": (
                _served(mode, dhw=38.0, space_slots=[], dhw_slots=on_now, dhw_enabled=False),
                (*idle, "off", "idle", 0, 0)),
            "space pinned on": (_served(mode, space_slots=on_now), (True, True, mode, free, 0, 0)),
            "hot water pinned off": (_served(mode, dhw_slots=[]), (True, True, mode, "space", 0, 0)),
            "hot water pinned off, no hot water": (
                _served(mode, dhw_slots=[], dhw_enabled=False), (True, True, mode, free, 0, 0)),
            "two zones, upper floor cold": (
                _served(mode, two_zone=True, upper=18.0, space_slots=[]), (True, True, mode, free, 1, 0)),
            # The store at 45 C is over the 42 C tap minimum and too cool to deliver it.
            "combi store too cool for the tap minimum": (
                _served(mode, combi=True, dhw=45.0, space_slots=[]), (*hot, 0, 0)),
            "separate tank at the same reading": (
                _served(mode, dhw=45.0, space_slots=[]), (*idle, "off", "idle", 0, 0)),
            "room and tank exactly on their floors": (
                _served(mode, room=floor, dhw=42.0, space_slots=[]), (*idle, "off", "idle", 0, 0)),
            "two zones warm": (_served(mode, two_zone=True, space_slots=[]), (*idle, "off", "idle", 0, 0)),
            "one zone ignores the upper floor": (
                _served(mode, upper=18.0, space_slots=[]), (*idle, "off", "idle", 0, 0)),
        }
        wrong = {k: v for k, v in cells.items() if v[0] != v[1]}
        R.check(
            f"fixed_mode_manual_pins: {mode} serves each setup's pinned step 0 ({len(cells)} cells)",
            not wrong, f"(got, want) {wrong!r}",
        )

    # What the arbiter writes for a pinned duty: comfort keeps its own hold, the
    # power feedback loop stays a plan's, and a held space pin never lapses to
    # the baseline with the hot-water lease (null arms: Auto, and no pin).
    plan = SimpleNamespace(timestamps=[plan_step_start(now)], power_schedule=[2.0], room_temp_trajectory=[25.0],
                           solve_band=dict(planned_min_kw=0.5, planned_max_kw=3.0))
    fb = {"space_setpoint_power_feedback": True, "heat_pump_power_entity": "sensor.p",
          "space_setpoint_entity": "number.flow", "space_setpoint_unit": "flow"}
    arb = {}
    for mode in (MODE_AUTO, MODE_COMFORT, MODE_BOOST):
        c = _coord(mode, dhw=38.0, space_slots=[])
        c._current_action = act = c._fixed_mode_action() if mode != MODE_AUTO else {}
        inp = _replace(c.arbiter_inputs(), plan=plan, config={**c._config, **fb})
        c.hass.states._states["number.flow"] = FakeState("35", attributes={"min": 20.0, "max": 60.0, "step": 0.5})
        held = pump_arbiter.ArbiterState()
        lapsed = []
        for action in (act, {}):
            held.dhw_since = now - timedelta(hours=2)
            lapsed.append(pump_arbiter._leased(_replace(inp, action=action), held, "dhw", now))
        arb[mode] = (
            (pump_arbiter._flow_target(inp, "space", now) or 0.0) > (pump_arbiter._flow_target(inp, None, now) or 99.0),
            pump_arbiter._feedback_on(inp, "space", now, boost.BoostState()), *lapsed)
    R.check(
        "fixed_mode_manual_pins: the arbiter serves a pin on comfort's hold, outside the feedback loop and the lease",
        arb == {MODE_AUTO: (True, True, None, None), MODE_COMFORT: (False, False, "dhw", None),
                MODE_BOOST: (True, False, "dhw", None)},
        f"{arb!r}",
    )
    blind = _coord(MODE_COMFORT, space_slots=[])
    pins = blind._manual_override.judge_now(now, 0.25, [], False)
    R.check("fixed_mode_manual_pins: an unread room releases a space pin-off",
            pins.space is None and blind._manual_override.released_space == [{"step": 0, "reason": "safety"}],
            f"{pins!r}")

    # The power guard's floor hold reads the same tank rule: a combi store under
    # the temperature that delivers the tap minimum, a separate tank under it.
    holds = {}
    for combi, dhw in ((True, 45.0), (True, 60.0), (False, 42.0), (False, 41.0)):
        c = _coord(MODE_AUTO, dhw=dhw)
        if combi:
            c._thermal_params = _replace(c._thermal_params, **COMBI)
        holds[combi, dhw] = c._guard_floor_hold()
    R.check(
        "the power guard's floor hold judges a combi store against its delivered tap minimum",
        holds == {(True, 45.0): True, (True, 60.0): False, (False, 42.0): False, (False, 41.0): True},
        f"{holds!r}",
    )

    # Off mode: never runs heat pump and hides manual_plan.
    c_off = _coord(MODE_OFF, room=21.0, space_slots=[_slot(0, 1, base=now)])
    off_act = c_off._fixed_mode_action()
    R.check(
        "fixed_mode_manual_pins: off mode stays off and reports no active manual_plan",
        off_act["heat_pump_on"] is False and off_act["power"] == 0.0 and c_off._manual_plan_state() is None,
        f"act={off_act!r} state={c_off._manual_plan_state()!r}",
    )

    # Auto mode null control: preserves solve-recorded releases.
    c_auto = _coord(MODE_AUTO, room=21.0, space_slots=[])
    c_auto._manual_override.released_space = [{"step": 0, "reason": "safety"}]
    auto_st = c_auto._manual_plan_state()
    R.check(
        "fixed_mode_manual_pins: auto mode null control keeps solve-recorded releases",
        auto_st is not None and auto_st["released_space"] == [{"step": 0, "reason": "safety"}],
        f"auto_st={auto_st!r}",
    )


def test_pins_not_run(R: Results) -> None:
    """A step pinned on that the plan could not run is named on the override (D6-s4-01)."""
    from types import SimpleNamespace

    R.section("A pinned-on step that could not run is reported (D6-s4-01)")
    override = build_override(
        space_slots=[_slot(1, 2)], dhw_slots=[_slot(3, 4)], expires_at=START + timedelta(hours=20), now=START)
    space_on, dhw_on = list(range(4, 8)), list(range(12, 16))
    off = np.zeros(N, dtype=bool)
    off[4:6] = True
    capped = np.full(N, 9.0)
    capped[6] = 0.0
    rows, full = {}, {}
    for dhw in (True, False):
        bundle = _build_optimizer("winter_typical", "winter_cold", dhw=dhw)
        for name, limits in {
            "nothing in the way": {}, "space blocked": {"space_blocked": True},
            "quiet window": {"off_steps": off}, "power cap": {"power_caps_extra": capped},
        }.items():
            plan = _solve(bundle, **limits, **{
                f"{ch}_pins": np.array(override.channel_pins(chan, [START + timedelta(minutes=15 * i) for i in range(N)]))
                for ch, chan in (("space", CHANNEL_SPACE), ("dhw", CHANNEL_DHW)) if dhw or ch == "space"})
            _record_manual_release(plan, override)
            state = override.state_at(START, "optimize")
            rows[name, dhw] = (state["not_run_space"], state["not_run_dhw"])
            if dhw:
                full[name] = [i for i in dhw_on if plan.dhw_power_schedule[i] == 0.0]
    with_dhw = {k[0]: v for k, v in rows.items() if k[1]}
    R.check(
        "a mode block, a quiet window and a zero cap name exactly the pinned steps they emptied; no limit names none",
        with_dhw == {
            "nothing in the way": ([], full["nothing in the way"]), "space blocked": (space_on, full["space blocked"]),
            "quiet window": ([4, 5], full["quiet window"]), "power cap": ([6], full["power cap"])},
        repr(with_dhw),
    )
    R.check(
        "hot-water steps pinned on after the tank is full are named, the two that fill it are not",
        with_dhw["nothing in the way"][1] == dhw_on[2:],
        repr(with_dhw["nothing in the way"]),
    )
    R.check(
        "a house with no hot water names every hot-water step pinned on",
        all(v[1] == dhw_on for k, v in rows.items() if not k[1]) and rows["nothing in the way", False][0] == [],
        repr({k: v for k, v in rows.items() if not k[1]}),
    )
    space_kw, dhw_kw = np.zeros(N), np.zeros(N)
    space_kw[4:7], dhw_kw[4:6] = (0.08, 0.03, 0.08), 2.0
    override.record_solve(SimpleNamespace(
        manual_released_space=[], manual_released_dhw=[], timestamps=[START + timedelta(minutes=15 * i) for i in range(N)],
        power_schedule=space_kw.tolist(), dhw_power_schedule=dhw_kw.tolist()))
    R.check(
        "a small space step beside hot water heats, by the plan's own rule; under the channel's floor or alone it does not",
        override.not_run_space == [5, 6, 7], repr(override.not_run_space),
    )
    override.judge_now(START, 0.25, [(21.0, 19.0)], False)
    R.check(
        "comfort and boost carry no solve's not-run steps over, and the store never holds them",
        override.not_run_space == override.not_run_dhw == [] and "not_run_space" not in override.to_dict(),
        repr((override.not_run_space, override.not_run_dhw)),
    )


def test_expiry_shortened_is_said(R: Results) -> None:
    """An expiry past the window is shortened, and the caller is told (D6-s9-01)."""
    import logging

    from harness import FakeServiceCall
    from homeassistant.config_entries import ConfigEntryState
    from heatpump_optimizer import services

    R.section("A shortened expiry is reported to the caller (D6-s9-01)")
    now = dt_util.now()

    def _apply(hours):
        _reset_store_disk()
        coord = _mk_coordinator()
        entry = coord.config_entry
        entry.state, entry.runtime_data = ConfigEntryState.LOADED, coord
        if entry not in coord.hass.config_entries.entries:
            coord.hass.config_entries.entries.append(entry)
        data = {"space_slots": []}
        if hours is not None:
            data["expires_at"] = (now + timedelta(hours=hours)).isoformat()
        seen: list[str] = []
        handler = logging.Handler(logging.WARNING)
        handler.emit = lambda record: seen.append(record.getMessage())
        services._LOGGER.addHandler(handler)
        try:
            reply = asyncio.run(services.handle_apply_manual_plan(
                coord.hass, FakeServiceCall("heatpump_optimizer", "apply_manual_plan", data)))
        finally:
            services._LOGGER.removeHandler(handler)
        (summary,) = reply["applied"].values()
        return summary, [m for m in seen if "expires_at" in m]

    far, far_log = _apply(48)
    cap = (now + timedelta(hours=MANUAL_PLAN_WINDOW_HOURS)).isoformat()
    R.check(
        "48 h ahead is pinned for the window, and the response and one warning name both times",
        far["expires_at"] == cap and far.get("requested_expires_at") == (now + timedelta(hours=48)).isoformat()
        and len(far_log) == 1 and cap in far_log[0] and far["requested_expires_at"] in far_log[0],
        repr((far, far_log)),
    )
    for hours in (None, 6, MANUAL_PLAN_WINDOW_HOURS):
        kept, kept_log = _apply(hours)
        R.check(
            f"an expiry of {hours} h is inside the window: no requested time, no warning",
            "requested_expires_at" not in kept and not kept_log,
            repr((kept, kept_log)),
        )


def main() -> int:
    _dt_stub.freeze(_TEST_CLOCK)
    try:
        return _run()
    finally:
        _dt_stub.freeze(None)


def test_silent_ceiling_level(R: Results) -> None:
    """A silent ceiling refuses what is no share, and what an on/off pump cannot run at (D1-s3-09, D12-s3-03)."""
    from types import SimpleNamespace

    from homeassistant.util import dt as dt_util

    from heatpump_optimizer import plan_step, quiet_windows, silent_mode
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator

    t0 = datetime(2026, 1, 10, 6, 0, tzinfo=dt_util.DEFAULT_TIME_ZONE)
    bad = [(quiet_windows.silent_cap_kw({"silent_mode_power_fraction": v}, None, 5.0),
            silent_mode.compose(None, {"silent_mode_power_fraction": v, "silent_mode_windows": "00:00-23:59"},
                                t0, 4, 0.25, 5.0)) for v in (math.nan, math.inf, -math.inf, 10 ** 400)]
    good = quiet_windows.silent_cap_kw({"silent_mode_power_fraction": 0.7}, None, 5.0)
    R.check(
        "D1-s3-09: a share that is not a finite number caps nothing, in a quiet window and in the silent mode; "
        "null: 0.7 caps at 3.5",
        all(pair == (None, None) for pair in bad) and abs(good - 3.5) < 1e-9,
        f"{bad} {good}",
    )
    pump = {"silent_mode_power_fraction": 0.6, "heat_pump_capacity_limited_entity": "switch.quiet"}

    def composed(modulation: str, level_kw: float) -> tuple:
        got = quiet_windows.compose(
            None, {**pump, "quiet_silent_windows": "06:00-08:00", "compressor_modulation": modulation,
                   "heat_pump_min_power": level_kw},
            {"switch.quiet": FakeState("off")}.get, t0, 8, 0.25, 4.0)
        return (None if got.caps is None else sorted({round(float(v), 6) for v in got.caps}),
                bool((got.actions == quiet_windows.ACTION_SILENT).any()))

    silent = composed("on_off", 4.0), composed("modulating", 4.0), composed("on_off", 2.4)
    R.check(
        "D12-s3-03: a silent window whose 2.4 kW ceiling is under an on/off pump's 4 kW level caps no step, and "
        "stays a silent window; null: a modulating pump, or one that runs at 2.4 kW, is capped",
        silent == ((None, True), ([2.4], True), ([2.4], True)),
        f"{silent!r}",
    )

    def solved(modulation: str) -> list:
        """The first step's ceiling in the scheduled solve and in the what-if beside it."""
        horizon = SimpleNamespace(prices=np.ones(4), outdoor_temps=np.zeros(4), humidity=np.full(4, 80.0),
                                  series=lambda *a, **k: None)
        c = HeatPumpOptimizerCoordinator(FakeHass({"switch.quiet": FakeState("off")}), FakeEntry(data={
            **pump, "tibber_token": "x", "weather_entity": "weather.home", "compressor_modulation": modulation,
            "heat_pump_max_power": 4.0, "heat_pump_min_power": 3.9, "quiet_silent_windows": "00:00-23:59",
        }, entry_id=f"silent_{modulation}"))
        from heatpump_optimizer.coordinator import _capture_whatif
        record = c._solve_record(t0, horizon)
        config, params, state = c._solve_hubs(4, banded=False)
        whatif = c._whatif_solve({}, config, params, state, horizon, t0, False, _capture_whatif(c, horizon))[1]
        caps = [x.limits.power_caps_extra for x in (record.inputs, whatif)]
        return [None if v is None else round(float(v[0]), 6) for v in caps]

    both = solved("on_off"), solved("modulating")
    R.check(
        "D12-s3-03: neither the scheduled solve nor the what-if caps an on/off pump's silent window under its "
        "level; null: both cap a modulating pump's at 2.4 kW",
        both == ([None, None], [2.4, 2.4]),
        f"{both}",
    )
    plan = SimpleNamespace(timestamps=[t0 + timedelta(minutes=15 * i) for i in range(3)], optimal_setpoints=[20.0, 21.0])
    points = [plan_step.planned_value(plan, t0 + timedelta(minutes=m)) for m in (0, 15, 30, 60)]
    R.check(
        "a plan series shorter than its stamps answers None past its end; null: 20 and 21 inside it",
        points == [20.0, 21.0, None, None],
        f"{points}",
    )


def _run() -> int:
    R = Results("Manual plan override")
    test_parsing(R)
    test_channel_semantics(R)
    test_boundaries(R)
    test_serialization(R)
    test_pins_change_schedule(R)
    test_off_window_over_pins(R)
    test_legionella_outside_off_window(R)
    test_legionella_arms_a_solve_horizon_never_builds(R)
    test_quiet_window_arms(R)
    test_silent_ceiling_level(R)
    test_safety_release(R)
    test_naive_expiry(R)
    test_release_rule(R)
    test_release_is_the_run_up(R)
    test_release_leaves_room_for_a_faster_house(R)
    test_release_is_asked_with_its_margins(R)
    test_only_the_pin_module_reads_a_pin(R)
    test_give_up_is_per_channel(R)
    test_release_always_resolves(R)
    test_no_override_identical(R)
    test_coordinator(R)
    test_notify_blueprint_once_per_override(R)
    test_reload_handover_expiry(R)
    test_reload_handover_republish_ages(R)
    test_first_solve_marker(R)
    test_reads_publish_before_slow_solve(R)
    test_kernel_time_overflow_guards(R)
    test_fixed_modes(R)
    test_pins_not_run(R)
    test_expiry_shortened_is_said(R)
    return R.close("manual plan checks")


if __name__ == "__main__":
    sys.exit(main())
