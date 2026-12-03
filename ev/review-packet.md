# Review packet #4055
head: 91b6284ed930608b0c496d9e7898d4c38fc16475
base: 9b6fd49b53faa61c752bdb8c3a2bbc3136b60619

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=144454883303 success
arch-score / arch-score id=144477098109 success
budget-raise-gate / budget-raise-gate id=144477098198 success
cancel-superseded id=144477096164 success
codeql id=144477097856 skipped
codeql / Analyze (actions) id=144454472520 success
codeql / Analyze (javascript-typescript) id=144454472656 success
codeql / Analyze (python) id=144454472488 success
gate id=144477097961 success
governance id=144477099580 skipped
governance / env-matrix id=144454472676 success
governance / instrument-self-tests id=144454472567 success
governance / policy-docs id=144454472568 success
governance / record id=144454474982 skipped
governance / wave-script id=144454472464 success
hassfest id=144477098023 skipped
hassfest / hassfest id=144454472482 success
kernel-points id=144477099216 skipped
pr-contract id=144477100670 skipped
pr-contract / pr-contract id=144474798653 success
prelude id=144477097104 success
sweep-self id=144477802144 skipped
tests id=144477097912 skipped
tests / arch-instrument id=144457537020 success
tests / briefs id=144454473014 success
tests / browser id=144457536850 success
tests / ci-ratchet id=144462263881 skipped
tests / claims-autofix id=144461927835 skipped
tests / closure-scope id=144454472637 success
tests / closures id=144457536833 success
tests / closures-autofix id=144462263962 skipped
tests / coverage id=144457540616 skipped
tests / coverage-ratchet id=144457541329 skipped
tests / fast (3.14, 1/2) id=144457536965 success
tests / fast (3.14, 2/2) id=144457537113 success
tests / graders-head-copy id=144457538049 success
tests / lane-proofs id=144461924915 success
tests / mutation id=144454472711 success
tests / mutation-autofix id=144457559217 skipped
tests / mutation-pins id=144457558575 skipped
tests / nightly-ha id=144457541042 skipped
tests / nightly-status id=144454472732 failure
tests / replay id=144457540729 skipped
tests / typing id=144457536853 success
validate id=144477099142 skipped
validate / validate-hacs id=144454472384 success

## Refusals
none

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

## Review scope: full (the reviewed head 66a6a0ae1ff37680561fef33ea82c56b75ba1c55 is not an ancestor of 91b6284ed930608b0c496d9e7898d4c38fc16475, so its delta is no later round's)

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

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
