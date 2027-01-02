#!/usr/bin/env python3
"""D13-s2-01 companion: the red-check blocks that `introduced_at` blames on the pull request, over the finder's window.

The finder's red_blocks.py classes whole checks by head_ready.class_red, which this fix leaves alone, so it reads flat.
This one drives merge_train.introduced_at, the rule `classify --pr` reads, over the same blocked verdicts.

Metric: verdicts of class ci-red or introduced-red whose head had `governance / instrument-self-tests` red before the
  verdict, split by whether introduced_at names a step. Main's job is the last one that concluded before the verdict.
Inputs: window.json and checks.json of dev/audit/rounds/round12/D13/s2 at commit 1c24cdd62f
  (`git fetch origin handoff/audit-r12-find-d13-s2`), read by `git show`; the heads' diffs from this clone.
Null control: --main-green (every step of main's job reads green) blames every block the base's rule blames.
Run (repository root): python3 dev/audit/harnesses/r12_inherited_selftest_steps.py [--main-green] [--seat DIR]
  --seat: the tools/audit/seat to measure; one whose introduced_at takes no main job is the rule before the fix.
"""
from __future__ import annotations

import inspect
import json
import subprocess
import sys
from pathlib import Path


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


ROOT = repo_root(Path(__file__).resolve().parent)
DATA = "1c24cdd62f:dev/audit/rounds/round12/D13/s2"
CLASSES = ("ci-red", "introduced-red")


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def main():
    argv = sys.argv[1:]
    seat = Path(argv[argv.index("--seat") + 1]).resolve() if "--seat" in argv else ROOT / "tools/audit/seat"
    sys.path.insert(0, str(seat))
    import merge_train as mt
    takes_main = "main_job" in inspect.signature(mt.introduced_at).parameters
    loaded = [git("show", f"{DATA}/{n}.json") for n in ("window", "checks")]
    if None in loaded:
        raise SystemExit("inputs absent: git fetch origin handoff/audit-r12-find-d13-s2")
    window, checks = map(json.loads, loaded)
    aliases = json.loads(subprocess.run(["node", "tools/policy/policy_lint.mjs", "--verdict-aliases"], cwd=ROOT,
                                        capture_output=True, text=True, check=True).stdout)

    def last_run(rows, at):
        """The (name, conclusion, time, red step names) of the self-test job last concluded before <at>, else None."""
        mine = [r for r in rows if r[0] == mt.SELFTESTS and r[2] <= at]
        return max(mine, key=lambda r: r[2]) if mine else None

    main_rows = [r for rs in checks["main"].values() for r in rs]
    seen = blamed = cleared = unread = 0
    for pr in window["prs"]:
        for v in pr["verdicts"]:
            words = v["first"].split()
            if words[:3] != ["Fix", "review:", "blocked"] or len(words) < 5 or not words[4].endswith(":"):
                continue
            word, head = words[4][:-1], words[3]
            mine = last_run(checks["heads"].get(head, []), v["at"])
            if aliases.get(word, word) not in CLASSES or mine is None or mine[1] not in mt.SELFTESTS_STEP_READ:
                continue
            seen += 1
            theirs = last_run(main_rows, v["at"])
            jobs = {1: mine[3], 2: [] if "--main-green" in argv else theirs and theirs[3]}

            def steps(job, jobs=jobs):
                return None if jobs[job] is None else [{"name": n, "conclusion": "failure"} for n in jobs[job]]

            def scope(sha=pr["sha"], head=head):
                base = (git("merge-base", f"{sha}^1", head) or "").strip()
                return mt.selftest_unreached(git, base, head) if base else None
            run = {"name": mt.SELFTESTS, "id": 1, "status": "completed", "conclusion": mine[1]}
            args = [[run], scope, steps] + ([lambda t=theirs: t and {"id": 2}] if takes_main else [])
            try:
                names, how = mt.introduced_at(*args)
            except ValueError:
                unread += 1
                continue
            blamed += bool(names)
            cleared += "red on main too" in how and not names
            print(f"  #{pr['pr']} {head[:10]} introduced: {names or 'none'} | {how}")
    print(f"RESULT selftest_red_blocks={seen} count\nRESULT unread_blocks={unread} count")
    print(f"RESULT blamed_blocks={blamed} count\nRESULT cleared_by_main={cleared} count")


if __name__ == "__main__":
    main()
