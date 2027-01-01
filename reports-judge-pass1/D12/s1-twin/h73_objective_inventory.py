#!/usr/bin/env python3
"""Prove objective.json population omits exposed config_flow entity fields (D12-s1-73).

Metric: count of optional entity/sensor fields declared with _F(...) in
config_flow.py that are absent from enumerate.population_axes(ROOT) (count, exact),
plus count of population levels with 'no witness' in product_reads.observables.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s1-twin/h73_objective_inventory.py
Expected: omitted_entity_fields=3, unwitnessable_levels=41 (exact)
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

import contextlib  # noqa: E402
import io  # noqa: E402
import re  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402
from unittest import mock  # noqa: E402

ROOT = Path(__file__).resolve().parents[6]
for _p in (
    str(ROOT / "tests" / "hastub"),
    str(ROOT / "tests"),
    str(ROOT / "custom_components"),
    str(ROOT / "tools" / "audit"),
):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import enumerate as census  # noqa: E402
import product_reads  # noqa: E402


def _measure_omitted() -> tuple[list[str], int, list[str], int]:
    cf_text = (ROOT / "custom_components" / "heatpump_optimizer" / "config_flow.py").read_text()
    # Optional entity/sensor fields declared via _F(..., CONF_*, ..., required=True excluded)
    exposed_optional = sorted({
        m.group(1)
        for m in re.finditer(
            r'_F\("[^"]+",\s*(CONF_[A-Z0-9_]+(?:_ENTITY|_ENTITIES|_SENSOR|_SENSORS))\b([^\n]*)',
            cf_text,
        )
        if "required=True" not in m.group(2)
    })
    with contextlib.redirect_stderr(io.StringIO()):
        axes, totals = census.population_axes(ROOT)
    omitted = [name for name in exposed_optional if name not in axes]

    obs = product_reads.observables(ROOT, axes)
    unwitnessable = sorted(a for a, v in obs.items() if not isinstance(v, tuple))
    unwitnessable_levels = sum(len(axes[a]) for a in unwitnessable)
    return omitted, int(totals["LEVELS"]), unwitnessable, unwitnessable_levels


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

    omitted, total_levels, unwitnessable, unwitnessable_levels = _measure_omitted()

    # Perturbation: add the 3 missing binary axes via mock.patch.object on population_axes
    with contextlib.redirect_stderr(io.StringIO()):
        real_axes, real_totals = census.population_axes(ROOT)
    patched_axes = {
        **real_axes,
        **{name: ["absent", "present"] for name in omitted},
    }
    with mock.patch.object(census, "population_axes", return_value=(patched_axes, real_totals)):
        pert_omitted, _, _, _ = _measure_omitted()

    # Perturbation on product_reads.OPTION_KEYS: map tank_volume to CONF_DHW_TANK_VOLUME
    with mock.patch.dict(product_reads.OPTION_KEYS, {"tank_volume": ("CONF_DHW_TANK_VOLUME",)}):
        obs_pert = product_reads.observables(ROOT, real_axes)
        pert_unwitnessable_levels = sum(
            len(real_axes[a]) for a, v in obs_pert.items() if not isinstance(v, tuple)
        )

    # Also check select axes declared in config_flow.py not represented as population axes
    cf_text = (ROOT / "custom_components" / "heatpump_optimizer" / "config_flow.py").read_text()
    select_keys = sorted({
        m.group(1)
        for m in re.finditer(r'_F\("[^"]+",\s*(CONF_[A-Z0-9_]+)[^\n]*_select\(', cf_text)
    })
    option_key_consts = {k for ks in product_reads.OPTION_KEYS.values() for k in ks}
    unmapped_selects = [k for k in select_keys if k not in option_key_consts and k != "CONF_COMBI_STORE"]

    print(f"DETAIL omitted_entity_fields={omitted}")
    print(f"DETAIL unwitnessable_axes={unwitnessable}")
    print(f"DETAIL unmapped_select_keys={unmapped_selects}")
    print(f"RESULT population_levels={total_levels} count")
    print(f"RESULT omitted_entity_fields={len(omitted)} count")
    print(f"RESULT perturbed_omitted_entity_fields={len(pert_omitted)} count")
    print(f"RESULT unwitnessable_axes={len(unwitnessable)} count")
    print(f"RESULT unwitnessable_levels={unwitnessable_levels} count")
    print(f"RESULT perturbed_unwitnessable_levels={pert_unwitnessable_levels} count")
    print(f"RESULT unmapped_select_keys={len(unmapped_selects)} count")
    _telemetry(t0_cpu, t0_thr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
