#!/usr/bin/env python3
"""R11-RCA-CLASS-OPEN-AXIS cost enumerator: the D12 and language axis blocks in a window.

Input: every commit of every `verdict/*` ref, fetched first with
    git fetch origin '+refs/heads/verdict/*:refs/remotes/vd/*'
Rule: a verdict is a commit whose subject holds `Fix review:`; a block is one whose subject holds
`Fix review: blocked <sha40>`, counted once per (PR, head); an axis block is one whose subject
matches `axis (d12|shipped-language|the card language) unenumerated`. Its wait is the time to the
PR's next verdict on a different head inside the window [--since, --now); a block with none is open, its accrued wait measured to
--now. Archived verdict refs (archive/verdict/*) are not read: a lower bound.
Usage: blocks.py --since 2026-12-05 --now 2026-12-12T16:50:21+00:00
"""
import argparse, datetime as dt, re, statistics as st, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("--since", required=True)
ap.add_argument("--now", required=True)
a = ap.parse_args()
lo = dt.datetime.fromisoformat(a.since).replace(tzinfo=dt.timezone.utc)
now = dt.datetime.fromisoformat(a.now)
refs = subprocess.run(["git", "for-each-ref", "--format=%(refname)", "refs/remotes/vd"],
                      capture_output=True, text=True, check=True).stdout.split()
if not refs:
    raise SystemExit("REFUSE: no refs/remotes/vd/* -- fetch the verdict refs first")
rows = set()
for r in refs:
    pr = int(r.rsplit("/", 1)[1])
    for ln in subprocess.run(["git", "log", "--format=%cI%x09%s", r], capture_output=True, text=True).stdout.splitlines():
        t, s = ln.split("\t", 1)
        if "Fix review:" in s:
            rows.add((pr, dt.datetime.fromisoformat(t), s))
rows = sorted(rows, key=lambda x: x[1])


def head(s):
    m = re.search(r"Fix review: (?:blocked|merge) ([0-9a-f]{40})", s)
    return m.group(1) if m else None


win = [x for x in rows if lo <= x[1] < now]
blocked = {}
for p, t, s in win:
    if "Fix review: blocked" in s:
        blocked.setdefault((p, head(s)), (t, s))
axis = {k: v for k, v in blocked.items() if re.search(r"axis (d12|shipped-language|the card language) unenumerated", v[1])}
copen = [k for k, v in blocked.items() if "class-open" in v[1]]
closed, open_ = [], []
for (p, h), (t, s) in sorted(axis.items(), key=lambda kv: kv[1][0]):
    nxt = [x for x in win if x[0] == p and x[1] > t and head(x[2]) != h]
    w = ((nxt[0][1] if nxt else now) - t).total_seconds() / 3600
    (closed if nxt else open_).append(w)
    print(f"AXIS #{p} {h[:8]} {t.astimezone(dt.timezone.utc):%m-%dT%H:%MZ} "
          + (f"next {nxt[0][2].split('Fix review: ')[1][:40]!r} after {w:.1f} h" if nxt else f"open, {w:.1f} h accrued"))
days = (now - lo).total_seconds() / 86400
print(f"WINDOW {lo:%Y-%m-%d}..{now:%Y-%m-%dT%H:%MZ} {days:.2f} d: verdicts {len(win)}, blocked heads {len(blocked)}, "
      f"class-open {len(copen)}, axis {len(axis)}")
print(f"WAITS closed {len(closed)} sum {sum(closed):.1f} h median {st.median(closed) if closed else 0:.1f} h; "
      f"open {len(open_)} accrued {sum(open_):.1f} h; total {sum(closed) + sum(open_):.1f} h = "
      f"{(sum(closed) + sum(open_)) / days:.1f} h/day")
