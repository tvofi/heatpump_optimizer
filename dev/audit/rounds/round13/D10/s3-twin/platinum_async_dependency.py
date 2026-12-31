#!/usr/bin/env python3
# Metric: count of Platinum async-dependency violations across manifest requirements and package AST (0 = pass)
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s3-twin/platinum_async_dependency.py
# Expected: async_dep_violations=0 count (exact); with --perturb: async_dep_violations=1 count
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: linux x86_64 (provisional for any timing fields)
"""Check Platinum rule `async-dependency` over custom_components/heatpump_optimizer."""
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

import argparse
import ast
import json
import pathlib
import sys
import time
from typing import Any

PKG = pathlib.Path("custom_components/heatpump_optimizer")
MANIFEST = PKG / "manifest.json"

BLOCKING_NET_MODULES = frozenset({
    "requests",
    "urllib",
    "httpx",
    "socket",
    "http",
    "ftplib",
    "smtplib",
    "imaplib",
    "poplib",
    "telnetlib",
    "xmlrpc",
    "ssl",
})
NUMPY_IO_ATTRS = frozenset({
    "load",
    "loadtxt",
    "genfromtxt",
    "fromfile",
    "save",
    "savez",
    "savez_compressed",
    "savetxt",
    "tofile",
    "memmap",
})
BLOCKING_CALL_NAMES = frozenset({
    "open",
    "read_text",
    "write_text",
    "read_bytes",
    "write_bytes",
    "listdir",
    "scandir",
    "walk",
    "stat",
    "exists",
    "is_file",
    "is_dir",
    "mkdir",
    "unlink",
    "rename",
    "sleep",
    "Popen",
    "CDLL",
    "load_library",
})


def _scan_trees(trees: dict[str, ast.Module]) -> dict[str, Any]:
    blocking_net: list[str] = []
    numpy_io: list[str] = []
    scipy_non_opt: list[str] = []
    blocking_async: list[str] = []
    executor_calls: list[str] = []
    import_executor_calls: list[str] = []
    threadpoolctl_imports: list[str] = []

    for name, tree in sorted(trees.items()):
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0]
                    if top in BLOCKING_NET_MODULES:
                        blocking_net.append(f"{name}:{node.lineno}:import {alias.name}")
                    if top == "threadpoolctl":
                        threadpoolctl_imports.append(f"{name}:{node.lineno}:import {alias.name}")
                    if top == "scipy" and alias.name not in ("scipy.optimize",):
                        scipy_non_opt.append(f"{name}:{node.lineno}:import {alias.name}")
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                top = node.module.split(".")[0]
                if top in BLOCKING_NET_MODULES:
                    blocking_net.append(f"{name}:{node.lineno}:from {node.module}")
                if top == "threadpoolctl":
                    threadpoolctl_imports.append(f"{name}:{node.lineno}:from {node.module}")
                if top == "scipy":
                    for alias in node.names:
                        fq = f"{node.module}.{alias.name}"
                        if fq not in ("scipy.optimize.linprog", "scipy.optimize.minimize"):
                            scipy_non_opt.append(f"{name}:{node.lineno}:{fq}")
            elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                if node.value.id in ("np", "numpy") and node.attr in NUMPY_IO_ATTRS:
                    numpy_io.append(f"{name}:{node.lineno}:{node.value.id}.{node.attr}")
            elif isinstance(node, ast.Call):
                callee = (
                    node.func.id
                    if isinstance(node.func, ast.Name)
                    else node.func.attr
                    if isinstance(node.func, ast.Attribute)
                    else ""
                )
                if callee == "async_add_executor_job":
                    executor_calls.append(f"{name}:{node.lineno}")
                elif callee == "async_add_import_executor_job":
                    import_executor_calls.append(f"{name}:{node.lineno}")
            if isinstance(node, ast.AsyncFunctionDef):
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call):
                        cname = (
                            sub.func.id
                            if isinstance(sub.func, ast.Name)
                            else sub.func.attr
                            if isinstance(sub.func, ast.Attribute)
                            else ""
                        )
                        if cname in BLOCKING_CALL_NAMES:
                            blocking_async.append(f"{name}:{sub.lineno}:{node.name}:{cname}")

    violations = len(blocking_net) + len(numpy_io) + len(scipy_non_opt) + len(blocking_async)
    return {
        "blocking_net": blocking_net,
        "numpy_io": numpy_io,
        "scipy_non_opt": scipy_non_opt,
        "blocking_async": blocking_async,
        "executor_calls": executor_calls,
        "import_executor_calls": import_executor_calls,
        "threadpoolctl_imports": threadpoolctl_imports,
        "violations": violations,
    }


def _swapins() -> int:
    try:
        import resource
        return int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)
    except Exception:
        return 0


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--perturb", action="store_true", help="Inject in-memory `import requests`")
    args = parser.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    reqs = manifest.get("requirements", [])
    trees = {p.name: ast.parse(p.read_text(encoding="utf-8"), str(p)) for p in sorted(PKG.glob("*.py"))}
    if args.perturb:
        trees["__perturbed_probe__.py"] = ast.parse("import requests\n", "__perturbed_probe__.py")

    res = _scan_trees(trees)
    d_proc = time.process_time() - t_proc0
    d_thr = time.thread_time() - t_thr0
    tf = (d_proc / d_thr) if d_thr > 0 else 1.0
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = 0.0

    print(f"manifest_requirements={reqs}")
    print(f"RESULT files_scanned={len(trees)} count")
    print(f"RESULT threadpoolctl_in_manifest={int(any('threadpoolctl' in r for r in reqs))} count")
    print(f"RESULT threadpoolctl_imports={len(res['threadpoolctl_imports'])} count")
    print(f"RESULT blocking_net_imports={len(res['blocking_net'])} count")
    print(f"RESULT numpy_io_calls={len(res['numpy_io'])} count")
    print(f"RESULT scipy_non_opt_imports={len(res['scipy_non_opt'])} count")
    print(f"RESULT blocking_in_async_def={len(res['blocking_async'])} count")
    print(f"RESULT executor_job_calls={len(res['executor_calls'])} count")
    print(f"RESULT import_executor_calls={len(res['import_executor_calls'])} count")
    print(f"RESULT async_dep_violations={res['violations']} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
