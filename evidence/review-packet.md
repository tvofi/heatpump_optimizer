# Review packet #4055
head: 4973ad3d172b11ed02bcf58d0c77637bf6dac6cb
base: 60bf20fb40194468d6edf4f81dba2632449dd37d

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=144648753031 success
arch-score / arch-score id=144645628906 success
budget-raise-gate / budget-raise-gate id=144645628844 success
cancel-superseded id=144661872225 queued
codeql id=144644858666 skipped
codeql / Analyze (actions) id=144645628845 success
codeql / Analyze (javascript-typescript) id=144645629080 success
codeql / Analyze (python) id=144645628852 success
gate id=144647896718 failure
governance id=144644859753 skipped
governance / env-matrix id=144645629205 success
governance / instrument-self-tests id=144645628745 in_progress
governance / policy-docs id=144645628739 success
governance / record id=144645631030 skipped
governance / wave-script id=144645628670 success
hassfest id=144644859570 skipped
hassfest / hassfest id=144645628761 success
kernel-points id=144645631933 skipped
pr-contract id=144647898896 skipped
prelude id=144661872794 queued
sweep-self id=144651579533 skipped
tests id=144644858975 skipped
tests / arch-instrument id=144656472356 queued
tests / briefs id=144645628861 success
tests / browser id=144656472433 queued
tests / closure-scope id=144645628879 success
tests / closures id=144656472434 queued
tests / coverage id=144656474879 skipped
tests / coverage-ratchet id=144656475985 skipped
tests / fast (3.14, 1/2) id=144656472369 in_progress
tests / fast (3.14, 2/2) id=144656472484 queued
tests / graders-head-copy id=144656473530 queued
tests / mutation id=144645628849 success
tests / mutation-autofix id=144647499644 skipped
tests / mutation-pins id=144647497912 skipped
tests / nightly-ha id=144656475037 skipped
tests / nightly-status id=144645628727 failure
tests / replay id=144656476109 skipped
tests / typing id=144656472438 queued
validate id=144644859009 skipped
validate / validate-hacs id=144645628626 success

## Refusals
none

## Advisories
required-wait: required context `gate` reads concluded failure at 4973ad3d172b11ed02bcf58d0c77637bf6dac6cb in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses
introduced-red: pending: head governance / instrument-self-tests job 144645628745: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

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

## Review scope: full (the reviewed head 6e0da73e529bd139e50a098b128ce5d67a3fe6ff is not an ancestor of 4973ad3d172b11ed02bcf58d0c77637bf6dac6cb, so its delta is no later round's)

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
diff --git a/dev/programme/delivery/4030.md b/dev/programme/delivery/4030.md
index b39aa1586f..0b1d46ef1b 100644
--- a/dev/programme/delivery/4030.md
+++ b/dev/programme/delivery/4030.md
@@ -1 +1 @@
-- [#4030](https://github.com/tvofi/heatpump_optimizer/pull/4030) — **open**, R11-CARRY-TICK-OWED: carries (R11-CARRY-TICK-OWED)
+- [#4030](https://github.com/tvofi/heatpump_optimizer/pull/4030) — **merged `60bf20f`**, R11-ARBITER-PLANT: phase 2.
diff --git a/dev/programme/delivery/4036.md b/dev/programme/delivery/4036.md
index d457029d31..6b856bb181 100644
--- a/dev/programme/delivery/4036.md
+++ b/dev/programme/delivery/4036.md
@@ -1 +1 @@
-- [#4036](https://github.com/tvofi/heatpump_optimizer/pull/4036) — **open**, roster_queue: the roster queue instrument (R11-INSTR-roster-queue) (R11-INSTR-roster-queue)
+- [#4036](https://github.com/tvofi/heatpump_optimizer/pull/4036) — **merged `9b6fd49`**, roster_queue: the roster queue instrument (R11-INSTR-roster-queue).
diff --git a/dev/programme/delivery/4039.md b/dev/programme/delivery/4039.md
index 864a4eb44d..cbb2a1a336 100644
--- a/dev/programme/delivery/4039.md
+++ b/dev/programme/delivery/4039.md
@@ -1 +1 @@
-- [#4039](https://github.com/tvofi/heatpump_optimizer/pull/4039) — **open**, R11-INSTR-SURVIVOR-LEDGER: survivor repeats ledger (R11-INSTR-SURVIVOR-LEDGER)
+- [#4039](https://github.com/tvofi/heatpump_optimizer/pull/4039) — **merged `180261f`**, R11-INSTR-SURVIVOR-LEDGER: survivor repeats ledger.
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
diff --git a/dev/programme/delivery/4051.md b/dev/programme/delivery/4051.md
index 333a5bc9e5..6d80c6d30d 100644
--- a/dev/programme/delivery/4051.md
+++ b/dev/programme/delivery/4051.md
@@ -1 +1 @@
-- [#4051](https://github.com/tvofi/heatpump_optimizer/pull/4051) — **open**, sysid: an armed fit's and probe's hold is the cycle's own; pin the six #3921 survivors (R11-RECUT-sysid)
+- [#4051](https://github.com/tvofi/heatpump_optimizer/pull/4051) — **merged `23aeef5`**, sysid: an armed fit's and probe's hold is the cycle's own; pin the six #3921 survivors.
diff --git a/dev/programme/delivery/4053.md b/dev/programme/delivery/4053.md
index a2be4afa33..d520ef79a5 100644
--- a/dev/programme/delivery/4053.md
+++ b/dev/programme/delivery/4053.md
@@ -1 +1 @@
-- [#4053](https://github.com/tvofi/heatpump_optimizer/pull/4053) — **open**, machinery check: register the KNOWN_STAGES grammar's two readers; each pin arm checks its own answer (R11-CARRY-MACHINERY-CHECK)
+- [#4053](https://github.com/tvofi/heatpump_optimizer/pull/4053) — **merged `a5ce517`**, machinery check: register the KNOWN_STAGES grammar's two readers; each pin arm checks its own answer (R11-CARRY-MACHINERY-CHECK).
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
