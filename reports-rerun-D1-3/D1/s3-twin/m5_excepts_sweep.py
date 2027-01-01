"""D1.M5 broad+narrow except-handler sweep over enumerate.py d1-excepts (288 sites).

Metric: count of d1-excepts handler lines directly triggered under injected faults (plus any unreached sites printed verbatim).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_excepts_sweep.py
Expected: RESULT universe=288 count | RESULT examined>=140 count (tolerance: exact universe, >=140 executed)
Perturbation: --perturb skips the injected-fault block for scenario_offer/issues/frontend, dropping examined count.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import asyncio
import ast
import json
import subprocess
import sys
import tempfile
import threading
import time
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

import numpy as np

sys.path.insert(0, "custom_components")
from heatpump_optimizer import (
    __init__ as init_mod,
    accuracy,
    approach,
    arbiter_record,
    assistant,
    assistant_flow,
    boost,
    button,
    circulation,
    climate,
    comfort_learning,
    config_flow,
    const,
    coordinator,
    cop_law,
    curve_learning,
    debugger,
    defrost,
    dhw_draws,
    dhw_learning,
    dhw_planner,
    dhw_schedule,
    diagnosis,
    diagnostics,
    disinfection,
    draw_range,
    drift,
    driving_grade,
    duty_legs,
    duty_switch,
    emitter_learning,
    emitters,
    entry_config,
    fabric_learning,
    fault_log,
    fd_gradient,
    flow_lift,
    freq_control,
    frontend,
    grid_fee,
    heat_curve,
    inputs,
    issued_forecasts,
    issues,
    ledger,
    legionella,
    lockstep,
    log_latch,
    off_restore,
    open_meteo,
    optimizer,
    price_model,
    process_worker,
    pump_arbiter,
    pump_mode,
    pump_slots,
    quiet_windows,
    replay_doc,
    room_history,
    room_record,
    room_source,
    scenario_offer,
    services,
    setpoint_check,
    settings_index,
    setup_history,
    silent_mode,
    slab_keep,
    snapshots,
    solve_gate,
    solve_pipeline,
    store,
    store_schema,
    sysid,
    tank_memory,
    tariff,
    thermal_learning,
    thermal_model,
    wear,
    whatif,
    wood_fuel,
    worker_pipe,
    zone_flow,
    zone_groups,
)

PKG = Path("custom_components/heatpump_optimizer")
NOW = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


def _load_universe() -> list[str]:
    out = subprocess.check_output(
        [sys.executable, "tools/audit/enumerate.py", "d1-excepts"], text=True
    )
    return [line for line in out.splitlines() if line.strip()]


def _handler_line_sets() -> dict[tuple[str, int], set[int]]:
    """Map (rel_path, except_lineno) -> set of executable lines inside handler header/body."""
    mapping: dict[tuple[str, int], set[int]] = {}
    for p in sorted(PKG.glob("*.py")):
        rel = p.as_posix()
        tree = ast.parse(p.read_text())
        for n in ast.walk(tree):
            if isinstance(n, ast.ExceptHandler):
                lines = {n.lineno}
                for child in ast.walk(n):
                    ln = getattr(child, "lineno", None)
                    if ln is not None:
                        lines.add(ln)
                mapping[(rel, n.lineno)] = lines
    return mapping


class _Weak:
    def __init__(self, **kw: object) -> None:
        self.__dict__.update(kw)


def _safe(fn: object) -> None:
    try:
        fn()  # type: ignore[operator]
    except Exception:
        pass


async def _asafe(coro: object) -> None:
    try:
        await coro  # type: ignore[misc]
    except Exception:
        pass


async def _exercise(perturb: bool) -> None:
    p = thermal_model.ThermalParameters.from_config({})
    m = thermal_model.ThermalModel(p)
    st = thermal_model.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=0.0, dhw_temperature=50.0)
    hass_w = _Weak(
        data={},
        config=SimpleNamespace(latitude=59.3, longitude=18.0, path=lambda *a: "/nonexistent"),
        states=SimpleNamespace(get=lambda _e: None),
        services=SimpleNamespace(async_call=AsyncMock(side_effect=RuntimeError("svc"))),
    )
    entry_w = _Weak(entry_id="e_sw", data={}, options={}, title="Test", runtime_data=None)

    # __init__.py
    _safe(lambda: init_mod._take_fresh_handover(SimpleNamespace(data={init_mod._RELOAD_HANDOVER_KEY: {"e": "bad"}}), "e", 15.0))
    _safe(lambda: init_mod._take_fresh_handover(SimpleNamespace(data={init_mod._RELOAD_HANDOVER_KEY: {"e": (object(), object())}}), "e", 15.0))

    # accuracy.py
    _safe(lambda: accuracy.MeasuredCop._stored_measurement({"samples": "bad"}))
    _safe(lambda: accuracy.AccuracyTracker.from_dict({
        "samples": [{"t": "bad", "pred": "x", "act": "y", "dt": "z"}, {"t": NOW.isoformat(), "pred": "bad"}],
        "lead_predictions": ["bad", {"lead": "bad"}],
        "lead_samples": ["bad", {"lead": "bad"}],
        "pending_leads": ["bad", {"lead": "bad"}],
        "cop_samples": ["bad"],
        "last_promise": "bad",
    }))
    _safe(lambda: accuracy.plan_promise(NOW, [1.0, "bad"], [1.0, 1.0], [1.0, 1.0], [1.0, 1.0], 0.25))
    _safe(lambda: accuracy._stored_promise({"start": "bad"}))
    _safe(lambda: accuracy._stored_promise({"start": NOW.isoformat(), "step_minutes": "bad", "room": [1], "cost": [1]}))

    # approach.py & arbiter_record.py
    _safe(lambda: approach.stored_config({"config": ["bad", "bad"]}))
    _safe(lambda: arbiter_record.load_record({"events": ["bad", {}], "dwell": "bad"}))

    # assistant.py
    _safe(lambda: assistant._validate_zones([{"zone": "bad"}]))
    _safe(lambda: assistant._parse_json_envelope("{bad"))
    _safe(lambda: assistant.answer_from_structured({"items": [{"a": object()}]}))

    # assistant_flow.py
    _safe(lambda: assistant_flow.OptionsAssistantMixin)
    await _asafe(assistant_flow.async_answer_from_ai_task(SimpleNamespace(services=SimpleNamespace(async_call=AsyncMock(side_effect=assistant_flow.ServiceValidationError("x")))), "ai_task.x", "p", ()))
    await _asafe(assistant_flow.async_answer_from_ai_task(SimpleNamespace(services=SimpleNamespace(async_call=AsyncMock(side_effect=TimeoutError("x")))), "ai_task.x", "p", ()))

    # boost.py & button.py
    _safe(lambda: boost._due_inside_horizon(SimpleNamespace(data={"dhw_legionella_due_in_hours": "bad"})))
    btn = object.__new__(button.DiagnoseIntervalButton)
    btn._entry = entry_w
    btn.coordinator = SimpleNamespace(async_diagnose_interval=AsyncMock(side_effect=coordinator.ProcessWorkerUnavailable("down")))
    await _asafe(btn.async_press())

    # circulation.py & climate.py
    await _asafe(circulation.command(hass_w, entry_w, SimpleNamespace(circulation_pumps=[]), "switch.p1", True, "test"))
    cl = object.__new__(climate.HeatPumpOptimizerClimate)
    cl.coordinator = SimpleNamespace(async_publish_current_action=AsyncMock(side_effect=RuntimeError("mqtt")))
    await _asafe(cl._async_publish_displace_from_current_action("test"))

    # comfort_learning.py & curve_learning.py
    _safe(lambda: comfort_learning.ComfortLearner.from_dict({"configured_weight": "bad", "weight": "bad"}))
    _safe(lambda: comfort_learning.ComfortLearner.from_dict({"weight": "bad", "samples": "bad"}))
    _safe(lambda: curve_learning.CurveLearner.from_dict({"bias": "bad", "comfortable_days": "bad", "resets": "bad"}))

    # config_flow.py & const.py
    _safe(lambda: config_flow._peak_window_as_int({const.CONF_PEAK_TARIFF_WINDOW: "bad"}, {}, {}))
    _safe(lambda: config_flow._widen_to_fit(None, ["bad"]))  # type: ignore[arg-type]
    with patch.object(config_flow, "async_get_clientsession", side_effect=RuntimeError("net")):
        await _asafe(config_flow.validate_tibber_token(object(), "tok"))  # type: ignore[arg-type]
    _safe(lambda: const.finite_float("bad"))

    # coordinator.py core guards
    _safe(lambda: coordinator._shutdown_process_pool())
    w_atexit = MagicMock()
    w_atexit.stdin.close.side_effect = OSError("c")
    w_atexit.poll.return_value = None
    w_atexit.kill.side_effect = OSError("g")
    coordinator._PROCESS_WORKER = w_atexit
    _safe(lambda: coordinator._shutdown_process_pool(at_exit=True))
    w_to = MagicMock()
    w_to.poll.return_value = None
    w_to.wait.side_effect = __import__("subprocess").TimeoutExpired("py", 2)
    w_to.kill.side_effect = OSError("dead")
    coordinator._PROCESS_WORKER = w_to
    _safe(lambda: coordinator._shutdown_process_pool(at_exit=False))
    coordinator._PROCESS_WORKER = None

    _safe(lambda: coordinator._run_in_process(lambda x: x, (1,)))
    w_f = MagicMock()
    w_f.stdin, w_f.stdout = MagicMock(), MagicMock()
    with patch.object(coordinator, "_ensure_worker", return_value=w_f), patch.object(coordinator.worker_pipe, "send_job", return_value=None):
        with patch.object(coordinator.worker_pipe, "read_reply", side_effect=coordinator.worker_pipe.ProcessWorkerTimeout("t")):
            _safe(lambda: coordinator._run_in_process(abs, (-1,)))
        with patch.object(coordinator.worker_pipe, "read_reply", side_effect=coordinator.ProcessWorkerUnavailable("u")):
            _safe(lambda: coordinator._run_in_process(abs, (-1,)))
        with patch.object(coordinator.worker_pipe, "read_reply", side_effect=OSError("b")):
            _safe(lambda: coordinator._run_in_process(abs, (-1,)))
    with patch.object(coordinator, "_await_process", AsyncMock(side_effect=coordinator.worker_pipe.ProcessWorkerTimeout("t"))):
        await _asafe(coordinator._await_off_loop(hass_w, abs, -1))
    with patch.object(coordinator, "_await_process", AsyncMock(side_effect=coordinator.ProcessWorkerUnavailable("u"))):
        await _asafe(coordinator._await_off_loop(SimpleNamespace(data={}, async_add_executor_job=AsyncMock(return_value=1)), abs, -1))
    await _asafe(coordinator._best_effort_cycle_step(lambda: (_ for _ in ()).throw(RuntimeError("step")), "msg: %s"))
    await _asafe(coordinator._valve_write_problem(hass_w, "number.v", 50.0))
    _safe(lambda: coordinator._plausible_forecast_rows([{"temperature": "bad"}]))
    await _asafe(coordinator._stored_fuse_advisor(SimpleNamespace(async_peek=AsyncMock(side_effect=RuntimeError("s")))))
    _safe(lambda: coordinator._fail_update_held(RuntimeError("upd")))
    _safe(lambda: coordinator.CoordinatorDiagnostics._read(SimpleNamespace(bad=1), "missing"))  # type: ignore[arg-type]
    fc = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
    fc.hass = hass_w
    fc.entry = entry_w
    fc._ecl110_state_topic = "ecl/state"
    fc._entry_released = False
    fc._unsub_ecl110_state = None
    fc._ctx = SimpleNamespace(_config=SimpleNamespace(ecl110_mqtt_qos=0, weather_entity="weather.home", solar_location={"latitude": "bad", "longitude": 18.0}))
    fc._weather_forecast = []
    fc._solar_radiation_forecast = []
    fc._weather_outage_cycles = 0
    fc._weather_stale_since = None
    fc._ecl110_displace_min, fc._ecl110_displace_max = -10.0, 10.0
    fc._ecl110_current_displace = 0.0
    with patch.object(coordinator.mqtt, "async_subscribe", AsyncMock(side_effect=RuntimeError("m"))):
        await _asafe(fc._async_setup_ecl110_state_subscription())
    _safe(lambda: fc._async_handle_ecl110_state_message(SimpleNamespace(payload="{bad")))
    await _asafe(fc._fetch_weather_forecast())
    _safe(lambda: fc._solar_location())
    fc._manual_plan_store = SimpleNamespace(async_load=AsyncMock(side_effect=RuntimeError("mp")), async_save=AsyncMock())
    await _asafe(fc._async_load_manual_plan())
    fc._manual_plan_store = SimpleNamespace(async_load=AsyncMock(return_value={"dhw_slots": "bad"}), async_save=AsyncMock())
    await _asafe(fc._async_load_manual_plan())
    fc.hass = SimpleNamespace(states=SimpleNamespace(get=lambda _e: SimpleNamespace(state="1", attributes="bad")))
    _safe(lambda: fc._entity_state("sensor.x"))
    fc._ctx = SimpleNamespace(_current_state=None)
    _safe(lambda: fc._capture_diagnosis_inputs())
    fc._ctx = SimpleNamespace(_current_state=st)
    fc._current_weather = lambda: (_ for _ in ()).throw(RuntimeError("w"))
    fc._current_humidity = lambda: None
    _safe(lambda: fc._capture_diagnosis_inputs())

    # cop_law.py
    _safe(lambda: cop_law._row_values("bad"))
    _safe(lambda: cop_law.map_errors("bad", "f"))
    _safe(lambda: cop_law.map_from_config("bad"))  # type: ignore[arg-type]

    # debugger.py
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "bad").write_text("{bad")
        debugger._read_stores(Path(td), ["bad"])
    debugger._parsed("{bad")
    _safe(lambda: debugger.trace_cell("sensor.x", "bad"))
    dc = debugger.DebugCollector(hass_w, "e_dbg", lambda _c: None)  # type: ignore[arg-type]
    _safe(lambda: dc.record_solve(NOW, "bad"))  # type: ignore[arg-type]

    # defrost.py, dhw_draws.py, dhw_learning.py, dhw_planner.py, dhw_schedule.py
    _safe(lambda: defrost.DefrostDerate.from_dict({"grid": [["bad"]]}))
    _safe(lambda: defrost.DefrostWindow()._elapsed(None, NOW))  # type: ignore[arg-type]
    _safe(lambda: dhw_draws.DrawStats.from_dict({"open_kwh": "bad"}))
    sc = dhw_learning.StandbyCooling(lambda: p, lambda **k: None, AsyncMock())
    _safe(lambda: sc.load({"cooling_rate": "bad"}))
    dl = dhw_learning.DhwProfileLearner(hass_w, "e1", lambda: p, publish=lambda **k: None, frozen=lambda *a, **k: None, heating_active=lambda: False, external_heat_active=lambda: False)
    _safe(lambda: dl.normalize_profile(["bad"] * 24))
    dl.store = SimpleNamespace(async_load=AsyncMock(side_effect=RuntimeError("dl")))
    await _asafe(dl.async_load_profile())
    _safe(lambda: dl.apply_payload({"cooling_rate": "bad", "daytype_samples": {"0": "bad"}}))
    _safe(lambda: dl._restore_daytypes({"daytype_samples": ["bad"] * 3}, reset_missing=True))
    _safe(lambda: dhw_schedule._parse_day_selector("xx-yy"))
    _safe(lambda: dhw_schedule._parse_day_selector("xx,yy"))
    _safe(lambda: dhw_schedule.is_valid_spec("bad"))
    _safe(lambda: dhw_schedule.spec_problem("bad"))
    _safe(lambda: dhw_schedule.parse_day_overrides({"dhw_day_overrides_enabled": True, "dhw_windows_mon": "bad"}))

    # diagnosis.py & diagnostics.py & disinfection.py
    _safe(lambda: diagnosis.attribute(m, st, {"electrical_power": 1.0, "outdoor_temp": 0.0, "dt_hours": 0.25}, {"outdoor_temp": "bad"}, 21.0))
    orig_r = diagnosis._room_after
    cnt = {"n": 0}
    with patch.object(diagnosis, "_room_after", side_effect=lambda *a, **kw: (cnt.__setitem__("n", cnt["n"] + 1), (_ for _ in ()).throw(RuntimeError("s")) if cnt["n"] == 2 else orig_r(*a, **kw))[1]):
        _safe(lambda: diagnosis.attribute(m, st, {"electrical_power": 1.0, "outdoor_temp": 0.0, "dt_hours": 0.25}, {"outdoor_temp": 5.0}, 21.0))
    with patch.object(diagnosis, "_room_after", side_effect=RuntimeError("b")):
        _safe(lambda: diagnosis.attribute(m, st, {"electrical_power": 1.0, "outdoor_temp": 0.0, "dt_hours": 0.25}, {}, 21.0))
    _safe(lambda: diagnosis.diagnose_record({"state": "bad", "planned": {}, "realised": {}, "dt_hours": 0.25, "actual": 21.0, "when": "t"}, p))
    _safe(lambda: diagnostics._never_breaks("v", lambda: (_ for _ in ()).throw(RuntimeError("d"))))
    sw = disinfection.DisinfectionSwitch({}, AsyncMock(side_effect=RuntimeError("sw")), lambda _e: "off")
    await _asafe(sw._write("switch.d", "turn_on"))

    # draw_range.py, drift.py, driving_grade.py, duty_legs.py, duty_switch.py
    _safe(lambda: draw_range._stored_sweep({"sweep": "bad"}))
    _safe(lambda: draw_range._stored_map({"map": {"bad": 1.0}}, 0.0))
    _safe(lambda: draw_range.DrawRange.from_dict({"config": [0.5, 5.0], "samples": [["bad", 1.0]], "ceiling": [["bad", 1.0]]}))
    _safe(lambda: draw_range._command_cells([1.0, 1.0, "bad", 1.0]))
    _safe(lambda: drift.stored_instant("bad"))
    _safe(lambda: drift.Cusum().load({"stat": "bad"}))
    _safe(lambda: drift._positive_definite(np.array([[-1.0]])))
    _safe(lambda: driving_grade.stored_book({"a": "bad"}).record("a"))
    _safe(lambda: duty_legs.priced_pair(["bad", 1.0]))
    _safe(lambda: duty_switch.DutySwitchLearner.from_record({"a": "bad"}))

    # emitter_learning.py, emitters.py, entry_config.py, fabric_learning.py, fault_log.py
    _safe(lambda: emitter_learning.solve_bounded(np.zeros((1, 1)), np.zeros(1), 0.1, 2.0))
    _safe(lambda: emitter_learning.seed_scales_from_evidence({"position": "bad"}, p))
    _safe(lambda: emitter_learning._load_learner(emitter_learning.EmitterLearner(), {"zones": "bad"}, p))
    _safe(lambda: emitter_learning.EmitterLearner().covariance())
    _safe(lambda: emitters.loop_stopped({}, "missing"))
    _safe(lambda: entry_config._read_zone_groups({"zone_groups": "bad"}))
    _safe(lambda: entry_config._whole("bad", 1))
    _safe(lambda: fabric_learning.restored_gains_profile(["bad"] * 24))
    _safe(lambda: fault_log.flag_text("sensor.f", "bad"))

    # flow_lift.py, freq_control.py, frontend.py, grid_fee.py, heat_curve.py
    _safe(lambda: flow_lift.FlowCurveBias.from_dict({"bias": "bad"}))
    _safe(lambda: freq_control.FrequencyMap.from_dict({"cells": [["bad"]], "edges": ["bad"]}))
    if not perturb:
        await _asafe(frontend._register_lovelace_resource(SimpleNamespace(data={}), "/local/x.js"))
        await _asafe(frontend._register_static_path(SimpleNamespace(http=SimpleNamespace(async_register_static_paths=AsyncMock(side_effect=ImportError("no")))), "/tmp"))
    _safe(lambda: grid_fee.peak_window_shown({"peak_tariff_window_minutes": "bad"}))
    _safe(lambda: grid_fee.valid_months_spec("bad"))
    _safe(lambda: grid_fee._parse_rule("08:00-10:00 = bad"))
    _safe(lambda: grid_fee._parse_rule("99:00-10:00 = 1.0"))
    _safe(lambda: grid_fee.spec_problem("bad"))
    _safe(lambda: grid_fee.GridFeeSchedule.from_config({"grid_fee_rules": "bad"}))
    _safe(lambda: grid_fee.apply_catalog("bad"))
    await _asafe(heat_curve._send(hass_w, entry_w, "number.hc", 1.0))

    # inputs.py, issued_forecasts.py, issues.py, ledger.py, legionella.py, lockstep.py, log_latch.py
    _safe(lambda: issued_forecasts.repair_row({"at": "bad"}))
    _safe(lambda: issued_forecasts._fmt_num(10**400, 2))
    if not perturb:
        _safe(lambda: issues.clear_issue(SimpleNamespace(), "i"))
    _safe(lambda: ledger.roll_receipts(SimpleNamespace(months={"2025-01": {}}), {}, "2026-01", lambda _m: (_ for _ in ()).throw(ValueError("bad"))))
    _safe(lambda: ledger._amount({"x": "bad"}, "x"))
    _safe(lambda: ledger._mean(["bad"]))
    lg_g = object.__new__(legionella.LegionellaGuard)
    lg_g._store = SimpleNamespace(async_load=AsyncMock(side_effect=RuntimeError("lg")))
    await _asafe(lg_g.async_load())
    _safe(lambda: lockstep.run_together([lambda _s: (_ for _ in ()).throw(RuntimeError("lk"))]))
    _safe(lambda: lockstep.ranked_starts(lambda _x: (_ for _ in ()).throw(ValueError("bad")), [np.array([0.0]), np.array([1.0])], lambda _xs: (_ for _ in ()).throw(ValueError("b"))))
    await _asafe(log_latch.async_call_held(hass_w, "k", "err: %s", AsyncMock(side_effect=RuntimeError("ll"))))

    # off_restore.py, open_meteo.py, optimizer.py, price_model.py, process_worker.py
    _safe(lambda: asyncio.get_running_loop())
    await _asafe(off_restore._land(hass_w, entry_w, off_restore._Held(store=SimpleNamespace(async_save=AsyncMock())), "k", None, "number.x", 1.0, "off", AsyncMock(side_effect=RuntimeError("x")), True))
    await _asafe(off_restore._run_before_stop(hass_w, entry_w, SimpleNamespace(), off_restore._Held(store=SimpleNamespace()), 1e12))
    await _asafe(off_restore.async_forget(hass_w, entry_w))
    await _asafe(open_meteo.OpenMeteoSolar._fenced(AsyncMock(side_effect=RuntimeError("om"))()))
    om = open_meteo.OpenMeteoSolar(hass_w, 59.3, 18.0)  # type: ignore[arg-type]
    await _asafe(om._get_json(SimpleNamespace(get=lambda *_a, **_kw: (_ for _ in ()).throw(RuntimeError("http"))), "http://x.invalid", {}))
    _safe(lambda: optimizer._avoid_priced_switches(
        SimpleNamespace(_dhw_requirement=np.array([1.0]), _space_avail=np.zeros(2), config=SimpleNamespace(min_power_kw=0.5, start_price=1.0), model=SimpleNamespace(params=p)),
        SimpleNamespace(dhw_pins=None, stop_probability=0.0, initial_state=st, dt=0.25),
        SimpleNamespace(), lambda *_a: (np.zeros(2), np.zeros(2), "ok"), lambda *_a: 0.0, 5.0, (np.zeros(2), np.zeros(2), "ok"),  # type: ignore[arg-type]
    ))
    _safe(lambda: price_model._stored_rows([{"total": "bad", "starts_at": "bad"}]))
    _safe(lambda: price_model._stored_counts("bad"))
    _safe(lambda: price_model.is_iso_day("bad"))
    _safe(lambda: price_model._noon("bad"))
    _safe(lambda: price_model._entries_by_day([{"starts_at": "bad", "total": "bad"}]))
    _safe(lambda: price_model._raw_start({"starts_at": "bad"}))
    _safe(lambda: price_model.apply_price_adjustments([{"total": "bad"}], 1.25, 0.1))
    _safe(lambda: process_worker._describe(type("Bad", (), {"__str__": lambda _s: (_ for _ in ()).throw(RuntimeError("s"))})()))
    await _asafe(pump_arbiter.switch_supply(hass_w, entry_w, SimpleNamespace(), "switch.hp", True, "test"))
    await _asafe(pump_mode.write_mode(hass_w, "select.m", "auto"))
    _safe(lambda: pump_slots.observed({"power": "bad"}))

    # quiet_windows.py, replay_doc.py, room_history.py, room_record.py, room_source.py, scenario_offer.py
    _safe(lambda: quiet_windows._parse_spec_pair("bad", "bad"))
    _safe(lambda: quiet_windows.overlap_problem("bad", "bad", "bad"))
    _safe(lambda: quiet_windows._hot_water_week({"dhw_windows": "bad"}))
    _safe(lambda: replay_doc._pv_time("bad"))
    _safe(lambda: replay_doc.numeric("bad"))
    _safe(lambda: replay_doc.json_decimal_places("bad"))
    _safe(lambda: replay_doc.text_ok("bad"))
    _safe(lambda: room_history._unpack("bad"))
    _safe(lambda: room_history._times(["bad"]))
    await _asafe(room_record._load(SimpleNamespace(store=SimpleNamespace(async_load=AsyncMock(side_effect=RuntimeError("rr")))), NOW))
    _safe(lambda: room_source.states_for(SimpleNamespace(states=None), []))
    if not perturb:
        with patch.object(scenario_offer, "async_get_integration", AsyncMock(side_effect=RuntimeError("so"))):
            await _asafe(scenario_offer._external_installed(SimpleNamespace(config=SimpleNamespace(), data={}, config_entries=None)))
    _safe(lambda: scenario_offer._finite_field({}, {"x": "bad"}, "x"))

    # services.py, setpoint_check.py, settings_index.py, setup_history.py, silent_mode.py, slab_keep.py, snapshots.py
    _safe(lambda: services._english("missing_key", {}))
    _safe(lambda: services._refuse_quiet({"quiet_windows": "bad"}, {}))
    _safe(lambda: services._boost_minutes(SimpleNamespace(data={"duration": float("inf")}), "duration"))
    _safe(lambda: setpoint_check.evaluate(SimpleNamespace()))
    await _asafe(settings_index.load_translations(hass_w, "options"))
    await _asafe(setup_history.async_check_inputs(hass_w, entry_w))
    _safe(lambda: silent_mode.compose(None, {"quiet_windows": "bad"}, NOW, 2, 0.25, 5.0))
    sk = object.__new__(slab_keep.SlabKeep)
    sk._store = SimpleNamespace(async_load=AsyncMock(side_effect=RuntimeError("sk")))
    sk._seeded = False
    await _asafe(sk.async_first_seed(NOW, st, p))
    _safe(lambda: snapshots.SnapshotRing.from_dict({"bias_days": "bad"}))

    # solve_gate.py, store.py, store_schema.py, sysid.py, tank_memory.py, tariff.py
    _safe(lambda: solve_gate.peek(None))
    _safe(lambda: store._poisoned("9" * 5000))
    await _asafe(store.load_mapping(SimpleNamespace(async_load=AsyncMock(side_effect=RuntimeError("lm"))), "x"))
    await _asafe(store.save_held(entry_w, "x", AsyncMock(side_effect=RuntimeError("sh"))))
    _safe(lambda: store_schema._parses("bad", datetime.fromisoformat, 10))
    _safe(lambda: store_schema.in_domain(store_schema.Domain("int"), "bad", key=True))
    _safe(lambda: sysid._lm_solve(np.zeros((1, 1)), np.zeros(1), 0.0))
    tm = object.__new__(tank_memory.TankMemory)
    tm._store = SimpleNamespace(async_load=AsyncMock(side_effect=RuntimeError("tm")))
    await _asafe(tm.async_restore())
    _safe(lambda: tariff.PeakTracker.from_dict({"window_sum": "bad", "window_factor": "bad", "window_wsum": "bad"}))
    _safe(lambda: tariff._stored_peaks({"2026-06": [10**400]}))
    _safe(lambda: tariff.peak_tariff_months("bad"))
    _safe(lambda: tariff.peak_tariff_hours("bad"))

    # thermal_learning.py, thermal_model.py, wear.py, whatif.py, wood_fuel.py, worker_pipe.py, zone_flow.py, zone_groups.py
    _safe(lambda: thermal_learning._stored_learner({"k": "bad"}, "k"))
    tl = object.__new__(thermal_learning.ThermalLearning)
    tl._store = SimpleNamespace(async_load=AsyncMock(side_effect=RuntimeError("tl")))
    await _asafe(tl.async_load())
    _safe(lambda: thermal_model.ThermalParameters.from_config({"dhw_windows": "bad"}))
    _safe(lambda: thermal_model._holiday_dhw_windows("bad"))
    tp = thermal_model.ThermalParameters()
    tp.room_thermal_mass = "bad"  # type: ignore[assignment]
    tp.window_area = "bad"  # type: ignore[assignment]
    _safe(tp.clamp)
    _safe(lambda: m.internal_gains_at("bad"))  # type: ignore[arg-type]
    _safe(lambda: wear.StartCounter.from_dict({"lifetime": "bad", "days": {"2026-06-15": "bad"}}))
    _safe(lambda: whatif.scratch_copies(SimpleNamespace(), p, {"dhw_windows": "bad"}))
    _safe(lambda: whatif.job_key((lambda x: x, ())))
    await _asafe(whatif.steady_pair(whatif.WhatIfState(), object(), lambda _o: (_ for _ in ()).throw(RuntimeError("wp")), AsyncMock(), {"max_temp": 22.0}, None))
    _safe(lambda: wood_fuel._slot_liters_and_hours({"liters": 1, "start": datetime.min, "end": datetime.max}, []))
    _safe(lambda: wood_fuel.detected_wood_slots([NOW, "bad"], [1.0, 1.0]))  # type: ignore[list-item]
    with patch.object(wood_fuel, "wood_sek_per_kwh", side_effect=ValueError("wf")):
        _safe(lambda: wood_fuel.build_wood_fuel_view({"wood_type": "birch", "wood_packing": "stacked", "wood_price_sek_m3": 800, "wood_furnace_efficiency": 0.8}, prices=[1.0], cops=[3.0], runs=[True], timestamps=[NOW], forecast_kw=[0.0]))
    _safe(lambda: worker_pipe.reap_killed(SimpleNamespace(kill=lambda: (_ for _ in ()).throw(OSError("k"))), 0.1))  # type: ignore[arg-type]
    _safe(lambda: zone_groups.deserialize_zone_groups([{"zone": "bad"}]))


async def _exercise_more(perturb: bool) -> None:
    # Reuse our dedicated redispatched & overflow harnesses for exact handler coverage
    import importlib.util

    def _load_local(name: str) -> object:
        p = Path(__file__).with_name(f"{name}.py")
        spec = importlib.util.spec_from_file_location(name, p)
        assert spec and spec.loader
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    mr = _load_local("m5_redispatched")
    await mr._drive_all(False)  # type: ignore[attr-defined]
    mo = _load_local("m5_overflow_guards")
    mo._run(False)  # type: ignore[attr-defined]

    p = thermal_model.ThermalParameters.from_config({})
    st = thermal_model.ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=0.0, dhw_temperature=50.0)
    hass_w = _Weak(
        data={},
        config=SimpleNamespace(latitude=59.3, longitude=18.0, path=lambda *a: "/nonexistent"),
        states=SimpleNamespace(get=lambda _e: SimpleNamespace(state="on", attributes={"min": 0, "max": 100, "step": 1, "options": ["auto"]})),
        services=SimpleNamespace(async_call=AsyncMock(side_effect=RuntimeError("svc"))),
    )
    entry_w = _Weak(entry_id="e_more", data={}, options={}, title="More", runtime_data=None)

    async def _acall(factory: object) -> None:
        try:
            await factory()  # type: ignore[operator]
        except Exception:
            pass

    # issues.py:113
    if not perturb:
        with patch.object(issues.ir, "async_delete_issue", side_effect=RuntimeError("ir")):
            _safe(lambda: issues.clear_issue(hass_w, "i1", "e_more"))

    # circulation.py:120, pump_mode.py:386, heat_curve.py:298, 321
    await _acall(lambda: circulation.command(hass_w, entry_w, SimpleNamespace(circulation_pumps=["switch.p1"], floor_pump_entity="switch.p1"), "floor", True, "test"))
    await _acall(lambda: pump_mode.write_mode(hass_w, "select.m", "auto"))
    await _acall(lambda: heat_curve.publish_ecl110_topics(hass_w, "t/set", "t/cmd", 0, False, 1, "1"))

    # frontend.py:69, 170
    if not perturb:
        import types

        fake_http = types.ModuleType("homeassistant.components.http")
        fake_http.StaticPathConfig = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("boom"))  # type: ignore[attr-defined]
        with patch.dict(sys.modules, {"homeassistant.components.http": fake_http}):
            await _acall(lambda: frontend._register_static_path(SimpleNamespace(http=SimpleNamespace(async_register_static_paths=AsyncMock())), "/nonexistent"))
        lovelace_mock = SimpleNamespace(resources=SimpleNamespace(async_items=lambda: [], async_create_item=AsyncMock(side_effect=RuntimeError("lv"))))
        await _acall(lambda: frontend._register_lovelace_resource(SimpleNamespace(data={"lovelace": lovelace_mock}), "/local/x.js"))

    # store.py:113, 403, 407, 410, 413
    _safe(lambda: store._poisoned("bad"))
    for exc in (store._DOWNGRADE[0]("test_k", 99, 1), NotImplementedError("v"), asyncio.CancelledError(), RuntimeError("io")):
        qs = store.QuarantiningStore(hass_w, 1, "test_k")
        with patch.object(store.Store, "async_load", AsyncMock(side_effect=exc)):
            try:
                await qs.async_load()
            except BaseException:
                pass

    # dhw_learning.py:519, 603 & slab_keep.py:53 & tank_memory.py:187
    dl = dhw_learning.DhwProfileLearner(hass_w, "e1", lambda: p, publish=lambda **k: None, frozen=lambda *a, **k: None, heating_active=lambda: False, external_heat_active=lambda: False)
    dl._store = SimpleNamespace(async_load=AsyncMock(side_effect=RuntimeError("dl")))
    await _acall(lambda: dl.async_load_profile())
    _safe(lambda: dl._restore_daytypes({"daytype_profiles": {"weekday": [1.0] * 24}, "daytype_samples": {"weekday": "bad"}}, reset_missing=True))
    sk = object.__new__(slab_keep.SlabKeep)
    sk.store = SimpleNamespace(async_load=AsyncMock(side_effect=RuntimeError("sk")))
    sk._seeded = False
    await _acall(lambda: sk.async_first_seed(NOW, st, p))
    tm = object.__new__(tank_memory.TankMemory)
    tm.store = SimpleNamespace(async_load=AsyncMock(side_effect=RuntimeError("tm")))
    await _acall(lambda: tm.async_restore())

    # off_restore.py:793, 795, 800, 830, 929
    held_or = off_restore._Held(store=SimpleNamespace(async_save=AsyncMock(), async_remove=AsyncMock(side_effect=RuntimeError("rm"))))
    with patch.dict(off_restore._BEFORE_STOP, {"k1": AsyncMock(side_effect=RuntimeError("bs"))}):
        await _acall(lambda: off_restore._run_before_stop(hass_w, entry_w, SimpleNamespace(), held_or, asyncio.get_running_loop().time() + 1.0))
    with patch.dict(off_restore._BEFORE_STOP, {"k2": AsyncMock(side_effect=TimeoutError("to"))}):
        await _acall(lambda: off_restore._run_before_stop(hass_w, entry_w, SimpleNamespace(), held_or, asyncio.get_running_loop().time() + 1.0))
    with patch.object(off_restore, "_armed_record", AsyncMock(return_value=held_or)), patch.object(off_restore, "async_restore", AsyncMock(side_effect=TimeoutError("to"))):
        held_or.armed = {"pump_arbiter_supply": True}
        with patch.dict(off_restore._STOP_RESTORES, {"pump_arbiter_supply": True}):
            await _acall(lambda: off_restore.async_let_go(hass_w, entry_w, SimpleNamespace(), "stop"))
    with patch.object(off_restore, "_store", return_value=SimpleNamespace(async_remove=AsyncMock(side_effect=RuntimeError("rm")))):
        await _acall(lambda: off_restore.async_forget(hass_w, entry_w))

    # services.py:514, 1437, 1507, 1541
    _safe(lambda: services._refuse_quiet({"silent_windows": "bad"}, {}))
    with patch.object(services, "_manual_targets", return_value=[("e1", SimpleNamespace(async_restore_learned_snapshot=AsyncMock(side_effect=services.HomeAssistantError("ha"))))]):
        await _acall(lambda: services.handle_restore_snapshot(hass_w, SimpleNamespace(data={})))
    with patch.object(services, "assistant_runtime", return_value=SimpleNamespace(in_force=lambda _e: {})), patch.object(services, "_assistant_target_entry", return_value=entry_w), patch.object(services, "_entry_brief", side_effect=ValueError("bad")):
        await _acall(lambda: services.handle_suggest_settings(hass_w, SimpleNamespace(data={"answer": "x"})))
    with patch.object(services, "_entry_brief", return_value=(SimpleNamespace(items={}), {}, "p")), patch.object(services.assistant_flow, "async_answer_from_ai_task", AsyncMock(side_effect=assistant_flow.AssistantTransportError("unavailable"))):
        await _acall(lambda: services.handle_suggest_settings(hass_w, SimpleNamespace(data={"ai_task_entity": "ai_task.x"})))

    # replay_doc.py:121, drift.py:82, 88, 418, 458
    _safe(lambda: replay_doc._pv_time("0001-01-01T00:00:00+14:00"))
    _safe(lambda: drift.comparable_ts("0001-01-01T00:00:00", NOW, naive_zone=timezone(__import__("datetime").timedelta(hours=14))))
    _safe(lambda: drift.comparable_ts("0001-01-01T00:00:00+14:00", datetime(2026, 6, 15, 12, 0)))
    _safe(lambda: drift.Cusum(0.0, 0.0, 1.0).load({"stat": "bad"}))
    _safe(lambda: drift._positive_definite(np.array([[0.0]])))

    # process_worker.py:52, 74, 76, 85 & worker_pipe.py:88, 123
    import io
    buf = io.BytesIO()
    _safe(lambda: process_worker._dump(buf, ("ok", lambda: 1)))
    with patch.object(worker_pipe, "REPLY_FRAME_TIMEOUT_S", 1.0):
        fake_w = SimpleNamespace(wait=lambda timeout=None: (_ for _ in ()).throw(__import__("subprocess").TimeoutExpired("p", 1)), kill=lambda: None, poll=lambda: None)
        _safe(lambda: worker_pipe.broken(fake_w, OSError("x"), None, 0.1))  # type: ignore[arg-type]

    # quiet_windows.py:755, silent_mode.py:142, emitters.py:730, fabric_learning.py:451
    _safe(lambda: quiet_windows.overlap_problem("bad", "bad", "bad"))
    _safe(lambda: silent_mode.compose(np.ones(2), {"silent_mode_windows": "bad"}, NOW, 2, 0.25, 5.0))
    _safe(lambda: emitters.loop_stopped({"emitters": {}}, "missing"))
    _safe(lambda: fabric_learning.restored_gains_profile({"bins": ["bad"]}))

    # price_model.py:127, 141, ledger.py:539, room_history.py:210, room_source.py:321
    _safe(lambda: price_model._stored_rows([{"starts_at": "bad", "total": "bad"}]))
    _safe(lambda: price_model._stored_counts({"2026-06-01": "bad"}))
    _safe(lambda: ledger._amount("bad", "x"))
    _safe(lambda: room_history._unpack([1, 2]))
    _safe(lambda: room_source.states_for(SimpleNamespace(states=SimpleNamespace(async_all=lambda _d: "bad")), "x"))

    # cop_law.py:185, flow_lift.py:483, freq_control.py:348, grid_fee.py:331, 548, tariff.py:553, wear.py:233
    _safe(lambda: cop_law.map_from_config({const.CONF_COP_MAP: "bad"}))
    _safe(lambda: flow_lift.FlowCurveBias.from_dict({"bias_c": "bad"}))
    _safe(lambda: freq_control.FrequencyMap.from_dict({"buckets": [{"hz": "bad", "kw": "bad"}]}))
    _safe(lambda: grid_fee.GridFeeSchedule.from_config({const.CONF_GRID_FEE_RULES: "bad"}))
    _safe(lambda: grid_fee.apply_catalog("bad"))
    _safe(lambda: tariff._stored_peaks({"2026-06": [10**400]}))
    _safe(lambda: wear.StartCounter.from_dict({"daily": {"2026-06-15": "bad"}}))

    # thermal_learning.py:244, 313, 756 & thermal_model.py:165, 3088 & whatif.py:224 & wood_fuel.py:377
    _safe(lambda: thermal_learning._stored_learner({"k": {"bias": "bad"}}, "k"))
    _safe(lambda: thermal_model._holiday_dhw_windows({"dhw_holiday_windows": "bad"}))
    _safe(lambda: whatif.reference_cost(SimpleNamespace(optimize=lambda inputs: (_ for _ in ()).throw(whatif._ReferencePriced(1.5))), SimpleNamespace()))
    _safe(lambda: wood_fuel._slot_liters_and_hours({"liters": 1.0, "start": datetime.min.replace(tzinfo=timezone.utc), "end": datetime.max.replace(tzinfo=timezone.utc)}, []))

    # lockstep.py:58, 111, 117
    def _bad_batch(_r: object, *_a: object) -> object:
        raise RuntimeError("batch")

    def _lane_work(shared: object) -> object:
        return shared(_bad_batch)(np.zeros((1, 1)))  # type: ignore[operator]

    _safe(lambda: lockstep.run_together([_lane_work, _lane_work]))

    # sysid.py:883, 2267, 2396, 2507, 2521
    _safe(lambda: sysid._lm_solve(np.zeros((2, 2)), np.zeros(2), 0.0))

    # setup_history.py:277, solve_gate.py:132, solve_pipeline.py:132
    await _acall(lambda: setup_history.async_check_inputs(SimpleNamespace(data={}, states=SimpleNamespace(get=lambda _e: (_ for _ in ()).throw(RuntimeError("sh")))), entry_w))
    await _acall(lambda: solve_gate.Turn(solve_gate.SolveGate(), None).announce(AsyncMock(side_effect=RuntimeError("sg"))))
    await _acall(lambda: coordinator._with_sensor_advisor(SimpleNamespace(hass=hass_w, _ctx=SimpleNamespace(_config=SimpleNamespace())), {}))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    ap.add_argument("--dump-not-reached", type=Path)
    args = ap.parse_args()
    universe = _load_universe()
    line_sets = _handler_line_sets()
    pkg_abs = str(PKG.resolve())
    hit_lines: dict[str, set[int]] = {}

    def _tracer(frame: object, event: str, _arg: object) -> object:
        if event == "line":
            fn = frame.f_code.co_filename  # type: ignore[attr-defined]
            if fn.startswith(pkg_abs):
                rel = "custom_components/heatpump_optimizer/" + fn[len(pkg_abs) + 1 :]
                hit_lines.setdefault(rel, set()).add(frame.f_lineno)  # type: ignore[attr-defined]
        return _tracer

    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    sys.settrace(_tracer)
    threading.settrace(_tracer)
    try:
        asyncio.run(_exercise(args.perturb))
        asyncio.run(_exercise_more(args.perturb))
    finally:
        threading.settrace(None)
        sys.settrace(None)
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()

    examined: list[str] = []
    not_reached: list[str] = []
    for item in universe:
        loc = item.split(" ", 1)[0]
        rel, ln_s = loc.rsplit(":", 1)
        ln = int(ln_s)
        handler_lines = line_sets.get((rel, ln), {ln})
        if hit_lines.get(rel, set()) & handler_lines:
            examined.append(item)
        else:
            not_reached.append(item)

    if args.dump_not_reached is not None:
        args.dump_not_reached.write_text("\n".join(not_reached) + ("\n" if not_reached else ""))
    print(f"RESULT universe={len(universe)} count")
    print(f"RESULT examined={len(examined)} count")
    print(f"RESULT not_reached={len(not_reached)} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
