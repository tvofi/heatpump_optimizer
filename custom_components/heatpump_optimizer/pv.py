"""PV self-consumption: pricing each step at the marginal cost of consuming.

For a house with solar, heating hot water or the buffer from surplus production
beats exporting it at spot-minus-fees. The v2.7.0 Open-Meteo work already
supplies the irradiance forecast and aligns it to the optimizer's step grid;
what was missing is a production model and the economics.

The economics are piecewise, and the pieces matter. While the array produces
more than the house is using, an extra kWh consumed by the heat pump does not
cost the import price — it costs the export compensation that was foregone.
But only up to the surplus: every kWh beyond it is imported at the market
price like any other. So the cost of drawing ``P`` in a step with surplus
``s`` is

    export_price · min(P, s) + import_price · max(P - s, 0)

An earlier formulation collapsed this to a single per-step price, substituting
the export price for the whole step whenever *any* surplus existed. That made
0.05 kW of winter sun reprice 6 kW of grid import to nearly free, and the plan
piled consumption into steps with trivial surplus. The optimizer now charges
the piecewise cost exactly; this module supplies the primitives.

The production model is deliberately simple. A full plane-of-array transposition
with incidence-angle modifiers is not justified when the irradiance forecast
itself carries far more error than the model would remove.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime
from typing import overload

import numpy as np

from .drift import utc_elapsed_seconds
from .payload import Pv
from .plan_step import PLAN_STEP_MINUTES

# Reference irradiance at which a panel produces its rated output.
STC_IRRADIANCE = 1000.0  # W/m²


@dataclass
class PVConfig:
    """Configuration of a photovoltaic array and its export economics."""

    enabled: bool = False
    #: Installed DC capacity.
    peak_kw: float = 0.0
    #: Everything between irradiance and the meter: module temperature losses,
    #: inverter efficiency, soiling, wiring, orientation. One number, because
    #: the irradiance forecast error dwarfs any refinement here.
    system_efficiency: float = 0.80
    #: What an exported kWh earns, in the same currency as the import price.
    export_price: float = 0.0
    #: Optional entity measuring actual production, which supersedes the model
    #: for the current step.
    production_entity: str | None = None
    #: Assumed house load when no baseline power entity is configured. A house
    #: is never at zero, and assuming zero would treat all production as
    #: surplus and over-value self-consumption.
    default_baseline_kw: float = 0.4
    #: Optional user forecast entities (R11-OUTSIDE-SOLAR-FORECAST-SENSOR).
    forecast_entities: tuple[str, ...] = ()


def forecast_production_kw(
    irradiance_w_m2: np.ndarray, config: PVConfig
) -> np.ndarray:
    """Model AC production from a global horizontal irradiance forecast."""
    if not config.enabled or config.peak_kw <= 0:
        return np.zeros(len(irradiance_w_m2), dtype=float)
    irradiance = np.clip(np.asarray(irradiance_w_m2, dtype=float), 0.0, None)
    production = (
        config.peak_kw * config.system_efficiency * irradiance / STC_IRRADIANCE
    )
    # An array cannot exceed its nameplate no matter what the forecast says;
    # cloud-edge enhancement can push GHI above 1000 W/m² briefly.
    capped: np.ndarray = np.clip(production, 0.0, config.peak_kw)
    return capped


def surplus_kw(
    production_kw: np.ndarray,
    baseline_load_kw: np.ndarray,
) -> np.ndarray:
    """Production left over after the rest of the house has taken its share."""
    left_over: np.ndarray = np.clip(
        np.asarray(production_kw, dtype=float)
        - np.asarray(baseline_load_kw, dtype=float),
        0.0,
        None,
    )
    return left_over


def import_margin(
    import_prices: np.ndarray, export_price: float
) -> np.ndarray:
    """What a self-consumed kWh saves over an imported one, per step.

    Signed. Where the export compensation exceeds the import price (a
    negative-price hour, a generous feed-in tariff) a self-consumed kWh
    forgoes more than an imported one costs, and the margin is negative: the
    piecewise cost export*min(P, s) + import*max(P - s, 0) holds only on the
    signed margin. Floored at zero it priced surplus-covered energy at the
    import price there (R9 D2-s3-02).
    """
    return np.asarray(import_prices, dtype=float) - float(export_price)


#: A price row before its surplus: (start, spot, fee, scenario price).
QuotedRow = tuple[datetime, "float | None", "float | None", "float | None"]


def surplus_at(
    held: tuple[datetime | None, np.ndarray] | None, at: datetime, config: PVConfig
) -> float | None:
    """The surplus the plan priced the step containing ``at`` with.

    ``held`` is (first step's start, surplus per step); ``None`` with PV off,
    with no start, and outside the series.
    """
    first = None if held is None else held[0]
    if held is None or first is None or not config.enabled:
        return None
    surplus = held[1]
    step = int(utc_elapsed_seconds(at, first) // (PLAN_STEP_MINUTES * 60))
    return float(surplus[step]) if 0 <= step < len(surplus) else None


def step_snapshot(
    rows: Sequence[QuotedRow], held: tuple[datetime | None, np.ndarray] | None, config: PVConfig
) -> dict[str, object]:
    """The pending snapshot's price rows, each with its surplus, and the export price."""
    return {"price_steps": [(*row, surplus_at(held, row[0], config)) for row in rows],
            "pv_export_price": config.export_price}


@overload
def covered_share(draw_kw: float, surplus_kw: float | None) -> float: ...
@overload
def covered_share(draw_kw: np.ndarray, surplus_kw: np.ndarray | None) -> np.ndarray: ...
def covered_share(draw_kw: float | np.ndarray, surplus_kw: float | np.ndarray | None) -> float | np.ndarray:
    """Fraction of a draw the PV surplus covers: min(draw, surplus) / draw.

    Zero for no draw or no surplus (``None``). Scalars or arrays.
    """
    if surplus_kw is None:
        return 0.0 if np.ndim(draw_kw) == 0 else np.zeros(np.shape(draw_kw))
    draw = np.asarray(draw_kw, dtype=float)
    covered = np.minimum(draw, np.asarray(surplus_kw, dtype=float))
    some = (draw > 0) & (covered > 0)
    share = np.where(some, covered / np.where(some, draw, 1.0), 0.0)
    return float(share) if share.ndim == 0 else share


@overload
def paid_price(import_price: float, export_price: float | None, draw_kw: float, surplus_kw: float | None) -> float: ...
@overload
def paid_price(
    import_price: np.ndarray, export_price: float | None, draw_kw: np.ndarray, surplus_kw: np.ndarray | None
) -> np.ndarray: ...
def paid_price(
    import_price: float | np.ndarray, export_price: float | None,
    draw_kw: float | np.ndarray, surplus_kw: float | np.ndarray | None,
) -> float | np.ndarray:
    """What one kWh costs at a draw: the covered share at the export price.

    Where nothing is covered it is ``import_price`` itself, bit for bit.
    Scalars or arrays, elementwise.
    """
    share = np.asarray(covered_share(np.asarray(draw_kw), None if surplus_kw is None else np.asarray(surplus_kw)))
    if not np.any(share):
        return import_price
    assert export_price is not None  # a surplus is only ever carried with it
    imports = np.asarray(import_price, dtype=float)
    paid = np.where(share > 0, imports - share * import_margin(imports, export_price), imports)
    return float(paid) if paid.ndim == 0 else paid


def blended_block_prices(
    import_prices: np.ndarray,
    surplus: np.ndarray,
    export_price: float,
    block_kw: float,
) -> np.ndarray:
    """Per-kWh price of running a fixed-power block at each step.

    The hot-water planners schedule on/off blocks of a known power and rank
    steps by a single per-step price, so the piecewise cost of one block is
    folded into a blended rate: the surplus-covered fraction at the export
    price, the rest at the import price. Exact for the full block the planner
    actually schedules, which is the only thing it schedules.
    """
    prices = np.asarray(import_prices, dtype=float)
    covered_fraction = np.minimum(
        1.0, np.asarray(surplus, dtype=float) / max(float(block_kw), 1e-6)
    )
    effective: np.ndarray = (
        prices - import_margin(prices, export_price) * covered_fraction
    )
    return effective


def summarize(
    production_kw: np.ndarray,
    surplus: np.ndarray,
    dt_hours: float,
) -> Pv:
    """Reporting figures for the PV sensor attributes."""
    production = np.asarray(production_kw, dtype=float)
    return {
        "forecast_production_kwh": round(float(np.sum(production) * dt_hours), 2),
        "forecast_surplus_kwh": round(float(np.sum(surplus) * dt_hours), 2),
        "surplus_hours": round(float(np.sum(surplus > 1e-6) * dt_hours), 2),
        "peak_production_kw": round(float(np.max(production)) if production.size else 0.0, 2),
    }


def _apply_meter_step0(
    production: np.ndarray, measured_kw: float | None, peak_kw: float
) -> np.ndarray:
    """Replace step 0 with the live meter reading, capped only when ``peak_kw`` is set."""
    if measured_kw is None or not len(production):
        return production
    out = production.copy()
    out[0] = min(measured_kw, peak_kw) if peak_kw > 0 else measured_kw
    return out


def _forecast_summary(
    summary: Pv,
    n_steps: int,
    export_price: float,
    measured_kw: float | None,
    cov: np.ndarray | None,
    forecast_entities: tuple[str, ...],
    reason: str | None,
) -> Pv:
    """Attach optional meter and user-sensor provenance keys to ``summary``."""
    summary["export_price"] = round(export_price, 4)
    if measured_kw is not None:
        summary["measured_production_kw"] = round(measured_kw, 3)
    if forecast_entities:
        steps = int(np.sum(cov)) if cov is not None else 0
        summary["forecast_source"] = (
            "sensor" if steps == n_steps and n_steps > 0
            else "mixed" if steps > 0
            else "model"
        )
        summary["forecast_sensor_steps"] = steps
        summary["forecast_reason"] = reason
    return summary


def merge_forecast(
    modelled_kw: np.ndarray,
    config: PVConfig,
    baseline_kw: np.ndarray,
    dt_hours: float,
    *,
    measured_kw: float | None = None,
    user_kw: np.ndarray | None = None,
    covered: np.ndarray | None = None,
    reason: str | None = None,
) -> tuple[np.ndarray, Pv]:
    """Merge user forecast, irradiance model, live meter, and house baseline (P2)."""
    production = np.asarray(modelled_kw, dtype=float)
    n_steps = len(production)
    cov = np.asarray(covered, dtype=bool)[:n_steps] if covered is not None else None
    if cov is not None and user_kw is not None and n_steps:
        production = np.where(cov, np.asarray(user_kw, dtype=float)[:n_steps], production)
    if config.peak_kw > 0:
        production = np.minimum(production, config.peak_kw)
    production = _apply_meter_step0(production, measured_kw, config.peak_kw)
    baseline = np.asarray(baseline_kw, dtype=float)
    if not np.any(baseline > 0):
        baseline = np.full(n_steps, config.default_baseline_kw, dtype=float)
    surplus = surplus_kw(production, baseline)
    summary = _forecast_summary(
        summarize(production, surplus, dt_hours),
        n_steps, config.export_price, measured_kw, cov, config.forecast_entities, reason,
    )
    return surplus, summary
