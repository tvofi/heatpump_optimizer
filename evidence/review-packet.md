# Review packet #3946
head: 8cf09735323a09c7da96f2a68b0f292031561e25
base: b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=141126727047 success
arch-score id=141152448224 skipped
arch-score / arch-score id=141142411951 success
arm id=141126456752 skipped
budget-raise-gate / budget-raise-gate id=141152447876 success
cancel-superseded id=141152447049 success
codeql id=141152448099 skipped
codeql / Analyze (actions) id=141126667778 success
codeql / Analyze (javascript-typescript) id=141126667770 success
codeql / Analyze (python) id=141126667749 success
gate id=141152447705 failure
governance id=141152447740 skipped
governance / env-matrix id=141126667666 success
governance / instrument-self-tests id=141126667625 success
governance / policy-docs id=141126667712 success
governance / record id=141126668640 skipped
governance / wave-script id=141126667646 success
hassfest id=141152447840 skipped
hassfest / hassfest id=141126667699 success
kernel-points id=141152448070 skipped
pr-contract id=141152448290 skipped
pr-contract / pr-contract id=141141573999 success
prelude id=141152447363 success
sweep-self id=141152757638 skipped
tests id=141152448108 skipped
tests / arch-instrument id=141126946053 success
tests / briefs id=141126667681 success
tests / browser id=141126946012 success
tests / ci-ratchet id=141141286165 skipped
tests / claims-autofix id=141129687971 skipped
tests / closure-scope id=141126667706 success
tests / closures id=141126945992 success
tests / closures-autofix id=141133754770 skipped
tests / coverage id=141126945980 success
tests / coverage-ratchet id=141141284415 success
tests / fast (3.14, 1/3) id=141126946005 success
tests / fast (3.14, 2/3) id=141126946015 success
tests / fast (3.14, 3/3) id=141126945987 success
tests / graders-head-copy id=141141284409 success
tests / lane-proofs id=141141284460 success
tests / mutation id=141126667708 success
tests / mutation-autofix id=141127059859 skipped
tests / mutation-pins id=141127059733 skipped
tests / nightly-ha id=141126947324 skipped
tests / nightly-status id=141126667744 failure
tests / replay id=141126947320 skipped
tests / typing id=141126945989 success
validate id=141152448046 skipped
validate / validate-hacs id=141126667686 success

## Refusals
required-red: required context `gate` concluded failure at 8cf09735323a09c7da96f2a68b0f292031561e25 (merge_train.py classify --pr reads RED pending: none red: gate)

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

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
diff --git a/dev/programme/delivery/3946.md b/dev/programme/delivery/3946.md
new file mode 100644
index 0000000000..1f240f9ab2
--- /dev/null
+++ b/dev/programme/delivery/3946.md
@@ -0,0 +1 @@
+- [#3946](https://github.com/tvofi/heatpump_optimizer/pull/3946) — **open**, Re-record the features.py freeze manifest at main's merge result (R11-HOTFIX-MAIN-FAST)
diff --git a/tests/features_frozen_budgets.json b/tests/features_frozen_budgets.json
index 6b8017ab3f..ae53448367 100644
--- a/tests/features_frozen_budgets.json
+++ b/tests/features_frozen_budgets.json
@@ -1,5 +1,5 @@
 {
- "lines": 104695,
+ "lines": 105273,
  "seam_pins": {},
  "spans": [
   "Input staleness watchdog (item 12)",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
