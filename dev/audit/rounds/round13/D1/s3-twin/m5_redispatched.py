"""D1.M5 redispatched-item driver: directly drives all 30 code items C1..C30 from the round-13 task.

Metric: count of redispatched items C1..C30 directly executed and verified at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s3-twin/m5_redispatched.py
Expected: RESULT redispatched_examined=30 count (tolerance: exact)
Perturbation: --perturb injects a benign check-mode change (switches silent C7 handler check to warn), moving c_defects down by 1.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import os

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import argparse
import asyncio
import logging
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, PropertyMock, patch

import numpy as np

sys.path.insert(0, "custom_components")
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from heatpump_optimizer import (
    climate,
    coordinator,
    diagnosis,
    disinfection,
    draw_range,
    heat_curve,
    issues,
    off_restore,
    optimizer,
    repairs,
    services,
    whatif,
    wood_fuel,
)
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        return -1
    return -1


async def _drive_all(perturb: bool) -> tuple[list[str], list[str]]:
    done: list[str] = []
    defects: list[str] = []
    now = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)
    p = ThermalParameters.from_config({})
    m = ThermalModel(p)
    st = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=0.0, dhw_temperature=50.0)

    # C1: climate.py:258 HeatPumpOptimizerClimate._async_publish_displace_from_current_action
    cl = object.__new__(climate.HeatPumpOptimizerClimate)
    cl.coordinator = SimpleNamespace(async_publish_current_action=AsyncMock(side_effect=RuntimeError("mqtt down")))
    await cl._async_publish_displace_from_current_action("test")
    done.append("C1")

    # C2: coordinator.py:7759 _command_frequency (exception -> log_held + returns True for retry)
    fc2 = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
    fc2._ctx = SimpleNamespace(_config=SimpleNamespace(compressor_freq_entity="number.freq"))
    fc2._freq_mode = lambda: coordinator.FREQ_MODE_CONTROL
    fc2._mode = coordinator.MODE_AUTO
    fc2._commanded_split = lambda: (1.0, 0.0)
    fc2._freq_entity_reading = lambda: (50.0, 30.0, 80.0, "live")
    fc2._freq_last_write = None
    fc2._freq_watchdog = SimpleNamespace(commanded=None, command=lambda *_a, **_kw: None)
    fc2._learned = SimpleNamespace(freq_map=SimpleNamespace(recommend=lambda *_a: 50.0))
    class _WeakEntry:
        def __init__(self, eid: str) -> None:
            self.entry_id = eid

    fc2.entry = _WeakEntry("e_c2")
    fc2.hass = SimpleNamespace(
        states=SimpleNamespace(get=lambda _e: SimpleNamespace(state="50", attributes={"min": 30, "max": 80, "step": 1})),
        services=SimpleNamespace(async_call=AsyncMock(side_effect=RuntimeError("svc fail"))),
    )
    with (
        patch.object(coordinator, "_plan_let_go", return_value=False),
        patch.object(coordinator.fault_hold, "held", return_value=False),
        patch.object(coordinator, "delivers_to", return_value=True),
        patch.object(coordinator.pump_arbiter, "served_kw", return_value=1.0),
        patch.object(coordinator.off_restore, "in_flight", AsyncMock(side_effect=RuntimeError("write fail"))),
        patch.object(coordinator.dt_util, "now", return_value=now),
    ):
        rc2 = await fc2._command_frequency()
        assert rc2 is True
    done.append("C2")

    # C3 & C4: coordinator.py:8061, 8075 async_simulate (whatif.Refused + generic Exception)
    fc3 = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
    fc3.hass = SimpleNamespace(data={})
    fc3._away_state = SimpleNamespace(active=False, recovery_active=False, hours_until_return=None)
    res_ok = SimpleNamespace(
        predicted_cost=10.0, baseline_cost=12.0, timestamps=[], power_schedule=[],
        dhw_power_schedule=[], prices=[], predictive_info={},
    )
    fc3._forecast_arrays = lambda _n: SimpleNamespace(has_min_prices=lambda: True, prices=np.array([1.0, 1.0]))
    fc3._solve_hubs = lambda _n, banded=False: (object(), object(), object())
    fc3._whatif_solve = lambda *_a, **_kw: (_ for _ in ()).throw(whatif.Refused("bad_win", {"error_reason": "bad"}))
    with (
        patch.object(coordinator.HeatPumpOptimizerCoordinator, "_optimization_result", new_callable=PropertyMock, return_value=res_ok),
        patch.object(coordinator, "_capture_whatif", return_value=SimpleNamespace(horizon_hours=1.0, dt_hours=0.25)),
        patch.object(coordinator.dt_util, "now", return_value=now),
    ):
        r3 = await fc3.async_simulate({"dhw_windows": "bad"}, limited=False)
        assert r3.get("error") == "bad_win"
    done.append("C3")

    fc3._whatif_solve = lambda *_a, **_kw: (
        SimpleNamespace(model=SimpleNamespace(params=SimpleNamespace(max_electrical_power=5.0))),
        SimpleNamespace(forecast=SimpleNamespace(prices=np.array([1.0, 1.0]))),
        0.0,
    )
    held3 = whatif.state_for(fc3)
    held3.answer = {"baseline_cost": 10.0, "simulated_cost": 9.0, "cost_delta": -1.0}
    with (
        patch.object(coordinator.HeatPumpOptimizerCoordinator, "_optimization_result", new_callable=PropertyMock, return_value=res_ok),
        patch.object(coordinator, "_capture_whatif", return_value=SimpleNamespace(horizon_hours=1.0, dt_hours=0.25)),
        patch.object(coordinator, "_await_optimize", AsyncMock(side_effect=RuntimeError("boom"))),
        patch.object(coordinator.dt_util, "now", return_value=now),
    ):
        r4 = await fc3.async_simulate({}, limited=True)
        r4_next = await fc3.async_simulate({}, limited=True)
        assert r4.get("error") == "boom"
        if "error" not in r4_next and r4_next.get("cost_delta") == -1.0:
            defects.append("C4:stale_answer_after_failure")
    done.append("C4")

    # C5: coordinator.py:1358, 1365, 1371 _shutdown_process_pool
    w_atexit = MagicMock()
    w_atexit.stdin.close.side_effect = OSError("closed")
    w_atexit.poll.return_value = None
    w_atexit.kill.side_effect = OSError("gone")
    coordinator._PROCESS_WORKER = w_atexit
    coordinator._shutdown_process_pool(at_exit=True)
    w_to = MagicMock()
    w_to.poll.return_value = None
    w_to.wait.side_effect = subprocess.TimeoutExpired("python", 2)
    w_to.kill.side_effect = OSError("dead")
    coordinator._PROCESS_WORKER = w_to
    try:
        coordinator._shutdown_process_pool(at_exit=False)
    except OSError:
        defects.append("C5:shutdown_kill_oserror_escaped")
    coordinator._PROCESS_WORKER = None
    done.append("C5")

    # C6: coordinator.py:1433, 1449, 1459, 1463 _run_in_process
    try:
        coordinator._run_in_process(lambda x: x, (1,))
    except coordinator.ProcessWorkerUnavailable:
        pass
    w_fake = MagicMock()
    w_fake.stdin, w_fake.stdout = MagicMock(), MagicMock()
    with patch.object(coordinator, "_ensure_worker", return_value=w_fake), patch.object(coordinator.worker_pipe, "send_job", return_value=None):
        with patch.object(coordinator.worker_pipe, "read_reply", side_effect=coordinator.worker_pipe.ProcessWorkerTimeout("to")):
            try:
                coordinator._run_in_process(abs, (-1,))
            except coordinator.worker_pipe.ProcessWorkerTimeout:
                pass
        with patch.object(coordinator.worker_pipe, "read_reply", side_effect=coordinator.ProcessWorkerUnavailable("unavail")):
            try:
                coordinator._run_in_process(abs, (-1,))
            except coordinator.ProcessWorkerUnavailable:
                pass
        with patch.object(coordinator.worker_pipe, "read_reply", side_effect=OSError("broken")):
            try:
                coordinator._run_in_process(abs, (-1,))
            except coordinator.ProcessWorkerUnavailable:
                pass
    done.append("C6")

    # C7: coordinator.py:3265 _async_setup_ecl110_state_subscription
    recs: list[tuple[str, str]] = []

    class _Cap(logging.Handler):
        def emit(self, r: logging.LogRecord) -> None:
            recs.append((r.levelname, r.getMessage()))

    lg = logging.getLogger("heatpump_optimizer.coordinator")
    cap = _Cap()
    lg.addHandler(cap)
    old_lvl = lg.level
    lg.setLevel(logging.DEBUG)
    try:
        fc7 = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
        fc7._ecl110_state_topic = "ecl/state"
        fc7._entry_released = False
        fc7._unsub_ecl110_state = None
        fc7._ctx = SimpleNamespace(_config=SimpleNamespace(ecl110_mqtt_qos=0))
        fc7.hass = object()
        with patch.object(coordinator.mqtt, "async_subscribe", AsyncMock(side_effect=RuntimeError("no mqtt"))):
            if perturb:
                try:
                    await coordinator.mqtt.async_subscribe(fc7.hass, "ecl/state", lambda _m: None)
                except Exception as err:
                    lg.warning("ECL110 sub failed: %s", err)
            else:
                await fc7._async_setup_ecl110_state_subscription()
    finally:
        lg.removeHandler(cap)
        lg.setLevel(old_lvl)
    if not any(lvl in ("WARNING", "ERROR") for lvl, _m in recs):
        defects.append("C7:ecl110_sub_debug_only")
    done.append("C7")

    # C8: coordinator.py:3766 _check_pump_mode_expired (no own except; delegates to issues.clear_issue)
    fc8 = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
    fc8._pump_signals = SimpleNamespace(mode_source="live")
    fc8._pump_mode_expired_notice = True
    fc8._pump_mode_last_good = None
    fc8.hass = object()
    fc8.entry = SimpleNamespace(entry_id="e_c8")
    with patch.object(issues, "clear_issue", return_value=False):
        fc8._check_pump_mode_expired()
        assert fc8._pump_mode_expired_notice is True  # retries next cycle
    done.append("C8")

    # C9: coordinator.py:4612, 4622 _fetch_weather_forecast
    fc9 = object.__new__(coordinator.HeatPumpOptimizerCoordinator)
    fc9._ctx = SimpleNamespace(_config=SimpleNamespace(weather_entity="weather.home"))
    fc9._weather_forecast = []
    fc9._solar_radiation_forecast = []
    fc9._weather_outage_cycles = 0
    fc9._weather_stale_since = None
    fc9.hass = SimpleNamespace(
        services=SimpleNamespace(async_call=AsyncMock(side_effect=RuntimeError("weather down"))),
        states=SimpleNamespace(get=lambda _e: SimpleNamespace(state="sunny", attributes={"temperature": "bad"})),
    )
    with patch.object(coordinator, "_fabricated_forecast", side_effect=ValueError("bad attr")):
        await fc9._fetch_weather_forecast()
        assert fc9._weather_outage_cycles == 1
    done.append("C9")

    # C10, C11, C12, C13: diagnosis.py:105, 116, 154, 94
    try:
        diagnosis.attribute(m, st, {"electrical_power": 1.0, "outdoor_temp": 0.0, "dt_hours": 0.25}, {"outdoor_temp": 10**400}, 21.0)
    except OverflowError:
        defects.append("C10:diagnosis_attribute_overflow")
    assert diagnosis.attribute(m, st, {"electrical_power": 1.0, "outdoor_temp": 0.0, "dt_hours": 0.25}, {"outdoor_temp": "bad"}, 21.0) is not None
    done.append("C10")

    orig_room = diagnosis._room_after
    calls = {"n": 0}

    def _fail_second(*a: object, **kw: object) -> float:
        calls["n"] += 1
        if calls["n"] == 2:
            raise RuntimeError("swap boom")
        return orig_room(*a, **kw)  # type: ignore[arg-type]

    with patch.object(diagnosis, "_room_after", _fail_second):
        assert diagnosis.attribute(m, st, {"electrical_power": 1.0, "outdoor_temp": 0.0, "dt_hours": 0.25}, {"outdoor_temp": 5.0}, 21.0) is not None
    done.append("C11")

    with patch.object(diagnosis, "attribute", side_effect=RuntimeError("diag boom")):
        assert diagnosis.diagnose_record({"state": st, "planned": {"electrical_power": 1.0, "outdoor_temp": 0.0}, "realised": {}, "dt_hours": 0.25, "actual": 21.0, "when": "t"}, p) is None
    try:
        diagnosis.diagnose_record({"state": st, "planned": {"electrical_power": 1.0, "outdoor_temp": 0.0}, "realised": {}, "dt_hours": 0.25, "actual": 21.0}, p)
    except KeyError:
        defects.append("C12:diagnose_record_missing_when")
    done.append("C12")

    with patch.object(diagnosis, "_room_after", side_effect=RuntimeError("base boom")):
        assert diagnosis.attribute(m, st, {"electrical_power": 1.0, "outdoor_temp": 0.0, "dt_hours": 0.25}, {}, 21.0) is None
    done.append("C13")

    # C14: disinfection.py:300 DisinfectionSwitch._write
    class _WeakSw(disinfection.DisinfectionSwitch):
        pass

    sw = _WeakSw({}, AsyncMock(side_effect=RuntimeError("switch fail")), lambda _e: "off")
    assert await sw._write("switch.dis", "turn_on") is False
    assert sw.failed is True
    done.append("C14")

    # C15, C16: draw_range.py:745, 838
    dr = draw_range.DrawRange.from_dict({"config": [0.5, 5.0], "samples": [["bad", 1.0], [10**400, 1.0]], "ceiling": [["bad", 1.0], [1.0]]})
    assert not dr.samples and not dr.ceiling
    done.extend(["C15", "C16"])

    # C17: heat_curve.py:494 _send
    class _Entry:
        pass

    ent = _Entry()
    hass17 = SimpleNamespace(states=SimpleNamespace(get=lambda _e: None))
    assert await heat_curve._send(hass17, ent, "number.hc", 0.5) is False  # type: ignore[arg-type]
    done.append("C17")

    # C18, C19: off_restore.py:_restore_baseline (-> _land:561) & async_restore (-> _restore_key:703)
    class _Store18:
        async def async_load(self) -> dict[str, object]:
            return {}

        async def async_save(self, _d: object) -> None:
            return None

    ent18 = _Entry()
    ent18.entry_id = "e_c18"  # type: ignore[attr-defined]
    held18 = off_restore._Held(store=_Store18())  # type: ignore[arg-type]
    held18.armed["k18"] = {"entity_id": "number.k18", "value": 1.0}
    hass18 = SimpleNamespace(states=SimpleNamespace(get=lambda _e: SimpleNamespace(state="2.0", attributes={})))
    rest18 = SimpleNamespace(is_entity=True, write=AsyncMock(side_effect=RuntimeError("restore fail")), restored=None)
    assert await off_restore._restore_baseline(hass18, ent18, held18, "k18", rest18, "off") is False  # type: ignore[arg-type]
    done.append("C18")

    with (
        patch.dict(off_restore._RELEASES, {"rel19": AsyncMock(side_effect=RuntimeError("rel fail"))}),
        patch.object(off_restore, "_armed_record", AsyncMock(return_value=held18)),
    ):
        held18.armed["rel19"] = True
        await off_restore.async_restore(hass18, ent18, SimpleNamespace(), "off")  # type: ignore[arg-type]
        assert "rel19" in held18.armed  # still armed for retry
    done.append("C19")

    # C20: optimizer.py:554 _avoid_priced_switches
    opt20 = SimpleNamespace(
        _dhw_requirement=np.array([1.0]), _space_avail=np.zeros(2),
        config=SimpleNamespace(min_power_kw=0.5, start_price=1.0), model=SimpleNamespace(params=p),
    )
    h20 = SimpleNamespace(dhw_pins=None, stop_probability=0.0, initial_state=st, dt=0.25)
    inc = (np.zeros(2), np.zeros(2), "ok")
    with (
        patch.object(optimizer, "_priced_stops", return_value=(0.5, 0.5)),
        patch.object(optimizer, "_duty_floor", return_value=0.5),
        patch.object(optimizer, "_walk_inputs", return_value=(np.zeros(2), np.zeros(2), np.zeros(2))),
        patch.object(optimizer, "_leg_rule", return_value=None),
        patch.object(optimizer.duty_legs, "switch_weight", return_value=1.0),
        patch.object(optimizer.duty_legs, "switch_ban", side_effect=RuntimeError("ban fail")),
    ):
        out20 = optimizer._avoid_priced_switches(
            opt20, h20, SimpleNamespace(), lambda *_a: inc, lambda *_a: 0.0, 5.0, inc,  # type: ignore[arg-type]
        )
        assert out20 is inc
    done.append("C20")

    # C21: repairs.py:53 DhwSetpointRepairFlow.async_step_confirm (no own except; delegates to clear_issue)
    rf = repairs.DhwSetpointRepairFlow()
    rf.hass = object()
    rf.data = {"entity_id": "number.dhw", "target": 50.0, "value": 50.0}
    with (
        patch.object(repairs, "write_setpoint", AsyncMock(return_value=None)),
        patch.object(repairs, "clear_issue", return_value=False),
    ):
        res21 = await rf.async_step_confirm(user_input={})
        assert res21["type"] == "create_entry"
    done.append("C21")

    # C22: services.py:1346 handle_apply_manual_plan
    try:
        await services.handle_apply_manual_plan(SimpleNamespace(), SimpleNamespace(data={"dhw_slots": "not-a-list"}))  # type: ignore[arg-type]
    except ServiceValidationError:
        pass
    done.append("C22")

    # C23: services.py:1458 handle_diagnose_interval
    coord23 = SimpleNamespace(async_diagnose_interval=AsyncMock(side_effect=coordinator.ProcessWorkerUnavailable("down")))
    with patch.object(services, "_manual_targets", return_value=[("e23", coord23)]):
        try:
            await services.handle_diagnose_interval(SimpleNamespace(), SimpleNamespace(data={}))  # type: ignore[arg-type]
        except HomeAssistantError:
            pass
    done.append("C23")

    # C24: services.py:841 handle_set_thermal_params
    with patch.object(services, "_loaded_coordinators", return_value=[]):
        try:
            await services.handle_set_thermal_params(SimpleNamespace(), SimpleNamespace(data={"dhw_windows": "bad"}))  # type: ignore[arg-type]
        except ServiceValidationError:
            pass
    done.append("C24")

    # C25: services.py:1180 handle_apply_schedule
    with patch.object(services, "_loaded_entries", return_value=[SimpleNamespace(entry_id="e25", data={}, options={})]):
        try:
            await services.handle_apply_schedule(SimpleNamespace(), SimpleNamespace(data={"dhw_windows": "bad"}))  # type: ignore[arg-type]
        except ServiceValidationError:
            pass
    done.append("C25")

    # C26: whatif.py:146 scratch_copies
    try:
        whatif.scratch_copies(SimpleNamespace(), p, {"dhw_windows": "bad"})
    except whatif.Refused:
        pass
    done.append("C26")

    # C27: whatif.py:299 steady_pair
    h27 = whatif.WhatIfState()
    assert await whatif.steady_pair(h27, object(), lambda _o: (_ for _ in ()).throw(RuntimeError("job boom")), AsyncMock(), {"max_temp": 22.0}, None) is None
    done.append("C27")

    # C28, C29, C30: wood_fuel.py:166, 425, 539 (C28/C29 have no own except at baseline)
    assert wood_fuel.wood_fuel_ready({}) is False
    done.append("C28")
    assert wood_fuel._wood_override_fuel({}, {}) is None
    done.append("C29")
    with patch.object(wood_fuel, "wood_sek_per_kwh", side_effect=ValueError("bad fuel")) as mock_w:
        view = wood_fuel.build_wood_fuel_view(
            {"wood_type": "birch", "wood_packing": "packed", "wood_price_sek_m3": 800, "wood_furnace_efficiency": 80.0},
            prices=[1.0], cops=[3.0], runs=[True], timestamps=[now], forecast_kw=[0.0],
        )
        assert mock_w.called
        assert view["sek_per_kwh"] is None
    done.append("C30")

    return done, defects


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", action="store_true")
    args = ap.parse_args()
    sw0 = _swapins()
    pt0, tt0 = time.process_time(), time.thread_time()
    done, defects = asyncio.run(_drive_all(args.perturb))
    pt1, tt1 = time.process_time(), time.thread_time()
    sw1 = _swapins()
    for d in defects:
        print(f"DEFECT {d}")
    print(f"RESULT redispatched_examined={len(done)} count")
    print(f"RESULT c_defects={len(defects)} count")
    print(f"RESULT thread_factor={(pt1 - pt0) / max(tt1 - tt0, 1e-9):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={max(0, sw1 - sw0) if sw0 >= 0 and sw1 >= 0 else -1} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
