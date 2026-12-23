# Review packet #4840
head: 7befffc4e142e6b591edacee09330d0a9929ff1e
base: 7aaeca63f4714c93fc586e68efb0b3bde8ec762a

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
arch-score id=158448592509 skipped
budget-raise-gate id=158448594374 skipped
cancel-superseded id=158448340819 cancelled
codeql id=158448592704 skipped
gate id=158448596326 cancelled
governance id=158448593099 skipped
hassfest id=158448594329 skipped
kernel-points id=158448593156 skipped
pr-contract id=158448594400 skipped
prelude id=158448341337 cancelled
sweep-self id=158448596144 cancelled
tests id=158448592498 skipped
validate id=158448592487 skipped

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4840's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
required-red: required context `gate` concluded failure at 7befffc4e142e6b591edacee09330d0a9929ff1e (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4840's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
NOTE body item f4c5e66b: dismissed:the owner R12-GOV-merge-integrity is a round-12 group, on no roster this audit reads, so its marker cannot resolve here
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
FIGURES: 0 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/.github/workflows/governance.yml b/.github/workflows/governance.yml
index 40ae776945..4e9b006e1a 100644
--- a/.github/workflows/governance.yml
+++ b/.github/workflows/governance.yml
@@ -68,10 +68,11 @@ permissions:
 jobs:
   policy-docs:
     runs-on: ubuntu-latest
-    # The field-coverage step alone runs about three minutes when a listed input
-    # changed (dev/audit/rca/R10-RCA-FAMILY-POLICY-DOCS-TIMEOUT.md); 5 was the
-    # budget of the linter this job started as.
-    timeout-minutes: 10
+    # The field-coverage step alone ran 370.6 s (6m 10.6s) on #4834's run
+    # (job 158028547696, 9m 47s in all; a listed input changed), past the 5-minute
+    # follow-up trigger in dev/audit/rca/R10-RCA-FAMILY-POLICY-DOCS-TIMEOUT.md
+    # (was 5 -> 10).
+    timeout-minutes: 20
     steps:
       - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
         with:
diff --git a/.github/workflows/tests.yml b/.github/workflows/tests.yml
index af0c07c36a..7d0221f3d8 100644
--- a/.github/workflows/tests.yml
+++ b/.github/workflows/tests.yml
@@ -1672,7 +1672,7 @@ jobs:
     # cannot redden this job on a missing artifact.
     if: ${{ !cancelled() && github.event_name == 'pull_request' }}
     runs-on: ubuntu-latest
-    timeout-minutes: 10
+    timeout-minutes: 20
     env:
       HPO_JOB_GRADES: nothing
     steps:
@@ -2160,7 +2160,10 @@ jobs:
     # re-derived case says, and its derivation fails closed to `full`.
     if: ${{ !cancelled() }}
     runs-on: ubuntu-latest
-    timeout-minutes: 100
+    # A full re-record finishes in up to 99.0 min (job 157209464706), and six
+    # were cut at 100 on 2026-12-22/23, 5 to 11 min short by their unrecorded
+    # scripts: 111 min projected, and 39 min over it for a slower runner.
+    timeout-minutes: 150
     # actions: read for the C2 consume step's artifact lookup below (the
     # batch proof's recordings are found BY NAME through the API); contents
     # stays at the workflow floor.
diff --git a/dev/programme/delivery/4840.md b/dev/programme/delivery/4840.md
new file mode 100644
index 0000000000..14f6f01faf
--- /dev/null
+++ b/dev/programme/delivery/4840.md
@@ -0,0 +1 @@
+- [#4840](https://github.com/tvofi/heatpump_optimizer/pull/4840) — **open**, ci: raise graders-head-copy and policy-docs timeout-minutes from 10 to 20 (R12-OWNER-CI-GRADERS-TIMEOUT)
diff --git a/tests/entities.py b/tests/entities.py
index 383e6c7e93..0837507284 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -25775,6 +25775,14 @@ R.check(
     "request (R1 #2131), never the serial SUM a --single loop pays and "
     "never a second, dispatch-only derivation path",
 )
+# A floor, not the value: under the longest full re-record projected on
+# 2026-12-23 (111.3 min, #4840) the job is cut and the required gate reddens.
+_CLOSURES_CAP = _yaml.safe_load(_TESTS_YML)["jobs"]["closures"].get("timeout-minutes")
+R.check(
+    "the closures job's limit clears its longest projected re-record",
+    isinstance(_CLOSURES_CAP, int) and _CLOSURES_CAP >= 112,
+    f"timeout-minutes={_CLOSURES_CAP!r}, want 112 or more",
+)
 # Round-9 C1: the FULL arm plans through the same planner, over a recording
 # set derived from the tree (`lane-plan --all-scripts`), not a hard-coded
 # lane layout. A `rec tests/...` line in derive_closures.sh is the layout
@@ -34952,7 +34960,7 @@ _PT_JOB_CANON = _yaml.safe_load(r'''
 needs: [coverage]
 if: ${{ !cancelled() && github.event_name == 'pull_request' }}
 runs-on: ubuntu-latest
-timeout-minutes: 10
+timeout-minutes: 20
 env:
   HPO_JOB_GRADES: nothing
 steps:

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
