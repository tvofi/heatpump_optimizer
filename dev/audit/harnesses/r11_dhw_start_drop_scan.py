#!/usr/bin/env python3
"""R11-D0-SOLVER-BASINS-P2 raise payments: does any start of the DHW path's
first space multi-start (`optimizer._dhw_space_starts`) win nothing, per zone
count, so that dropping it would pay the start-count raise in
`tests/stress_budgets.json` without shipping a worse plan.

For each start of the set and each zone count it gates, the scan builds a
`git archive` copy of HEAD in a temporary directory, gates that one start off
for that zone count in `_dhw_space_starts`' return list, and in the copy runs
`tests/optimality.py` (the D0-s1-01 race and every other check) and every
`tests/golden.py` scenario's first `optimize()` objective. The unedited copy
is the baseline. Output, one block per variant:

  VARIANT <start> <1z|2z>   the start gated off on that zone count
  RACE <rc> <summary>       optimality.py's exit status and count line
  CELL <cell> <f_head> -> <f_variant>   a dhw_seed_gap cell whose shipped
                            objective moved
  GOLDEN <name> <f_head> -> <f_variant> <delta>   a golden scenario whose
                            first objective moved

A variant with RACE rc 0 and no CELL or GOLDEN line is a start that wins
nothing measured on that zone count: a payment. Every other variant names the
plan the start wins. Null control: the baseline against itself prints no CELL
or GOLDEN line (`selfcheck`).

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_dhw_start_drop_scan.py [scan|selfcheck|list] [-j N]

Count key: `f_prod` of `RESULT dhw_seed_gap[...]` and the objective_value of
each golden scenario's first optimize(). BLAS dependent floats: run under
`tools/audit/seat/cloud-setup.sh`, and compare runs of one kernel class.
Writes nothing in the tree.
"""
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
OPT = "custom_components/heatpump_optimizer/optimizer.py"
# The return list of `_dhw_space_starts` at the head this scan was written at;
# the scan refuses when the tree no longer carries it verbatim.
BLOCK = '''    return _unique_starts([
        guess, ranked(energy), headroom * 0.5, ranked(energy * _LOW_ENERGY_START_FRACTION),
        _lower_bound_start(bounds), *((ranked(ref_kwh * _LOW_ENERGY_START_FRACTION),) if two_zone else ()),
        ranked(ref_kwh * _DEEP_LOW_ENERGY_START_FRACTION)])'''
# (name, expression, the zone condition production already puts on it)
STARTS = (
    ("guess", "guess", None),
    ("bang", "ranked(energy)", None),
    ("half", "headroom * 0.5", None),
    ("guess035", "ranked(energy * _LOW_ENERGY_START_FRACTION)", None),
    ("off", "_lower_bound_start(bounds)", None),
    ("ref035", "ranked(ref_kwh * _LOW_ENERGY_START_FRACTION)", "two_zone"),
    ("ref020", "ranked(ref_kwh * _DEEP_LOW_ENERGY_START_FRACTION)", None),
)
GOLDEN_PROBE = r'''
import sys
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import golden
from heatpump_optimizer import optimizer as m
got = []
orig = m.HeatPumpOptimizer.optimize
def wrap(self, *a, **k):
    r = orig(self, *a, **k); got.append(r.objective_value); return r
m.HeatPumpOptimizer.optimize = wrap
for name, spec in golden.SCENARIOS.items():
    got.clear(); golden.capture(name, spec)
    print("OBJ", name, "%.6f" % got[0] if got else "none", flush=True)
'''


def variants() -> list[tuple[str, str]]:
    """Every (start, zone) a gate can remove: ref035 runs on two zones only."""
    return [(n, z) for n, _, cond in STARTS for z in ("1z", "2z") if not (cond and z == "1z")]


def edited(drop: tuple[str, str] | None) -> str:
    parts = []
    for name, expr, cond in STARTS:
        conds = [cond] if cond else []
        if drop and name == drop[0]:
            conds.append("two_zone" if drop[1] == "1z" else "not two_zone")
        parts.append(f"*(({expr},) if {' and '.join(conds)} else ())" if conds else expr)
    return "    return _unique_starts([\n        " + ",\n        ".join(parts) + "])"


def measure(drop: tuple[str, str] | None) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        archive = subprocess.run(["git", "-C", ROOT, "archive", "HEAD"], capture_output=True, check=True)
        subprocess.run(["tar", "-x", "-C", tmp], input=archive.stdout, check=True)
        path = os.path.join(tmp, OPT)
        text = open(path).read()
        if text.count(BLOCK) != 1:
            raise SystemExit("REFUSED: _dhw_space_starts' return list is not the one this scan edits")
        open(path, "w").write(text.replace(BLOCK, edited(drop)))
        env = dict(os.environ, PYTHONPATH="tests/hastub")
        race = subprocess.run([sys.executable, "tests/optimality.py"], cwd=tmp, env=env,
                              capture_output=True, text=True)
        gold = subprocess.run([sys.executable, "-I", "-c", GOLDEN_PROBE], cwd=tmp,
                              capture_output=True, text=True)
    cells = dict(re.findall(r"RESULT dhw_seed_gap\[(\S+)\] f_prod=(\S+)", race.stdout))
    summary = (re.findall(r".*OPTIMALITY CHECKS.*", race.stdout) or ["no count line"])[-1]
    objs = dict(re.findall(r"^OBJ (\S+) (\S+)$", gold.stdout, re.M))
    if not cells or not objs:
        raise SystemExit(f"REFUSED: no reading for {drop} (race rc {race.returncode}, golden rc {gold.returncode})")
    return {"rc": race.returncode, "summary": summary, "cells": cells, "objs": objs}


def report(drop: tuple[str, str], base: dict, got: dict) -> None:
    print(f"VARIANT {drop[0]} {drop[1]}")
    print(f"RACE {got['rc']} {got['summary']}")
    for cell, f in sorted(got["cells"].items()):
        if f != base["cells"].get(cell):
            print(f"CELL {cell} {base['cells'].get(cell)} -> {f}")
    for name, f in sorted(got["objs"].items()):
        if f != base["objs"].get(name):
            print(f"GOLDEN {name} {base['objs'].get(name)} -> {f} {float(f) - float(base['objs'][name]):+.6f}")


def main(argv: list[str]) -> int:
    mode = argv[0] if argv else "scan"
    jobs = int(argv[argv.index("-j") + 1]) if "-j" in argv else 4
    if mode == "list":
        for drop in variants():
            print(*drop)
        return 0
    if mode == "selfcheck":
        base, again = measure(None), measure(None)
        report(("none", "-"), base, again)
        return 0
    if mode != "scan":
        print(__doc__.strip().splitlines()[-6].strip(), file=sys.stderr)
        return 2
    todo = [None, *variants()]
    with ThreadPoolExecutor(jobs) as pool:
        results = list(pool.map(measure, todo))
    for drop, got in zip(todo[1:], results[1:]):
        report(drop, results[0], got)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
