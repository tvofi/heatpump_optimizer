# Review packet #4020
head: 80700066c16bbd9bddd8cfa32ffb8c73aad2d32a
base: 7c9ffb609dca0d08ff50bc2afd0d00a5429cce8c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143842913737 success
arch-score / arch-score id=143897218919 success
arm id=143832131560 skipped
budget-raise-gate / budget-raise-gate id=143897219970 success
cancel-superseded id=143897218162 success
codeql id=143897219852 skipped
codeql / Analyze (actions) id=143835611128 success
codeql / Analyze (javascript-typescript) id=143835611199 success
codeql / Analyze (python) id=143835611106 success
gate id=143897218978 queued
governance id=143897219624 skipped
governance / env-matrix id=143835611301 success
governance / instrument-self-tests id=143835611219 success
governance / policy-docs id=143835611334 success
governance / record id=143835613495 skipped
governance / wave-script id=143835611253 success
hassfest id=143897219953 skipped
hassfest / hassfest id=143835611231 success
kernel-points id=143897219209 skipped
pr-contract id=143897220385 skipped
pr-contract / pr-contract id=143886931380 success
prelude id=143897217702 success
sweep-self id=143894095895 skipped
tests id=143897220070 skipped
tests / arch-instrument id=143849157634 success
tests / briefs id=143835611171 success
tests / browser id=143849157652 success
tests / ci-ratchet id=143878601432 skipped
tests / claims-autofix id=143877615944 skipped
tests / closure-scope id=143835611010 success
tests / closures id=143849157663 success
tests / closures-autofix id=143878600279 skipped
tests / coverage id=143849157719 success
tests / coverage-ratchet id=143872358457 success
tests / fast (3.14, 1/3) id=143849157694 success
tests / fast (3.14, 2/3) id=143849157788 success
tests / fast (3.14, 3/3) id=143849157875 success
tests / graders-head-copy id=143872358500 success
tests / lane-proofs id=143881318227 success
tests / mutation id=143835611098 success
tests / mutation-autofix id=143848900648 skipped
tests / mutation-pins id=143848901226 skipped
tests / nightly-ha id=143849160263 skipped
tests / nightly-status id=143835611190 failure
tests / replay id=143849160281 skipped
tests / typing id=143849157686 success
validate id=143897218943 skipped
validate / validate-hacs id=143835611338 success

## Refusals
none

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/audit/seat/mutant_run.py --self-test
             `tools/audit/seat/mutant_run.py` is in the tree at this head
  ok         node tools/policy/policy_lint.mjs --budgets
             `tools/policy/policy_lint.mjs` is in the tree at this head
  ok         python3 tests/closure.py select --diff 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc
             `tests/closure.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head

FIGURES: 4 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/governance/roles/designer.md b/dev/governance/roles/designer.md
index 79d3e3e46a..fd93bd35fb 100644
--- a/dev/governance/roles/designer.md
+++ b/dev/governance/roles/designer.md
@@ -25,16 +25,16 @@ merges. Time box: 1 h of seat time for L, 2 h for XL.
 4. **List the alternatives**, at least one, each with the reason it lost in
    terms of the code (coupling, call count, state ownership), never taste.
 5. **Enumerate the sibling sites** by a command, as `fixer.md` step 8 asks of
-   the fix: cover each, or say why one is out of scope.
+   the fix: cover each, or say why one is out of scope. A function the note
+   reuses or calls anew is traced to its tail (every state it reads), and the
+   class checks over its seam (`bugclasses.json`) run on that call.
 6. **Plan the evidence, by file**: `fixer.md` steps 2–4's failing test,
    finder's harness, null control, moving goldens with their claim file, and
    the mutation proof's target lines.
 7. **Name the hot files and serial position** the roster's `after` edges need,
    and every carry this group owes or receives. A change set that adds what a
    pinned grader in a restoring job must register names its p1/p2 split
-   (`fixer.md`). A hint, test or edge case for the fixer goes in the note's
-   "Notes for the fixer" section as a carried observation, in `carry_audit.py`'s
-   grammar (`design-review.md`).
+   (`fixer.md`). Fixer hints go under "Notes for the fixer" (`design-review.md`).
 8. **Write it as the group's architect note**, extended, at `design/<group>`:
    one file, at most two pages, every path resolvable by `brief_lint.mjs`.
    Write no production code. A spike that proves a shape may be committed on
@@ -50,8 +50,7 @@ changes behaviour no finding names. Report and stop; never design around
 it.
 
 **A note, not a stop:** a finding with no finder harness.
-- **Owner-reported** (R10-SCORES, R10-UX-HEALTH, R10-HEAT-METER; often a private
-  diagnostics bundle): quote the owner's report as the evidence, name in step 6
+- **Owner-reported**: quote the owner's report as the evidence, name in step 6
   the synthetic fixture and failing test the fixer builds, record "no finder
   harness: owner report", and carry on.
 - **Judge-verified without a committed harness**: name the judge's re-run as
diff --git a/dev/governance/roles/fixer.md b/dev/governance/roles/fixer.md
index 70de06e34b..37c093090e 100644
--- a/dev/governance/roles/fixer.md
+++ b/dev/governance/roles/fixer.md
@@ -11,8 +11,7 @@ past the handoff, do not wait. Rotate to a fresh context between stages (rca,
 fix, handoff) through refs, never mid-task, by ~150 k tokens (S, M), ~300 k (L, XL).
 
 1. **Never touch `VERSION`, the manifest version or the `RELEASE_NOTES.md`
-   heading** (`CLAUDE.md` rule 4). The rule is keyed on the manifest's
-   `version` field, not the file; the command is `prepr.sh` step 5's.
+   heading** (`CLAUDE.md` rule 4; `prepr.sh` refuses it).
 2. **Failing test first**, importing the production symbol (a test that
    re-implements a formula pins nothing; `tests/README.md`). Record the
    mutation proof in the PR body: delete the fix's production line(s), run
@@ -238,7 +237,9 @@ fix, handoff) through refs, never mid-task, by ~150 k tokens (S, M), ~300 k (L,
       architecture; a production diff also takes sound score gains in code it
       touches, dS in `## Figures`;
     - a group's architect note (`orchestrator.md` section 5) followed; a departure is raised, not made;
-      one step 14 forces is made, then raised.
+      one step 14 forces is made, then raised. A test or acceptance ordering two
+      solves' scores (priced never above unpriced) holds by construction only on a
+      convex solve: elsewhere measure the order before building.
 
     Cost is no reason to take the worse fix; the preamble's scope still binds,
     and a fix not sound within it stops and asks the orchestrator. An
diff --git a/dev/programme/delivery/4020.md b/dev/programme/delivery/4020.md
new file mode 100644
index 0000000000..15f1458797
--- /dev/null
+++ b/dev/programme/delivery/4020.md
@@ -0,0 +1 @@
+- [#4020](https://github.com/tvofi/heatpump_optimizer/pull/4020) — **open**, R11-CARRY-FIXER-CONTRACT-p2: carries (R11-CARRY-FIXER-CONTRACT)
diff --git a/tools/audit/seat/mutant_run.py b/tools/audit/seat/mutant_run.py
index 64b80ae94e..a9ce6df28a 100644
--- a/tools/audit/seat/mutant_run.py
+++ b/tools/audit/seat/mutant_run.py
@@ -21,6 +21,9 @@ command that reaches it needs `--in-place`: the mutant is written into the
 working tree under `dev/audit/harnesses/mutant_guard.py`, which refuses a
 target that differs from HEAD and restores it under SIGTERM, SIGINT and exit.
 Under either mode a signal kills the running command's process group first.
+Each write, restore and signal deletes the target's cached `.pyc`: `python3 -I`
+ignores PYTHONDONTWRITEBYTECODE, and an equal-size edit inside the second a
+`.pyc` is validated on runs the previous run's code (R11-CARRY-FIXER-CONTRACT).
 
 FORK CAP (R10-MUTANT-RUN-FORKCAP). The command runs in its own session; its family (session, process group, every process
 carrying the run's MUTANT_RUN_TOKEN, and every descendant of the driver, which is a child
@@ -305,6 +308,8 @@ class Workspace:
         def on_signal(signum, frame):
             for p, token, skip, root in _child:
                 _kill_family(p.pid, token, skip, root)
+            for rel in self.rels:  # before the guard restores: no command is left to cache the mutant again
+                _drop_bytecode(self.path(rel))
             self.close()
             h = prev[signum]
             if callable(h):
@@ -328,9 +333,19 @@ class Workspace:
         orig = target.read_bytes()
         try:
             target.write_text(text, encoding="utf-8")
+            _drop_bytecode(target)
             return run_cmd(run, self.dir, timeout)
         finally:
             target.write_bytes(orig)
+            _drop_bytecode(target)
+
+
+def _drop_bytecode(target: Path) -> None:
+    """Delete every cached `.pyc` of `target`. A command run as `python3 -I` ignores PYTHONDONTWRITEBYTECODE
+    and caches each import; a `.pyc` is validated on its source's size and mtime in whole seconds, so an
+    equal-size edit written within the second of the last run would execute the last run's code."""
+    for pyc in (target.parent / "__pycache__").glob(target.stem + ".*.pyc"):
+        pyc.unlink()  # the glob lists only files that exist, and no command is running
 
 
 # --- spec mode -------------------------------------------------------------
@@ -648,6 +663,13 @@ def f(x):
     print(os.sep)
     return kept
 '''
+TWIN = "A = 1\nB = 1\n"
+TWIN_PINNED = ("import os, sys\n"
+               "here = os.path.dirname(os.path.abspath(__file__))\n"
+               "os.utime(os.path.join(here, 'twin.py'), (0, 0))  # every run inside one mtime second, as on a fast host\n"
+               "sys.path.insert(0, here)\n"
+               "import twin\n"
+               "sys.exit(twin.A != 1)\n")
 SHR = 'def g(x):\n    a = 1; b = 2\n    if x: y = 1\n    c = 3  # note\n    return a\n'
 STM_PINNED = "from stm import f\nassert f(3) == 6\n"
 LOOSE = "from lib import clamp\nassert clamp(3, 0, 5) == 3\n"
@@ -806,7 +828,7 @@ def _self_test() -> int:
         env = throwaway_git_init(repo, "-q", "-b", "main")
         g = lambda *a: subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, env=env)  # noqa: E731
         for name, body in (("lib.py", LIB), ("check_pinned.py", PINNED), ("check_loose.py", LOOSE),
-                           ("check_norm.py", NORM_PINNED)):
+                           ("check_norm.py", NORM_PINNED), ("twin.py", TWIN), ("check_twin.py", TWIN_PINNED)):
             (repo / name).write_text(body)
         (repo / "dev" / "audit" / "harnesses").mkdir(parents=True)
         shutil.copy(ROOT / "dev" / "audit" / "harnesses" / "mutant_guard.py", repo / "dev/audit/harnesses/mutant_guard.py")
@@ -867,6 +889,16 @@ def _self_test() -> int:
         check("spec: the file is restored between mutants (the second, an equivalent edit, SURVIVES)",
               out.splitlines() == ["SURVIVED NULL", "KILLED ret_hi", "SURVIVED no_edit_equiv"])
 
+        # `python3 -I` writes bytecode whatever the environment says; equal-size mutants inside one mtime second
+        # (the lib.py mutant runs twin.py restored, so it reads the restored file's bytecode, not a_off's)
+        write_spec([{"name": "a_off", "file": "twin.py", "old": "A = 1", "new": "A = 2"},
+                    {"name": "lib_equiv", "file": "lib.py", "old": "    return x\n", "new": "    return x  # same\n"},
+                    {"name": "b_off", "file": "twin.py", "old": "B = 1", "new": "B = 2"}])
+        rc, out, _ = drive("--spec", str(spec), "--cmd", "python3 -I check_twin.py")
+        check("spec: under `python3 -I` each equal-size mutant, and each file it restores, runs its own code, "
+              "not the last run's cached bytecode",
+              rc == 0 and out.splitlines() == ["SURVIVED NULL", "KILLED a_off", "SURVIVED lib_equiv", "SURVIVED b_off"])
+
         # a kill mid-run
         write_spec([bad])
         flag = tmp / "running.flag"
@@ -887,6 +919,21 @@ def _self_test() -> int:
             check(f"SIGTERM mid-mutant ({mode}): the running command was killed with the driver", _gone(flag.read_text()))
             flag.unlink(missing_ok=True)
 
+        # a kill mid-mutant in place leaves no cached bytecode of the mutant beside the restored file
+        hang_twin = tmp / "hang_twin.py"
+        hang_twin.write_text("import os, pathlib, sys, time\n"
+                             "os.utime('twin.py', (0, 0)); sys.path.insert(0, os.getcwd()); import twin\n"
+                             f"if twin.A == 2: pathlib.Path({str(flag)!r}).write_text(str(os.getpid())); time.sleep(60)\n")
+        write_spec([{"name": "a_off", "file": "twin.py", "old": "A = 1", "new": "A = 2"}])
+        rc, out, err = drive("--spec", str(spec), "--cmd", f"python3 -I {hang_twin}", "--in-place",
+                             sig=signal.SIGTERM, watch=flag.exists)
+        after = subprocess.run(["python3", "-I", "check_twin.py"], cwd=str(repo), capture_output=True).returncode
+        check("SIGTERM mid-mutant (--in-place): the restored file runs as itself, not as the mutant's cached bytecode",
+              rc == 143 and flag.exists() and after == 0)  # the flag: the mutant was imported, so cached
+        shutil.rmtree(repo / "__pycache__", ignore_errors=True)
+        flag.unlink(missing_ok=True)
+        write_spec([bad])
+
         # a hung mutant is a kill, and its process group goes with it
         pidf = tmp / "hung.pid"
         hang = ("python3 -c \"import pathlib, time\n"

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
