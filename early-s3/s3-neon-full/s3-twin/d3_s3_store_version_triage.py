#!/usr/bin/env python3
"""D3-s3 false-equivalent triage: bumping arbiter_record._STORE_VERSION or duty_switch.STORE_VERSION raises NotImplementedError.

Metric: count of D3-s3 STORE_VERSION constants triaged equivalent whose v1->v2 reload raises NotImplementedError (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_store_version_triage.py
Perturbation: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3-twin/d3_s3_store_version_triage.py --perturb
Expected: store_version_reload_failures=0 count (baseline v1); store_version_reload_failures=2 count (--perturb v2)
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64 4-vCPU container, Python 3.14.7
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

import asyncio
import sys
import time
from contextlib import nullcontext
from pathlib import Path
from unittest.mock import patch


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def _load1() -> float:
    try:
        return float(Path("/proc/loadavg").read_text().split()[0])
    except (OSError, ValueError, IndexError):
        return -1.0


async def _run_probe(perturb: bool) -> tuple[int, int, list[str]]:
    root = Path.cwd()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    from homeassistant.core import HomeAssistant
    from homeassistant.helpers import storage as ha_storage
    from custom_components.heatpump_optimizer import arbiter_record as ar
    from custom_components.heatpump_optimizer import duty_switch as ds

    sys.path.insert(0, str(root / "tests"))
    import mutation_table as m

    b = m.load_budgets()
    tr = b.get("survivor_triage", {})
    inv = m.inventory()
    triaged = 0
    for s in inv:
        if s["file"] in (
            "custom_components/heatpump_optimizer/arbiter_record.py",
            "custom_components/heatpump_optimizer/duty_switch.py",
        ) and s["kind"] == "CONST" and "STORE_VERSION" in s["old"]:
            rec = tr.get(s["anchor"])
            if m.disposition_matches(rec, s) and rec.get("verdict") == "equivalent":
                triaged += 1

    failures = 0
    details = []
    hass = HomeAssistant()

    # 1. arbiter_record.store_of
    ha_storage._reset_store_disk()
    s1 = ar.store_of(hass, "probe_e1")
    await s1.async_save({"written": {}, "log": []})
    ctx1 = patch.object(ar, "_STORE_VERSION", 2) if perturb else nullcontext()
    with ctx1:
        try:
            got = await ar.store_of(hass, "probe_e1").async_load()
            details.append(f"arbiter_record: ok (type={type(got).__name__})")
        except NotImplementedError:
            failures += 1
            details.append("arbiter_record: RAISED NotImplementedError")

    # 2. duty_switch.record_for
    ha_storage._reset_store_disk()

    class _Entry:
        entry_id = "probe_e2"

    class _Coord:
        def __init__(self, h):
            self.hass = h
            self.entry = _Entry()

    await ds.record_for(_Coord(hass)).store.async_save({"rows": {}})
    ctx2 = patch.object(ds, "STORE_VERSION", 2) if perturb else nullcontext()
    with ctx2:
        try:
            got = await ds.record_for(_Coord(hass)).store.async_load()
            details.append(f"duty_switch: ok (type={type(got).__name__})")
        except NotImplementedError:
            failures += 1
            details.append("duty_switch: RAISED NotImplementedError")

    return triaged, failures, details


def main() -> int:
    perturb = "--perturb" in sys.argv[1:]
    t_cpu0 = time.process_time()
    t_thr0 = time.thread_time()
    sw0 = _swapins()

    triaged, failures, details = asyncio.run(_run_probe(perturb))
    for d in details:
        print(f"PROBE {d}")

    dt_cpu = time.process_time() - t_cpu0
    dt_thr = max(time.thread_time() - t_thr0, 1e-9)
    print(f"RESULT store_version_triaged_equivalent={triaged} count")
    print(f"RESULT store_version_reload_failures={failures} count")
    print(f"RESULT thread_factor={dt_cpu / dt_thr:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins() - sw0} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
