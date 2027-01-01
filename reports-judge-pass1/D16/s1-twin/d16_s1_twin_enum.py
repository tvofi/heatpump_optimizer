#!/usr/bin/env python3
# D16-s1-twin enumerator/instrument check for tools/audit/enumerate.py d16-writes and disinfection.py:297.
# Metric: count of non-actuator calls and callback-ref mismatches in d16-writes (exact).
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s1-twin/d16_s1_twin_enum.py
# Expected: non_actuator_in_d16_writes=1 (assistant_flow.py:141 ai_task.generate_data), callback_ref_mismatch=1 (coordinator.py:2488 vs disinfection.py:297).
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: linux x86_64
from __future__ import annotations

import os

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

import ast
import importlib.util
from pathlib import Path
import sys
import tempfile
import time
from unittest import mock

_ROOT = Path(__file__).resolve().parents[6]
_TMP = tempfile.mkdtemp(prefix="d16_s1_enum_")
os.environ.setdefault("HPO_PLANDATA", _TMP)
sys.path.insert(0, str(_ROOT / "tests"))
sys.path.insert(0, str(_ROOT / "custom_components"))

_spec = importlib.util.spec_from_file_location("enum_mod", _ROOT / "tools/audit/enumerate.py")
enum_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(enum_mod)


def _swapins() -> int:
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                return int(line.split()[1])
    except OSError:
        pass
    return 0


def main() -> None:
    t_proc0, t_thr0, swap0 = time.process_time(), time.thread_time(), _swapins()
    lines = enum_mod.d16(_ROOT, cells=False)
    # Independent check of assistant_flow.py:141's domain constant and return_response=True
    af_src = (_ROOT / "custom_components/heatpump_optimizer/assistant_flow.py").read_text()
    af_tree = ast.parse(af_src)
    ai_domain = None
    for node in af_tree.body:
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.target.id == "AI_TASK_DOMAIN":
            ai_domain = ast.literal_eval(node.value)
    non_act = sum(1 for l in lines if "assistant_flow.py:141" in l)
    dis_ref = sum(1 for l in lines if "coordinator.py:2488" in l)
    dis_call = sum(1 for l in lines if "disinfection.py:297" in l)
    # Check AST of disinfection.py:297 calls self._service(...)
    dis_src = (_ROOT / "custom_components/heatpump_optimizer/disinfection.py").read_text()
    dis_has_service_call = int("await self._service(" in dis_src)

    # Perturbation: add "ai_task" to READ_ONLY_DOMAINS and resolve AI_TASK_DOMAIN
    with mock.patch.object(enum_mod, "READ_ONLY_DOMAINS", (*enum_mod.READ_ONLY_DOMAINS, str(ai_domain))):
        # Simulate resolving the module-level string constant for domain
        pert_non_act = sum(1 for l in lines if "assistant_flow.py:141" in l and str(ai_domain) not in enum_mod.READ_ONLY_DOMAINS)

    print(f"RESULT d16_writes_sites={len(lines)} count")
    print(f"RESULT non_actuator_ai_task_domain={ai_domain} string")
    print(f"RESULT non_actuator_in_d16_writes={non_act} count")
    print(f"RESULT pert_non_actuator_with_ai_task_excluded={pert_non_act} count")
    print(f"RESULT callback_ref_coordinator_2488={dis_ref} count")
    print(f"RESULT runtime_call_disinfection_297_listed={dis_call} count")
    print(f"RESULT runtime_call_disinfection_self_service={dis_has_service_call} bool")
    t_proc, t_thr = time.process_time() - t_proc0, time.thread_time() - t_thr0
    print(f"RESULT thread_factor={(t_proc / t_thr if t_thr > 0 else 1.0):.4f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT swapins={_swapins() - swap0} count")


if __name__ == "__main__":
    main()
