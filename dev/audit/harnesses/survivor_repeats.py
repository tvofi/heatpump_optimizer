#!/usr/bin/env python3
"""The share of a night's evaluated drain sites that are repeats of the prior
night's survivors, and what `drain_pool` draws of them at a tree.

    survivor_repeats.py SHA=LOG[,LOG...]... [--seed N --tree PATH...]

Each LOG is one `mutation-ledger (K)` job log (the jobs API). A row is one
site of `pin_results`'s report, keyed `FILE:LINE KIND` on the head that run
measured. Each night's rows are mapped to the site's anchor and `old` text
by `inventory()` at that night's own head, in a detached worktree. The rule:

* evaluated -- a `pinned` or `UNPINNED` row not `skip-budget` (a `NOT RUN`
  row is never evaluated);
* survivor -- an `UNPINNED` row `-- lives`, keyed by (anchor, old);
* repeat -- an evaluated row whose (anchor, old) was a survivor on an earlier
  night given: the same site on the same line text, which a record would defer.
  Both the prior night alone and any earlier night are printed.

Controls printed beside each figure: rows that map to no site (`unmapped`,
which would hide repeats), and the self-pair -- a night against its own
survivors -- whose repeats must be at least its own survivor count. Thus a
mapping that could not match a site reads 0 there too.

`--tree PATH` (repeatable) then draws the night's whole slice (`--seed`, the
nightly's 4 shards x `--max 80`) at that checkout and counts prior survivors in
it. It passes every earlier survivor still unpinned there as `survived=` when that
tree's `drain_pool` takes it, and also runs without, as the null control.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

_ROW = re.compile(r"^  (pinned|UNPINNED|NOT RUN) +(\S+:\d+ [A-Z_]+) -- (.*)$")
_TS = re.compile(r"^\d{4}-\d\d-\d\dT[\d:.]+Z ")

_INVENTORY = """
import json, sys
sys.path.insert(0, "tests")
import mutation_table as m
print(json.dumps([[s["file"], s["line"], s["kind"], s["anchor"], s["old"]]
                  for s in m.inventory()]))
"""

_DRAW = """
import inspect, json, sys
sys.path.insert(0, "tests")
import mutation_table as m
seed, cap, prior = int(sys.argv[1]), int(sys.argv[2]), json.loads(sys.argv[3])
unpinned = m.unpinned_sites(m.load_budgets(), m.inventory())
closures, allow = m.load_closures(), [s for s in m.DEFAULT_SCRIPTS.split(",") if s]
live = {(s["anchor"], s["old"]) for s in unpinned}
record = {a: {"old": o} for a, o in prior if (a, o) in live}
args = (unpinned, closures, allow, seed, cap)
out = {"unpinned": len(unpinned), "record": len(record),
       "plain": [s["anchor"] for s in m.drain_pool(*args)]}
if "survived" in inspect.signature(m.drain_pool).parameters:
    out["recorded"] = [s["anchor"] for s in m.drain_pool(*args, survived=record)]
print(json.dumps(out))
"""


def rows(logs: list[str]) -> list[tuple[str, str, str]]:
    out = []
    for log in logs:
        inside = False
        for raw in Path(log).read_text(errors="replace").splitlines():
            line = _TS.sub("", raw)
            if line.startswith("DRAIN SHARD"):
                inside = True
            elif line.startswith("DRAIN:"):
                inside = False
            elif inside and (m := _ROW.match(line)):
                out.append(m.groups())
    return out


def in_tree(sha: str, code: str, *argv: str) -> str:
    with tempfile.TemporaryDirectory() as td:
        subprocess.run(["git", "worktree", "add", "-q", "--detach", td, sha], check=True)
        try:
            return subprocess.run([sys.executable, "-I", "-c", code, *argv], cwd=td, check=True,
                                  capture_output=True, text=True).stdout
        finally:
            subprocess.run(["git", "worktree", "remove", "--force", td], check=False)


def site_map(sha: str) -> dict[str, list[tuple[str, str]]]:
    out: dict[str, list[tuple[str, str]]] = {}
    for f, line, kind, anchor, old in json.loads(in_tree(sha, _INVENTORY)):
        out.setdefault(f"{f}:{line} {kind}", []).append((anchor, old))
    return out


def classify(night: list[tuple[str, str, str]], at: dict) -> tuple[list, list, int]:
    """(evaluated sites, survivor sites, unmapped rows) as (anchor, old) lists."""
    evaluated, lives, unmapped = [], [], 0
    for status, key, rest in night:
        if status == "NOT RUN" or rest == "skip-budget":
            continue
        sites = at.get(key)
        if not sites:
            unmapped += 1
            continue
        evaluated.extend(sites)
        if status == "UNPINNED" and rest == "lives":
            lives.extend(sites)
    return evaluated, lives, unmapped


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("nights", nargs="+", metavar="SHA=LOG[,LOG...]",
                    help="one scheduled night per argument, oldest first: the head it "
                         "measured and its shard logs")
    ap.add_argument("--seed", type=int, help="the last night's seed (its run id)")
    ap.add_argument("--cap", type=int, default=320, help="4 shards x --max 80")
    ap.add_argument("--tree", action="append", default=[])
    a = ap.parse_args(argv)
    seen: set = set()
    last: set = set()
    tot_eval = tot_rep = 0
    for spec in a.nights:
        sha, _, logs = spec.partition("=")
        ev, lives, un = classify(rows(logs.split(",")), site_map(sha))
        rep_all = sum(1 for s in ev if s in seen)
        rep_last = sum(1 for s in ev if s in last)
        own = set(lives)
        selfrep = sum(1 for s in ev if s in own)
        print(f"NIGHT {sha[:10]}: {len(ev)} evaluated, {len(own)} survivor site(s), "
              f"{un} unmapped; repeats of the prior night's survivors {rep_last}, "
              f"of any earlier night's {rep_all}"
              + (f" ({100 * rep_all / len(ev):.1f}%)" if ev else "")
              + f"; self-pair control {selfrep} >= {len(own)}")
        if seen:
            tot_eval, tot_rep = tot_eval + len(ev), tot_rep + rep_all
        last = own
        seen |= own
    if tot_eval:
        print(f"REPEATS: {tot_rep} of {tot_eval} evaluated site(s) after the first night "
              f"were an earlier night's survivors ({100 * tot_rep / tot_eval:.1f}%)")
    prior = seen
    for tree in a.tree:
        if a.seed is None:
            ap.error("--tree needs --seed")
        got = json.loads(subprocess.run(
            [sys.executable, "-I", "-c", _DRAW, str(a.seed), str(a.cap),
             json.dumps(sorted(prior))], cwd=tree, check=True,
            capture_output=True, text=True).stdout)
        pa = {x for x, _ in prior}
        line = (f"TREE {tree}: {got['unpinned']} unpinned, {got['record']} recorded survivor "
                f"anchor(s) still unpinned there; drawn without a record "
                f"{len(got['plain'])} site(s), {sum(x in pa for x in got['plain'])} of them "
                f"recorded survivors")
        if "recorded" in got:
            line += (f"; with the record {len(got['recorded'])} site(s), "
                     f"{sum(x in pa for x in got['recorded'])} recorded survivors")
        print(line)
        print(f"  slice without a record, sha1 of its anchors: {hash_list(got['plain'])}")
    return 0


def hash_list(xs: list[str]) -> str:
    import hashlib
    return hashlib.sha1("\n".join(xs).encode()).hexdigest()[:12]


if __name__ == "__main__":
    sys.exit(main())
