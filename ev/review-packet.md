# Review packet #4230
head: 1b2adc434730fb364ef09d6796db1a5265de1619
base: 3fe682eb283976047bcb9c9900f2a87886bb389a

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
arch-score / arch-score id=149493960031 queued
budget-raise-gate / budget-raise-gate id=149493959933 queued
cancel-superseded id=149490236411 queued
codeql id=149493963239 skipped
governance id=149493962639 skipped
hassfest id=149493963082 skipped
kernel-points id=149493963251 skipped
prelude id=149490236030 success
tests id=149493964085 skipped
validate id=149493962269 skipped

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4230's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 513331e0b9f0bf7a4113aa37904115286b43f188 --workdir <D>
             `tests/closure.py` is in the tree at this head
  ok         tests/closure.py changes the gate itself
             `tests/closure.py` is in the tree at this head
  ok         python3 tests/mutation_table.py --pin-killed --base origin/main
             `tests/mutation_table.py` is in the tree at this head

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
diff --git a/dev/programme/delivery/4230.md b/dev/programme/delivery/4230.md
new file mode 100644
index 0000000000..39c76bb6eb
--- /dev/null
+++ b/dev/programme/delivery/4230.md
@@ -0,0 +1 @@
+- [#4230](https://github.com/tvofi/heatpump_optimizer/pull/4230) — **open**, R11-HOTFIX-CLOSURES-VERIFY-EIGHT: verify_eight.py joins tests/entities.py's recorded closure (R11-HOTFIX-CLOSURES-VERIFY-EIGHT)
diff --git a/tests/closure.py b/tests/closure.py
index e1e29af702..08dd96bdcd 100644
--- a/tests/closure.py
+++ b/tests/closure.py
@@ -657,6 +657,11 @@ INERT_EXCEPT = (
     # owed_unactioned's reader (the cap line, the design-review line), so that self-test reads it;
     # ci_predict's self-test-reads arm names it UNDER-SCOPED. Same route as owed_watch.py.
     "tools/audit/seat/owed_unactioned.py",
+    # R11-HOTFIX-CLOSURES-VERIFY-EIGHT: tests/entities.py parses verify_eight.py's `worker`
+    # to pin that it mutates early_cutoff.py only through source_swapped (0cd09e404c), so
+    # every run reads it. inert_reads alone left it UNDER-SCOPED: `check` compares a
+    # recording against the closure list only. Same route as owed_watch.py.
+    "tools/audit/seat/verify_eight.py",
     # R11-INSTR-head-readiness part E: the tick imports open_driver.py at load (`odrv`), so that
     # self-test reads it; ci_predict's self-test-reads arm names it UNDER-SCOPED, at the merge base
     # too. Same route as owed_watch.py.
diff --git a/tests/closures.json b/tests/closures.json
index f10c26a52f..24868ca05f 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -2651,6 +2651,7 @@
    "tools/audit/seat/state_docs.py",
    "tools/audit/seat/tmp_paths.py",
    "tools/audit/seat/topic_grammar.py",
+   "tools/audit/seat/verify_eight.py",
    "tools/audit/text_ledger.py",
    "tools/ci/alert_list.py",
    "tools/ci/codescan_wait.py",
@@ -6042,7 +6043,6 @@
    "tools/audit/seat/topic_grammar.py",
    "tools/audit/seat/unread.py",
    "tools/audit/seat/verdict_audit.py",
-   "tools/audit/seat/verify_eight.py",
    "tools/policy/budget_raise_gate.py",
    "tools/policy/figure_lint.mjs",
    "tools/policy/fixtures/policy-rot/prepr/raise/bare-payments.md",
@@ -7820,7 +7820,7 @@
    "seconds": 67.5
   },
   "tests/entities.py": {
-   "rc": 1,
+   "rc": 0,
    "seconds": 2481.5
   },
   "tests/env_drift.py": {

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
