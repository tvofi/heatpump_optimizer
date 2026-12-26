#!/usr/bin/env python3
"""D2.M5 booked-against-metered over layout x emitter on live coordinators.

Reads the cell list and emitter config mapping from tools/audit/enumerate.py
(`d2-identities --cells`, `emitter_configs`), builds a live
HeatPumpOptimizerCoordinator per (layout, emitter) cell with presets derived
from the emitter mapping. It solves a 24-hour winter plan via HeatPumpOptimizer,
and replays a 31-day metered month (January 2026, 2976 quarter-hour steps)
through coordinator._accumulate_energy.

Each month includes matched plan/meter days (days 1-27, 29-31) plus five
deterministic edge intervals on day 28: zero energy, unplanned idle draw,
missing price, missing meter reading (plan fallback), and a resistive booster
carve-out above immersion_level_kw.

Metrics (per cell, tol 1e-9 unless noted):
  err_total         = |total_energy_kwh - expected_total_kwh|
  err_split_totals  = |(space_energy_kwh + dhw_energy_kwh) - total_energy_kwh|
  err_split_ledger  = |(ledger.space + ledger.dhw) - expected_ledger_kwh|
  err_metered       = |ledger.metered_energy(month).kwh - expected_ledger_kwh|
  err_reasons       = |sum(ledger.reason:*) - ledger.spot|
  reason_idle_kwh   = ledger.reason:idle kWh (expected 0.0, tol 1e-12)
  err_space         = |ledger.space - expected_ledger_space_kwh|
  err_cost          = |total_cost - expected_priced_cost|
  err_fee           = |ledger.grid_fee.kwh - expected_fee_kwh|
  err_resistive     = |ledger.dhw_booster.kwh - expected_resistive_kwh|
  err_plan_space    = |booked_plan_space_kwh - expected_matched_space_kwh|
  err_settled_hours = |meta.settled_hours.sum - 744.0| (tol 1e-9)
  zero_step_kwh     = energy added by the zero-energy interval (expected 0.0)
  unpriced_cost     = cost added by the missing-price interval (expected 0.0)
  unpriced_led_kwh  = ledger kWh added by the missing-price interval (expected 0.0; #2229)
  untagged_delta    = reason:untagged kWh added by the unplanned draw minus 0.1
  emitter_distinct  = floor vs radiators differ in slab mass, transfer, and
                      (for two-zone layouts) radiator_power_fraction (0.0 vs 1.0)

Usage:
    PYTHONPATH=tests/hastub:custom_components:tests \\
        python3 dev/audit/harnesses/r12_d2_m5_booking.py
Perturbations:
    --perturb-overbook-scale FACTOR   scale booked space_power/power on matched days
    --perturb-drop-spot-carve         leave resistive kWh inside spot on day 28
    --perturb-skip-dhw-split          zero booked dhw_power when plan asks for DHW
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import argparse
import math
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(__file__)
for _p in (ROOT / "tests" / "hastub", ROOT / "custom_components", ROOT / "tests", ROOT / "tools" / "audit"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import enumerate as audit_enumerate  # noqa: E402
from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
from heatpump_optimizer import const, presets, pump_signals  # noqa: E402
from heatpump_optimizer.accuracy import AccuracySample  # noqa: E402
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalState, immersion_level_kw  # noqa: E402
import profiles  # noqa: E402

UTC = timezone.utc
START = datetime(2026, 1, 1, 0, 0, tzinfo=UTC)
MONTH_KEY = "2026-01"
MONTH_DAYS = 31
EDGE_DAY = 27  # day 28 (0-indexed)
DT_MINUTES = 15
DT_HOURS = DT_MINUTES / 60.0
STEPS_PER_DAY = 96
EXPECTED_MONTH_HOURS = MONTH_DAYS * 24.0
TOL = 1e-9
TOL_IDLE = 1e-12
UNPLANNED_DRAW_KW = 0.4
FALLBACK_SPACE_KW = 2.0
UNPRICED_SPACE_KW = 1.5
BOOST_EXCESS_KW = 1.15
BOOST_LINE = "dhw_booster"

CELL_PREFIX = "M5 booked-against-metered | "

LAYOUT_CONFIGS = {
    "no_valve": {
        "cfg": {"mixing_valve_mode": "none"},
        "expected_resolved": "no_valve",
        "two_zone": False,
    },
    "single_tank_valve": {
        "cfg": {
            "mixing_valve_mode": "manual",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
            "buffer_tank_temp_entity": "sensor.buffer",
        },
        "expected_resolved": "single_tank_valve",
        "two_zone": False,
    },
    # Recorded as known-but-unmodelled in const.py:topology_layout_valid; resolves to single_tank_valve.
    "slab_shunt": {
        "cfg": {
            "mixing_valve_mode": "manual",
            "two_zone_mode": "on",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
            "buffer_tank_temp_entity": "sensor.buffer",
        },
        "expected_resolved": "single_tank_valve",
        "two_zone": True,
    },
    "two_tank_4way": {
        "cfg": {
            "mixing_valve_mode": "manual",
            "two_zone_mode": "on",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
            "buffer_tank_temp_entity": "sensor.buffer",
            "wood_tank_top_entity": "sensor.wood_top",
            "wood_tank_volume": 500.0,
        },
        "expected_resolved": "two_tank_4way",
        "two_zone": True,
    },
    "valve_upper_direct_slab": {
        "cfg": {
            "mixing_valve_mode": "manual",
            "two_zone_mode": "on",
            "buffer_tank_volume": 750.0,
            "buffer_max_temperature": 70.0,
            "buffer_tank_temp_entity": "sensor.buffer",
        },
        "expected_resolved": "valve_upper_direct_slab",
        "two_zone": True,
    },
}


def _footer(t0_proc: float, t0_thread: float) -> None:
    pc = time.process_time() - t0_proc
    tc = time.thread_time() - t0_thread
    print(f"RESULT thread_factor={pc / max(tc, 1e-9):.4f}")
    try:
        print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    except OSError:
        print("RESULT load1=nan")
    swap = "nan"
    try:
        with open("/proc/vmstat") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    swap = line.split()[1]
    except OSError:
        pass
    print(f"RESULT swapins={swap}")


def load_cells(repo: Path) -> tuple[list[tuple[str, str]], dict[str, dict[str, str]]]:
    """Read booked-against-metered cells and emitter config mapping from enumerate.py."""
    emitter_map = audit_enumerate.emitter_configs(repo)
    raw = audit_enumerate.run("d2-identities", repo, cells=True)
    cells: list[tuple[str, str]] = []
    for line in raw:
        if not line.startswith(CELL_PREFIX):
            continue
        kv = dict(tok.split("=", 1) for tok in line[len(CELL_PREFIX):].split())
        if set(kv) != {"layout", "emitter"}:
            raise ValueError(f"unexpected cell axes in {line!r}")
        lay, em = kv["layout"], kv["emitter"]
        if lay not in LAYOUT_CONFIGS:
            raise ValueError(f"layout {lay!r} has no coordinator fixture in LAYOUT_CONFIGS")
        if em not in emitter_map:
            raise ValueError(f"emitter {em!r} missing from enumerate.emitter_configs")
        cells.append((lay, em))
    if not cells:
        raise ValueError("enumerate.py returned zero M5 booked-against-metered cells")
    return cells, emitter_map


def _base_states() -> dict[str, FakeState]:
    return {
        "sensor.indoor": FakeState("21.0", unit="°C"),
        "sensor.lower": FakeState("21.0", unit="°C"),
        "sensor.outdoor": FakeState("-3.0", unit="°C"),
        "sensor.dhw": FakeState("48.0", unit="°C"),
        "sensor.buffer": FakeState("35.0", unit="°C"),
        "sensor.wood_top": FakeState("40.0", unit="°C"),
        "sensor.hp_power": FakeState("1.5", unit="kW"),
    }


def build_coordinator(
    layout: str, emitter: str, emitter_map: dict[str, dict[str, str]]
) -> tuple[HeatPumpOptimizerCoordinator, dict]:
    """Instantiate a live HeatPumpOptimizerCoordinator for one (layout, emitter) cell."""
    spec = LAYOUT_CONFIGS[layout]
    cfg: dict = {
        "tibber_token": "x",
        "weather_entity": "weather.home",
        "indoor_temp_entity": "sensor.indoor",
        "outdoor_temp_entity": "sensor.outdoor",
        "optimization_interval": float(DT_MINUTES),
        "heat_pump_min_power": 1.0,
        "heat_pump_max_power": 5.0,
        "heat_pump_power_entity": "sensor.hp_power",
        "dhw_enabled": True,
        "dhw_temp_entity": "sensor.dhw",
        "dhw_tank_volume": 200.0,
        const.CONF_TOPOLOGY_LAYOUT: layout,
        **emitter_map[emitter],
        **spec["cfg"],
    }
    if spec["cfg"].get("two_zone_mode") == "on":
        cfg["lower_floor_temp_entity"] = "sensor.lower"
    cfg.update(presets.derive(presets.preset_from_config(cfg, cfg)))
    coord = HeatPumpOptimizerCoordinator(FakeHass(_base_states()), FakeEntry(data=cfg))
    return coord, cfg


def solve_day_plan(coord: HeatPumpOptimizerCoordinator, prices, weather_tuple):
    """Solve a 24-hour winter plan using the coordinator's own ThermalModel."""
    outdoor, wind, precip, solar = weather_tuple
    p = coord._ctx._thermal_params
    opt = HeatPumpOptimizer(
        coord._thermal_model,
        OptimizationConfig(time_step_minutes=DT_MINUTES, horizon_hours=24),
    )
    state = ThermalState(
        room_temperature=21.0,
        slab_temperature=22.0,
        upper_floor_temperature=21.0,
        lower_floor_temperature=21.0,
        dhw_temperature=48.0,
        buffer_tank_temperature=35.0 if p.buffer_tank_volume > 0 else None,
        wood_tank_temperature=40.0 if p.wood_tank_configured else None,
    )
    inp = profiles.solve_inputs(
        initial_state=state,
        prices=prices,
        outdoor_temps=outdoor,
        wind_speeds=wind,
        precipitation=precip,
        solar_radiation=solar,
        start_time=START,
    )
    res = opt.optimize(inputs=inp)
    if len(res.power_schedule) != STEPS_PER_DAY:
        raise ValueError(f"expected {STEPS_PER_DAY} steps, got {len(res.power_schedule)}")
    if "fail" in str(res.status).lower():
        raise ValueError(f"optimizer failed with status={res.status!r}")
    return opt, res


def _fee_for(when: datetime) -> float:
    hour = when.hour + when.minute / 60.0
    return 0.20 if 6.0 <= hour < 22.0 else 0.05


def _all_finite(coord: HeatPumpOptimizerCoordinator) -> bool:
    for val in coord._energy_totals.values():
        if not math.isfinite(float(val)):
            return False
    month_data = coord._ledger.months.get(MONTH_KEY, {})
    for entry in month_data.get("lines", {}).values():
        if not (math.isfinite(float(entry["kwh"])) and math.isfinite(float(entry["sek"]))):
            return False
    for entry in month_data.get("meta", {}).values():
        if not (math.isfinite(float(entry["sum"])) and math.isfinite(float(entry["count"]))):
            return False
    return True


def run_month(
    coord: HeatPumpOptimizerCoordinator,
    res,
    prices,
    *,
    overbook_scale: float = 1.0,
    drop_spot_carve: bool = False,
    skip_dhw_split: bool = False,
) -> dict[str, float | bool | int | str]:
    """Replay January 2026 through coord._accumulate_energy and return residuals."""
    p = coord._ctx._thermal_params
    combi = res.combi_dhw_fraction
    threshold_kw = immersion_level_kw(p)

    expected_total_kwh = 0.0
    expected_ledger_kwh = 0.0
    expected_ledger_space_kwh = 0.0
    expected_priced_cost = 0.0
    expected_fee_kwh = 0.0
    expected_resistive_kwh = 0.0
    expected_matched_space_kwh = 0.0
    booked_plan_space_kwh = 0.0
    expected_untagged_delta = UNPLANNED_DRAW_KW * DT_HOURS
    zero_step_kwh = float("nan")
    unpriced_cost = float("nan")
    unpriced_led_kwh = float("nan")
    untagged_delta = float("nan")

    for day in range(MONTH_DAYS):
        for i in range(STEPS_PER_DAY):
            when = START + timedelta(days=day, hours=i * DT_HOURS)
            spot = float(prices[i])
            fee = _fee_for(when)
            price: float | None = spot + fee
            settle = dict(res.settlement_schedule[i]) if res.settlement_schedule else {}
            plan_space = float(res.power_schedule[i])
            plan_dhw = float(res.dhw_power_schedule[i]) if res.dhw_power_schedule else 0.0
            space_reason = res.space_reasons[i] if res.space_reasons else "idle"
            dhw_reason = res.dhw_reasons[i] if res.dhw_reasons else "idle"

            booked_space = plan_space
            booked_dhw = plan_dhw
            actual_kw: float | None = plan_space + plan_dhw
            is_edge = day == EDGE_DAY and i < 5

            if is_edge:
                if i == 0:  # zero-energy interval
                    booked_space, booked_dhw, actual_kw = 0.0, 0.0, 0.0
                    space_reason, dhw_reason = "idle", "idle"
                    ref_space, ref_dhw = 0.0, 0.0
                elif i == 1:  # unplanned idle draw
                    booked_space, booked_dhw, actual_kw = 0.0, 0.0, UNPLANNED_DRAW_KW
                    space_reason, dhw_reason = "idle", "idle"
                    ref_space, ref_dhw = 0.0, 0.0
                elif i == 2:  # missing price
                    price, spot, fee = None, float("nan"), 0.0
                    booked_space, booked_dhw, actual_kw = UNPRICED_SPACE_KW, 0.0, UNPRICED_SPACE_KW
                    space_reason, dhw_reason = "cheap_price", "idle"
                    ref_space, ref_dhw = UNPRICED_SPACE_KW, 0.0
                elif i == 3:  # missing meter reading (falls back to plan)
                    booked_space, booked_dhw, actual_kw = FALLBACK_SPACE_KW, 0.0, None
                    space_reason, dhw_reason = "cheap_price", "idle"
                    ref_space, ref_dhw = FALLBACK_SPACE_KW, 0.0
                else:  # i == 4: resistive booster carve-out
                    booked_space, booked_dhw = 1.0, 1.0
                    actual_kw = threshold_kw + BOOST_EXCESS_KW
                    space_reason, dhw_reason = "cheap_price", "dhw_window"
                    ref_space, ref_dhw = 1.0, 1.0
            else:
                ref_space, ref_dhw = plan_space, plan_dhw
                booked_space = plan_space * overbook_scale
                if skip_dhw_split and plan_dhw > 0.0:
                    booked_dhw = 0.0
                booked_plan_space_kwh += booked_space * DT_HOURS

            pending: dict = {
                **settle,
                "when": when,
                "price": price,
                "spot_price": None if (is_edge and i == 2) else spot,
                "grid_fee": fee,
                "power": booked_space + booked_dhw,
                "space_power": booked_space,
                "dhw_power": booked_dhw,
                "space_reason": space_reason,
                "dhw_reason": dhw_reason,
            }
            if combi is not None:
                pending["combi_dhw_fraction"] = combi
            sample = AccuracySample(when=when, actual_power_kw=actual_kw)

            before_energy = coord._energy_totals["total_energy_kwh"]
            before_cost = coord._energy_totals["total_cost"]
            before_led_kwh = coord._ledger.metered_energy(MONTH_KEY)["kwh"]
            before_untagged = coord._ledger.line(MONTH_KEY, "reason:untagged")["kwh"]

            if is_edge and i == 4:
                prev_imm = coord._immersion_active
                prev_sig = coord._pump_signals
                orig_add = coord._ledger.add
                coord._immersion_active = True
                coord._pump_signals = pump_signals.PumpSignals(
                    electric_heat=pump_signals.PumpElectricHeat(dhw_booster=True)
                )
                if drop_spot_carve:
                    def _perturbed_add(w, line, *, kwh, sek):
                        if line == "spot":
                            full = max(0.0, float(actual_kw or 0.0) * DT_HOURS)
                            return orig_add(w, line, kwh=full, sek=full * spot)
                        return orig_add(w, line, kwh=kwh, sek=sek)
                    coord._ledger.add = _perturbed_add
                try:
                    coord._accumulate_energy(sample, DT_HOURS, pending)
                finally:
                    coord._ledger.add = orig_add
                    coord._immersion_active = prev_imm
                    coord._pump_signals = prev_sig
                expected_resistive_kwh += BOOST_EXCESS_KW * DT_HOURS
            else:
                coord._accumulate_energy(sample, DT_HOURS, pending)

            used_kw = (ref_space + ref_dhw) if actual_kw is None else actual_kw
            energy = max(0.0, used_kw * DT_HOURS)
            expected_total_kwh += energy
            if energy > 0.0:
                ref_total = ref_space + ref_dhw
                raw_share = (ref_dhw / ref_total) if ref_total > 1e-6 else 0.0
                dhw_frac = raw_share if combi is None else raw_share * combi
                step_dhw = energy * dhw_frac
                step_space = energy - step_dhw
                if price is not None:
                    # #2229: ledger.add drops NaN-priced lines while energy totals keep them.
                    expected_ledger_kwh += energy
                    expected_ledger_space_kwh += step_space
                    expected_priced_cost += energy * price
                if not is_edge:
                    expected_matched_space_kwh += energy * (1.0 - raw_share)
                if fee:
                    expected_fee_kwh += energy

            if is_edge and i == 0:
                zero_step_kwh = coord._energy_totals["total_energy_kwh"] - before_energy
            elif is_edge and i == 1:
                untagged_delta = (
                    coord._ledger.line(MONTH_KEY, "reason:untagged")["kwh"] - before_untagged
                )
            elif is_edge and i == 2:
                unpriced_cost = coord._energy_totals["total_cost"] - before_cost
                unpriced_led_kwh = coord._ledger.metered_energy(MONTH_KEY)["kwh"] - before_led_kwh

    led = coord._ledger
    lines = led.months.get(MONTH_KEY, {}).get("lines", {})
    spot_kwh = led.line(MONTH_KEY, "spot")["kwh"]
    led_space = led.line(MONTH_KEY, "space")["kwh"]
    led_dhw = led.line(MONTH_KEY, "dhw")["kwh"]
    reasons_sum = sum(
        float(entry["kwh"]) for name, entry in lines.items() if name.startswith("reason:")
    )
    reason_idle_kwh = led.line(MONTH_KEY, "reason:idle")["kwh"]
    tot_kwh = coord._energy_totals["total_energy_kwh"]
    sp_kwh = coord._energy_totals["space_energy_kwh"]
    dh_kwh = coord._energy_totals["dhw_energy_kwh"]
    tot_cost = coord._energy_totals["total_cost"]
    settled_meta = led.months.get(MONTH_KEY, {}).get("meta", {}).get("settled_hours", {})
    settled_hours = float(settled_meta.get("sum", float("nan")))
    cal = led.meter_calibration(MONTH_KEY)
    err_total = abs(tot_kwh - expected_total_kwh)
    err_split_totals = abs((sp_kwh + dh_kwh) - tot_kwh)
    err_split_ledger = abs((led_space + led_dhw) - expected_ledger_kwh)
    err_metered = abs(led.metered_energy(MONTH_KEY)["kwh"] - expected_ledger_kwh)
    err_reasons = abs(reasons_sum - spot_kwh)
    err_space = abs(led_space - expected_ledger_space_kwh)
    err_cost = abs(tot_cost - expected_priced_cost)
    err_fee = abs(led.line(MONTH_KEY, "grid_fee")["kwh"] - expected_fee_kwh)
    err_resistive = abs(led.line(MONTH_KEY, BOOST_LINE)["kwh"] - expected_resistive_kwh)
    err_plan_space = abs(booked_plan_space_kwh - expected_matched_space_kwh)
    err_settled_hours = abs(settled_hours - EXPECTED_MONTH_HOURS)
    err_untagged = abs(untagged_delta - expected_untagged_delta)
    finite_ok = _all_finite(coord)
    ok = (
        finite_ok
        and err_total <= TOL
        and err_split_totals <= TOL
        and err_split_ledger <= TOL
        and err_metered <= TOL
        and err_reasons <= TOL
        and abs(reason_idle_kwh) <= TOL_IDLE
        and err_space <= TOL
        and err_cost <= TOL
        and err_fee <= TOL
        and err_resistive <= TOL
        and err_plan_space <= TOL
        and err_settled_hours <= TOL
        and abs(zero_step_kwh) <= TOL_IDLE
        and abs(unpriced_cost) <= TOL_IDLE
        and abs(unpriced_led_kwh) <= TOL_IDLE
        and err_untagged <= TOL
    )
    return {
        "ok": ok,
        "finite_ok": finite_ok,
        "status": str(res.status),
        "combi": "none" if combi is None else f"{combi:.6f}",
        "metered_kwh": expected_total_kwh,
        "space_kwh": led_space,
        "dhw_kwh": led_dhw,
        "booked_plan_space_kwh": booked_plan_space_kwh,
        "calibration": float("nan") if cal is None else float(cal),
        "err_total": err_total,
        "err_split_totals": err_split_totals,
        "err_split_ledger": err_split_ledger,
        "err_metered": err_metered,
        "err_reasons": err_reasons,
        "reason_idle_kwh": reason_idle_kwh,
        "err_space": err_space,
        "err_cost": err_cost,
        "err_fee": err_fee,
        "err_resistive": err_resistive,
        "err_plan_space": err_plan_space,
        "err_settled_hours": err_settled_hours,
        "zero_step_kwh": zero_step_kwh,
        "unpriced_cost": unpriced_cost,
        "unpriced_led_kwh": unpriced_led_kwh,
        "err_untagged": err_untagged,
    }


def main() -> int:
    t0_proc, t0_thread = time.process_time(), time.thread_time()
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--only-layout")
    ap.add_argument("--only-emitter")
    ap.add_argument("--perturb-overbook-scale", type=float, default=1.0)
    ap.add_argument("--perturb-drop-spot-carve", action="store_true")
    ap.add_argument("--perturb-skip-dhw-split", action="store_true")
    args = ap.parse_args()

    cells, emitter_map = load_cells(ROOT)
    selected = [
        (lay, em)
        for lay, em in cells
        if (not args.only_layout or lay == args.only_layout)
        and (not args.only_emitter or em == args.only_emitter)
    ]
    if not selected:
        raise SystemExit("no cells selected")

    prices = profiles.prices("winter_typical", START)
    weather_tuple = profiles.weather("winter_cold", START)

    identity_failures = 0
    layout_failures = 0
    emitter_params: dict[str, dict[str, tuple[float, float, float, bool]]] = {}
    max_errs = {
        "total": 0.0,
        "split": 0.0,
        "metered": 0.0,
        "reasons": 0.0,
        "space": 0.0,
        "plan_space": 0.0,
    }

    for lay, em in selected:
        spec = LAYOUT_CONFIGS[lay]
        coord, _cfg = build_coordinator(lay, em, emitter_map)
        p = coord._ctx._thermal_params
        layout_ok = (
            p.topology_layout == spec["expected_resolved"]
            and p.two_zone_enabled == spec["two_zone"]
        )
        if not layout_ok:
            layout_failures += 1
        emitter_params.setdefault(lay, {})[em] = (
            float(p.slab_thermal_mass),
            float(p.slab_heat_transfer),
            float(p.radiator_power_fraction),
            bool(p.two_zone_enabled),
        )
        _opt, res = solve_day_plan(coord, prices, weather_tuple)
        m = run_month(
            coord,
            res,
            prices,
            overbook_scale=args.perturb_overbook_scale,
            drop_spot_carve=args.perturb_drop_spot_carve,
            skip_dhw_split=args.perturb_skip_dhw_split,
        )
        cell_ok = bool(m["ok"]) and layout_ok
        if not cell_ok:
            identity_failures += 1
        max_errs["total"] = max(max_errs["total"], float(m["err_total"]))
        max_errs["split"] = max(
            max_errs["split"], float(m["err_split_totals"]), float(m["err_split_ledger"])
        )
        max_errs["metered"] = max(max_errs["metered"], float(m["err_metered"]))
        max_errs["reasons"] = max(max_errs["reasons"], float(m["err_reasons"]))
        max_errs["space"] = max(max_errs["space"], float(m["err_space"]))
        max_errs["plan_space"] = max(max_errs["plan_space"], float(m["err_plan_space"]))
        print(
            f"CELL booked-against-metered layout={lay} emitter={em} "
            f"resolved_layout={p.topology_layout} two_zone={p.two_zone_enabled} "
            f"slab_mass={p.slab_thermal_mass:.2f} slab_u={p.slab_heat_transfer:.2f} "
            f"rad_frac={p.radiator_power_fraction:.2f} status={m['status']} "
            f"metered_kwh={m['metered_kwh']:.3f} space_kwh={m['space_kwh']:.3f} "
            f"dhw_kwh={m['dhw_kwh']:.3f} plan_space_kwh={m['booked_plan_space_kwh']:.3f} "
            f"cal={m['calibration']:.6f} err_total={m['err_total']:.3e} "
            f"err_metered={m['err_metered']:.3e} err_reasons={m['err_reasons']:.3e} "
            f"err_space={m['err_space']:.3e} err_plan_space={m['err_plan_space']:.3e} "
            f"err_cost={m['err_cost']:.3e} err_fee={m['err_fee']:.3e} "
            f"err_resistive={m['err_resistive']:.3e} err_settled_h={m['err_settled_hours']:.3e} "
            f"reason_idle={m['reason_idle_kwh']:.3e} zero_kwh={m['zero_step_kwh']:.3e} "
            f"unpriced_cost={m['unpriced_cost']:.3e} unpriced_led={m['unpriced_led_kwh']:.3e} "
            f"err_untagged={m['err_untagged']:.3e} "
            f"{'OK' if cell_ok else 'FAIL'}",
            flush=True,
        )

    emitter_distinction_failures = 0
    for lay, by_em in sorted(emitter_params.items()):
        if "floor" in by_em and "radiators" in by_em:
            fl_m, fl_u, fl_r, tz = by_em["floor"]
            rd_m, rd_u, rd_r, _ = by_em["radiators"]
            ok_em = (fl_m > rd_m) and (fl_u > rd_u) and (not tz or (fl_r == 0.0 and rd_r == 1.0))
            if not ok_em:
                emitter_distinction_failures += 1

    print(f"RESULT cells={len(selected)} count")
    print(f"RESULT identity_failures={identity_failures} count")
    print(f"RESULT layout_failures={layout_failures} count")
    print(f"RESULT emitter_distinction_failures={emitter_distinction_failures} count")
    for name, val in max_errs.items():
        print(f"RESULT max_err_{name}={val:.3e}")
    _footer(t0_proc, t0_thread)
    return 1 if (identity_failures or layout_failures or emitter_distinction_failures) else 0


if __name__ == "__main__":
    raise SystemExit(main())
