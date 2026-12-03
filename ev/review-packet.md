# Review packet #4055
head: 0ae7e4cd326a043a635a9b3941d7af187659a732
base: 9a64ccb87e615051b813529a841dc51823fde8e5

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=144558593274 success
arch-score / arch-score id=144557519156 success
budget-raise-gate / budget-raise-gate id=144557519040 success
cancel-superseded id=144555486433 success
codeql id=144556006525 skipped
codeql / Analyze (actions) id=144557518902 success
codeql / Analyze (javascript-typescript) id=144557518887 success
codeql / Analyze (python) id=144557518907 success
gate id=144568283733 cancelled
governance id=144556005251 skipped
governance / env-matrix id=144557519107 success
governance / instrument-self-tests id=144557518863 cancelled
governance / policy-docs id=144557519203 success
governance / record id=144557522121 skipped
governance / wave-script id=144557519073 success
hassfest id=144556006463 skipped
hassfest / hassfest id=144557519098 success
kernel-points id=144557521856 skipped
pr-contract id=144568281762 skipped
prelude id=144555485869 success
sweep-self id=144568284219 cancelled
tests id=144556005322 skipped
tests / arch-instrument id=144560762175 success
tests / briefs id=144557518937 success
tests / browser id=144560762296 success
tests / ci-ratchet id=144565239095 skipped
tests / claims-autofix id=144563139455 skipped
tests / closure-scope id=144557518934 success
tests / closures id=144560762396 success
tests / closures-autofix id=144565240172 skipped
tests / coverage id=144560765789 skipped
tests / coverage-ratchet id=144560766907 skipped
tests / fast (3.14, 1/2) id=144560762306 success
tests / fast (3.14, 2/2) id=144560762754 success
tests / graders-head-copy id=144560763670 success
tests / lane-proofs id=144563136747 success
tests / mutation id=144557518894 success
tests / mutation-autofix id=144558413881 skipped
tests / mutation-pins id=144558413297 skipped
tests / nightly-ha id=144560764918 skipped
tests / nightly-status id=144557519117 failure
tests / replay id=144560764841 skipped
tests / typing id=144560762293 success
validate id=144556004812 skipped
validate / validate-hacs id=144557518845 success

## Refusals
moved-head: the pull request's head is b884186fa2da1626bedabcf02122a3b4f8675ad8, not the dispatched 0ae7e4cd326a043a635a9b3941d7af187659a732
head-note: ## Head does not name the dispatched head 0ae7e4cd326a043a635a9b3941d7af187659a732 -- repair: the body's ## Head must name 0ae7e4cd326a043a635a9b3941d7af187659a732; `tools/audit/seat/update_pr.sh record/autofix - <body-file>` (PR branch record/autofix)
red-unanswered: concluded red check `gate` is not named in ## Red checks
required-red: required context `gate` concluded failure at 0ae7e4cd326a043a635a9b3941d7af187659a732 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE selftests: the head's governance / instrument-self-tests job 144557518863 concluded cancelled, which reads no step: re-run it: an introduced red cannot be ruled out (fail closed))

## Advisories
introduced-red: unread (2 of 3 before escalation; not red): the head's governance / instrument-self-tests job 144557518863 concluded cancelled, which reads no step: re-run it: an introduced red cannot be ruled out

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

## Review scope: full (the reviewed head 66a6a0ae1ff37680561fef33ea82c56b75ba1c55 is not an ancestor of 0ae7e4cd326a043a635a9b3941d7af187659a732, so its delta is no later round's)

## Three-dot diff
diff --git a/dev/programme/delivery/4024.md b/dev/programme/delivery/4024.md
index 02c67b8560..814c74e79b 100644
--- a/dev/programme/delivery/4024.md
+++ b/dev/programme/delivery/4024.md
@@ -1 +1 @@
-- [#4024](https://github.com/tvofi/heatpump_optimizer/pull/4024) — **open**, R11-CARRY-TICK-OWED: carries (R11-CARRY-TICK-OWED)
+- [#4024](https://github.com/tvofi/heatpump_optimizer/pull/4024) — **merged `7f3fe47`**, R11-D3-PINS-inputs: D3 test pins for inputs (R11-D3-PINS-inputs).
diff --git a/dev/programme/delivery/4027.md b/dev/programme/delivery/4027.md
index bd1f0fe69c..e7b9c2e6cd 100644
--- a/dev/programme/delivery/4027.md
+++ b/dev/programme/delivery/4027.md
@@ -1 +1 @@
-- [#4027](https://github.com/tvofi/heatpump_optimizer/pull/4027) — **open**, R11-CARRY-TICK-OWED: carries (R11-CARRY-TICK-OWED)
+- [#4027](https://github.com/tvofi/heatpump_optimizer/pull/4027) — **merged `17c0fdf`**, R11-INSTR-head-readiness: head-readiness module (part A).
diff --git a/dev/programme/delivery/4029.md b/dev/programme/delivery/4029.md
index a5d1c59d18..9b27d233d5 100644
--- a/dev/programme/delivery/4029.md
+++ b/dev/programme/delivery/4029.md
@@ -1 +1 @@
-- [#4029](https://github.com/tvofi/heatpump_optimizer/pull/4029) — **open**, R11-CARRY-TICK-OWED: carries (R11-CARRY-TICK-OWED)
+- [#4029](https://github.com/tvofi/heatpump_optimizer/pull/4029) — **merged `146d8b1`**, R11-CARRY-MERGE-TRAIN: carries (R11-CARRY-MERGE-TRAIN).
diff --git a/dev/programme/delivery/4036.md b/dev/programme/delivery/4036.md
index d457029d31..6b856bb181 100644
--- a/dev/programme/delivery/4036.md
+++ b/dev/programme/delivery/4036.md
@@ -1 +1 @@
-- [#4036](https://github.com/tvofi/heatpump_optimizer/pull/4036) — **open**, roster_queue: the roster queue instrument (R11-INSTR-roster-queue) (R11-INSTR-roster-queue)
+- [#4036](https://github.com/tvofi/heatpump_optimizer/pull/4036) — **merged `9b6fd49`**, roster_queue: the roster queue instrument (R11-INSTR-roster-queue).
diff --git a/dev/programme/delivery/4042.md b/dev/programme/delivery/4042.md
index 0283c1ebcf..3c85871d59 100644
--- a/dev/programme/delivery/4042.md
+++ b/dev/programme/delivery/4042.md
@@ -1 +1 @@
-- [#4042](https://github.com/tvofi/heatpump_optimizer/pull/4042) — **open**, card: the status pill reads the live action, not the last solve's step 0 (R11-OWNER-STATUS-PILL)
+- [#4042](https://github.com/tvofi/heatpump_optimizer/pull/4042) — **merged `2bccf08`**, card: the status pill reads the live action, not the last solve's step 0.
diff --git a/dev/programme/delivery/4046.md b/dev/programme/delivery/4046.md
new file mode 100644
index 0000000000..f0faab7083
--- /dev/null
+++ b/dev/programme/delivery/4046.md
@@ -0,0 +1 @@
+- [#4046](https://github.com/tvofi/heatpump_optimizer/pull/4046) — **merged `e5428f3`**, ci: absorb main's measured self-test reads.
diff --git a/dev/programme/delivery/4047.md b/dev/programme/delivery/4047.md
index 6480b48d96..54a350587d 100644
--- a/dev/programme/delivery/4047.md
+++ b/dev/programme/delivery/4047.md
@@ -1 +1 @@
-- [#4047](https://github.com/tvofi/heatpump_optimizer/pull/4047) — **open**, COP gate band harness: read diagnostics downloads and debug bundles (R11-RECUT-drawmap-band)
+- [#4047](https://github.com/tvofi/heatpump_optimizer/pull/4047) — **merged `b7083dd`**, COP gate band harness: read diagnostics downloads and debug bundles.
diff --git a/dev/programme/delivery/4048.md b/dev/programme/delivery/4048.md
new file mode 100644
index 0000000000..0a791ec969
--- /dev/null
+++ b/dev/programme/delivery/4048.md
@@ -0,0 +1 @@
+- [#4048](https://github.com/tvofi/heatpump_optimizer/pull/4048) — **merged `69c36b4`**, ci: absorb main's measured self-test reads.
diff --git a/dev/programme/delivery/4049.md b/dev/programme/delivery/4049.md
index 73ed01a448..b7c24c4724 100644
--- a/dev/programme/delivery/4049.md
+++ b/dev/programme/delivery/4049.md
@@ -1 +1 @@
-- [#4049](https://github.com/tvofi/heatpump_optimizer/pull/4049) — **open**, fixer.md step 2: mutation proof through mutant_run.py LINE_REVERT and --probe (R11-CARRY-FIXER-CONTRACT)
+- [#4049](https://github.com/tvofi/heatpump_optimizer/pull/4049) — **merged `2cd0fb5`**, fixer.md step 2: mutation proof through mutant_run.py LINE_REVERT and --probe (R11-CARRY-FIXER-CONTRACT).
diff --git a/dev/programme/delivery/4050.md b/dev/programme/delivery/4050.md
index c590c54884..86822fd45f 100644
--- a/dev/programme/delivery/4050.md
+++ b/dev/programme/delivery/4050.md
@@ -1 +1 @@
-- [#4050](https://github.com/tvofi/heatpump_optimizer/pull/4050) — **open**, docs: legal-risk review: experimental hobby-project notice, liability, privacy, notices (R11-OWNER-LEGAL-RISK)
+- [#4050](https://github.com/tvofi/heatpump_optimizer/pull/4050) — **merged `fe7c7b1`**, docs: legal-risk review: experimental hobby-project notice, liability, privacy, notices.
diff --git a/dev/programme/delivery/4055.md b/dev/programme/delivery/4055.md
new file mode 100644
index 0000000000..96c77b055d
--- /dev/null
+++ b/dev/programme/delivery/4055.md
@@ -0,0 +1 @@
+- [#4055](https://github.com/tvofi/heatpump_optimizer/pull/4055) — **open**, record: delivery rows (autofix)
diff --git a/dev/programme/delivery/4056.md b/dev/programme/delivery/4056.md
index f8dcdc8ec7..ee84bbebe8 100644
--- a/dev/programme/delivery/4056.md
+++ b/dev/programme/delivery/4056.md
@@ -1 +1 @@
-- [#4056](https://github.com/tvofi/heatpump_optimizer/pull/4056) — **open**, Admit Markus8510 to the outside-contributor allowlist (r11-owner-allow-markus)
+- [#4056](https://github.com/tvofi/heatpump_optimizer/pull/4056) — **merged `346e83f`**, Admit Markus8510 to the outside-contributor allowlist.
diff --git a/dev/programme/delivery/4057.md b/dev/programme/delivery/4057.md
new file mode 100644
index 0000000000..4726590fac
--- /dev/null
+++ b/dev/programme/delivery/4057.md
@@ -0,0 +1 @@
+- [#4057](https://github.com/tvofi/heatpump_optimizer/pull/4057) — **merged `3a4380a`**, ci: absorb main's measured self-test reads.
diff --git a/dev/programme/delivery/4059.md b/dev/programme/delivery/4059.md
new file mode 100644
index 0000000000..9949f8d562
--- /dev/null
+++ b/dev/programme/delivery/4059.md
@@ -0,0 +1 @@
+- [#4059](https://github.com/tvofi/heatpump_optimizer/pull/4059) — **merged `9a64ccb`**, ci: absorb main's measured self-test reads.

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
