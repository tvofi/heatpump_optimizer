# Review packet #4065
head: b349f7e13c5e2aeb04e563a4d9377764242b1f36
base: 180261f94a3212996580a1c5b39755ccaf406769

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=144620323552 success
arch-score / arch-score id=144620157143 success
budget-raise-gate / budget-raise-gate id=144620156752 success
cancel-superseded id=144619406448 success
codeql / Analyze (actions) id=144620156765 success
codeql / Analyze (javascript-typescript) id=144620156851 success
codeql / Analyze (python) id=144620156878 success
governance / env-matrix id=144620156981 success
governance / instrument-self-tests id=144620156849 in_progress
governance / policy-docs id=144620156855 success
governance / record id=144620161102 skipped
governance / wave-script id=144620156966 success
hassfest / hassfest id=144620156691 success
kernel-points id=144620159985 skipped
prelude id=144619406013 success
tests / arch-instrument id=144620809360 in_progress
tests / briefs id=144620156666 success
tests / browser id=144620809267 success
tests / closure-scope id=144620157031 success
tests / closures id=144620809300 in_progress
tests / coverage id=144620809207 success
tests / coverage-ratchet id=144621619863 success
tests / fast (3.14, 1/4) id=144620809325 success
tests / fast (3.14, 2/4) id=144620809248 success
tests / fast (3.14, 3/4) id=144620809239 in_progress
tests / fast (3.14, 4/4) id=144620809502 success
tests / graders-head-copy id=144621619827 success
tests / mutation id=144620156694 success
tests / mutation-autofix id=144620848095 skipped
tests / mutation-pins id=144620847400 skipped
tests / nightly-ha id=144620812365 skipped
tests / nightly-status id=144620156925 failure
tests / replay id=144620812083 skipped
tests / typing id=144620809183 success
validate / validate-hacs id=144620156883 success

## Refusals
none

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 144620156849: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head b349f7e13c5e2aeb04e563a4d9377764242b1f36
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
index c1876b3e9b..b1e55ea861 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -12182,6 +12182,7 @@
     "tools/**"
    ],
    "probes": [
+    "-",
     ".",
     ".mailmap",
     "config",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
