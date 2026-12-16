#!/usr/bin/env python3
"""Classify main's `Analyze (python)` push jobs by the cap in force.

Usage: python3 -I census.py jobs.tsv
jobs.tsv is fetch_jobs.sh's output. A job is:
  standin   success under 2 minutes (a light run's stand-in upload)
  full      success of 2 minutes or more (an uncensored analysis)
  capped    cancelled within one minute of the cap in force at its start
  cut       cancelled earlier (superseded or operator-cancelled)
  failed    failure
  running   not finished
The cap in force is read from CAPS, the merge instants of the commits that
set it on main (git log -- .github/workflows/codeql.yml).

Per cap window: the counts, the uncensored durations, and capped/(capped+full),
the share of analyses that did not finish. A null control: with CAPS shifted
so every job reads cap 999, no job classifies capped.
"""
import sys
from datetime import datetime, timezone

# (instant the cap reached main's first-parent line, minutes): f365ce757d
# (75), 42809bec34 (120), bf747c89da, #3966's merge (165). Re-derive: the
# first first-parent commit whose codeql.yml reads a new python timeout.
CAPS = [
    (datetime(2026, 11, 9, 11, 5, 9, tzinfo=timezone.utc), 75),
    (datetime(2026, 11, 21, 13, 43, 25, tzinfo=timezone.utc), 120),
    (datetime(2026, 11, 30, 6, 27, 1, tzinfo=timezone.utc), 165),
]


def parse(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def cap_at(t, caps):
    cur = None
    for since, cap in caps:
        if t >= since:
            cur = cap
    return cur


def classify(row, caps):
    _run, _sha, created, _job, concl, start, end = row
    cap = cap_at(parse(created), caps)
    if concl == "running" or not end:
        return cap, "running", None
    dur = (parse(end) - parse(start)).total_seconds() / 60
    if concl == "success":
        return cap, ("standin" if dur < 2 else "full"), dur
    if concl == "cancelled":
        if cap is not None and abs(dur - cap) <= 1.0:
            return cap, "capped", dur
        return cap, "cut", dur
    return cap, "failed", dur


def census(rows, caps):
    out = {}
    for row in rows:
        cap, kind, dur = classify(row, caps)
        w = out.setdefault(cap, {"standin": 0, "full": [], "capped": 0,
                                 "cut": 0, "failed": 0, "running": 0,
                                 "first": None, "last": None})
        if kind == "full":
            w["full"].append(round(dur, 1))
        else:
            w[kind] += 1
        t = row[2]
        w["first"] = min(w["first"] or t, t)
        w["last"] = max(w["last"] or t, t)
    return out


def report(out):
    for cap in sorted(out, key=lambda c: (c is None, c)):
        w = out[cap]
        n = len(w["full"]) + w["capped"]
        share = f"{w['capped']}/{n}" if n else "0/0"
        print(f"cap {cap}: {w['first']} .. {w['last']}")
        print(f"  full {len(w['full'])} {sorted(w['full'])}")
        print(f"  capped {w['capped']}  unfinished share {share}"
              f"  cut {w['cut']}  failed {w['failed']}  standin {w['standin']}"
              f"  running {w['running']}")


def main(path):
    rows = [ln.rstrip("\n").split("\t") for ln in open(path, encoding="utf-8")
            if ln.strip()]
    rows = [r + [""] * (7 - len(r)) for r in rows]
    report(census(rows, CAPS))
    print("by day (created, UTC): full capped")
    days = {}
    for row in rows:
        _cap, kind, _dur = classify(row, CAPS)
        if kind in ("full", "capped"):
            d = days.setdefault(row[2][:10], [0, 0])
            d[0 if kind == "full" else 1] += 1
    for day in sorted(days):
        print(f"  {day} {days[day][0]} {days[day][1]}")
    null = census(rows, [(datetime(2000, 1, 1, tzinfo=timezone.utc), 999)])
    capped = sum(w["capped"] for w in null.values())
    print(f"null control (cap 999 everywhere): capped {capped}")


if __name__ == "__main__":
    main(sys.argv[1])
