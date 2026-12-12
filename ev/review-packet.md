# Review packet #4234
head: f95fec92c06d5ec1a8c37bc3758b82ad8ab24889
base: dc0facbae733e874449a7733d8f349964c8c68a0

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
cancel-superseded id=150646687989 queued
prelude id=150646688087 queued

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4234's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head f95fec92c06d5ec1a8c37bc3758b82ad8ab24889
             `tools/audit/seat/selftest_absorb.py` is in the tree at this head

FIGURES: 1 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (the reviewed head 50fb5520ef79024ee176194ed618c190716d9165 is not an ancestor of f95fec92c06d5ec1a8c37bc3758b82ad8ab24889, so its delta is no later round's)

## Three-dot diff
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 79944c0e4a..5bd485f7f9 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -5795,6 +5795,7 @@
     "dev/audit/harnesses/r10_hotfix_ci_critpath_4",
     "dev/audit/harnesses/r10_mutant_skip",
     "dev/audit/harnesses/r10_rca_ci_critpath_3",
+    "dev/audit/harnesses/r11_seam_docs",
     "dev/audit/rca",
     "dev/audit/rca/1985",
     "dev/audit/rca/2028",
@@ -5804,6 +5805,7 @@
     "dev/audit/rca/gate-scoping",
     "dev/audit/rca/harness-friction",
     "dev/audit/rca/headmoved",
+    "dev/audit/rca/instrument-selftest-main-red",
     "dev/audit/rca/merge-subject-class-open",
     "dev/audit/rca/mutation-survivor",
     "dev/audit/rca/owed-unactioned",
@@ -6629,6 +6631,7 @@
     "tests/mutation_ledger/killed_by/grid_fee.py",
     "tests/mutation_ledger/killed_by/heat_curve.py",
     "tests/mutation_ledger/killed_by/heat_energy.py",
+    "tests/mutation_ledger/killed_by/heat_price.py",
     "tests/mutation_ledger/killed_by/inputs.py",
     "tests/mutation_ledger/killed_by/issues.py",
     "tests/mutation_ledger/killed_by/learner_progress.py",
@@ -7357,12 +7360,21 @@
   "gantt-drift": {
    "run_sha": "166a86552d93555728edf76ea5296105cfd058e20150f8cc1dcd4d417cf9f209",
    "files": [
-    "tools/audit/seat/gantt_drift.py"
+    "tools/audit/seat/gantt_drift.py",
+    "tools/audit/seat/owed_watch.py",
+    "tools/audit/seat/roster_lib.py",
+    "tools/audit/seat/sweep_gantt.py",
+    "tools/audit/seat/topic_grammar.py"
    ],
    "probes": [
-    "."
+    ".",
+    "tools",
+    "tools/audit",
+    "tools/audit/seat"
+   ],
+   "dirs": [
+    "tools/audit/seat"
    ],
-   "dirs": [],
    "index": false,
    "objects": false,
    "git": []
@@ -9484,6 +9496,7 @@
     "dev/audit/harnesses/r10_hotfix_ci_critpath_4/.gitattributes",
     "dev/audit/harnesses/r10_mutant_skip/.gitattributes",
     "dev/audit/harnesses/r10_rca_ci_critpath_3/.gitattributes",
+    "dev/audit/harnesses/r11_seam_docs/.gitattributes",
     "dev/audit/rca/.gitattributes",
     "dev/audit/rca/1985/.gitattributes",
     "dev/audit/rca/2028/.gitattributes",
@@ -9493,6 +9506,7 @@
     "dev/audit/rca/gate-scoping/.gitattributes",
     "dev/audit/rca/harness-friction/.gitattributes",
     "dev/audit/rca/headmoved/.gitattributes",
+    "dev/audit/rca/instrument-selftest-main-red/.gitattributes",
     "dev/audit/rca/merge-subject-class-open/.gitattributes",
     "dev/audit/rca/mutation-survivor/.gitattributes",
     "dev/audit/rca/owed-unactioned/.gitattributes",
@@ -10868,6 +10882,7 @@
     "dev/audit/harnesses/r10_hotfix_ci_critpath_4",
     "dev/audit/harnesses/r10_mutant_skip",
     "dev/audit/harnesses/r10_rca_ci_critpath_3",
+    "dev/audit/harnesses/r11_seam_docs",
     "dev/audit/rca",
     "dev/audit/rca/1985",
     "dev/audit/rca/2028",
@@ -10877,6 +10892,7 @@
     "dev/audit/rca/gate-scoping",
     "dev/audit/rca/harness-friction",
     "dev/audit/rca/headmoved",
+    "dev/audit/rca/instrument-selftest-main-red",
     "dev/audit/rca/merge-subject-class-open",
     "dev/audit/rca/mutation-survivor",
     "dev/audit/rca/owed-unactioned",
@@ -11702,6 +11718,7 @@
     "tests/mutation_ledger/killed_by/grid_fee.py",
     "tests/mutation_ledger/killed_by/heat_curve.py",
     "tests/mutation_ledger/killed_by/heat_energy.py",
+    "tests/mutation_ledger/killed_by/heat_price.py",
     "tests/mutation_ledger/killed_by/inputs.py",
     "tests/mutation_ledger/killed_by/issues.py",
     "tests/mutation_ledger/killed_by/learner_progress.py",
@@ -12269,6 +12286,7 @@
     "custom_components/heatpump_optimizer/grid_fee.py",
     "custom_components/heatpump_optimizer/heat_curve.py",
     "custom_components/heatpump_optimizer/heat_energy.py",
+    "custom_components/heatpump_optimizer/heat_price.py",
     "custom_components/heatpump_optimizer/inputs.py",
     "custom_components/heatpump_optimizer/issues.py",
     "custom_components/heatpump_optimizer/learner_progress.py",
@@ -13087,6 +13105,7 @@
     "tests/mutation_ledger/killed_by/grid_fee.py",
     "tests/mutation_ledger/killed_by/heat_curve.py",
     "tests/mutation_ledger/killed_by/heat_energy.py",
+    "tests/mutation_ledger/killed_by/heat_price.py",
     "tests/mutation_ledger/killed_by/inputs.py",
     "tests/mutation_ledger/killed_by/issues.py",
     "tests/mutation_ledger/killed_by/learner_progress.py",
@@ -13934,6 +13953,7 @@
     "tests/mutation_ledger/killed_by/grid_fee.py/.gitattributes",
     "tests/mutation_ledger/killed_by/heat_curve.py/.gitattributes",
     "tests/mutation_ledger/killed_by/heat_energy.py/.gitattributes",
+    "tests/mutation_ledger/killed_by/heat_price.py/.gitattributes",
     "tests/mutation_ledger/killed_by/inputs.py/.gitattributes",
     "tests/mutation_ledger/killed_by/issues.py/.gitattributes",
     "tests/mutation_ledger/killed_by/learner_progress.py/.gitattributes",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
