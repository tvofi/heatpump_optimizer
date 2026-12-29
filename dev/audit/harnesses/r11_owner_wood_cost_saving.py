#!/usr/bin/env python3
"""R11-OWNER-WOOD-COST-SAVING: firewood's estimated cost against the saving.

    PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_wood_cost_saving.py

Owner ruling 2026-12-02: the saving subtracts the modelled wood heat times the
configured firewood price per kWh. Three arms, each printing ``RESULT`` lines
and exiting non-zero on a failed assertion:

* ``plan``: the planned saving of a six-hour solve with a two-hour fading burn
  falls by price x the burn's kWh; doubling the price doubles the drop; no
  burn, no drop; the plan (schedules, objective) never moves. Also the
  what-if (``simulate_wood_slots``): its slots' kWh at the configured price
  per kWh against its own ``wood_sek``.
* ``ledger``: a synthetic burn's free-heat trace settled through
  ``wood_fuel.wood_settlement`` and the real ledger. It checks the month's
  wood line against the sum computed here from the trace. It also checks
  the plan's wood kWh (the detector forecast's first step per cycle, and one
  horizon at the burn's start) against the ledger's, printing the gaps.
* ``floor``: design M1. A month is wholly wood-heated with true pump power error
  b, unforeseen-fire displacement u and missed-fire overdraw o (fractions of
  plan kWh). It prints the reference's error under the ledger's applied
  calibration (``max(1, measured)``, read from the row), uncalibrated (1.0) and
  the raw measurement. Asserted: floor <= uncalibrated wherever o <= u, and
  floor <= raw wherever u - o >= |b - 1|. Ties are printed, never counted.
  The design's stated second condition (u >= |b - 1|) is printed as a
  counter-example where it fails.
* ``removed``: the D12 row wood removed after months were booked with it
  (review block on 18a499c9f19c). Each month kind the ledger can book with
  wood (priced, unpriced, fireless, detector off; wood configured mid-month
  with a fire, without one, unpriced; a wood-floor month) is read with wood
  configured and removed. The two rows must be equal and labelled. The
  domain is every mark ``ledger.wood_month`` reads, each alone. Null: a month
  with no wood record carries no label with wood removed.
"""
from __future__ import annotations

import dataclasses
import itertools
import sys
from datetime import datetime, timedelta, timezone

import numpy as np

from profiles import DT, house, prices, solve_inputs, weather

from heatpump_optimizer import const, ledger, wood_fuel
from heatpump_optimizer.external_heat import ExternalHeatDetector
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

FAILS: list[str] = []


def result(arm: str, name: str, ok: bool, detail: str) -> None:
    print(f"RESULT {arm} {name}: {'ok' if ok else 'FAIL'} {detail}")
    if not ok:
        FAILS.append(f"{arm} {name}")


# -- plan ---------------------------------------------------------------------

START = datetime(2026, 1, 15)
HOURS = 6


def solve(price: float | None, fire: bool, dhw: bool):
    cfg = house(two_zone=False, dhw=dhw)
    params = ThermalParameters.from_config(cfg)
    params.dhw_enabled = dhw
    opt = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(
        horizon_hours=HOURS, time_step_minutes=15, target_temp=cfg["target_temperature"],
        min_temp=cfg["min_temperature"], max_temp=cfg["max_temperature"]))
    n = int(HOURS / DT)
    outdoor, wind, rain, solar = (np.asarray(a, dtype=float)[:n] for a in weather("winter_cold", START))
    burn = int(2.0 / DT)
    ext = np.array([8.0 * (1.0 - i / burn) if i < burn else 0.0 for i in range(n)]) if fire else None
    state = ThermalState(
        room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=float(outdoor[0]),
        upper_floor_temperature=21.0, lower_floor_temperature=21.0, dhw_temperature=50.0,
        dhw_hours_since_legionella=20.0, buffer_tank_temperature=40.0)
    inputs = solve_inputs(
        initial_state=state, prices=np.asarray(prices("winter_typical", START), dtype=float)[:n],
        outdoor_temps=outdoor, wind_speeds=wind, precipitation=rain, solar_radiation=solar,
        start_time=START, external_heat_kw=ext)
    if price is not None:
        inputs = dataclasses.replace(inputs, forecast=dataclasses.replace(
            inputs.forecast, fuel_sek_per_kwh={wood_fuel.WOOD_SOURCE: price}))
    return opt.optimize(inputs=inputs), (float(np.sum(ext)) * DT if fire else 0.0)


WOOD_CFG = {
    const.CONF_WOOD_FURNACE_ENABLED: True,
    const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wood_top",
    const.CONF_EXTERNAL_HEAT_ENABLED: True,
    const.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve_outlet",
    const.CONF_WOOD_TYPE: "birch",
    const.CONF_WOOD_PACKING: "packed",
    const.CONF_WOOD_PRICE_SEK_M3: 600.0,
    const.CONF_WOOD_FURNACE_EFFICIENCY: 80.0,
}
PRICE = wood_fuel.wood_fuel_sek_per_kwh(WOOD_CFG)


def arm_plan() -> None:
    for dhw in (False, True):
        path = "dhw" if dhw else "space"
        (base, kwh), (p1, _), (p2, _) = (solve(p, True, dhw) for p in (None, PRICE, 2 * PRICE))
        (cold, _), (cold_p, _) = (solve(p, False, dhw) for p in (None, PRICE))
        d1, d2 = base.predicted_savings - p1.predicted_savings, base.predicted_savings - p2.predicted_savings
        result("plan", f"{path}.drop", abs(d1 - PRICE * kwh) < 1e-9,
               f"drop {d1:.6f} price*kWh {PRICE * kwh:.6f} (kWh {kwh:.3f}, price {PRICE:.6f})")
        result("plan", f"{path}.doubled", abs(d2 - 2 * d1) < 1e-9, f"drop x2 {d2:.6f} vs 2x {2 * d1:.6f}")
        result("plan", f"{path}.no_fire", cold_p.predicted_savings == cold.predicted_savings,
               f"{cold_p.predicted_savings!r} vs {cold.predicted_savings!r}")
        result("plan", f"{path}.plan_unmoved",
               p2.power_schedule == base.power_schedule and p2.dhw_power_schedule == base.dhw_power_schedule
               and p2.objective_value == base.objective_value,
               f"objective {p2.objective_value!r} vs {base.objective_value!r}")
    # w2: the what-if prices its slots by litres at the m3 price; the planned
    # fuel would price the same slots' kW at the per-kWh price.
    anchor = datetime(2026, 1, 15, 6, tzinfo=timezone.utc)
    slots = [{"start": (anchor + timedelta(hours=1)).isoformat(), "end": (anchor + timedelta(hours=2)).isoformat(),
              "liters": 40.0},
             {"start": (anchor + timedelta(hours=3)).isoformat(), "end": (anchor + timedelta(hours=3.5)).isoformat(),
              "liters": 25.0}]
    err, kw, wood_sek = wood_fuel.simulate_wood_slots({"wood_slots": slots}, WOOD_CFG, 24, DT, anchor)
    planned = None if kw is None else PRICE * float(np.sum(kw)) * DT
    result("plan", "whatif_slots", err is None and planned is not None and abs(planned - wood_sek) < 1e-6,
           f"err {err} planned {planned} wood_sek {wood_sek}")


# -- ledger -------------------------------------------------------------------

def arm_ledger() -> None:
    dt, n = 0.25, 96
    trace = [0.0] * 8 + [6.0 * (1 - i / 24) for i in range(24)] + [0.0] * (n - 32)
    led = ledger.MonthlyLedger()
    t0 = datetime(2026, 1, 3, tzinfo=timezone.utc)
    for i, kw in enumerate(trace):
        snap = wood_fuel.wood_settlement(WOOD_CFG, kw > 0.0, kw)
        led.observe_spot_and_settle_savings(t0 + timedelta(minutes=15 * i), 1.0,
                                            {"power": 1.0, "baseline_kw": 1.5, **snap}, 0.25, dt)
    month = ledger.month_key(t0)
    line = led.line(month, ledger.FUEL_LINE_PREFIX + "wood")
    want_kwh = sum(kw * dt for kw in trace)
    want_sek = sum(kw * dt * PRICE for kw in trace)
    result("ledger", "wood_line", abs(line["kwh"] - want_kwh) < 1e-9 and abs(line["sek"] - want_sek) < 1e-9,
           f"line {line} trace kWh {want_kwh:.6f} sek {want_sek:.6f}")
    row = led.savings_months(datetime(2026, 2, 2, tzinfo=timezone.utc), wood_configured=True)[0]
    result("ledger", "row_fuel", row.get("fuel_sek") == {"wood": round(want_sek, 2)}
           and row.get("saving_wood_cost") == "estimated", f"row fuel {row.get('fuel_sek')}")
    det = ExternalHeatDetector()
    first = 0.0
    for kw in trace:
        det.state.free_heat_kw = kw
        first += det.forecast_free_heat(24, dt, tank_modelled=True)[0] * dt
    det.state.free_heat_kw = trace[8]
    horizon = sum(det.forecast_free_heat(24, dt, tank_modelled=True)) * dt
    print(f"RESULT ledger plan_vs_ledger: first-step plan kWh {first:.3f}, ledger kWh {line['kwh']:.3f}, "
          f"gap {first - line['kwh']:.3f}; one horizon at the burn's start {horizon:.3f}, "
          f"gap {horizon - line['kwh']:.3f}")


# -- removed ------------------------------------------------------------------

def removed_month(snapshot: dict, late: bool = False, actual: float = 0.4) -> ledger.MonthlyLedger:
    """January of 400 quarter-hours at 1.6 kW planned, 2.0 kW reference; with
    ``late`` the first 200 book no wood keys (wood configured mid-month)."""
    led = ledger.MonthlyLedger()
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for i in range(400):
        snap = {} if late and i < 200 else snapshot
        led.observe_spot_and_settle_savings(t0 + timedelta(minutes=15 * i), 1.0,
                                            {"power": 1.6, "baseline_kw": 2.0, **snap}, actual, 0.25)
    return led


def arm_removed() -> None:
    no_valve = {k: v for k, v in WOOD_CFG.items() if k != const.CONF_VALVE_OUTLET_TEMP_ENTITY}
    no_detect = {**WOOD_CFG, const.CONF_EXTERNAL_HEAT_ENABLED: False, const.CONF_DHW_WOOD_COIL_ENABLED: True}
    kinds = {
        "priced": removed_month(wood_fuel.wood_settlement(WOOD_CFG, True, 3.0)),
        "unpriced": removed_month(wood_fuel.wood_settlement(no_valve, True, 3.0)),
        "fireless": removed_month(wood_fuel.wood_settlement(WOOD_CFG, False, 0.0)),
        "detector_off": removed_month(wood_fuel.wood_settlement(no_detect, False, 0.0)),
        "mid_fire": removed_month(wood_fuel.wood_settlement(WOOD_CFG, True, 3.0), late=True),
        "mid_fireless": removed_month(wood_fuel.wood_settlement(WOOD_CFG, False, 0.0), late=True),
        "mid_unpriced": removed_month(wood_fuel.wood_settlement(no_valve, True, 3.0), late=True),
        "floor": removed_month({"wood_heated": True}, actual=0.32),
    }
    now = datetime(2026, 2, 10, tzinfo=timezone.utc)
    for name, led in kinds.items():
        kept, gone = (led.savings_months(now, wood_configured=w)[0] for w in (True, False))
        result("removed", name, kept == gone and "saving_wood_cost" in gone,
               f"label {gone.get('saving_wood_cost', 'ABSENT')} saving {gone['savings_sek']} "
               f"fuel {gone.get('fuel_sek')} basis {gone['calibration_basis']}")
    plain = removed_month({}).savings_months(now, wood_configured=False)[0]
    result("removed", "null_no_record", "saving_wood_cost" not in plain, f"label {plain.get('saving_wood_cost', 'ABSENT')}")


# -- floor --------------------------------------------------------------------

def floor_month(b: float, u: float, o: float) -> tuple[float, float, float]:
    """The reference's SEK error under floor (the ledger's), uncalibrated and raw."""
    led = ledger.MonthlyLedger()
    t0, plan_kw, ref_kw, dt, n = datetime(2026, 1, 1, tzinfo=timezone.utc), 1.0, 1.2, 0.25, 400
    actual = (b - u + o) * plan_kw * dt
    for i in range(n):
        led.observe_spot_and_settle_savings(t0 + timedelta(minutes=15 * i), 1.0,
                                            {"power": plan_kw, "baseline_kw": ref_kw, "wood_heated": True}, actual, dt)
    row = led.savings_months(datetime(2026, 2, 2, tzinfo=timezone.utc), wood_configured=True)[0]
    booked = ref_kw * dt * n
    truth = b * booked
    return (abs(row["baseline_sek"] - truth), abs(booked - truth), abs((b - u + o) * booked - truth))


def arm_floor() -> None:
    eps = 1e-6
    for b, u, o in itertools.product((0.8, 1.0, 1.2), (0.0, 0.2), (0.0, 0.2)):
        fl, unc, raw = floor_month(b, u, o)
        tag = f"b={b} u={u} o={o}: floor {fl:.2f} uncal {unc:.2f} raw {raw:.2f}"
        ties = [name for name, v in (("uncal", unc), ("raw", raw)) if abs(fl - v) <= eps]
        print(f"RESULT floor point {tag}{' ties ' + ','.join(ties) if ties else ''}")
        if o <= u:
            result("floor", f"vs_uncal b={b} u={u} o={o}", fl <= unc + eps, tag)
        if u - o >= abs(b - 1) - eps:
            result("floor", f"vs_raw b={b} u={u} o={o}", fl <= raw + eps, tag)
        if u >= abs(b - 1) - eps and fl > raw + eps:
            print(f"RESULT floor design_condition_counterexample {tag}")


if __name__ == "__main__":
    arm_plan()
    arm_ledger()
    arm_floor()
    arm_removed()
    print(f"RESULT summary: {len(FAILS)} failed {FAILS}")
    sys.exit(1 if FAILS else 0)
