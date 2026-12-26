#!/usr/bin/env python3
"""pin_only_vs_carry.py -- mutant_run.py --pin-only against the review gate's carry (R11-CARRY-MACHINERY-CHECK carry 6).

Builds a throwaway repository whose reviewed head holds one mutation-ledger
row, then three single `ci: pin killed mutants` commits on it. These are one adding a
row as github-actions[bot] (the mutation-autofix shape), one rewriting the
row the reviewed head already holds, and one adding a row under the bot's
name with another email. Each is judged by the review gate,
``tools/audit/seat/review_carry.py:classify`` (which reaches
``tools/pr/app_approve.sh --carry``), and by ``mutant_run.pin_only``.

    python3 -I dev/audit/harnesses/pin_only_vs_carry.py [tree]

``tree`` defaults to this checkout; pass another checkout to measure its
copies of the two tools. RESULT lines count the shapes each carries, and the
shapes ``--pin-only`` carries that the gate re-reviews.

EXPECTED RESULT shapes=3
EXPECTED RESULT gate_carries=1
EXPECTED RESULT pin_only_carries=3
EXPECTED RESULT pin_only_over_gate=2
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

TREE = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[3]).resolve()
BOT = ("github-actions[bot]", "41898282+github-actions[bot]@users.noreply.github.com")
ENV = {**os.environ, **{f"GIT_{r}_{k}": v for r in ("AUTHOR", "COMMITTER")
                        for k, v in (("NAME", "t"), ("EMAIL", "t@t"))},
       "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def load(rel: str):
    spec = importlib.util.spec_from_file_location(Path(rel).stem, TREE / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def git(repo: Path, *args: str, who: tuple[str, str] | None = None) -> str:
    env = dict(ENV)
    if who:
        env.update(GIT_AUTHOR_NAME=who[0], GIT_AUTHOR_EMAIL=who[1],
                   GIT_COMMITTER_NAME=who[0], GIT_COMMITTER_EMAIL=who[1])
    return subprocess.run(["git", "-C", str(repo), *args], check=True,
                          capture_output=True, text=True, env=env).stdout.strip()


def main() -> int:
    carry = load("tools/audit/seat/review_carry.py")
    mutant = load("tools/audit/seat/mutant_run.py")
    root = Path(tempfile.mkdtemp(prefix="pin_only_vs_carry."))
    origin, seat = root / "origin.git", root / "seat"
    sys.path.insert(0, str(TREE / "tests"))
    from throwaway_git import throwaway_git_init
    throwaway_git_init(str(origin), "-q", "--bare")
    ENV.update(throwaway_git_init(str(seat), "-q", "-b", "main"))
    git(seat, "remote", "add", "origin", str(origin))
    git(seat, "commit", "-q", "--allow-empty", "-m", "base")
    git(seat, "push", "-q", "origin", "HEAD:refs/heads/main")
    git(seat, "fetch", "-q", "origin")
    (seat / "tests" / "mutation_ledger").mkdir(parents=True)
    (seat / "code.txt").write_text("reviewed\n")
    (seat / "tests" / "mutation_ledger" / "a.json").write_text('{"row": "reviewed"}\n')
    git(seat, "add", "-A")
    git(seat, "commit", "-q", "-m", "reviewed: the code and its ledger row")
    reviewed = git(seat, "rev-parse", "HEAD")
    main = git(seat, "rev-parse", "origin/main")
    shapes = (("add-row", "b.json", BOT), ("rewrite-reviewed-row", "a.json", BOT),
              ("other-email", "b.json", (BOT[0], "someone@example.invalid")))
    gate_n = pin_n = over = 0
    for name, row, who in shapes:
        git(seat, "checkout", "-q", "--detach", reviewed)
        (seat / "tests" / "mutation_ledger" / row).write_text('{"row": "pinned"}\n')
        git(seat, "add", "-A")
        git(seat, "commit", "-q", "-m", "ci: pin killed mutants", who=who)
        head = git(seat, "rev-parse", "HEAD")
        git(seat, "push", "-q", "-f", "origin", head + ":refs/heads/carried-head")
        cwd = os.getcwd()
        os.chdir(seat)
        try:
            verdict = carry.classify(str(seat), reviewed, head, main)[0]
        finally:
            os.chdir(cwd)
        gate = verdict == carry.CARRY
        pin = mutant.pin_only(seat, reviewed, head) is None
        gate_n += gate
        pin_n += pin
        over += pin and not gate
        print(f"  {name:22s} gate {verdict:12s} pin-only {'PIN-ONLY' if pin else 'MOVED'}")
    print(f"RESULT shapes={len(shapes)}")
    print(f"RESULT gate_carries={gate_n}")
    print(f"RESULT pin_only_carries={pin_n}")
    print(f"RESULT pin_only_over_gate={over}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
