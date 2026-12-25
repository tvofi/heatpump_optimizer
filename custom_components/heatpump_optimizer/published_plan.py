"""The solved half of the published payload: what one plan looks like to an entity.

Pure: a plan, the running action and the few settings a view is drawn with come
in, a slice of the payload goes out. Nothing here reads the coordinator, so a
caller names every input a view stands on.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import numpy as np

from . import heat_price
from .payload import (
    CurrentAction,
    DhwForecastStep,
    DhwScheduleStep,
    PlanViews,
    SolvedSlice,
    SpaceForecastStep,
    SpacePlan,
)
from .plan_slots import paid_prices, plan_slots, price_basis, spend
from .thermal_model import ThermalParameters, partload_factor, plan_step_runs

if TYPE_CHECKING:  # annotations alone: a plan is drawn without loading the solver
    from .accuracy import AccuracyTracker
    from .optimizer import OptimizationResult


def plain_types(value: Any) -> Any:
    """Recursively convert numpy scalars/arrays into plain Python types.

    Entity attributes have to survive Home Assistant's JSON serialization, and
    orjson rejects numpy types such as ``float32``, ``int64`` and ``ndarray``.
    """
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


def plan_views(
    result: OptimizationResult, *, active: tuple[bool, bool], params: ThermalParameters, dt_hours: float,
    dhw_accuracy: AccuracyTracker, source_field: SpaceForecastStep, cooling: bool,
) -> PlanViews:
    """Full-resolution space heating and DHW plans for the plan sensors; ``active_now`` is ``active``'s (space, hot water),
    and no row carries a heat price while ``cooling`` (the pump's mode reads cooling).

    Same horizon as ``schedule`` / ``dhw_schedule`` (those keys used to
    stop at 24 steps / 6 h). Charting the plan needs slots and a
    full-horizon forecast, which those keys do not group.
    The legacy sensors still publish the raw step list, not the slots.
    """
    timestamps = result.timestamps
    n = len(timestamps)
    if not n:
        return {"space_plan": {}, "dhw_plan": {}}

    def series(values: Any, offset: int = 0, fill: float | None = None) -> list[float | None]:
        out: list[float | None] = []
        for i in range(n):
            idx = i + offset
            if values and idx < len(values):
                out.append(round(float(values[idx]), 2))
            else:
                out.append(fill)
        return out

    prices = series(result.prices)
    outdoor = series(result.outdoor_temps)
    space_power = series(result.power_schedule)
    # Trajectories carry the initial state at index 0, so the value that
    # belongs to step i is at i + 1.
    room = series(result.room_temp_trajectory, offset=1)
    zones = result.zone_trajectories(params.two_zone_enabled)
    upper = series(zones[0], offset=1) if zones is not None else [None] * n
    lower = series(zones[1], offset=1) if zones is not None else [None] * n
    dhw_power = series(result.dhw_power_schedule)
    dhw_temp = series(result.dhw_temp_trajectory, offset=1)
    # v5.2.0: how far the tank curve has historically been out, at each
    # step's own distance ahead. Deliberately NOT the same kind of thing
    # as the room's `upper`/`lower`, which are two real predicted floor
    # temperatures — this is an expected-error envelope, and the card
    # labels the two differently for exactly that reason.
    dhw_temp_lo, dhw_temp_hi = dhw_confidence_band(dhw_accuracy, dhw_temp, dt_hours)

    # Money and energy come from the unrounded plan; only published figures round.
    paid = paid_prices(result)
    raw_space = list(result.power_schedule[:n])
    raw_dhw = list(result.dhw_power_schedule[:n])
    for short in (paid, raw_space, raw_dhw):
        short += [0.0] * (n - len(short))

    space_slots = plan_slots(
        timestamps,
        raw_space,
        paid,
        dt_hours,
        reasons=result.space_reasons,
        other_powers=raw_dhw,
    )
    dhw_slots = plan_slots(
        timestamps,
        raw_dhw,
        paid,
        dt_hours,
        reasons=result.dhw_reasons,
        other_powers=raw_space,
    )

    def padded(values: Any, fill: Any = None) -> list[Any]:
        kept = list(values[:n]) if values else []
        return kept + [fill] * (n - len(kept))

    stamps = [ts.isoformat() for ts in timestamps]
    known = [bool(v) for v in padded(result.price_known, True)]
    space_reasons, dhw_reasons, surplus = padded(result.space_reasons), padded(result.dhw_reasons), padded(result.pv_surplus)
    space_heat, dhw_heat = [heat_price.heat_prices(result.prices, cops(result, params, partload_factor), n, cooling)
                            for cops in (heat_price.space_heat_cops, heat_price.dhw_heat_cops)]
    space_forecast: list[SpaceForecastStep] = [
        {
            "t": stamps[i],
            "price": prices[i],
            # Marks where the plan rests on the learned diurnal prior
            # rather than on published market data.
            "price_known": known[i],
            "outdoor": outdoor[i],
            "space_power": space_power[i],
            "room": room[i],
            "upper": upper[i],
            "lower": lower[i],
            "reason": space_reasons[i],
            "pv_surplus": surplus[i],
            "heat_price": space_heat[i],
            **source_field,
        }
        for i in range(n)
    ]
    dhw_forecast: list[DhwForecastStep] = [
        {
            "t": stamps[i],
            "price": prices[i],
            "price_known": known[i],
            "outdoor": outdoor[i],
            "dhw_power": dhw_power[i],
            "dhw_temp": dhw_temp[i],
            "dhw_temp_lo": dhw_temp_lo[i],
            "dhw_temp_hi": dhw_temp_hi[i],
            "reason": dhw_reasons[i],
            "heat_price": dhw_heat[i],
        }
        for i in range(n)
    ]

    space_plan: SpacePlan = {
        "forecast": space_forecast,
        "slots": space_slots,
        "total_energy_kwh": round(sum(raw_space) * dt_hours, 2),
        "total_cost": round(spend(raw_space, paid, dt_hours), 2), **price_basis(result),
        "active_now": active[0],
    }
    # Only when a hold schedule was adopted (smart_write), so every
    # existing capture of the plan view stays byte-for-byte identical.
    if result.valve_target_schedule:
        space_plan["valve_target_schedule"] = [
            round(v, 1) for v in result.valve_target_schedule
        ]
    return {
        "space_plan": space_plan,
        "dhw_plan": {
            "forecast": dhw_forecast,
            "slots": dhw_slots,
            "total_energy_kwh": round(sum(raw_dhw) * dt_hours, 2),
            "total_cost": round(spend(raw_dhw, paid, dt_hours), 2),
            "active_now": active[1],
        },
    }


def solved_payload(
    result: OptimizationResult, current_action: CurrentAction, *, active: tuple[bool, bool], params: ThermalParameters,
    dt_hours: float, dhw_accuracy: AccuracyTracker, source_field: SpaceForecastStep, cooling: bool,
) -> SolvedSlice:
    """The solved half of the entity payload, as the assembler's slice.

    Split out of ``_build_data_dict`` so the assembler stays a facade over
    the subsystem views; every key here is read off ``result`` or off one
    of the values passed in. A row carries floor temperatures
    only when the plan has floors: ``zone_trajectories`` on the model's
    ``two_zone_enabled`` (R11-LATE-P2-ZONE-GATE).
    """
    views = plan_views(result, active=active, params=params, dt_hours=dt_hours, dhw_accuracy=dhw_accuracy, source_field=source_field, cooling=cooling)
    n_steps, stamps = len(result.timestamps), [ts.isoformat() for ts in result.timestamps]
    zones = result.zone_trajectories(params.two_zone_enabled)
    upper_temps = zones[0][1:] if zones is not None else [None] * n_steps
    lower_temps = zones[1][1:] if zones is not None else [None] * n_steps
    # DHW schedule data
    dhw_schedule: list[DhwScheduleStep] = []
    if result.dhw_power_schedule:
        for ts, dp, dt_val in zip(
            stamps,
            result.dhw_power_schedule,
            result.dhw_temp_trajectory[1:] if result.dhw_temp_trajectory else [0.0] * len(result.timestamps),
        ):
            dhw_schedule.append({
                "time": ts,
                "dhw_power": round(dp, 2),
                "dhw_temp": round(dt_val, 1),
            })

    data: SolvedSlice = {
        "predicted_cost": result.predicted_cost,
        "baseline_cost": result.baseline_cost,
        "predicted_savings": result.predicted_savings,
        "savings_percentage": result.savings_percentage,
        "deferred_energy_cost": result.deferred_energy_cost,
        "optimization_status": result.status,
        "solve_time_ms": result.solve_time_ms,
        "dhw_heating_cost": result.dhw_heating_cost,
        "dhw_heating_active": current_action.get("dhw_heating_active", False),
        "dhw_schedule": dhw_schedule,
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
        "schedule": [
            {
                "time": ts,
                "power": p,
                "dhw_power": result.dhw_power_schedule[idx] if result.dhw_power_schedule and idx < len(result.dhw_power_schedule) else 0.0,
                "setpoint": s,
                "price": pr,
                "room_temp": rt,
                "upper_temp": ut,
                "lower_temp": lt,
                "solar_gain": sg,
                "displace": (
                    result.displace_schedule[idx]
                    if result.displace_schedule and idx < len(result.displace_schedule)
                    else 0.0
                ),
                "heat_pump_on": plan_step_runs(result, idx),
            }
            for idx, (ts, p, s, pr, rt, ut, lt, sg) in enumerate(zip(
                stamps,
                result.power_schedule,
                result.optimal_setpoints,
                result.prices,
                result.room_temp_trajectory[1:],
                upper_temps,
                lower_temps,
                result.solar_gain_trajectory or [0.0] * n_steps,
            ))
        ],
    }
    # The why-now drivers of the step the action came from; absent when the
    # action carries none, which the card reads as "no data".
    if "why_now" in current_action:
        data["why_now"] = current_action["why_now"]
    return data


def unsolved_payload(current_action: CurrentAction) -> SolvedSlice:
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
        "dhw_heating_cost": 0.0,
        "dhw_heating_active": current_action.get("dhw_heating_active", False),
        "dhw_schedule": [],
        "predictive_info": {},
        "schedule": [],
        "space_plan": {},
        "dhw_plan": {},
        "projected_peak_kw": 0.0,
        "projected_peak_cost": 0.0,
        "compressor_starts": 0,
        "pv_self_consumed_kwh": 0.0,
        "plan_price_known": [],
    }
