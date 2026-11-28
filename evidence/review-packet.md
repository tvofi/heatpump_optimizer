# Review packet #3953
head: 8f186f9034f162b5c86c8e81c06f108a6f51ec09
base: b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=141116032503 success
arch-score / arch-score id=141115999416 success
arm id=141115704120 skipped
budget-raise-gate / budget-raise-gate id=141115999396 success
cancel-superseded id=141115707268 success
codeql id=141116000619 skipped
codeql / Analyze (actions) id=141115977072 success
codeql / Analyze (javascript-typescript) id=141115977029 success
codeql / Analyze (python) id=141115977061 success
gate id=141116640684 failure
governance id=141116001154 skipped
governance / env-matrix id=141115977102 in_progress
governance / instrument-self-tests id=141115977089 in_progress
governance / policy-docs id=141115977087 success
governance / record id=141115978031 skipped
governance / wave-script id=141115977110 success
hassfest id=141116000963 skipped
hassfest / hassfest id=141115976877 success
kernel-points id=141116000173 skipped
pr-contract id=141116642024 skipped
prelude id=141115707037 success
sweep-self id=141116896043 skipped
tests id=141116000538 skipped
tests / arch-instrument id=141116249363 in_progress
tests / briefs id=141115976935 success
tests / browser id=141116249336 success
tests / closure-scope id=141115976952 success
tests / closures id=141116249357 in_progress
tests / coverage id=141116249387 in_progress
tests / fast (3.14, 1/4) id=141116249354 in_progress
tests / fast (3.14, 2/4) id=141116249393 in_progress
tests / fast (3.14, 3/4) id=141116249410 in_progress
tests / fast (3.14, 4/4) id=141116249407 in_progress
tests / mutation id=141115976911 success
tests / mutation-autofix id=141116209827 skipped
tests / mutation-pins id=141116209444 skipped
tests / nightly-ha id=141116250826 skipped
tests / nightly-status id=141115976984 failure
tests / replay id=141116250741 skipped
tests / typing id=141116249339 success
validate id=141116000757 skipped
validate / validate-hacs id=141115976889 success

## Refusals
introduced-red: unreadable: head governance / instrument-self-tests job 141115977089: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

## Advisories
required-wait: required context `gate` reads concluded failure at 8f186f9034f162b5c86c8e81c06f108a6f51ec09 in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
NOTE body item e9ba0eac: R11-SELFTEST-SCOPE-P3: R11-SELFTEST-SCOPE-P3 resolved on origin/handoff/audit-r11-roster
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 dev/audit/harnesses/selftest_table_once.py 33b1e089 a59a1b0d
             `dev/audit/harnesses/selftest_table_once.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/selftest_table_once.py a59a1b0d a59a1b0d
             `dev/audit/harnesses/selftest_table_once.py` is in the tree at this head
  ok         tools/pr/prepr.sh
             `tools/pr/prepr.sh` is in the tree at this head
  ok         time python3 -I tools/ci/selftest_scope.py precheck --base a59a1b0d...
             `tools/ci/selftest_scope.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff a59a1b0d
             `tests/closure.py` is in the tree at this head
  ok         tools/ci/selftest_scope.py changes the gate itself
             `tools/ci/selftest_scope.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff a59a1b0d
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 -I tools/ci/selftest_scope.py --self-test
             `tools/ci/selftest_scope.py` is in the tree at this head
  ok         python3 -I tools/ci/selftest_scope.py static
             `tools/ci/selftest_scope.py` is in the tree at this head

FIGURES: 10 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/audit/harnesses/selftest_table_once.py b/dev/audit/harnesses/selftest_table_once.py
new file mode 100644
index 0000000000..eacc1deca2
--- /dev/null
+++ b/dev/audit/harnesses/selftest_table_once.py
@@ -0,0 +1,77 @@
+#!/usr/bin/env python3
+"""R11-SELFTEST-SCOPE-P3: does the self-test table's generator write each read once?
+
+    python3 dev/audit/harnesses/selftest_table_once.py TABLE_COMMIT [MODULE_COMMIT]
+
+Drives the record path of `tools/ci/selftest_scope.py` as MODULE_COMMIT has it
+(default HEAD): over the table committed at TABLE_COMMIT, every step's `D/**`
+probe is re-measured as D's tracked files one by one (a trace probes files,
+never a directory whole), unioned over the committed entry by `union_entry`,
+and written by `write_table` against TABLE_COMMIT's tracked tree, in a detached
+worktree. Prints the number of items the written table lists more than once.
+Main's table at 33b1e089 held 13 such items (#3551 removed them by its union).
+"""
+import importlib.util
+import json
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
+MODULE = "tools/ci/selftest_scope.py"
+
+
+def git(*args: str, cwd: Path = ROOT) -> str:
+    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout
+
+
+def doubled(table_rev: str, module_rev: str) -> int:
+    with tempfile.TemporaryDirectory() as d:
+        wt = Path(d) / "wt"
+        git("worktree", "add", "-q", "--detach", str(wt), table_rev)
+        try:
+            (Path(d) / "m.py").write_text(git("show", f"{module_rev}:{MODULE}"))
+            spec = importlib.util.spec_from_file_location("selftest_scope_at_rev", Path(d) / "m.py")
+            m = importlib.util.module_from_spec(spec)
+            spec.loader.exec_module(m)
+            table = m.parse_table(git("show", f"{table_rev}:{m.TABLE}"))
+            tracked, _ = m._tracked(wt)
+            entries = {}
+            for sid, e in table["steps"].items():
+                e = {k: (sorted(set(v)) if isinstance(v, list) else v) for k, v in e.items()}
+                whole = [p[:-3] for p in e.get("probes", ()) if p.endswith("/**")]
+                measured = {**e, "probes": sorted(f for f in tracked for w in whole if f.startswith(w + "/"))}
+                entries[sid] = m.union_entry(e, measured)
+            out = Path(d) / "table.json"
+            m.write_table(out, entries, wt)
+            steps = json.loads(out.read_text())["steps"]
+            return sum(len(v) - len(set(v)) for e in steps.values() for v in e.values() if isinstance(v, list))
+        finally:
+            git("worktree", "remove", "--force", str(wt))
+
+
+def main(argv: list[str]) -> int:
+    if not 1 <= len(argv) <= 2:
+        print(__doc__, file=sys.stderr)
+        return 2
+    table_rev, module_rev = argv[0], argv[1] if len(argv) > 1 else "HEAD"
+    print(f"table {table_rev}, module {module_rev}: RESULT doubled={doubled(table_rev, module_rev)}")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/dev/programme/delivery/3953.md b/dev/programme/delivery/3953.md
new file mode 100644
index 0000000000..973b9da670
--- /dev/null
+++ b/dev/programme/delivery/3953.md
@@ -0,0 +1 @@
+- [#3953](https://github.com/tvofi/heatpump_optimizer/pull/3953) — **open**, Self-test scope table: write each read once, canonical repo_root walk (R11-SELFTEST-SCOPE-P3)
diff --git a/tests/closures.json b/tests/closures.json
index fa9e1ef83f..5310709558 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -5076,6 +5076,7 @@
    "dev/audit/harnesses/roster_queue_stale_lint.py",
    "dev/audit/harnesses/sav_reasons_booking.py",
    "dev/audit/harnesses/scale_writer_seams.py",
+   "dev/audit/harnesses/selftest_table_once.py",
    "dev/audit/harnesses/silent_peer_waits.py",
    "dev/audit/harnesses/solve_inputs_parity.py",
    "dev/audit/harnesses/start_counter_edges.py",
diff --git a/tools/ci/selftest_scope.py b/tools/ci/selftest_scope.py
index 49fcb2dea6..5b09795505 100644
--- a/tools/ci/selftest_scope.py
+++ b/tools/ci/selftest_scope.py
@@ -108,6 +108,7 @@ import shutil
 import subprocess
 import sys
 import tempfile
+import threading
 import time
 from pathlib import Path
 
@@ -321,7 +322,7 @@ def compact_probes(probes: set[str], dirs: set[str], tracked: set[str]) -> list[
     delete under one selects the step anyway), then collapsed like files."""
     keep = {p for p in probes if not p.endswith("/**")
             and not any(a in dirs for a in _ancestors(p))}
-    return sorted(collapse(keep, tracked) + [p for p in probes if p.endswith("/**")])
+    return sorted(set(collapse(keep, tracked)) | {p for p in probes if p.endswith("/**")})
 
 
 def _ancestors(path: str) -> list[str]:
@@ -924,25 +925,46 @@ def touched_steps(changes: list[tuple[str, str]], table: dict | None, steps: lis
 SKIP_RC = 3     # prepr.sh's convention for a check this host cannot run
 
 
-def base_drift(root: Path, base: str, refuse: list[str], want: list[str]) -> set[str]:
-    """The refusals of `refuse` the merge base's own tree draws too, each
-    printed as a note: main's drift step reads them already, so they are the
-    selftest-absorb beat row's to absorb (tools/audit/seat/selftest_absorb.py),
-    never a branch's to pay (the step-replay rule
-    of tools/pr/ci_predict.py: a red at both ends is not the diff's). Only the
-    refused steps are traced again, at the merge base, against its table."""
+def base_trace(root: Path, base: str, want: list[str]):
+    """Start tracing the steps of `want` the merge base gates, in a scratch
+    clone of that commit, beside the head's own trace, and return the call
+    that waits for it: (merge base, its steps, its table, its measurement),
+    or None where there is no merge base or it is HEAD. A trace waits on
+    the step far more than it computes, so the two runs share the wall clock
+    a serial base trace would add after every refusal the head draws."""
     def git(*args: str) -> str | None:
         r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
         return r.stdout if r.returncode == 0 else None
     mb = (git("merge-base", base, "HEAD") or "").strip()
-    was = job_steps(git("show", f"{mb}:{WORKFLOW}") or "") if mb else []
-    hit = {i for i in gated_ids(was) if i in want and any(f" step {i}: " in r for r in refuse)}
-    if not hit or mb == (git("rev-parse", "HEAD") or "").strip():
+    if not mb or mb == (git("rev-parse", "HEAD") or "").strip():
+        return lambda: None
+    was = job_steps(git("show", f"{mb}:{WORKFLOW}") or "")
+    hit = {i for i in gated_ids(was) if i in want}
+    print(f"selftest_scope precheck: tracing {sorted(hit)} at the merge base {mb[:12]} beside the head",
+          flush=True)
+    got: dict = {}
+    worker = threading.Thread(target=lambda: got.update(m=trace_steps(root, was, hit, mb)[0]), daemon=True)
+    worker.start()
+
+    def wait():
+        worker.join()
+        return mb, was, parse_table(git("show", f"{mb}:{TABLE}")), got.get("m", {})
+    return wait
+
+
+def base_drift(refuse: list[str], pending) -> set[str]:
+    """The refusals of `refuse` the merge base's own tree draws too, each
+    printed as a note: main's drift step reads them already, so they are the
+    selftest-absorb beat row's to absorb (tools/audit/seat/selftest_absorb.py),
+    never a branch's to pay (the step-replay rule
+    of tools/pr/ci_predict.py: a red at both ends is not the diff's). Graded
+    over the merge base's trace `pending` (`base_trace`) and its own table."""
+    based = pending()
+    if based is None or not refuse:
         return set()
-    print(f"selftest_scope precheck: {len(refuse)} refusal(s) at the head; tracing {sorted(hit)} "
-          f"at the merge base {mb[:12]}", flush=True)
-    measured, _, _ = trace_steps(root, was, hit, mb)
-    shared = set(drift(parse_table(git("show", f"{mb}:{TABLE}")), measured, was, hit)[0]) & set(refuse)
+    mb, was, table, measured = based
+    hit = {i for i in gated_ids(was) if i in measured and any(f" step {i}: " in r for r in refuse)}
+    shared = set(drift(table, measured, was, hit)[0]) & set(refuse) if hit else set()
     for line in sorted(shared):
         print(f"  note: the merge base draws it too, main's to absorb: {line}")
     return shared
@@ -970,9 +992,10 @@ def precheck(root: Path, base: str) -> int:
         print(f"selftest_scope precheck: skip, {len(want)} step(s) untraced {want}: no strace here, "
               f"or this run is itself traced; main's drift step is the detector")
         return SKIP_RC
+    pending = base_trace(root, base, want)   # one trace of the merge base for all of them
     measured, broken, failed = trace_steps(root, steps, set(want))
     refuse = drift(table, measured, steps, set(want))[0]
-    shared = base_drift(root, base, refuse, want)   # one trace of the merge base for all of them
+    shared = base_drift(refuse, pending)
     refuse = broken + [r for r in refuse if r not in shared]
     for line in refuse:
         print(f"  {line}")
@@ -1013,8 +1036,11 @@ def retired_paths(root: Path) -> list[str]:
 
 
 def write_table(out: Path, entries: dict[str, dict], root: Path = ROOT) -> None:
+    """The table, each read of a step written once: files and probes compacted,
+    the other list kinds sorted and unique."""
     tracked, _ = _tracked(root)
-    entries = {k: {**v, "files": collapse(set(v["files"]), tracked),
+    entries = {k: {**v, **{x: sorted(set(v.get(x, ()))) for x in LIST_KINDS},
+                   "files": collapse(set(v["files"]), tracked),
                    "probes": compact_probes(set(v["probes"]), set(v["dirs"]), tracked)}
                for k, v in entries.items()}
     out.write_text(json.dumps({"_comment": TABLE_COMMENT, "workflow": WORKFLOW, "job": JOB,
@@ -1528,7 +1554,29 @@ def self_test(wrapper: Path = ROOT / WRAPPER, workflow: Path = ROOT / WORKFLOW)
        collapse({"a/x", "a/y", "c/z"}, {"a/x", "a/y", "c/z"}) == ["a/**", "c/z"])
     ck("compact_probes drops a probe under a listed directory and keeps the rest",
        compact_probes({"d/p", "e/p", "f/**"}, {"d"}, {"e/q"}) == ["e/p", "f/**"])
+    ck("compact_probes writes a directory it collapses to once when the recording already names it whole "
+       "(null control: the collapse to a directory not named is still made)",
+       compact_probes({"g/x", "g/y", "g/**"}, set(), {"g/x", "g/y"}) == ["g/**"]
+       and compact_probes({"g/x", "g/y"}, set(), {"g/x", "g/y"}) == ["g/**"])
     ck("an undecodable escape is kept as written", _unescape("\\x4") == "\\x4")
+    # The generator writes each read once (#3551's 13 duplicates came from
+    # compact_probes): read back from the table write_table wrote.
+    with tempfile.TemporaryDirectory() as td, throwaway_git_environ():
+        wt = Path(os.path.realpath(td))
+        env = throwaway_git_init(wt, "-q")
+        for f in ("g/x", "g/y"):
+            (wt / f).parent.mkdir(parents=True, exist_ok=True)
+            (wt / f).write_text("1\n")
+        subprocess.run(["git", "add", "-A"], cwd=wt, env=env, check=True)
+        (wt / TABLE).parent.mkdir(parents=True)
+        write_table(wt / TABLE, {"a": {"run_sha": "s", "files": ["t/a.py"], "probes": ["g/x", "g/y", "g/**"],
+                                       "dirs": ["d", "d"], "git": ["log", "log"], "index": False,
+                                       "objects": False}}, wt)
+        lists = {k: v for k, v in json.loads((wt / TABLE).read_text())["steps"]["a"].items()
+                 if isinstance(v, list)}
+        ck("write_table lists each read of a step once in every list kind, read back from the written table",
+           sorted(lists) == sorted(LIST_KINDS) and all(v == sorted(set(v)) for v in lists.values())
+           and lists["probes"] == ["g/**"] and lists["dirs"] == ["d"] and lists["git"] == ["log"])
     with tempfile.TemporaryDirectory() as td:
         p = Path(td) / "t.json"
         p.write_text(json.dumps({"steps": {"a": {"files": []}}}))
@@ -2225,7 +2273,7 @@ def self_test(wrapper: Path = ROOT / WRAPPER, workflow: Path = ROOT / WORKFLOW)
         asked: list = []
         real = {k: globals()[k] for k in ("drift", "base_drift")}
         globals()["drift"] = lambda *a, **k: (["UNDER-SCOPED step a: one", "UNDER-SCOPED step a: two"], [])
-        globals()["base_drift"] = lambda r, b, refuse, want: asked.append(list(refuse)) or {"UNDER-SCOPED step a: one"}
+        globals()["base_drift"] = lambda refuse, pending: asked.append(list(refuse)) or {"UNDER-SCOPED step a: one"}
         try:
             rc_o, out_o = under(scripted, "", "precheck", "--base", pbase)
         finally:
@@ -2252,6 +2300,40 @@ def self_test(wrapper: Path = ROOT / WRAPPER, workflow: Path = ROOT / WORKFLOW)
            "unmeasured, a skip (rc 3) naming it, never a pass (the working tree's uncommitted script ran)",
            rc_f == SKIP_RC and "skip, 1 step(s) ['a'] exited non-zero" in out_f
            and "1 step(s) traced ['a'], 0 refusal(s)" in out_f)
+        # The merge base's trace runs beside the head's: each tree's step marks
+        # a rendezvous and waits for the other's mark, so a base traced after
+        # the head leaves the head's step alone at it (null control: the same
+        # step run once, alone, meets nobody).
+        rv = pr.parent / "rendezvous"
+        meet = ('mkdir -p "$RV"; : > "$RV/$(git rev-parse HEAD)"; n=0\n'
+                'while [ "$(ls "$RV" | wc -l)" -lt 2 ] && [ $n -lt 100 ]; do sleep 0.05; n=$((n+1)); done\n'
+                '[ "$(ls "$RV" | wc -l)" -lt 2 ] || : > "$RV.met.$(git rev-parse HEAD)"\n')
+        (pr / "tools/x/run.sh").write_text(meet)
+        pgit("commit", "-qam", "a step that waits to meet the other tree's")
+        rv_base = pgit("rev-parse", "HEAD")
+        (pr / "tools/x/run.sh").write_text(meet + "# touched\n")
+        pgit("commit", "-qam", "the waiting step's script changes")
+        os.environ["RV"] = str(rv)
+        try:
+            under(scripted, "", "precheck", "--base", rv_base)
+            met = sorted(x.name for x in pr.parent.glob("rendezvous.met.*"))
+            shutil.rmtree(rv, ignore_errors=True)
+            for x in pr.parent.glob("rendezvous.met.*"):
+                x.unlink()
+            was_bt = globals()["base_trace"]
+            globals()["base_trace"] = lambda r, b, w: (lambda: None)
+            try:
+                rc_alone, out_alone = under(scripted, "", "precheck", "--base", rv_base)
+            finally:
+                globals()["base_trace"] = was_bt
+            alone = sorted(x.name for x in pr.parent.glob("rendezvous.met.*"))
+        finally:
+            del os.environ["RV"]
+            shutil.rmtree(rv, ignore_errors=True)
+        ck("precheck: the merge base's trace runs beside the head's, both trees' steps meeting at a rendezvous "
+           f"(met {met}; null control: the head's step traced alone meets nobody, {alone})",
+           len(met) == 2 and alone == [] and "1 step(s) traced ['a']" in out_alone)
+        pgit("checkout", "-q", gained)
         (pr / TABLE).write_bytes(before)
         if shutil.which("strace") is None or _traced():
             print("  skip precheck under the real tracer: no strace here, or this run is itself traced")

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
