#!/usr/bin/env python3
"""R12-EVAL-COVERAGE: does every seat of a step round 11 stopped short on fit what one seat examined?

Metric: per re-cut step of D2, D3, D7 and D11, the rows of the step's universe each seat (D3: each box)
holds under dev/audit/config/scopes.json and audit-find.js BOXES, over what one examined in round 11.
Rows: D3.M2 the unpinned and `gap` sites of tests/mutation_table.py's inventory; D11.M4 the rows of round
11's inventory.py, a row naming a file going to the seat holding it, the rest to the seat of the file that
defines them; D2 and D7 every row of every step the seat owns.
Command: PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_seat_capacity.py [--scopes FILE] [--driver FILE]
Baseline: d61fb33c08b266c1ac2491076769d8ee5d32e895; machine: any (counts only). Expected: `RESULT over=0`, exact.
Perturbation: --scopes and --driver from that baseline print over=6 and exit 1.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import collections
import json
import pathlib
import re
import subprocess
import sys

R = pathlib.Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "tests"), str(R / "tools/audit")]
import check_scopes  # noqa: E402
import mutation_table as mt  # noqa: E402

PKG = "custom_components/heatpump_optimizer/"
# What one seat examined in round 11 (its REPORT.json coverage rows; D3: REPORT-D3-u1b.json, one box alone).
CAP = {"D2": 260 + 32 + 19, "D3": 309, "D7": 95 + 78, "D11": 66}
# The file that defines a D11 row which names no file of its own.
DEFINED = {"ruleset": ".github/workflows/governance.yml", "required-context": ".github/workflows/governance.yml",
           "gate-required": ".github/workflows/governance.yml", "policy_lint": "tools/policy/policy_lint.mjs"}


def out(*cmd):
    return subprocess.run(cmd, cwd=R, check=True, capture_output=True, text=True,
                          env={**os.environ, "PYTHONPATH": "tests/hastub"}).stdout.splitlines()


def owners(d, tree, step):
    files_of = check_scopes.resolver(d, tree)[1]
    return {f: s for s, blocks in d["seats"].items() for b in blocks if step in b["steps"] for f in files_of(b)}


def steps_of(d, seat):
    return {m for b in d["seats"][seat] for m in b["steps"]}


def loads(scopes, driver, tree):
    d2 = collections.Counter(line.split()[0] for line in out(sys.executable, "tools/audit/enumerate.py", "d2-identities", "--cells"))
    for s in (s for s in scopes["D2"]["seats"] if "M5" in steps_of(scopes["D2"], s)):
        yield "D2", s, sum(d2[m] for m in steps_of(scopes["D2"], s))
    modules = sum(1 for f in tree if re.fullmatch(re.escape(PKG) + r"[^/]+\.py", f))
    for s in (s for s in scopes["D7"]["seats"] if "M7" in steps_of(scopes["D7"], s)):
        yield "D7", s, modules * len(steps_of(scopes["D7"], s))

    own = owners(scopes["D3"], tree, "M2")
    budgets = mt.load_budgets()
    disp = mt.dispositions(budgets)
    sites = mt.inventory(sorted(mt.PRODUCTION / pathlib.Path(f).name for f in own if re.fullmatch(re.escape(PKG) + r"[^/]+\.py", f)))
    loose = {id(s) for s in mt.unpinned_sites(budgets, sites)}
    n = collections.Counter()
    for s in sites:
        e = disp.get(s["anchor"])
        if id(s) in loose or (isinstance(e, dict) and e.get("old") == s["old"] and e.get("verdict") == "gap"):
            n[own[PKG + pathlib.Path(s["file"]).name]] += 1
    for box, seats in re.findall(r"^  (B\d+): (\{.*\}),$", driver, re.M):
        mine = re.findall(r"'D3-(s\d+)'", seats)
        if mine:
            # A box D3 shares with another heavy seat is not the box the rate was read on.
            alone = len(mine) == len(re.findall(r"'D\d+-s\d+'", seats))
            yield "D3", box + ("" if alone else " (shared)"), sum(n[s] for s in mine), alone

    own = owners(scopes["D11"], tree, "M4")
    rest = next(s for s, bs in scopes["D11"]["seats"].items() if any("M4" in b["steps"] and b["files"] in ("rest", ["**"]) for b in bs))
    n = collections.Counter({s: 0 for s in own.values()})
    for line in out(sys.executable, "dev/audit/rounds/round11/D11/s3/inventory.py"):
        family, item = line.split("\t")
        n[own.get(DEFINED.get(family, item), rest)] += 1
    for s, k in n.items():
        yield "D11", s, k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scopes", default=R / "dev/audit/config/scopes.json")
    ap.add_argument("--driver", default=R / ".claude/workflows/audit-find.js")
    a = ap.parse_args()
    over = 0
    for dim, where, rows, *alone in loads(json.loads(pathlib.Path(a.scopes).read_text()), pathlib.Path(a.driver).read_text(), out("git", "ls-files")):
        bad = rows > CAP[dim] or alone == [False]
        over += bad
        print(f"{'OVER' if bad else 'ok  '} {dim} {where} rows={rows} cap={CAP[dim]}")
    print(f"RESULT over={over}")
    return 1 if over else 0


if __name__ == "__main__":
    sys.exit(main())
