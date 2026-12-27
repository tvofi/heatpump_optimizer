"""The plan's heating slots: a per-step power schedule as the slots a person reads.

A pure presentation of one channel's schedule, beside nothing it computes
with: the coordinator publishes the space and hot-water plans' ``slots`` from
it, and ``async_simulate`` counts a draft's slots with it. It reads no
coordinator state, so it is not the coordinator's (P141). It merges steps on
``thermal_model.channel_heating_steps``, beside the running rule it refines,
so it reaches neither the solver nor Home Assistant. It is not in
``payload.py`` beside :class:`~.payload.PlanSlot` because that module holds
the payload's shapes on the standard library alone, and this merge needs
numpy and the thermal model.
"""
from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime, timedelta
from typing import TYPE_CHECKING, Any

import numpy as np

from . import pv
from .drift import utc_shift
from .payload import PlanSlot, SpacePlan
from .thermal_model import channel_heating_steps

if TYPE_CHECKING:
    from .optimizer import OptimizationResult


def _aligned(values: Sequence[float] | None, n: int) -> np.ndarray:
    """``values`` as ``n`` floats, zero past its end."""
    out = np.zeros(n)
    m = 0 if values is None else min(n, len(values))
    if m:
        out[:m] = np.asarray(values, dtype=float)[:m]
    return out


def _draw_and_surplus(result: Any, space: Sequence[float] | None = None) -> tuple[np.ndarray, np.ndarray]:
    """Each step's total draw, both channels together, and its surplus."""
    n = len(result.prices)
    draw = _aligned(result.power_schedule if space is None else space, n) + _aligned(result.dhw_power_schedule, n)
    return draw, _aligned(getattr(result, "pv_surplus", None), n)


def solar_share(result: Any) -> list[float]:
    """The covered share of each step's total draw."""
    share: list[float] = pv.covered_share(*_draw_and_surplus(result)).tolist()
    return share


def price_basis(result: Any) -> SpacePlan:
    """What the card needs besides the rows' surplus to price a plan: none without surplus."""
    if not getattr(result, "pv_surplus", None):
        return {}
    return {"pv_export_price": round(result.pv_export_price, 4)}


def paid_prices(result: Any, space: Sequence[float] | None = None) -> list[float]:
    """What a kWh costs at each step, as the solve's objective charges it (#4707).

    Covered energy costs the export price. ``space`` replaces the planned space
    draw. Without surplus these are the market prices themselves.
    """
    if not getattr(result, "pv_surplus", None):
        return list(result.prices)
    paid: list[float] = np.asarray(pv.paid_price(
        np.asarray(result.prices, dtype=float), result.pv_export_price, *_draw_and_surplus(result, space),
    ), dtype=float).tolist()
    return paid


def spend(powers: Sequence[float], prices: Sequence[float], dt_hours: float) -> float:
    """What a schedule costs: the sum of power times price times step."""
    return float(sum([p * price for p, price in zip(powers, prices)])) * dt_hours


def restate_dhw_cost(result: OptimizationResult, dt_hours: float) -> OptimizationResult:
    """``result`` with its hot-water cost as the hot-water plan states it (#4707).

    Surplus is shared pro rata, as the views share it. A combi store keeps the
    planner's figure: it counts hot water by use, not by the channel's power.
    """
    if result.combi_dhw_fraction is None and result.pv_surplus and result.dhw_power_schedule:
        result.dhw_heating_cost = spend(result.dhw_power_schedule, paid_prices(result), dt_hours)
    return result


def plan_slots(
    timestamps: list[datetime],
    powers: list[float],
    prices: list[float],
    dt_hours: float,
    reasons: list[str] | None = None,
    other_powers: list[float] | None = None,
) -> list[PlanSlot]:
    """Collapse a per-step power schedule into contiguous heating slots.

    The step schedule is what the optimizer produces, but what a person
    wants to see is "the pump runs from 02:00 to 04:30 and that costs 4.20".
    Consecutive steps the channel heats at (``channel_heating_steps``) are
    merged into one slot and summarised with their energy, price and cost.

    Each slot also carries the reason code that dominates it, so an
    unexpected slot is no longer indistinguishable from a bug.

    ``other_powers`` is the OTHER channel's schedule (hot water when
    these are space steps, and vice versa). Where both are active in
    the same step the pump is time-sharing the quarter hour — a
    deliberate relaxation, not double-booking — and the slot says so
    via ``shared_kwh``: the other channel's energy inside this slot's
    shared steps. Zero-overlap slots carry no key, so captures without
    overlap are unchanged.
    """
    slots: list[PlanSlot] = []
    start_idx: int | None = None
    heating = channel_heating_steps(powers, other_powers)
    other_heating = channel_heating_steps(other_powers or [], powers)

    def close(end_idx: int) -> None:
        assert start_idx is not None
        span = list(range(start_idx, end_idx))
        energy = sum([powers[i] for i in span]) * dt_hours
        cost = spend([powers[i] for i in span], [prices[i] for i in span], dt_hours)
        end_ts = (
            timestamps[end_idx]
            if end_idx < len(timestamps)
            else utc_shift(timestamps[-1], timedelta(hours=dt_hours))
        )
        duration = len(span) * dt_hours
        slot: PlanSlot = {
            "start": timestamps[start_idx].isoformat(),
            "end": end_ts.isoformat(),
            "duration_hours": round(duration, 2),
            "avg_power_kw": round(energy / duration, 2) if duration else 0.0,
            "energy_kwh": round(energy, 3),
            "avg_price": (round(cost / energy, 4) if energy > 1e-9 else 0.0),
            "cost": round(cost, 2),
        }
        if other_powers is not None:
            shared = dt_hours * sum(
                [other_powers[i] for i in span if i < len(other_heating) and other_heating[i]]
            )
            if shared > 1e-9:
                slot["shared_kwh"] = round(shared, 3)
        if reasons:
            codes = [
                reasons[i]
                for i in span
                if i < len(reasons) and reasons[i] != "idle"
            ]
            if codes:
                # The most frequent code within the slot, which reads
                # better than a list when a slot spans two motivations; a tie
                # goes to the code the slot reached first, not to a set's
                # hash-seeded order (D1-s1-51).
                slot["reason"] = max(dict.fromkeys(codes), key=codes.count)
                slot["reasons"] = sorted(set(codes))
        slots.append(slot)

    for i, on in enumerate(heating):
        if on:
            if start_idx is None:
                start_idx = i
        elif start_idx is not None:
            close(i)
            start_idx = None
    if start_idx is not None:
        close(len(powers))
    return slots
