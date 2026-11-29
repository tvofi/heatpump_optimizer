# Review packet #3950
head: 02f40172573b0af653be63e46aaf26b2f8c8c943
base: b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=141095149594 success
arch-score / arch-score id=141179056801 success
arm id=141091573915 skipped
budget-raise-gate / budget-raise-gate id=141179048112 success
cancel-superseded id=141179061385 success
codeql id=141179033890 skipped
codeql / Analyze (actions) id=141179021892 success
codeql / Analyze (javascript-typescript) id=141179052105 success
codeql / Analyze (python) id=141179055854 success
gate id=141179006005 failure
governance id=141179038067 skipped
governance / env-matrix id=141179053451 success
governance / instrument-self-tests id=141179056502 success
governance / policy-docs id=141179047361 success
governance / record id=141179021607 skipped
governance / wave-script id=141179021519 success
hassfest id=141179006582 skipped
hassfest / hassfest id=141179051380 success
kernel-points id=141179042092 skipped
pr-contract id=141179006923 skipped
prelude id=141179043409 success
sweep-self id=141179271381 skipped
tests id=141179034979 skipped
tests / arch-instrument id=141179022285 success
tests / briefs id=141179057791 success
tests / browser id=141179023369 success
tests / ci-ratchet id=141182838231 skipped
tests / claims-autofix id=141182836994 in_progress
tests / closure-scope id=141179054826 success
tests / closures id=141179023048 success
tests / closures-autofix id=141179022742 skipped
tests / coverage id=141179022078 success
tests / coverage-ratchet id=141179022864 success
tests / fast (3.14, 1/4) id=141179021250 failure
tests / fast (3.14, 2/4) id=141179022023 success
tests / fast (3.14, 3/4) id=141179022425 success
tests / fast (3.14, 4/4) id=141179022713 success
tests / graders-head-copy id=141179022360 success
tests / lane-proofs id=141182837025 success
tests / mutation id=141179050719 success
tests / mutation-autofix id=141179022799 skipped
tests / mutation-pins id=141179022313 skipped
tests / nightly-ha id=141179022709 skipped
tests / nightly-status id=141179020363 failure
tests / replay id=141179022308 skipped
tests / typing id=141179022205 success
validate id=141179044100 skipped
validate / validate-hacs id=141179061593 success

## Refusals
none

## Advisories
required-wait: required context `gate` reads concluded failure at 02f40172573b0af653be63e46aaf26b2f8c8c943 in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub python3 dev/audit/harnesses/ci3885_drift_fork.py walk --count 60
             `dev/audit/harnesses/ci3885_drift_fork.py` is in the tree at this head
  ok         tests/env_drift.py --all 265e061f65e4
             `tests/env_drift.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)
             `tests/closure.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/env_drift.py --all
             `tests/env_drift.py` is in the tree at this head

FIGURES: 6 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/.github/workflows/tests.yml b/.github/workflows/tests.yml
index ee1e204456..62add0d5b3 100644
--- a/.github/workflows/tests.yml
+++ b/.github/workflows/tests.yml
@@ -389,7 +389,14 @@ jobs:
           && steps.drift.outputs.owns == 'true'
         env:
           PYTHONPATH: tests/hastub
-        run: echo "key=$(python tests/env_drift.py --cache-key "$GOLDEN_REF" --all)" >> "$GITHUB_OUTPUT"
+        # A fork at a light main commit (#3885) restores the entry the nearest
+        # recording push warmed: --cache-keys prints the ref's key, then those
+        # of the ancestors env_drift resolves it across, nearest first.
+        run: |
+          keys=$(python tests/env_drift.py --cache-keys "$GOLDEN_REF" --all) || keys=""
+          echo "key=$(head -n 1 <<< "$keys")" >> "$GITHUB_OUTPUT"
+          { echo "restore<<RESTORE_KEYS"; tail -n +2 <<< "$keys" | sed 's/^/drift-baseline-/'
+            echo "RESTORE_KEYS"; } >> "$GITHUB_OUTPUT"
 
       - name: Restore the drift baseline
         if: >-
@@ -402,6 +409,7 @@ jobs:
         with:
           path: ~/.cache/heatpump_optimizer/drift-baseline
           key: drift-baseline-${{ steps.driftkey.outputs.key }}
+          restore-keys: ${{ steps.driftkey.outputs.restore }}
 
       # Warm the cache for the PRs that fork from this main commit
       # (issue #94). A merge moves every open PR's merge-base at once, so
diff --git a/dev/audit/harnesses/ci3885_drift_fork.py b/dev/audit/harnesses/ci3885_drift_fork.py
new file mode 100644
index 0000000000..57f4346f23
--- /dev/null
+++ b/dev/audit/harnesses/ci3885_drift_fork.py
@@ -0,0 +1,145 @@
+#!/usr/bin/env python3
+"""#3885 carry 2: which fork points on main find a warmed drift baseline.
+
+    python3 dev/audit/harnesses/ci3885_drift_fork.py walk [--count 60] [--ref origin/main]
+    python3 dev/audit/harnesses/ci3885_drift_fork.py warm HEAVY_SHA CACHE_DIR
+
+`walk` classifies the last COUNT first-parent commits of REF. A commit
+RECORDED a baseline when its push ran tests/env_drift.py, which warms the
+entry under its own key: its first-parent diff is not light by
+tools/ci/prelude.py's `light`, or tests/env_drift.py's `capture_reaches` says
+the capture reads it. A pull request forked at a commit hits BEFORE the fix
+when that commit recorded (the lookup tried its key alone) and AFTER it when any
+commit `baseline_candidates` returns for it recorded (the keys it restores).
+Each commit is checked out in one detached scratch worktree so the walk's
+closures.json guard reads that commit's file; the closure rule itself is this
+checkout's (tests/closure.py and tests/closures.json at the head), and a push
+is approximated by its commit's first-parent diff (prelude.push_range reads
+the run list, which history does not keep). A nightly warms main's tip as well,
+which this count does not see: BEFORE is a lower bound on hits.
+Null control: a fork at a commit that recorded resolves to itself first, so
+its BEFORE and AFTER agree; `walk` refuses (exit 1) on one that does not.
+
+`warm` stores HEAVY_SHA's capture under the key this checkout's env_drift.py
+computes for it, in CACHE_DIR: the entry a recording push leaves, for the
+timed before/after run the PR body states.
+"""
+from __future__ import annotations
+
+import argparse
+import os
+import subprocess
+import sys
+import tempfile
+from pathlib import Path
+
+def repo_root(start):
+    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
+    from pathlib import Path
+    here = Path(start).resolve()
+    if here.is_file():
+        here = here.parent
+    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
+    for cand in (here, *here.parents):
+        if (cand / marker).is_file():
+            return cand
+    raise RuntimeError(f"no repository root above {start}")
+
+
+ROOT = repo_root(__file__)
+sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools" / "ci")]
+
+import env_drift  # noqa: E402
+import prelude  # noqa: E402
+
+
+def git(*args: str, cwd: Path = ROOT) -> str:
+    return subprocess.run(["git", *args], cwd=cwd, check=True,
+                          capture_output=True, text=True).stdout.strip()
+
+
+def own_diff(sha: str) -> list[str]:
+    return [f for f in git("diff", "--no-renames", "--name-only", f"{sha}^1", sha).split("\n") if f]
+
+
+def recorded(sha: str, memo: dict) -> bool:
+    if sha not in memo:
+        files = own_diff(sha)
+        memo[sha] = (not prelude.light(files)) or env_drift.capture_reaches(
+            files, env_drift._closures_at(str(ROOT), f"{sha}^1"))
+    return memo[sha]
+
+
+def walk(count: int, ref: str) -> int:
+    shas = git("rev-list", "--first-parent", f"--max-count={count}", ref).split()
+    memo: dict = {}
+    scratch = Path(tempfile.mkdtemp(prefix="drift_fork_"))
+    tree = scratch / "wt"
+    git("worktree", "add", "-q", "--detach", str(tree), shas[0])
+    before = after = light_forks = 0
+    broken = []
+    try:
+        for sha in shas:
+            git("checkout", "-q", "--detach", sha, cwd=tree)
+            cands = env_drift.baseline_candidates(str(tree), sha)
+            hit_before = recorded(sha, memo)
+            first = next((i for i, c in enumerate(cands) if recorded(c, memo)), None)
+            hit_after = first is not None
+            if hit_before and first != 0:
+                broken.append(sha)
+            light_forks += not hit_before
+            before += hit_before
+            after += hit_after
+            print(f"{sha[:12]} recorded={'yes' if hit_before else 'no '} "
+                  f"candidates={len(cands):2d} resolves_to="
+                  f"{cands[first][:12] if hit_after else '-':12s} "
+                  f"before={'hit ' if hit_before else 'miss'} after={'hit ' if hit_after else 'miss'}")
+    finally:
+        git("worktree", "remove", "--force", str(tree))
+    print(f"WALK {ref} last {len(shas)} first-parent commits: {light_forks} fork point(s) "
+          f"recorded no baseline; hits before {before}, after {after}")
+    if broken:
+        print(f"NULL CONTROL FAILED: recorded commit(s) not resolved to themselves: {broken}")
+        return 1
+    print(f"null control: every recorded commit ({before}) resolves to itself first")
+    return 0
+
+
+def warm(sha: str, directory: str) -> int:
+    scratch = Path(tempfile.mkdtemp(prefix="drift_warm_"))
+    tree = scratch / "wt"
+    git("worktree", "add", "-q", "--detach", str(tree), sha)
+    # Keyed before the capture, so an edit to env_drift.py while it runs
+    # cannot file it under a driver it was not taken with.
+    inputs = env_drift.cache_key_inputs(str(ROOT), sha, True)
+    try:
+        out = scratch / "capture.json"
+        env = {**os.environ, "PYTHONPATH": str(tree / "tests" / "hastub")}
+        subprocess.run([sys.executable, env_drift.__file__, "--capture", str(tree), str(out), "--all"],
+                       check=True, env=env)
+        key = env_drift.cache_key(inputs)
+        env_drift.cache_store(env_drift.cache_entry_path(directory, key), key, inputs, sha,
+                              out.read_text())
+        print(f"WARMED {sha[:12]} key {key[:16]} in {directory}")
+    finally:
+        git("worktree", "remove", "--force", str(tree))
+    return 0
+
+
+def main(argv: list[str]) -> int:
+    ap = argparse.ArgumentParser()
+    sub = ap.add_subparsers(dest="arm", required=True)
+    w = sub.add_parser("walk")
+    w.add_argument("--count", type=int, default=60)
+    w.add_argument("--ref", default="origin/main")
+    m = sub.add_parser("warm")
+    m.add_argument("sha")
+    m.add_argument("directory")
+    a = ap.parse_args(argv)
+    if a.arm == "walk":
+        return walk(a.count, a.ref)
+    return warm(git("rev-parse", a.sha), a.directory)
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/dev/programme/delivery/3950.md b/dev/programme/delivery/3950.md
new file mode 100644
index 0000000000..553568e670
--- /dev/null
+++ b/dev/programme/delivery/3950.md
@@ -0,0 +1 @@
+- [#3950](https://github.com/tvofi/heatpump_optimizer/pull/3950) — **open**, Drift baseline resolves to the nearest warmed first-parent ancestor (#3885 carry 2) (R11-OUTSIDE-CI-3885)
diff --git a/tests/closures.json b/tests/closures.json
index fa9e1ef83f..4f3c13e410 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -4749,6 +4749,7 @@
    "dev/audit/harnesses/ceiling_probe.py",
    "dev/audit/harnesses/ci-version-edit/pr_contract_shapes.py",
    "dev/audit/harnesses/ci-version-edit/recheck_stamp_forgery.py",
+   "dev/audit/harnesses/ci3885_drift_fork.py",
    "dev/audit/harnesses/ci3885_light.py",
    "dev/audit/harnesses/ci3885_queue.py",
    "dev/audit/harnesses/ci_script_seconds.py",
diff --git a/tests/entities.py b/tests/entities.py
index 38e04fd12b..df9308a615 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -44838,6 +44838,92 @@ R.check(
     (_csel_run.stdout + _csel_run.stderr)[-600:],
 )
 
+
+# #3885 carry 2: a pull request forked at a light main commit looks its drift
+# baseline up at the nearest first-parent ancestor the gate holds equal to it,
+# where a push recorded one, instead of capturing the fork point cold.
+_bl_repo = _tempfile.mkdtemp(prefix="bl_walk_")
+
+
+_bl_env = throwaway_git_init(_bl_repo, "-q")
+
+
+def _bl_git(*args):
+    return _subprocess.run(["git", *args], cwd=_bl_repo, env=_bl_env,
+                           check=True, capture_output=True, text=True).stdout.strip()
+
+
+def _bl_commit(path, text):
+    Path(_bl_repo, path).write_text(text)
+    _bl_git("add", path)
+    _bl_git("commit", "-qm", path)
+    return _bl_git("rev-parse", "HEAD")
+
+
+_bl_root = _bl_commit("core.py", "a = 1\n")
+_bl_heavy = _bl_commit("core.py", "a = 2\n")
+_bl_light1 = _bl_commit("notes.md", "one\n")
+_bl_light2 = _bl_commit("notes.md", "two\n")
+
+
+def _bl_reaches(files, base):
+    return "core.py" in files
+
+
+R.check(
+    "a light fork point resolves through its light ancestors to the heavy commit, nearest first (#3885)",
+    _env_drift.baseline_candidates(_bl_repo, _bl_light2, _bl_reaches)
+    == [_bl_light2, _bl_light1, _bl_heavy],
+    str(_env_drift.baseline_candidates(_bl_repo, _bl_light2, _bl_reaches)),
+)
+R.check(
+    "a heavy fork point resolves to itself alone, and the walk stops at its limit (#3885 null control)",
+    _env_drift.baseline_candidates(_bl_repo, _bl_heavy, _bl_reaches) == [_bl_heavy]
+    and _env_drift.baseline_candidates(_bl_repo, _bl_light2, _bl_reaches, limit=2)
+    == [_bl_light2, _bl_light1],
+    str(_env_drift.baseline_candidates(_bl_repo, _bl_heavy, _bl_reaches)),
+)
+Path(_bl_repo, "tests").mkdir()
+Path(_bl_repo, "tests", "closures.json").write_text(
+    json.dumps({"closures": {"tests/env_drift.py": ["notes.md"]}}))
+_bl_guarded = _env_drift.baseline_candidates(_bl_repo, _bl_light2, _bl_reaches)
+Path(_bl_repo, "tests", "closures.json").unlink()
+R.check(
+    "a checkout whose closure for env_drift differs from the fork point's never walks (#3885)",
+    _bl_guarded == [_bl_light2],
+    str(_bl_guarded),
+)
+_bl_inputs = _env_drift.cache_key_inputs(_bl_repo, _bl_light2, True)
+_bl_dir = _tempfile.mkdtemp(prefix="bl_cache_")
+_bl_heavy_inputs = _env_drift.cache_key_inputs(_bl_repo, _bl_heavy, True)
+_env_drift.cache_store(
+    _env_drift.cache_entry_path(_bl_dir, _env_drift.cache_key(_bl_heavy_inputs)),
+    _env_drift.cache_key(_bl_heavy_inputs), _bl_heavy_inputs, _bl_heavy, '{"s": 1}')
+_bl_hit = _env_drift.cache_resolve(
+    _bl_repo, _bl_dir, _bl_inputs, [_bl_light2, _bl_light1, _bl_heavy])
+_bl_miss = _env_drift.cache_resolve(_bl_repo, _bl_dir, _bl_inputs, [_bl_light2])
+R.check(
+    "the lookup takes the entry the heavy push warmed, under the key that push wrote; "
+    "the fork point alone misses and keeps its own key (#3885)",
+    _bl_hit[0] == _bl_heavy and _bl_hit[3] == {"s": 1}
+    and _bl_hit[1] == _bl_heavy_inputs
+    and _bl_miss[0] == _bl_light2 and _bl_miss[3] is None
+    and _bl_miss[2] == _env_drift.cache_key(_bl_inputs),
+    f"hit={_bl_hit[0][:12]} {_bl_hit[3]} miss={_bl_miss[0][:12]} {_bl_miss[4]}",
+)
+_bl_ed = set(json.loads(_closure.CLOSURES.read_text())["closures"]["tests/env_drift.py"])
+_bl_other = sorted(
+    _f for _c in json.loads(_closure.CLOSURES.read_text())["closures"].values()
+    for _f in _c if _f not in _bl_ed and not _closure.is_gate_file(_f)
+    and not _f.startswith("custom_components/"))
+R.check(
+    "the default rule is tests/closure.py's selection: a file outside the capture's closure "
+    "does not reach it, one inside does (#3885)",
+    bool(_bl_other) and not _env_drift.capture_reaches(_bl_other[:1])
+    and _env_drift.capture_reaches(["tests/golden/claimed_drift.txt"]),
+    f"outside={_bl_other[:1]}",
+)
+
 R.section("The tests/features.py freeze (R11-OWNER-FEATURES-SPLIT)")
 # tests/features.py is frozen in place: no new span, no line growth, and new
 # tests go to tests/features_<seam>.py, the seam its harness's module table
diff --git a/tests/env_drift.py b/tests/env_drift.py
index 633e79557f..66d6ec07ea 100644
--- a/tests/env_drift.py
+++ b/tests/env_drift.py
@@ -479,18 +479,11 @@ def cache_key_inputs(repo: str, ref_sha: str, everything: bool) -> dict:
     is worse than no cache, so the caller turns the cache off instead.
     """
     driver = os.path.abspath(__file__)
-    tree = subprocess.run(
-        ["git", "rev-parse", f"{ref_sha}^{{tree}}"],
-        cwd=repo, capture_output=True, text=True, check=True,
-    ).stdout.strip()
-    if not tree:
-        raise ValueError(f"{ref_sha} has no tree")
     return {
         "cache_format": CACHE_FORMAT,
         "mode": "all" if everything else "sensitive",
         "sensitive": list(SENSITIVE),
-        "baseline_commit": ref_sha,
-        "baseline_tree": tree,
+        **_baseline_identity(repo, ref_sha),
         "driver_sha256": _sha256_file(driver),
         "interpreter": {
             "executable": os.path.realpath(sys.executable),
@@ -513,6 +506,99 @@ def cache_key_inputs(repo: str, ref_sha: str, everything: bool) -> dict:
     }
 
 
+def _baseline_identity(repo: str, sha: str) -> dict:
+    """The two key components naming the baseline commit; raises on a missing tree."""
+    tree = subprocess.run(
+        ["git", "rev-parse", f"{sha}^{{tree}}"],
+        cwd=repo, capture_output=True, text=True, check=True,
+    ).stdout.strip()
+    if not tree:
+        raise ValueError(f"{sha} has no tree")
+    return {"baseline_commit": sha, "baseline_tree": tree}
+
+
+#: actions/cache takes at most ten keys in one restore (the key and nine
+#: restore-keys), so a baseline resolves across at most this many commits.
+BASELINE_KEYS_MAX = 10
+#: This script's name in tests/closures.json.
+DRIFT_SELF = "tests/env_drift.py"
+
+
+def capture_reaches(files: list[str], base: dict | None = None) -> bool:
+    """Whether tests/closure.py's own selection runs this script for `files`,
+    `base` the closures of the commit they are changed from, as run.sh passes.
+
+    False is the gate's claim that a capture cannot read any of them: the rule
+    that stood this script down on the light push (#3885) that changed them,
+    so its capture was never taken and never warmed.
+    """
+    import closure  # beside this script; imported only on the cache path
+
+    plan = closure.select(files, base)
+    return plan["mode"] != "scoped" or DRIFT_SELF in plan["run"]
+
+
+def _closures_at(repo: str, sha: str) -> dict | None:
+    shown = subprocess.run(["git", "show", f"{sha}:tests/closures.json"],
+                           cwd=repo, capture_output=True, text=True)
+    try:
+        return json.loads(shown.stdout)["closures"] if shown.returncode == 0 else None
+    except (ValueError, KeyError, TypeError):
+        return None
+
+
+def baseline_candidates(repo: str, ref_sha: str, reaches=capture_reaches,
+                        limit: int = BASELINE_KEYS_MAX) -> list[str]:
+    """`ref_sha`, then each first-parent ancestor whose capture the gate holds
+    equal to its own -- no file changed between them is one `reaches` says the
+    capture reads -- nearest first. A pull request forked at a light main
+    commit thereby finds the baseline the nearest recording push warmed.
+
+    The walk ends at the first ancestor that fails, at `limit` commits, and on
+    any git error. A checkout whose closure for this script differs from
+    `ref_sha`'s never starts it: the default `reaches` reads the checkout's.
+    """
+    out = [ref_sha]
+
+    def git(*args: str) -> subprocess.CompletedProcess:
+        return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True)
+
+    try:
+        here = json.loads(pathlib.Path(repo, "tests", "closures.json").read_text())["closures"]
+    except (OSError, ValueError, KeyError, TypeError):
+        here = None
+    there = _closures_at(repo, ref_sha)
+    if (here or {}).get(DRIFT_SELF) != (there or {}).get(DRIFT_SELF):
+        return out
+    chain = git("rev-list", "--first-parent", f"--max-count={limit}", ref_sha)
+    if chain.returncode != 0:
+        return out
+    for sha in chain.stdout.split()[1:]:
+        changed = git("diff", "--no-renames", "--name-only", sha, ref_sha)
+        files = changed.stdout.split("\n") if changed.returncode == 0 else None
+        files = [f for f in files or () if f]
+        if changed.returncode != 0 or files and reaches(files, _closures_at(repo, sha)):
+            break
+        out.append(sha)
+    return out
+
+
+def cache_resolve(repo: str, directory: str, inputs: dict,
+                  candidates: list[str]) -> tuple[str, dict, str, dict | None, str]:
+    """(commit, key inputs, key, payloads, '') for the nearest candidate whose
+    entry loads, every component but the baseline's own the same as `inputs`;
+    when none does, `inputs`' own (commit, inputs, key, None, why not)."""
+    why_first = ""
+    for sha in candidates:
+        at = {**inputs, **_baseline_identity(repo, sha)}
+        key = cache_key(at)
+        payloads, why_not = cache_load(cache_entry_path(directory, key), key)
+        if payloads is not None:
+            return sha, at, key, payloads, ""
+        why_first = why_first or why_not
+    return inputs["baseline_commit"], inputs, cache_key(inputs), None, why_first
+
+
 def _canonical(value) -> str:
     return json.dumps(value, sort_keys=True, separators=(",", ":"), default=str)
 
@@ -2806,7 +2892,7 @@ def main() -> int:
         rest = sys.argv[2:]
         return check_fixtures(repo, rest[0] if rest else None)
 
-    if len(sys.argv) >= 2 and sys.argv[1] == "--cache-key":
+    if len(sys.argv) >= 2 and sys.argv[1] in ("--cache-key", "--cache-keys"):
         # Print the key a run with these arguments would look up, and
         # nothing else. CI uses it to key actions/cache; a human uses it to
         # see why two runs did or did not share a baseline. It is the same
@@ -2818,7 +2904,13 @@ def main() -> int:
         if ref_sha is None:
             print(f"cannot resolve {ref}", file=sys.stderr)
             return 1
-        print(cache_key(cache_key_inputs(repo, ref_sha, "--all" in sys.argv[2:])))
+        inputs = cache_key_inputs(repo, ref_sha, "--all" in sys.argv[2:])
+        # `--cache-keys`: one key per line for each commit a lookup resolves
+        # the ref across (baseline_candidates), nearest first, so CI can pass
+        # the rest as restore-keys.
+        shas = baseline_candidates(repo, ref_sha) if sys.argv[1] == "--cache-keys" else [ref_sha]
+        for sha in shas:
+            print(cache_key({**inputs, **_baseline_identity(repo, sha)}))
         return 0
 
     if len(sys.argv) >= 2 and sys.argv[1] == "--drop-inherited":
@@ -2952,9 +3044,14 @@ def main() -> int:
         else:
             try:
                 key_inputs = cache_key_inputs(repo, ref_sha, everything)
-                key = cache_key(key_inputs)
+                hit_sha, hit_inputs, hit_key, cached_baseline, why_not = cache_resolve(
+                    repo, directory, key_inputs, baseline_candidates(repo, ref_sha))
+                # A hit is read under the key it was written with; a miss
+                # keeps the ref's own, under which the capture is stored.
+                if cached_baseline is not None:
+                    key_inputs = hit_inputs
+                key = hit_key
                 entry_path = cache_entry_path(directory, key)
-                cached_baseline, why_not = cache_load(entry_path, key)
             except Exception as err:  # noqa: BLE001 - never fail the gate for a cache
                 print(f"DRIFT BASELINE CACHE OFF: could not build a key "
                       f"({err.__class__.__name__}: {err}); capturing from scratch")

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
