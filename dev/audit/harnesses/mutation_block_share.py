"""The share of fix-review blocks whose class names the mutation proof, and the minutes to the next verdict.

    git fetch -q --filter=blob:none origin '+refs/heads/verdict/*:refs/scratch/verdict/*' \\
        '+refs/heads/review/*:refs/scratch/review/*' '+refs/heads/probe/rev*:refs/scratch/probe/*'
    python3 dev/audit/harnesses/mutation_block_share.py --since 2026-11-15T05:22:47Z [--until <iso>] [--prefix refs/scratch/]

R11-INSTR-mutation-proof's before/after measurement (R11-RCA-MUTATION-VACUOUS section 1 counts the same
thing over a narrower window). A verdict is the first line `Fix review: merge|blocked <40-hex head>
[<class>:]` of VERDICT.md (verdict/<pr>, review/<pr>) or verdict.md (probe/<n>-...) in any commit of a ref
under --prefix. One event per (PR, head, verdict, class), at its earliest commit time, so a verdict
mirrored on several refs counts once. A mutation-class block is class mutation-vacuous, mutation-survivor
or mutation-survivors; its round trip is the minutes to the first later verdict on the same PR at a
different head, and a block with none yet is counted apart. The window is [--since, --until), --until
defaulting to now; nothing is fetched here, so the figure is the refs the caller fetched.
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import statistics
import subprocess
import sys

LINE = re.compile(r"^Fix review: (merge|blocked) ([0-9a-f]{40})(?:\s+([a-z][a-z0-9-]*):)?")
PRNUM = re.compile(r"(?:verdict|review)/(\d+)$|probe/-?(\d+)-")
MUTATION = ("mutation-vacuous", "mutation-survivor", "mutation-survivors")


def git(*a: str) -> str:
    return subprocess.run(["git", *a], capture_output=True, text=True, check=False).stdout


def ts(s: str) -> dt.datetime:
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(dt.timezone.utc)


def events(prefix: str) -> list[dict]:
    first: dict[tuple, dt.datetime] = {}
    for ref in git("for-each-ref", "--format=%(refname)", prefix).split():
        m = PRNUM.search(ref)
        if not m:
            continue
        for c in git("rev-list", ref).split():
            text = git("show", f"{c}:VERDICT.md") or git("show", f"{c}:verdict.md")
            lm = LINE.match(text.splitlines()[0] if text else "")
            if lm:
                key = (m.group(1) or m.group(2), lm.group(2), lm.group(1), "" if lm.group(1) == "merge" else lm.group(3) or "")
                t = ts(git("show", "-s", "--format=%cI", c).strip())
                first[key] = min(first.get(key, t), t)
    return [dict(pr=k[0], head=k[1], verdict=k[2], cls=k[3], t=t) for k, t in first.items()]


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--since", required=True)
    ap.add_argument("--until")
    ap.add_argument("--prefix", default="refs/scratch/")
    a = ap.parse_args(argv)
    lo, hi = ts(a.since), ts(a.until) if a.until else dt.datetime.now(dt.timezone.utc)
    rows = events(a.prefix)
    if not rows:
        print(f"no verdict under {a.prefix}: fetch the refs first (see the docstring)", file=sys.stderr)
        return 2
    win = [x for x in rows if lo <= x["t"] < hi]
    blocks = [x for x in win if x["verdict"] == "blocked"]
    mut = [x for x in blocks if x["cls"] in MUTATION]
    mins, none = [], 0
    for b in mut:
        nxt = [x["t"] for x in rows if x["pr"] == b["pr"] and x["head"] != b["head"] and x["t"] > b["t"]]
        if nxt:
            mins.append((min(nxt) - b["t"]).total_seconds() / 60)
        else:
            none += 1
    print(f"window {lo.isoformat()} .. {hi.isoformat()}: {len(win)} verdicts, {len(blocks)} blocks, "
          f"{len(mut)} mutation-class ({100 * len(mut) / max(1, len(blocks)):.1f}% of blocks)")
    print(f"mutation block -> next verdict at another head: n={len(mins)}, median "
          f"{statistics.median(mins) if mins else 'none'} min, {none} with none yet")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
