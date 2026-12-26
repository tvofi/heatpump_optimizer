"""The what-if's own state and arithmetic, off the coordinator (#2257).

``async_simulate`` prices a hypothetical configuration against the plan in
force. What it owns besides the solves is here.

THE SCRATCH COPIES. A what-if never writes the configuration it reads:
``scratch_copies`` deep-copies the solve's configuration and parameters and
applies the overrides to the copies (#240), refusing a spelling it cannot
parse before any solve starts.

THE USER'S SLOT. A solve is seconds of CPU, so user callers get one start
per ``SIMULATE_MIN_INTERVAL_SECONDS`` and the answer of the last one in
between. Background callers neither read nor write the slot or that answer.

THE STEADY FIGURE. The plan's spend from the measured house carries a one-off:
the coast a cooler schedule starts with, the heat-up a warmer one does, and a
month multiplies it by every horizon. The monthly figure the panel, the cap
tile and the fuse advisor read carries none, in one of two ways. An ask that
moves a comfort target (``schedule_days``) is priced with no further solve,
by ``price_tiles.schedule_figure``: two plans' money read such an ask against
its own sign. Any other ask is THE STEADY PAIR: two more solves, the live
configuration and the what-if one, each from a start held at its own schedule
(``SolveInputs.held_start``). The live side depends on nothing the what-if
overrides, so it is kept, one slot, for the next what-if against the same
plan whose live side builds the same solve (``job_key``). A pair that fails leaves
the answer without the figure and the slot as it was: no caller falls back
to a figure that prices something else.

THE REFERENCE DAY. ``schedule_figure``'s energy is
``HeatPumpOptimizer.reference_day``'s, and three things would otherwise ride
in it beside the schedule. The start: each day's thermostat loop runs twice
and the second pass, started where the first ended, is the one counted, so
the day is one of an unbroken run of such days and neither a coast nor a
heat-up. The hour's weather: a day-window change moves heat across the
window's edge, and priced in each hour's own weather the difference carried
two days' COP and read against the change, so every series is its mean over
the horizon's first day. The weekday: a schedule with weekend temperatures
holds other setpoints from Friday night on, so one day's energy moved with
the day asked on and a weekend ask moved no setpoint on a Monday; the seven
days from the horizon's start are each priced, one pair of passes per
distinct day, and averaged. Two passes settle what the setpoints hold. They
do not settle a store no setpoint holds (a two-zone house's buffer without a
valve keeps a few tenths a month of the measured tank), nor a thermostat that
never reaches its setpoint, whose days tie
(``dev/audit/harnesses/r10_advisor_steady_seams.py``, arm ``fields``).

The state lives in a per-coordinator side table (``boost.py``'s discipline),
so the coordinator class holds no state it never computes with.
"""
from __future__ import annotations

import copy
import hashlib
import logging
import pickle
from collections.abc import Awaitable, Callable, Mapping
from dataclasses import dataclass, field, replace
from datetime import datetime
from typing import Any, NoReturn
from weakref import WeakKeyDictionary

import numpy as np

from .const import (
    MOLD_SURFACE_RH_LIMIT,
    SIMULATE_MIN_INTERVAL_SECONDS,
)
from .dhw_schedule import DHWWindowError, parse_weekly_windows, parse_windows
from .drift import utc_elapsed_seconds
from .payload import FuseAdvisor
from .plan_slots import plan_slots
from .quiet_windows import state_snapshot
from .thermal_model import WeatherSeries, mold_safe_room_floor

_LOGGER = logging.getLogger(__name__)

#: The answer's steady figure; absent when the pair did not run or failed.
STEADY_KEY = "monthly_steady_cost_delta"

# The what-if's override spelling: config fields by cast (the schedule
# hours are integers because they index hours), and the parameter fields
# whose scratch name differs from the override key.
OVERRIDE_CONFIG_CASTS: tuple[tuple[str, Any], ...] = (
    ("target_temp", float),
    ("min_temp", float),
    ("max_temp", float),
    ("comfort_temp_day", float),
    ("comfort_temp_night", float),
    ("comfort_temp_day_weekend", float),
    ("comfort_temp_night_weekend", float),
    ("holiday_comfort_day", float),
    ("holiday_comfort_night", float),
    ("comfort_weight", float),
    ("day_start_hour", int),
    ("day_end_hour", int),
)
OVERRIDE_PARAM_FIELDS: tuple[tuple[str, str], ...] = (
    ("max_temp", "comfort_ceiling"),
    ("dhw_setpoint", "dhw_setpoint"),
    ("dhw_min_temperature", "dhw_min_temp"),
)


class Refused(ValueError):
    """An override the what-if cannot price; its text is the answer's error.

    ``detail`` rides beside it in the answer: for a window spec, the rule it
    broke and the part of the user's text that broke it (``error_reason``,
    ``error_token``), which the service words in the user's language.
    """

    def __init__(self, message: str, detail: Mapping[str, str] | None = None) -> None:
        super().__init__(message)
        self.detail = dict(detail or {})


def scratch_copies(config: Any, params: Any, overrides: Mapping[str, Any]) -> tuple[Any, Any]:
    """Private copies of ``config`` and ``params`` with ``overrides`` applied.

    #240: ``replace`` copies scalars and shares the rest by reference, so the
    what-if carried the LIVE learner, draw pattern and windows into the
    executor, where ``observe`` could write them mid-solve. Hence deep copies.
    """
    scratch_config = copy.deepcopy(config)
    for key, cast in OVERRIDE_CONFIG_CASTS:
        if key in overrides:
            setattr(scratch_config, key, cast(overrides[key]))
    scratch_params = copy.deepcopy(params)
    # max_temp reaches the model's comfort ceiling: the valve's default
    # target follows it, so a simulated ceiling change moves both.
    for key, attr in OVERRIDE_PARAM_FIELDS:
        if key in overrides:
            setattr(scratch_params, attr, float(overrides[key]))
    if "dhw_windows" in overrides:
        spec = str(overrides["dhw_windows"]).strip()
        if not spec:
            # An explicitly empty schedule means "no demand windows", which
            # is a legitimate thing to simulate: it is what the plan looks
            # like with hot water availability unconstrained.
            scratch_params.dhw_windows = []
            scratch_params.dhw_weekly_windows = None
        else:
            try:
                scratch_params.dhw_windows = parse_windows(spec)
                scratch_params.dhw_weekly_windows = parse_weekly_windows(spec)
            except DHWWindowError as err:
                raise Refused(
                    f"invalid_windows: {err}",
                    {"error_reason": err.reason, "error_token": err.token},
                ) from err
    return scratch_config, scratch_params


@dataclass
class WhatIfState:
    """One coordinator's what-if state: the user's slot and the kept live side."""

    #: When the last user what-if started a solve.
    last_at: datetime | None = None
    #: That what-if's answer, returned while the slot is spent.
    answer: dict[str, Any] = field(default_factory=dict)
    #: The kept live steady solve: what it was solved against, and its result.
    live_steady: tuple[Any, bytes, Any] | None = None


_STATES: WeakKeyDictionary[Any, WhatIfState] = WeakKeyDictionary()


def state_for(owner: Any) -> WhatIfState:
    """``owner``'s what-if state, created on first use."""
    return _STATES.setdefault(owner, WhatIfState())


def limited_answer(held: WhatIfState, now: datetime) -> dict[str, Any] | None:
    """The last answer, marked, while the user's slot is spent; else None."""
    if (
        held.last_at is not None
        and utc_elapsed_seconds(now, held.last_at)
        < SIMULATE_MIN_INTERVAL_SECONDS
    ):
        return {
            **held.answer,
            "rate_limited": True,
        }
    return None


def slot_counts(simulated: Any, dt_hours: float) -> dict[str, int]:
    """How many runs each channel of the simulated plan has, as the plan view cuts them."""
    space, dhw = list(simulated.power_schedule), list(simulated.dhw_power_schedule or [])
    prices = list(simulated.prices)
    return {
        "dhw_slots": len(plan_slots(simulated.timestamps, dhw, prices, dt_hours, other_powers=space)),
        "space_slots": len(plan_slots(simulated.timestamps, space, prices, dt_hours, other_powers=dhw)),
    }


class _ReferencePriced(Exception):
    """Carries the reference's cost out of ``optimize``."""


def _price_reference(optimizer: Any, h: Any, planner: Any) -> NoReturn:
    """The thermostat's cost over the horizon ``h``, as both of the solve's paths price it; ``planner`` None where the house heats no water."""
    power, _end = optimizer._compute_baseline_power(WeatherSeries.from_horizon(h), h.initial_state, h.dt, h.comfort_targets)
    paid, none = optimizer._solve_objectives(h)[3], np.zeros(h.n_steps)
    raise _ReferencePriced(float(paid(power)) if planner is None else planner._baseline_dhw_economics(
        h.outdoor_temps, h.n_steps, optimizer.model.params.dhw_setpoint, paid, power, none, none, h.humidity)[1])


def reference_cost(optimizer: Any, inputs: Any) -> float:
    """``optimize(inputs=inputs).baseline_cost``, without the solve: all a degree tile reads of one.

    The descent is all but a hundredth of that solve, and can be several plans long
    (``dev/audit/harnesses/r12_whatif_fit.py``), so a slow machine asks this.
    """
    try:
        optimizer.optimize(inputs=replace(inputs, instead=_price_reference))
    except _ReferencePriced as priced:
        return float(priced.args[0])
    raise RuntimeError("the solve ended before its reference was priced")


def fuse_advice_stands(advice: Mapping[str, Any], at: datetime | None, now: datetime) -> bool:
    """Whether what the fuse advisor was told ``at`` still stands: asked this month and this week, or within a day where the ask failed."""
    days = 1 if "error" in advice else 7
    return at is not None and (at.year, at.month) == (now.year, now.month) and utc_elapsed_seconds(now, at) < days * 24 * 3600.0


def fuse_advice(answer: Mapping[str, Any], month: str, fuse_a: float, candidate_a: float, candidate_kw: float) -> FuseAdvisor:
    """The fuse advisor's verdict on ``candidate_a``, from the what-if solved under its cap."""
    breach = float(answer.get("power_cap_breach_c") or 0.0)
    # Blame the cap only for extra cold vs the uncapped baseline.
    base_cold, sim_cold = answer.get("baseline_min_room_temperature"), answer.get("min_room_temperature")
    if base_cold is not None and sim_cold is not None:
        breach = max(0.0, min(breach, float(base_cold) - float(sim_cold)))
    return {
        "month": month,
        "current_fuse_a": int(fuse_a),
        "candidate_fuse_a": int(candidate_a),
        "candidate_kw": round(candidate_kw, 2),
        "feasible": breach <= 0.05,
        "comfort_shortfall_c": round(breach, 2),
        "worst_margin_kw": round(candidate_kw - float(answer.get("projected_peak_kw") or 0.0), 2),
        "cost_delta_sek_month": answer.get(STEADY_KEY),
    }


def reference_days(live: tuple[Any, Any], sim: tuple[Any, Any]) -> tuple[Any, Any]:
    """Each side's ``reference_day``: its setpoints over the week ahead and its day energy.

    Each side is an unsolved optimizer and its inputs, built at one instant
    from one set of arrays. Model work, shipped off the loop (P10, D9-s1-04).
    """
    return tuple(o.reference_day(i) for o, i in (live, sim))


def schedule_days(live: tuple[Any, Any], sim: tuple[Any, Any]) -> tuple[float, float] | None:
    """The live and the what-if side's day energy when the ask moves a comfort target; else None.

    ``live`` and ``sim`` are each side's ``reference_day``: the setpoints a
    thermostat holds over the week ahead and the energy it draws holding them
    on its average day. The branch is taken on
    the setpoints, element by element, never on the energies: two schedules
    a thermostat cannot tell apart (held at the pump's maximum both ways) are
    still a schedule ask, whose figure is then 0, and an ask that moves no
    setpoint reads the pair whatever its energies.
    """
    (live_targets, live_kwh), (sim_targets, sim_kwh) = live, sim
    return None if live_targets == sim_targets else (live_kwh, sim_kwh)


def job_key(job: tuple[Any, Any]) -> bytes | None:
    """A digest of a built solve: its optimizer and its inputs; None when it cannot be taken.

    The solve is a function of these two objects, which the process worker
    receives as a pickle, so equal digests are equal solves. No input is
    listed here, so none can be left out (#4479). Two equal jobs may still
    pickle apart (a filled cache field): that costs a solve, never a figure.
    """
    try:
        blob = pickle.dumps(job, pickle.HIGHEST_PROTOCOL)
    except (pickle.PicklingError, TypeError, AttributeError) as err:  # what an unpicklable member raises
        _LOGGER.debug("What-if live solve has no key, so it is not kept: %s", err)
        return None
    return hashlib.sha256(blob).digest()


def _can_bind(overrides: Mapping[str, Any], pump_max_kw: float) -> dict[str, Any]:
    """``overrides`` without a power cap the pump cannot reach: the solver's bound is the lower of the two, so its problem is the one without it."""
    return {k: v for k, v in overrides.items() if k != "power_cap_kw" or float(v) < pump_max_kw}


def unreached_cap(cap_kw: float, plan: Any, pump_max_kw: float) -> dict[str, Any] | None:
    """What ``fuse_advice`` reads of a what-if under ``cap_kw``, off the live ``plan`` where the pump cannot reach the cap; else None.

    Such a cap leaves the solver's problem as it is (``_can_bind``), so the plan
    under it is the plan in hand: no breach, the same peak and no cost.
    """
    asked = {"power_cap_kw": cap_kw}
    if plan is None or _can_bind(asked, pump_max_kw):
        return None
    return {"overrides": asked, "projected_peak_kw": plan.projected_peak_kw, STEADY_KEY: 0.0}


async def steady_pair(
    held: WhatIfState, anchor: Any, make_job: Callable[[Mapping[str, Any]], tuple[Any, Any]],
    solve: Callable[[tuple[Any, Any]], Awaitable[Any]], overrides: Mapping[str, Any],
) -> tuple[Any, Any] | None:
    """The live and the what-if plan from held starts, live first; None when either fails.

    ``make_job`` makes the held-start job of the overrides it is handed, on an
    optimizer of its own, and ``solve`` runs one. The live side is reused when
    the kept one was solved against this very ``anchor`` (the plan object, or
    the background caller's record: identity, never equality, a re-solve hands
    out a new one) from a job of equal ``job_key``. A job without a key is
    never kept, and nothing is kept from a pair that failed.
    An ask that cannot change the solver's problem is the live side itself (``_can_bind``).
    """
    kept = held.live_steady
    try:
        job = make_job({})
        key = job_key(job)
        if kept is not None and kept[0] is anchor and kept[1] == key:
            live = kept[2]
        else:
            live = await solve(job)
        asked = _can_bind(overrides, job[0].model.params.max_electrical_power)
        sim = await solve(make_job(asked)) if asked else live
    except Exception as err:  # noqa: BLE001 - the figure is dropped, the answer stands
        _LOGGER.debug("What-if steady pair failed: %s", err)
        return None
    held.live_steady = None if key is None else (anchor, key, live)
    return live, sim


def mold_floors_for(outdoor: np.ndarray, rh: float | None, room: float | None, frsi: float) -> np.ndarray | None:
    """Uncapped per-step room floor keeping every surface under mold RH (#54, #4479)."""
    if rh is None or room is None or not np.isfinite(room):
        return None
    return np.array(
        [mold_safe_room_floor(float(room), rh, float(t), frsi, MOLD_SURFACE_RH_LIMIT) for t in outdoor],
        dtype=float,
    )


@dataclass(frozen=True)
class WhatIfSnapshot:
    """Loop-side live inputs captured once per ``async_simulate`` call (#4479)."""

    config_raw: dict[str, Any]
    dt_hours: float
    horizon_hours: float
    optimizer_active: bool
    quiet_states: dict[str, Any]
    source: dict[str, Any] | None
    solved_charge: bool
    solved_running: bool
    draw: Any
    lift: Any
    margins: Any
    mold_floors: np.ndarray | None
    space_blocked: bool
    dhw_blocked: bool
    #: The configured comfort target, which no away setback lowers, °C.
    configured_c: float
    #: The target of the solve a background ask moves its own from; None for the card, whose ask is the target itself.
    moved_from_c: float | None
    #: When it was taken: a solve built from it later judges the age of ``quiet_states`` at this instant. None: at its own.
    taken_at: datetime | None = None

    def capped_mold_floors(self, target_cap: float) -> np.ndarray | None:
        return None if self.mold_floors is None else np.asarray(np.minimum(self.mold_floors, float(target_cap)))

    def mold_cap_c(self, overrides: Mapping[str, Any]) -> float:
        """Where the ask caps its mold floor, °C: at the configured target like the live plan, at the
        target it asks for, or as far from the configured one as a degree tile moved its solve's."""
        if (asked := overrides.get("target_temp")) is None:
            return self.configured_c
        return float(asked) if self.moved_from_c is None else self.configured_c + float(asked) - self.moved_from_c


def build_snapshot(
    config: Any, opt_config: Any, outdoor: np.ndarray, get_state: Callable[[str], Any],
    source: dict[str, Any] | None, draw: Any, lift: Any, margins: Any,
    mold: tuple[float | None, float | None, float | None],
    flags: tuple[bool, bool, bool, bool, bool],
) -> WhatIfSnapshot:
    """Assemble one call's ``WhatIfSnapshot`` from values read on the loop (#4479); ``mold``: humidity, room, ``moved_from_c``."""
    cfg = dict(config)
    mf = mold_floors_for(outdoor, mold[0], mold[1], config.thermal_bridge_frsi) if config.mold_guard_enabled else None
    optimizer_active, space_blocked, dhw_blocked, solved_charge, solved_running = flags
    return WhatIfSnapshot(
        cfg, opt_config.dt_hours, opt_config.horizon_hours, optimizer_active, state_snapshot(cfg, get_state),
        source, solved_charge, solved_running, copy.deepcopy(draw), lift, margins, mf,
        space_blocked, dhw_blocked, config.target_temperature, mold[2],
    )

