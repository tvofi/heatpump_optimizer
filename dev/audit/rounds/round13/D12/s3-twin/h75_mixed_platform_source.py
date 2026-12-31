#!/usr/bin/env python3
"""D12-s3-75: device_prefill._table_sources misattributes unmatched platform on mixed device.

Metric: count of resolved roles attributed to tuya_local when only tuya_heat_pump's
signature matched (device_prefill.py:281 documents this gap as #4381).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3-twin/h75_mixed_platform_source.py
Expected: baseline misattributed_roles=2 (matched_sources=tuya_heat_pump, tuya_local);
perturbation misattributed_roles=0 (matched_sources=tuya_heat_pump).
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
from unittest import mock

ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from custom_components.heatpump_optimizer import device_prefill


def _mixed_records() -> list[device_prefill.EntityRecord]:
    return [
        device_prefill.EntityRecord("tuya_heat_pump", "dev_T4", "sensor.hp_t4", "Outdoor", device_class="temperature", unit="°C"),
        device_prefill.EntityRecord("tuya_heat_pump", "dev_DHWSET", "number.hp_dhw", "DHW Setpoint", device_class="temperature", unit="°C"),
        device_prefill.EntityRecord("tuya_heat_pump", "dev_Tin", "sensor.hp_tin", "Inlet", device_class="temperature", unit="°C"),
        device_prefill.EntityRecord("tuya_heat_pump", "dev_night_mode", "switch.hp_night", "Night mode"),
        # Unmatched tuya_local entity (signature requires outlet_temperature too)
        device_prefill.EntityRecord("tuya_local", "dev_sensor_outdoor_temperature", "sensor.tl_out", "Extra", device_class="temperature", unit="°C"),
    ]


def _pure_thp_records() -> list[device_prefill.EntityRecord]:
    return _mixed_records()[:-1]


def _evaluate(label: str) -> dict[str, object]:
    res = device_prefill.resolve_with_fallback(_mixed_records())
    disc = device_prefill.disclaimer(res)
    misattr = sorted(role for role, src in res.source.items() if src == "tuya_local")
    res_null = device_prefill.resolve_with_fallback(_pure_thp_records())
    disc_null = device_prefill.disclaimer(res_null)
    return {
        "label": label,
        "misattributed_roles": len(misattr),
        "roles": misattr,
        "matched_sources": disc["matched_sources"],
        "null_matched_sources": disc_null["matched_sources"],
    }


def _patched_table_sources(records, roles):
    pool = list(records)
    out: dict[str, str] = {}
    for platform in sorted({r.platform for r in pool if r.platform in device_prefill._SOURCES}):
        table, signature, separator = device_prefill._SOURCES[platform]
        own = [r for r in pool if r.platform == platform]
        matched = device_prefill._matched_keys(
            own,
            set(table) | {pair for group in signature for pair in group},
            separator,
        )
        if not all(group & matched.keys() for group in signature):
            continue
        for _pair, (role, _scale) in table.items():
            if role in roles:
                out[role] = platform
    return out


def main() -> int:
    t0 = time.perf_counter()
    c0 = time.process_time()
    th0 = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["TMPDIR"] = tmp
        base = _evaluate("baseline")
        with mock.patch.object(device_prefill, "_table_sources", _patched_table_sources):
            pert = _evaluate("perturbed")
    elapsed = time.perf_counter() - t0
    cpu = time.process_time() - c0
    tcpu = max(time.thread_time() - th0, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]
    swapins = ru1.ru_majflt - ru0.ru_majflt

    print(f"BASELINE {base}")
    print(f"PERTURBED {pert}")
    print("RESULT instrumented_symbol=device_prefill._table_sources symbol")
    print(f"RESULT baseline_misattributed_roles={base['misattributed_roles']} count")
    print(f"RESULT baseline_matched_sources={base['matched_sources']} token")
    print(f"RESULT perturbed_misattributed_roles={pert['misattributed_roles']} count")
    print(f"RESULT perturbed_matched_sources={pert['matched_sources']} token")
    print(f"RESULT null_matched_sources={base['null_matched_sources']} token")
    print(f"RESULT thread_factor={cpu / tcpu:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT elapsed_s={elapsed:.3f} s")
    assert base["null_matched_sources"] == "tuya_heat_pump"
    assert base["misattributed_roles"] == 2 and pert["misattributed_roles"] == 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
