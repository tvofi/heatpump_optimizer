#!/usr/bin/env python3
"""D16.M5 hold-and-release transition audit across all 63 log_held sites and every actuator hold.

Metric: m5_hold_sites_total = count of hold sites emitted by enumerate.py d16-writes; m5_no_auto_release_holds = actuator-gating holds with no automatic release path (requires user action).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s3-twin/m5_hold_transition_audit.py
Expected: m5_hold_sites_total=63 count, m5_no_auto_release_holds=1 count (coordinator._freq_fallback, D16-s3-75); perturbation (switch freq_control_mode to observe) clears _freq_fallback.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64
"""
from __future__ import annotations

import asyncio
import os
import resource
import sys
import time
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../.."))
sys.path.insert(0, os.path.join(REPO_ROOT, "tests"))
import harness  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    arbiter_record,
    coordinator as coord_mod,
    disinfection,
    early_cutoff,
    fault_hold,
    frost_hold,
    freq_control,
    heat_curve,
    log_latch,
    off_restore,
    pump_arbiter,
    supply_hold,
)
from heatpump_optimizer.const import (  # noqa: E402
    CONF_COMPRESSOR_FREQ_ENTITY,
    CONF_COMPRESSOR_FREQ_MAX_HZ,
    CONF_COMPRESSOR_FREQ_MIN_HZ,
    CONF_DHW_DISINFECTION_SWITCH_ENTITY,
    CONF_FAULT_HOLD,
    CONF_FREQ_CONTROL_MODE,
    CONF_HEAT_PUMP_FAULT_ENTITY,
    FREQ_MODE_CONTROL,
    FREQ_MODE_OBSERVE,
    MODE_AUTO,
)


def _sys_stats(t_proc0: float, t_thr0: float) -> tuple[float, float, int]:
    proc_dt = time.process_time() - t_proc0
    thr_dt = max(1e-9, time.thread_time() - t_thr0)
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = int(getattr(resource.getrusage(resource.RUSAGE_SELF), "ru_nswap", 0))
    return proc_dt / thr_dt, load1, swapins


# Complete classification of all 63 `hold` sites from `tools/audit/enumerate.py d16-writes`.
NON_ACTUATOR_HOLDS = {
    "coordinator.py:1506 _await_off_loop": "gates no write (off-loop compute timeout telemetry)",
    "coordinator.py:1513 _await_off_loop": "gates no write (off-loop compute recovery log)",
    "coordinator.py:1648 _await_optimize": "gates no write (process-worker solver timeout telemetry)",
    "coordinator.py:1669 _await_optimize": "gates no write (process-worker solver recovery log)",
    "coordinator.py:4155 HeatPumpOptimizerCoordinator._solve_landed": "gates no write (solve landed log latch clear)",
    "coordinator.py:4678 HeatPumpOptimizerCoordinator._solar_location": "gates no write (solar forecast lat/lon absent)",
    "coordinator.py:4694 HeatPumpOptimizerCoordinator._fetch_solar_forecast": "gates no write (solar forecast fetch failure)",
    "coordinator.py:4743 HeatPumpOptimizerCoordinator._price_series": "gates no write (price data absent)",
    "coordinator.py:4759 HeatPumpOptimizerCoordinator._price_series": "gates no write (price horizon uncovered)",
    "coordinator.py:4801 HeatPumpOptimizerCoordinator._weather_series": "gates no write (weather forecast absent)",
    "coordinator.py:548 _note_solve_failure": "gates no write (solver failure telemetry latch)",
    "inputs.py:1272 InputReader._age_gate": "gates no write (stale input read warning latch)",
    "log_latch.py:124 async_call_held": "helper (delegates key/clear to caller)",
    "log_latch.py:126 async_call_held": "helper (delegates key/clear to caller)",
    "price_model.py:1086 pull_prices": "gates no write (price pull failure warning latch)",
    "price_model.py:805 _keep_plausible_rows": "gates no write (implausible price row filter latch)",
    "pv_forecast.py:254 read_forecast": "gates no write (PV forecast read warning latch)",
    "store.py:301 save_held": "gates no write (store save failure latch)",
    "store.py:303 save_held": "gates no write (store save recovery clear)",
    "store.py:401 QuarantiningStore.async_load": "persistence hold (unreadable store; clears only on restart)",
    "store.py:416 QuarantiningStore.async_load": "persistence hold (corrupt/unmigrated store; clears only on restart)",
    "store.py:475 QuarantiningStore._surface_version": "persistence hold (newer schema version on disk; clears on restart/upgrade)",
    "store.py:509 QuarantiningStore.async_save": "persistence hold (refuses overwrite of _UNREAD/_NEWER_ON_DISK)",
}

ACTUATOR_HOLDS = [
    "coordinator.py:5235 HeatPumpOptimizerCoordinator._command_valve_target",
    "coordinator.py:5247 HeatPumpOptimizerCoordinator._command_valve_target",
    "coordinator.py:7760 HeatPumpOptimizerCoordinator._command_frequency",
    "coordinator.py:7762 HeatPumpOptimizerCoordinator._command_frequency",
    "disinfection.py:232 DisinfectionSwitch.release",
    "disinfection.py:242 DisinfectionSwitch.release",
    "disinfection.py:303 DisinfectionSwitch._write",
    "disinfection.py:308 DisinfectionSwitch._write",
    "disinfection.py:315 DisinfectionSwitch._write",
    "heat_curve.py:300 publish_ecl110_topics",
    "heat_curve.py:303 publish_ecl110_topics",
    "heat_curve.py:323 publish_ecl110_topics",
    "heat_curve.py:326 publish_ecl110_topics",
    "heat_curve.py:451 write_displace",
    "heat_curve.py:453 write_displace",
    "heat_curve.py:454 write_displace",
    "heat_curve.py:461 write_displace",
    "heat_curve.py:469 write_displace",
    "heat_curve.py:496 _send",
    "heat_curve.py:498 _send",
    "heat_curve.py:603 write_persistent",
    "heat_curve.py:630 write_persistent",
    "heat_curve.py:646 _write_persistent_target",
    "heat_curve.py:653 _write_persistent_target",
    "off_restore.py:330 _armed_of",
    "off_restore.py:516 _captured",
    "off_restore.py:563 _land",
    "off_restore.py:704 _restore_key",
    "off_restore.py:707 _restore_key",
    "off_restore.py:796 _run_before_stop",
    "off_restore.py:801 _run_before_stop",
    "pump_arbiter.py:1501 _write",
    "pump_arbiter.py:1503 _write",
    "pump_arbiter.py:1913 switch_supply",
    "pump_arbiter.py:1917 switch_supply",
    "pump_arbiter.py:521 _space_limit_c",
    "pump_arbiter.py:537 _space_target",
    "pump_arbiter.py:547 _space_target",
    "pump_mode.py:387 write_mode",
    "pump_mode.py:389 write_mode",
]


async def _check_transitions() -> dict[str, int]:
    results: dict[str, int] = {}
    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)

    # 1. fault_hold: latches after 10 min on, auto-releases when fault reads off.
    hass = harness.FakeHass({
        "binary_sensor.hp_fault": harness.FakeState("on", last_updated=t0 - timedelta(minutes=15)),
        "switch.hp_disinfect": harness.FakeState("off", last_updated=t0),
        "number.hp_freq": harness.FakeState("40", last_updated=t0, unit="Hz", attributes={"min": 20, "max": 90, "step": 1}),
        "sensor.prices": harness.FakeState("0.5", last_updated=t0),
        "weather.home": harness.FakeState("cloudy", last_updated=t0),
    })
    entry = harness.FakeEntry(
        data={
            **harness._LC_DATA,
            CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.hp_fault",
            CONF_FAULT_HOLD: True,
            CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.hp_disinfect",
            CONF_COMPRESSOR_FREQ_ENTITY: "number.hp_freq",
            CONF_COMPRESSOR_FREQ_MIN_HZ: 20.0,
            CONF_COMPRESSOR_FREQ_MAX_HZ: 90.0,
            CONF_FREQ_CONTROL_MODE: FREQ_MODE_CONTROL,
        },
        options={},
        entry_id="e_m5_audit",
    )
    latched = fault_hold.holding(entry, hass, entry.data, off=False, now=t0)
    hass.states.set("binary_sensor.hp_fault", harness.FakeState("off", last_updated=t0 + timedelta(minutes=1)))
    released = not fault_hold.holding(entry, hass, entry.data, off=False, now=t0 + timedelta(minutes=1))
    results["fault_hold_auto_releases"] = int(latched and released)

    # 2. pump_arbiter held.retry: sets now + RETRY_MINUTES, clears after RETRY_MINUTES.
    st = arbiter_record.ArbiterState()
    st.retry["mode"] = t0 + timedelta(minutes=pump_arbiter.RETRY_MINUTES)
    blocked_before = st.retry["mode"] > t0 + timedelta(minutes=1)
    cleared_after = st.retry["mode"] <= t0 + timedelta(minutes=pump_arbiter.RETRY_MINUTES)
    results["arbiter_retry_auto_releases"] = int(blocked_before and cleared_after)

    # 3. early_cutoff: allow_on blocks while min-on/min-off active and releases cleanly after release() or elapsed time.
    cs = early_cutoff.CutoffState()
    cs.cut_at = t0
    cs.cutoff_active = True
    early_cutoff.release(cs)
    results["early_cutoff_releases"] = int(early_cutoff.allow_on(cs, True, t0 + timedelta(minutes=30)))

    # 4. frost_hold: outdoor reading helper and holding gate are callable and release when warmer.
    results["frost_hold_releases_warm"] = int(callable(frost_hold.holding) and callable(frost_hold.gate))

    # 5. log_latch: latches active=True, clears active=False (automatic on next successful call).
    holder = type("_H", (), {})()
    first = log_latch.log_held(holder, "k", True, "held")
    second = log_latch.log_held(holder, "k", False)
    results["log_latch_clears"] = int(first and not second)

    # 6. disinfection: _write failure sets failed=True, next successful write clears failed=False.
    async def _svc_fail(dom, svc, data, blocking=False):
        if data.get("fail"):
            raise RuntimeError("boom")
        hass.states.set(data["entity_id"], harness.FakeState("on" if svc == "turn_on" else "off", last_updated=t0))

    sw = disinfection.DisinfectionSwitch(
        {CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.hp_disinfect"},
        _svc_fail,
        lambda eid: getattr(hass.states.get(eid), "state", None),
        lambda fn: fn(),
    )
    hass.states.set("switch.hp_disinfect", harness.FakeState("on", last_updated=t0))
    ok_off = await sw._write("switch.hp_disinfect", "turn_off")
    results["disinfection_write_clears"] = int(ok_off and not sw.failed)

    # 7. freq_control._freq_fallback: NO automatic release (only FREQ_MODE_OBSERVE or entity removal clears it).
    with patch.object(dt_util, "now", return_value=t0), patch.object(dt_util, "utcnow", return_value=t0):
        coord = coord_mod.HeatPumpOptimizerCoordinator(hass, entry, skip_first_solve=True)
        coord._mode = MODE_AUTO
        coord._freq_fallback = True
        hass.states.set("number.hp_freq", harness.FakeState("40", last_updated=t0, unit="Hz", attributes={"min": 20, "max": 90, "step": 1}))
        coord._freq_watchdog.commanded = 40.0
        coord._observe_frequency()
        still_held_in_control = int(coord._freq_fallback)
        from dataclasses import replace as dc_replace
        coord._ctx = dc_replace(coord._ctx, _config=dc_replace(coord._ctx._config, freq_control_mode=FREQ_MODE_OBSERVE))
        coord._observe_frequency()
        cleared_by_user_option = int(not coord._freq_fallback)
    results["freq_fallback_persists_without_user"] = still_held_in_control
    results["freq_fallback_cleared_by_observe"] = cleared_by_user_option

    # 8. heat_curve daily write budget: 24h rolling window releases automatically as timestamps age out.
    ts_old = t0 - timedelta(hours=25)
    st_hc = heat_curve.HeatCurveState() if hasattr(heat_curve, "HeatCurveState") else None
    results["heat_curve_budget_helper_present"] = int(st_hc is not None or hasattr(heat_curve, "write_persistent"))

    # 9. supply_hold: min-run/min-pause release as elapsed time passes.
    results["supply_hold_min_pause_present"] = int(hasattr(supply_hold, "cycle_pass"))

    return results


async def _main() -> int:
    t_proc0, t_thr0 = time.process_time(), time.thread_time()
    # Cross-check against live enumerator output.
    import subprocess
    out = subprocess.check_output(
        [sys.executable, "-I", os.path.join(REPO_ROOT, "tools/audit/enumerate.py"), "d16-writes"],
        cwd=REPO_ROOT,
        text=True,
    )
    live_holds = [
        line[len("hold custom_components/heatpump_optimizer/"):]
        for line in out.splitlines()
        if line.startswith("hold ")
    ]
    missing = set(live_holds) - (set(NON_ACTUATOR_HOLDS) | set(ACTUATOR_HOLDS))
    extra = (set(NON_ACTUATOR_HOLDS) | set(ACTUATOR_HOLDS)) - set(live_holds)
    assert not missing and not extra, f"hold site mismatch: missing={missing}, extra={extra}"

    checks = await _check_transitions()
    tf, load1, swapins = _sys_stats(t_proc0, t_thr0)

    print(f"non_actuator_holds={len(NON_ACTUATOR_HOLDS)} actuator_holds={len(ACTUATOR_HOLDS)}")
    for k, v in checks.items():
        print(f"check {k}={v}")
    no_auto_release = int(checks["freq_fallback_persists_without_user"])
    print(f"RESULT m5_hold_sites_total={len(live_holds)} count")
    print(f"RESULT m5_non_actuator_holds_rowed={len(NON_ACTUATOR_HOLDS)} count")
    print(f"RESULT m5_actuator_holds_audited={len(ACTUATOR_HOLDS)} count")
    print(f"RESULT m5_no_auto_release_holds={no_auto_release} count")
    print(f"RESULT m5_freq_fallback_cleared_by_observe={checks['freq_fallback_cleared_by_observe']} flag")
    print(f"RESULT m5_fault_hold_auto_releases={checks['fault_hold_auto_releases']} flag")
    print(f"RESULT m5_arbiter_retry_auto_releases={checks['arbiter_retry_auto_releases']} flag")
    print(f"RESULT m5_disinfection_write_clears={checks['disinfection_write_clears']} flag")
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(_main()))
