#!/usr/bin/env python3
# Metric: count of manifest.json requirements missing both py.typed and a types-<pkg> stub package (0 = pass)
# Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D10/s3-twin/platinum_strict_typing.py
# Expected: manifest_reqs_missing_py_typed=1 count (exact; scipy), scipy_import_untyped_errors=2 count when mypy runs against venv-ci; with --perturb: manifest_reqs_missing_py_typed=0 count, scipy_import_untyped_errors=0 count
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: linux x86_64 (provisional for any timing fields)
"""Check Platinum rule `strict-typing` over manifest requirements, package typing, and doc_claims."""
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
import importlib.metadata
import json
import pathlib
import re
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from typing import Any

PKG = pathlib.Path("custom_components/heatpump_optimizer")
MANIFEST = PKG / "manifest.json"
QS_FILE = PKG / "quality_scale.yaml"
TYPING_LOCK = pathlib.Path("tests/requirements-typing.txt")
DOC_CLAIMS = pathlib.Path("tests/doc_claims.py")
SUPPRESSION_RE = re.compile(r"#\s*type:\s*ignore|#\s*mypy:|\bno_type_check\b")
REQ_NAME_RE = re.compile(r"^\s*([A-Za-z0-9][A-Za-z0-9._-]*)")


def _dist_name(req: str) -> str:
    m = REQ_NAME_RE.match(req)
    return m.group(1) if m else req


def _installed_has_py_typed(dist_name: str) -> tuple[str | None, bool]:
    try:
        dist = importlib.metadata.distribution(dist_name)
    except importlib.metadata.PackageNotFoundError:
        return None, False
    files = dist.files or []
    return dist.version, any(f.name == "py.typed" for f in files)


def _installed_dist(dist_name: str) -> str | None:
    try:
        return importlib.metadata.version(dist_name)
    except importlib.metadata.PackageNotFoundError:
        return None


def _run_mypy_on_scipy_callers(py_files: list[str]) -> int | None:
    """Count [import-untyped] errors for scipy against sys.executable's environment."""
    mypy_exe = shutil.which("mypy")
    typing_py = os.environ.get("HPO_TYPING_PYTHON")
    cmd: list[str]
    if mypy_exe:
        cmd = [mypy_exe]
    elif typing_py and pathlib.Path(typing_py).exists():
        cmd = [typing_py, "-m", "mypy"]
    else:
        return None

    env = {k: v for k, v in os.environ.items() if k not in ("MYPYPATH", "PYTHONPATH")}
    with tempfile.TemporaryDirectory() as td:
        full_cmd = cmd + [
            "--strict",
            "--no-incremental",
            "--no-error-summary",
            "--cache-dir",
            td,
            "--python-version",
            "3.14",
            "--python-executable",
            sys.executable,
            *py_files,
        ]
        proc = subprocess.run(full_cmd, capture_output=True, text=True, env=env)
    out = proc.stdout + proc.stderr
    return sum(1 for ln in out.splitlines() if "scipy" in ln and "[import-untyped]" in ln)


def _doc_claims_checks() -> dict[str, Any]:
    src = DOC_CLAIMS.read_text(encoding="utf-8")
    tree = ast.parse(src, str(DOC_CLAIMS))
    pkg_trees = {p.name: ast.parse(p.read_text(encoding="utf-8"), str(p)) for p in sorted(PKG.glob("*.py"))}
    ns: dict[str, Any] = {
        "ast": ast,
        "re": re,
        "pathlib": pathlib,
        "PKG": PKG,
        "_PKG_TREES": pkg_trees,
        "QUALITY_SCALE": QS_FILE.read_text(encoding="utf-8"),
    }
    wanted = {
        "_rule_block",
        "_names_bare_entry",
        "bare_entry_annotations",
        "_ENTRY_PARAM_NAMES",
        "_CONFIG_ENTRY_ATTRS",
        "untyped_entry_params",
        "untyped_coordinators",
        "py_typed_files",
    }
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.Assign)):
            name = (
                node.name
                if isinstance(node, ast.FunctionDef)
                else (node.targets[0].id if isinstance(node.targets[0], ast.Name) else None)
            )
            if name in wanted:
                exec(compile(ast.Module(body=[node], type_ignores=[]), str(DOC_CLAIMS), "exec"), ns)

    untyped_req_checks = sum(1 for ln in src.splitlines() if "untyped_requirements" in ln)
    seen_coords, untyped_coords = ns["untyped_coordinators"]()
    return {
        "pkg_py_typed": ns["py_typed_files"](PKG),
        "bare_entry": ns["bare_entry_annotations"](),
        "untyped_entry": ns["untyped_entry_params"](),
        "seen_coords": seen_coords,
        "untyped_coords": untyped_coords,
        "untyped_req_checks": untyped_req_checks,
        "pkg_trees": pkg_trees,
    }


def _audit_manifest_requirements(
    reqs: list[str], *, force_scipy_py_typed: bool = False
) -> dict[str, Any]:
    missing_py_typed: list[str] = []
    missing_types_pkg: list[str] = []
    missing_any_stub_installed: list[str] = []
    details: list[str] = []
    lock_text = TYPING_LOCK.read_text(encoding="utf-8") if TYPING_LOCK.exists() else ""

    for req in reqs:
        name = _dist_name(req)
        ver, has_py_typed = _installed_has_py_typed(name)
        if force_scipy_py_typed and name.lower() == "scipy":
            has_py_typed = True
        types_ver = _installed_dist(f"types-{name}")
        stubs_ver = _installed_dist(f"{name}-stubs")
        lock_has_stubs = bool(re.search(rf"^{re.escape(name)}-stubs==", lock_text, re.M))
        details.append(
            f"{req}:installed={ver},py_typed={has_py_typed},types_pkg={types_ver},stubs_pkg={stubs_ver},lock_stubs={lock_has_stubs}"
        )
        if not has_py_typed:
            missing_py_typed.append(name)
            if types_ver is None:
                missing_types_pkg.append(name)
            if stubs_ver is None and types_ver is None:
                missing_any_stub_installed.append(name)

    return {
        "total": len(reqs),
        "missing_py_typed": missing_py_typed,
        "missing_types_pkg": missing_types_pkg,
        "missing_any_stub_installed": missing_any_stub_installed,
        "details": details,
    }


def _count_suppressions_and_missing_annotations(pkg_trees: dict[str, ast.Module]) -> tuple[int, int, int]:
    suppressions = 0
    missing_ann = 0
    threadpoolctl_imports = 0
    for name, tree in sorted(pkg_trees.items()):
        text = (PKG / name).read_text(encoding="utf-8")
        suppressions += len(SUPPRESSION_RE.findall(text))
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                a = node.args
                unann = [
                    arg.arg
                    for arg in a.posonlyargs + a.args + a.kwonlyargs
                    if arg.arg not in ("self", "cls") and arg.annotation is None
                ]
                if a.vararg and a.vararg.annotation is None:
                    unann.append("*" + a.vararg.arg)
                if a.kwarg and a.kwarg.annotation is None:
                    unann.append("**" + a.kwarg.arg)
                if node.returns is None or unann:
                    missing_ann += 1
            elif isinstance(node, ast.Import):
                threadpoolctl_imports += sum(
                    1 for al in node.names if al.name.split(".")[0] == "threadpoolctl"
                )
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                if node.module.split(".")[0] == "threadpoolctl":
                    threadpoolctl_imports += 1
    return suppressions, missing_ann, threadpoolctl_imports


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--perturb",
        action="store_true",
        help="Drop scipy>=1.10.0 from the in-memory manifest requirements list",
    )
    args = parser.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    reqs = list(manifest.get("requirements", []))
    scipy_callers = [
        str(PKG / "dhw_planner.py"),
        str(PKG / "optimizer.py"),
    ]
    if args.perturb:
        reqs = [r for r in reqs if _dist_name(r).lower() != "scipy"]
        scipy_callers = []

    req_audit = _audit_manifest_requirements(reqs)
    dc = _doc_claims_checks()
    suppressions, missing_ann, tpc_imports = _count_suppressions_and_missing_annotations(dc["pkg_trees"])
    scipy_untyped_errs = _run_mypy_on_scipy_callers(scipy_callers) if scipy_callers else 0

    d_proc = time.process_time() - t_proc0
    d_thr = time.thread_time() - t_thr0
    tf = (d_proc / d_thr) if d_thr > 0 else 1.0
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = 0.0
    swapins = int(resource.getrusage(resource.RUSAGE_SELF).ru_majflt)

    for line in req_audit["details"]:
        print(f"requirement: {line}")
    print(f"missing_py_typed={req_audit['missing_py_typed']}")
    print(f"missing_types_pkg={req_audit['missing_types_pkg']}")
    print(f"RESULT manifest_reqs_total={req_audit['total']} count")
    print(f"RESULT manifest_reqs_missing_py_typed={len(req_audit['missing_py_typed'])} count")
    print(f"RESULT manifest_reqs_missing_types_pkg={len(req_audit['missing_types_pkg'])} count")
    print(f"RESULT manifest_reqs_missing_any_stub_installed={len(req_audit['missing_any_stub_installed'])} count")
    if scipy_untyped_errs is None:
        print("RESULT scipy_import_untyped_errors=skipped n/a")
    else:
        print(f"RESULT scipy_import_untyped_errors={scipy_untyped_errs} count")
    print(f"RESULT doc_claims_untyped_req_checks={dc['untyped_req_checks']} count")
    print(f"RESULT pkg_py_typed_files={dc['pkg_py_typed']} count")
    print(f"RESULT bare_entry_annotations={len(dc['bare_entry'])} count")
    print(f"RESULT untyped_entry_params={len(dc['untyped_entry'])} count")
    print(f"RESULT untyped_coordinators={len(dc['untyped_coords'])} count")
    print(f"RESULT inline_suppressions={suppressions} count")
    print(f"RESULT missing_func_annotations={missing_ann} count")
    print(f"RESULT threadpoolctl_in_manifest={int(any('threadpoolctl' in r.lower() for r in reqs))} count")
    print(f"RESULT threadpoolctl_pkg_imports={tpc_imports} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    sys.exit(main())
