#!/usr/bin/env python3
"""Metric: per script, the sites its windowed forks kill, and how many no other script of the matrix kills.

Reads OUT/fork-*.jsonl of forkdrive.py runs over ALL sites (--sites all.json --null). A lower
bound: a windowed fork misses module constants, source readers and state carried past a window.

Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s2/overlap.py OUT
Expected: exact counts for a fixed OUT.
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.  Machine: 4-core cloud container.
"""
import collections
import json
import pathlib
import sys

out = pathlib.Path(sys.argv[1])
kills = {}
for log in sorted(out.glob("fork-*.jsonl")):
    null = [json.loads(x) for x in (out / log.name.replace("fork-", "null-")).read_text().splitlines()]
    broken = {w.split(" [")[0] for _k, _v, w in null}
    raises = any(v == "KILLED-EXC" for _k, v, _w in null)
    rows = [r for r in map(json.loads, log.read_text().splitlines()) if r["id"] >= 0]
    got = {r["id"] for r in rows if r["verdict"].startswith("KILLED") and r["why"].split(" [")[0] not in broken
           and not (raises and r["verdict"] == "KILLED-EXC")}
    kills[log.stem[5:]] = (got, sum(r["verdict"] != "UNREACHED" for r in rows), len(rows))
by = collections.Counter(i for got, _, _ in kills.values() for i in got)
for name, (got, reached, seen) in kills.items():
    alone = sum(by[i] == 1 for i in got)
    print("RESULT overlap[%s] kills=%d reached=%d driven=%d alone=%d count" % (name, len(got), reached, seen, alone))
print("RESULT killed_by_two_or_more=%d count of %d killed" % (sum(n > 1 for n in by.values()), len(by)))
