# Review packet #3997
head: c60f24ac0fa5b883fbb9d086c37818c1139214e7
base: 32a92978692f931f667b72da2dc6b2932ec2a75f

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=142544720976 success
arch-score id=142561414895 skipped
arch-score / arch-score id=142544546306 success
arm id=142543977387 skipped
budget-raise-gate / budget-raise-gate id=142561412623 success
cancel-superseded id=142560480624 success
codeql id=142561416090 skipped
codeql / Analyze (actions) id=142544546405 success
codeql / Analyze (javascript-typescript) id=142544546317 success
codeql / Analyze (python) id=142544546541 success
gate id=142562036124 failure
governance id=142561415548 skipped
governance / env-matrix id=142544546362 success
governance / instrument-self-tests id=142544546397 success
governance / policy-docs id=142544546547 success
governance / record id=142544548785 skipped
governance / wave-script id=142544546375 success
hassfest id=142561415008 skipped
hassfest / hassfest id=142544546433 success
kernel-points id=142561415179 skipped
pr-contract id=142562038769 skipped
prelude id=142560481180 success
sweep-self id=142563290575 skipped
tests id=142561414770 skipped
tests / arch-instrument id=142545177809 success
tests / briefs id=142544546526 success
tests / browser id=142545177841 success
tests / claims-autofix id=142561507373 skipped
tests / closure-scope id=142544546563 success
tests / closures id=142545178025 in_progress
tests / coverage id=142545178061 success
tests / coverage-ratchet id=142545870344 success
tests / fast (3.14, 1/4) id=142545177850 success
tests / fast (3.14, 2/4) id=142545177963 success
tests / fast (3.14, 3/4) id=142545177879 success
tests / fast (3.14, 4/4) id=142545177848 success
tests / graders-head-copy id=142545870167 success
tests / lane-proofs id=142561504154 success
tests / mutation id=142544546568 success
tests / mutation-autofix id=142545418754 skipped
tests / mutation-pins id=142545416971 skipped
tests / nightly-ha id=142545180221 skipped
tests / nightly-status id=142544546618 success
tests / replay id=142545180338 skipped
tests / typing id=142545177840 success
validate id=142561416131 skipped
validate / validate-hacs id=142544546633 success

## Refusals
none

## Advisories
required-wait: required context `gate` reads concluded failure at c60f24ac0fa5b883fbb9d086c37818c1139214e7 in the digest, but merge_train.py classify --pr reads WAIT (pending: gate red: none): classify decides, as bus.sh's dispatch does, and a pending check never refuses

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head c60f24ac0fa5b883fbb9d086c37818c1139214e7
             `tools/audit/seat/selftest_absorb.py` is in the tree at this head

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
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index d1e7e8208b..eb75e5e5dd 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -3893,6 +3893,14 @@
     "dev/audit/rounds/round11/D3/s2/run/reach",
     "dev/audit/rounds/round11/D3/s2/run_prev",
     "dev/audit/rounds/round11/D3/s2/run_prev/reach",
+    "dev/audit/rounds/round11/D3/w2v",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/harness",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/head",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v1",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v2",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v3",
     "dev/audit/rounds/round11/D4",
     "dev/audit/rounds/round11/D4/leads",
     "dev/audit/rounds/round11/D4/s1",
@@ -7469,6 +7477,14 @@
     "dev/audit/rounds/round11/D3/s2/run/reach/.gitattributes",
     "dev/audit/rounds/round11/D3/s2/run_prev/.gitattributes",
     "dev/audit/rounds/round11/D3/s2/run_prev/reach/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/harness/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/head/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v1/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v2/.gitattributes",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v3/.gitattributes",
     "dev/audit/rounds/round11/D4/.gitattributes",
     "dev/audit/rounds/round11/D4/leads/.gitattributes",
     "dev/audit/rounds/round11/D4/s1/.gitattributes",
@@ -8814,6 +8830,14 @@
     "dev/audit/rounds/round11/D3/s2/run/reach",
     "dev/audit/rounds/round11/D3/s2/run_prev",
     "dev/audit/rounds/round11/D3/s2/run_prev/reach",
+    "dev/audit/rounds/round11/D3/w2v",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/harness",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/head",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v1",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v2",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v3",
     "dev/audit/rounds/round11/D4",
     "dev/audit/rounds/round11/D4/leads",
     "dev/audit/rounds/round11/D4/s1",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
