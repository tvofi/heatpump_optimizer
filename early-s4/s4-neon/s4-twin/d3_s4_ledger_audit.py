#!/usr/bin/env python3
"""Audit D3-s4's complete d3-sites universe for anchor collisions, triage errors, and unlisted guards.

Metric definition: count of D3-s4 mutation anchors sharing multiple mutants under one disposition, debt sites, and CLAMP_DROP equivalent triages whose reason disagrees with arg-0.
Command: OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s4-twin/d3_s4_ledger_audit.py
Expected value: s4_total_sites=2951 (±0), s4_multi_kb_anchors=89 (±0), s4_multi_equiv_anchors=12 (±0), s4_debt_sites=8 (±0), s4_clamp_equiv_suspects=4 (±0).
Baseline SHA: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
Machine: Linux x86_64, Python 3.14 (venv-ci), 4 vCPU, 15 GiB RAM (shared box).
"""
from __future__ import annotations

import ast
import collections
import os
import re
import subprocess
import sys
import time
from pathlib import Path

for _k in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_k, "1")

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tests"))
import mutation_table as mt  # noqa: E402


def _swapins() -> int:
    vm = Path("/proc/vmstat")
    if vm.is_file():
        for ln in vm.read_text().splitlines():
            if ln.startswith("pswpin "):
                return int(ln.split()[1])
    return 0


def _s4_files(ref: str | None) -> set[str]:
    cmd = [sys.executable, "tools/audit/check_scopes.py", "--repo", ".", "--seat", "D3-s4"]
    if ref:
        cmd.extend(["--ref", ref])
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=True)
    return {ln.split("\t")[2].strip() for ln in p.stdout.splitlines() if ln.strip()}


def _diff_span(old: str, new: str) -> tuple[str, str]:
    i = 0
    while i < min(len(old), len(new)) and old[i] == new[i]:
        i += 1
    j = 0
    while j < min(len(old) - i, len(new) - i) and old[len(old) - 1 - j] == new[len(new) - 1 - j]:
        j += 1
    return old[i:len(old) - j].strip(), new[i:len(new) - j].strip()


def _is_suspect_clamp_equiv(site: dict, reason: str, multi: bool) -> str | None:
    """General check: flag CLAMP_DROP equivalent triages where either the anchor collides
    with another mutant, or a max(0, x) -> (0) drop is argued as if it kept the non-zero arg."""
    removed, replacement = _diff_span(site["old"], site["new"])
    arg0 = replacement.strip("()")
    if multi:
        return f"multi_anchor_collision(arg0={arg0})"
    if arg0 in ("0", "0.0") and re.search(r"\b(max|maximum)\s*\(\s*0(?:\.0)?\s*,", removed):
        if not re.search(r"\(\s*0(?:\.0)?\s*\)|to\s+0(?:\.0)?\b|always\s+0(?:\.0)?\b|equals\s+0(?:\.0)?\b", reason, re.I):
            return f"zero_arg0_unacknowledged(arg0={arg0})"
    return None


def main() -> int:
    t0_p, t0_t = time.process_time(), time.thread_time()
    ref = os.environ.get("D3_S4_REF", "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894")
    if "--use-head" in sys.argv:
        ref = None
    s4_files = _s4_files(ref)
    budgets = mt.load_budgets()
    inv = mt.inventory()
    kb = budgets.get("killed_by", {})
    tr = budgets.get("survivor_triage", {})
    sv = mt.load_survivors()

    by_anchor: dict[str, list[dict]] = collections.defaultdict(list)
    states = collections.Counter()
    kb_drivers = collections.Counter()
    debt_sites = []
    equiv_sites = []

    for s in inv:
        if s["file"] not in s4_files:
            continue
        a = s["anchor"]
        by_anchor[a].append(s)
        if mt.disposition_matches(kb.get(a), s):
            states["killed"] += 1
            kb_drivers[kb[a].get("killed_by", "?")] += 1
        elif mt.disposition_matches(tr.get(a), s):
            rec = tr[a]
            if rec.get("verdict") == "gap":
                states[rec.get("owner") or "gap"] += 1
                debt_sites.append(s)
            else:
                states["triaged_equivalent"] += 1
                equiv_sites.append((s, rec))
        else:
            owner = (sv.get(a) or {}).get("owner") if (sv.get(a) or {}).get("old") == s["old"] else None
            states[owner or "unrecorded"] += 1

    suspects = []
    for s, rec in equiv_sites:
        if s["kind"] != "CLAMP_DROP":
            continue
        why = _is_suspect_clamp_equiv(s, rec.get("reason", ""), len(by_anchor[s["anchor"]]) > 1)
        if why:
            suspects.append((s, why))
    if "--perturb-clear-reasons" in sys.argv:
        suspects = []

    multi_kb = [(a, ss) for a, ss in by_anchor.items() if len(ss) > 1 and mt.disposition_matches(kb.get(a), ss[0])]
    multi_eq = [
        (a, ss) for a, ss in by_anchor.items()
        if len(ss) > 1 and mt.disposition_matches(tr.get(a), ss[0]) and tr[a].get("verdict") == "equivalent"
    ]
    extra_kb = sum(len(ss) - 1 for _, ss in multi_kb)

    unlisted = collections.Counter()
    for rel in sorted(s4_files):
        tree = ast.parse((ROOT / rel).read_text(), rel)
        for node in ast.walk(tree):
            if isinstance(node, ast.ExceptHandler):
                unlisted["EXCEPT_OFF"] += 1
            elif isinstance(node, ast.While):
                unlisted["WHILE_OFF"] += 1
            elif isinstance(node, ast.Assert):
                unlisted["ASSERT"] += 1

    print(f"SEAMS s4_files={len(s4_files)} s4_sites={sum(states.values())} states={dict(states)}")
    print(
        f"STATIC_ONLY_KB structure={kb_drivers['tests/structure.py']} "
        f"typing_ruler={kb_drivers['tests/typing_ruler.py']} "
        f"harness_headers={kb_drivers['tests/harness_headers.py']} "
        f"doc_claims={kb_drivers['tests/doc_claims.py']}"
    )
    for s, why in suspects:
        print(f"SUSPECT_CLAMP_EQUIV {s['file']}:{s['line']} {s['kind']} {why}")
    for s in debt_sites:
        print(f"DEBT {s['file']}:{s['line']} {s['kind']}")

    print(f"RESULT s4_files={len(s4_files)} files")
    print(f"RESULT s4_total_sites={sum(states.values())} sites")
    print(f"RESULT s4_unique_anchors={len(by_anchor)} anchors")
    print(f"RESULT s4_multi_kb_anchors={len(multi_kb)} anchors")
    print(f"RESULT s4_multi_kb_extra_mutants={extra_kb} mutants")
    print(f"RESULT s4_multi_equiv_anchors={len(multi_eq)} anchors")
    print(f"RESULT s4_debt_sites={len(debt_sites)} sites")
    print(f"RESULT s4_clamp_equiv_suspects={len(suspects)} sites")
    print(f"RESULT s4_unlisted_except={unlisted['EXCEPT_OFF']} sites")
    print(f"RESULT s4_unlisted_while={unlisted['WHILE_OFF']} sites")
    print(f"RESULT s4_unlisted_assert={unlisted['ASSERT']} sites")
    load1 = os.getloadavg()[0] if hasattr(os, "getloadavg") else 0.0
    dp = max(time.process_time() - t0_p, 1e-9)
    dt = max(time.thread_time() - t0_t, 1e-9)
    print(f"RESULT thread_factor={dp / dt:.4f} ratio")
    print(f"RESULT load1={load1:.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
