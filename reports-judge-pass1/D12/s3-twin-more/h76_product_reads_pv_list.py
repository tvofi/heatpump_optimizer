#!/usr/bin/env python3
"""D12-s3-76 (instrument): product_reads.py injects a bare string for list-valued CONF_PV_FORECAST_ENTITIES.

Metric: count of reached-only verdicts when witnessing
`level CONF_PV_FORECAST_ENTITIES=absent` through tools/audit/product_reads.py generality.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3-twin/h76_product_reads_pv_list.py
Expected: baseline_reached_only=1 on baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894;
in-memory perturbation wrapping switch["to"] in a list for CONF_PV_FORECAST_ENTITIES
drops reached_only to 0 (and witnesses the level).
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

HERE = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[6]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools" / "audit") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools" / "audit"))

import product_reads as pr  # noqa: E402
from custom_components.heatpump_optimizer import const, entry_config  # noqa: E402


def _eval_with_switch_value(val: object) -> tuple[str, ...]:
    return entry_config.EntryConfig.from_mapping({const.CONF_PV_FORECAST_ENTITIES: val}).pv_forecast_entities


def _run_case(label: str, *, wrap_list: bool) -> dict[str, object]:
    with tempfile.TemporaryDirectory(prefix="h76_") as td:
        ledger = Path(td) / "led.tsv"
        ledger.write_text(
            "level CONF_PV_FORECAST_ENTITIES=absent\tsimulation\t"
            "dev/audit/rounds/round13/D12/s3-twin/ca_00.py::ca_row_00\n"
        )
        real_switch = pr.switch_of

        def _patched_switch(obs, axis_levels, level, ordinal):
            sw = real_switch(obs, axis_levels, level, ordinal)
            if wrap_list and sw.get("keys") == [const.CONF_PV_FORECAST_ENTITIES] and sw.get("to") is not None:
                sw["to"] = [sw["to"]]
            return sw

        with mock.patch.object(pr, "switch_of", side_effect=_patched_switch):
            out = pr.read_generality(ROOT, ledger, jobs=1)

    res_line = out[-1]
    row_line = next((l for l in out if l.startswith("level CONF_PV_FORECAST_ENTITIES=absent\t")), "")
    reached_only = 1 if "reached-only=1" in res_line else 0
    levels_witnessed = 1 if "levels=1" in res_line else 0
    return {
        "label": label,
        "reached_only": reached_only,
        "levels_witnessed": levels_witnessed,
        "row": row_line,
        "result": res_line,
    }


def main() -> int:
    t0 = time.perf_counter()
    c0 = time.process_time()
    th0 = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)

    # Confirm EntryConfig drops bare string vs accepts list.
    bare_parsed = _eval_with_switch_value(pr.UNHELD_ENTITY)
    list_parsed = _eval_with_switch_value([pr.UNHELD_ENTITY])
    # Null control: present -> absent removes the list cleanly and is witnessed.
    with tempfile.TemporaryDirectory(prefix="h76_null_") as td:
        led = Path(td) / "null.tsv"
        led.write_text(
            "level CONF_PV_FORECAST_ENTITIES=present\tsimulation\t"
            "dev/audit/rounds/round13/D12/s3-twin/ca_01.py::ca_row_01\n"
        )
        null_out = pr.read_generality(ROOT, led, jobs=1)
    null_ok = int("levels=1" in null_out[-1] and "reached-only=0" in null_out[-1])

    base = _run_case("baseline", wrap_list=False)
    pert = _run_case("perturbed", wrap_list=True)

    elapsed = time.perf_counter() - t0
    cpu = time.process_time() - c0
    tcpu = max(time.thread_time() - th0, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]
    swapins = ru1.ru_majflt - ru0.ru_majflt

    print(f"PARSED bare={bare_parsed} list={list_parsed}")
    print(f"BASELINE {base}")
    print(f"PERTURBED {pert}")
    print(f"NULL_CONTROL {null_out[-1]}")
    print(f"RESULT bare_string_dropped={int(bare_parsed == () and len(list_parsed) == 1)} flag")
    print(f"RESULT baseline_reached_only={base['reached_only']} count")
    print(f"RESULT baseline_levels_witnessed={base['levels_witnessed']} count")
    print(f"RESULT perturbed_reached_only={pert['reached_only']} count")
    print(f"RESULT perturbed_levels_witnessed={pert['levels_witnessed']} count")
    print(f"RESULT null_control_ok={null_ok} flag")
    print(f"RESULT thread_factor={cpu / tcpu:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT elapsed_s={elapsed:.3f} s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
