#!/usr/bin/env python3
"""The objects objective.json's `objects` globs list at two shas, and which an evaluation grades.

Usage: python3 -I dev/audit/rounds/round12/evaluation/objects_delta.py --repo . --graded SHA --head SHA [--eval PATH]

Each sha's objects are read the way tools/audit/check_scopes.py reads them (its own `object_globs` and
`match` over `git ls-tree -r` at that sha, with objective.json as committed at that sha), so this never
re-implements the glob rule. Prints the two counts, whether the evaluation's `objects` equal the graded
set, the added and removed objects, and the objects present at both whose blob changed between the shas.
Reads only; writes nothing.
"""
import argparse, json, subprocess, sys
from pathlib import Path


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], check=True, capture_output=True, text=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--graded", required=True)
    ap.add_argument("--head", required=True)
    ap.add_argument("--eval", default="dev/audit/yardstick/round12/EVALUATION.json")
    a = ap.parse_args()
    sys.path.insert(0, str(Path(a.repo).resolve() / "tools" / "audit"))
    import check_scopes as cs  # noqa: E402  (the glob rule is check_scopes.py's)

    def objs(ref):
        spec = json.loads(git(a.repo, "show", f"{ref}:{cs.OBJECTIVE}"))
        tree = set(git(a.repo, "ls-tree", "-r", "--name-only", ref).split())
        return set(cs.match(tree, cs.object_globs(spec)))

    g, h = objs(a.graded), objs(a.head)
    graded = set(json.load(open(Path(a.repo) / a.eval))["objects"])
    same_spec = git(a.repo, "rev-parse", f"{a.graded}:{cs.OBJECTIVE}") == git(a.repo, "rev-parse", f"{a.head}:{cs.OBJECTIVE}")
    changed = sorted(f for f in g & h if git(a.repo, "rev-parse", f"{a.graded}:{f}") != git(a.repo, "rev-parse", f"{a.head}:{f}"))
    print(f"OBJECTS graded_sha={len(g)} head_sha={len(h)} evaluation={len(graded)} evaluation_equals_graded={graded == g} "
          f"objective_json_unchanged={same_spec}")
    print("ADDED " + (" ".join(sorted(h - g)) or "-"))
    print("REMOVED " + (" ".join(sorted(g - h)) or "-"))
    print(f"CHANGED {len(changed)} " + (" ".join(changed) or "-"))


if __name__ == "__main__":
    main()
