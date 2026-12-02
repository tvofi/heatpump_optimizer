# Review packet #4028
head: ead95deaced3aac35336ff7745475f220bb82c21
base: 5b5d86ff383a44e8cb40b7a95c56aad619d40c66

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
arch-score id=143750754636 skipped
arch-score / arch-score id=143748635248 cancelled
arm id=143745201593 skipped
budget-raise-gate id=143750753621 skipped
budget-raise-gate / budget-raise-gate id=143748635399 cancelled
cancel-superseded id=143745217038 cancelled
codeql id=143750755017 skipped
codeql / Analyze (actions) id=143748635186 cancelled
codeql / Analyze (javascript-typescript) id=143748635649 cancelled
codeql / Analyze (python) id=143748635197 cancelled
gate id=143750757646 cancelled
governance id=143750754823 skipped
governance / env-matrix id=143748635181 cancelled
governance / instrument-self-tests id=143748635203 cancelled
governance / policy-docs id=143748635394 cancelled
governance / record id=143748637648 skipped
governance / wave-script id=143748635580 cancelled
hassfest id=143750754083 skipped
hassfest / hassfest id=143748634978 cancelled
kernel-points id=143750754855 skipped
pr-contract id=143750755349 skipped
prelude id=143745216609 cancelled
sweep-self id=143750758495 cancelled
tests id=143750753922 skipped
tests / arch-instrument id=143749430696 cancelled
tests / briefs id=143748635052 cancelled
tests / browser id=143749431684 cancelled
tests / ci-ratchet id=143749433404 cancelled
tests / claims-autofix id=143749432910 cancelled
tests / closure-scope id=143748634912 cancelled
tests / closures id=143749431033 cancelled
tests / closures-autofix id=143749433916 cancelled
tests / coverage id=143749429904 cancelled
tests / coverage-ratchet id=143749432488 cancelled
tests / fast (${{ matrix.python-version }}${{ ((matrix.shard && format(', {0}', matrix.shard)) || '') }}) id=143749431129 cancelled
tests / graders-head-copy id=143749432157 cancelled
tests / lane-proofs id=143749432682 cancelled
tests / mutation id=143748634983 cancelled
tests / mutation-autofix id=143749432869 cancelled
tests / mutation-pins id=143749432065 cancelled
tests / nightly-ha id=143749430732 cancelled
tests / nightly-status id=143748635158 cancelled
tests / replay id=143749430921 cancelled
tests / typing id=143749430657 cancelled
validate id=143750754829 skipped
validate / validate-hacs id=143748634996 cancelled

## Refusals
moved-head: the pull request's head is b3b4c343b209e7124a4ed0303ffdb319ae0fd06a, not the dispatched ead95deaced3aac35336ff7745475f220bb82c21
head-note: ## Head does not name the dispatched head ead95deaced3aac35336ff7745475f220bb82c21 -- repair: the body's ## Head must name ead95deaced3aac35336ff7745475f220bb82c21; `tools/audit/seat/update_pr.sh record/autofix - <body-file>` (PR branch record/autofix)
red-unanswered: concluded red check `arch-score / arch-score` is not named in ## Red checks
red-unanswered: concluded red check `budget-raise-gate / budget-raise-gate` is not named in ## Red checks
red-unanswered: concluded red check `codeql / Analyze (actions)` is not named in ## Red checks
red-unanswered: concluded red check `codeql / Analyze (javascript-typescript)` is not named in ## Red checks
red-unanswered: concluded red check `codeql / Analyze (python)` is not named in ## Red checks
red-unanswered: concluded red check `gate` is not named in ## Red checks
red-unanswered: concluded red check `governance / env-matrix` is not named in ## Red checks
red-unanswered: concluded red check `governance / policy-docs` is not named in ## Red checks
red-unanswered: concluded red check `governance / wave-script` is not named in ## Red checks
red-unanswered: concluded red check `hassfest / hassfest` is not named in ## Red checks
red-unanswered: concluded red check `tests / arch-instrument` is not named in ## Red checks
red-unanswered: concluded red check `tests / briefs` is not named in ## Red checks
red-unanswered: concluded red check `tests / browser` is not named in ## Red checks
red-unanswered: concluded red check `tests / closure-scope` is not named in ## Red checks
red-unanswered: concluded red check `tests / closures` is not named in ## Red checks
red-unanswered: concluded red check `tests / coverage` is not named in ## Red checks
red-unanswered: concluded red check `tests / coverage-ratchet` is not named in ## Red checks
red-unanswered: concluded red check `tests / mutation` is not named in ## Red checks
red-unanswered: concluded red check `tests / typing` is not named in ## Red checks
red-unanswered: concluded red check `validate / validate-hacs` is not named in ## Red checks
required-red: required context `gate` concluded failure at ead95deaced3aac35336ff7745475f220bb82c21 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE selftests: the head's governance / instrument-self-tests job 143748635203 concluded cancelled, which reads no step: re-run it: an introduced red cannot be ruled out (fail closed))
introduced-red: unreadable: the head's governance / instrument-self-tests job 143748635203 concluded cancelled, which reads no step: re-run it: an introduced red cannot be ruled out (fail closed)

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/delivery_status.py
             `tests/delivery_status.py` is in the tree at this head

FIGURES: 1 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
none

## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/dev/programme/delivery/3998.md b/dev/programme/delivery/3998.md
index 394e1555db..4e664df511 100644
--- a/dev/programme/delivery/3998.md
+++ b/dev/programme/delivery/3998.md
@@ -1 +1 @@
-- [#3998](https://github.com/tvofi/heatpump_optimizer/pull/3998) — **open**, R11-OWNER-BOOST-DURATION (R11-OWNER-BOOST-DURATION)
+- [#3998](https://github.com/tvofi/heatpump_optimizer/pull/3998) — **merged `6aee1e5`**, R11-OWNER-BOOST-DURATION.
diff --git a/dev/programme/delivery/4005.md b/dev/programme/delivery/4005.md
index 9327fa0dfb..72344fed0c 100644
--- a/dev/programme/delivery/4005.md
+++ b/dev/programme/delivery/4005.md
@@ -1 +1 @@
-- [#4005](https://github.com/tvofi/heatpump_optimizer/pull/4005) — **open**, R11-SEAM-inputs-freshness part 2: cap layer_violations at the two carriers ADR-002 keeps (R11-SEAM-inputs-freshness)
+- [#4005](https://github.com/tvofi/heatpump_optimizer/pull/4005) — **merged `4a08b5f`**, R11-SEAM-inputs-freshness part 2: cap layer_violations at the two carriers ADR-002 keeps (R11-SEAM-inputs-freshness).
diff --git a/dev/programme/delivery/4007.md b/dev/programme/delivery/4007.md
index 3c1eeb1cdf..f0a8dfe09f 100644
--- a/dev/programme/delivery/4007.md
+++ b/dev/programme/delivery/4007.md
@@ -1 +1 @@
-- [#4007](https://github.com/tvofi/heatpump_optimizer/pull/4007) — **open**, R11-ARBITER-PLANT carries: move the frost-hold span to features_surface (R11-ARBITER-PLANT)
+- [#4007](https://github.com/tvofi/heatpump_optimizer/pull/4007) — **merged `379a761`**, R11-ARBITER-PLANT carries: move the frost-hold span to features_surface.
diff --git a/dev/programme/delivery/4008.md b/dev/programme/delivery/4008.md
index 1f470980a0..5b30afa9b3 100644
--- a/dev/programme/delivery/4008.md
+++ b/dev/programme/delivery/4008.md
@@ -1 +1 @@
-- [#4008](https://github.com/tvofi/heatpump_optimizer/pull/4008) — **open**, rca: metric-gamed review blocks (#3872, #3933) (R11-RCA-METRIC-GAMED)
+- [#4008](https://github.com/tvofi/heatpump_optimizer/pull/4008) — **merged `6235032`**, rca: metric-gamed review blocks (#3872, #3933).
diff --git a/dev/programme/delivery/4009.md b/dev/programme/delivery/4009.md
index f4e4089b36..33c1c3076b 100644
--- a/dev/programme/delivery/4009.md
+++ b/dev/programme/delivery/4009.md
@@ -1 +1 @@
-- [#4009](https://github.com/tvofi/heatpump_optimizer/pull/4009) — **open**, R11-SEAM-learners part 1: learner seam carries (R11-SEAM-learners)
+- [#4009](https://github.com/tvofi/heatpump_optimizer/pull/4009) — **merged `95e30c6`**, R11-SEAM-learners part 1: learner seam carries.
diff --git a/dev/programme/delivery/4011.md b/dev/programme/delivery/4011.md
index 724552fdd2..b7ec7393f1 100644
--- a/dev/programme/delivery/4011.md
+++ b/dev/programme/delivery/4011.md
@@ -1 +1 @@
-- [#4011](https://github.com/tvofi/heatpump_optimizer/pull/4011) — **open**, store: name the spent cells of the persisted store (R11-SEAM-store-cells)
+- [#4011](https://github.com/tvofi/heatpump_optimizer/pull/4011) — **merged `5b5d86f`**, store: name the spent cells of the persisted store.
diff --git a/dev/programme/delivery/4028.md b/dev/programme/delivery/4028.md
new file mode 100644
index 0000000000..cd96f10757
--- /dev/null
+++ b/dev/programme/delivery/4028.md
@@ -0,0 +1 @@
+- [#4028](https://github.com/tvofi/heatpump_optimizer/pull/4028) — **open**, record: delivery rows (autofix)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
