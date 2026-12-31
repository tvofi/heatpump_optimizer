#!/usr/bin/env python3
"""Measure automation blueprints whose entity-id note claims 'regardless of the entry name' without qualifying multi-entry '_2' suffixes.

Metric: count of blueprints/automation/*.yaml entity-picker inputs claiming fixed entity ids regardless of the entry name (omitting the second-entry '_2' qualification that economy_mode_on_price_peak.yaml carries).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D4/s2-twin/h_blueprint_entry_id_claims.py
Expected: unqualified_entry_id_blueprints=3 count; perturbation moves count down to 2.
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: 4 vCPU x86_64 Linux container (box B6, light seat)
Key: description text of each blueprint input referencing heat_pump_optimizer_* entity ids.
"""
from __future__ import annotations

import os
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import glob
import sys
import time
from pathlib import Path

import yaml

sys.path.insert(0, os.getcwd())


def _stats() -> tuple[float, int]:
    load1 = os.getloadavg()[0]
    swapins = 0
    try:
        for line in Path("/proc/vmstat").read_text(encoding="utf-8").splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break
    except OSError:
        swapins = 0
    return load1, swapins


def _load_blueprints() -> dict[str, dict]:
    class _InputLoader(yaml.SafeLoader):
        pass

    _InputLoader.add_constructor("!input", lambda loader, node: f"!input:{loader.construct_scalar(node)}")
    out = {}
    for bp in sorted(glob.glob("blueprints/automation/*.yaml")):
        out[bp] = yaml.load(Path(bp).read_text(encoding="utf-8"), Loader=_InputLoader)
    return out


def _count_unqualified(docs: dict[str, dict]) -> tuple[int, list[str]]:
    bad = []
    for path, doc in docs.items():
        for inp_key, spec in (doc["blueprint"]["input"]).items():
            desc = str(spec.get("description") or "")
            if "regardless of the entry name" in desc and "_2" not in desc:
                bad.append(f"{path}:{inp_key}")
    return len(bad), bad


def main() -> None:
    t0_proc, t0_thr = time.process_time(), time.thread_time()
    docs = _load_blueprints()
    base_count, hits = _count_unqualified(docs)
    for h in hits:
        print(f"DETAIL unqualified={h}")

    # Perturbation: qualify one blueprint input description to match economy_mode_on_price_peak.yaml
    target_bp = "blueprints/automation/charge_ev_from_grid_headroom.yaml"
    docs[target_bp]["blueprint"]["input"]["headroom_sensor"]["description"] = (
        "Entity ids are fixed at `sensor.heat_pump_optimizer_*` on a first entry "
        "(a second entry's ids end in `_2`, unless renamed)."
    )
    pert_count, _ = _count_unqualified(docs)

    dt_proc = time.process_time() - t0_proc
    dt_thr = max(time.thread_time() - t0_thr, 1e-9)
    load1, swapins = _stats()
    print(f"RESULT blueprints_checked={len(docs)} count")
    print(f"RESULT unqualified_entry_id_blueprints={base_count} count")
    print(f"RESULT perturbed_unqualified_entry_id_blueprints={pert_count} count")
    print(f"RESULT thread_factor={dt_proc / dt_thr:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")


if __name__ == "__main__":
    main()
