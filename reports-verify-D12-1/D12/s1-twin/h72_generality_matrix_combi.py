#!/usr/bin/env python3
"""Prove tests/generality_matrix.py maps combi_tank presets into CONF_COMBI_STORE (D12-s1-72).

Metric: count of covering-array rows meeting combi preconditions (dhw_enabled,
buffer_is_store, not dhw_coil_active) for combi_tank in {external_station,
internal_coil} whose materialized config has ThermalParameters.one_store == False
(count, exact).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1-twin/h72_generality_matrix_combi.py
Expected: baseline_missed_rows=36, perturbed_missed_rows=0 (exact)
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: linux x86_64, 4 vCPU, Python 3.14 (venv-ci)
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

import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402
from unittest import mock  # noqa: E402

ROOT = Path(__file__).resolve().parents[6]
for _p in (str(ROOT / "tests" / "hastub"), str(ROOT / "tests"), str(ROOT / "custom_components")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import generality_matrix as gm  # noqa: E402
from heatpump_optimizer import const  # noqa: E402
from heatpump_optimizer.thermal_model import ThermalParameters  # noqa: E402


def _measure(rows, obj, *, patch_layered: bool = False) -> dict[str, int]:
    per_level = {lv: [0, 0] for lv in ("external_station", "internal_coil", "tank_in_tank")}
    missed = 0
    real_rtc = gm.row_to_config

    def _patched_rtc(row, spec):
        cfg = real_rtc(row, spec)
        if patch_layered and cfg.get(const.CONF_COMBI_STORE) in ("external_station", "internal_coil"):
            cfg[const.CONF_COMBI_STORE] = const.COMBI_STORE_LAYERED
        return cfg

    with mock.patch.object(gm, "row_to_config", _patched_rtc):
        for r in rows:
            lv = r["combi_tank"]
            cfg = gm.row_to_config(r, obj)
            p = ThermalParameters.from_config(cfg)
            precond = p.dhw_enabled and p.buffer_is_store and not p.dhw_coil_active
            if precond:
                per_level[lv][1] += 1
                if p.one_store:
                    per_level[lv][0] += 1
                elif lv in ("external_station", "internal_coil"):
                    missed += 1
    return {
        "missed": missed,
        "ext_active": per_level["external_station"][0],
        "ext_precond": per_level["external_station"][1],
        "coil_active": per_level["internal_coil"][0],
        "coil_precond": per_level["internal_coil"][1],
        "tit_active": per_level["tank_in_tank"][0],
        "tit_precond": per_level["tank_in_tank"][1],
    }


def _telemetry(t0_cpu: float, t0_thr: float) -> None:
    cpu = time.process_time() - t0_cpu
    thr = time.thread_time() - t0_thr
    tf = cpu / thr if thr > 0 else 1.0
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    swapins = 0
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break
    except OSError:
        pass
    print(f"RESULT thread_factor={tf:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


def main() -> int:
    t0_cpu = time.process_time()
    t0_thr = time.thread_time()

    axes, _totals, obj = gm.load_population(ROOT)
    rows = gm.generate_covering_array(axes)
    base = _measure(rows, obj, patch_layered=False)
    pert = _measure(rows, obj, patch_layered=True)

    print(f"DETAIL baseline={base}")
    print(f"DETAIL perturbed={pert}")
    print(f"RESULT covering_rows={len(rows)} count")
    print(f"RESULT baseline_missed_rows={base['missed']} count")
    print(f"RESULT baseline_ext_active={base['ext_active']} count")
    print(f"RESULT baseline_coil_active={base['coil_active']} count")
    print(f"RESULT baseline_tit_active={base['tit_active']} count")
    print(f"RESULT perturbed_missed_rows={pert['missed']} count")
    print(f"RESULT perturbed_ext_active={pert['ext_active']} count")
    print(f"RESULT perturbed_coil_active={pert['coil_active']} count")
    print(f"RESULT full_horizon_h={gm.FULL_HORIZON_H:g} h")
    print(f"RESULT full_step_min={gm.FULL_STEP_MIN} min")
    _telemetry(t0_cpu, t0_thr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
