#!/usr/bin/env python3
"""D12-s3-73: quick_setup.derive writes wood tank probes when wood_buffer_tank=False.

Metric: count of quick-setup flows (initial derive, options reanswer) where an
explicit FIELD_WOOD_BUFFER_TANK=False answer with probe entities selected still
stores wood probe keys and flips stored_answers()[FIELD_WOOD_BUFFER_TANK] to True.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3-twin/h73_quick_setup_wood_no.py
Expected: baseline leaks=2 (setup + options); perturbation leaks=0.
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

from custom_components.heatpump_optimizer import config_flow, const, quick_setup


def _evaluate(label: str) -> dict[str, object]:
    answers_no = {
        quick_setup.FIELD_TWO_ZONE: False,
        quick_setup.FIELD_BUFFER_TANK: False,
        quick_setup.FIELD_DHW_TANK: True,
        quick_setup.FIELD_WOOD_FURNACE: False,
        quick_setup.FIELD_WOOD_BUFFER_TANK: False,
        const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.wt_top",
        const.CONF_WOOD_TANK_BOTTOM_ENTITY: "sensor.wt_bot",
    }
    leaks = 0
    # 1. Initial setup derive (reachable on second submit of ConfigFlow.async_step_quick_setup)
    d_setup = quick_setup.derive(answers_no, {})
    s_setup = quick_setup.stored_answers(d_setup)
    setup_leak = (
        bool(d_setup.get(const.CONF_WOOD_TANK_TOP_ENTITY))
        and s_setup.get(quick_setup.FIELD_WOOD_BUFFER_TANK) is True
    )
    if setup_leak:
        leaks += 1

    # 2. Options flow reanswer on an entry that had no wood tank (said=False)
    current_empty = {
        const.CONF_DHW_ENABLED: True,
        const.CONF_WOOD_FURNACE_ENABLED: False,
    }
    res_opts = quick_setup.reanswer(
        answers_no, current_empty, config_flow._QUESTIONNAIRE_DEFAULTS, config_flow.same_setting
    )
    opts_leak = False
    if res_opts is not None:
        derived_opts, _changed_opts = res_opts
        merged_opts = {**current_empty, **derived_opts}
        s_opts = quick_setup.stored_answers(merged_opts)
        opts_leak = (
            bool(derived_opts.get(const.CONF_WOOD_TANK_TOP_ENTITY))
            and s_opts.get(quick_setup.FIELD_WOOD_BUFFER_TANK) is True
        )
        if opts_leak:
            leaks += 1

    # Null control: wood_buffer_tank=True stores probes and reads back True
    answers_yes = {**answers_no, quick_setup.FIELD_WOOD_BUFFER_TANK: True}
    d_yes = quick_setup.derive(answers_yes, {})
    null_ok = (
        d_yes.get(const.CONF_WOOD_TANK_TOP_ENTITY) == "sensor.wt_top"
        and quick_setup.stored_answers(d_yes).get(quick_setup.FIELD_WOOD_BUFFER_TANK) is True
    )
    return {
        "label": label,
        "leaks": leaks,
        "setup_leak": setup_leak,
        "opts_leak": opts_leak,
        "null_ok": null_ok,
    }


def _patched_derive(orig):
    def _wrapper(answers, current={}):
        if not answers.get(quick_setup.FIELD_WOOD_BUFFER_TANK, quick_setup.SHIPPED_ANSWERS[quick_setup.FIELD_WOOD_BUFFER_TANK]):
            answers = {k: v for k, v in answers.items() if k not in quick_setup.WOOD_PROBES}
        return orig(answers, current)

    return _wrapper


def main() -> int:
    t0 = time.perf_counter()
    c0 = time.process_time()
    th0 = time.thread_time()
    ru0 = resource.getrusage(resource.RUSAGE_SELF)
    with tempfile.TemporaryDirectory() as tmp:
        os.environ["TMPDIR"] = tmp
        base = _evaluate("baseline")
        orig = quick_setup.derive
        with mock.patch.object(quick_setup, "derive", _patched_derive(orig)):
            pert = _evaluate("perturbed")
    elapsed = time.perf_counter() - t0
    cpu = time.process_time() - c0
    tcpu = max(time.thread_time() - th0, 1e-9)
    ru1 = resource.getrusage(resource.RUSAGE_SELF)
    load1 = os.getloadavg()[0]
    swapins = ru1.ru_majflt - ru0.ru_majflt

    print(f"BASELINE {base}")
    print(f"PERTURBED {pert}")
    print("RESULT instrumented_symbol=quick_setup.derive symbol")
    print(f"RESULT baseline_leaks={base['leaks']} count")
    print(f"RESULT perturbed_leaks={pert['leaks']} count")
    print(f"RESULT null_control_ok={int(base['null_ok'])} flag")
    print(f"RESULT thread_factor={cpu / tcpu:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    print(f"RESULT elapsed_s={elapsed:.3f} s")
    assert base["null_ok"] and pert["null_ok"]
    assert base["leaks"] == 2 and pert["leaks"] == 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
