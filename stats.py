#!/usr/bin/env python3
"""Build RESULT.md for the D1 replay pairing from the raw run outputs.

usage: stats.py OUT_DIR VERDICT_LINE HEAD_SHA MAIN_SHA MAIN_TREE D_TREE
"""
import json
import statistics as st
import sys
from pathlib import Path

OUT = Path(sys.argv[1])
VERDICT = sys.argv[2]
HEAD, MAIN = sys.argv[3], sys.argv[4]
MAIN_TREE, D_TREE = sys.argv[5], sys.argv[6]
MARK = "<<<replay-json>>>"
FIXTURES = ["install-away.json", "synthetic-dhw-only.json"]
TREES = [("main", "MAIN"), ("d", "D")]
PAIRS = 5
FIGS = ["cpu_ratio", "loop_cpu_ratio", "ref_ms", "loop_ref_ms"]


def find_key(obj, key):
    """Return the first value of `key` anywhere in a nested dict/list."""
    if isinstance(obj, dict):
        if key in obj:
            return obj[key]
        for v in obj.values():
            hit = find_key(v, key)
            if hit is not None:
                return hit
    elif isinstance(obj, list):
        for v in obj:
            hit = find_key(v, key)
            if hit is not None:
                return hit
    return None


def solver_keys(obj, found):
    if isinstance(obj, dict):
        for k, v in obj.items():
            lk = k.lower()
            if any(s in lk for s in ("solve", "eval", "calls")) and not isinstance(v, (dict, list)):
                found[k] = v
            solver_keys(v, found)
    elif isinstance(obj, list):
        for v in obj:
            solver_keys(v, found)
    return found


rcs = {}
runs_tsv = OUT / "runs.tsv"
if runs_tsv.exists():
    for line in runs_tsv.read_text().splitlines():
        parts = line.split()
        if len(parts) == 4 and parts[3].startswith("rc="):
            rcs[(parts[0], parts[1], int(parts[2]))] = int(parts[3][3:])

records = {}
solver = {}
for tree, _ in TREES:
    for fix in FIXTURES:
        for i in range(1, PAIRS + 1):
            key = (tree, fix, i)
            path = OUT / f"{tree}-{fix[:-5]}-{i}.txt"
            if not path.exists():
                continue
            rec = None
            for line in path.read_text(errors="replace").splitlines():
                if line.startswith(MARK):
                    try:
                        rec = json.loads(line[len(MARK):])
                    except json.JSONDecodeError:
                        rec = None
            if rec is not None:
                records[key] = {f: find_key(rec, f) for f in FIGS}
                solver.update(solver_keys(rec, {}))

complete = {k for k, v in records.items() if all(v[f] is not None for f in FIGS)}
expected = [(t, f, i) for t, _ in TREES for f in FIXTURES for i in range(1, PAIRS + 1)]
missing = [k for k in expected if k not in complete]

def fmt(x):
    return "-" if x is None else (f"{x:.6g}" if isinstance(x, float) else str(x))

if VERDICT == "AUTO":
    if not missing:
        VERDICT = "VERDICT: PASS"
    else:
        VERDICT = f"VERDICT: FAIL {len(missing)} run(s) without all four figures: " + ", ".join(
            f"{t}/{f}/{i}" for t, f, i in missing)

L = []
L.append(VERDICT)
L.append("")
L.append("# ciproxy-d1-replay-pair")
L.append("")
L.append(f"head={HEAD} (batch D1, #4923)  target={MAIN} (main)  main={MAIN}")
L.append(f"tree=MAIN:{MAIN_TREE} D:{D_TREE}")
L.append("")
L.append("Commands planned: warm-up import + one discarded `replay.py --one install-away` per tree (2); "
         "`env PYTHONPATH=tests/hastub python3 tests/replay.py --one tests/replay/<fixture>` "
         f"alternating MAIN, D, five pairs per fixture ({len(expected)} runs).")
L.append("")
L.append("## Per run")
L.append("")
L.append("| tree | fixture | run | rc | cpu_ratio | loop_cpu_ratio | ref_ms | loop_ref_ms |")
L.append("|---|---|---|---|---|---|---|---|")
for tree, label in TREES:
    for fix in FIXTURES:
        for i in range(1, PAIRS + 1):
            key = (tree, fix, i)
            rc = rcs.get(key)
            r = records.get(key, {})
            L.append(f"| {label} | {fix} | {i} | {fmt(rc) if rc is not None else 'NOT RUN'} | "
                     + " | ".join(fmt(r.get(f)) for f in FIGS) + " |")
L.append("")
L.append("Exit 1 is data, not a stop: rc is kept as the replay reported it.")
L.append("")
L.append("## Per tree and fixture: median (range)")
L.append("")
L.append("| tree | fixture | n | cpu_ratio | loop_cpu_ratio | ref_ms | loop_ref_ms |")
L.append("|---|---|---|---|---|---|---|")
for tree, label in TREES:
    for fix in FIXTURES:
        vals = {f: [] for f in FIGS}
        n = 0
        for i in range(1, PAIRS + 1):
            key = (tree, fix, i)
            if key in complete:
                n += 1
                for f in FIGS:
                    vals[f].append(records[key][f])
        cells = []
        for f in FIGS:
            v = vals[f]
            if v:
                cells.append(f"{st.median(v):.6g} ({min(v):.6g}-{max(v):.6g})")
            else:
                cells.append("-")
        L.append(f"| {label} | {fix} | {n} | " + " | ".join(cells) + " |")
L.append("")
L.append("## Paired ratios D/MAIN (run i against run i)")
L.append("")
L.append("| fixture | pair | cpu_ratio D/MAIN | loop_cpu_ratio D/MAIN |")
L.append("|---|---|---|---|")
for fix in FIXTURES:
    rc_pairs, lc_pairs = [], []
    for i in range(1, PAIRS + 1):
        m, d = ("main", fix, i), ("d", fix, i)
        if m in complete and d in complete:
            a = records[d]["cpu_ratio"] / records[m]["cpu_ratio"]
            b = records[d]["loop_cpu_ratio"] / records[m]["loop_cpu_ratio"]
            rc_pairs.append(a)
            lc_pairs.append(b)
            L.append(f"| {fix} | {i} | {a:.4g} | {b:.4g} |")
        else:
            L.append(f"| {fix} | {i} | NOT RUN | NOT RUN |")
    if rc_pairs:
        L.append(f"| {fix} | **median** | **{st.median(rc_pairs):.4g}** | **{st.median(lc_pairs):.4g}** |")
L.append("")
L.append("## Solver calls or evaluations")
L.append("")
if solver:
    L.append("Keys found in the records: " + ", ".join(f"`{k}`={fmt(v)}" for k, v in sorted(solver.items())))
else:
    L.append("Not in the records: none of the JSON records carries a solver-call or evaluation count, "
             "so none is reported.")
L.append("")
L.append("## Failures and missing runs")
L.append("")
if missing:
    L.append("Runs without all four figures (NOT RUN or no record): "
             + ", ".join(f"{t}/{f}/{i}" for t, f, i in missing))
else:
    L.append("None: all 20 runs have all four figures.")
L.append("")
L.append("Python used: see the run log header; the canonical environment is `PYTHONPATH=tests/hastub`, nothing else.")
print("\n".join(L))
