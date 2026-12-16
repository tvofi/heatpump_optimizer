"""Self-contained adversarial probes for PR #4295 (R11-OUTSIDE-HYBRID-SOURCE-P4)."""
from __future__ import annotations

import asyncio
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import json
import math
import sys
from types import SimpleNamespace

import numpy as np

from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import const as C
from heatpump_optimizer import coordinator as cm
from heatpump_optimizer import hybrid_source as hy
from heatpump_optimizer import ledger as ledger_mod
from heatpump_optimizer import pump_mode as pm
from heatpump_optimizer import valve_store as vs
from heatpump_optimizer.inputs import InputReader
from heatpump_optimizer.optimizer import ForecastSeries, HeatPumpOptimizer, OptimizationConfig, SolveInputs
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState, WeatherSeries
from homeassistant.util import dt as dt_util


def sep(title: str) -> None:
    print(f"\n=== {title} ===")


def run_coordinator_probes() -> None:
    sep("DEFECT 1: Coordinator real-cycle hybrid settlement probes")

    def make_coord(with_power_sensor: bool = True, boiler_state: str = "on", extra_cfg: dict | None = None):
        states = {
            "sensor.indoor": FakeState("20.5", attributes={"unit_of_measurement": "\u00b0C"}),
            "sensor.outdoor": FakeState("-5.0", attributes={"unit_of_measurement": "\u00b0C"}),
            "sensor.dhw": FakeState("50.0", attributes={"unit_of_measurement": "\u00b0C"}),
            "sensor.buffer": FakeState("25.0", attributes={"unit_of_measurement": "\u00b0C"}),
            "input_boolean.boiler": FakeState(boiler_state),
        }
        if with_power_sensor:
            states["sensor.hp_power"] = FakeState("1000", attributes={"unit_of_measurement": "W"})
        cfg = {
            "tibber_token": "x",
            "weather_entity": "weather.home",
            C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
            C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
            C.CONF_DHW_TEMP_ENTITY: "sensor.dhw",
            C.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buffer",
            C.CONF_MIXING_VALVE_MODE: "manual",
            C.CONF_BUFFER_TANK_VOLUME: 750.0,
            C.CONF_HYBRID_SOURCE_ENABLED: True,
            C.CONF_HYBRID_SOURCE_COST: 0.5,
            C.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "input_boolean.boiler",
            **(extra_cfg or {}),
        }
        if with_power_sensor:
            cfg[C.CONF_POWER_ENTITY] = "sensor.hp_power"
        hass = FakeHass(states)
        c = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg))
        c._mode = "auto"
        t0 = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)
        c._prices = [
            {"starts_at": (t0 + timedelta(hours=h)).isoformat(), "total": 2.0, "price": 2.0}
            for h in range(48)
        ]
        # Give optimizer result so _record_accuracy opens pending settlement
        from types import MethodType
        from heatpump_optimizer.optimizer import OptimizationResult

        opt = SimpleNamespace(
            timestamps=[t0 + timedelta(minutes=15 * i) for i in range(97)],
            room_temp_trajectory=[20.5] * 97,
            slab_temp_trajectory=[21.5] * 97,
            upper_temp_trajectory=[],
            power_schedule=[1.0] * 96,
            dhw_power_schedule=[0.0] * 96,
            baseline_power_schedule=[2.5] * 96,
            baseline_power_kw=2.5,
        )
        opt.sensor_trajectory = MethodType(OptimizationResult.sensor_trajectory, opt)
        opt.zone_trajectories = MethodType(OptimizationResult.zone_trajectories, opt)
        c._optimization_result = opt
        c._current_state.room_temperature = 20.5
        c._current_state.outdoor_temperature = -5.0
        c._current_state.dhw_temperature = 50.0
        c._current_state.buffer_tank_temperature = 25.0
        c._current_action = {"power": 1.0, "mode": "heat", "baseline_kw": 2.5}
        return c, t0

    def step_cycle(c, now: datetime, *, do_solve_read: bool = False, dhw_kw: float = 0.0, hp_power_w: str | None = "1000"):
        dt_util.freeze(now)
        if hp_power_w is not None and C.CONF_POWER_ENTITY in c._config:
            c.hass.states.set("sensor.hp_power", FakeState(hp_power_w, attributes={"unit_of_measurement": "W"}))
        if dhw_kw > 0.0:
            c._current_action = {"power": 1.0, "dhw_power": dhw_kw, "mode": "dhw", "baseline_kw": 2.5}
            c._pump_signals = replace(c._pump_signals, mode=pm.MODES[pm.MODE_DHW], mode_observed=True)
        else:
            c._current_action = {"power": 1.0, "dhw_power": 0.0, "mode": "heat", "baseline_kw": 2.5}
            c._pump_signals = replace(c._pump_signals, mode=pm.MODES[pm.MODE_HEAT], mode_observed=True)

        async def _run():
            if do_solve_read:
                reading, _ = hy._read_inputs(c._config, InputReader(c.hass, c._config, now=now))
                hy.observe(c, reading=reading)
            await c._update_current_state()
            c._record_accuracy()

        asyncio.run(_run())

    def month_summary(c, label: str):
        dt_util.freeze(datetime(2026, 2, 10, tzinfo=timezone.utc))
        row = c._grid_view()["savings_months"][0]
        meta = c._ledger.months.get("2026-01", {}).get("meta", {})
        print(
            f"[{label}] obs_interval={hy.observed(c).interval} fuel_sek={row.get('fuel_sek')} "
            f"savings_sek={row.get('savings_sek')} saving_hybrid_cost={row.get('saving_hybrid_cost')} "
            f"unpriced_hrs={meta.get('hybrid' + ledger_mod.UNPRICED_META_SUFFIX)} "
            f"basis={meta.get(ledger_mod.HYBRID_FUEL_BASIS_META)}"
        )
        return row

    try:
        import heatpump_optimizer.coordinator as _cm
        print("HOUSE_LOSS_MAX_SAMPLE_HOURS", getattr(_cm, "HOUSE_LOSS_MAX_SAMPLE_HOURS", None))
        for n in (1, 2, 4, 8, 16):
            c, t0 = make_coord(with_power_sensor=True)
            step_cycle(c, t0, do_solve_read=True)
            step_cycle(c, t0 + timedelta(minutes=15), do_solve_read=True)
            for k in range(n):
                step_cycle(c, t0 + timedelta(minutes=30 + 15 * k), do_solve_read=True, dhw_kw=2.0)
            print(" last_house_sample_time", c._last_house_sample_time)
            month_summary(c, f"E_consecutive_DHW_n={n}")
            step_cycle(c, t0 + timedelta(minutes=30 + 15 * n), do_solve_read=True)
            month_summary(c, f"E_consecutive_DHW_n={n}_then_clean")
        for n in (1, 3, 6):
            c, t0 = make_coord(with_power_sensor=True)
            step_cycle(c, t0, do_solve_read=True)
            step_cycle(c, t0 + timedelta(minutes=15), do_solve_read=True)
            for k in range(n):
                step_cycle(c, t0 + timedelta(minutes=30 + 15 * k), do_solve_read=True, hp_power_w="unavailable")
            month_summary(c, f"F_consecutive_unavail_n={n}")
    finally:
        pass

if __name__ == "__main__":
    run_coordinator_probes()
