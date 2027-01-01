#!/usr/bin/env python3
"""D2.M5 booked-against-metered harness: 5 layouts x 2 emitters (10 cells).

Metric: relative difference between the optimizer's booked electrical energy
(``baseline_kw``, ``planned_kw`` in ``ledger.MonthlyLedger``), settled stored
heat (``stored_kw_th`` / ``steady_cop``), and the simulated plant's metered
electrical draw and ``build_savings_row`` (``meter_calibration``,
``savings_sek``) across all 5 topology layouts
(``no_valve``, ``single_tank_valve``, ``slab_shunt``, ``two_tank_4way``,
``valve_upper_direct_slab``) and both emitter configs (``floor``,
``radiators``) under:
  (a) exact plant match (null check: booked == metered, savings_sek matches),
  (b) +25 % plant heat-loss mismatch (calibration ratio & energy balance).
Run: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round13/D2/s4-twin/m5_booked_vs_metered.py [--perturb]
Expected (exact match): |planned_kwh - metered_kwh| / metered_kwh < 1 %,
``meter_calibration`` ~ 1.00, stored heat telescopes cleanly.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, 4 vCPU, Python 3.14.7, numpy 2.5.5, scipy 1.18.1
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
import resource
import time
from dataclasses import replace
from datetime import datetime, timedelta, timezone

import numpy as np

from heatpump_optimizer import const
from heatpump_optimizer.ledger import MonthlyLedger, build_savings_row
from heatpump_optimizer.optimizer import (
    ForecastSeries,
    HeatPumpOptimizer,
    OptimizationConfig,
    SolveInputs,
)
from heatpump_optimizer.presets import BuildingPreset, derive
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

LAYOUTS = (
    const.TOPOLOGY_NO_VALVE,
    const.TOPOLOGY_SINGLE_TANK_VALVE,
    const.TOPOLOGY_SLAB_SHUNT,
    const.TOPOLOGY_TWO_TANK_4WAY,
    const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
)
EMITTERS = ("floor", "radiators")


def _swapins() -> int:
    try:
        with open("/proc/vmstat", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("pswpin "):
                    return int(line.split()[1])
    except OSError:
        pass
    return 0


def _build_config(layout: str, emitter: str) -> dict[str, object]:
    two_zone = layout in (
        const.TOPOLOGY_SLAB_SHUNT,
        const.TOPOLOGY_TWO_TANK_4WAY,
        const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB,
    )
    preset = BuildingPreset(
        heated_area_m2=150.0,
        lower_emitter=emitter,
        upper_emitter=emitter,
        two_zone=two_zone,
    )
    derived = derive(preset)
    valve = "none" if layout == const.TOPOLOGY_NO_VALVE else "manual"
    cfg: dict[str, object] = {
        **derived,
        const.CONF_TOPOLOGY_LAYOUT: layout,
        const.CONF_MIXING_VALVE_MODE: valve,
        const.CONF_TWO_ZONE_MODE: "on" if two_zone else "off",
        const.CONF_LOWER_EMITTER: emitter,
        const.CONF_UPPER_EMITTER: emitter,
        const.CONF_HEAT_PUMP_MIN_POWER: 0.5,
        const.CONF_HEAT_PUMP_MAX_POWER: 6.0,
        const.CONF_BUFFER_TANK_VOLUME: 200.0 if valve != "none" else 0.0,
        const.CONF_DHW_ENABLED: False,
        const.CONF_POWER_ENTITY: "sensor.hp_power",
    }
    if layout == const.TOPOLOGY_TWO_TANK_4WAY:
        cfg[const.CONF_WOOD_TANK_TOP_ENTITY] = "sensor.wood_top"
    return cfg


def _run_cell(layout: str, emitter: str, *, plant_loss_mult: float) -> dict[str, float | str | None]:
    cfg = _build_config(layout, emitter)
    params = ThermalParameters.from_config(cfg)
    model = ThermalModel(params)
    p_true = replace(
        params,
        heat_loss_coefficient=params.heat_loss_coefficient * plant_loss_mult,
        upper_floor_heat_loss=params.upper_floor_heat_loss * plant_loss_mult,
        lower_floor_heat_loss=params.lower_floor_heat_loss * plant_loss_mult,
    )
    plant = ThermalModel(p_true)

    opt_cfg = OptimizationConfig(
        horizon_hours=12,
        time_step_minutes=30,
        target_temp=21.0,
        min_temp=19.5,
        max_temp=22.5,
    )
    opt = HeatPumpOptimizer(model, opt_cfg)
    n_steps = 24
    dt_h = 0.5
    t0 = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
    prices = np.array([0.40 + 0.80 * (0.5 + 0.5 * math.sin(2.0 * math.pi * i / 12.0)) for i in range(n_steps)])
    outdoor = np.array([-2.0 + 3.0 * math.sin(2.0 * math.pi * i / 24.0) for i in range(n_steps)])
    forecast = ForecastSeries(
        prices=prices,
        outdoor_temps=outdoor,
        wind_speeds=np.full(n_steps, 2.0),
        precipitation=np.zeros(n_steps),
        solar_radiation=np.zeros(n_steps),
    )

    state = ThermalState(
        room_temperature=21.0,
        slab_temperature=23.0,
        upper_floor_temperature=21.0,
        lower_floor_temperature=21.0,
        upper_slab_temperature=23.0,
        buffer_tank_temperature=35.0,
        dhw_temperature=50.0,
        wood_tank_temperature=30.0,
    )

    res = opt.optimize(inputs=SolveInputs(state=state, forecast=forecast, start_time=t0))
    ledger = MonthlyLedger()
    planned_kwh = 0.0
    metered_kwh = 0.0
    baseline_kwh = 0.0
    stored_kwh_th = 0.0
    cur_plan = state
    cur_plant = state
    for i in range(min(n_steps, len(res.power_schedule))):
        when = t0 + timedelta(hours=dt_h * i)
        p_cmd = float(res.power_schedule[i])
        planned_kwh += p_cmd * dt_h
        cur_plant = plant.simulate_step(
            cur_plant,
            p_cmd,
            float(outdoor[i]),
            wind_speed=2.0,
            precipitation=0.0,
            solar_radiation=0.0,
            dt_hours=dt_h,
        )
        cur_plan = model.simulate_step(
            cur_plan,
            p_cmd,
            float(outdoor[i]),
            wind_speed=2.0,
            precipitation=0.0,
            solar_radiation=0.0,
            dt_hours=dt_h,
        )
        actual_kwh = p_cmd * dt_h
        metered_kwh += actual_kwh
        settle = res.settlement_schedule[i] if i < len(res.settlement_schedule) else {}
        b_kw = settle.get("baseline_kw")
        if b_kw is not None:
            baseline_kwh += float(b_kw) * dt_h
        st_kw = settle.get("stored_kw_th")
        if st_kw is not None:
            stored_kwh_th += float(st_kw) * dt_h
        ledger.add_savings_settlement(
            when,
            baseline_kw=b_kw,
            actual_kwh=actual_kwh,
            spot=float(prices[i]),
            dt=dt_h,
            planned_kw=p_cmd,
            stored_kw_th=st_kw,
            comfort_kw=settle.get("comfort_kw"),
            steady_cop=settle.get("steady_cop"),
        )
        ledger.observe_meta_mean(when, "coverage_hours", dt_h)

    # True change in stored thermal energy over the simulated plan trajectory
    e_start = opt._stored_thermal_energy(state)
    e_end_plan = opt._stored_thermal_energy(cur_plan)
    e_end_plant = opt._stored_thermal_energy(cur_plant)
    true_stored_plan = e_end_plan - e_start
    true_stored_plant = e_end_plant - e_start
    stored_diff_plan = stored_kwh_th - true_stored_plan
    stored_diff_plant = stored_kwh_th - true_stored_plant

    # Check meter_calibration and build_savings_row
    mkey = "2026-01"
    cal = ledger.meter_calibration(mkey)
    row = build_savings_row(ledger, mkey, datetime(2026, 2, 1, 0, 0, tzinfo=timezone.utc))
    return {
        "planned_kwh": planned_kwh,
        "metered_kwh": metered_kwh,
        "baseline_kwh": baseline_kwh,
        "stored_booked": stored_kwh_th,
        "stored_plan_true": true_stored_plan,
        "stored_diff_plan": stored_diff_plan,
        "stored_diff_plant": stored_diff_plant,
        "room_end_err": cur_plant.room_temperature - cur_plan.room_temperature,
        "cal": cal,
        "savings_sek": None if row is None else row["savings_sek"],
        "stored_sek": None if row is None else row["stored_heat_sek"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true")
    args = parser.parse_args()

    t_wall0 = time.monotonic()
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    swap0 = _swapins()

    mult = 1.25 if args.perturb else 1.0
    print(f"RESULT perturb={int(args.perturb)} flag")
    print(f"RESULT plant_loss_mult={mult:.2f} ratio")
    for layout in LAYOUTS:
        for emitter in EMITTERS:
            tag = f"{layout}_{emitter}"
            r = _run_cell(layout, emitter, plant_loss_mult=mult)
            print(
                f"RESULT {tag}_planned_kwh={r['planned_kwh']:.4f} kwh\n"
                f"RESULT {tag}_baseline_kwh={r['baseline_kwh']:.4f} kwh\n"
                f"RESULT {tag}_stored_booked_kwh={r['stored_booked']:.4f} kwh\n"
                f"RESULT {tag}_stored_plan_true_kwh={r['stored_plan_true']:.4f} kwh\n"
                f"RESULT {tag}_stored_diff_plan_kwh={r['stored_diff_plan']:.4f} kwh\n"
                f"RESULT {tag}_stored_diff_plant_kwh={r['stored_diff_plant']:.4f} kwh\n"
                f"RESULT {tag}_room_end_err_c={r['room_end_err']:.4f} C\n"
                f"RESULT {tag}_cal={r['cal']}\n"
                f"RESULT {tag}_savings_sek={r['savings_sek']}\n"
                f"RESULT {tag}_stored_sek={r['stored_sek']}",
                flush=True,
            )

    t_cpu = time.process_time() - t_cpu0
    t_thr = time.thread_time() - t_thr0
    t_wall = time.monotonic() - t_wall0
    load1 = os.getloadavg()[0]
    swapins = max(0, _swapins() - swap0)
    print(f"RESULT wall_s={t_wall:.3f} s")
    print(f"RESULT thread_factor={t_cpu / max(t_thr, 1e-9):.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT maxrss_kb={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss} kb")


if __name__ == "__main__":
    main()
