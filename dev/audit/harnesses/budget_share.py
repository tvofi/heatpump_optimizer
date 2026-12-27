#!/usr/bin/env python3
"""Carry 3 of R11-CARRY-MERGE-TRAIN (design figure M1): of the pull requests
merged in a range, how many the train's admission routes serial, and how many
for the budget class alone. Of those, count how many change only
tests/structure_budgets.json with no cap up -- the entries
`Train.structure_measured` lets join a batch.

RULE. Per first-parent merge commit M in <from>..<to> whose subject starts
`Merge pull request #`, the PR's own files are `git diff --name-only
merge-base(M^1, M^2) M^2`. Its graders are `merge_fastpath.grader_specs` over
the workflows at M^1. Classes come from `merge_fastpath.file_class(f, graders)`
with nothing measured, as `Train.admit` called it before carry 3. Serial: any
class. Budget-only: the class set is exactly {budget}. Structure-only: the
budget files are exactly tests/structure_budgets.json and
`budget_raise_gate.raises_between` over the PR (merge base to M^2) reads no
raise. The bot-head route needs the API and is not counted: a bot-head entry
with no file class is outside every count here.

NULL CONTROL. `--self-test` classifies a planted file set per row: a lowered
structure cap is structure-only, a raised one and a second budget file are
budget-only but not structure-only, a workflow change beside the budget is
not budget-only.

Usage: budget_share.py <repo-dir> <from-rev> <to-rev> | --self-test
"""
import json
import subprocess
import sys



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
sys.path[:0] = [str(ROOT / "tools/audit"), str(ROOT / "tools/policy")]
import merge_fastpath  # noqa: E402
import budget_raise_gate  # noqa: E402

SB = "tests/structure_budgets.json"


def classify(files, graders, raises) -> str:
    """'batch', 'serial', 'budget-only' or 'structure-only' for one PR."""
    cls = {c for f in files if (c := merge_fastpath.file_class(f, graders))}
    if not cls:
        return "batch"
    if cls != {"budget"}:
        return "serial"
    budgets = [f for f in files if f.endswith("_budgets.json")]
    return "structure-only" if budgets == [SB] and not raises else "budget-only"


def main(argv) -> int:
    if argv[:1] == ["--self-test"]:
        g = []
        rows = [(["a.py", SB], [], "structure-only"), (["a.py", SB], ["x up"], "budget-only"),
                ([SB, "tests/x_budgets.json"], [], "budget-only"), ([SB, ".github/w.yml"], [], "serial"),
                (["a.py"], [], "batch")]
        ok = all(classify(f, g, r) == want for f, r, want in rows)
        print(f"self-test: {'ok' if ok else 'FAIL'} over {len(rows)} planted rows")
        return 0 if ok else 1
    repo, lo, hi = argv

    def git(*a):
        return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout

    merges = [ln.split(" ", 1) for ln in git("log", "--first-parent", "--format=%H %s", f"{lo}..{hi}").splitlines()
              if ln.split(" ", 1)[1].startswith("Merge pull request #")]
    count = {"batch": 0, "serial": 0, "budget-only": 0, "structure-only": 0}
    names = {"budget-only": [], "structure-only": []}
    for m, subj in merges:
        p1, p2 = f"{m}^1", f"{m}^2"
        mb = git("merge-base", p1, p2).strip()
        files = git("diff", "--no-renames", "--name-only", mb, p2).split()
        graders = merge_fastpath.grader_specs(merge_fastpath.workflow_texts(p1, git))
        raises = []
        if SB in files:
            trees = {}

            def ls(sha):
                trees[sha] = set(git("ls-tree", "-r", "--name-only", sha).splitlines())
                return sorted(trees[sha])

            def show(sha, path):
                return git("show", f"{sha}:{path}") if path in trees[sha] else None
            raises = budget_raise_gate.raises_between(mb, git("rev-parse", p2).strip(), ls, show)[1]
        c = classify(files, graders, raises)
        count[c] += 1
        if c in names:
            names[c].append(subj.split()[3])
    serial = count["serial"] + count["budget-only"] + count["structure-only"]
    print(f"PR merges {lo}..{hi[:10]}: {len(merges)}")
    print(f"serial by file class: {serial}")
    print(f"serial for the budget class alone: {count['budget-only'] + count['structure-only']}")
    print(f"of those, only {SB} with no cap up: {count['structure-only']} {' '.join(names['structure-only'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
