#!/usr/bin/env python3
"""D3-s2 M1 complete mutation-site census, LISTED-only stock, and ledger checks.

Metric: counts of mutation sites across D3-s2's 18 production files from
`tools/audit/enumerate.py d3-sites`, `LISTED`-only operators (`EXCEPT_OFF`,
`WHILE_OFF`), `stale_pins`, and `entities.py` same-line row overlaps.

Command:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2-twin/m1_census.py
Perturbation:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2-twin/m1_census.py --perturb drop-one-debt
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2-twin/m1_census.py --perturb add-guard

Expected (baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, Linux x86_64):
  d3_s2_universe=1383 exact, killed=1335, triaged_equiv=35, debt_d3_s2=13,
  unrecorded=0, except_off=40, while_off=1, stale_pins=0,
  entities_overlap_rows=40 (exact counts; machine-independent).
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
import collections
import json
import re
import resource
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "tests"))
import mutation_table as mt  # noqa: E402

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
S2_FILES = {f"custom_components/heatpump_optimizer/{n}.py" for n in S2_NAMES}


def _swapins() -> int:
    return resource.getrusage(resource.RUSAGE_SELF).ru_majflt


def _load1() -> float:
    try:
        return os.getloadavg()[0]
    except OSError:
        return -1.0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--perturb",
        choices=("none", "drop-one-debt", "add-guard"),
        default="none",
    )
    args = ap.parse_args()

    t_wall0 = time.monotonic()
    t_proc0 = time.process_time()
    t_thr0 = time.thread_time()

    # Run the declared D3 enumerator directly against the checkout.
    proc = subprocess.run(
        [sys.executable, "tools/audit/enumerate.py", "d3-sites"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        env={**os.environ, "PYTHONPATH": "tests/hastub"},
        check=True,
    )
    all_lines = proc.stdout.splitlines()
    s2_lines = [ln for ln in all_lines if ln.split(":", 1)[0] in S2_FILES]
    states = collections.Counter(
        re.sub(r" #\d+$", "", ln).rsplit(" ", 1)[1] for ln in s2_lines
    )

    budgets = mt.load_budgets()
    closures = mt.load_closures()
    inv = [s for s in mt.inventory() if s["file"] in S2_FILES]
    kb = budgets.get("killed_by", {})
    tr = budgets.get("survivor_triage", {})

    if args.perturb == "drop-one-debt":
        # In-memory perturbation: drop one debt:D3-s2 triage mark.
        tr = dict(tr)
        for s in inv:
            e = tr.get(s["anchor"])
            if mt.disposition_matches(e, s) and e.get("owner") == "debt:D3-s2":
                tr.pop(s["anchor"], None)
                break
        budgets = {**budgets, "survivor_triage": tr}

    added_guard = 0
    if args.perturb == "add-guard":
        # In-memory perturbation via temp file: add one unpinned guard.
        tmp = Path(tempfile.mkdtemp(prefix="hpo-m1-census-"))
        target = ROOT / "custom_components/heatpump_optimizer/payload.py"
        mut_src = target.read_text() + "\nif True:\n    pass\n"
        mut_file = tmp / "payload.py"
        mut_file.write_text(mut_src)
        extra = [
            m
            for m in mt.candidates(mut_file, mt.RATCHETED, mut_src)
            if m["old"].strip() == "if True:"
        ]
        added_guard = len(extra)

    debt_count = 0
    equiv_count = 0
    killed_count = 0
    unrec_count = 0
    driver_counts: collections.Counter[str] = collections.Counter()
    entities_overlap = 0
    src_cache = {f: (ROOT / f).read_text() for f in S2_FILES}

    for s in inv:
        a = s["anchor"]
        if mt.disposition_matches(kb.get(a), s):
            killed_count += 1
            drv = str(kb[a].get("killed_by", "?"))
            driver_counts[drv] += 1
            if drv == "tests/entities.py":
                src = src_cache[s["file"]]
                lines = src.splitlines()
                lines[s["line"] - 1] = s["new"]
                after = "\n".join(lines) + ("\n" if src.endswith("\n") else "")
                own = mt.ledger_relpath("killed_by", a)
                other = [
                    r
                    for r in mt.invalidated_rows(budgets, s["file"], src, after)
                    if r != own
                ]
                if other:
                    entities_overlap += 1
        elif mt.disposition_matches(tr.get(a), s):
            if tr[a].get("verdict") == "gap" and str(
                tr[a].get("owner", "")
            ).startswith("debt:D3-"):
                debt_count += 1
            else:
                equiv_count += 1
        else:
            unrec_count += 1

    # LISTED-only operators not in RATCHETED (invisible to d3-sites).
    except_off = 0
    while_off = 0
    for f in sorted(S2_FILES):
        for m in mt.candidates(ROOT / f, frozenset(("EXCEPT_OFF", "WHILE_OFF"))):
            if m["kind"] == "EXCEPT_OFF":
                except_off += 1
            elif m["kind"] == "WHILE_OFF":
                while_off += 1

    s2_pins = {
        a: e
        for a, e in kb.items()
        if a.split(":", 1)[0] in S2_FILES
    }
    stale = mt.stale_pins(s2_pins, closures)

    t_proc = time.process_time() - t_proc0
    t_thr = max(time.thread_time() - t_thr0, 1e-9)
    t_wall = time.monotonic() - t_wall0

    print(f"RESULT perturb={args.perturb} mode")
    print(f"RESULT d3_all_universe={len(all_lines)} lines")
    print(f"RESULT d3_s2_universe={len(s2_lines) + added_guard} lines")
    print(f"RESULT d3_s2_enum_killed={states['killed']} lines")
    print(f"RESULT d3_s2_enum_triaged={states['triaged']} lines")
    print(f"RESULT d3_s2_enum_debt={states['debt:D3-s2']} lines")
    print(f"RESULT d3_s2_killed={killed_count} sites")
    print(f"RESULT d3_s2_triaged_equiv={equiv_count} sites")
    print(f"RESULT d3_s2_debt={debt_count} sites")
    print(f"RESULT d3_s2_unrecorded={unrec_count} sites")
    print(f"RESULT d3_s2_listed_except_off={except_off} sites")
    print(f"RESULT d3_s2_listed_while_off={while_off} sites")
    print(f"RESULT d3_s2_stale_pins={len(stale)} pins")
    print(f"RESULT d3_s2_entities_overlap_rows={entities_overlap} sites")
    print(f"RESULT d3_s2_typing_ruler_kills={driver_counts['tests/typing_ruler.py']} sites")
    print(f"RESULT d3_s2_structure_kills={driver_counts['tests/structure.py']} sites")
    print(f"RESULT d3_s2_doc_claims_kills={driver_counts['tests/doc_claims.py']} sites")
    print(f"RESULT wall_s={t_wall:.3f} s")
    print(f"RESULT thread_factor={t_proc / t_thr:.4f} ratio")
    print(f"RESULT load1={_load1():.2f} load")
    print(f"RESULT swapins={_swapins()} count")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
