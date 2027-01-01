#!/usr/bin/env python3
"""D3-s2 M5 resource-use and closure over-approximation harness.

Metric: (a) recorded vs static-import reach ratio over D3-s2's 18 files in
`tests/closures.json`; (b) recorded stub vs real seconds disclosure gap; and
(c) check/assert call counts versus solver-entry call references per script.

Command:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2-twin/m5_resource_audit.py
Perturbation:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2-twin/m5_resource_audit.py --perturb drop-one-closure

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894):
  s2_closure_entries>0, s2_import_only_edges<s2_closure_entries (exact counts;
  machine-independent static audit).
"""
from __future__ import annotations

import os

for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_v, "1")

import argparse
import ast
import json
import resource
import sys
import time
from pathlib import Path

ROOT = Path.cwd()
PKG = "custom_components/heatpump_optimizer"
S2_NAMES = (
    "sensor",
    "binary_sensor",
    "climate",
    "switch",
    "button",
    "entity",
    "store",
    "ledger",
    "snapshots",
    "payload",
    "inputs",
    "topology",
    "entry_config",
    "diagnostics",
    "accuracy",
    "services",
    "const",
    "__init__",
)
S2_FILES = {f"{PKG}/{n}.py" for n in S2_NAMES}


def _swapins() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_majflt


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def _pkg_imports(path: Path, pkg_dir: Path) -> set[str]:
    tree = ast.parse(path.read_text(errors="replace"))
    out: set[str] = set()
    for n in ast.walk(tree):
        names: list[str] = []
        if isinstance(n, ast.ImportFrom):
            if n.level == 1 and n.module:
                names = [n.module.split(".")[0]]
            elif n.level == 1:
                names = [a.name for a in n.names]
            elif n.level == 0 and n.module and "heatpump_optimizer" in n.module:
                tail = n.module.split("heatpump_optimizer", 1)[1].lstrip(".")
                names = [tail.split(".")[0]] if tail else [a.name for a in n.names]
        elif isinstance(n, ast.Import):
            for a in n.names:
                if "heatpump_optimizer." in a.name:
                    names.append(a.name.split("heatpump_optimizer.", 1)[1].split(".")[0])
        for nm in names:
            if (pkg_dir / f"{nm}.py").is_file():
                out.add(nm)
    return out


def _static_reach_from_test(test_path: Path, pkg_graph: dict[str, set[str]]) -> set[str]:
    tree = ast.parse(test_path.read_text(errors="replace"))
    seeds: set[str] = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.module and "heatpump_optimizer" in n.module:
            tail = n.module.split("heatpump_optimizer", 1)[1].lstrip(".")
            if tail:
                seeds.add(tail.split(".")[0])
            else:
                seeds.update(a.name for a in n.names)
        elif isinstance(n, ast.Import):
            for a in n.names:
                if "heatpump_optimizer." in a.name:
                    seeds.add(a.name.split("heatpump_optimizer.", 1)[1].split(".")[0])
    seen: set[str] = set()
    todo = [s for s in seeds if s in pkg_graph]
    while todo:
        cur = todo.pop()
        if cur not in seen:
            seen.add(cur)
            todo.extend(pkg_graph[cur] - seen)
    return {f"{PKG}/{m}.py" for m in seen}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--perturb", choices=("none", "drop-one-closure"), default="none")
    ap.add_argument("--json-out", default="")
    args = ap.parse_args()

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    pkg_dir = ROOT / PKG
    pkg_graph = {p.stem: _pkg_imports(p, pkg_dir) for p in sorted(pkg_dir.glob("*.py"))}
    closures = json.loads((ROOT / "tests/closures.json").read_text())["closures"]
    if args.perturb == "drop-one-closure":
        closures = dict(closures)
        for s in sorted(closures):
            if any(f in S2_FILES for f in closures[s]):
                closures[s] = [f for f in closures[s] if f not in S2_FILES]
                break

    rec_dir = ROOT / "tests/closures_recorded/tests"
    recs = {
        f"tests/{p.stem}": json.loads(p.read_text())
        for p in sorted(rec_dir.glob("*.json"))
    }

    rows: list[dict] = []
    tot_closure_edges = 0
    tot_static_edges = 0
    tot_extra_edges = 0
    no_static_import_but_closed: list[str] = []
    zero_check_scripts: list[str] = []
    rc_nonzero_recorded: list[str] = []
    stub_recorded: list[str] = []

    for script in sorted(closures):
        cl_s2 = sorted(f for f in closures[script] if f in S2_FILES)
        if not cl_s2:
            continue
        p = ROOT / script
        rec = recs.get(script, {})
        sec = float(rec.get("seconds", -1.0))
        rc = rec.get("rc")
        if rc not in (0, None):
            rc_nonzero_recorded.append(f"{script}(rc={rc})")
        if script in ("tests/env_drift.py", "tests/golden.py"):
            stub_recorded.append(f"{script}({sec:.1f}s)")

        if p.is_file() and p.suffix == ".py":
            st_s2 = sorted(_static_reach_from_test(p, pkg_graph) & S2_FILES)
            tree = ast.parse(p.read_text(errors="replace"))
            checks = 0
            asserts = 0
            opts = 0
            for n in ast.walk(tree):
                if isinstance(n, ast.Assert):
                    asserts += 1
                elif isinstance(n, ast.Call):
                    fn = n.func.attr if isinstance(n.func, ast.Attribute) else n.func.id if isinstance(n.func, ast.Name) else ""
                    if fn in ("check", "run_ok", "ok", "equal", "eq"):
                        checks += 1
                    if fn in ("optimize", "optimize_async", "build_case", "run_fixture", "capture", "reference_solve"):
                        opts += 1
            if checks + asserts == 0 and script not in ("tests/env_drift.py", "tests/golden.py"):
                zero_check_scripts.append(script)
        else:
            st_s2 = []
            checks = asserts = opts = -1

        extra = sorted(set(cl_s2) - set(st_s2))
        tot_closure_edges += len(cl_s2)
        tot_static_edges += len(st_s2)
        tot_extra_edges += len(extra)
        if not st_s2:
            no_static_import_but_closed.append(script)
        rows.append(
            {
                "script": script,
                "recorded_s": sec,
                "recorded_rc": rc,
                "closure_s2_count": len(cl_s2),
                "static_import_s2_count": len(st_s2),
                "extra_over_static_import": len(extra),
                "checks": checks,
                "asserts": asserts,
                "opt_refs": opts,
            }
        )

    # Specifically inspect tests/closures.json serial sum for the 18 files (excl stress, edge, backtest, golden, arch_score*, node).
    fast_excl = {
        "tests/stress.py",
        "tests/edge.py",
        "tests/backtest.py",
        "tests/golden.py",
        "tests/arch_score.py",
        "tests/arch_score_head.py",
        "tests/card.mjs",
        "tests/card_drift.mjs",
    }
    max_file_rec_s = 0.0
    for f in sorted(S2_FILES):
        s_sum = sum(float(recs.get(sc, {}).get("seconds", 0.0)) for sc in closures if f in closures[sc] and sc not in fast_excl)
        if s_sum > max_file_rec_s:
            max_file_rec_s = s_sum

    if args.json_out:
        Path(args.json_out).write_text(json.dumps(rows, indent=2) + "\n")

    t_proc = time.process_time() - t_proc0
    t_thr = max(time.thread_time() - t_thr0, 1e-9)

    print(f"RESULT perturb={args.perturb} mode")
    print(f"RESULT s2_scripts_reaching={len(rows)} scripts")
    print(f"RESULT s2_closure_edges={tot_closure_edges} edges")
    print(f"RESULT s2_static_import_edges={tot_static_edges} edges")
    print(f"RESULT s2_closure_minus_static={tot_extra_edges} edges")
    print(f"RESULT s2_no_static_import_scripts={len(no_static_import_but_closed)} scripts")
    print(f"RESULT s2_recorded_rc_nonzero={len(rc_nonzero_recorded)} scripts")
    print(f"RESULT s2_stub_timed_guards={len(stub_recorded)} scripts")
    print(f"RESULT s2_zero_check_proxy_scripts={len(zero_check_scripts)} scripts")
    print(f"RESULT s2_max_file_fast_closure_rec_s={max_file_rec_s:.1f} s")
    print(f"NOTE no_static_import={no_static_import_but_closed}")
    print(f"NOTE rc_nonzero={rc_nonzero_recorded}")
    print(f"NOTE stub_timed={stub_recorded}")
    print(f"NOTE zero_check_proxy={zero_check_scripts}")
    print(f"RESULT thread_factor={t_proc / t_thr:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
