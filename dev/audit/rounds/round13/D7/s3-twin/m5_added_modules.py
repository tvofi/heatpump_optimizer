#!/usr/bin/env python3
# Metric: count of added modules (v11.0.0 8178ae9f36..9b111749abb52c7e075c7b6c1f5afe1ebb2d0894) lacking a direct test import, a living-doc prose paragraph, or a single owning importer/seam.
# Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3-twin/m5_added_modules.py
# Perturb: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s3-twin/m5_added_modules.py --perturb
# Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894): added_modules=31, no_direct_test_import=1 (schema_lib.py), no_living_doc_prose=29, no_prod_importer=0, multi_importer_shared=11.
# Tolerance: exact (counts, immune to box load).
# Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
# Machine: Linux x86_64
"""D7.M5 added-module audit: pinning test, living-doc paragraph, and ownership."""
from __future__ import annotations

import os

for _pin in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_pin, "1")

import argparse
import ast
import importlib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

PREV_SHA = "8178ae9f36"
BASE_SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"

# Exact output of:
#   git diff --name-status --diff-filter=A 8178ae9f36 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894 -- 'custom_components/*.py'
# Used only when the working tree has no .git directory (e.g. finder export).
PINNED_ADDED_MODULES = (
    "custom_components/heatpump_optimizer/cycle_draw.py",
    "custom_components/heatpump_optimizer/emitter_learning.py",
    "custom_components/heatpump_optimizer/emitters.py",
    "custom_components/heatpump_optimizer/entry_tasks.py",
    "custom_components/heatpump_optimizer/fd_gradient.py",
    "custom_components/heatpump_optimizer/fuse_advisor.py",
    "custom_components/heatpump_optimizer/issued_forecasts.py",
    "custom_components/heatpump_optimizer/legionella_notices.py",
    "custom_components/heatpump_optimizer/lockstep.py",
    "custom_components/heatpump_optimizer/plan_breach.py",
    "custom_components/heatpump_optimizer/plan_rows.py",
    "custom_components/heatpump_optimizer/published_plan.py",
    "custom_components/heatpump_optimizer/pump_slots.py",
    "custom_components/heatpump_optimizer/running_cycle.py",
    "custom_components/heatpump_optimizer/schema_lib.py",
    "custom_components/heatpump_optimizer/setup_check.py",
    "custom_components/heatpump_optimizer/setup_history.py",
    "custom_components/heatpump_optimizer/setup_page.py",
    "custom_components/heatpump_optimizer/solve_pipeline.py",
    "custom_components/heatpump_optimizer/solve_record.py",
    "custom_components/heatpump_optimizer/store_schema.py",
    "custom_components/heatpump_optimizer/tank_memory.py",
    "custom_components/heatpump_optimizer/thermal_learning.py",
    "custom_components/heatpump_optimizer/work.py",
    "custom_components/heatpump_optimizer/worker_pipe.py",
    "custom_components/heatpump_optimizer/zone_answers.py",
    "custom_components/heatpump_optimizer/zone_flow.py",
    "custom_components/heatpump_optimizer/zone_groups.py",
    "custom_components/heatpump_optimizer/zone_learning.py",
    "custom_components/heatpump_optimizer/zone_physics.py",
    "custom_components/heatpump_optimizer/zone_solver.py",
)

def _load_metrics() -> tuple[float, float, int]:
    try:
        load1 = os.getloadavg()[0]
    except OSError:
        load1 = -1.0
    swapins = 0
    try:
        for line in Path("/proc/vmstat").read_text().splitlines():
            if line.startswith("pswpin "):
                swapins = int(line.split()[1])
                break
    except OSError:
        swapins = -1
    return load1, swapins, 0


def _added_modules(root: Path) -> list[str]:
    if (root / ".git").exists():
        out = subprocess.check_output(
            [
                "git",
                "-C",
                str(root),
                "diff",
                "--name-status",
                "--diff-filter=A",
                PREV_SHA,
                BASE_SHA,
                "--",
                "custom_components/*.py",
            ],
            text=True,
        )
        return [line.split("\t", 1)[1].strip() for line in out.splitlines() if line.strip()]
    return [m for m in PINNED_ADDED_MODULES if (root / m).is_file()]


def _collect_prod_importers(pkg: Path, targets: set[str]) -> dict[str, set[str]]:
    importers: dict[str, set[str]] = {t: set() for t in targets}
    for fp in sorted(pkg.glob("*.py")):
        tree = ast.parse(fp.read_text(encoding="utf-8"), str(fp))
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.level >= 1:
                if node.module in importers:
                    importers[node.module].add(fp.stem)
                elif node.module is None:
                    for alias in node.names:
                        if alias.name in importers:
                            importers[alias.name].add(fp.stem)
    return importers


def _collect_test_imports(tests_dir: Path) -> tuple[set[str], dict[str, set[str]]]:
    imp_mods: set[str] = set()
    token_files: dict[str, set[str]] = {}
    for tf in sorted(p for g in ("*.py", "*.mjs", "*.sh") for p in tests_dir.glob(g)):
        txt = tf.read_text(encoding="utf-8", errors="replace")
        for tok in set(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", txt)):
            token_files.setdefault(tok, set()).add(tf.name)
        if tf.suffix != ".py":
            continue
        try:
            tree = ast.parse(txt, tf.name)
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.ImportFrom) and node.module:
                if "heatpump_optimizer" in node.module:
                    parts = node.module.split(".")
                    if len(parts) >= 2 and parts[-1] != "heatpump_optimizer":
                        imp_mods.add(parts[-1])
                    for alias in node.names:
                        imp_mods.add(alias.name)
                elif node.module in ("schema_lib",):
                    imp_mods.add(node.module)
            elif isinstance(node, ast.Import):
                for alias in node.names:
                    imp_mods.add(alias.name.split(".")[-1])
    return imp_mods, token_files


def _living_doc_paragraphs(root: Path) -> list[tuple[str, str]]:
    docs = [root / "README.md"] + sorted((root / "docs").glob("*.md"))
    paras: list[tuple[str, str]] = []
    for dp in docs:
        if not dp.is_file():
            continue
        rel = dp.relative_to(root).as_posix()
        txt = dp.read_text(encoding="utf-8", errors="replace")
        if rel == "docs/architecture.md":
            # Exclude the 1-line module-map tree and the comma-separated HA-boundary import list.
            txt = re.sub(r"## The module map.*?```text.*?```", "", txt, flags=re.S)
            txt = re.sub(r"## The Home Assistant boundary.*?\n\n.*?\n\n", "", txt, flags=re.S)
        for para in re.split(r"\n\s*\n", txt):
            paras.append((rel, para))
    return paras


def _measure(root: Path, perturb: bool) -> dict[str, int]:
    pkg = root / "custom_components" / "heatpump_optimizer"
    added = _added_modules(root)
    mod_names = {Path(p).stem for p in added}

    # Runtime hook on the newly added v12.0.0..baseline module schema_lib.vol
    schema_lib = importlib.import_module("custom_components.heatpump_optimizer.schema_lib")
    _ = getattr(schema_lib, "vol")

    importers = _collect_prod_importers(pkg, mod_names)
    test_imports, token_files = _collect_test_imports(root / "tests")
    doc_paras = _living_doc_paragraphs(root)

    if perturb:
        # In-memory perturbation: simulate adding a backticked prose paragraph and
        # a direct test import for schema_lib (moves both counts down by 1).
        doc_paras.append(("docs/architecture.md", "The `schema_lib` module re-exports voluptuous."))
        test_imports.add("schema_lib")

    closures = json.loads((root / "tests" / "closures.json").read_text(encoding="utf-8"))["closures"]
    arch_txt = (root / "docs" / "architecture.md").read_text(encoding="utf-8", errors="replace")
    map_m = re.search(r"## The module map.*?```text(.*?)```", arch_txt, flags=re.S)
    map_text = map_m.group(1) if map_m else ""

    no_direct_test_import = 0
    no_test_token = 0
    no_living_doc_prose = 0
    no_arch_map_entry = 0
    no_prod_importer = 0
    multi_importer = 0
    no_closure = 0

    for rel in added:
        mod = Path(rel).stem
        has_direct_imp = mod in test_imports
        has_tok = bool(token_files.get(mod))
        pat = re.compile(rf"`{re.escape(mod)}(?:\.py)?`")
        has_prose = any(pat.search(p) for _, p in doc_paras)
        has_map = bool(re.search(rf"\b{re.escape(mod)}\.py\b", map_text))
        imps = importers[mod]
        has_closure = any(rel in files for files in closures.values())
        if not has_direct_imp:
            no_direct_test_import += 1
            print(f"GAP no_direct_test_import: {rel}")
        if not has_tok:
            no_test_token += 1
            print(f"GAP no_test_token: {rel}")
        if not has_prose:
            no_living_doc_prose += 1
            print(f"GAP no_living_doc_prose: {rel}")
        if not has_map:
            no_arch_map_entry += 1
            print(f"GAP no_arch_map_entry: {rel}")
        if not imps:
            no_prod_importer += 1
            print(f"GAP no_prod_importer: {rel}")
        elif len(imps) > 1:
            multi_importer += 1
        if not has_closure:
            no_closure += 1
            print(f"GAP no_closure: {rel}")

    return {
        "added_modules": len(added),
        "no_direct_test_import": no_direct_test_import,
        "no_test_token": no_test_token,
        "no_living_doc_prose": no_living_doc_prose,
        "no_arch_map_entry": no_arch_map_entry,
        "no_prod_importer": no_prod_importer,
        "multi_importer_modules": multi_importer,
        "no_closure": no_closure,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--list", action="store_true", help="Print the added-modules universe one path per line.")
    parser.add_argument("--perturb", action="store_true", help="Run the in-memory perturbation probe.")
    args = parser.parse_args()

    root = Path.cwd()
    if args.list:
        for rel in _added_modules(root):
            print(rel)
        return 0

    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))

    counts = _measure(root, perturb=args.perturb)
    dt_proc = time.process_time() - t_proc0
    dt_thr = time.thread_time() - t_thr0
    tf = dt_proc / dt_thr if dt_thr > 0 else 1.0
    load1, swapins, _ = _load_metrics()

    mode = "perturbed" if args.perturb else "baseline"
    print(f"# mode={mode}")
    for k, v in counts.items():
        print(f"RESULT {k}={v} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
