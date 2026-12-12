#!/usr/bin/env python3
"""Class I1, round 11: where the nightly drain's survivors go, replayed from its logs.

    python3 dev/audit/rca/r11-rca-class-i1/drain_replay.py LOG_DIR [FOLD_ROWS.json]

LOG_DIR is fetch_drain_logs.sh's output. Run from a checkout of this
repository with every logged head SHA fetched: a site's identity is
(file, the line's stripped text at the run's head, operator), read with
`git show <head>:<file>`, so a line that moved between nights is one site and
a line whose text changed is a new one -- the rule `disposition_matches`
applies to a ledger row (anchor plus `old`).

Prints, per run, the drain's own classes (killed, lives, split, timed out,
not run) and its runner minutes, then a replay of the proposed
countermeasure: a `lives` verdict is recorded on the night it is printed, and
a later draw of the same identity is skipped. It reports

* REPEAT -- lives drives the record would have skipped (the defect: a night
  re-measuring a survivor nobody received);
* FLIP   -- identities a later night KILLED after an earlier `lives` (the
  record must never hide a kill: each FLIP argues against skipping);
* NULL   -- the same replay with the record cleared before every night,
  which must skip nothing.

FOLD_ROWS.json, optional, is a list of D3 wave rows with a `file` basename,
a `patch` "old -> new" and a gap `kind` (guard, boundary, clamp, constant);
it prints how many of them a drain had already printed `lives` for.
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import re
import subprocess
import sys

FAMILY = {"GUARD_OFF": "guard", "BOOLOP": "guard", "RETURN_DEL": "guard",
          "RAISE_DEL": "guard", "CMP_BOUND": "boundary",
          "CLAMP_DROP": "clamp", "CONST": "constant"}
ROW = re.compile(r"^\s+(pinned|UNPINNED|NOT RUN)\s+(\S+):(\d+) ([A-Z_]+) -- (.*)$")
HEAD = re.compile(r"DRAIN SHARD \d+/\d+ -- (\d+) of (\d+) unpinned")
_text: dict = {}


def line_text(sha: str, path: str, line: int) -> str | None:
    if (sha, path) not in _text:
        r = subprocess.run(["git", "show", f"{sha}:{path}"],
                           capture_output=True, text=True)
        _text[(sha, path)] = r.stdout.splitlines() if r.returncode == 0 else None
    lines = _text[(sha, path)]
    return lines[line - 1].strip() if lines and 0 < line <= len(lines) else None


def read_shard(path: str, sha: str) -> dict:
    out = {"killed": [], "lives": [], "split": 0, "timed out": 0,
           "not run": 0, "stock": None, "minutes": 0.0}
    start = end = None
    for raw in open(path, encoding="utf-8", errors="replace"):
        stamp, _, text = raw.lstrip("﻿").rstrip("\n").partition(" ")
        try:
            when = dt.datetime.fromisoformat(stamp[:19])
        except ValueError:
            continue
        m = HEAD.search(text)
        if m:
            start, out["stock"] = when, int(m.group(2))
            continue
        if text.startswith("DRAIN:"):
            end = when
            continue
        m = ROW.match(text)
        if not m:
            continue
        tag, f, ln, kind, rest = m.groups()
        ident = (f, line_text(sha, f, int(ln)), kind)
        if tag == "pinned" and rest.startswith("killed by"):
            out["killed"].append(ident)
        elif rest == "lives":
            out["lives"].append(ident)
        elif "but its anchor also covers" in rest:
            out["split"] += 1
        elif "skip-timed-out" in rest:
            out["timed out"] += 1
        elif tag == "NOT RUN":
            out["not run"] += 1
    if start and end:
        out["minutes"] = (end - start).total_seconds() / 60
    return out


def replay(runs: dict, order: list, clear_each_night: bool):
    seen: set = set()
    repeat = 0
    flips: set = set()
    distinct: set = set()
    for run in order:
        if clear_each_night:
            seen = set()
        tonight: set = set()
        for s in runs[run]:
            for ident in s["killed"]:
                if ident in seen:
                    flips.add(ident)
            for ident in s["lives"]:
                distinct.add(ident)
                if ident in seen:
                    repeat += 1
                tonight.add(ident)
        seen |= tonight
    return repeat, flips, distinct


def main() -> int:
    logdir = sys.argv[1]
    runs: dict = collections.defaultdict(list)
    for row in open(f"{logdir}/index.tsv"):
        run, sha, job = row.split()[:3]
        runs[run].append(read_shard(f"{logdir}/{run}-{job}.log", sha))
    order = sorted(runs, key=int)  # run ids rise with creation time
    tot: collections.Counter = collections.Counter()
    print("run stock shards killed lives split timed_out not_run runner_min min_per_driven")
    for run in order:
        sh = runs[run]
        c: collections.Counter = collections.Counter()
        for s in sh:
            c["killed"] += len(s["killed"])
            c["lives"] += len(s["lives"])
            for k in ("split", "timed out", "not run", "minutes"):
                c[k] += s[k]
        driven = c["killed"] + c["lives"] + c["split"] + c["timed out"]
        print(run, sh[0]["stock"], len(sh), c["killed"], c["lives"], c["split"],
              c["timed out"], c["not run"], round(c["minutes"]),
              round(c["minutes"] / max(driven, 1), 1))
        tot.update(c)
        tot["driven"] += driven
    mpd = tot["minutes"] / max(tot["driven"], 1)
    print(f"TOTAL runs={len(order)} driven={tot['driven']} killed={tot['killed']} "
          f"lives={tot['lives']} runner_min={round(tot['minutes'])} "
          f"min_per_driven={mpd:.1f} "
          f"lives_share={tot['lives'] / max(tot['driven'], 1):.3f}")

    rep, flips, distinct = replay(runs, order, False)
    nrep, nflips, _ = replay(runs, order, True)
    print(f"DISTINCT lives identities={len(distinct)}")
    print(f"REPEAT lives drives the record skips={rep} "
          f"(~{rep * mpd:.0f} runner-min at {mpd:.1f} min per driven site)")
    print(f"FLIP lives-then-killed identities={len(flips)}")
    for f in sorted(flips, key=str)[:10]:
        print("   ", f)
    print(f"NULL record cleared nightly: skips={nrep} flips={len(nflips)}")

    if len(sys.argv) > 2:
        rows = json.load(open(sys.argv[2]))
        fam = {(f.split("/")[-1], t, FAMILY[k]) for f, t, k in distinct}
        hit = [r for r in rows
               if (r["file"], r["patch"].partition(" -> ")[0].strip(), r["kind"]) in fam]
        print(f"FOLD rows={len(rows)} already printed lives by a drain={len(hit)} "
              f"{dict(collections.Counter(r['kind'] for r in hit))}")
        # The night each hit was first printed, so a reader can cut the count
        # at the wave's own dates (finder boxes landed, judge ran).
        first: dict = {}
        for run in order:
            for s in runs[run]:
                for f, t, k in s["lives"]:
                    first.setdefault((f.split("/")[-1], t, FAMILY[k]), run)
        when = collections.Counter(
            first[(r["file"], r["patch"].partition(" -> ")[0].strip(), r["kind"])]
            for r in hit)
        for run in order:
            if when[run]:
                print(f"FOLD first printed at run {run}: {when[run]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
