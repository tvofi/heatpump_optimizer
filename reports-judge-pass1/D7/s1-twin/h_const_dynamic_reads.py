#!/usr/bin/env python3
"""Harness for D7-s1-74: const_names_read misses vars(const) and getattr(const, ...).

Metric definition: count of modules reading > 50 distinct public names from const.py
(const_modules_over_50), comparing baseline tests/structure.py:const_names_read against
expanding vars(const) passed to replay_doc.conf_keys (all CONF_* names in const.py).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s1-twin/h_const_dynamic_reads.py
Expected at baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894:
  baseline_debugger_const_names=7, expanded_debugger_const_names=321 (6 non-CONF + 315 CONF_*),
  baseline_const_modules_over_50=4, expanded_const_modules_over_50=5.
  Tolerance: 0 (exact counts).
Machine: linux cloud container, Python 3.14.
"""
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

import ast
import resource
import sys
import time

sys.path.insert(0, "tests")
import structure as st  # noqa: E402


def _const_pub_and_conf(const_tree: ast.Module) -> tuple[set[str], set[str]]:
    pub = {n for n in st.top_level_names(const_tree) if not n.startswith("_")}
    confs = {n for n in pub if n.startswith("CONF_")}
    return pub, confs


def _has_vars_const(tree: ast.Module) -> bool:
    for n in ast.walk(tree):
        if (
            isinstance(n, ast.Call)
            and isinstance(n.func, ast.Name)
            and n.func.id == "vars"
            and len(n.args) == 1
            and isinstance(n.args[0], ast.Name)
            and n.args[0].id == "const"
        ):
            return True
    return False


def main() -> int:
    t0 = time.thread_time()
    p0 = time.process_time()

    trees = [
        (p, ast.parse(p.read_text(encoding="utf-8"), str(p)))
        for p in sorted(st.PACKAGE_DIR.rglob("*.py"))
    ]
    const_tree = next(t for p, t in trees if p.name == "const.py")
    const_pub, conf_names = _const_pub_and_conf(const_tree)

    base_counts: dict[str, int] = {}
    exp_counts: dict[str, int] = {}
    vars_mods: list[str] = []
    getattr_mods: list[str] = []

    for p, t in trees:
        if p.name == "const.py":
            continue
        names = st.const_names_read(t, const_pub)
        base_counts[p.name] = len(names)
        exp = set(names)
        if _has_vars_const(t):
            vars_mods.append(p.name)
            exp |= conf_names
        if any(
            isinstance(n, ast.Call)
            and isinstance(n.func, ast.Name)
            and n.func.id == "getattr"
            and n.args
            and isinstance(n.args[0], ast.Name)
            and n.args[0].id == "const"
            for n in ast.walk(t)
        ):
            getattr_mods.append(p.name)
        exp_counts[p.name] = len(exp)

    base_over = sorted(m for m, c in base_counts.items() if c > st.CONST_FANOUT_LIMIT)
    exp_over = sorted(m for m, c in exp_counts.items() if c > st.CONST_FANOUT_LIMIT)

    print(f"const.py public={len(const_pub)} CONF_*={len(conf_names)}")
    print(f"vars(const) modules: {vars_mods}")
    print(f"getattr(const, ...) modules: {getattr_mods}")
    print(f"baseline >50 ({len(base_over)}): {[(m, base_counts[m]) for m in base_over]}")
    print(f"expanded >50 ({len(exp_over)}): {[(m, exp_counts[m]) for m in exp_over]}")
    print(f"debugger.py: baseline={base_counts['debugger.py']} expanded={exp_counts['debugger.py']}")
    print(f"entry_config.py: baseline={base_counts['entry_config.py']} expanded={exp_counts['entry_config.py']}")

    p1 = time.process_time()
    t1 = time.thread_time()
    tf = (p1 - p0) / max(t1 - t0, 1e-9)
    load1 = os.getloadavg()[0]
    swapins = resource.getrusage(resource.RUSAGE_SELF).ru_majflt

    print(f"RESULT conf_symbols_in_const={len(conf_names)} count")
    print(f"RESULT baseline_debugger_const_names={base_counts['debugger.py']} count")
    print(f"RESULT expanded_debugger_const_names={exp_counts['debugger.py']} count")
    print(f"RESULT baseline_const_modules_over_50={len(base_over)} count")
    print(f"RESULT expanded_const_modules_over_50={len(exp_over)} count")
    print(f"RESULT thread_factor={tf:.3f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={swapins} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
