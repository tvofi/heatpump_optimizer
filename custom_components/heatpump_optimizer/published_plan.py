"""The solved half of the published payload: what one plan looks like to an entity.

Pure: a plan, the running action and the few settings a view is drawn with come
in, a slice of the payload goes out. Nothing here reads the coordinator, so a
caller names every input a view stands on.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any, cast

import numpy as np

from . import heat_price
from .dhw_schedule import format_resolved_day_spec
from .payload import (
    CurrentAction,
    DhwPlan,
    PlanHorizon,
    PlanViews,
    SolvedSlice,
    SpaceForecastStep,
    SpacePlan,
)
from .plan_slots import paid_prices, plan_slots, price_basis, spend
from .thermal_model import ThermalModel, ThermalParameters, partload_factor, plan_step_runs

if TYPE_CHECKING:  # annotations alone: a plan is drawn without loading the solver
    from .accuracy import AccuracyTracker
    from .dhw_planner import DhwPlan as TankPlan
    from .optimizer import OptimizationResult


def plain_types(value: Any) -> Any:
    """Recursively convert numpy scalars/arrays into plain Python types.

    Entity attributes have to survive Home Assistant's JSON serialization, and
    orjson rejects numpy types such as ``float32``, ``int64`` and ``ndarray``.
    """
    t = type(value)
    if t is float or t is int or t is str or t is bool or value is None:
        return value
    if isinstance(value, dict):
        return {k: plain_types(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [plain_types(v) for v in value]
    if isinstance(value, np.ndarray):
        return [plain_types(v) for v in value.tolist()]
    if isinstance(value, np.generic):
        return value.item()
    return value


def dhw_confidence_band(
    accuracy: AccuracyTracker, dhw_temp: list[float | None], dt_hours: float
) -> tuple[list[float | None], list[float | None]]:
    """``dhw_temp`` ∓ the tank record's expected error, per step.

    ``None`` at every step until the record has actually scored a pair.
    ``sigma`` answers 0.0 with no evidence, and publishing
    ``dhw_temp ± 0`` would lay two dashed lines exactly on the curve —
    a fresh install claiming perfect foresight, which is the opposite
    of what the band is for. Nothing beats a lie here, so the card gets
    nulls and draws nothing at all.

    Step ``i`` holds trajectory index ``i + 1``, so its promise is
    ``(i + 1) * dt_hours`` ahead — the same lead convention
    the coordinator's ``_confidence_margins`` uses for the comfort floor, and the same one
    the promises were filed under.
    """
    n = len(dhw_temp)
    if not accuracy.has_lead_history():
        return [None] * n, [None] * n
    lo: list[float | None] = []
    hi: list[float | None] = []
    for i, value in enumerate(dhw_temp):
        if value is None:
            # A step past the end of the trajectory has no centre to
            # put a band around; nulls here break the dashed line
            # exactly where the solid one already ends.
            lo.append(None)
            hi.append(None)
            continue
        sigma = accuracy.sigma((i + 1) * dt_hours)
        # Two decimals, as `series()` rounds `dhw_temp` itself: the
        # band and the curve it brackets must not disagree in the
        # last digit.
        lo.append(round(float(value) - sigma, 2))
        hi.append(round(float(value) + sigma, 2))
    return lo, hi


def _zone_columns(result: OptimizationResult, column: Callable[[Any, int], list[Any]]) -> PlanHorizon:
    """Each zone group's planned air by step, ``column``'s way; no key without groups."""
    if not result.zone_temps:
        return {}
    return {"zone_temps": {
        group_id: [None if v is None else round(float(v), 2) for v in column(air, 1)]
        for group_id, air in result.zone_temps.items()}}


def plan_horizon(
    result: OptimizationResult, *, params: ThermalParameters, dt_hours: float, dhw_accuracy: AccuracyTracker,
    source_field: SpaceForecastStep, cooling: bool,
) -> PlanHorizon:
    """Every planned step once, as columns; no heat price while ``cooling`` (the pump's mode reads cooling)."""
    n = len(result.timestamps)
    if not n:
        return {}

    def column(values: Any, offset: int = 0, fill: Any = None) -> list[Any]:
        flat = values[offset:offset + n] if values is not None and len(values) else []  # one flat run: no recursion a value
        have = flat.tolist() if isinstance(flat, np.ndarray) else [v.item() if isinstance(v, np.generic) else v for v in flat]
        return have + [fill] * (n - len(have))

    zones = result.zone_trajectories(params.two_zone_enabled)
    dhw_temp = column(result.dhw_temp_trajectory, 1)
    lo, hi = dhw_confidence_band(dhw_accuracy, [None if v is None else round(float(v), 2) for v in dhw_temp], dt_hours)
    space_heat, dhw_heat = (
        heat_price.heat_prices(result.prices, cops(result, params, partload_factor), n, cooling)
        for cops in (heat_price.space_heat_cops, heat_price.dhw_heat_cops))
    # Trajectories carry the initial state at index 0: step i's value is at i + 1.
    horizon: PlanHorizon = {
        "t": [ts.isoformat() for ts in result.timestamps],
        # As far as every series the ``schedule`` rows draw on reaches; one the plan lacks does not shorten them.
        "schedule_steps": min(n, len(result.power_schedule), len(result.optimal_setpoints), len(result.prices), *(
            len(run) - 1 for run in (result.room_temp_trajectory, *(zones or ())) ), len(result.solar_gain_trajectory or result.timestamps)),
        "price": column(result.prices),
        # Whether a step rests on published market data or on the learned diurnal prior.
        "price_known": [bool(v) for v in column(result.price_known, fill=True)],
        "outdoor": [None if v is None else round(float(v), 2) for v in column(result.outdoor_temps)],
        "space_power": column(result.power_schedule),
        "dhw_power": column(result.dhw_power_schedule),
        "setpoint": column(result.optimal_setpoints),
        "room": column(result.room_temp_trajectory, 1),
        "upper": column(zones[0] if zones is not None else None, 1),
        "lower": column(zones[1] if zones is not None else None, 1),
        "solar_gain": column(result.solar_gain_trajectory, fill=0.0),
        "displace": column(result.displace_schedule, fill=0.0),
        "heat_pump_on": [i < len(result.power_schedule) and plan_step_runs(result, i) for i in range(n)],
        "dhw_temp": dhw_temp,
        "dhw_temp_lo": lo,
        "dhw_temp_hi": hi,
        "space_reason": column(result.space_reasons),
        "dhw_reason": column(result.dhw_reasons),
        "pv_surplus": column(result.pv_surplus),
        "space_heat_price": space_heat,
        "dhw_heat_price": dhw_heat,
    }
    if "heat_source_price" in source_field:
        horizon["heat_source_price"] = source_field["heat_source_price"]
    horizon.update(_zone_columns(result, column))
    return horizon


def plan_views(h: PlanHorizon, result: OptimizationResult, *, active: tuple[bool, bool], dt_hours: float) -> PlanViews:
    """The two plans' slots and totals; ``active_now`` is ``active``'s (space, hot water). Rows: ``plan_rows``."""
    if not h:
        return {"space_plan": {}, "dhw_plan": {}}

    # Money and energy come from the unrounded plan; only published figures round.
    space, dhw = ([0.0 if v is None else v for v in h[key]] for key in ("space_power", "dhw_power"))
    paid = paid_prices(result)
    paid += [0.0] * (len(space) - len(paid))

    def view(own: list[float], other: list[float], reasons: Any, now: bool) -> dict[str, Any]:
        return {
            "slots": plan_slots(result.timestamps, own, paid, dt_hours, reasons=reasons, other_powers=other),
            "total_energy_kwh": round(sum(own) * dt_hours, 2),
            "total_cost": round(spend(own, paid, dt_hours), 2),
            "active_now": now,
        }

    space_plan = cast(SpacePlan, {**view(space, dhw, result.space_reasons, active[0]), **price_basis(result)})
    # Only when a hold schedule was adopted (smart_write): absent otherwise.
    if result.valve_target_schedule:
        space_plan["valve_target_schedule"] = [round(v, 1) for v in result.valve_target_schedule]
    return {"space_plan": space_plan, "dhw_plan": cast(DhwPlan, view(dhw, space, result.dhw_reasons, active[1]))}


def _resolved_windows(params: ThermalParameters) -> dict[str, Any]:
    """The resolved day-aware spec for ``predictive_info``, or nothing.

    #1260: present ONLY when a per-day override is in force, so the payload
    is byte-for-byte what it was before the feature otherwise and the card
    keeps reading the configured spec. Holiday windows stay out -- they
    resolve by date, this grammar by weekday, and the card's band reads the
    weekday schedule today too.
    """
    if not params.dhw_day_windows:
        return {}
    return {
        "dhw_windows_resolved": format_resolved_day_spec(
            params.dhw_weekly_windows,
            params.dhw_windows,
            params.dhw_day_windows,
        )
    }


def dhw_plan_info(
    model: ThermalModel, plan: TankPlan, schedule: np.ndarray, step_hours: Any, dt_hours: float,
) -> dict[str, Any]:
    """What ``predictive_info`` says of the hot water: ``plan``'s requirement, and the ``schedule`` that ships."""
    params, in_window, heats = model.params, plan.in_window, schedule > 0.1
    hours, n_steps = np.asarray(step_hours), len(in_window)
    # Which hours the learned profile still considers high-usage (restricted to the configured windows).
    usage = np.array([model.dhw_usage_intensity(h) for h in step_hours])
    high_usage = in_window & (usage >= max(1.0, float(np.percentile(usage, 70))))
    return {
        "dhw_peak_usage_hours": (hours[high_usage][:24].astype(int) % 24).tolist(),
        "dhw_preheat_lead_hours": round(plan.max_lead_hours, 2),
        "dhw_min_temperature": float(params.dhw_min_temp),
        "dhw_target_temperature": float(params.dhw_tank_setpoint),
        "dhw_usage_intensity_now": float(usage[0]) if len(usage) else 1.0,
        "dhw_windows": plan.windows_text,
        **_resolved_windows(params),
        "dhw_in_demand_window": bool(in_window[0]) if n_steps else False,
        "dhw_next_window_in_hours": plan.next_window_in_hours,
        "dhw_required_temperature_now": (
            float(max(plan.floor_temps[0], plan.ready_temps[0])) if n_steps else float(params.dhw_min_temp)),
        "dhw_idle_min_temperature": float(params.dhw_idle_min_temp),
        "dhw_legionella_due": plan.legionella_due,
        "dhw_legionella_step_hour": plan.legionella_hour,
        "dhw_planned_heating_hours": [round(float(h), 2) for h in hours[heats][:48].tolist()],
        # Hours of planned heating that happen ahead of a demand
        # window rather than inside it — the visible sign that the
        # tank is being charged when electricity is cheap.
        "dhw_preheat_hours": round(float(np.sum(heats & ~in_window) * dt_hours), 2),
        "dhw_cooling_rate": round(float(params.dhw_cooling_rate), 3),
        "dhw_hold_hours": round(float(model.dhw_hold_hours()), 1),
    }


def solved_payload(
    result: OptimizationResult, current_action: CurrentAction, *, active: tuple[bool, bool], params: ThermalParameters,
    dt_hours: float, dhw_accuracy: AccuracyTracker, source_field: SpaceForecastStep, cooling: bool, refused: str = "",
) -> SolvedSlice:
    """The solved half of the entity payload, as the assembler's slice.

    Split out of ``_build_data_dict`` so the assembler stays a facade over
    the subsystem views; every key here is read off ``result`` or off one
    of the values passed in.
    """
    horizon = plan_horizon(
        result, params=params, dt_hours=dt_hours, dhw_accuracy=dhw_accuracy, source_field=source_field, cooling=cooling)
    views = plan_views(horizon, result, active=active, dt_hours=dt_hours)
    data: SolvedSlice = {
        "predicted_cost": result.predicted_cost,
        "baseline_cost": result.baseline_cost,
        "predicted_savings": result.predicted_savings,
        "savings_percentage": result.savings_percentage,
        "deferred_energy_cost": result.deferred_energy_cost,
        "optimization_status": result.status,
        "solve_time_ms": result.solve_time_ms,
        "plan_shortened": bool(result.work_dropped),
        "plan_shortened_refused": refused or None,
        "dhw_heating_cost": result.dhw_heating_cost,
        "dhw_heating_active": current_action.get("dhw_heating_active", False),
        # Predictive info. Numpy scalars are converted to plain
        # Python types because these values end up in entity
        # attributes, which Home Assistant must serialize.
        "predictive_info": plain_types(result.predictive_info),
        # Grid-cost and provenance figures (items 7, 8, 10, 9)
        "projected_peak_kw": result.projected_peak_kw,
        "projected_peak_cost": result.peak_cost,
        "compressor_starts": result.compressor_starts,
        "pv_self_consumed_kwh": result.pv_self_consumed_kwh,
        "plan_price_known": result.price_known,
        "space_plan": views["space_plan"],
        "dhw_plan": views["dhw_plan"],
        "horizon": horizon,
    }
    # The why-now drivers of the step the action came from; absent when the
    # action carries none, which the card reads as "no data".
    if "why_now" in current_action:
        data["why_now"] = current_action["why_now"]
    return data


def unsolved_payload(current_action: CurrentAction, refused: str = "") -> SolvedSlice:
    """The not-run half: every solved key present and inert.

    The payload keys are frozen, so a solve that never ran publishes the
    same key set rather than a shorter one — an entity reading ``data``
    never has to test for a missing key. Hot water's flag is the running
    action's, as in the solved half: a boost runs without a plan.
    """
    return {
        "predicted_cost": None,
        "baseline_cost": None,
        "predicted_savings": None,
        "savings_percentage": None,
        "deferred_energy_cost": None,
        "optimization_status": "not_run",
        "solve_time_ms": 0,
        "plan_shortened": False,
        "plan_shortened_refused": refused or None,
        "dhw_heating_cost": 0.0,
        "dhw_heating_active": current_action.get("dhw_heating_active", False),
        "predictive_info": {},
        "horizon": {},
        "space_plan": {},
        "dhw_plan": {},
        "projected_peak_kw": 0.0,
        "projected_peak_cost": 0.0,
        "compressor_starts": 0,
        "pv_self_consumed_kwh": 0.0,
        "plan_price_known": [],
    }
