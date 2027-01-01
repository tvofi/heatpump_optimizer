#!/usr/bin/env python3
"""D12-s3-71: probe_install ignores freq_control.stands_down_on_off.

Metric: count of downstream capability/arbiter/draw-range assertions failing
when freq_control_mode="control" is paired with compressor_modulation="on_off"
(or legacy clamp_planned_levels=True).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3-twin/h71_on_off_freq_writes.py
Expected: failing_checks=9 on baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894;
perturbation drops failing_checks to 0.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 shared VM (count metric is contention-immune).
"""
from __future__ import annotations

import os

for _var in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_var, "1")

import resource
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from custom_components.heatpump_optimizer import (
    const,
    draw_range,
    freq_control,
    thermal_model,
)


def _base_cfg(**overrides: object) -> dict[str, object]:
    cfg: dict[str, object] = {
        const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hp_freq",
        const.CONF_FREQ_CONTROL_MODE: "control",
        const.CONF_POWER_ENTITY: "sensor.hp_power",
        const.CONF_SPACE_SETPOINT_ENTITY: "number.hp_flow",
        const.CONF_SPACE_SETPOINT_UNIT: "flow",
        const.CONF_PUMP_DUTY_MODE: const.PUMP_DUTY_MODES[2],
    }
    cfg.update(overrides)
    return cfg


def _make_draw() -> draw_range.DrawRange:
    draw = draw_range.DrawRange(config=(1.0, 4.0))
    now_s = 1_700_000_000.0
    for i in range(6):
        draw.ceiling.append((now_s - (6 - i) * 600.0, 3.0))
    draw.floor_kw = 1.5
    return draw


def _evaluate(label: str) -> dict[str, object]:
    params = SimpleNamespace(min_electrical_power=1.0, max_electrical_power=4.0)
    now_s = 1_700_000_000.0
    failures: list[str] = []

    for variant, extra in (
        ("on_off", {const.CONF_COMPRESSOR_MODULATION: const.COMPRESSOR_MODULATION_ON_OFF}),
        ("legacy_clamp", {const.CONF_CLAMP_PLANNED_LEVELS: True}),
    ):
        cfg = _base_cfg(**extra)
        mif = freq_control.mode_in_force(cfg, False)
        assert mif == "observe", f"{variant}: expected observe, got {mif}"
        cap = thermal_model.probe_install(cfg)
        if cap.plan_writes_power():
            failures.append(f"{variant}:plan_writes_power")
        if not thermal_model.flow_setpoint_driven(cfg):
            failures.append(f"{variant}:flow_setpoint_driven")
        if not thermal_model.ceiling_probe_install(cfg):
            failures.append(f"{variant}:ceiling_probe_install")
        band = draw_range.solve_band(_make_draw(), params, cap, now_s, applies_floor=True)
        if band.reason == "plan_writes_power":
            failures.append(f"{variant}:solve_band_reason")

    # Frequency-only config (no switch, no setpoint): sensor.py reads bool(cap.writes)
    cfg_freq_only = {
        const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hp_freq",
        const.CONF_FREQ_CONTROL_MODE: "control",
        const.CONF_COMPRESSOR_MODULATION: const.COMPRESSOR_MODULATION_ON_OFF,
    }
    freq_only_writes = sorted(thermal_model.probe_install(cfg_freq_only).writes)
    if freq_only_writes:
        failures.append(f"freq_only:control_connected={freq_only_writes}")

    # Null control: modulating pump with freq_control_mode="control" MUST keep frequency write
    cfg_null = _base_cfg(
        **{const.CONF_COMPRESSOR_MODULATION: const.COMPRESSOR_MODULATION_MODULATING}
    )
    cap_null = thermal_model.probe_install(cfg_null)
    null_ok = (
        freq_control.mode_in_force(cfg_null, False) == "control"
        and cap_null.plan_writes_power() is True
        and thermal_model.flow_setpoint_driven(cfg_null) is False
    )
    return {
        "label": label,
        "failing_checks": len(failures),
        "failures": failures,
        "null_ok": null_ok,
        "freq_only_writes": freq_only_writes,
    }


def _patched_probe_install(orig):
    def _wrapper(config):
        cap = orig(config)
        cfg = config or {}
        if "frequency" in cap.writes and freq_control.mode_in_force(cfg, False) != "control":
            return thermal_model.InstallCapability(
                writes=cap.writes - {"frequency"},
                measured_power=cap.measured_power,
                frequency=cap.frequency,
                measured_heat=cap.measured_heat,
                flow_heat=cap.flow_heat,
                heat_counter=cap.heat_counter,
                electric_counter=cap.electric_counter,
                heat_sees_dhw=cap.heat_sees_dhw,
                on_off=cap.on_off,
                cop_sensor=cap.cop_sensor,
                cop_estimated=cap.cop_estimated,
                cop_sees_dhw=cap.cop_sees_dhw,
                heat_estimated=cap.heat_estimated,
            )
        return cap

    return _wrapper


def main() -> int:
    t0 = time.perf_counter()
    c0 = time.process_time()
    th0 = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["TMPDIR"] = tmp
        base = _evaluate("baseline")
        orig = thermal_model.probe_install
        with mock.patch.object(thermal_model, "probe_install", _patched_probe_install(orig)):
            pert = _evaluate("perturbed")
    elapsed = time.perf_counter() - t0
    cpu = time.process_time() - c0
    tcpu = max(time.thread_time() - th0, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]
    swapins = ru1.ru_majflt - ru0.ru_majflt

    print(f"BASELINE {base}")
    print(f"PERTURBED {pert}")
    print("RESULT instrumented_symbol=thermal_model.probe_install symbol")
    print(f"RESULT baseline_failing_checks={base['failing_checks']} count")
    print(f"RESULT perturbed_failing_checks={pert['failing_checks']} count")
    print(f"RESULT null_control_ok={int(base['null_ok'])} flag")
    print(f"RESULT thread_factor={cpu / tcpu:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT elapsed_s={elapsed:.3f} s")
    assert base["null_ok"] and pert["null_ok"]
    assert base["failing_checks"] == 9 and pert["failing_checks"] == 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
