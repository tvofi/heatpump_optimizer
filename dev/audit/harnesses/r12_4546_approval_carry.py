#!/usr/bin/env python3
"""#4546 companion: does an owner approval follow a head whose own diff did not move?

Runs the budget-raise-gate program of <tree> as CI runs it, on a scratch
repository holding one pull request that raises a budget, approved by the owner
at its first head. `gh` is a stub that serves that one review. The detector the
finding shipped reads source text; this reads the gate's exit code, so the same
command shows the defect at the baseline and its absence after the fix.
The merge of main runs a merge driver that writes to stderr, as this
repository's own drivers do, and the same two questions are then put to the
merge train (`Train._carries_to`) and the tick (`Tick.owner_reviews`), each
with its own git runner on that repository: `gh` alone is stubbed.

Rows, one pull request head each:
  same       the approved head itself (control: accepted by every version)
  merged     main moved and was merged in, nothing else (the finding)
  edited     one more line of the branch's own (control: refused)
  smuggled   the merge of main carries a line neither side wrote (refused)
  bot        a bot-subject commit raises another budget (refused)
  train:merged, train:edited, tick:merged, tick:edited   the same heads

Prints one line per row and the count of rows accepted that should be, and
of rows accepted that should not.

Command:
  python3 -I dev/audit/harnesses/r12_4546_approval_carry.py [--tree <dir>]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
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


ROOT = repo_root(__file__)
sys.path.insert(0, str(ROOT / "tests"))
from throwaway_git import throwaway_git_env, throwaway_git_init  # noqa: E402

BUDGET, OTHER = "tests/structure_budgets.json", "tests/coverage_budgets.json"
BOT = "41898282+github-actions[bot]@users.noreply.github.com"
STUB = """#!{py}
import os, sys
url = sys.argv[-1]
if "/reviews" not in url:
    sys.exit("stub gh: unexpected call " + " ".join(sys.argv[1:]))
print(open(os.environ["REVIEWS"]).read())
"""


def train_and_tick(tree: Path, repo: Path, state: Path, reviews: str, approved: str, heads: dict) -> list:
    """[(row, owed, accepted)] of the merge train's carry and the tick's stale-review line in <tree>."""
    sys.path.insert(0, str(tree / "tools" / "audit" / "seat"))
    import merge_train as mt
    import orchestrator_tick as ot

    def run(argv, **kw):
        return mt.Train._run(argv, **{**kw, "cwd": repo})
    rows = []
    for name, want in (("merged", True), ("edited", False)):
        train = mt.Train("o/r", state, None, "", (), 1, run=run, log=lambda s: None)
        train.root = repo
        # A tree with no carry compares the two commits, which differ here.
        ask = getattr(train, "_carries_to", lambda h: lambda c: (c == h, ""))(heads[name])
        rows.append((f"train:{name}", want, ask(approved)[0]))
    for name, want in (("merged", True), ("edited", False)):
        tick = ot.Tick(repo="o/r", checkout=str(repo), state_dir=str(state), gh=lambda argv: (0, reviews))
        tick._files = {1: ["b.txt"]}
        tick.owner_reviews("PRS", [{"number": 1, "headRefOid": heads[name], "createdAt": ""}])
        if any(f["text"].startswith("UNREADABLE") for f in tick.findings):
            raise RuntimeError(f"the tick could not read the fixture: {tick.findings}")
        rows.append((f"tick:{name}", want, not any("stale" in f["text"] for f in tick.findings)))
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tree", type=Path, default=ROOT, help="the tree whose gate is run")
    gate = ap.parse_args().tree.resolve() / "tools" / "policy" / "budget_raise_gate.py"
    with tempfile.TemporaryDirectory() as td:
        repo, stub = Path(td) / "repo", Path(td) / "bin"
        repo.mkdir()
        stub.mkdir()
        env = throwaway_git_env()
        throwaway_git_init(str(repo), "-q", "-b", "main")

        def git(*a: str) -> str:
            return subprocess.run(["git", *a], cwd=repo, env=env, check=True,
                                  capture_output=True, text=True).stdout.strip()

        def put(files: dict, msg: str, *extra: str) -> str:
            for name, text in files.items():
                (repo / name).parent.mkdir(parents=True, exist_ok=True)
                (repo / name).write_text(text)
            git("add", "-A")
            git("commit", "-q", "-m", msg, *extra)
            return git("rev-parse", "HEAD")

        def cap(n: int) -> str:
            return json.dumps({"cut_views": n}) + "\n"

        def ledger(first: str, last: str) -> str:  # both sides change it, far apart: the driver runs
            return "\n".join([first, *"bcdefgh", last, ""])
        git("config", "merge.noisy.driver", "echo noisy driver: resolved >&2; git merge-file %A %O %B")
        git("remote", "add", "origin", str(repo))
        put({BUDGET: cap(110), OTHER: json.dumps({"pragmas": 12}) + "\n", "a.txt": ledger("1", "1"),
             ".gitattributes": "a.txt merge=noisy\n", ".github/CODEOWNERS": "* @tvofi\n"}, "fork")
        git("checkout", "-q", "-b", "pr")
        approved = put({BUDGET: cap(111), "b.txt": "b\n", "a.txt": ledger("2", "1")}, "the raise")
        git("checkout", "-q", "main")
        base = put({"a.txt": ledger("1", "3")}, "main moves")

        def head(name: str, build) -> str:
            git("checkout", "-q", "-B", name, approved)
            build()
            return git("rev-parse", "HEAD")

        def smuggle() -> None:
            git("merge", "-q", "--no-ff", "--no-commit", "main")
            put({"b.txt": "b\nsmuggled\n"}, "Merge main")

        rows = [
            ("same", True, approved),
            ("merged", True, head("merged", lambda: git("merge", "-q", "--no-ff", "-m", "Merge main", "main"))),
            ("edited", False, head("edited", lambda: put({"b.txt": "b\nmore\n"}, "one more line"))),
            ("smuggled", False, head("smuggled", smuggle)),
            ("bot", False, head("bot", lambda: put({OTHER: json.dumps({"pragmas": 13}) + "\n"},
                                                   "ci: pin killed mutants", "--author", f"bot <{BOT}>"))),
        ]
        sys.path.insert(0, str(gate.parent))
        import budget_raise_gate as g
        owner = {"login": g.OWNER_LOGIN, "id": g.OWNER_ID, "type": g.OWNER_TYPE}
        pages = [[{"id": 1, "user": owner, "state": "APPROVED", "commit_id": approved, "body": "ok"}]]
        (Path(td) / "reviews.json").write_text(json.dumps(pages))
        git("fetch", "-q", "origin", "main")
        (stub / "gh").write_text(STUB.format(py=sys.executable))
        (stub / "gh").chmod(0o755)
        answers = train_and_tick(gate.parents[2], repo, Path(td), json.dumps(pages[0]),
                                 approved, {name: sha for name, _, sha in rows})
        env = {**env, "PATH": f"{stub}{os.pathsep}{env['PATH']}", "REVIEWS": str(Path(td) / "reviews.json")}
        owed = wrong = 0
        for name, want, sha in rows:
            r = subprocess.run([sys.executable, "-I", str(gate), "--base", base, "--head", sha, "--pr", "1"],
                               cwd=repo, env=env, capture_output=True, text=True)
            last = (r.stdout.strip().splitlines() or [r.stderr.strip()[-200:]])[-1]
            if r.returncode not in (0, 1) or not last.startswith(("PASS", "REFUSED")):
                print(f"{name}: the gate did not answer (rc {r.returncode}): {last}")
                return 2
            ok = r.returncode == 0
            owed += ok and want
            wrong += ok and not want
            print(f"{name}: {'accepted' if ok else 'refused'}")
        for name, want, ok in answers:
            owed += ok and want
            wrong += ok and not want
            print(f"{name}: {'accepted' if ok else 'refused'}")
        wants = [w for _, w, _ in rows] + [w for _, w, _ in answers]
        print(f"RESULT owed_accepted={owed} of={sum(wants)}")
        print(f"RESULT wrongly_accepted={wrong} of={len(wants) - sum(wants)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
