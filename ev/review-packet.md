# Review packet #4214
head: a57e5e92706c39a611ed3983e3b7020db09e9929
base: 12c3eaaad88b7e2aff3611950c2d1221aa88ada9

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
arch-score / arch-score id=149009467695 queued
budget-raise-gate / budget-raise-gate id=149009467269 queued
cancel-superseded id=149002652982 success
codeql id=149005372874 skipped
codeql / Analyze (actions) id=149009467412 queued
codeql / Analyze (javascript-typescript) id=149009467595 queued
codeql / Analyze (python) id=149009467502 queued
governance id=149005372797 skipped
governance / env-matrix id=149009468016 queued
governance / instrument-self-tests id=149009467673 queued
governance / policy-docs id=149009467792 queued
governance / record id=149009470154 skipped
governance / wave-script id=149009467758 queued
hassfest id=149005372790 skipped
hassfest / hassfest id=149009467584 queued
kernel-points id=149009470604 skipped
prelude id=149002653349 queued
tests id=149005373685 skipped
tests / briefs id=149009467718 queued
tests / closure-scope id=149009467613 queued
tests / mutation id=149009467481 queued
tests / nightly-status id=149009467582 queued
validate id=149005373368 skipped
validate / validate-hacs id=149009467364 queued

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4214's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 149009467673: queued has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 -I tools/audit/seat/selftest_absorb.py verify --repo-dir . --head a57e5e92706c39a611ed3983e3b7020db09e9929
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
index 37db98ea8e..1f3f64bb6e 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -369,6 +369,7 @@
     "tools/coverage/**",
     "tools/devices/**",
     "tools/merge/**",
+    "tools/plan/group_costs.py",
     "tools/plan/replan.py",
     "tools/plan/size_durations.py",
     "tools/policy/agreement.mjs",
@@ -7302,6 +7303,7 @@
     "tools/audit/seat/churn_guard_selftest.py",
     "tools/audit/seat/ci_priority.py",
     "tools/audit/seat/fixtures/churn_3907/world.json",
+    "tools/audit/seat/gh_calls.py",
     "tools/audit/seat/gh_read.py",
     "tools/audit/seat/merge_train.py",
     "tools/audit/seat/owed_watch.py",
@@ -8484,6 +8486,7 @@
     "tools/coverage/**",
     "tools/devices/**",
     "tools/merge/**",
+    "tools/plan/group_costs.py",
     "tools/plan/replan.py",
     "tools/plan/size_durations.py",
     "tools/policy/agreement.mjs",
@@ -9153,6 +9156,7 @@
     "tools/audit/carry_audit.py",
     "tools/audit/merge_throughput.py",
     "tools/audit/seat/bottleneck_check.py",
+    "tools/audit/seat/gh_calls.py",
     "tools/audit/seat/plan_page.py",
     "tools/audit/seat/plan_phases.py",
     "tools/audit/seat/plan_public.py",
@@ -10305,12 +10309,16 @@
     "dev/governance/roles/standing-merge.md",
     "tests/layout.py",
     "tools/audit/carry_audit.py",
+    "tools/audit/seat/gh_read.py",
+    "tools/audit/seat/ledger.py",
+    "tools/audit/seat/merge_train.py",
     "tools/audit/seat/postmerge.py",
     "tools/audit/seat/record_beat.py",
     "tools/audit/seat/ref_privacy.py",
     "tools/audit/seat/roster_edit.py",
     "tools/audit/seat/roster_lib.py",
     "tools/audit/seat/roster_queue.py",
+    "tools/audit/seat/roster_sync.py",
     "tools/audit/seat/topic_grammar.py",
     "tools/policy/budget_raise_gate.py"
    ],
@@ -10536,6 +10544,7 @@
     "tools/coverage/**",
     "tools/devices/**",
     "tools/merge/**",
+    "tools/plan/group_costs.py",
     "tools/plan/replan.py",
     "tools/plan/size_durations.py",
     "tools/policy/agreement.mjs",
@@ -11779,6 +11788,7 @@
     "tests/mutation_ledger/survivor_triage/sysid.py",
     "tests/mutation_ledger/survivor_triage/tariff.py",
     "tests/mutation_ledger/survivor_triage/thermal_model.py",
+    "tests/mutation_ledger/survivor_triage/topology.py",
     "tests/mutation_ledger/survivor_triage/valve_store.py",
     "tests/mutation_ledger/survivor_triage/whatif.py",
     "tests/mutation_ledger/survivor_triage/wood_fuel.py",
@@ -12566,6 +12576,7 @@
     ".claude/workflows/web-fix-wave.js",
     "dev/audit/config/bugclasses.json",
     "tests/throwaway_git.py",
+    "tools/audit/seat/gh_calls.py",
     "tools/audit/seat/roster_lib.py",
     "tools/audit/seat/topic_grammar.py",
     "tools/ci/shards.py",
@@ -13653,6 +13664,7 @@
     "tools/audit/carry_audit.py",
     "tools/audit/merge_throughput.py",
     "tools/audit/seat/bottleneck_check.py",
+    "tools/audit/seat/gh_calls.py",
     "tools/audit/seat/handover_prompt.py",
     "tools/audit/seat/plan_page.py",
     "tools/audit/seat/plan_phases.py",
@@ -14412,6 +14424,7 @@
     "tools/coverage/**",
     "tools/devices/**",
     "tools/merge/**",
+    "tools/plan/group_costs.py",
     "tools/plan/replan.py",
     "tools/plan/size_durations.py",
     "tools/policy/agreement.mjs",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
