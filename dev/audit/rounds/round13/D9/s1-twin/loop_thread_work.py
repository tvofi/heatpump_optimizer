#!/usr/bin/env python3
"""Measure event-loop thread CPU per coordinator cycle and configured feature modules.

Metric definition:
  ``time.thread_time()`` on the event loop thread across one cycle (or one
  configured-feature burst / setup call), with executor and process-worker calls
  offloaded to a ``ThreadPoolExecutor(max_workers=1)`` so worker CPU is excluded.

Command:
  PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D9/s1-twin/loop_thread_work.py
Perturbation:
  --perturb open_meteo_10x  (10x Open-Meteo series points; expected up: loop_thread_ms rises linearly/quadratically)
  --perturb name_match_300  (300 EntityRecords vs 20; expected up: name_match thread_ms rises)

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  Baseline coordinator cycles and C1-C4 features stay under B3 (500 ms Pi at F=5);
  open_meteo mean_over and name_match scale with input length (provisional: true).

Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Intel Xeon @ 2.00GHz, 4 vCPU, Python 3.14.7, numpy 2.5.5, scipy 1.18.1
"""
from __future__ import annotations

import os

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import argparse
import asyncio
import concurrent.futures
import contextlib
import json
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from unittest import mock

import numpy as np

sys.path.insert(0, "tests/hastub")
sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import golden
import harness
import stress
from homeassistant.util import dt as dt_util
from heatpump_optimizer import (
    coordinator as coord_mod,
    device_prefill,
    name_match,
    notifier,
    open_meteo,
    power_guard,
    prefill_offer,
    pump_schedule,
    quick_setup,
    repairs,
    whatif,
)


def _swapins() -> int:
    try:
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except OSError:
        return 0


def _load1() -> float:
    return float(os.getloadavg()[0])


class _OffloadHass(harness.FakeHass):
    """FakeHass whose async_add_executor_job really executes off the loop thread."""

    def __init__(self, pool: concurrent.futures.ThreadPoolExecutor, exec_cpu_acc: list[float], *a, **k):
        super().__init__(*a, **k)
        self._pool = pool
        self._exec_cpu_acc = exec_cpu_acc
        self.bus = _FakeBus()

    async def async_add_executor_job(self, target, *args):
        loop = asyncio.get_running_loop()

        def _run():
            t0 = time.thread_time()
            try:
                return target(*args)
            finally:
                self._exec_cpu_acc[0] += time.thread_time() - t0

        return await loop.run_in_executor(self._pool, _run)

    async def async_block_till_done(self):
        return None


class _FakeBus:
    def __init__(self) -> None:
        self.events: list[tuple[str, dict[str, Any]]] = []

    def async_fire(self, event_type: str, event_data: dict[str, Any] | None = None) -> None:
        self.events.append((event_type, dict(event_data or {})))


def _build_coord(config: dict[str, Any], pool: concurrent.futures.ThreadPoolExecutor, exec_cpu_acc: list[float]):
    t0 = golden.START.replace(tzinfo=golden.SCENARIO_ZONE)
    hass = _OffloadHass(pool, exec_cpu_acc)
    for eid in config.get("pv_forecast_entities") or ():
        hass.states.set(
            eid,
            harness.FakeState(
                "0",
                attributes={
                    "detailedForecast": [
                        {
                            "period_start": (t0 + timedelta(minutes=30 * i)).isoformat(),
                            "pv_estimate": round(max(0.0, 5.0 * np.sin(np.pi * (i - 12) / 24.0)), 3)
                            if 12 <= i <= 36 else 0.0,
                        }
                        for i in range(48)
                    ]
                },
                last_updated=t0,
            ),
        )
    for key, val, unit in (
        ("indoor_temp_entity", "20.5", "°C"),
        ("outdoor_temp_entity", "-4.0", "°C"),
        ("dhw_temp_entity", "49.0", "°C"),
        ("house_power_entity", "3.2", "kW"),
        ("heat_pump_power_entity", "1.5", "kW"),
        ("buffer_tank_temp_entity", "42.0", "°C"),
        ("lower_floor_temp_entity", "20.0", "°C"),
    ):
        eid = config.get(key)
        if eid:
            hass.states.set(eid, harness.FakeState(val, attributes={"unit_of_measurement": unit}, last_updated=t0))
    entry = harness.FakeEntry(data=config)
    coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry)
    coord._prices = [
        {"total": round(0.6 + 0.8 * ((h % 12) / 12.0), 4), "starts_at": (t0 + timedelta(hours=h)).isoformat(), "level": "NORMAL"}
        for h in range(48)
    ]
    coord._weather_forecast = [
        {"datetime": (t0 + timedelta(hours=h)).isoformat(), "temperature": -5.0 + 3.0 * (h % 24) / 24.0, "wind_speed": 3.0, "precipitation": 0.0, "humidity": 85.0}
        for h in range(48)
    ]
    coord._solar_radiation_forecast = [
        max(0.0, 200.0 * (1.0 - abs(12 - (h % 24)) / 12.0)) for h in range(48)
    ]
    return coord, hass, entry, t0


@contextlib.contextmanager
def _offload_process(pool: concurrent.futures.ThreadPoolExecutor, exec_cpu_acc: list[float]):
    """Send _await_process to a worker thread so loop thread_time excludes solver CPU."""
    orig = coord_mod._await_process

    async def _threaded_process(hass, fn, *args):
        loop = asyncio.get_running_loop()

        def _run():
            t0 = time.thread_time()
            try:
                return fn(*args)
            finally:
                exec_cpu_acc[0] += time.thread_time() - t0

        return await loop.run_in_executor(pool, _run)

    coord_mod._await_process = _threaded_process
    try:
        yield
    finally:
        coord_mod._await_process = orig


async def _measure_cycle(coord) -> dict[str, float]:
    # Run one full cycle excluding external network fetches (prices/weather already seeded)
    orig_read = coord._async_read_inputs

    async def _fast_read():
        await coord._update_current_state()
        if coord._open_meteo is not None and coord._open_meteo.available:
            pass  # series already populated

    coord._async_read_inputs = _fast_read
    try:
        w0 = time.perf_counter()
        t0 = time.thread_time()
        data = await coord._async_update_data()
        coord.data = data
        loop_ms = (time.thread_time() - t0) * 1000.0
        wall_ms = (time.perf_counter() - w0) * 1000.0
    finally:
        coord._async_read_inputs = orig_read
    return {"loop_ms": loop_ms, "wall_ms": wall_ms, "solved": coord._optimization_result is not None}


def _make_open_meteo_client(hass, now: datetime, scale: int = 1) -> open_meteo.OpenMeteoSolar:
    client = open_meteo.OpenMeteoSolar(hass, 59.33, 18.06)
    base = now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=2)
    # Typical: 288 15-min forecast pts (3 days), 72 hourly pts, 432 10-min satellite pts (3 days)
    f_n = 288 * scale
    h_n = 72 * scale
    o_n = 432 * scale
    f_step = timedelta(minutes=15) / scale if scale > 1 else timedelta(minutes=15)
    h_step = timedelta(hours=1) / scale if scale > 1 else timedelta(hours=1)
    o_step = timedelta(minutes=10) / scale if scale > 1 else timedelta(minutes=10)
    f_times = tuple(base + f_step * (i + 1) for i in range(f_n))
    f_vals = tuple(float(max(0.0, 400.0 * np.sin(np.pi * (i % 96) / 96.0))) for i in range(f_n))
    h_times = tuple(base + h_step * (i + 1) for i in range(h_n))
    h_rh = tuple(75.0 for _ in range(h_n))
    h_snow = tuple(0.2 if i % 6 == 0 else 0.0 for i in range(h_n))
    o_times = tuple(base - timedelta(days=2) + o_step * (i + 1) for i in range(o_n))
    o_vals = tuple(float(max(0.0, 350.0 * np.sin(np.pi * (i % 144) / 144.0))) for i in range(o_n))
    client._forecast = open_meteo.IrradianceSeries(f_times, f_vals, f_step)
    client._humidity = open_meteo.IrradianceSeries(h_times, h_rh, h_step)
    client._snowfall = open_meteo.IrradianceSeries(h_times, h_snow, h_step)
    client._observed = open_meteo.IrradianceSeries(o_times, o_vals, o_step)
    client._last_success = now
    client._last_attempt = now
    return client


def _make_fake_entities(n: int) -> list[device_prefill.EntityRecord]:
    recs = []
    for i in range(n):
        recs.append(
            device_prefill.EntityRecord(
                platform="generic_modbus",
                unique_id=f"hp_device_probe_{i}",
                entity_id=f"sensor.my_heat_pump_probe_{i}_temperature",
                original_name=f"My Heat Pump Probe {i} Temperature",
                translation_key=f"probe_{i}_temperature",
                device_class="temperature",
                unit="°C",
                state_class="measurement",
            )
        )
    # Include a couple realistic matches
    if n >= 4:
        recs[0] = device_prefill.EntityRecord("generic_modbus", "hp_t4", "sensor.my_heat_pump_outdoor_temperature_t4", "My Heat Pump Outdoor Temperature T4", "outdoor_temperature", "temperature", "°C", "measurement")
        recs[1] = device_prefill.EntityRecord("generic_modbus", "hp_dhw", "sensor.my_heat_pump_dhw_tank_temperature", "My Heat Pump DHW Tank Temperature", "dhw_tank", "temperature", "°C", "measurement")
        recs[2] = device_prefill.EntityRecord("generic_modbus", "hp_t1", "sensor.my_heat_pump_supply_water_temperature_t1", "My Heat Pump Supply Water Temperature T1", "supply_water", "temperature", "°C", "measurement")
        recs[3] = device_prefill.EntityRecord("generic_modbus", "hp_tin", "sensor.my_heat_pump_return_water_temperature_tin", "My Heat Pump Return Water Temperature Tin", "return_water", "temperature", "°C", "measurement")
    return recs


async def _run_all(perturb: str) -> tuple[list[dict[str, Any]], float, float, float]:
    exec_cpu_acc = [0.0]
    rows: list[dict[str, Any]] = []
    tot_proc_s = 0.0
    tot_loop_s = 0.0

    # Zero-call counters for C5-C9 during periodic coordinator cycle
    c5_c9_calls = {"device_prefill": 0, "name_match": 0, "prefill_offer": 0, "quick_setup": 0, "repairs": 0}
    orig_dp = device_prefill.resolve_with_fallback
    orig_nm = name_match.matches
    orig_po = prefill_offer.offered
    orig_qs = quick_setup.derive
    orig_rp = repairs.async_create_fix_flow

    def _cnt(k, fn):
        def inner(*a, **kw):
            c5_c9_calls[k] += 1
            return fn(*a, **kw)
        return inner

    async def _acnt(k, fn):
        c5_c9_calls[k] += 1
        return await fn()

    device_prefill.resolve_with_fallback = _cnt("device_prefill", orig_dp)
    name_match.matches = _cnt("name_match", orig_nm)
    prefill_offer.offered = _cnt("prefill_offer", orig_po)
    quick_setup.derive = _cnt("quick_setup", orig_qs)

    def _rec(name: str, loop_ms: float, wall_ms: float, note: str = ""):
        pi_s = loop_ms * 5.0 / 1000.0
        rows.append({"name": name, "loop_ms": round(loop_ms, 3), "wall_ms": round(wall_ms, 3), "pi_s": round(pi_s, 4), "note": note})

    p_start = time.process_time()
    l_start = time.thread_time()

    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool, _offload_process(pool, exec_cpu_acc):
        # Warm up pool
        await asyncio.get_running_loop().run_in_executor(pool, lambda: None)

        # 1. All 6 coordinator scenarios (baseline loop-thread work per cycle)
        for name, cfg in golden.coordinator_scenarios().items():
            coord, hass, entry, t0 = _build_coord(dict(cfg), pool, exec_cpu_acc)
            res = await _measure_cycle(coord)
            _rec(f"cycle:{name}", res["loop_ms"], res["wall_ms"], note=f"solved={res['solved']}")

        # 2. C1 / C14: power_guard.py configured (fuse guard + power meter + DHW + curve lever)
        cfg_pg = {
            **golden.coordinator_scenarios()["coord_dhw"],
            "peak_guard_enabled": True,
            "peak_tariff_enabled": True,
            "peak_tariff_price_per_kw": 45.0,
            "main_fuse_amperes": 20,
            "house_power_entity": "sensor.house_power",
            "heat_pump_power_entity": "sensor.hp_power",
            "heat_curve_displace_entity": "number.displace",
            "peak_guard_margin_kw": 0.5,
        }
        coord_pg, hass_pg, entry_pg, t0 = _build_coord(cfg_pg, pool, exec_cpu_acc)
        res_pg = await _measure_cycle(coord_pg)
        _rec("cycle:feat_power_guard", res_pg["loop_ms"], res_pg["wall_ms"])

        # Burst of 60 meter events over one 15-min cycle (every 15 s, exceeding 10 s throttle!)
        class _Evt:
            def __init__(self, kw_val):
                self.data = {"new_state": harness.FakeState(f"{kw_val:.2f}", attributes={"unit_of_measurement": "kW"}, last_updated=t0)}
        t_ev0 = time.thread_time()
        w_ev0 = time.perf_counter()
        with mock.patch("heatpump_optimizer.coordinator.dt_util.now") as m_now:
            for i in range(60):
                m_now.return_value = t0 + timedelta(seconds=15 * i)
                coord_pg._on_power_event(_Evt(20.0 if i % 5 in (2, 3) else 4.0))
        _rec("burst:power_guard_60evt", (time.thread_time() - t_ev0) * 1000.0, (time.perf_counter() - w_ev0) * 1000.0, note=f"suppressing={coord_pg._peak_guard.suppressing}")

        # 3. C2 / C14: pump_schedule.py configured (VVC + space pump + buffer tank stop)
        cfg_ps = {
            **golden.coordinator_scenarios()["coord_two_zone"],
            "dhw_tank_volume": 200.0,
            "dhw_setpoint": 55.0,
            "dhw_min_temperature": 45.0,
            "dhw_windows": "06:00-08:30, 17:00-22:00",
            "vvc_pump_entity": "switch.vvc_pump",
            "vvc_lead_minutes": 15,
            "space_pump_entity": "switch.space_pump",
            "buffer_tank_volume": 500.0,
            "buffer_tank_temp_entity": "sensor.buffer_temp",
            "indoor_temp_entity": "sensor.indoor_temp",
            "lower_floor_temp_entity": "sensor.lower_temp",
            "outdoor_temp_entity": "sensor.outdoor_temp",
            "mixing_valve_mode": "throttle",
        }
        coord_ps, hass_ps, entry_ps, t0 = _build_coord(cfg_ps, pool, exec_cpu_acc)
        hass_ps.states.set("switch.vvc_pump", harness.FakeState("on", last_updated=t0))
        hass_ps.states.set("switch.space_pump", harness.FakeState("on", last_updated=t0))
        res_ps = await _measure_cycle(coord_ps)
        _rec("cycle:feat_pump_schedule", res_ps["loop_ms"], res_ps["wall_ms"])

        # Isolated _async_drive_pumps call
        t_dp0 = time.thread_time()
        w_dp0 = time.perf_counter()
        await coord_ps._async_drive_pumps()
        _rec("hook:pump_schedule_drive", (time.thread_time() - t_dp0) * 1000.0, (time.perf_counter() - w_dp0) * 1000.0)

        # 4. C3 / C14: open_meteo.py configured (288 15-min forecast + 72 hourly + 432 observed native)
        om_scale = 10 if perturb == "open_meteo_10x" else 1
        cfg_om = {
            **golden.coordinator_scenarios()["coord_dhw"],
            "solar_forecast_source": "open_meteo",
            "solar_latitude": 59.33,
            "solar_longitude": 18.06,
            "precip_type_enabled": True,
        }
        coord_om, hass_om, entry_om, t0 = _build_coord(cfg_om, pool, exec_cpu_acc)
        coord_om._open_meteo = _make_open_meteo_client(hass_om, t0, scale=om_scale)
        res_om = await _measure_cycle(coord_om)
        _rec(f"cycle:feat_open_meteo_{om_scale}x", res_om["loop_ms"], res_om["wall_ms"], note=f"f={len(coord_om._open_meteo._forecast.times)},o={len(coord_om._open_meteo._observed.times)}")

        # Also isolate _apply_open_meteo + overlay_humidity_snow + _parse_block
        midnight = t0.replace(hour=0, minute=0, second=0, microsecond=0)
        t_om0 = time.thread_time()
        w_om0 = time.perf_counter()
        coord_om._apply_open_meteo([0.0] * 96, 96, midnight, 0)
        hum = [80.0] * 96
        snow = [0.0] * 96
        open_meteo.overlay_humidity_snow(coord_om._open_meteo, hum, snow, midnight, timedelta(minutes=15), 0)
        _rec(f"hook:open_meteo_overlay_{om_scale}x", (time.thread_time() - t_om0) * 1000.0, (time.perf_counter() - w_om0) * 1000.0)

        # Isolate _parse_block for 288 15-min points + 432 satellite points
        fake_block_15 = {
            "time": [t.isoformat() for t in coord_om._open_meteo._forecast.times],
            "shortwave_radiation": list(coord_om._open_meteo._forecast.values),
        }
        fake_block_obs = {
            "time": [t.isoformat() for t in coord_om._open_meteo._observed.times],
            "shortwave_radiation": list(coord_om._open_meteo._observed.values),
        }
        t_pb0 = time.thread_time()
        w_pb0 = time.perf_counter()
        open_meteo._parse_block(fake_block_15, "shortwave_radiation")
        open_meteo._parse_block(fake_block_obs, "shortwave_radiation")
        _rec(f"hook:open_meteo_parse_{om_scale}x", (time.thread_time() - t_pb0) * 1000.0, (time.perf_counter() - w_pb0) * 1000.0)

        # Also measure Open-Meteo 10x unconditionally for scaling comparison if not already
        if om_scale == 1:
            om10 = _make_open_meteo_client(hass_om, t0, scale=10)
            coord_om._open_meteo = om10
            t_10 = time.thread_time()
            w_10 = time.perf_counter()
            coord_om._apply_open_meteo([0.0] * 96, 96, midnight, 0)
            open_meteo.overlay_humidity_snow(om10, [80.0] * 96, [0.0] * 96, midnight, timedelta(minutes=15), 0)
            _rec("scale:open_meteo_overlay_10x", (time.thread_time() - t_10) * 1000.0, (time.perf_counter() - w_10) * 1000.0)

        # 5. C4 / C14: notifier.py configured (all 5 event detectors firing + FloorReturnWatch!)
        cfg_nt = {
            **golden.coordinator_scenarios()["coord_dhw"],
            "floor_return_temp_entity": "sensor.floor_return",
        }
        coord_nt, hass_nt, entry_nt, t0 = _build_coord(cfg_nt, pool, exec_cpu_acc)
        saved_tasks = []
        nt = notifier.Notifier(hass_nt, entry_nt.entry_id, lambda coro: (coro.close(), saved_tasks.append(1))[1])
        nt._baseline = False
        frw = notifier.FloorReturnWatch(hass_nt, entry_nt.entry_id)
        # Attach via listener
        def _on_nt_upd():
            if coord_nt.data is not None:
                nt.handle(coord_nt.data)
                frw.handle(coord_nt.data, now=t0)
        coord_nt.async_add_listener(_on_nt_upd)
        res_nt = await _measure_cycle(coord_nt)
        _rec("cycle:feat_notifier", res_nt["loop_ms"], res_nt["wall_ms"])

        # Synthetic payload firing ALL 5 detectors + floor return silence
        rich_payload = {
            **(coord_nt.data or {}),
            "currency": "SEK",
            "min_temperature": 20.0,
            "plan_stale": True,
            "plan_age_minutes": 120.0,
            "insight": {"monthly_report": {"month": "2026-11", "total_sek": 1200.0}},
            "savings_months": [{"month": "2026-11", "savings_sek": 300.0, "savings_pct": 20.0}],
            "input_problems": [
                {"input": "outdoor_temp_entity", "problem": "stale", "age_minutes": 60, "max_age_minutes": 30},
                {"input": "floor_return_temp_entity", "problem": "unavailable", "entity_id": "sensor.floor_return"},
            ],
            "manual_plan": {
                "expires_at": (t0 + timedelta(hours=2)).isoformat(),
                "released_space": [{"step": 0, "reason": "floor"}],
                "released_dhw": [{"step": 1, "reason": "floor"}],
            },
            "horizon": {
                "t": [(t0 + timedelta(minutes=15 * i)).isoformat() for i in range(96)],
                "room": [18.5 if i == 10 else 20.5 for i in range(96)],
                "space_reason": ["comfort" for _ in range(96)],
            },
        }
        t_n0 = time.thread_time()
        w_n0 = time.perf_counter()
        nt.handle(rich_payload)
        frw.handle(rich_payload, now=t0)
        frw.handle(rich_payload, now=t0 + timedelta(minutes=65))
        _rec("hook:notifier_all5_fire", (time.thread_time() - t_n0) * 1000.0, (time.perf_counter() - w_n0) * 1000.0, note=f"events={len(hass_nt.bus.events)},saves={len(saved_tasks)}")

        # 6. Loop-thread overhead of async_simulate (capture_whatif + _whatif_solve + job_key pickle/sha256)
        cfg_wf = {
            **golden.coordinator_scenarios()["coord_all_features"],
            "price_tiles_enabled": True,
            "main_fuse_amperes": 20,
            "house_power_entity": "sensor.house_power",
        }
        coord_wf, hass_wf, entry_wf, t0 = _build_coord(cfg_wf, pool, exec_cpu_acc)
        await _measure_cycle(coord_wf)
        record = coord_wf._solve_record(coord_mod.plan_step_start(t0), coord_wf._forecast_arrays())
        t_wf0 = time.thread_time()
        w_wf0 = time.perf_counter()
        h_arr = coord_wf._forecast_arrays()
        snap = coord_mod._capture_whatif(coord_wf, h_arr, record)
        job = coord_wf._whatif_solve({"power_cap_kw": 3.0}, record.config, record.params, record.inputs.state, h_arr, record.inputs.start_time, True, snap)[:2]
        jk = whatif.job_key(job)
        _rec("hook:whatif_prep_job_key", (time.thread_time() - t_wf0) * 1000.0, (time.perf_counter() - w_wf0) * 1000.0, note=f"key_ok={jk is not None}")

        # 7. C5-C9: verify 0 calls on periodic cycle!
        c5_c9_zero = all(v == 0 for v in c5_c9_calls.values())
        _rec("check:c5_c9_cycle_calls", 0.0, 0.0, note=f"all_zero={c5_c9_zero},{c5_c9_calls}")

        # One-shot setup/repair flow timings (NOT on cycle)
        device_prefill.resolve_with_fallback = orig_dp
        name_match.matches = orig_nm
        prefill_offer.offered = orig_po
        quick_setup.derive = orig_qs

        nm_counts = (300,) if perturb == "name_match_300" else (20, 100, 300)
        for n_ent in nm_counts:
            ents = _make_fake_entities(n_ent)
            t_s0 = time.thread_time()
            w_s0 = time.perf_counter()
            res_dp = device_prefill.resolve_with_fallback(ents)
            prefill_offer.offered({"dev1": ents})
            _rec(f"setup:device_prefill+name_match_{n_ent}", (time.thread_time() - t_s0) * 1000.0, (time.perf_counter() - w_s0) * 1000.0, note=f"roles={len(res_dp.roles)}")

        t_q0 = time.thread_time()
        w_q0 = time.perf_counter()
        quick_setup.derive({"two_zone": True, "buffer_tank": True, "dhw_tank": True, "wood_furnace": True, "wood_buffer_tank": True})
        _rec("setup:quick_setup_derive", (time.thread_time() - t_q0) * 1000.0, (time.perf_counter() - w_q0) * 1000.0)

        t_r0 = time.thread_time()
        w_r0 = time.perf_counter()
        flow = await repairs.async_create_fix_flow(hass_nt, "scenario_external_offer", {"entry_id": entry_nt.entry_id})
        flow.hass = hass_nt
        flow.data = {"entry_id": entry_nt.entry_id}
        await flow.async_step_init(None)
        _rec("setup:repairs_fix_flow", (time.thread_time() - t_r0) * 1000.0, (time.perf_counter() - w_r0) * 1000.0)

    tot_proc_s = time.process_time() - p_start
    tot_loop_s = time.thread_time() - l_start
    return rows, tot_proc_s, tot_loop_s, exec_cpu_acc[0]


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("none", "open_meteo_10x", "name_match_300"), default="none")
    ap.add_argument("--json-out")
    args = ap.parse_args()

    ref_wall, ref_proc, ref_thr = stress.reference_solve()
    print(f"RESULT ref_proc_ms={ref_proc:.3f} ms")

    dt_util.freeze(golden.START.replace(tzinfo=golden.SCENARIO_ZONE))
    try:
        rows, tot_proc_s, tot_loop_s, exec_cpu_s = asyncio.run(_run_all(args.perturb))
    finally:
        dt_util.freeze(None)

    print("\n=== LOOP-THREAD WORK TABLE ===")
    for r in rows:
        print(f"{r['name']:36s} loop={r['loop_ms']:8.3f}ms wall={r['wall_ms']:8.3f}ms pi={r['pi_s']:7.4f}s {r['note']}")

    by_name = {r["name"]: r for r in rows}
    cycle_rows = [r for r in rows if r["name"].startswith("cycle:")]
    print(f"RESULT max_cycle_loop_ms={max(r['loop_ms'] for r in cycle_rows):.3f} ms")
    print(f"RESULT max_cycle_pi_s={max(r['pi_s'] for r in cycle_rows):.4f} s")
    print(f"RESULT cycle_over_b3_500ms_count={sum(1 for r in cycle_rows if r['pi_s'] > 0.5)} count")
    if "hook:open_meteo_overlay_1x" in by_name:
        print(f"RESULT open_meteo_overlay_1x_ms={by_name['hook:open_meteo_overlay_1x']['loop_ms']:.3f} ms")
    if "scale:open_meteo_overlay_10x" in by_name:
        print(f"RESULT open_meteo_overlay_10x_ms={by_name['scale:open_meteo_overlay_10x']['loop_ms']:.3f} ms")
    if "hook:open_meteo_overlay_10x" in by_name:
        print(f"RESULT open_meteo_overlay_10x_ms={by_name['hook:open_meteo_overlay_10x']['loop_ms']:.3f} ms")
    if "setup:device_prefill+name_match_300" in by_name:
        print(f"RESULT name_match_300_ms={by_name['setup:device_prefill+name_match_300']['loop_ms']:.3f} ms")
    if "setup:device_prefill+name_match_20" in by_name:
        print(f"RESULT name_match_20_ms={by_name['setup:device_prefill+name_match_20']['loop_ms']:.3f} ms")
    if "burst:power_guard_60evt" in by_name:
        print(f"RESULT power_guard_60evt_ms={by_name['burst:power_guard_60evt']['loop_ms']:.3f} ms")
    if "hook:pump_schedule_drive" in by_name:
        print(f"RESULT pump_schedule_drive_ms={by_name['hook:pump_schedule_drive']['loop_ms']:.3f} ms")
    if "hook:notifier_all5_fire" in by_name:
        print(f"RESULT notifier_all5_fire_ms={by_name['hook:notifier_all5_fire']['loop_ms']:.3f} ms")
    if "hook:whatif_prep_job_key" in by_name:
        print(f"RESULT whatif_prep_job_key_ms={by_name['hook:whatif_prep_job_key']['loop_ms']:.3f} ms")

    adj_proc_s = max(0.0, tot_proc_s - exec_cpu_s)
    tf = adj_proc_s / tot_loop_s if tot_loop_s > 0 else 1.0
    print(f"RESULT subtracted_exec_cpu_ms={exec_cpu_s * 1000.0:.2f} ms")
    print(f"RESULT loop_cpu_ms={tot_loop_s * 1000.0:.2f} ms")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={_load1():.3f} load")
    print(f"RESULT swapins={_swapins()} count")

    if args.json_out:
        Path(args.json_out).write_text(json.dumps({"ref_proc_ms": ref_proc, "rows": rows}, indent=2))


if __name__ == "__main__":
    main()
