# Review packet #4234
head: f95fec92c06d5ec1a8c37bc3758b82ad8ab24889
base: dc0facbae733e874449a7733d8f349964c8c68a0

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
CodeQL id=150660112881 success
arch-score id=150656896946 skipped
arch-score / arch-score id=150652162522 success
budget-raise-gate / budget-raise-gate id=150656895132 success
cancel-superseded id=150717560773 queued
codeql id=150656896443 skipped
codeql / Analyze (actions) id=150652162498 success
codeql / Analyze (javascript-typescript) id=150652162491 success
codeql / Analyze (python) id=150652162420 success
gate id=150690167551 success
governance id=150656896279 skipped
governance / env-matrix id=150652162526 success
governance / instrument-self-tests id=150652162519 success
governance / policy-docs id=150652162799 success
governance / record id=150652163693 skipped
governance / wave-script id=150652162465 success
hassfest id=150656896959 skipped
hassfest / hassfest id=150652162401 success
kernel-points id=150656896740 skipped
pr-contract id=150659859403 skipped
pr-contract / pr-contract id=150686638500 success
prelude id=150717560520 queued
sweep-self id=150692365453 skipped
tests id=150656896572 skipped
tests / arch-instrument id=150659505995 success
tests / briefs id=150652162436 success
tests / browser id=150659506050 success
tests / ci-ratchet id=150686639089 skipped
tests / claims-autofix id=150677355179 skipped
tests / closure-scope id=150652162646 success
tests / closures id=150659506137 success
tests / closures-autofix id=150686639987 skipped
tests / coverage id=150659506186 success
tests / coverage-ratchet id=150672766180 success
tests / fast (3.14, 1/4) id=150659506082 success
tests / fast (3.14, 2/4) id=150659506085 success
tests / fast (3.14, 3/4) id=150659506048 success
tests / fast (3.14, 4/4) id=150659506031 success
tests / graders-head-copy id=150672766154 success
tests / lane-proofs id=150682351842 success
tests / mutation id=150652162452 success
tests / mutation-autofix id=150655571231 skipped
tests / mutation-pins id=150655571111 skipped
tests / nightly-ha id=150659507595 skipped
tests / nightly-status id=150652162494 success
tests / replay id=150659507893 skipped
tests / typing id=150659505983 success
validate id=150656896831 skipped
validate / validate-hacs id=150652162392 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4234's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item 7916d6b7: dismissed:a commit would break the job's own automerge guard
CARRY-AUDIT: 1 finding item(s): 1 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head f95fec92c06d5ec1a8c37bc3758b82ad8ab24889
             `tools/audit/seat/selftest_absorb.py` is in the tree at this head
  ok         tests/features_cycle.py
             `tests/features_cycle.py` is in the tree at this head
  unverified git diff 9e752a42 f95fec92c06d
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified git diff --quiet
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

FIGURES: 2 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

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
