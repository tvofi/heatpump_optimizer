"""D1.M4 harness: tools/audit/enumerate.py d1-solve-state omits real executor-boundary call sites in coordinator.py.

Metric: missed_executor_sites = count of coordinator.py _await_off_loop/_await_optimize/_await_process call sites absent from enumerate.d1solve() output (count).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s1-twin/m4_enumerate_solve_state_gap.py
Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894): enum_functions=2, actual_call_functions>=8, missed_executor_sites>=6; perturbed (HPO_PERTURB=1): missed_executor_sites=0 (exact).
Machine: Linux 6.18.65 x86_64, 4 vCPU, Python 3.14.7.
Perturbation key: delivered set of function names returned by enumerate.d1solve().
"""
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
import contextlib
import resource
import sys
import time
from pathlib import Path
from unittest import mock

sys.path.insert(0, "tools/audit")
import enumerate as enum_mod

DISPATCH_NAMES = ("_await_off_loop", "_await_optimize", "_await_process")
# Exclude the definitions/internal forwarding calls inside the dispatcher helpers themselves.
DISPATCH_DEFS = set(DISPATCH_NAMES)


def _actual_dispatch_sites(coord_path: Path) -> list[tuple[str, int, str]]:
    tree = ast.parse(coord_path.read_text())
    out: list[tuple[str, int, str]] = []

    def _walk(node: ast.AST, enclosing: str) -> None:
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                name = child.name
                _walk(child, name)
            elif isinstance(child, ast.ClassDef):
                _walk(child, enclosing)
            else:
                if isinstance(child, ast.Call):
                    f = child.func
                    cname = f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""
                    if cname in DISPATCH_NAMES and enclosing not in DISPATCH_DEFS:
                        out.append((enclosing, child.lineno, cname))
                _walk(child, enclosing)

    _walk(tree, "<module>")
    return sorted(out)


def _complete_d1solve(repo: Path, **_kw) -> list[str]:
    coord_path = repo / "custom_components/heatpump_optimizer/coordinator.py"
    return sorted({f"{fn} {callee}" for fn, _ln, callee in _actual_dispatch_sites(coord_path)})


def main() -> None:
    repo = Path(".")
    coord_path = repo / "custom_components/heatpump_optimizer/coordinator.py"
    perturb = os.environ.get("HPO_PERTURB") == "1"
    t0_proc = time.process_time()
    t0_thr = time.thread_time()
    sw0 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt

    actual_sites = _actual_dispatch_sites(coord_path)
    actual_fns = sorted({fn for fn, _ln, _c in actual_sites})

    ctx = mock.patch.object(enum_mod, "d1solve", _complete_d1solve) if perturb else contextlib.nullcontext()
    with ctx:
        lines = enum_mod.d1solve(repo)
    enum_fns = sorted({line.split(" ", 1)[0] for line in lines})
    missed_fns = sorted(set(actual_fns) - set(enum_fns))

    print(f"RESULT enum_lines={len(lines)} count")
    print(f"RESULT enum_functions={len(enum_fns)} count")
    print(f"RESULT actual_call_sites={len(actual_sites)} count")
    print(f"RESULT actual_call_functions={len(actual_fns)} count")
    print(f"RESULT missed_executor_sites={len(missed_fns)} count")
    print(f"RESULT missed_names={','.join(missed_fns) or 'none'} text")

    dp = time.process_time() - t0_proc
    dt = max(time.thread_time() - t0_thr, 1e-9)
    sw1 = resource.getrusage(resource.RUSAGE_SELF).ru_majflt
    load1 = os.getloadavg()[0]
    print(f"RESULT thread_factor={dp / dt:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={sw1 - sw0} count")


if __name__ == "__main__":
    main()
