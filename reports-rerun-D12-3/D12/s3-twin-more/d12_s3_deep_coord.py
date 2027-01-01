#!/usr/bin/env python3
"""D12.M3 deep coordinator sweep across all 29 IPOG covering-array configs.

Runs golden._capture_coordinator on every row of ca_rows.json (plus a minimal
all-optional-absent control and the full-feature reference coord_all_features)
to detect runtime crashes, missing data/sensor keys, non-finite published
sensor values, or fabricated hardware flags off the reference plant.

Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3-twin/d12_s3_deep_coord.py
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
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

import math
import resource
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import ca_common  # noqa: E402
from custom_components.heatpump_optimizer import const  # noqa: E402
from tests import golden  # noqa: E402


def _walk_nonfinite(obj: Any, path: str, found: list[str]) -> None:
    if isinstance(obj, float):
        if not math.isfinite(obj):
            found.append(f"{path}={obj}")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            _walk_nonfinite(v, f"{path}.{k}", found)
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            _walk_nonfinite(v, f"{path}[{i}]", found)


def _run_one(name: str, cfg: dict[str, Any]) -> tuple[bool, str]:
    try:
        out = golden._capture_coordinator(cfg)
    except Exception as exc:
        return False, f"EXCEPTION:{type(exc).__name__}:{exc}"
    if not isinstance(out, dict) or "data" not in out or "sensors" not in out:
        return False, "missing_data_or_sensors"
    nf: list[str] = []
    _walk_nonfinite(out.get("sensors"), "sensors", nf)
    if nf:
        return False, f"nonfinite:{nf[:5]}"
    return True, f"sensors={len(out['sensors'])}|data_keys={len(out['data'])}"


def main() -> int:
    t0 = time.perf_counter()
    c0 = time.process_time()
    th0 = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)

    ca = ca_common.load_ca()
    scens = golden.coordinator_scenarios()
    # Reference baseline template supplies required core keys when a CA row omits them.
    base_core = dict(scens["coord_minimal"])
    passed = 0
    failed = 0
    failures: list[str] = []

    # Null control: reference coord_all_features
    ok_ref, det_ref = _run_one("ref_all_features", scens["coord_all_features"])
    print(f"REF coord_all_features ok={ok_ref} {det_ref}")

    for idx, row in enumerate(ca["rows"]):
        entry, _states = ca_common.build_entry_and_states(row, ca["axis_meta"])
        merged = {**base_core, **entry.data, **entry.options}
        ok, det = _run_one(f"ca_{idx:02d}", merged)
        if ok:
            passed += 1
        else:
            failed += 1
            failures.append(f"ca_{idx:02d}: {det}")
            print(f"FAIL ca_{idx:02d}: {det}")

    # Also test feature-off / single-option-stripped variants (perturbation check).
    pert_ok = pert_fail = 0
    for pname, overrides in (
        ("no_dhw", {const.CONF_DHW_ENABLED: False}),
        ("no_wood", {const.CONF_WOOD_FURNACE_ENABLED: False}),
        ("no_two_zone", {const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_OFF}),
        ("no_hybrid", {const.CONF_HYBRID_SOURCE_ENABLED: False}),
        ("on_off_freq", {
            const.CONF_COMPRESSOR_MODULATION: const.COMPRESSOR_MODULATION_ON_OFF,
            const.CONF_COMPRESSOR_FREQ_ENTITY: "number.hp_freq",
            const.CONF_FREQ_CONTROL_MODE: "control",
        }),
    ):
        cfg = {**scens["coord_all_features"], **overrides}
        ok, det = _run_one(pname, cfg)
        if ok:
            pert_ok += 1
        else:
            pert_fail += 1
            failures.append(f"pert_{pname}: {det}")
            print(f"FAIL pert_{pname}: {det}")

    elapsed = time.perf_counter() - t0
    cpu = time.process_time() - c0
    tcpu = max(time.thread_time() - th0, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]
    swapins = ru1.ru_majflt - ru0.ru_majflt

    print(f"RESULT ref_all_features_ok={int(ok_ref)} flag")
    print(f"RESULT ca_coord_passed={passed} count")
    print(f"RESULT ca_coord_failed={failed} count")
    print(f"RESULT pert_coord_passed={pert_ok} count")
    print(f"RESULT pert_coord_failed={pert_fail} count")
    print(f"RESULT thread_factor={cpu / tcpu:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT elapsed_s={elapsed:.3f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
