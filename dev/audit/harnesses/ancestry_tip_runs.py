#!/usr/bin/env python3
"""When a branch commit gains check runs, measured against when it was a tip.

    python3 -I dev/audit/harnesses/ancestry_tip_runs.py [--repo O/R] [--merges N] [SHA ...]

`tools/pr/prepr.sh`'s ancestry read keeps a commit's check-run read once its
runs settle; this prints the two numbers that rule rests on, over the last N
(default 25) first-parent merges of origin/main, read through `gh api`:

  GAP <sha> <seconds> <run>   per commit (each SHA given, else each commit of
      each merged branch): the widest wait from the latest completion of a
      run that finished before a run started to that run's start, with that
      run's name. A wait past the settle window defeats a time-only rule.

  LATE <sha> ...              each branch commit with a descendant on its
      branch whose github-actions check suites include one created after the
      first suite on any descendant (the moment a later push superseded it).

  RESULT tip_gap_s=<max over merged heads> ancestor_gap_s=<max over the rest>
      superseded=<commits with a suited descendant> late=<LATE count>

Read-only and network-bound: `gh` must reach the repository; no EXPECTED
RESULT line, because the corpus grows with every merge. Measured at
origin/main 0f18cf2491 (2026-12-05): tip_gap_s=26980, ancestor_gap_s=16615,
superseded=79, late=0.

Perturbation: name a merged head as a SHA argument with --merges 0 and its
GAP line prints the head's wait (26980 s on the widest). A superseded commit
whose suites are re-run through the Actions UI after the next push gains a
suite past its supersession and prints a LATE line.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime


def gh(path: str):
    out = subprocess.run(["gh", "api", path], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def git(*args: str) -> list[str]:
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.split()


def ts(s: str) -> float:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").timestamp()


def runs(repo: str, sha: str) -> list[dict]:
    out, page = [], 1
    while True:
        got = gh(f"repos/{repo}/commits/{sha}/check-runs?per_page=100&page={page}")["check_runs"]
        out += got
        if len(got) < 100:
            return out
        page += 1


def widest_gap(repo: str, sha: str) -> tuple[float, str]:
    rs = [r for r in runs(repo, sha) if r.get("started_at")]
    best = (0.0, "-")
    for r in rs:
        st = ts(r["started_at"])
        done = [ts(q["completed_at"]) for q in rs
                if q is not r and q.get("completed_at") and ts(q["completed_at"]) <= st]
        if done and st - max(done) > best[0]:
            best = (st - max(done), r["name"])
    return best


def suites(repo: str, sha: str) -> list[str]:
    got = gh(f"repos/{repo}/commits/{sha}/check-suites?per_page=100")["check_suites"]
    return sorted(s["created_at"] for s in got if (s.get("app") or {}).get("slug") == "github-actions")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="tvofi/heatpump_optimizer")
    ap.add_argument("--merges", type=int, default=25)
    ap.add_argument("shas", nargs="*")
    a = ap.parse_args()
    heads, rest, superseded, late = list(a.shas), [], 0, 0
    merges = git("log", "--first-parent", "--merges", f"-{a.merges}", "--format=%H", "origin/main") if a.merges else []
    for m in merges:
        b = git("merge-base", f"{m}^1", f"{m}^2")[0]
        chain = list(reversed(git("rev-list", "--first-parent", f"{b}..{m}^2")))  # oldest first
        heads.append(chain[-1])
        rest += chain[:-1]
        cs = {c: suites(a.repo, c) for c in chain}
        for i, c in enumerate(chain[:-1]):
            desc = [t for d in chain[i + 1:] for t in cs[d]]
            if not desc or not cs[c]:
                continue
            superseded += 1
            after = [t for t in cs[c] if t > min(desc)]
            if after:
                late += 1
                print(f"LATE {c[:10]} superseded {min(desc)}, suites created after: {' '.join(after)}")
    tip_gap = anc_gap = 0.0
    for group, shas in (("tip", heads), ("ancestor", rest)):
        for sha in shas:
            g, name = widest_gap(a.repo, sha)
            print(f"GAP {sha[:10]} {g:.0f} {name} ({group})")
            if group == "tip":
                tip_gap = max(tip_gap, g)
            else:
                anc_gap = max(anc_gap, g)
    print(f"RESULT tip_gap_s={tip_gap:.0f} ancestor_gap_s={anc_gap:.0f} "
          f"superseded={superseded} late={late}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
