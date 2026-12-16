# Review packet #4254
head: 163be34235d00ae3e787e25e39095bef9ee7a1bc
base: 2c6ade6f92050c113e04bef97750dab70f43a447

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=150983294657 success
arch-score / arch-score id=150983038951 success
budget-raise-gate / budget-raise-gate id=150983039046 failure
cancel-superseded id=150982621948 success
codeql id=150982802199 skipped
codeql / Analyze (actions) id=150983038980 success
codeql / Analyze (javascript-typescript) id=150983039028 success
codeql / Analyze (python) id=150983039019 success
gate id=150983330413 failure
governance id=150982801334 skipped
governance / env-matrix id=150983038982 in_progress
governance / instrument-self-tests id=150983038819 in_progress
governance / policy-docs id=150983038836 in_progress
governance / record id=150983041017 skipped
governance / wave-script id=150983038837 success
hassfest id=150982801614 skipped
hassfest / hassfest id=150983038903 success
kernel-points id=150983040380 skipped
pr-contract id=150983331335 skipped
prelude id=150982622329 success
sweep-self id=150983670777 skipped
tests id=150982801825 skipped
tests / arch-instrument id=150983432072 success
tests / briefs id=150983038887 success
tests / browser id=150983432011 in_progress
tests / closure-scope id=150983038856 success
tests / closures id=150983432065 in_progress
tests / coverage id=150983431999 in_progress
tests / fast (3.14, 1/4) id=150983432139 in_progress
tests / fast (3.14, 2/4) id=150983432068 success
tests / fast (3.14, 3/4) id=150983432103 in_progress
tests / fast (3.14, 4/4) id=150983432135 in_progress
tests / mutation id=150983038904 in_progress
tests / nightly-ha id=150983433697 skipped
tests / nightly-status id=150983038826 success
tests / replay id=150983432028 in_progress
tests / typing id=150983432040 success
validate id=150982801709 skipped
validate / validate-hacs id=150983038749 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4254's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
required-red: required context `gate` concluded failure at 163be34235d00ae3e787e25e39095bef9ee7a1bc (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4254's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 150983038819: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE body item 2b560ef4: R11-NIGHTLY-COLD-RANK: R11-NIGHTLY-COLD-RANK resolved on origin/handoff/audit-r11-roster
NOTE body item f87cedde: dismissed:resolved by measurement in this body.
NOTE body item aa33a11b: dismissed:the mode is gone; the instrument's markers behave as its doc states.
NOTE body item c1303dc7: dismissed:the pins are mutation-autofix's lane (ci-autofix.md) and already landed.
CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  ok         tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --seam tests/features_plan.py
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  unverified git diff cf026a6036 HEAD -- tests/features.py
             `git diff` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/closure.py no-copies
             `tests/closure.py` is in the tree at this head
  ok         python3 tools/audit/seat/mutant_run.py --spec <switch-revert, hold-objective-only> --cmd '... section'
             `tools/audit/seat/mutant_run.py` is in the tree at this head
  ok         python3 tests/replay.py --fixture tests/replay/synthetic-dhw-only.json
             `tests/replay.py` is in the tree at this head
  ok         GATE_SCOPE=auto ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/env_drift.py --claims-only origin/main
             `tests/env_drift.py` is in the tree at this head
  ok         tests/closure.py selftest
             `tests/closure.py` is in the tree at this head
  ok         tests/validate.py
             `tests/validate.py` is in the tree at this head
  ok         tests/edge.py
             `tests/edge.py` is in the tree at this head
  ok         tests/backtest.py
             `tests/backtest.py` is in the tree at this head
  ok         tests/arch_score_head.py
             `tests/arch_score_head.py` is in the tree at this head
  ok         tests/boost_drift_replay.py
             `tests/boost_drift_replay.py` is in the tree at this head
  ok         tests/optimality.py
             `tests/optimality.py` is in the tree at this head
  ok         tests/plan_view.py
             `tests/plan_view.py` is in the tree at this head
  ok         node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section
             `dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py` is in the tree at this head
  ok         tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff ccfd5575d4
             `tools/audit/archscore/score.py` is in the tree at this head
  unverified python3 vacuous_probe.py --repo . --head HEAD --base cf026a6036 --body BODY.md
             `vacuous_probe.py` does not look like a path in this tree

FIGURES: 28 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_breach_cost.CMP_BOUND.1c2bedda.json b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_breach_cost.CMP_BOUND.1c2bedda.json
new file mode 100644
index 0000000000..d451630177
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_breach_cost.CMP_BOUND.1c2bedda.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:hot_water_breach_cost CMP_BOUND 1c2bedda",
+  "killed_by": "tests/features_plan.py",
+  "old": "    short = gaps[gaps > SHORTFALL_K]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`short = gaps[gaps >= SHORTFALL_K]`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_breach_cost.RETURN_DEL.190d526d.json b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_breach_cost.RETURN_DEL.190d526d.json
new file mode 100644
index 0000000000..0eadf6fdea
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_breach_cost.RETURN_DEL.190d526d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:hot_water_breach_cost RETURN_DEL 190d526d",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    return shortfall_price(prices) * float(np.sum(short)) if short.size else 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.CLAMP_DROP.a87bb4d8.json b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.CLAMP_DROP.a87bb4d8.json
new file mode 100644
index 0000000000..709e7812bd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.CLAMP_DROP.a87bb4d8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:hot_water_gaps CLAMP_DROP a87bb4d8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    steps = min(planned.size, req.size)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`steps = (planned.size)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.CMP_BOUND.ba9f85cb.json b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.CMP_BOUND.ba9f85cb.json
new file mode 100644
index 0000000000..8a6a660708
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.CMP_BOUND.ba9f85cb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:hot_water_gaps CMP_BOUND ba9f85cb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    planned = planned[1:] if planned.size > req.size else planned",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`planned = planned[1:] if planned.size >= req.size else planned`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.RETURN_DEL.c14d1aad.json b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.RETURN_DEL.c14d1aad.json
new file mode 100644
index 0000000000..5b15ad0549
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/hot_water_gaps.RETURN_DEL.c14d1aad.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:hot_water_gaps RETURN_DEL c14d1aad",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    return req[:steps] - planned[:steps]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/shortfall_price.RETURN_DEL.2535b2a6.json b/tests/mutation_ledger/killed_by/dhw_planner.py/shortfall_price.RETURN_DEL.2535b2a6.json
new file mode 100644
index 0000000000..d61639a133
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/shortfall_price.RETURN_DEL.2535b2a6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:shortfall_price RETURN_DEL 2535b2a6",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    return 1000.0 * (float(np.max(np.abs(prices))) + 1.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.50b6e4ab.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.50b6e4ab.json
deleted file mode 100644
index 6d7a3c4c00..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.CMP_BOUND.50b6e4ab.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._co_optimize CMP_BOUND 50b6e4ab",
-  "killed_by": "tests/guard_pins.py",
-  "old": "            if score < best_score - 1e-9:",
-  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if score <= best_score - 1e-9:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.GUARD_OFF.50b6e4ab.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.GUARD_OFF.50b6e4ab.json
deleted file mode 100644
index 05ace93b1e..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._co_optimize.GUARD_OFF.50b6e4ab.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._co_optimize GUARD_OFF 50b6e4ab",
-  "killed_by": "tests/features.py",
-  "old": "            if score < best_score - 1e-9:",
-  "reason": "Recorded by `mutation_table.py --drain` against 1005e27a6fe2b60ded9fa530e03513c5c35c4ead: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.BOOLOP.02bb0a69.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.BOOLOP.02bb0a69.json
deleted file mode 100644
index 2e2cd23356..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.BOOLOP.02bb0a69.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports BOOLOP 02bb0a69",
-  "killed_by": "tests/guard_pins.py",
-  "old": "            if requirement is not None and dhw_trajectory:",
-  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): BOOLOP (`if requirement is not None or dhw_trajectory:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 02bb0a69 no requirement, no tank shortfall'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.BOOLOP.7b074ff8.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.BOOLOP.7b074ff8.json
new file mode 100644
index 0000000000..2f6cea37d0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.BOOLOP.7b074ff8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports BOOLOP 7b074ff8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            gaps = hot_water_gaps(requirement, dhw_trajectory) if requirement is not None and dhw_trajectory else np.zeros(0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`gaps = hot_water_gaps(requirement, dhw_trajectory) if requirement is not None or dhw_trajectory else np.zeros(0)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.2d734b26.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.2d734b26.json
new file mode 100644
index 0000000000..3d2604dab6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.2d734b26.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CLAMP_DROP 2d734b26",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            shortfall = float(np.max(np.clip(gaps, 0.0, None))) if gaps.size else 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`shortfall = float(np.max((gaps))) if gaps.size else 0.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.499eb4d6.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.499eb4d6.json
deleted file mode 100644
index 3515b726b1..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.499eb4d6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CLAMP_DROP 499eb4d6",
-  "killed_by": "tests/guard_pins.py",
-  "old": "                steps = min(planned.size, req.size)",
-  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`steps = (planned.size)`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 499eb4d6 long tank trajectory on the overlap'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.557edcd3.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.557edcd3.json
deleted file mode 100644
index 5f0e4af353..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.557edcd3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CLAMP_DROP 557edcd3",
-  "killed_by": "tests/guard_pins.py",
-  "old": "                        np.max(np.clip(req[:steps] - planned[:steps], 0.0, None))",
-  "reason": "Recorded by `mutation_table.py --anchor`: CLAMP_DROP (`np.max((req[:steps] - planned[:steps]))`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.979263b5.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.979263b5.json
deleted file mode 100644
index 42d2351126..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.979263b5.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CMP_BOUND 979263b5",
-  "killed_by": "tests/guard_pins.py",
-  "old": "                if steps > 0:",
-  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if steps >= 0:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 979263b5 empty requirement, no shortfall'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.b373b301.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.b373b301.json
deleted file mode 100644
index 9c2503bfca..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.b373b301.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CMP_BOUND b373b301",
-  "killed_by": "tests/guard_pins.py",
-  "old": "                planned = planned[1:] if planned.size > req.size else planned",
-  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`planned = planned[1:] if planned.size >= req.size else planned`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer b373b301 equal-length tank trajectory from its first'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.02bb0a69.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.02bb0a69.json
deleted file mode 100644
index 8d20ac7d74..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.02bb0a69.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports GUARD_OFF 02bb0a69",
-  "killed_by": "tests/features.py",
-  "old": "            if requirement is not None and dhw_trajectory:",
-  "reason": "Recorded by `mutation_table.py --drain` against a1da8d381aa0afd2d1be6753678a8fc6191604ec: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.979263b5.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.979263b5.json
deleted file mode 100644
index 81fe23aa9a..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.979263b5.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports GUARD_OFF 979263b5",
-  "killed_by": "tests/features.py",
-  "old": "                if steps > 0:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.CMP_BOUND.d9b2b8a5.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.CMP_BOUND.d9b2b8a5.json
deleted file mode 100644
index 5c088ae8b4..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.CMP_BOUND.d9b2b8a5.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize CMP_BOUND d9b2b8a5",
-  "killed_by": "tests/guard_pins.py",
-  "old": "                    and candidate.objective_value < fixed_objective - 1e-9",
-  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`and candidate.objective_value <= fixed_objective - 1e-9`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer d9b2b8a5 hold candidate 1e-9 better is not adopted'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.8a193362.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.8a193362.json
new file mode 100644
index 0000000000..c43a5be12e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.8a193362.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize GUARD_OFF 8a193362",
+  "killed_by": "tests/features.py",
+  "old": "                if _better_objective(result, candidate) is candidate:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_avoid_priced_switches.CMP_BOUND.11566350.json b/tests/mutation_ledger/killed_by/optimizer.py/_avoid_priced_switches.CMP_BOUND.11566350.json
deleted file mode 100644
index a5ed8ad60c..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_avoid_priced_switches.CMP_BOUND.11566350.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_avoid_priced_switches CMP_BOUND 11566350",
-  "killed_by": "tests/features.py",
-  "old": "            if score < base - 1e-9:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if score <= base - 1e-9:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_avoid_priced_switches.GUARD_OFF.11566350.json b/tests/mutation_ledger/killed_by/optimizer.py/_avoid_priced_switches.GUARD_OFF.11566350.json
deleted file mode 100644
index 195f6f6c2b..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_avoid_priced_switches.GUARD_OFF.11566350.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_avoid_priced_switches GUARD_OFF 11566350",
-  "killed_by": "tests/features.py",
-  "old": "            if score < base - 1e-9:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.CMP_BOUND.a678edd1.json b/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.CMP_BOUND.a678edd1.json
new file mode 100644
index 0000000000..21850d9166
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.CMP_BOUND.a678edd1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_hot_water_better CMP_BOUND a678edd1",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return total(*candidate) < total(*incumbent) - 1e-9",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return total(*candidate) <= total(*incumbent) - 1e-9`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.RETURN_DEL.a678edd1.json b/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.RETURN_DEL.a678edd1.json
new file mode 100644
index 0000000000..be24bd12bc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.RETURN_DEL.a678edd1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_hot_water_better RETURN_DEL a678edd1",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return total(*candidate) < total(*incumbent) - 1e-9",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.total.RETURN_DEL.736fe21f.json b/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.total.RETURN_DEL.736fe21f.json
new file mode 100644
index 0000000000..db3a8550e3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_hot_water_better.total.RETURN_DEL.736fe21f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_hot_water_better.total RETURN_DEL 736fe21f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return score + hot_water_breach_cost(requirement, tank, h.prices) * opt.config.price_weight",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}


## Review scope: delta (later round over the reviewed head fcfb461f92a9303745b6072102d662faf83e1919)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at fcfb461f92a9303745b6072102d662faf83e1919
Fix review: merge fcfb461f92a9303745b6072102d662faf83e1919

bus-nonce: 98d924d7d98d466ddb0ce5ce9b89b43a
pending-ci: gate

Round: third review of #4254, a later round over the reviewed head 39e4508624b9969b24fb090a71ad59092ab3a41a. Scope: the delta (`## Review scope: delta`), plus the previous verdict's two blocks. The authored delta is three commits: `286a0aee6a` and `854007085f` (tests) and `c83711a36b` (evidence). The other commits are main merges, which `git show --remerge-diff` shows resolved with no hand edit. No commit in the delta touches `custom_components/` from the PR side, so the review is not widened.

## Notes

- Note: hold-row-planted: the D12 separate-store smart-write hold row now prices the fixed target with a planted 1 K step (`fixed_gap_k`), applied to every walk priced before `_derive_hold_schedule` returns. At -5 °C both real walks hold. So the row proves that the hold ranking (`optimizer.py` `_better_objective(result, candidate)`) weighs each side's breach cost. It no longer shows a real walk of the fixed target breaching. This is sound for the mechanism the fix changed, and it is kernel-stable. The physical breach of a separate store on SHORTFALL_K's edge stays untested by design, as the comment states. Carry: dismissed: the ranking is the fix's seam; the physical edge is knife-edge across BLAS kernels and cannot be pinned honestly.
- Note: structure-merge-improved: `tests/structure.py` on the head merged with origin/main `9761df93bf` exits 2 with `1 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED` (`class_excess_loc 16789 -> 16786`, main's improvement). It is not a violation. The PR's `module_excess_loc` raise (21533 -> 21537) is unchanged from the reviewed head and is `budget-raise-gate`'s to approve. Carry: dismissed: re-recorded on main at the merge or the next stamp, not a defect of this diff.

## Evidence

- Head measured: `fcfb461f92a9303745b6072102d662faf83e1919`, equal to the live head (REST `pulls/4254`, `ev/pr.txt`). `review_carry.py 39e45086 fcfb461f` prints `FRESH-REVIEW`. The role contract is current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- Merge with main: `git merge-tree --write-tree origin/main <head>` exits 0. `LEDGER-MERGE: resolved` for `tests/structure_budgets.json` and `tests/closures.json` (`ev/merge_tree.txt`). VERSION, the manifest, `RELEASE_NOTES.md` and both claim files are untouched (three-dot diff empty).
- Block 1 resolved: the switch-pass check left frozen `tests/features.py`. That file now has 106243 lines at the head, the same as origin/main, under the 106244 that `features_frozen_budgets.json` records. `python3 dev/audit/harnesses/features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`, with no seam-home refusal (`ev/features_freeze.txt`). The check is now in `tests/features_plan.py`'s breach-price section, with the same assertions. It builds its horizon and planner from the `optimize` call that hands them to `_avoid_priced_switches`.
- Block 2 resolved: RESULT `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section` at the head prints `ALL 15 BREACH PRICE SECTION CHECKS PASSED` and `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_section_head.txt`). The same run on the head merged with origin/main `9761df93bf` prints the same lines: `red on none` (`ev/kernels_section_merge.txt`).
- RESULT hand mutants, each run from a worktree at the head with the section command (pinned kernel). `m1` changes the switch pass to `if score < kept[0] - 1e-9:` (the switch-revert). It gives `1 of 15 BREACH PRICE SECTION CHECKS FAILED`, the moved switch-pass check, with `walk costs []`: no walk was priced, which is the reason the fix states. `m2` drops `dhw_breach_cost` from `_better_objective` (hold-objective-only). It gives `3 of 15 ... FAILED`, including the smart-write hold row, which reads `priced [(12.76, 1300.0, 12.93, 0.0, 'fixed')]`. `m3` changes the valve hold adoption to compare objectives only. It gives `2 of 15 ... FAILED`, the combi hold row and the smart-write hold row (`ev/mut_m1.txt`, `ev/mut_m2.txt`, `ev/mut_m3.txt`).
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (11 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- Ratchet: `python3 tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED` (`ev/structure_head.txt`). On the merge it reads the advisory in `## Notes` (`ev/structure_merge.txt`).
- Red checks: the body's `## Red checks` answers `tests / fast (3.14)`, the only owed red at the reviewed head (`merge_train.py owed-reds`), with state (b) and cheaper detectors that already exist. `budget-raise-gate` is the raise's designed hold.
- CI at this head: `merge_train.py classify fcfb461f... --pr 4254` read `WAIT fcfb461f92a9303745b6072102d662faf83e1919 pending: gate red: none` on every poll from 07:00 to 07:30 UTC (`ev/classify.log`). Still running at the last read: `tests / fast (3.14, 3/4)`, `tests / coverage`, `tests / closures`, `governance / instrument-self-tests`. `budget-raise-gate` is red as the raise's designed hold. The live `check-runs` are in `ev/check_runs.txt`.
- Not re-derived: the body's `candidates` and `hold` harness counts, the `guard_pins` and `doc_claims` totals, the archscore `dS`, and the `tests / replay` cpu_ratio figures. The body's replay figures come from its own host.

## Delta diff: git diff fcfb461f92a9303745b6072102d662faf83e1919 163be34235d00ae3e787e25e39095bef9ee7a1bc
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 54c0416f4e..df150e1c20 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -226,6 +226,7 @@ from .fabric_learning import (
     HOUSE_LOSS_ALPHA,
     HeatLossLearned,
     LEARNER_TRUST_REGION as _LEARNER_TRUST_REGION,
+    carried_lower_zone,
     fold_buffer_cooling,
     fold_house_heat_loss,
     fold_internal_gains,
@@ -1075,7 +1076,6 @@ async def _replay_interval(
     coord: Any,
     previous_state: Any,
     previous_power: float,
-    outdoor: float,
     previous_time: datetime,
     dt_h: float,
     label: str,
@@ -1083,18 +1083,17 @@ async def _replay_interval(
 ) -> Any:
     """Replay the elapsed interval through the model, or None if it failed.
 
-    The house heat-loss scale and the lower floor's ratio replay the same
-    interval through the same model on the same inputs and differ only in the
-    temperature they read off the prediction, so the replay is one function;
-    ``heat_kw`` is what the interval delivered (:func:`_interval_measured_heat_kw`,
-    or a counter span's), and ``label`` names the learner in the debug line a
-    failed simulation leaves. The inputs, the house meter among them, are read here, on the loop;
-    :func:`_replay_step` runs in the process worker.
+    Every fabric replay (both learners, the slab estimate, the lower zone's carry) runs one
+    interval from ``previous_state``, its outdoor reading included, through the same model;
+    ``heat_kw`` is what the interval delivered (:func:`_interval_measured_heat_kw`, or a
+    counter span's), and ``label`` names the caller in a failed simulation's debug line.
+    The inputs, the house meter among them, are read here, on the loop; :func:`_replay_step`
+    runs in the process worker.
     """
     try:
         return await _await_off_loop(
             coord.hass, _replay_step, coord._thermal_model, previous_state,
-            previous_power, outdoor, coord._current_weather(), dt_h,
+            previous_power, previous_state.outdoor_temperature, coord._current_weather(), dt_h,
             previous_time.hour + previous_time.minute / 60.0,
             heat_kw, coord._flow_bias.house_heat_kw,
         )
@@ -1103,6 +1102,21 @@ async def _replay_interval(
         return None
 
 
+async def _closed_carrying_lower_zone(coord: Any) -> FabricInterval | None:
+    """``_close_fabric_interval``; on two zones with no lower-floor sensor, the new baseline's lower zone the model's.
+
+    The room stand-in opened every replay cold of that zone, learnt as house loss: the replay carries it (``carried_lower_zone``)
+    for its readers, the house learner and a counter span opened here, neither folding without a room (``learner_room_unread``).
+    """
+    ctx, opening = _ctx_of(coord), coord._last_house_sample
+    interval: FabricInterval | None = coord._close_fabric_interval()
+    if opening is not None and ctx._thermal_params.two_zone_enabled and not ctx._config.lower_floor_temp_entity and learner_room_unread(ctx._config) is None:
+        end = interval and await _replay_interval(coord, interval.state, interval.power, interval.start, interval.dt_h,
+                                                  "Lower zone carry", _interval_measured_heat_kw(coord))
+        coord._last_house_sample = carried_lower_zone(coord._last_house_sample, opening, end)
+    return interval
+
+
 async def _propagated_slab(coord: Any, prior: Any, prior_at: datetime | None) -> float | None:
     """The unsensed slab, advanced from ``prior`` by the heat the meter says was delivered.
 
@@ -1124,7 +1138,7 @@ async def _propagated_slab(coord: Any, prior: Any, prior_at: datetime | None) ->
         space_served=a.observed or signals.space_heat or not signals.mode_observed,
     )
     if kw is not None and prior_at is not None and 0.0 < dt_h <= HOUSE_LOSS_MAX_SAMPLE_HOURS and (state := await _replay_interval(
-        coord, prior, kw, prior.outdoor_temperature, prior_at, dt_h, "Slab estimate",
+        coord, prior, kw, prior_at, dt_h, "Slab estimate",
         _interval_measured_heat_kw(coord),
     )) is not None:
         return float(state.slab_temperature)
@@ -1193,8 +1207,7 @@ async def _replay_fabric(coord: Any, interval: FabricInterval, heat_kw: float |
     basis before it runs (:func:`_async_earn_heat_basis`).
     """
     await _async_earn_heat_basis(coord, heat_kw)
-    return await _replay_interval(coord, interval.state, interval.power, interval.state.outdoor_temperature,
-                                  interval.start, interval.dt_h, label, heat_kw)
+    return await _replay_interval(coord, interval.state, interval.power, interval.start, interval.dt_h, label, heat_kw)
 
 
 async def _async_learn_heat_span(coord: Any, clean: dict[str, bool]) -> None:
@@ -5590,10 +5603,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
     def _close_fabric_interval(self) -> FabricInterval | None:
         """Close the elapsed interval for both fabric learners; advance the baseline.
 
-        The one place the baseline moves, before either learner reads it, so
-        neither compares the current state against itself whatever order they
-        run in. ``None`` -- no sample this cycle for either -- without a
-        baseline, without a trustworthy power, or outside the interval bounds.
+        The one place it moves (``FabricInterval``). ``None`` -- no sample this cycle
+        for either -- without a baseline or a trustworthy power, or outside the interval bounds.
 
         The action that governed the elapsed interval is the one in
         ``_current_action`` *right now*: the learners run before this cycle's
@@ -5601,12 +5612,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         the previous cycle -- exactly the interval being replayed. The old
         snapshot taken a cycle earlier was one action further back, and under
         bang-bang price scheduling that off-by-one injected a spurious residual
-        an order of magnitude above the learning signal. Measured where a meter
-        exists (v4.0.5): replaying the *commanded* power attributed every
-        delivery shortfall to the heat loss coefficient, and a configured meter
-        that is stale or contaminated leaves nothing trustworthy to replay --
-        a skipped interval loses convergence, a wrong power replayed corrupts
-        a persisted parameter.
+        an order of magnitude above the learning signal. The power is
+        ``_interval_space_power``'s (v4.0.5), whose ``None`` skips the interval:
+        a skipped one loses convergence, a wrong power replayed corrupts a persisted parameter.
         """
         now = dt_util.now()
         previous_state, previous_time = self._last_house_sample, self._last_house_sample_time
@@ -5636,10 +5644,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         the aperture's error into the heat loss, at a value that looks
         converged.
 
-        The Newton step: predicted room change is linear in UA with slope
-        ``-(T_room - T_out)·Δt / C_room``, so a residual of ``e`` degrees
-        implies ``ΔUA = -e·C_room / (ΔT·Δt)``, a multiplicative scale on the
-        configured coefficient, the right shape for two zones with one indoor
+        The Newton step is :func:`fold_house_heat_loss`'s, a multiplicative scale on
+        the configured coefficient: the right shape for two zones with one indoor
         sensor. ``interval`` is the one ``_close_fabric_interval`` closed for
         both fabric learners, or a closed counter span with its measured
         ``span_heat_kw``, whose gates held on every cycle
@@ -5727,8 +5733,6 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             return log_skip(clean, "house heat loss", "sunlit interval")
         self._fold_internal_gains(previous_time, previous_state, residual, dt_h)
 
-        # Current effective coefficient, i.e. what actually produced the
-        # prediction, so the Newton step is taken about the right point.
         step = fold_house_heat_loss(self._house_heat_loss_scale, params, residual, delta_t, dt_h)
         if step is None:
             return clean
@@ -5752,15 +5756,13 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
     async def _async_learn_interval(self, prior: ThermalState, *, slab_unsensed: bool) -> float | None:
         """The elapsed interval's learners; the slab seed.
 
-        The interval is closed once, by ``_close_fabric_interval``, before either
-        fabric learner (#2249): both replay the same window, so their order
-        decides only which fit sees the other's update first. Closing it advances
-        the baseline, so its time is read first. ``slab_unsensed``: the slab
-        advanced from ``prior`` (`_propagated_slab`), else ``None``. A heat
-        counter's span folds last, on every learner's gates (#2261).
+        The interval is closed once, before either fabric learner (``FabricInterval``,
+        #2249); closing it advances the baseline, so its time is read first.
+        ``slab_unsensed``: the slab advanced from ``prior`` (`_propagated_slab`), else
+        ``None``. A heat counter's span folds last, on every learner's gates (#2261).
         """
         prior_at = self._last_house_sample_time
-        interval = self._close_fabric_interval()
+        interval = await _closed_carrying_lower_zone(self)
         clean = {"lower": await self._async_learn_lower_floor_loss(interval)}
         clean["house"] = await self._async_learn_house_heat_loss(interval)
 
@@ -6514,12 +6516,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             self._floor_return_temp = floor_return.value
             slab_seed.seed(self._thermal_model, state, floor_return.value, self._pump_signals, loop_stopped)
 
-        # The lower zone's room temperature: only a real thermometer carries
-        # information about it. The floor return is a WATER temperature,
-        # typically 3-9 K above the air, so it drives the slab estimate above
-        # and never stands in here; without a lower-floor thermometer the room
-        # temperature does (the last-resort seed below), and a repair issue
-        # says so.
+        # The lower zone: only a thermometer carries information about it (the floor return is
+        # WATER, 3-9 K above the air, and seeds the slab above). Without one the room temperature
+        # stands in (the last-resort seed below; a repair issue says so), and on two zones the
+        # learners' baseline carries the model's (``_closed_carrying_lower_zone``).
         lower_floor = reader.read(CONF_LOWER_FLOOR_TEMP_ENTITY)
         if lower_floor.ok:
             state.lower_floor_temperature = lower_floor.value
diff --git a/custom_components/heatpump_optimizer/fabric_learning.py b/custom_components/heatpump_optimizer/fabric_learning.py
index 5bb5a94312..2288b55a04 100644
--- a/custom_components/heatpump_optimizer/fabric_learning.py
+++ b/custom_components/heatpump_optimizer/fabric_learning.py
@@ -11,6 +11,7 @@ from __future__ import annotations
 
 import logging
 from collections.abc import Mapping
+from dataclasses import replace
 from datetime import datetime
 from typing import Any, NamedTuple
 
@@ -117,6 +118,15 @@ def learned_zone_temperature(
     return state.room_temperature
 
 
+def carried_lower_zone(baseline: ThermalState, opening: ThermalState, end: ThermalState | None) -> ThermalState:
+    """``baseline`` with the lower zone the model carried over the interval: the replay's ``end``, else the ``opening``'s.
+
+    For a lower zone nothing measures, whose state holds the room temperature: the value the
+    next interval's replay opens at (R11-D12-TWOZONE-NO-LOWER-LEARNER).
+    """
+    return replace(baseline, lower_floor_temperature=(end or opening).lower_floor_temperature)
+
+
 def zone_capacity(params: ThermalParameters) -> float:
     """The thermal mass the #36 and #53 folds scale a residual by (same zone)."""
     return house_loss_terms(params)[1]
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index 0fef114457..bc730df4ce 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -2381,6 +2381,13 @@ def idle_codes(
     return list(codes.tolist())
 
 
+def _idle_caps(caps: np.ndarray | None, floor: float | None) -> np.ndarray | None:
+    """``caps`` as the idle classifiers read them: a cap under a clamped
+    pump's ``floor`` leaves no level to run at, so it reads 0 (``idle_fuse``)."""
+    under = runs.off_under_floor(None, caps, floor)
+    return caps if under is None or caps is None else np.where(under, 0.0, caps)
+
+
 def _heating_draws(
     power: np.ndarray, other: np.ndarray | None
 ) -> tuple[np.ndarray, np.ndarray | None]:
@@ -2585,6 +2592,7 @@ def _dhw_reason_list(
     legionella_step: int | None,
     floors: np.ndarray | None,
     surplus: np.ndarray | None,
+    caps: np.ndarray | None,
 ) -> list[str]:
     """Hot-water reasons for a result, including when the caller has no windows.
 
@@ -2604,7 +2612,7 @@ def _dhw_reason_list(
                 dhw_power, window, ready_arr, legionella_step, n,
                 idle=IdleContext(
                     prices=h.prices, level=dhw_temps, floor=floors,
-                    surplus=surplus, other=space_power, caps=h.power_caps_extra,
+                    surplus=surplus, other=space_power, caps=caps,
                 ),
             ),
             h.dhw_pins,
@@ -4117,6 +4125,7 @@ class HeatPumpOptimizer:
         grid = self._grid_report(total_power, baseline_load, h.dt, h.start_time, h.compressor_running)
         upper_setpoints, lower_setpoints = self._zone_setpoints(space_power)
         room = upper_temps if self.model.params.two_zone_enabled else room_temps
+        idle_caps = _idle_caps(h.power_caps_extra, _duty_floor(self))
         source_report = fuel_report(h.source_cost, source_kw, h.dt)
 
         return OptimizationResult(
@@ -4173,7 +4182,7 @@ class HeatPumpOptimizer:
                         self._pv_surplus,
                         h.n_steps,
                         other=dhw_power,
-                        caps=h.power_caps_extra,
+                        caps=idle_caps,
                     ), room, h.temp_min_bounds, h.room_lifts),
                     h.space_pins,
                 ),
@@ -4182,7 +4191,7 @@ class HeatPumpOptimizer:
             space_drivers=slot_drivers.space_drivers(h, room, self.model.params.max_electrical_power),
             dhw_reasons=_dhw_reason_list(
                 h, space_power, dhw_power, dhw_temps, dhw_in_window, dhw_ready,
-                dhw_legionella_step, dhw_floors, self._pv_surplus,
+                dhw_legionella_step, dhw_floors, self._pv_surplus, idle_caps,
             ),
             price_known=self._price_known_list(h.n_steps),
             projected_peak_kw=grid["peak_kw"],
@@ -4594,7 +4603,9 @@ class HeatPumpOptimizer:
         power_caps_extra = limits.power_caps_extra
         min_temp_margins, min_temp_floors = limits.min_temp_margins, limits.min_temp_floors
         space_blocked, dhw_blocked = limits.space_blocked, limits.dhw_blocked
-        off_steps, quiet_actions = limits.off_steps, limits.quiet_actions
+        # A cap under a clamped pump's floor is an Off step (the ceiling wins).
+        off_steps = runs.off_under_floor(limits.off_steps, power_caps_extra, _duty_floor(self))
+        quiet_actions = limits.quiet_actions
 
         n_steps = min(len(prices), len(outdoor_temps), self.config.n_steps)
         dt = self.config.dt_hours
@@ -5019,12 +5030,12 @@ class HeatPumpOptimizer:
         throttling = mixing_valve.is_throttling(
             self.model.params.mixing_valve_mode
         )
+        p_max = self.model.params.max_electrical_power
         power_caps: np.ndarray | None = None
         caps_extra_arr: np.ndarray | None = None
-        if throttling or power_caps_extra is not None or space_blocked:
-            power_caps = np.full(
-                n_steps, self.model.params.max_electrical_power
-            )
+        off_mask = _padded_mask(off_steps, n_steps)
+        if throttling or power_caps_extra is not None or space_blocked or off_mask is not None:
+            power_caps = np.full(n_steps, p_max)
         if space_blocked:
             # The mode gate rides the space-heating ceiling rather than being
             # a mechanism of its own: ``power_caps`` is already the one place
@@ -5032,36 +5043,20 @@ class HeatPumpOptimizer:
             # the fuse guard and the buffer cap by minimum, and — unlike a
             # pin — nothing in this function can relax it.
             power_caps = np.zeros(n_steps, dtype=float)
-        off_mask = _padded_mask(off_steps, n_steps)
         if off_mask is not None:
             # #1910 (D1): a quiet Off window's space half rides the SAME
             # array, as a deliberate zero at exactly its own steps. The zero
             # is not floored — refusing to plan is the point of the window —
             # and it survives the elementwise minimum below because the
             # extra caps are clipped to >= 0.
-            if power_caps is None:
-                power_caps = np.full(
-                    n_steps, self.model.params.max_electrical_power
-                )
+            assert power_caps is not None
             power_caps = np.where(off_mask, 0.0, power_caps)
         if power_caps_extra is not None:
-            # The branch above ran for this same condition, so the ceiling
-            # exists; the minimum below is against a real array.
+            # The ceiling exists (built above for this same condition); a
+            # short series is padded at nameplate.
             assert power_caps is not None
-            extra = np.clip(
-                np.asarray(power_caps_extra, dtype=float), 0.0, None
-            )
-            if extra.size < n_steps:
-                extra = np.concatenate(
-                    [
-                        extra,
-                        np.full(
-                            n_steps - extra.size,
-                            self.model.params.max_electrical_power,
-                        ),
-                    ]
-                )
-            caps_extra_arr = extra[:n_steps]
+            extra = np.clip(np.asarray(power_caps_extra, dtype=float)[:n_steps], 0.0, None)
+            caps_extra_arr = np.pad(extra, (0, n_steps - extra.size), constant_values=p_max)
             power_caps = np.minimum(power_caps, caps_extra_arr)
         return throttling, power_caps, caps_extra_arr
 
@@ -5334,7 +5329,7 @@ class HeatPumpOptimizer:
         )
         if refused is None:
             return False
-        changed = False
+        changed, floor = False, _duty_floor(self)
         for i in np.nonzero(refused > 1e-9)[0]:
             # The shared marginal-COP helper (v4.0.5): this loop was the one
             # optimizer site already converting at the dynamics' flow-derated
@@ -5351,6 +5346,8 @@ class HeatPumpOptimizer:
             # Slightly under, or float noise re-trips the same step and burns
             # a repair round confirming it.
             new_cap = max(0.0, allowed) * 0.999
+            if runs.off_under_floor(None, [new_cap], floor) is not None:
+                new_cap = 0.0  # under a clamped pump's floor: the step is off
             if new_cap < float(power_caps[i]) - 1e-9:
                 power_caps[i] = new_cap
                 changed = True
diff --git a/custom_components/heatpump_optimizer/runs.py b/custom_components/heatpump_optimizer/runs.py
index ebf576af5a..13df9ed50e 100644
--- a/custom_components/heatpump_optimizer/runs.py
+++ b/custom_components/heatpump_optimizer/runs.py
@@ -97,6 +97,24 @@ def floor_kw(floor: float) -> float:
     return max(float(floor), MIN_RUNNING_DRAW_KW)
 
 
+def off_under_floor(off: Any, caps: Any, floor: float | None) -> Any:
+    """The Off mask ``off`` widened by every step whose cap is under ``floor``.
+
+    A pump that cannot run under its floor cannot run under such a cap either,
+    so the ceiling wins and the step is off for both channels. ``off`` itself,
+    the same object, when there is no floor, no cap or no such step; the
+    union is as long as the longer of the two.
+    """
+    if floor is None or caps is None:
+        return off
+    under = np.asarray(caps, dtype=float) < float(floor) - _SLACK
+    if not bool(np.any(under)):
+        return off
+    mask = np.zeros(0, dtype=bool) if off is None else np.asarray(off, dtype=bool)
+    n = max(mask.size, under.size)
+    return np.pad(mask, (0, n - mask.size)) | np.pad(under, (0, n - under.size))
+
+
 def steps_at_least(span: timedelta, dt_hours: float) -> int:
     """Whole plan steps covering ``span``, at least one."""
     return max(1, int(np.ceil(span.total_seconds() / 3600.0 / dt_hours - _SLACK)))
diff --git a/dev/audit/harnesses/twozone_lower_carry.py b/dev/audit/harnesses/twozone_lower_carry.py
new file mode 100644
index 0000000000..adc81f1f16
--- /dev/null
+++ b/dev/audit/harnesses/twozone_lower_carry.py
@@ -0,0 +1,124 @@
+#!/usr/bin/env python3
+"""R11-D12-TWOZONE-NO-LOWER-LEARNER: the house scale on two zones with no lower-floor sensor.
+
+    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py \
+        [--power 1.43] [--cycles 96] [--truth-scale 1.0]
+
+A closed loop of the real ``HeatPumpOptimizerCoordinator._update_current_state`` on a
+two-zone plant stepped by a frozen copy of the coordinator's own ThermalModel (its
+``house_heat_loss_scale`` set to --truth-scale), at the plant's steady state under the
+commanded --power, outdoor -3 C, dark 0.5 h cycles; the indoor sensor reads the true upper
+floor and the interval's start slab is the true one (an oracle slab, both arms alike).
+Arms: ``lower`` maps a lower-floor sensor reading the truth (the null control);
+``no_lower`` maps none, the finder's ``indoor_no_lower`` cell
+(dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py); ``no_lower_no_indoor`` maps
+neither, where no learner reads the carry and it replays nothing.
+
+Each arm prints one CELL line: the learned ``house_scale`` (a perfectly informed learner owes
+--truth-scale), the fabric baseline's lower zone (``coord._last_house_sample``) beside the true
+one, the carry's mean wall time per cycle and its count of replays
+(``coordinator._closed_carrying_lower_zone``, timed whole, the interval's close included, and
+``coordinator._replay_interval`` calls labelled ``Lower zone carry``; ``-`` where the tree has no
+carry). Perturbation: --truth-scale 1.2 or 0.8 moves both arms' house_scale
+toward it, which a learner frozen on the no_lower arm (the losing alternative) cannot follow.
+"""
+import asyncio
+import copy
+import os
+import sys
+import time
+from dataclasses import replace
+from datetime import timedelta
+
+for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
+    os.environ.setdefault(k, "1")
+sys.path[:0] = ["tests", "custom_components"]
+argv = sys.argv[1:]
+
+
+def opt(n, d):
+    return float(argv[argv.index(n) + 1]) if n in argv else d
+
+
+P, N, SCALE = opt("--power", 1.43), int(opt("--cycles", 96)), opt("--truth-scale", 1.0)
+sys.argv = sys.argv[:1]
+import logging  # noqa: E402
+
+from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
+from homeassistant.util import dt as dt_util  # noqa: E402
+from heatpump_optimizer import coordinator as C  # noqa: E402
+from heatpump_optimizer.thermal_model import ThermalState  # noqa: E402
+
+logging.disable(logging.CRITICAL)
+OUT, DT = -3.0, 0.5
+spent = []
+replays = []
+_carry, _replay = getattr(C, "_closed_carrying_lower_zone", None), C._replay_interval
+if _carry is not None:
+    async def _timed(*a, **k):
+        t0 = time.perf_counter()
+        try:
+            return await _carry(*a, **k)
+        finally:
+            spent.append(time.perf_counter() - t0)
+
+    async def _counted(coord, *a):
+        if "Lower zone carry" in a:
+            replays.append(1)
+        return await _replay(coord, *a)
+    C._closed_carrying_lower_zone, C._replay_interval = _timed, _counted
+
+
+def read(hass, entity, value):
+    hass.states.set(entity, FakeState(str(round(value, 3)), attributes={"unit_of_measurement": "°C"}))
+
+
+def arm(name, lower, indoor=True):
+    cfg = {"tibber_token": "x", "weather_entity": "weather.home",
+           "outdoor_temp_entity": "sensor.outdoor", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
+    if indoor:
+        cfg["indoor_temp_entity"] = "sensor.indoor"
+    if lower:
+        cfg["lower_floor_temp_entity"] = "sensor.lower"
+    hass = FakeHass()
+    coord = C.HeatPumpOptimizerCoordinator(hass, FakeEntry(data=cfg, entry_id=f"tlc_{name}"))
+    assert coord._ctx._thermal_params.two_zone_enabled
+    truth_model = copy.deepcopy(coord._thermal_model)
+    truth_model.params = replace(truth_model.params, house_heat_loss_scale=SCALE)
+    truth = ThermalState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0,
+                         slab_temperature=24.0, outdoor_temperature=OUT)
+    for _ in range(3000):
+        truth = truth_model.simulate_step(truth, P, OUT, wind_speed=0.0, precipitation=0.0, solar_radiation=0.0,
+                                          dt_hours=DT, hour_of_day=1.0)
+    truth = replace(truth, room_temperature=truth.upper_floor_temperature)
+    t = dt_util.now().replace(hour=1, minute=0, second=0, microsecond=0)
+    spent.clear()
+    replays.clear()
+    prev = None
+    for _ in range(N):
+        read(hass, "sensor.outdoor", OUT)
+        read(hass, "sensor.indoor", truth.upper_floor_temperature)
+        if lower:
+            read(hass, "sensor.lower", truth.lower_floor_temperature)
+        dt_util.freeze(t)
+        if coord._last_house_sample is not None and prev is not None:
+            coord._last_house_sample = replace(coord._last_house_sample, slab_temperature=prev.slab_temperature)
+        coord._current_action = {"power": P}
+        asyncio.run(coord._update_current_state())
+        prev = truth
+        w = coord._current_weather()
+        truth = truth_model.simulate_step(truth, P, OUT, wind_speed=w[0], precipitation=w[1], solar_radiation=0.0,
+                                          dt_hours=DT, hour_of_day=t.hour + t.minute / 60.0)
+        truth = replace(truth, room_temperature=truth.upper_floor_temperature)
+        t += timedelta(hours=DT)
+    dt_util.freeze(None)
+    carry = f"{1e3 * sum(spent) / len(spent):.3f}ms/{len(spent)}\treplays={len(replays)}" if spent else "-"
+    print(f"CELL {name}\thouse_scale={coord._house_heat_loss_scale:.4f}\ttruth_scale={SCALE}"
+          f"\tbaseline_lower={coord._last_house_sample.lower_floor_temperature:.3f}"
+          f"\ttrue_lower={truth.lower_floor_temperature:.3f}\ttrue_upper={truth.upper_floor_temperature:.3f}"
+          f"\tcarry={carry}\tpower={P}\tcycles={N}")
+
+
+arm("lower", True)
+arm("no_lower", False)
+arm("no_lower_no_indoor", False, indoor=False)
diff --git a/dev/audit/rounds/round11/D12-survey-p3/axes_probe.py b/dev/audit/rounds/round11/D12-survey-p3/axes_probe.py
new file mode 100644
index 0000000000..6daf76e389
--- /dev/null
+++ b/dev/audit/rounds/round11/D12-survey-p3/axes_probe.py
@@ -0,0 +1,107 @@
+import asyncio, importlib.util, logging, os, sys
+for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
+    os.environ.setdefault(k, "1")
+sys.path[:0] = ["tests", "custom_components"]
+spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
+S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
+from harness import FakeState
+from heatpump_optimizer import const as c, quiet_windows as Q, optimizer as OPT, coordinator as CO
+from heatpump_optimizer.thermal_model import levels_clamped
+import numpy as np
+async def _direct(hass, fn, *args):
+    return fn(*args)
+CO._await_process = _direct
+logging.disable(logging.CRITICAL)
+PMAX, PMIN = 3.5, 3.0
+SEEN = {}
+_orig = Q.compose_with_silent
+def _spy(caps, *a, **k):
+    out = _orig(caps, *a, **k); SEEN["caps"] = None if out.caps is None else np.array(out.caps, dtype=float); return out
+Q.compose_with_silent = _spy
+_rep = OPT.HeatPumpOptimizer._repair_throttled_buffer_caps
+def _rspy(self, weather, init, result, power_caps, *a, **k):
+    out = _rep(self, weather, init, result, power_caps, *a, **k)
+    SEEN["repair"] = np.array(power_caps, dtype=float); return out
+OPT.HeatPumpOptimizer._repair_throttled_buffer_caps = _rspy
+
+def row(name, extra=None, states_extra=None, dhw=True, window="00:00-23:59", pin=None, legion_hours=None, src="silent"):
+    base = dict(S.GEN_BASE)
+    if not dhw:
+        base = {k: v for k, v in base.items() if k not in (c.CONF_DHW_TANK_VOLUME, c.CONF_DHW_TEMP_ENTITY)}
+        base[c.CONF_DHW_ENABLED] = False
+    cfg = {**base, **S.METERED_FREQ, c.CONF_COMPRESSOR_MODULATION: "on_off",
+           c.CONF_HEAT_PUMP_MIN_POWER: PMIN, c.CONF_HEAT_PUMP_MAX_POWER: PMAX}
+    if src == "silent":
+        cfg[c.CONF_SILENT_MODE_WINDOWS] = window; cfg[c.CONF_SILENT_MODE_FRACTION] = 0.6
+    cfg.update(extra or {})
+    states = {**S.GEN_STATES, **{k: FakeState(v.state, attributes=dict(v.attributes)) for k, v in S.METERED_STATES.items()}}
+    states.update(states_extra or {})
+    if not dhw:
+        states.pop("sensor.dhw", None)
+    hass, coord = S.build(cfg, states, entry_id=f"ax_{name}")
+    if pin is not None:
+        coord._manual_pins = lambda now, n: (None, pin(n))
+    if legion_hours is not None:
+        async def _obs(t, r): return legion_hours
+        coord._legionella.async_observe = _obs
+    SEEN.clear()
+    asyncio.run(coord._async_update_data())
+    r = coord._optimization_result
+    sp = np.asarray(r.power_schedule, dtype=float)
+    dh = np.asarray(r.dhw_power_schedule or np.zeros_like(sp), dtype=float)[: sp.size]
+    tot = sp + dh
+    cap = SEEN.get("caps")
+    capv = np.full(sp.size, np.inf) if cap is None else np.pad(cap[: sp.size], (0, max(0, sp.size - cap.size)), constant_values=np.inf)
+    incap = capv < PMAX - 1e-6
+    over = int(np.sum(tot > capv + 1e-3)); sub = int(np.sum((tot > 1e-6) & (tot < PMIN - 1e-3)))
+    pi = r.predictive_info or {}
+    rep, rep_s = SEEN.get("repair"), "-"
+    if rep is not None:
+        rv = np.pad(rep[: sp.size], (0, max(0, sp.size - rep.size)), constant_values=np.inf)
+        rep_s = f"repair_under_pmin={int(np.sum(rv < PMIN - 1e-9))} over_repair={int(np.sum(sp > rv + 1e-3))}"
+    x = ""
+    if pin is not None:
+        on = np.where(np.asarray(pin(sp.size)) >= 0.5)[0]
+        x += f" pins_active={r.manual_pins_active} dhw_at_pin={round(float(dh[on].sum()), 3)} released_dhw={len(r.manual_released_dhw or [])}"
+    if legion_hours is not None:
+        x += f" legion_due={pi.get('dhw_legionella_due')} legion_hour={pi.get('dhw_legionella_step_hour')}"
+    print(f"ROW {name} clamped={levels_clamped(cfg)} incap={int(incap.sum())}/{sp.size}\tover={over}\tmax_kw={round(float(tot.max(initial=0.0)),3)}"
+          f"\tsub_floor={sub}\tbreach_c={pi.get('power_cap_breach_c')}\tdhw_floor_breach_c={pi.get('dhw_floor_breach_c')}"
+          f"\tdhw_kwh={round(float(dh.sum())*0.25,3)}\tdhw_kwh_outside={round(float(dh[~incap].sum())*0.25,3)}\t{rep_s}{x}", flush=True)
+
+def pin_on(n):
+    p = np.full(n, np.nan); p[8:12] = 1.0; return p
+VALVE = {c.CONF_MIXING_VALVE_MODE: "smart_write", c.CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve", c.CONF_MIXING_VALVE_TARGET: 22.0}
+VST = {"number.valve": S.T(21, min=15, max=30, step=0.5)}
+BUF = {c.CONF_BUFFER_TANK_VOLUME: 200.0, c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf"}
+LEG = {c.CONF_DHW_LEGIONELLA_ENABLED: True, c.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 7}
+ROWS = {
+  "C0": dict(),
+  "V1": dict(extra=VALVE, states_extra=VST),
+  "V2": dict(extra={**VALVE, **BUF}, states_extra={**VST, "sensor.buf": S.T(40.0)}),
+  "V3": dict(src="none", extra={**VALVE, **BUF, c.CONF_BUFFER_TANK_VOLUME: 50.0, c.CONF_BUFFER_MAX_TEMP: 45.0},
+             states_extra={**VST, "sensor.buf": S.T(44.5), "sensor.outdoor": S.T(10.0)}),
+  "V4a": dict(src="none", extra=VALVE, states_extra=VST),
+  "V4b": dict(src="none", extra={**VALVE, **BUF}, states_extra={**VST, "sensor.buf": S.T(40.0)}),
+  "B1": dict(extra=BUF, states_extra={"sensor.buf": S.T(40.0)}),
+  "Z1": dict(extra={c.CONF_TWO_ZONE_MODE: "on", c.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower"}, states_extra={"sensor.lower": S.T(20.0)}),
+  "X1": dict(extra={c.CONF_EXTERNAL_HEAT_ENABLED: True, c.CONF_EXTERNAL_HEAT_ENTITY: "sensor.flue"}, states_extra={"sensor.flue": S.T(120.0)}),
+  "S1": dict(extra={c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.supply", c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.return",
+                    c.CONF_INDOOR_HUMIDITY_ENTITY: "sensor.rh", c.CONF_HOUSE_POWER_ENTITY: "sensor.house_power"},
+             states_extra={k: S.REF_STATES[k] for k in ("sensor.supply", "sensor.return", "sensor.rh", "sensor.house_power")}),
+  "E1": dict(extra={c.CONF_BUILDING_PRESET_ENABLED: True, c.CONF_BUILDING_STRUCTURE: "concrete_slab", c.CONF_BUILDING_ERA: "1980_2005",
+                    c.CONF_BUILDING_FOUNDATION: "none", c.CONF_UPPER_EMITTER: "floor", c.CONF_LOWER_EMITTER: "floor"}),
+  "K1": dict(extra={c.CONF_DHW_COMBI_TANK_ENABLED: True}),
+  "L1": dict(extra=LEG, legion_hours=7 * 24 - 8.0),
+  "L0": dict(extra=LEG, legion_hours=7 * 24 - 8.0, src="none"),
+  "F1": dict(pin=pin_on),
+  "P1": dict(window="22:00-06:00"),
+  "P2": dict(window="22:00-06:00", dhw=False),
+}
+for name, kw in ROWS.items():
+    if sys.argv[1:] and name not in sys.argv[1:]:
+        continue
+    try:
+        row(name, **kw)
+    except Exception as e:  # a row that cannot be built is reported, never dropped
+        print(f"ROW {name} ERROR {type(e).__name__}: {e}", flush=True)
diff --git a/dev/audit/rounds/round11/D12-survey-p3/clamped_caps_matrix.py b/dev/audit/rounds/round11/D12-survey-p3/clamped_caps_matrix.py
new file mode 100644
index 0000000000..63e747856c
--- /dev/null
+++ b/dev/audit/rounds/round11/D12-survey-p3/clamped_caps_matrix.py
@@ -0,0 +1,60 @@
+import asyncio, importlib.util, logging, os, sys
+for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
+    os.environ.setdefault(k, "1")
+sys.path[:0] = ["tests", "custom_components"]
+spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
+S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
+from harness import FakeState
+from heatpump_optimizer import const as c, quiet_windows as Q
+from heatpump_optimizer.thermal_model import levels_clamped
+import numpy as np
+logging.disable(logging.CRITICAL)
+PMAX = 3.5
+SEEN = {}
+_orig = Q.compose_with_silent
+def _spy(caps, *a, **k):
+    out = _orig(caps, *a, **k); SEEN["caps"] = None if out.caps is None else np.array(out.caps, dtype=float); return out
+Q.compose_with_silent = _spy
+
+def run(mod, pmin, src, dhw):
+    base = dict(S.GEN_BASE)
+    if not dhw:
+        base = {k: v for k, v in base.items() if k not in (c.CONF_DHW_TANK_VOLUME, c.CONF_DHW_TEMP_ENTITY)}
+        base[c.CONF_DHW_ENABLED] = False
+    surf = dict(S.METERED_FREQ); states_s = dict(S.METERED_STATES)
+    if mod == "auto":
+        surf.pop(c.CONF_COMPRESSOR_FREQ_SENSOR); states_s.pop("sensor.hz")
+    cfg = {**base, **surf, c.CONF_COMPRESSOR_MODULATION: mod,
+           c.CONF_HEAT_PUMP_MIN_POWER: pmin, c.CONF_HEAT_PUMP_MAX_POWER: PMAX}
+    if src == "silent":
+        cfg[c.CONF_SILENT_MODE_WINDOWS] = "00:00-23:59"; cfg[c.CONF_SILENT_MODE_FRACTION] = 0.6
+    elif src == "fuse":
+        cfg[c.CONF_FUSE_GUARD_ENABLED] = True; cfg[c.CONF_MAIN_FUSE_A] = 9.13; cfg[c.CONF_MAIN_FUSE_PHASES] = 1
+    elif src == "envelope":
+        cfg[c.CONF_CAPACITY_CURVE_ENABLED] = True
+    states = {**S.GEN_STATES, **{k: FakeState(v.state, attributes=dict(v.attributes)) for k, v in states_s.items()}}
+    if not dhw:
+        states.pop("sensor.dhw", None)
+    hass, coord = S.build(cfg, states, entry_id=f"m_{mod}_{pmin}_{src}_{dhw}")
+    if src == "envelope":
+        coord._capacity_envelope = {b: [0.1, 10] for b in range(-20, 20)}
+    SEEN.clear()
+    asyncio.run(coord._async_update_data())
+    r = coord._optimization_result
+    sp = np.asarray(r.power_schedule, dtype=float)
+    dh = np.asarray(r.dhw_power_schedule or np.zeros_like(sp), dtype=float)[: sp.size]
+    tot = sp + dh
+    cap = SEEN.get("caps")
+    capv = np.full(sp.size, np.inf) if cap is None else np.pad(cap[: sp.size], (0, max(0, sp.size - cap.size)), constant_values=np.inf)
+    over = int(np.sum(tot > capv + 1e-3))
+    clamped = levels_clamped(cfg)
+    sub = int(np.sum((tot > 1e-6) & (tot < pmin - 1e-3))) if clamped else 0
+    breach = (r.predictive_info or {}).get("power_cap_breach_c")
+    return clamped, None if cap is None else round(float(np.min(cap)), 3), over, sp.size, round(float(tot.max(initial=0.0)), 3), sub, breach
+
+for mod in ("on_off", "modulating", "auto"):
+    for pmin in (1.2, 3.0):
+        for src in ("silent", "fuse", "envelope"):
+            for dhw in (False, True):
+                cl, mincap, over, n, mx, sub, br = run(mod, pmin, src, dhw)
+                print(f"ROW mod={mod} clamped={cl} p_min={pmin} src={src} dhw={dhw}\tmin_cap={mincap}\tover={over}/{n}\tmax_kw={mx}\tsub_floor={sub}\tbreach_c={br}")
diff --git a/dev/audit/rounds/round11/D12-survey-p3/silent_cap_onoff.py b/dev/audit/rounds/round11/D12-survey-p3/silent_cap_onoff.py
new file mode 100644
index 0000000000..acae062a85
--- /dev/null
+++ b/dev/audit/rounds/round11/D12-survey-p3/silent_cap_onoff.py
@@ -0,0 +1,80 @@
+#!/usr/bin/env python3
+"""D12-p3 lead 5: the pump's own silent-mode ceiling on a clamped (on/off) compressor whose p_min exceeds it.
+
+Metric (one line): over_cap[arm] = planned steps (space + DHW, kW) of the published plan lying inside the configured
+silent window whose total exceeds the silent ceiling max(fraction, 0.6) * p_max by more than 1 W; max_kw = the largest
+such total.
+Count key: HeatPumpOptimizerCoordinator._optimization_result.power_schedule / dhw_power_schedule (the plan production
+published after one real _async_update_data cycle), and its predictive_info (any breach notice).
+Instrumented: heatpump_optimizer.silent_mode:compose/caps (the ceiling), heatpump_optimizer.optimizer:_realize_draw ->
+thermal_model:project_planned_levels/_onto_band (the clamped projection).
+Arms (all: surfaces.py GEN plant + METERED_FREQ surface, silent window 00:00-23:59, fraction 0.6, p_max 3.5 -> cap 2.1 kW):
+  onoff_hi  : compressor_modulation on_off, p_min 3.0 (> cap)    -- the lead
+  onoff_lo  : compressor_modulation on_off, p_min 1.2 (< cap)    -- perturbation: p_min below the cap
+  mod_hi    : compressor_modulation modulating, p_min 3.0        -- null: same plant, modulating
+  onoff_hi_nosilent: on_off, p_min 3.0, no silent window         -- reference (what the plan does uncapped)
+Command (repo root): PYTHONPATH=tests/hastub python3 <dir>/silent_cap_onoff.py [--rooms] [--nodhw]
+Perturbation: p_min 3.0 -> 1.2 (on_off) and on_off -> modulating; over_cap must fall to 0 in both if the lead holds.
+"""
+import asyncio, importlib.util, logging, os, sys
+for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
+    os.environ.setdefault(k, "1")
+sys.path[:0] = ["tests", "custom_components"]
+ROOMS, NODHW = "--rooms" in sys.argv, "--nodhw" in sys.argv
+sys.argv = sys.argv[:1]
+spec = importlib.util.spec_from_file_location("s3surf", "dev/audit/rounds/round11/D12/s3/surfaces.py")
+S = importlib.util.module_from_spec(spec); spec.loader.exec_module(S)
+from harness import FakeState
+from heatpump_optimizer import const as c
+import numpy as np
+logging.disable(logging.CRITICAL)
+
+PMAX, FRAC = 3.5, 0.6
+CAP = max(FRAC, c.CAPACITY_FLOOR_FRACTION) * PMAX
+ARMS = {
+    "onoff_hi": ("on_off", 3.0, True),
+    "onoff_lo": ("on_off", 1.2, True),
+    "onoff_2p2": ("on_off", 2.2, True),
+    "mod_hi": ("modulating", 3.0, True),
+    "onoff_hi_nosilent": ("on_off", 3.0, False),
+}
+
+
+def run(arm):
+    mod, pmin, silent = ARMS[arm]
+    base = dict(S.GEN_BASE)
+    if NODHW:
+        base = {k: v for k, v in base.items() if k not in (c.CONF_DHW_TANK_VOLUME, c.CONF_DHW_TEMP_ENTITY)}
+        base[c.CONF_DHW_ENABLED] = False
+    cfg = {**base, **S.METERED_FREQ, c.CONF_COMPRESSOR_MODULATION: mod,
+           c.CONF_HEAT_PUMP_MIN_POWER: pmin, c.CONF_HEAT_PUMP_MAX_POWER: PMAX}
+    if silent:
+        cfg[c.CONF_SILENT_MODE_WINDOWS] = "00:00-23:59"
+        cfg[c.CONF_SILENT_MODE_FRACTION] = FRAC
+    states = {**S.GEN_STATES, **{k: FakeState(v.state, attributes=dict(v.attributes)) for k, v in S.METERED_STATES.items()}}
+    if NODHW:
+        states.pop("sensor.dhw", None)
+    if ROOMS:
+        cfg[c.CONF_ROOM_TEMPERATURE_ENTITIES] = ["climate.r1", "climate.r2"]
+        states["climate.r1"] = FakeState("heat", attributes={"current_temperature": 20.1, "temperature": 21.0})
+        states["climate.r2"] = FakeState("heat", attributes={"current_temperature": 20.6, "temperature": 21.0})
+    hass, coord = S.build(cfg, states, entry_id=f"sc_{arm}_{ROOMS}_{NODHW}")
+    asyncio.run(coord._async_update_data())
+    r = coord._optimization_result
+    sp = np.asarray(r.power_schedule, dtype=float)
+    dh = np.asarray(r.dhw_power_schedule or np.zeros_like(sp), dtype=float)[: sp.size]
+    tot = sp + dh
+    over = tot > CAP + 1e-3
+    info = {k: v for k, v in (r.predictive_info or {}).items() if "cap" in k or "breach" in k or "silent" in k}
+    running = tot[tot > 1e-6]
+    sub = int(np.sum((sp > 1e-6) & (dh <= 1e-6) & (sp < pmin - 1e-3))) if mod == "on_off" else 0
+    print(f"   split {arm}: over-cap steps space-only={int(np.sum(over & (dh <= 1e-6)))} with-dhw={int(np.sum(over & (dh > 1e-6)))}"
+          f" dhw_levels={sorted(set(np.round(dh[dh > 1e-6], 2)))[:4]} space_levels_overcap={sorted(set(np.round(sp[over], 2)))[:5]}"
+          f" sub_floor_space_steps(on_off)={sub}")
+    return int(over.sum()), float(tot.max(initial=0.0)), int(sp.size), info, sorted(set(np.round(running, 2)))[:6]
+
+
+for arm in ARMS:
+    n, mx, N, info, levels = run(arm)
+    print(f"ARM {arm}\tover_cap={n}/{N} steps\tmax_total_kw={mx:.3f}\tcap_kw={CAP:.2f}\trunning_levels={levels}\tnotice={info}")
+    print(f"RESULT over_cap_{arm}={n} count (max_kw={mx:.3f}, rooms={ROOMS}, nodhw={NODHW})")
diff --git a/dev/programme/delivery/4179.md b/dev/programme/delivery/4179.md
new file mode 100644
index 0000000000..462fc18f21
--- /dev/null
+++ b/dev/programme/delivery/4179.md
@@ -0,0 +1 @@
+- [#4179](https://github.com/tvofi/heatpump_optimizer/pull/4179) — **open**, Clamped installs: a cap under min power turns the pump off (R11-D12-clamped-caps)
diff --git a/dev/programme/delivery/4252.md b/dev/programme/delivery/4252.md
new file mode 100644
index 0000000000..6a9c9beb80
--- /dev/null
+++ b/dev/programme/delivery/4252.md
@@ -0,0 +1 @@
+- [#4252](https://github.com/tvofi/heatpump_optimizer/pull/4252) — **open**, Closes R11-D12-TWOZONE-NO-LOWER-LEARNER and builds its Carry 0 (moved from R11-D12-no-indoor-lower-floor, item 9d280c72) (R11-D12-TWOZONE-NO-LOWER-LEARNER)
diff --git a/docs/configuration.md b/docs/configuration.md
index 98598c1ae6..53ebe603e3 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -1395,7 +1395,7 @@ opt-in learners are on **Advanced learning features**.
 | Plan around immersion heater use | off | on/off | Repeated immersion use raises the hot-water planning margin so the heat pump gets there first. It also declares the immersion element: when the power meter reads more than the compressor's nameplate can draw, the excess books as its own ledger line. With this off and neither pump heater flag on, nothing books as resistive heat, because the meter alone cannot tell an element from a compressor over its configured nameplate. |
 | Tell snow from rain in the forecast | off | on/off | Rain soaks the envelope and raises heat loss; snow does not. Needs the Open-Meteo connection. |
 | Assume less sun after heavy snowfall | off | on/off | Halves modelled solar gain for two days after heavy snowfall. Deliberately crude. |
-| Plan within measured heat pump capacity | off | on/off | Learns how much heat the pump has actually delivered at each outdoor temperature. It can only trim optimism — at least 60 % of nameplate always stays available. |
+| Plan within measured heat pump capacity | off | on/off | Learns how much heat the pump has actually delivered at each outdoor temperature. It can only trim optimism — at least 60 % of nameplate always stays available. On an on/off compressor whose minimum power is above that ceiling the pump cannot run under it, so the plan keeps the pump off at those steps and reports the shortfall. |
 | Learn how much sun the windows really admit | off | on/off | Scales solar gain against sunny-hour prediction errors, clamped between 0.3× and 2× the configured value. |
 | Learn the household's daily heat rhythm | off | on/off | Learns a per-hour internal-gains profile from dark-hour prediction errors, tethered to the configured value. |
 | Learn a correction to the heat curve | off | on/off | Shown when *Heat curve control* stores an *Offset command topic*, a *Legacy JSON command topic* or a *Heat-curve offset entity*: without one, nothing would apply the correction. Learns a standing correction from days that held comfort with room to spare — clamped, and snapping back to the installer's curve on any comfort miss. It can only cool an over-hot curve, never heat. |
@@ -1406,11 +1406,11 @@ opt-in learners are on **Advanced learning features**.
 |---|---|---|---|
 | Main fuse size | 0 A | 0–125 | From your grid contract. **0 means unconfigured**, which keeps the fuse advisor and the fuse guard dormant; the headroom sensor then follows the capacity-tariff peak alone and is unavailable without a capacity tariff — there is no safe default to guess. |
 | Phases | 3 | 1–3 | Nearly every Swedish house is 3-phase. |
-| Keep the plan under the main fuse | off | on/off | Caps planned power at what the fuse leaves after the rest of the house. If a cap would make the comfort floor unreachable, the plan says so instead of silently going cold. |
+| Keep the plan under the main fuse | off | on/off | Caps planned power at what the fuse leaves after the rest of the house. If a cap would make the comfort floor unreachable, the plan says so instead of silently going cold. On an on/off compressor whose minimum power is above the cap, the plan keeps the pump off at those steps and reports the shortfall the same way. |
 | Live peak guard | off | on/off | Watches the power meter and, when the current metering window is projected to set a new billed peak, holds back electric hot water and nudges the heat curve down for the rest of that window. Needs a power meter. |
 | Peak guard margin | 0.5 kW | 0.0–3.0, 0.1 steps | How far below the billed threshold the guard starts acting. Larger catches more peaks and intervenes more often. |
 | Pump's own night-mode schedule | empty | time frames, like the hot water ones | When the pump's own silent or night mode caps the compressor, for example `22:00-06:00`; day selectors such as `weekend 23:00-08:00` work too. The schedule lives in the pump's controller, where the optimizer cannot read it, so without this the plan counts on full power in those hours and may buy cheap night quarters the pump will not use. Distinct from the card's Silent windows, which are your wish about noise. A frame shorter than one 15-minute planning step is refused. Leave empty to plan without it. |
-| Power kept in silent mode | 1.0 | 0.6–1.0, 0.05 steps | The share of the pump's maximum electrical power it still runs at inside that schedule. Inside those hours the plan's power ceiling is this share of the maximum; where the fuse cap or the measured capacity limit is lower, the lower one applies. 1.0 caps nothing. The range stops at 0.6, the same floor as *Plan within measured heat pump capacity*, so this can trim the plan but never leave the house without heat. The *Capacity limited (night mode)* sensor slot is the other half: it keeps the learners off the capped intervals, while this schedule tells the plan about the hours ahead. |
+| Power kept in silent mode | 1.0 | 0.6–1.0, 0.05 steps | The share of the pump's maximum electrical power it still runs at inside that schedule. Inside those hours the plan's power ceiling is this share of the maximum; where the fuse cap or the measured capacity limit is lower, the lower one applies. 1.0 caps nothing. The range stops at 0.6, the same floor as *Plan within measured heat pump capacity*, so on a pump that can run below its minimum this can trim the plan but never leave the house without heat. On an on/off compressor whose minimum power is above the ceiling the pump stays off inside those hours: the plan reports the shortfall and heats hot water outside them. The *Capacity limited (night mode)* sensor slot is the other half: it keeps the learners off the capped intervals, while this schedule tells the plan about the hours ahead. |
 
 ### Transfer fees and contract
 
diff --git a/tests/closures.json b/tests/closures.json
index 6caaffd1ce..193562ab9f 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -4856,9 +4856,12 @@
    "dev/audit/rounds/round10/D14/sweep_n_no_expiry.py",
    "dev/audit/rounds/round10/D6/flow_claims.py",
    "dev/audit/rounds/round10/D8/verify_indep_active_now.py",
+   "dev/audit/rounds/round11/D12-survey-p3/axes_probe.py",
+   "dev/audit/rounds/round11/D12-survey-p3/clamped_caps_matrix.py",
    "dev/audit/rounds/round11/D12-survey-p3/curve_learner_no_surface.py",
    "dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py",
    "dev/audit/rounds/round11/D12-survey-p3/lower_setpoint_emitter.py",
+   "dev/audit/rounds/round11/D12-survey-p3/silent_cap_onoff.py",
    "dev/audit/rounds/round3/D0/arms_decomposition.py",
    "dev/audit/rounds/round3/D0/budget_slack.py",
    "dev/audit/rounds/round3/D0/coopt_gate.py",
@@ -6648,6 +6651,7 @@
    "dev/audit/harnesses/thermal_parity.py",
    "dev/audit/harnesses/throwaway_git_sites.sh",
    "dev/audit/harnesses/tick_owed_p2_readers.py",
+   "dev/audit/harnesses/twozone_lower_carry.py",
    "dev/audit/harnesses/ux10_flow_into_model.py",
    "dev/audit/harnesses/ux5_idle_codes.py",
    "dev/audit/harnesses/ux5_idle_codes_sites.py",
diff --git a/tests/features_model.py b/tests/features_model.py
index 994440e4f8..f576c4d568 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -2768,7 +2768,7 @@ def _hw_step(*args):
 
 
 async def _hw_interval(coord, *args):
-    _hw_calls.append((args[5], "replay"))
+    _hw_calls.append((args[4], "replay"))
     return await _hw_real[1](coord, *args)
 
 
@@ -2819,6 +2819,289 @@ _hw_first = _hw_host._sysid.samples[0]
 R.check("the interval's measured heat reaches sysid's booking: the sample it began at reads it, flagged",
         _hw_first.power_kw == 4.2 and _hw_first.measured, f"{_hw_host._sysid.samples[:2]} phase={_hw_host._sysid.phase}")
 
+# R11-D12-TWOZONE-NO-LOWER-LEARNER: on two zones with no lower-floor sensor configured, the
+# fabric baseline's lower zone is the model's, carried by each interval's replay
+# (``_closed_carrying_lower_zone``). The state's room-temperature stand-in opened every
+# replay about 1 K cold, and the house scale learnt the missing heat as loss. Below, a
+# closed loop of the real ``_update_current_state`` runs on a plant stepped by a frozen
+# copy of the coordinator's own model, so a learner that reads it right owes scale 1.0.
+R.section("R11-D12-TWOZONE-NO-LOWER-LEARNER: the unsensed lower zone carried by the replay")
+import copy as _tl_copy  # noqa: E402
+from heatpump_optimizer import coordinator as _tl_cm  # noqa: E402
+from harness import FakeState as _TlState  # noqa: E402
+
+_TL_OUT, _TL_DT, _TL_P = -3.0, 0.5, 1.43  # the finder's warmest arm: its true lower floor ~1 K above the upper
+_TL_T0 = _NlDatetime(2026, 2, 1, 1, 0, 0, tzinfo=_NL_UTC)
+
+
+def _tl_read(c, entity, value):
+    c.hass.states.set(entity, _TlState(str(round(value, 3)), attributes={"unit_of_measurement": "\u00b0C"}))
+
+
+def _tl_loop(cycles, *, lower_sensor, truth_scale=1.0):
+    """``(house scale, baseline lower, true lower)`` after ``cycles`` real cycles at steady state."""
+    cfg = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
+           "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0}
+    if lower_sensor:
+        cfg["lower_floor_temp_entity"] = "sensor.lower"
+    c = _t2_coord(**cfg)
+    truth_model = _tl_copy.deepcopy(c._thermal_model)
+    truth_model.params = replace(truth_model.params, house_heat_loss_scale=truth_scale)
+    truth = _NlState(room_temperature=20.0, upper_floor_temperature=20.0, lower_floor_temperature=20.0,
+                     slab_temperature=24.0, outdoor_temperature=_TL_OUT)
+    for _ in range(3000):
+        truth = truth_model.simulate_step(truth, _TL_P, _TL_OUT, wind_speed=0.0, precipitation=0.0,
+                                          solar_radiation=0.0, dt_hours=_TL_DT, hour_of_day=1.0)
+    truth = replace(truth, room_temperature=truth.upper_floor_temperature)
+    t, prev = _TL_T0, None
+    try:
+        for _ in range(cycles):
+            _tl_read(c, "sensor.outdoor", _TL_OUT)
+            _tl_read(c, "sensor.indoor", truth.upper_floor_temperature)
+            if lower_sensor:
+                _tl_read(c, "sensor.lower", truth.lower_floor_temperature)
+            _nl_dt.freeze(t)
+            if c._last_house_sample is not None and prev is not None:  # an oracle slab, every row alike
+                c._last_house_sample = replace(c._last_house_sample, slab_temperature=prev.slab_temperature)
+            c._current_action = {"power": _TL_P}
+            _nl_aio.run(c._update_current_state())
+            wind, rain = c._current_weather()
+            prev, truth = truth, truth_model.simulate_step(
+                truth, _TL_P, _TL_OUT, wind_speed=wind, precipitation=rain, solar_radiation=0.0,
+                dt_hours=_TL_DT, hour_of_day=t.hour + t.minute / 60.0)
+            truth = replace(truth, room_temperature=truth.upper_floor_temperature)
+            t += timedelta(hours=_TL_DT)
+    finally:
+        _nl_dt.freeze(None)
+    return c._house_heat_loss_scale, c._last_house_sample.lower_floor_temperature, truth.lower_floor_temperature
+
+
+_tl_rows = {
+    "two-zone, no lower sensor": _tl_loop(192, lower_sensor=False),
+    "two-zone, lower sensor (null)": _tl_loop(192, lower_sensor=True),
+}
+_tl_scale, _tl_lower, _tl_true = _tl_rows["two-zone, no lower sensor"]
+R.check(
+    "R11-D12-TWOZONE-NO-LOWER-LEARNER: with no lower-floor sensor the house scale holds at the plant's "
+    "1.0 over 96 h of cycles, as the mapped sensor's row does, and the baseline's lower zone is the true one",
+    abs(_tl_scale - 1.0) < 0.01 and abs(_tl_lower - _tl_true) < 0.05
+    and abs(_tl_rows["two-zone, lower sensor (null)"][0] - 1.0) < 0.01,
+    "\n".join(f"{k}: scale {v[0]:.4f} baseline lower {v[1]:.3f} true {v[2]:.3f}" for k, v in _tl_rows.items()),
+)
+
+
+# The D12 matrix of the carry (zones x lower-floor sensor x indoor x floor return x heat
+# meter x interval), one closed interval each: who is carried, from what, and the interval
+# both learners replay handed on unchanged. ``_replay_interval`` is spied; the replay itself
+# is the closed loop's above.
+from heatpump_optimizer.fabric_learning import carried_lower_zone as _tl_carried  # noqa: E402
+
+_TL_END = _NlState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=22.4,
+                   slab_temperature=27.0, outdoor_temperature=-5.0)
+
+
+def _tl_carry(*, two_zone=True, lower=False, indoor=True, opened=True, gap_h=0.5, replay=_TL_END, measured_kw=None,
+              **config):
+    """``(baseline lower, replays, interval handed on unchanged, heat kW replayed)`` after one close at _NL_T1."""
+    cfg = {"outdoor_temp_entity": "sensor.outdoor", **config}
+    if two_zone:
+        cfg.update(upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0)
+    if lower:
+        cfg["lower_floor_temp_entity"] = "sensor.lower"
+    if indoor:
+        cfg["indoor_temp_entity"] = "sensor.indoor"
+    c = _t2_coord(**cfg)
+    c._current_action, c._measured_power = {"power": 2.0}, measured_kw  # the power entity's read, kW
+    c._current_state = replace(_NL_STATE, lower_floor_temperature=20.6)  # the opening's (an earlier carry)
+    if opened:
+        _nl_dt.freeze(_NL_T1 - timedelta(hours=gap_h))
+        try:
+            c._close_fabric_interval()
+        finally:
+            _nl_dt.freeze(None)
+    c._current_state = replace(_NL_STATE, lower_floor_temperature=21.0)  # the room stand-in
+    calls, seen, real = [], {}, (_nl_cm._replay_interval, c._close_fabric_interval)
+
+    async def spy(coord, state, power, start, dt_h, label, heat_kw):
+        calls.append((label, heat_kw))
+        return replay
+
+    def close():
+        seen["interval"] = real[1]()
+        return seen["interval"]
+
+    _nl_cm._replay_interval, c._close_fabric_interval = spy, close
+    try:
+        handed = _nl_at(c, lambda: _nl_aio.run(_nl_cm._closed_carrying_lower_zone(c)))
+    finally:
+        _nl_cm._replay_interval = real[0]
+    return (c._last_house_sample.lower_floor_temperature, len(calls), handed is seen["interval"],
+            calls[0][1] if calls else None)
+
+
+_TL_CARRY_ROWS = {
+    "one zone, no lower sensor": dict(two_zone=False),
+    "two-zone, lower sensor": dict(lower=True),
+    "two-zone, lower sensor, floor return": dict(lower=True, floor_return_temp_entity="sensor.ret"),
+    "two-zone, no lower sensor, first close": dict(opened=False),
+    "two-zone, no lower sensor": dict(),
+    "two-zone, no lower sensor, no indoor": dict(indoor=False),
+    "two-zone, no lower sensor, floor return": dict(floor_return_temp_entity="sensor.ret"),
+    "two-zone, no lower sensor, no interval (10 h gap)": dict(gap_h=10.0),
+    "two-zone, no lower sensor, replay failed": dict(replay=None),
+}
+# Every other D12 axis, each present on the carrying install (two zones, indoor, no lower sensor).
+_TL_AXIS_ROWS = {
+    "power entity, read": dict(heat_pump_power_entity="sensor.power", measured_kw=2.0),
+    "power entity, unread (no interval)": dict(heat_pump_power_entity="sensor.power"),
+    "thermal power entity": dict(heat_pump_thermal_power_entity="sensor.heat_kw"),
+    "heat energy counter": dict(heat_pump_heat_energy_entity="sensor.heat_kwh"),
+    "room list": dict(room_temperature_entities=["sensor.r1", "sensor.r2"]),
+    "buffer tank": dict(buffer_tank_volume=300.0, buffer_tank_temp_entity="sensor.buffer"),
+    "mixing valve": dict(mixing_valve_mode="manual"),
+    "DHW tank": dict(dhw_enabled=True, dhw_tank_volume=200.0, dhw_temp_entity="sensor.dhw"),
+    "secondary heat (wood)": dict(wood_furnace_enabled=True),
+    "emitters (radiator share)": dict(radiator_power_fraction=0.5),
+    "no cooling circuit": dict(no_cooling_circuit=True),
+}
+_TL_CARRY_ROWS.update({f"two-zone, no lower sensor, {k}": v for k, v in _TL_AXIS_ROWS.items()})
+_TL_CARRY_ROWS["two-zone, no lower sensor, no indoor, room list"] = dict(
+    indoor=False, room_temperature_entities=["sensor.r1", "sensor.r2"])
+_tl_carry_rows = {k: _tl_carry(**v) for k, v in _TL_CARRY_ROWS.items()}
+_tl_meter = _nl_cm._interval_measured_heat_kw
+_nl_cm._interval_measured_heat_kw = lambda coord: 3.1
+try:
+    _tl_carry_rows["two-zone, no lower sensor, house heat meter"] = _tl_carry()
+finally:
+    _nl_cm._interval_measured_heat_kw = _tl_meter
+_TL_KEPT = (21.0, 0, True, None)  # the stand-in snapshotted, no replay: the tree before the fix
+R.check(
+    "R11-D12-TWOZONE-NO-LOWER-LEARNER: only two zones with no lower-floor sensor and an indoor entity "
+    "carry the baseline's lower zone -- the interval's replay end, whatever else is mapped (floor return, "
+    "power, thermal power, heat counter, room list, buffer, valve, DHW, wood, emitters, cooling), the house "
+    "meter's heat replayed; with no interval (a gap, an unread power entity) or a failed replay the "
+    "opening's holds; the first close, one zone, a mapped lower sensor and no indoor entity, a room list "
+    "or not (no reader), keep the stand-in and replay nothing; every row hands on the interval it closed",
+    _tl_carry_rows == {
+        "one zone, no lower sensor": _TL_KEPT, "two-zone, lower sensor": _TL_KEPT,
+        "two-zone, lower sensor, floor return": _TL_KEPT,
+        "two-zone, no lower sensor, first close": _TL_KEPT,
+        "two-zone, no lower sensor": (22.4, 1, True, None),
+        "two-zone, no lower sensor, no indoor": _TL_KEPT,
+        "two-zone, no lower sensor, floor return": (22.4, 1, True, None),
+        "two-zone, no lower sensor, no interval (10 h gap)": (20.6, 0, True, None),
+        "two-zone, no lower sensor, replay failed": (20.6, 1, True, None),
+        "two-zone, no lower sensor, house heat meter": (22.4, 1, True, 3.1),
+        **{f"two-zone, no lower sensor, {k}": (22.4, 1, True, None) for k in _TL_AXIS_ROWS},
+        "two-zone, no lower sensor, power entity, unread (no interval)": (20.6, 0, True, None),
+        "two-zone, no lower sensor, no indoor, room list": _TL_KEPT,
+    },
+    "\n".join(f"{k}: {v}" for k, v in _tl_carry_rows.items()),
+)
+# The carry's second reader: a heat counter's span (re)opened this cycle anchors at the learners'
+# baseline (``HeatEnergyMeter.settle``), so its replay opens from the carried lower zone, as the
+# per-cycle learners' does. One real ``_async_learn_interval`` per row, the counter's first read
+# opening the span at _NL_T1; ``_replay_interval`` is spied as above.
+def _tl_span(*, two_zone=True, lower=False, replay=_TL_END):
+    """``(span anchor's lower zone, baseline's lower zone)`` after one learn at _NL_T1 opening a span."""
+    cfg = {"outdoor_temp_entity": "sensor.outdoor", "indoor_temp_entity": "sensor.indoor",
+           "heat_pump_heat_energy_entity": "sensor.heat_kwh"}
+    if two_zone:
+        cfg.update(upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0)
+    if lower:
+        cfg["lower_floor_temp_entity"] = "sensor.lower"
+    c = _t2_coord(**cfg)
+    c._current_action = {"power": 2.0}
+    c._current_state = replace(_NL_STATE, lower_floor_temperature=20.6)
+    _nl_dt.freeze(_NL_T1 - timedelta(hours=0.5))
+    try:
+        c._close_fabric_interval()
+    finally:
+        _nl_dt.freeze(None)
+    c._current_state = replace(_NL_STATE, lower_floor_temperature=21.0)
+    meter = _nl_cm.heat_energy.meter_of(c)
+    meter.observe_counters(_NL_T1, 100.0, None, configured=True, cadence_h=0.5, bounds_h=(0.25, 6.0), max_heat_kw=10.0)
+    real = _nl_cm._replay_interval
+
+    async def spy(coord, state, power, start, dt_h, label, heat_kw):
+        return replay
+
+    _nl_cm._replay_interval = spy
+    try:
+        _nl_at(c, lambda: _nl_aio.run(c._async_learn_interval(c._current_state, slab_unsensed=False)))
+    finally:
+        _nl_cm._replay_interval = real
+    anchor = meter._anchor[0] if meter._anchor is not None else None
+    return (None if anchor is None else anchor.lower_floor_temperature, c._last_house_sample.lower_floor_temperature)
+
+
+_tl_span_rows = {
+    "two-zone, no lower sensor, heat counter": _tl_span(),
+    "two-zone, no lower sensor, heat counter, replay failed": _tl_span(replay=None),
+    "two-zone, lower sensor, heat counter": _tl_span(lower=True),
+    "one zone, heat counter": _tl_span(two_zone=False),
+}
+R.check(
+    "R11-D12-TWOZONE-NO-LOWER-LEARNER: a heat counter's span opened on two zones with no lower-floor "
+    "sensor anchors at the carried lower zone (the replay's end, else the opening's), the baseline the "
+    "learners read; a mapped lower sensor and one zone anchor at the read state",
+    _tl_span_rows == {
+        "two-zone, no lower sensor, heat counter": (22.4, 22.4),
+        "two-zone, no lower sensor, heat counter, replay failed": (20.6, 20.6),
+        "two-zone, lower sensor, heat counter": (21.0, 21.0),
+        "one zone, heat counter": (21.0, 21.0),
+    },
+    "\n".join(f"{k}: {v}" for k, v in _tl_span_rows.items()),
+)
+
+# Every fabric replay steps the interval from its opening state, outdoor included: the carry, a
+# learner's replay and the slab propagation, with the outdoor moved by 4 K over the interval.
+_tl_steps, _tl_step_real = [], _nl_cm._replay_step
+
+
+def _tl_step(*args):
+    _tl_steps.append(args[3])
+    return _tl_step_real(*args)
+
+
+_tl_oc = _t2_coord(outdoor_temp_entity="sensor.outdoor", indoor_temp_entity="sensor.indoor",
+                   upper_floor_thermal_mass=3.0, lower_floor_thermal_mass=8.0)
+_tl_oc._current_action = {"power": 2.0}
+_tl_oc._current_state = replace(_NL_STATE, outdoor_temperature=-9.0)
+_nl_dt.freeze(_NL_T1 - timedelta(hours=0.5))
+try:
+    _tl_oc._close_fabric_interval()
+finally:
+    _nl_dt.freeze(None)
+_tl_oc._current_state = replace(_NL_STATE, outdoor_temperature=-5.0)
+_tl_draw = _nl_cm.draw_range.space_draw_kw
+_nl_cm._replay_step, _nl_cm.draw_range.space_draw_kw = _tl_step, lambda *a, **k: 2.0  # the slab's heat, as above
+try:
+    _tl_oi = _nl_at(_tl_oc, lambda: _nl_aio.run(_nl_cm._closed_carrying_lower_zone(_tl_oc)))
+    _nl_aio.run(_nl_cm._replay_fabric(_tl_oc, _tl_oi, None, "House heat loss"))
+    _nl_at(_tl_oc, lambda: _nl_aio.run(_nl_cm._propagated_slab(
+        _tl_oc, replace(_NL_STATE, outdoor_temperature=-9.0), _NL_T1 - timedelta(hours=0.5))))
+finally:
+    _nl_cm._replay_step, _nl_cm.draw_range.space_draw_kw = _tl_step_real, _tl_draw
+R.check(
+    "every fabric replay (the carry, a learner, the slab) reads the opening state's outdoor, -9, not the "
+    "current -5",
+    _tl_steps == [-9.0, -9.0, -9.0],
+    str(_tl_steps),
+)
+
+
+_tl_base = replace(_NL_STATE, lower_floor_temperature=21.0)
+R.check(
+    "carried_lower_zone moves the baseline's lower zone alone: to the replay's end, else the opening's",
+    _tl_carried(_tl_base, replace(_NL_STATE, lower_floor_temperature=20.6), _TL_END)
+    == replace(_tl_base, lower_floor_temperature=22.4)
+    and _tl_carried(_tl_base, replace(_NL_STATE, lower_floor_temperature=20.6), None)
+    == replace(_tl_base, lower_floor_temperature=20.6),
+    "",
+)
+
+
 # R11-OUTSIDE-HYBRID-SOURCE-P3 (part 3a of #4001, Markus8510; design 558aa60aa6
 # sections 3 and 4a): the hybrid source's freeze rows, flags and availability.
 # Nothing offers the mode before part 3b, so each check drives it by constructed config.
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 3e494ea8fd..ad5e34ff20 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -3912,6 +3912,244 @@ R.check(
     f"mismatched fields {_uf_bad}; steps {len(_uf_h.prices)}",
 )
 
+# --- R11-D12-clamped-caps: a per-step cap under p_min on a clamped install ----
+# On a clamped (on/off) install a step whose composed cap sits under the
+# compressor's floor is off for both channels, and the cost is reported
+# through power_cap_breach_c: the ceiling wins (design/r11-d12-clamped-caps).
+# Every row below solves the golden house (no wall clock) at p_min 3.0, p_max
+# 3.5; the cap is 2.1 kW unless a row says otherwise. Each D12 axis the
+# change reaches is one row; cooling and the control surfaces do not reach it.
+import golden as _cc_golden  # noqa: E402
+from profiles import solve_inputs as _cc_inputs  # noqa: E402
+from heatpump_optimizer import const as _cc_c  # noqa: E402
+from heatpump_optimizer import runs as _cc_runs  # noqa: E402
+from heatpump_optimizer import silent_mode as _cc_silent  # noqa: E402
+
+_CC_PMIN, _CC_PMAX, _CC_CAP = 3.0, 3.5, 2.1
+_CC_VALVE = {_cc_c.CONF_MIXING_VALVE_MODE: "smart_write", _cc_c.CONF_MIXING_VALVE_TARGET: 22.0}
+
+
+def _cc_solve(cap=_CC_CAP, *, dhw=True, clamp=True, pmin=_CC_PMIN, two_zone=False, cfg=None,
+              state=None, pins=None, ext=None, humidity=None, weather="winter_cold"):
+    """One golden solve; ``cap`` a kW scalar for every step, an array, or None."""
+    sc = _cc_golden.make(
+        dhw=dhw, two_zone=two_zone, weather_profile=weather,
+        config_overrides={"buffer_tank_volume": 0.0, **(cfg or {})},
+        opt_overrides={"clamp_planned_levels": clamp},
+        param_overrides={"min_electrical_power": pmin, "max_electrical_power": _CC_PMAX},
+        state_overrides=state)
+    n = len(sc["prices"])
+    caps = None if cap is None else (np.full(n, float(cap)) if np.isscalar(cap) else np.asarray(cap, dtype=float))
+    seen = {}
+    opt = sc["optimizer"]
+    real_repair = opt._repair_throttled_buffer_caps
+
+    def repair(weather_, init, result, power_caps, *a, **k):
+        out = real_repair(weather_, init, result, power_caps, *a, **k)
+        seen["repair"] = np.array(power_caps, dtype=float)
+        return out
+
+    opt._repair_throttled_buffer_caps = repair
+    res = opt.optimize(inputs=_cc_inputs(
+        initial_state=sc["state"], prices=sc["prices"], outdoor_temps=sc["outdoor"],
+        wind_speeds=sc["wind"], precipitation=sc["rain"], solar_radiation=sc["solar"],
+        start_time=_cc_golden.START, power_caps_extra=caps, dhw_pins=pins,
+        external_heat_kw=ext, humidity=humidity))
+    space = np.asarray(res.power_schedule, dtype=float)
+    dhw_kw = np.asarray(res.dhw_power_schedule or np.zeros_like(space), dtype=float)
+    total = space + dhw_kw
+    cap_v = np.full(n, np.inf) if caps is None else caps
+    return SimpleNamespace(
+        res=res, space=space, dhw=dhw_kw, total=total, caps=cap_v, n=n, sc=sc,
+        over=int(np.sum(total > cap_v + 1e-3)),
+        sub=int(np.sum((total > 1e-6) & (total < pmin - 1e-3))),
+        breach=res.predictive_info.get("power_cap_breach_c"),
+        repair=seen.get("repair"))
+
+
+def _cc_holds(row, name):
+    """The ruling's three facts on a capped clamped row: under every cap, never
+    in (0, p_min), and the shortfall reported."""
+    R.check(
+        f"clamped caps {name}: space + DHW stay under the cap at every step, none in (0, p_min), the breach is reported",
+        row.over == 0 and row.sub == 0 and row.breach is not None and float(row.breach) > 0.0,
+        f"over={row.over} sub={row.sub} breach={row.breach} max={float(row.total.max()):.3f}",
+    )
+
+
+# The predicate's unit rows (runs.py): identity on no floor, no caps or no
+# sub-floor step; the union; a short mask padded to the caps' length.
+_cc_off = np.array([True, False, False])
+R.check(
+    "clamped caps: the Off-mask predicate returns its own argument when there is no floor, no cap or no sub-floor step",
+    _cc_runs.off_under_floor(_cc_off, [1.0, 1.0, 1.0], None) is _cc_off
+    and _cc_runs.off_under_floor(_cc_off, None, 3.0) is _cc_off
+    and _cc_runs.off_under_floor(_cc_off, [3.0, 3.5, 3.0], 3.0) is _cc_off
+    and _cc_runs.off_under_floor(None, [3.0, 3.5], 3.0) is None,
+)
+R.check(
+    "clamped caps: a cap within float noise of the floor, or exactly 1e-9 under it, is not under it",
+    _cc_runs.off_under_floor(None, [3.0 - 1e-12], 3.0) is None
+    and _cc_runs.off_under_floor(None, [3.0 - 1e-9], 3.0) is None
+    and _cc_runs.off_under_floor(None, [3.0 - 2e-9], 3.0) is not None,
+)
+R.check(
+    "clamped caps: a cap under the floor joins the Off mask; a short mask is padded, never truncated",
+    _cc_runs.off_under_floor(_cc_off, [3.5, 2.1, 3.5, 2.9999], 3.0).tolist() == [True, True, False, True]
+    and _cc_runs.off_under_floor(None, [2.1, 3.0], 3.0).tolist() == [True, False]
+    and _cc_runs.off_under_floor(np.array([False, False, False, True]), [2.1], 3.0).tolist() == [True, False, False, True],
+    str(_cc_runs.off_under_floor(_cc_off, [3.5, 2.1, 3.5, 2.9999], 3.0)),
+)
+
+# Matrix A's source axis: the silent window, the fuse guard and the capacity
+# envelope each produce the cap through their own production code.
+_cc_c0 = _cc_solve()
+_cc_holds(_cc_c0, "C0 (control: DHW, no buffer, all-day cap)")
+R.check(
+    "clamped caps C0: an all-day sub-floor cap plans no hot water at all",
+    float(_cc_c0.dhw.sum()) == 0.0, f"{float(_cc_c0.dhw.sum()) * 0.25:.3f} kWh",
+)
+_cc_holds(_cc_solve(dhw=False), "C0 without DHW")
+_cc_silent_caps = _cc_silent.caps(_cc_golden.START, 96, 0.25, _cc_silent.parse_windows("00:00-23:59"), 0.6, _CC_PMAX)
+_cc_holds(_cc_solve(_cc_silent_caps), "silent-sourced (silent_mode.caps, fraction 0.6)")
+_cc_fuse = _DsConfig.from_mapping({_cc_c.CONF_MAIN_FUSE_A: 9.13, _cc_c.CONF_MAIN_FUSE_PHASES: 1}).fuse_kw()
+_cc_holds(_cc_solve(np.clip(np.full(96, _cc_fuse), 0.0, None)), f"fuse-sourced ({_cc_fuse:.2f} kW, one phase)")
+_cc_env_host = SimpleNamespace(
+    _config=SimpleNamespace(capacity_curve_enabled=True),
+    _thermal_params=SimpleNamespace(max_electrical_power=_CC_PMAX),
+    _capacity_envelope={b: (0.5, 10_000) for b in range(-20, 20)},
+)
+_cc_env_row = _cc_golden.make(param_overrides={"min_electrical_power": _CC_PMIN, "max_electrical_power": _CC_PMAX})
+_cc_env_caps = Coord._capacity_caps(_cc_env_host, _cc_env_row["outdoor"], None, _cc_env_row["optimizer"].model)
+_cc_holds(_cc_solve(_cc_env_caps), "envelope-sourced (_capacity_caps on its floor)")
+
+# The modulation and floor axes: a pump that can duty-cycle, or whose floor is
+# under the cap, keeps planning the capped steps (the predicate's floor is None
+# or nothing is under it).
+_cc_mod = _cc_solve(clamp=False)
+R.check(
+    "clamped caps: a modulating pump keeps running at the capped steps, under the cap (null row)",
+    _cc_mod.over == 0 and float(_cc_mod.space.sum()) > 1.0, f"over={_cc_mod.over} space={float(_cc_mod.space.sum()):.3f}",
+)
+_cc_low = _cc_solve(pmin=1.2)
+R.check(
+    "clamped caps: a clamped pump whose floor is under the cap keeps running at it (null row)",
+    _cc_low.over == 0 and _cc_low.sub == 0 and float(_cc_low.space.sum()) > 1.0,
+    f"over={_cc_low.over} sub={_cc_low.sub} space={float(_cc_low.space.sum()):.3f}",
+)
+
+# A negative external cap is no cap below zero: it reads as 0, so the space
+# ceiling the solve sees is never under 0 (the builder clips it).
+_cc_neg_steps = np.arange(96) < 4
+_cc_neg = _cc_solve(np.where(_cc_neg_steps, -1.0, _CC_PMAX), clamp=False)
+_cc_neg_caps = _cc_neg.sc["optimizer"]._build_space_power_caps(96, np.where(_cc_neg_steps, -1.0, _CC_PMAX), False)[1]
+R.check(
+    "clamped caps: a negative external cap reads as 0 in the space ceiling, and the plan stays at 0 there",
+    _cc_neg_caps is not None and float(_cc_neg_caps.min()) == 0.0
+    and float(np.abs(_cc_neg.space[:4]).max()) <= 1e-9,
+    f"ceiling min={None if _cc_neg_caps is None else float(_cc_neg_caps.min())} space[:4]={_cc_neg.space[:4].tolist()}",
+)
+
+# The D12 axes (Matrix B): mixing valve, buffer, zones, secondary heat,
+# optional sensors, emitters, combi store.
+_cc_holds(_cc_solve(cfg=_CC_VALVE), "V1 (mixing valve throttling)")
+_cc_holds(_cc_solve(cfg={**_CC_VALVE, "buffer_tank_volume": 200.0}), "V2 (valve + 200 L buffer)")
+_cc_holds(_cc_solve(cfg={"buffer_tank_volume": 200.0}), "B1 (200 L buffer, no valve)")
+_cc_holds(_cc_solve(two_zone=True), "Z1 (two zones)")
+_cc_holds(_cc_solve(ext=np.full(96, 1.0)), "X1 (secondary heat, 1 kW)")
+_cc_holds(_cc_solve(humidity=np.full(96, 85.0)), "S1 (humidity sensor present)")
+_cc_holds(_cc_solve(cfg={
+    _cc_c.CONF_BUILDING_PRESET_ENABLED: True, _cc_c.CONF_BUILDING_STRUCTURE: "concrete_slab",
+    _cc_c.CONF_BUILDING_ERA: "1980_2005", _cc_c.CONF_BUILDING_FOUNDATION: "none",
+    _cc_c.CONF_UPPER_EMITTER: "floor", _cc_c.CONF_LOWER_EMITTER: "floor"}), "E1 (floor emitters, slab preset)")
+_cc_holds(_cc_solve(cfg={_cc_c.CONF_DHW_COMBI_TANK_ENABLED: True}), "K1 (combi DHW store)")
+
+# V3: the throttled-buffer repair lowers a cap under p_min after the Off door
+# has read the caps; with no external cap at all, such a step is off too.
+_cc_v3_cfg = {**_CC_VALVE, "buffer_tank_volume": 50.0, _cc_c.CONF_BUFFER_MAX_TEMP: 45.0}
+_cc_v3 = _cc_solve(None, cfg=_cc_v3_cfg, state={"buffer_tank_temperature": 44.5}, weather="winter_mild")
+_cc_v3_rep = _cc_v3.repair
+R.check(
+    "clamped caps V3: a repaired buffer cap is 0 or at least p_min, and the plan stays under it, none in (0, p_min)",
+    _cc_v3_rep is not None
+    and not bool(np.any((_cc_v3_rep > 1e-9) & (_cc_v3_rep < _CC_PMIN - 1e-9)))
+    and int(np.sum(_cc_v3.space > _cc_v3_rep[: _cc_v3.n] + 1e-3)) == 0 and _cc_v3.sub == 0,
+    "repair=None" if _cc_v3_rep is None else
+    f"sub-floor repaired={int(np.sum((_cc_v3_rep > 1e-9) & (_cc_v3_rep < _CC_PMIN - 1e-9)))} "
+    f"over-repair={int(np.sum(_cc_v3.space > _cc_v3_rep[: _cc_v3.n] + 1e-3))} sub={_cc_v3.sub}",
+)
+R.check(
+    "clamped caps V3: the row reaches the repair's zeroing (not vacuous)",
+    _cc_v3_rep is not None and bool(np.any(_cc_v3_rep <= 1e-9)),
+    "no repaired cap reads 0" if _cc_v3_rep is not None else "repair not run",
+)
+# V4 (null): where the pump's floor is under every repaired cap, the floor
+# zeroes nothing the repair lowered.
+_cc_v4 = _cc_solve(None, pmin=1.2, cfg=_cc_v3_cfg, state={"buffer_tank_temperature": 44.5}, weather="winter_mild")
+R.check(
+    "clamped caps V4: at p_min 1.2 the same throttled buffer repair zeroes no cap (null row)",
+    _cc_v4.repair is not None and bool(np.all(_cc_v4.repair > 1e-9)),
+    "repair=None" if _cc_v4.repair is None else f"min repaired={float(_cc_v4.repair.min()):.3f}",
+)
+
+# L0/L1: the anti-legionella cycle moves out of capped steps; with none left
+# it is not placed, and with no cap it is (the control).
+_cc_leg = {_cc_c.CONF_DHW_LEGIONELLA_ENABLED: True, _cc_c.CONF_DHW_LEGIONELLA_INTERVAL_DAYS: 7}
+_cc_l1 = _cc_solve(cfg=_cc_leg, state={"dhw_hours_since_legionella": 7 * 24 - 8.0})
+_cc_l0 = _cc_solve(None, cfg=_cc_leg, state={"dhw_hours_since_legionella": 7 * 24 - 8.0})
+_cc_l1_info, _cc_l0_info = _cc_l1.res.predictive_info, _cc_l0.res.predictive_info
+R.check(
+    "clamped caps L1: no anti-legionella cycle is placed when every step is capped under p_min; L0 places it uncapped",
+    _cc_l1_info.get("dhw_legionella_step_hour") is None and _cc_l1.over == 0
+    and _cc_l0_info.get("dhw_legionella_due") is True and _cc_l0_info.get("dhw_legionella_step_hour") is not None,
+    f"L1 hour={_cc_l1_info.get('dhw_legionella_step_hour')} over={_cc_l1.over}; "
+    f"L0 due={_cc_l0_info.get('dhw_legionella_due')} hour={_cc_l0_info.get('dhw_legionella_step_hour')}",
+)
+
+# F1: a manual DHW force-on pin loses to a sub-floor cap; at a cap of p_min
+# (the control) the same pin is planned. Steps 40-43: a pin in the first two
+# hours ships nothing even uncapped (the design's F-note), so it would pin nothing.
+_cc_pins = np.full(96, np.nan)
+_cc_pins[40:44] = 1.0
+_cc_pin_steps = (np.arange(96) >= 40) & (np.arange(96) < 44)
+_cc_f1 = _cc_solve(cap=np.where(_cc_pin_steps, _CC_CAP, _CC_PMAX), pins=_cc_pins)
+_cc_f0 = _cc_solve(cap=np.where(_cc_pin_steps, _CC_PMIN, _CC_PMAX), pins=_cc_pins)
+R.check(
+    "clamped caps F1: a DHW force-on pin at a sub-floor cap step ships no hot water there and the shortfall is reported; at p_min it runs",
+    float(_cc_f1.dhw[40:44].sum()) == 0.0 and _cc_f1.over == 0 and _cc_f1.breach is not None
+    and float(_cc_f0.dhw[40:44].sum()) > 0.0,
+    f"F1 dhw@pin={float(_cc_f1.dhw[40:44].sum()):.3f} over={_cc_f1.over} breach={_cc_f1.breach}; "
+    f"F0 dhw@pin={float(_cc_f0.dhw[40:44].sum()):.3f}",
+)
+
+# P1/P2: a partial window (the first 32 steps): hot water is re-bought outside
+# it and the tank reports no floor breach.
+_cc_part = np.where(np.arange(96) < 32, _CC_CAP, _CC_PMAX)
+_cc_p1 = _cc_solve(_cc_part)
+R.check(
+    "clamped caps P1: a partial window plans hot water only outside it, nothing over the cap, no tank-floor breach",
+    _cc_p1.over == 0 and _cc_p1.sub == 0 and float(_cc_p1.dhw[:32].sum()) == 0.0
+    and float(_cc_p1.dhw[32:].sum()) > 0.0 and _cc_p1.res.predictive_info.get("dhw_floor_breach_c") is None,
+    f"over={_cc_p1.over} sub={_cc_p1.sub} dhw_in={float(_cc_p1.dhw[:32].sum()):.3f} "
+    f"dhw_out={float(_cc_p1.dhw[32:].sum()):.3f} floor_breach={_cc_p1.res.predictive_info.get('dhw_floor_breach_c')}",
+)
+_cc_p2 = _cc_solve(_cc_part, dhw=False)
+R.check(
+    "clamped caps P2: a partial window without DHW keeps space under the cap and off the band's gap",
+    _cc_p2.over == 0 and _cc_p2.sub == 0, f"over={_cc_p2.over} sub={_cc_p2.sub}",
+)
+
+# The reason a capped step publishes: no room under the cap reads as the fuse's.
+_cc_reasons = _cc_c0.res.space_reasons
+_cc_dreasons = _cc_c0.res.dhw_reasons
+R.check(
+    "clamped caps: a step capped under p_min publishes idle_fuse on both channels",
+    all(r == "idle_fuse" for r in _cc_reasons[:96]) and all(r == "idle_fuse" for r in _cc_dreasons[:96]),
+    f"space={sorted(set(_cc_reasons))} dhw={sorted(set(_cc_dreasons))}",
+)
+
+
+
 R.section("R11-MUTPIN-battery: the virtual battery's empty-store guards and the slab ceiling's clamp")
 
 # The battery view divides by a store's usable span, its stored energy and its
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_closed_carrying_lower_zone.GUARD_OFF.7037b7df.json b/tests/mutation_ledger/killed_by/coordinator.py/_closed_carrying_lower_zone.GUARD_OFF.7037b7df.json
new file mode 100644
index 0000000000..a2aa03291d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_closed_carrying_lower_zone.GUARD_OFF.7037b7df.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_closed_carrying_lower_zone GUARD_OFF 7037b7df",
+  "killed_by": "tests/features_model.py",
+  "old": "    if opening is not None and ctx._thermal_params.two_zone_enabled and not ctx._config.lower_floor_temp_entity and learner_room_unread(ctx._config) is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_closed_carrying_lower_zone.RETURN_DEL.3e3005ab.json b/tests/mutation_ledger/killed_by/coordinator.py/_closed_carrying_lower_zone.RETURN_DEL.3e3005ab.json
new file mode 100644
index 0000000000..2de57591db
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_closed_carrying_lower_zone.RETURN_DEL.3e3005ab.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_closed_carrying_lower_zone RETURN_DEL 3e3005ab",
+  "killed_by": "tests/features_model.py",
+  "old": "    return interval",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_replay_fabric.RETURN_DEL.78f14859.json b/tests/mutation_ledger/killed_by/coordinator.py/_replay_fabric.RETURN_DEL.78f14859.json
new file mode 100644
index 0000000000..0e7a58c825
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_replay_fabric.RETURN_DEL.78f14859.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_replay_fabric RETURN_DEL 78f14859",
+  "killed_by": "tests/features_model.py",
+  "old": "    return await _replay_interval(coord, interval.state, interval.power, interval.start, interval.dt_h, label, heat_kw)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/carried_lower_zone.RETURN_DEL.db4e1bb7.json b/tests/mutation_ledger/killed_by/fabric_learning.py/carried_lower_zone.RETURN_DEL.db4e1bb7.json
new file mode 100644
index 0000000000..a3dfe70101
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/fabric_learning.py/carried_lower_zone.RETURN_DEL.db4e1bb7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:carried_lower_zone RETURN_DEL db4e1bb7",
+  "killed_by": "tests/features_model.py",
+  "old": "    return replace(baseline, lower_floor_temperature=(end or opening).lower_floor_temperature)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CLAMP_DROP.743bc7a0.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CLAMP_DROP.743bc7a0.json
new file mode 100644
index 0000000000..06f0ac7b50
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CLAMP_DROP.743bc7a0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._build_space_power_caps CLAMP_DROP 743bc7a0",
+  "killed_by": "tests/features_plan.py",
+  "old": "            extra = np.clip(np.asarray(power_caps_extra, dtype=float)[:n_steps], 0.0, None)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`extra = (np.asarray(power_caps_extra, dtype=float)[:n_steps])`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.934404a3.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.934404a3.json
deleted file mode 100644
index 4b5fa8a08e..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.934404a3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._build_space_power_caps GUARD_OFF 934404a3",
-  "killed_by": "tests/features.py",
-  "old": "            if extra.size < n_steps:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.b1d590d7.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.b1d590d7.json
deleted file mode 100644
index 510f1dd34d..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.b1d590d7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._build_space_power_caps GUARD_OFF b1d590d7",
-  "killed_by": "tests/env_drift.py",
-  "old": "        if throttling or power_caps_extra is not None or space_blocked:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.b32fb946.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.b32fb946.json
deleted file mode 100644
index 015eae204e..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.b32fb946.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._build_space_power_caps GUARD_OFF b32fb946",
-  "killed_by": "tests/manual_plan.py",
-  "old": "            if power_caps is None:",
-  "reason": "Recorded by hand against 45e75b85 plus this commit's tests/manual_plan.py test_quiet_window_arms, in a detached copy with the mutant applied. The comment-only null control, a comment prepended to the mutated file, left all manual-plan checks passing. GUARD_OFF (`if False:`) took tests/manual_plan.py from rc=0 to rc=1: the script aborted (traceback, no closing summary)."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.decb5e4f.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.decb5e4f.json
new file mode 100644
index 0000000000..f4f42499e3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._build_space_power_caps.GUARD_OFF.decb5e4f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._build_space_power_caps GUARD_OFF decb5e4f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if throttling or power_caps_extra is not None or space_blocked or off_mask is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.GUARD_OFF.dea5464e.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.GUARD_OFF.dea5464e.json
new file mode 100644
index 0000000000..b8be00bef8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.GUARD_OFF.dea5464e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._tighten_buffer_caps GUARD_OFF dea5464e",
+  "killed_by": "tests/features_plan.py",
+  "old": "            if runs.off_under_floor(None, [new_cap], floor) is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_idle_caps.RETURN_DEL.7f15ba7c.json b/tests/mutation_ledger/killed_by/optimizer.py/_idle_caps.RETURN_DEL.7f15ba7c.json
new file mode 100644
index 0000000000..dae72b9002
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_idle_caps.RETURN_DEL.7f15ba7c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_idle_caps RETURN_DEL 7f15ba7c",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return caps if under is None or caps is None else np.where(under, 0.0, caps)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/off_under_floor.CLAMP_DROP.e98f51af.json b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.CLAMP_DROP.e98f51af.json
new file mode 100644
index 0000000000..e37bdcbca9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.CLAMP_DROP.e98f51af.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:off_under_floor CLAMP_DROP e98f51af",
+  "killed_by": "tests/features_plan.py",
+  "old": "    n = max(mask.size, under.size)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`n = (mask.size)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/off_under_floor.CMP_BOUND.28646166.json b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.CMP_BOUND.28646166.json
new file mode 100644
index 0000000000..a831bddc37
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.CMP_BOUND.28646166.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:off_under_floor CMP_BOUND 28646166",
+  "killed_by": "tests/features_plan.py",
+  "old": "    under = np.asarray(caps, dtype=float) < float(floor) - _SLACK",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`under = np.asarray(caps, dtype=float) <= float(floor) - _SLACK`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/off_under_floor.GUARD_OFF.35b4dd3f.json b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.GUARD_OFF.35b4dd3f.json
new file mode 100644
index 0000000000..93f62abdf5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.GUARD_OFF.35b4dd3f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:off_under_floor GUARD_OFF 35b4dd3f",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if floor is None or caps is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/off_under_floor.GUARD_OFF.5d1059f2.json b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.GUARD_OFF.5d1059f2.json
new file mode 100644
index 0000000000..4f7ac37af0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.GUARD_OFF.5d1059f2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:off_under_floor GUARD_OFF 5d1059f2",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not bool(np.any(under)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/off_under_floor.RETURN_DEL.6c0ada26.json b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.RETURN_DEL.6c0ada26.json
new file mode 100644
index 0000000000..2d0040aa64
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/off_under_floor.RETURN_DEL.6c0ada26.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:off_under_floor RETURN_DEL 6c0ada26",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return np.pad(mask, (0, n - mask.size)) | np.pad(under, (0, n - under.size))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CMP_BOUND.934404a3.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CMP_BOUND.934404a3.json
deleted file mode 100644
index 77ff5adf79..0000000000
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CMP_BOUND.934404a3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._build_space_power_caps CMP_BOUND 934404a3",
-  "old": "            if extra.size < n_steps:",
-  "reason": "`extra.size <= n_steps` differs only at size == n_steps, where the mutant concatenates a zero-length `np.full`: the same float64 values. `extra` is already a fresh array (`np.clip(np.asarray(...), 0.0, None)` allocates), so not even the copy-versus-view difference exists; the result is value-identical. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
-  "verdict": "equivalent"
-}
diff --git a/tests/replay.py b/tests/replay.py
index df7bb9c650..ecea2f0529 100644
--- a/tests/replay.py
+++ b/tests/replay.py
@@ -527,6 +527,9 @@ COST_DETECTION = 2.0
 #: draws had moved from 383.1-455.5 to 527.4-612.3 (R11-RED-4174-BISECT).
 #: Every draw projected through the three owner cuts, sqrt(2) x the geometric
 #: midpoint is 802.1 (floor 401.1); ``loop_cpu_ratio`` 0.2275.
+#: Job 146685971237 (run 47819551238, ref_ms 24.22) read cpu_ratio 601.6347
+#: on the clamped-caps head, where a cap under the floor is an Off step: inside
+#: those draws, so the rule over the table including it returns the same two.
 COST_BUDGETS: dict[str, dict[str, float]] = {
     "synthetic-dhw-only.json": {"peak_kib": 2686.0, "loop_cpu_ratio": 0.1527},
     "owner-2026-10-30-away.json": {"cpu_ratio": 802.1454, "peak_kib": 3740.0,
diff --git a/tests/replay_cost_draws.tsv b/tests/replay_cost_draws.tsv
index 5b1fdac779..0ac0622635 100644
--- a/tests/replay_cost_draws.tsv
+++ b/tests/replay_cost_draws.tsv
@@ -626,6 +626,7 @@ job	run	event	created	jobname	fixture	arm	ref_ms	loop_ref_ms	cpu_ratio	peak_kib
 145893972538	47590023953	schedule	2026-12-06T00:51:46Z	slow	owner-2026-10-30-away.json	clean	23.34057200000006	86.83810600000008	612.2749	2925.8	0.2098
 146322097814	47725304194	schedule	2026-12-07T00:52:48Z	slow	owner-2026-10-30-away.json	clean	21.01261899997553	79.40613899995697	605.5272	2925.3	0.2035
 146576139488	47803733511	workflow_dispatch	2026-12-07T10:48:08Z	slow	owner-2026-10-30-away.json	clean	20.733827999947607	76.46420000003218	580.2352	2917.7	0.1862
+146685971237	47819551238	pull_request	2026-12-07T13:54:34Z	tests / replay	owner-2026-10-30-away.json	clean	24.221787999977096	86.86953799999996	601.6347	2919.0	0.2084
 147109938837	47957158879	schedule	2026-12-08T00:49:09Z	slow	owner-2026-10-30-away.json	clean	23.638785000002827	87.477773000046	607.9987	2931.4	0.2006
 147948540874	48199695425	schedule	2026-12-09T00:51:10Z	slow	owner-2026-10-30-away.json	clean	24.444934000030116	86.06959800000003	579.6527	2923.1	0.2047
 148804499423	48444501941	schedule	2026-12-10T00:59:09Z	slow	owner-2026-10-30-away.json	clean	31.091064999827722	135.3313709998929	527.4447	2921.5	0.1487
diff --git a/tests/seam_map.json b/tests/seam_map.json
index 3fd27784ae..99cb7aa493 100644
--- a/tests/seam_map.json
+++ b/tests/seam_map.json
@@ -245,6 +245,7 @@
   "coordinator._observe_heat_energy": "core",
   "coordinator._note_solve_failure": "core",
   "coordinator._power_windows": "views",
+  "coordinator._closed_carrying_lower_zone": "learning",
   "coordinator._propagated_slab": "learning",
   "coordinator._replay_fabric": "learning",
   "coordinator._replay_gate": "learning",
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 5fe5682d81..457b2aa00f 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16789,
+ "class_excess_loc": 16775,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,13 +12,13 @@
  "import_cycle_modules": 0,
  "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7542,
+ "max_class_loc": 7529,
  "max_method_loc": 361,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21537,
+ "module_excess_loc": 21534,
  "name_kept_members": 38,
- "recorded_at": "bc53152a0b9a5c84f50ba6a9a71d51afa8dca753",
+ "recorded_at": "f5c94d305a971694f941fb62f3e16fc38a76fc2e",
  "seam_cut_total": 415,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
