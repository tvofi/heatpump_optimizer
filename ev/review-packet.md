# Review packet #3985
head: f841ce4737e6eaa1ae982cf38f0c503608009297
base: 39c91a61a1e0369ca897c03a7934433ffcdc4196

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=142184948582 success
arch-score / arch-score id=142184781769 success
arm id=142184017711 skipped
budget-raise-gate / budget-raise-gate id=142184781362 success
cancel-superseded id=142184008864 success
codeql / Analyze (actions) id=142184781653 success
codeql / Analyze (javascript-typescript) id=142184781401 success
codeql / Analyze (python) id=142184781418 success
governance / env-matrix id=142184781575 success
governance / instrument-self-tests id=142184781501 success
governance / policy-docs id=142184781448 success
governance / record id=142184785224 skipped
governance / wave-script id=142184781788 success
hassfest / hassfest id=142184781398 success
kernel-points id=142184783343 skipped
prelude id=142184008194 success
tests / arch-instrument id=142185577946 success
tests / briefs id=142184781721 success
tests / browser id=142185577845 success
tests / claims-autofix id=142196635110 skipped
tests / closure-scope id=142184781365 success
tests / closures id=142185577953 in_progress
tests / coverage id=142185577943 success
tests / coverage-ratchet id=142186332146 success
tests / fast (3.14, 1/4) id=142185577956 success
tests / fast (3.14, 2/4) id=142185577874 success
tests / fast (3.14, 3/4) id=142185577761 success
tests / fast (3.14, 4/4) id=142185577947 success
tests / graders-head-copy id=142186332009 success
tests / lane-proofs id=142204947653 success
tests / mutation id=142184781507 success
tests / mutation-autofix id=142185557577 skipped
tests / mutation-pins id=142185556461 skipped
tests / nightly-ha id=142185581430 skipped
tests / nightly-status id=142184781480 failure
tests / replay id=142185581558 skipped
tests / typing id=142185577887 success
validate / validate-hacs id=142184781553 success

## Refusals
none

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head f841ce4737e6eaa1ae982cf38f0c503608009297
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
index 5ffe6b4bc1..18f2e8e9be 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -3847,6 +3847,7 @@
     "dev/audit/rounds/round11/D3/judge-retake/null-overlay-red",
     "dev/audit/rounds/round11/D3/judge-retake/sysid",
     "dev/audit/rounds/round11/D3/pins-plant",
+    "dev/audit/rounds/round11/D3/pins-solver",
     "dev/audit/rounds/round11/D3/s1",
     "dev/audit/rounds/round11/D3/s1/findings",
     "dev/audit/rounds/round11/D3/s1/state",
@@ -7420,6 +7421,7 @@
     "dev/audit/rounds/round11/D3/judge-retake/null-overlay-red/.gitattributes",
     "dev/audit/rounds/round11/D3/judge-retake/sysid/.gitattributes",
     "dev/audit/rounds/round11/D3/pins-plant/.gitattributes",
+    "dev/audit/rounds/round11/D3/pins-solver/.gitattributes",
     "dev/audit/rounds/round11/D3/s1/.gitattributes",
     "dev/audit/rounds/round11/D3/s1/findings/.gitattributes",
     "dev/audit/rounds/round11/D3/s1/state/.gitattributes",
@@ -8764,6 +8766,7 @@
     "dev/audit/rounds/round11/D3/judge-retake/null-overlay-red",
     "dev/audit/rounds/round11/D3/judge-retake/sysid",
     "dev/audit/rounds/round11/D3/pins-plant",
+    "dev/audit/rounds/round11/D3/pins-solver",
     "dev/audit/rounds/round11/D3/s1",
     "dev/audit/rounds/round11/D3/s1/findings",
     "dev/audit/rounds/round11/D3/s1/state",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
