# Review packet #4012
head: f1b16daea54f1e4a9de77a4a6d55db4b0c8982da
base: 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=143621168418 queued
arch-score / arch-score id=143621030815 in_progress
arm id=143620606437 skipped
budget-raise-gate / budget-raise-gate id=143621030758 failure
cancel-superseded id=143620556351 success
codeql / Analyze (actions) id=143621030552 in_progress
codeql / Analyze (javascript-typescript) id=143621030605 in_progress
codeql / Analyze (python) id=143621030579 in_progress
governance / env-matrix id=143621030771 in_progress
governance / instrument-self-tests id=143621030734 in_progress
governance / policy-docs id=143621030695 in_progress
governance / record id=143621032691 skipped
governance / wave-script id=143621030822 in_progress
hassfest / hassfest id=143621030443 success
kernel-points id=143621031132 skipped
prelude id=143620555474 success
tests / arch-instrument id=143621652945 in_progress
tests / briefs id=143621030608 in_progress
tests / browser id=143621652978 success
tests / closure-scope id=143621030691 success
tests / closures id=143621653058 in_progress
tests / coverage id=143621653217 in_progress
tests / fast (3.14, 1/3) id=143621653130 in_progress
tests / fast (3.14, 2/3) id=143621653111 in_progress
tests / fast (3.14, 3/3) id=143621653001 in_progress
tests / mutation id=143621030620 success
tests / mutation-pins id=143621774591 skipped
tests / nightly-ha id=143621656903 skipped
tests / nightly-status id=143621030632 failure
tests / replay id=143621655965 skipped
tests / typing id=143621653099 success
validate / validate-hacs id=143621030671 success

## Refusals
red-unanswered: concluded red check `budget-raise-gate / budget-raise-gate` is not named in ## Red checks
introduced-red: unreadable: head governance / instrument-self-tests job 143621030734: in_progress has not concluded: an introduced red cannot be ruled out (fail closed)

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
diff --git a/dev/governance/config/machinery_budgets.json b/dev/governance/config/machinery_budgets.json
index c4c3769c3b..7a5509e046 100644
--- a/dev/governance/config/machinery_budgets.json
+++ b/dev/governance/config/machinery_budgets.json
@@ -1,8 +1,8 @@
 {
   "_comment": "One-sided caps on what main's merges are spent on, graded by tools/audit/machinery_ratchet.py over the newest window_merges first-parent merges (the counting rule is that program's docstring). Each cap is compared against cap + its _band; re-record a cap down when the measurement falls more than its band below it. Policy: dev/governance/rules/ratchet-budgets.md, the machinery section.",
-  "_recorded": "Caps measured by `python3 tools/audit/machinery_ratchet.py --measure --window 580 --bands 150` at c3a279e3252a8b57bb00b5a677318cd4fe20387f; nonproduction_merges re-recorded down by `python3 tools/audit/machinery_ratchet.py --measure --head origin/main` at b3831ff64eca1936f0b618193ee86c3e337b51a9, more than its band below the cap (churn_per_kilo_product_lines stays: within its band); churn_per_kilo_product_lines raised 14797 -> 34898 to the PR-mode measurement of #3723 (`python3 tools/audit/machinery_ratchet.py --measure --base origin/main --head <head> --pr 3723`), whose round-11 audit evidence under dev/audit/ the counting rule charges as machinery; raised under mandate 6893738184, justification in that pull request. window_merges is the owner's fourteen-day count, frozen: a change to it is a raise.",
+  "_recorded": "Caps measured by `python3 tools/audit/machinery_ratchet.py --measure --window 580 --bands 150` at c3a279e3252a8b57bb00b5a677318cd4fe20387f; nonproduction_merges re-recorded down by `python3 tools/audit/machinery_ratchet.py --measure --head origin/main` at b3831ff64eca1936f0b618193ee86c3e337b51a9, more than its band below the cap (churn_per_kilo_product_lines stays: within its band), and again 478 -> 454 at 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc, the round-11 target re-anchor; churn_per_kilo_product_lines raised 14797 -> 34898 to the PR-mode measurement of #3723 (`python3 tools/audit/machinery_ratchet.py --measure --base origin/main --head <head> --pr 3723`), whose round-11 audit evidence under dev/audit/ the counting rule charges as machinery; raised under mandate 6893738184, justification in that pull request. window_merges is the owner's fourteen-day count, frozen: a change to it is a raise.",
   "window_merges": 580,
-  "nonproduction_merges": 478,
+  "nonproduction_merges": 454,
   "nonproduction_merges_band": 5,
   "churn_per_kilo_product_lines": 34898,
   "churn_per_kilo_product_lines_band": 3636,
diff --git a/dev/governance/config/machinery_target_budgets.json b/dev/governance/config/machinery_target_budgets.json
index f28a78ec10..4fe7fd9fab 100644
--- a/dev/governance/config/machinery_target_budgets.json
+++ b/dev/governance/config/machinery_target_budgets.json
@@ -1,7 +1,7 @@
 {
   "_comment": "The declining target on machinery_budgets.json's nonproduction_merges (tvofi, 2026-11-13, card P2), graded by tools/audit/machinery_ratchet.py (THE TARGET in its docstring): the cap less `step` for every `every_merges` first-parent merges past `anchor`, binding a non-production candidate only. Policy: dev/governance/rules/ratchet-budgets.md, the machinery section.",
   "_recorded": "Anchor: the commit nonproduction_merges was recorded at, by `python3 tools/audit/machinery_ratchet.py --measure --head origin/main`. every_merges is half the frozen window_merges (the owner's seven days of merges); step is 10% of the recorded cap, rounded half up (process convergence audit d5d7ff8187, section 6 row a2).",
-  "anchor": "b3831ff64eca1936f0b618193ee86c3e337b51a9",
+  "anchor": "95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc",
   "every_merges": 290,
   "step": 48
 }
diff --git a/dev/programme/delivery/4012.md b/dev/programme/delivery/4012.md
new file mode 100644
index 0000000000..2cce58a5f7
--- /dev/null
+++ b/dev/programme/delivery/4012.md
@@ -0,0 +1 @@
+- [#4012](https://github.com/tvofi/heatpump_optimizer/pull/4012) — **open**, machinery target: re-anchor at 95e30c6d40, cap 454 (R11-CARRY-MACHINERY-CHECK)

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
