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
        # Scenario A: 1 clean space interval -> then 1 DHW interval -> then 4 clean space intervals
        c, t0 = make_coord(with_power_sensor=True)
        step_cycle(c, t0, do_solve_read=True)
        step_cycle(c, t0 + timedelta(minutes=15), do_solve_read=True)
        r_before = month_summary(c, "A1_after_clean_space_interval")
        # Now pump runs DHW for 15 minutes
        step_cycle(c, t0 + timedelta(minutes=30), do_solve_read=True, dhw_kw=2.0)
        r_after_dhw = month_summary(c, "A2_after_DHW_interval")
        for k in range(3, 7):
            step_cycle(c, t0 + timedelta(minutes=15 * k), do_solve_read=True)
        r_after_recovery = month_summary(c, "A3_after_4_clean_intervals_still_poisoned")

        # Scenario B: Short 5-minute interval (e.g., switch toggle refresh, dt_h = 0.0833 < 0.15)
        c, t0 = make_coord(with_power_sensor=True)
        step_cycle(c, t0, do_solve_read=True)
        step_cycle(c, t0 + timedelta(minutes=15), do_solve_read=True)
        month_summary(c, "B1_before_short_refresh")
        step_cycle(c, t0 + timedelta(minutes=20), do_solve_read=True)
        r_short = month_summary(c, "B2_after_5min_refresh")

        # Scenario C1: Switch turned off (enabled=False) between t0 and t1
        c, t0 = make_coord(with_power_sensor=True)
        step_cycle(c, t0, do_solve_read=True)
        step_cycle(c, t0 + timedelta(minutes=15), do_solve_read=True)
        month_summary(c, "C1_before_disable")
        asyncio.run(c.async_set_hybrid_source(enabled=False, refresh=False))
        step_cycle(c, t0 + timedelta(minutes=30), do_solve_read=False)
        r_disable = month_summary(c, "C1_after_disable_between_t0_t1")

        # Scenario C2: Startup / reload before first _solve_record (observed().reading is None)
        c_restart, t0 = make_coord(with_power_sensor=True, boiler_state="on")
        step_cycle(c_restart, t0, do_solve_read=False)
        step_cycle(c_restart, t0 + timedelta(minutes=15), do_solve_read=False)
        r_startup = month_summary(c_restart, "C2_before_first_solve_observed_reading_None")

        # Scenario C3: Pump enters cooling between t0 and t1 (real CONF_HEAT_PUMP_MODE_ENTITY)
        c_cool, t0 = make_coord(with_power_sensor=True, extra_cfg={C.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode"})
        c_cool.hass.states.set("select.hp_mode", FakeState("Heating", attributes={"options": ["Heating", "Cooling"]}, last_updated=t0, last_reported=t0))
        dt_util.freeze(t0)
        reading, _ = hy._read_inputs(c_cool._config, InputReader(c_cool.hass, c_cool._config, now=t0))
        hy.observe(c_cool, reading=reading)
        asyncio.run(c_cool._update_current_state())
        c_cool._record_accuracy()
        t1 = t0 + timedelta(minutes=15)
        dt_util.freeze(t1)
        reading, _ = hy._read_inputs(c_cool._config, InputReader(c_cool.hass, c_cool._config, now=t1))
        hy.observe(c_cool, reading=reading)
        asyncio.run(c_cool._update_current_state())
        c_cool._record_accuracy()
        # Now between t0+15 and t0+30 pump enters cooling
        t2 = t0 + timedelta(minutes=30)
        dt_util.freeze(t2)
        c_cool.hass.states.set("select.hp_mode", FakeState("Cooling", attributes={"options": ["Heating", "Cooling"]}, last_updated=t2, last_reported=t2))
        asyncio.run(c_cool._update_current_state())
        c_cool._record_accuracy()
        r_cool = month_summary(c_cool, "C3_cooling_starts_between_t0_t1")

        # Scenario C4: Boiler entity was OFF at last solve, turned ON at t0 without an immediate solve (observed().reading stale=False)
        c_stale_r, t0 = make_coord(with_power_sensor=True, boiler_state="off")
        step_cycle(c_stale_r, t0, do_solve_read=True)  # observed().reading captured boiler=off
        c_stale_r.hass.states.set("input_boolean.boiler", FakeState("on"))
        step_cycle(c_stale_r, t0 + timedelta(minutes=15), do_solve_read=False)  # pending at t0+15 sees boiler=on
        step_cycle(c_stale_r, t0 + timedelta(minutes=30), do_solve_read=False)  # _observe_hybrid_interval still reads stale reading=off!
        r_stale_r = month_summary(c_stale_r, "C4_boiler_turned_on_since_last_solve")

        # Scenario D: Power sensor goes unavailable for 1 interval when CONF_POWER_ENTITY is set
        c_unavail, t0 = make_coord(with_power_sensor=True)
        step_cycle(c_unavail, t0, do_solve_read=True)
        step_cycle(c_unavail, t0 + timedelta(minutes=15), do_solve_read=True)
        step_cycle(c_unavail, t0 + timedelta(minutes=30), do_solve_read=True, hp_power_w="unavailable")
        r_unavail_pow = month_summary(c_unavail, "D_power_sensor_unavailable_1_interval")

        # Check all scenarios produced poisoned month when they shouldn't
        assert r_before.get("saving_hybrid_cost") == "estimated" and r_before.get("savings_sek") is not None
        assert r_after_dhw.get("saving_hybrid_cost") == "not_counted" and r_after_dhw.get("savings_sek") is None
        assert r_after_recovery.get("saving_hybrid_cost") == "not_counted" and r_after_recovery.get("savings_sek") is None
        assert r_short.get("saving_hybrid_cost") == "not_counted" and r_short.get("savings_sek") is None
        assert r_disable.get("saving_hybrid_cost") == "not_counted" and r_disable.get("savings_sek") is None
        assert r_startup.get("saving_hybrid_cost") == "not_counted" and r_startup.get("savings_sek") is None
        assert r_cool.get("saving_hybrid_cost") == "not_counted" and r_cool.get("savings_sek") is None
        assert r_stale_r.get("saving_hybrid_cost") == "not_counted" and r_stale_r.get("savings_sek") is None
        assert r_unavail_pow.get("saving_hybrid_cost") == "not_counted" and r_unavail_pow.get("savings_sek") is None
    finally:
        dt_util.freeze(None)


def run_optimizer_probes() -> None:
    sep("DEFECT 2: Optimizer refill cap & DHW probes")
    p = ThermalParameters(
        mixing_valve_mode="manual",
        buffer_tank_volume=750.0,
        heat_loss_coefficient=0.25,
    )
    m = ThermalModel(p)
    opt = HeatPumpOptimizer(
        m,
        OptimizationConfig(
            horizon_hours=12.0,
            time_step_minutes=15.0,
            target_temp=21.0,
            min_temp=20.0,
            max_temp=22.0,
            comfort_weight=0.0,
            cycling_cost=0.0,
        ),
    )
    n = 48
    prices = np.full(n, 2.0)
    outdoor = np.full(n, -10.0)
    second_src = vs.SecondSource(
        capacity_kw=np.full(n, math.inf),
        hold_temp_c=None,
        design_spread_k=5.0,
    )
    source_cost = np.full(n, 0.05)
    t_start = datetime(2026, 1, 10, 0, 0, tzinfo=timezone.utc)

    for label, t_init in (("cold_start_18C", 18.0), ("matched_start_21C", 21.0), ("warm_start_22.5C", 22.5)):
        st = ThermalState(
            room_temperature=t_init,
            slab_temperature=t_init + 1.0,
            buffer_tank_temperature=35.0,
            outdoor_temperature=-10.0,
            dhw_temperature=50.0,
        )
        res = opt.optimize(
            inputs=SolveInputs(
                state=st,
                start_time=t_start,
                forecast=ForecastSeries(
                    prices=prices,
                    outdoor_temps=outdoor,
                    second_source=second_src,
                    source_cost=source_cost,
                ),
            )
        )
        # Recompute end states & check capped vs uncapped deferred costs
        base_traj = m.simulate_trajectory(
            st, np.array(res.baseline_power_schedule), WeatherSeries(outdoor_temps=outdoor), dt_hours=0.25,
        )
        opt_traj = m.simulate_trajectory(
            st, np.array(res.power_schedule), WeatherSeries(outdoor_temps=outdoor, second_source=second_src), dt_hours=0.25,
        )
        base_end = ThermalState(
            room_temperature=float(base_traj[0][-1]), slab_temperature=float(base_traj[1][-1]),
            buffer_tank_temperature=float(base_traj[4][-1]), outdoor_temperature=-10.0, dhw_temperature=50.0,
        )
        opt_end = ThermalState(
            room_temperature=float(opt_traj[0][-1]), slab_temperature=float(opt_traj[1][-1]),
            buffer_tank_temperature=float(opt_traj[4][-1]), outdoor_temperature=-10.0, dhw_temperature=50.0,
        )
        caps = opt._settlement_caps(outdoor)
        he_cap = opt._deferred_energy_cost(base_end, opt_end, prices, outdoor, caps=caps, source_price=0.05)
        he_uncap = opt._deferred_energy_cost(base_end, opt_end, prices, outdoor, caps=caps, source_price=None)
        sg_inferred = he_cap - res.deferred_energy_cost
        print(
            f"[{label}] baseline_cost={res.baseline_cost:.4f} predicted_cost={res.predicted_cost:.4f} "
            f"fuel_cost={res.fuel_cost} deferred_cost={res.deferred_energy_cost:.4f} "
            f"predicted_savings={res.predicted_savings:.4f} (exceeds_baseline={res.predicted_savings > res.baseline_cost}) "
            f"he_cap={he_cap:.4f} he_uncap={he_uncap:.4f} sg_inferred={sg_inferred:.4f}"
        )

    # Probe 2B: include_dhw=True with house_gap == 0 and dhw_gap != 0
    sep("DEFECT 2B: include_dhw=True caps DHW deficit with space boiler source_price")
    p_dhw = ThermalParameters(
        mixing_valve_mode="manual",
        buffer_tank_volume=750.0,
        heat_loss_coefficient=0.25,
        dhw_enabled=True,
    )
    opt_dhw = HeatPumpOptimizer(
        ThermalModel(p_dhw),
        OptimizationConfig(horizon_hours=12.0, time_step_minutes=15.0, comfort_weight=0.0, cycling_cost=0.0),
    )
    base_state = ThermalState(room_temperature=21.0, slab_temperature=22.0, buffer_tank_temperature=35.0, dhw_temperature=55.0)
    opt_state_cooler_dhw = ThermalState(room_temperature=21.0, slab_temperature=22.0, buffer_tank_temperature=35.0, dhw_temperature=45.0)
    caps_dhw = opt_dhw._settlement_caps(outdoor)
    dhw_uncap = opt_dhw._deferred_energy_cost(base_state, opt_state_cooler_dhw, prices, outdoor, include_dhw=True, caps=caps_dhw, source_price=None)
    dhw_cap = opt_dhw._deferred_energy_cost(base_state, opt_state_cooler_dhw, prices, outdoor, include_dhw=True, caps=caps_dhw, source_price=0.05)
    print(f"[DHW 55C vs 45C, identical house] dhw_uncap={dhw_uncap:.4f} SEK, dhw_cap_at_space_boiler_0.05={dhw_cap:.4f} SEK")
    assert dhw_uncap > 1.0 and dhw_cap < dhw_uncap


def run_unit_edge_probes() -> None:
    sep("UNIT EDGE CASES: hybrid_source, ledger round-trip, valve_store")
    cfg = {
        C.CONF_HYBRID_SOURCE_ENABLED: True,
        C.CONF_MIXING_VALVE_MODE: "manual",
        C.CONF_BUFFER_TANK_VOLUME: 750.0,
        C.CONF_HYBRID_SOURCE_COST: 0.5,
    }
    # Zero and negative dt_h, negative source_kwh, zero cost, None cost
    p_ok = {"hybrid_basis": True, "hybrid_reason": None, "hybrid_cost": 0.5}
    p_free = {"hybrid_basis": True, "hybrid_reason": None, "hybrid_cost": 0.0}
    print("settled dt=0:", hy.settled_snapshot(cfg, p_ok, (1.0, 0.0), 0.0))
    print("settled source_kwh=0:", hy.settled_snapshot(cfg, p_ok, (0.0, 0.0), 0.25))
    print("settled source_kwh=-0.1:", hy.settled_snapshot(cfg, p_ok, (-0.1, 0.0), 0.25))
    print("settled cost=0.0:", hy.settled_snapshot(cfg, p_free, (1.0, 0.0), 0.25))

    # valve_store.cap_deferred_cost & source_planned_sek edge cases
    print("cap_deferred_cost cases:", {
        "none_sp": vs.cap_deferred_cost(10.0, 5.0, None),
        "pos_gap_cap": vs.cap_deferred_cost(10.0, 5.0, 0.5),
        "neg_gap_cap": vs.cap_deferred_cost(-10.0, -5.0, 0.5),
        "mismatch_pos_cost_neg_gap": vs.cap_deferred_cost(10.0, -5.0, 0.5),
        "zero_gap": vs.cap_deferred_cost(10.0, 0.0, 0.5),
        "neg_sp": vs.cap_deferred_cost(10.0, 5.0, -0.5),
    })
    print("source_planned_sek cases:", {
        "scalar": vs.source_planned_sek(0.5, np.array([2.0, 4.0]), 0.25),
        "array_cost": vs.source_planned_sek(np.array([0.4, 0.6]), np.array([2.0, 4.0]), 0.25),
        "zero_cost": vs.source_planned_sek(0.0, np.array([2.0, 4.0]), 0.25),
        "zero_heat": vs.source_planned_sek(0.5, np.array([0.0, 0.0]), 0.25),
    })

    # Ledger persistence round-trip with fuel + hybrid_basis + unpriced + calibration_basis
    led = ledger_mod.MonthlyLedger()
    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
    for i in range(40):
        led.observe_spot_and_settle_savings(
            t0 + timedelta(minutes=15 * i),
            1.0,
            {"power": 1.0, "baseline_kw": 2.0, "hybrid_basis": True, "fuel": {"hybrid": [4.0, 0.5]}},
            0.25,
            0.25,
        )
    saved = json.dumps(led.as_dict())
    led2 = ledger_mod.MonthlyLedger.from_dict(json.loads(saved))
    now_check = datetime(2026, 2, 10, tzinfo=timezone.utc)
    r1 = led.savings_months(now_check, hybrid_configured=True)
    r2 = led2.savings_months(now_check, hybrid_configured=True)
    r3 = led2.savings_months(now_check, hybrid_configured=False)
    print("ledger round-trip parity:", r1 == r2, "removed parity:", r2 == r3, "row:", r1)


if __name__ == "__main__":
    run_coordinator_probes()
    run_optimizer_probes()
    run_unit_edge_probes()
