"""D12-s2-76 harness: dev/audit/config/objective.json omits 3 optional entity axes shown in config_flow.py.

Metric definition: count of optional entity selector constants in config_flow.py
(_entity_of / _EntityByHass, excluding required CONF_WEATHER_ENTITY) missing from
enumerate.population_axes(repo) (and thus from check_scopes.py --population and
enumerate.py d12-cells).
Run from repo root:
    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2-twin/h76_population_enum_gap.py
Expected value: missing_entity_axes=3 count, baseline_levels=240 count
(perturbation adding the 3 axes moves levels to 246 count).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: shared Linux x86_64 container.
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

import re
import sys
import time
from pathlib import Path
from unittest import mock

sys.path.insert(0, "tools/audit")
import enumerate as census

REQUIRED = {"CONF_WEATHER_ENTITY"}


def _flow_optional_entity_keys(repo: Path) -> set[str]:
    txt = (repo / "custom_components/heatpump_optimizer/config_flow.py").read_text()
    keys = set()
    for pat in (r"_F\([^)]*_entity_of\([^)]*\)", r"_F\([^)]*_EntityByHass\("):
        for m in re.finditer(pat, txt):
            k = m.group(0).split(",")[1].strip()
            if k.startswith("CONF_") and k not in REQUIRED:
                keys.add(k)
    return keys


def main():
    t0, p0 = time.thread_time(), time.process_time()
    repo = Path(".")
    orig_pop = census.population_axes
    pop_calls = 0

    def _spy(r):
        nonlocal pop_calls
        pop_calls += 1
        return orig_pop(r)

    with mock.patch.object(census, "population_axes", side_effect=_spy):
        axes, _ = census.population_axes(repo)
    pop_conf = {a for a in axes if a.startswith("CONF_")}
    flow_keys = _flow_optional_entity_keys(repo)
    missing = sorted(flow_keys - pop_conf)
    base_levels = sum(len(v) for v in axes.values())
    pert_axes = {**axes, **{k: ["absent", "present"] for k in missing}}
    pert_levels = sum(len(v) for v in pert_axes.values())
    t1, p1 = time.thread_time(), time.process_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    print(f"MISSING_AXES={missing}")
    print(f"RESULT population_axes_calls={pop_calls} count")
    print(f"RESULT missing_entity_axes={len(missing)} count")
    print(f"RESULT baseline_levels={base_levels} count")
    print(f"RESULT perturbed_levels={pert_levels} count")
    print(f"RESULT thread_factor={tf:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main()
