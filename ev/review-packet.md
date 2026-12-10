# Review packet #4067
head: b8f7b894cd825115c14cc2a8ee979980d6032c48
base: d30c3c1c4c02b9b1fd23f88ea2d16907d6d38cfb

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
cancel-superseded id=148897517544 queued
prelude id=148897517234 queued

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4067's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item 733abed6: R11-OUTSIDE-HYBRID-SOURCE-P4: R11-OUTSIDE-HYBRID-SOURCE-P4 resolved on origin/handoff/audit-r11-roster
NOTE body item 80bfe324: dismissed:M2 reads only the owner's local store, and the design routes its trigger to the designer, not to a fixer
NOTE body item 7b4e34e1: dismissed:corrected in the tree where it is measured; the design is closed
NOTE body item 4a51f8cd: dismissed:recorded for the orchestrator's round-end friction count
NOTE body item 9dbce653: dismissed:recorded for the orchestrator's round-end friction count; the code head is the plain chain on `handoff/r11-owner-wood-cost-saving
NOTE body item eaba98ed: dismissed:recorded for the orchestrator's round-end friction count; the instrument's `cmd_scripts` reads the argv it is given
NOTE body item a74d8a6c: dismissed:recorded for the orchestrator's round-end friction count; the code head is the plain chain on `handoff/r11-owner-wood-cost-saving
NOTE body item d81900db: dismissed:recorded for the orchestrator's round-end friction count; the step ref is the resume point the brief already names
NOTE body item 7ce1a466: dismissed:recorded for the orchestrator's round-end friction count; the code head is the plain chain on `handoff/r11-owner-wood-cost-saving
NOTE body item 47c83cfb: dismissed:recorded for the orchestrator's round-end friction count; the code head is on `handoff/r11-owner-wood-cost-saving
CARRY-AUDIT: 10 finding item(s): 10 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/features_surface.py
             `tests/features_surface.py` is in the tree at this head
  ok         python3 tests/features.py
             `tests/features.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         python3 tests/plan_view.py
             `tests/plan_view.py` is in the tree at this head
  ok         node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         node tests/card_drift.mjs
             `tests/card_drift.mjs` is in the tree at this head
  ok         PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh
             `tools/pr/prepr.sh` is in the tree at this head
  ok         python3 tests/closure.py select --diff 18a499c9f19c --workdir <dir>
             `tests/closure.py` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tests/features_surface.py
             `tests/features_surface.py` is in the tree at this head
  ok         tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  ok         tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         tests/finite_boundary.py
             `tests/finite_boundary.py` is in the tree at this head
  ok         tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         tests/plan_view.py
             `tests/plan_view.py` is in the tree at this head
  ok         tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  unverified bash tools/audit/seat/cloud-setup.sh --kernels bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py'
             bash runs an inline script rather than a file
  ok         PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_wood_cost_saving.py
             `dev/audit/harnesses/r11_owner_wood_cost_saving.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 18a499c9f19c HEAD
             `tools/audit/archscore/score.py` is in the tree at this head
  unverified python3 /tmp/vp.py --repo . --head HEAD --base 004f30d3f57a --body <this body>
             `/tmp/vp.py` resolves outside this repository, so whether it is in the tree at this head is not a question this check can answer
  unverified git merge-tree --write-tree origin/main HEAD
             `git merge-tree` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh <body>
             `tools/pr/prepr.sh` is in the tree at this head
  ok         bash tools/audit/seat/bus.sh --self-test
             `tools/audit/seat/bus.sh` is in the tree at this head
  ok         python3 tests/closure.py select --diff 58280d6eadec --workdir <dir>
             `tests/closure.py` is in the tree at this head
  ok         NODE_PATH=/opt/node22/lib/node_modules PLAYWRIGHT_BROWSERS_PATH=/opt/pw-browsers HPO_BROWSER_SCOPE=full node tests/card_browser.mjs
             `tests/card_browser.mjs` is in the tree at this head
  ok         GOLDEN_MODE=drift python3 tests/env_drift.py --all 96ddd13eff26
             `tests/env_drift.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 58280d6eadec HEAD
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         dev/audit/harnesses/r11_owner_wood_cost_saving.py
             `dev/audit/harnesses/r11_owner_wood_cost_saving.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 37086c73d85b --workdir <dir>
             `tests/closure.py` is in the tree at this head
  ok         GOLDEN_MODE=drift tests/env_drift.py --all 37086c73d85b
             `tests/env_drift.py` is in the tree at this head
  ok         tests/debug_collect.py
             `tests/debug_collect.py` is in the tree at this head
  ok         tests/validate.py
             `tests/validate.py` is in the tree at this head
  ok         tests/deployment_shape.py
             `tests/deployment_shape.py` is in the tree at this head
  ok         tests/edge.py
             `tests/edge.py` is in the tree at this head
  ok         tests/md_tables.mjs
             `tests/md_tables.mjs` is in the tree at this head
  ok         tests/card_drift.mjs
             `tests/card_drift.mjs` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_surface.py
             `tests/features_surface.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 7c412fc19c87 HEAD
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 6c57eb2ee620db3000a8732ba3af5a8645a89745 --workdir <dir>
             `tests/closure.py` is in the tree at this head
  ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 6c57eb2ee620db3000a8732ba3af5a8645a89745
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         tests/replay.py --fixture <tree>/tests/replay/synthetic-dhw-only.json
             `tests/replay.py` is in the tree at this head
  unverified git archive 180261f94a32
             `git archive` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tools/audit/seat/merge_train.py owed-reds
             `tools/audit/seat/merge_train.py` is in the tree at this head

FIGURES: 48 resolved, 4 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._book_fuel.BOOLOP.cc3a82cc.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._book_fuel.BOOLOP.cc3a82cc.json
new file mode 100644
index 0000000000..8fd8c6ea28
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._book_fuel.BOOLOP.cc3a82cc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger._book_fuel BOOLOP cc3a82cc",
+  "killed_by": "tests/features_surface.py",
+  "old": "            if finite_float(kw_th) is not None and finite_float(cost) is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if finite_float(kw_th) is not None or finite_float(cost) is not None:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._book_fuel.GUARD_OFF.cc3a82cc.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._book_fuel.GUARD_OFF.cc3a82cc.json
new file mode 100644
index 0000000000..7d5594ba3f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._book_fuel.GUARD_OFF.cc3a82cc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger._book_fuel GUARD_OFF cc3a82cc",
+  "killed_by": "tests/features_surface.py",
+  "old": "            if finite_float(kw_th) is not None and finite_float(cost) is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.BOOLOP.09a8694b.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.BOOLOP.09a8694b.json
new file mode 100644
index 0000000000..8909663ee9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.BOOLOP.09a8694b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger._fuel_columns BOOLOP 09a8694b",
+  "killed_by": "tests/features_surface.py",
+  "old": "            wood and FUEL_BASIS_META not in meta)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`wood or FUEL_BASIS_META not in meta)`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.GUARD_OFF.14271954.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.GUARD_OFF.14271954.json
new file mode 100644
index 0000000000..2c4b00f97c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.GUARD_OFF.14271954.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger._fuel_columns GUARD_OFF 14271954",
+  "killed_by": "tests/features_surface.py",
+  "old": "        if wood:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.RETURN_DEL.742b045c.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.RETURN_DEL.742b045c.json
new file mode 100644
index 0000000000..867b880e8b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.RETURN_DEL.742b045c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger._fuel_columns RETURN_DEL 742b045c",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        return sum(fuel.values()), unpriced, extra",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.add_savings_settlement.RETURN_DEL.355fcbc3.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.add_savings_settlement.RETURN_DEL.355fcbc3.json
new file mode 100644
index 0000000000..75514a8444
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.add_savings_settlement.RETURN_DEL.355fcbc3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger.add_savings_settlement RETURN_DEL 355fcbc3",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        return True",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.BOOLOP.81ee8fec.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.BOOLOP.81ee8fec.json
deleted file mode 100644
index 8d44386cea..0000000000
--- a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.BOOLOP.81ee8fec.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger.observe_spot_and_settle_savings BOOLOP 81ee8fec",
-  "killed_by": "tests/features.py",
-  "old": "        fee_per_kwh = float(fee) if isinstance(fee, (int, float)) and math.isfinite(fee) else 0.0",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`fee_per_kwh = float(fee) if isinstance(fee, (int, float)) or math.isfinite(fee) else 0.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.BOOLOP.8a6d7305.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.BOOLOP.8a6d7305.json
new file mode 100644
index 0000000000..a78426d8b8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.BOOLOP.8a6d7305.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger.observe_spot_and_settle_savings BOOLOP 8a6d7305",
+  "killed_by": "tests/features_surface.py",
+  "old": "            if first and pending.get(\"wood_heated\") is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if first or pending.get(\"wood_heated\") is not None:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.GUARD_OFF.8a6d7305.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.GUARD_OFF.8a6d7305.json
new file mode 100644
index 0000000000..4288bc1460
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger.observe_spot_and_settle_savings.GUARD_OFF.8a6d7305.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger.observe_spot_and_settle_savings GUARD_OFF 8a6d7305",
+  "killed_by": "tests/features_surface.py",
+  "old": "            if first and pending.get(\"wood_heated\") is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_pct.CMP_BOUND.80f46dd8.json b/tests/mutation_ledger/killed_by/ledger.py/savings_pct.CMP_BOUND.80f46dd8.json
deleted file mode 100644
index c2e328803a..0000000000
--- a/tests/mutation_ledger/killed_by/ledger.py/savings_pct.CMP_BOUND.80f46dd8.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_pct CMP_BOUND 80f46dd8",
-  "killed_by": "tests/features.py",
-  "old": "    if baseline_sek <= 0.01:",
-  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if baseline_sek < 0.01:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_pct.CMP_BOUND.c0466cd3.json b/tests/mutation_ledger/killed_by/ledger.py/savings_pct.CMP_BOUND.c0466cd3.json
new file mode 100644
index 0000000000..c426e0dcd3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_pct.CMP_BOUND.c0466cd3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_pct CMP_BOUND c0466cd3",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if savings_sek is None or baseline_sek <= 0.01:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if savings_sek is None or baseline_sek < 0.01:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_pct.GUARD_OFF.80f46dd8.json b/tests/mutation_ledger/killed_by/ledger.py/savings_pct.GUARD_OFF.80f46dd8.json
deleted file mode 100644
index 6dee7a3b42..0000000000
--- a/tests/mutation_ledger/killed_by/ledger.py/savings_pct.GUARD_OFF.80f46dd8.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_pct GUARD_OFF 80f46dd8",
-  "killed_by": "tests/features.py",
-  "old": "    if baseline_sek <= 0.01:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/savings_pct.GUARD_OFF.c0466cd3.json b/tests/mutation_ledger/killed_by/ledger.py/savings_pct.GUARD_OFF.c0466cd3.json
new file mode 100644
index 0000000000..ee37948982
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/ledger.py/savings_pct.GUARD_OFF.c0466cd3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:savings_pct GUARD_OFF c0466cd3",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    if savings_sek is None or baseline_sek <= 0.01:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/notifier.py/_event_data.RETURN_DEL.966ecd08.json b/tests/mutation_ledger/killed_by/notifier.py/_event_data.RETURN_DEL.966ecd08.json
new file mode 100644
index 0000000000..c2c35257ad
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/notifier.py/_event_data.RETURN_DEL.966ecd08.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/notifier.py:_event_data RETURN_DEL 966ecd08",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return {k: fields.get(k) for k in EVENT_DATA[event] if k in fields or k not in OPTIONAL_EVENT_DATA}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_planned_fuel_sek.BOOLOP.1d000525.json b/tests/mutation_ledger/killed_by/optimizer.py/_planned_fuel_sek.BOOLOP.1d000525.json
new file mode 100644
index 0000000000..0b3824e93a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_planned_fuel_sek.BOOLOP.1d000525.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_planned_fuel_sek BOOLOP 1d000525",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        if cost is not None and source in heat_kw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if cost is not None or source in heat_kw`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor.extra_state_attributes.GUARD_OFF.ab677ef7.json b/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor.extra_state_attributes.GUARD_OFF.ab677ef7.json
new file mode 100644
index 0000000000..c7d54f9745
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/sensor.py/MonthlySavingsSensor.extra_state_attributes.GUARD_OFF.ab677ef7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/sensor.py:MonthlySavingsSensor.extra_state_attributes GUARD_OFF ab677ef7",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        if (wood_cost := saving_wood_cost(data)) is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/_detecting.RETURN_DEL.ca8d90d1.json b/tests/mutation_ledger/killed_by/wood_fuel.py/_detecting.RETURN_DEL.ca8d90d1.json
new file mode 100644
index 0000000000..6a25cf0d79
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/_detecting.RETURN_DEL.ca8d90d1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:_detecting RETURN_DEL ca8d90d1",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return EntryConfig.from_mapping(config).external_heat_detection_enabled",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/saving_wood_cost.GUARD_OFF.95145a79.json b/tests/mutation_ledger/killed_by/wood_fuel.py/saving_wood_cost.GUARD_OFF.95145a79.json
new file mode 100644
index 0000000000..0ba93c3e2a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/saving_wood_cost.GUARD_OFF.95145a79.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:saving_wood_cost GUARD_OFF 95145a79",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if not saving_includes_wood(data):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/saving_wood_cost.RETURN_DEL.20740565.json b/tests/mutation_ledger/killed_by/wood_fuel.py/saving_wood_cost.RETURN_DEL.20740565.json
new file mode 100644
index 0000000000..cf0e94e2ac
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/saving_wood_cost.RETURN_DEL.20740565.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:saving_wood_cost RETURN_DEL 20740565",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return \"estimated\" if data.get(WOOD_FUEL_PRICE_KEY) is not None else \"not_counted\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.GUARD_OFF.6f9b02c9.json b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.GUARD_OFF.6f9b02c9.json
new file mode 100644
index 0000000000..b0b4af292a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.GUARD_OFF.6f9b02c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:wood_fuel_price GUARD_OFF 6f9b02c9",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if wood_furnace_on(config):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.RETURN_DEL.a8227ccf.json b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.RETURN_DEL.a8227ccf.json
new file mode 100644
index 0000000000..4ce4722321
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_fuel_price.RETURN_DEL.a8227ccf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:wood_fuel_price RETURN_DEL a8227ccf",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.BOOLOP.6858f3af.json b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.BOOLOP.6858f3af.json
new file mode 100644
index 0000000000..8568774363
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.BOOLOP.6858f3af.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:wood_settlement BOOLOP 6858f3af",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if not heating and _detecting(config):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not heating or _detecting(config):`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.GUARD_OFF.6858f3af.json b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.GUARD_OFF.6858f3af.json
new file mode 100644
index 0000000000..2513df1dec
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.GUARD_OFF.6858f3af.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:wood_settlement GUARD_OFF 6858f3af",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if not heating and _detecting(config):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.GUARD_OFF.897815c3.json b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.GUARD_OFF.897815c3.json
new file mode 100644
index 0000000000..ccce8a2577
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/wood_settlement.GUARD_OFF.897815c3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:wood_settlement GUARD_OFF 897815c3",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if not wood_furnace_on(config):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=3."
+}


## Review scope: delta (later round over the reviewed head efbbad0e09f5efc9de6729406cc9a43186d079c2)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at efbbad0e09f5efc9de6729406cc9a43186d079c2
Fix review: blocked efbbad0e09f5efc9de6729406cc9a43186d079c2 ci-red: tests / fast (3.14, 4/4) and governance / instrument-self-tests are red at the head, and both reproduce identically at origin/main 44bcd60824; the PR's own delta is clean

bus-nonce: b156732e1645fa064295f9dd3ed0b3ef

## Block

`merge_train.py classify efbbad0e0 --pr 4067` exited 1 and printed `RED efbbad0e09f5efc9de6729406cc9a43186d079c2 pending: gate red: none introduced: 2`, with `INTRODUCED Show a planted owner-only canary reaching no public path of the audit pipeline` and `INTRODUCED Show the self-tests outside tools/audit/seat/ refusing their own fixtures` (`ev/classify.txt`). The live check runs (`ev/check_runs.txt`) also have `tests / fast (3.14, 4/4)` failing. The relay refuses a `merge` over a red (C8), so this head cannot take one. The three reds:

- `tests / fast (3.14, 4/4)`: `tests/guard_pins.py` raised `KeyError: 'Buffer tank: 35 L'` in `_topology_pins` (guard_pins.py:6458). This is main's #4146 topology pin reading the slot label that main's #4196 renamed.
- `governance / instrument-self-tests`: `python3 -I dev/audit/harnesses/owner_only_channel.py` printed `OWNER-ONLY CHANNEL BROKEN: SCOPES null: the planned shape (...) passes check_scopes`, `RESULT arms=48 failed=1`.
- `governance / instrument-self-tests`: `tools/audit/check_scopes.py --self-test --repo .` printed `SELF-TEST FAILED (accepted: owned twice False, unowned False; ...)`.

None of the three is this PR's. Each reproduces byte-identically at origin/main 44bcd60824, the merge base, in a separate worktree (`ev/red_repro.txt`). Main's own push run at 44bcd60824 has `gate` `failure` (`ev/main_checks.txt`). This PR's diff touches neither `tests/guard_pins.py`, `topology.py`, `owner_only_channel.py` nor `check_scopes.py`, and its delta is main-merge only. The head needs main repaired and merged in. The review below is otherwise complete: once main is green, a re-review of the new head is its delta only, and this verdict's evidence carries.

This is the ninth fix-review verdict on #4067. It is a later round over the reviewed head da591ca2f02f9cb542bafc4e0ecd398703327813 (packet `## Review scope: delta`). Head measured: efbbad0e09f5efc9de6729406cc9a43186d079c2, the live head per the REST pulls API (`ev/HEAD.txt`).

## Evidence

- RESULT carry: `review_carry.py da591ca2f0 efbbad0e0` printed `FRESH-REVIEW`. The reason it gave is that 7c927f420 resolves `tests/golden/claimed_drift.txt` to something other than the union of its parents or the driver's output. The delta is three merges: 7dde618a5 (`ci: merge main`, bot), 7c927f420 (merges origin/main 44bcd60824) and efbbad0e0 (its tree equals 7c927f420's). No branch-authored commit is added.
- RESULT merge resolutions (`ev/remerge_diffs.txt`, `git show --remerge-diff`). 7dde618a5 had no hand resolution: `LEDGER-MERGE: resolved` on `tests/structure_budgets.json` and `tests/closures.json`. In 7c927f420 the driver printed `MERGE-CLAIM: refused tests/golden/claimed_drift.txt`, because main's v10.2.5 stamp moved `claims-for:` from 10.2.4 to 10.2.5. The hand resolution keeps main's header, `claims-for: 10.2.5` (equal to `VERSION`), and main's five R11-SEAM-product-text buffer-label claims. It then appends the PR's one `coord_all_features` wood-cost line. No other path needed a hand resolution.
- RESULT claims: `env_drift.py --all 44bcd60824` printed `CLAIMED coord_all_features: 2 leaves moved`, `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56`, rc 0 (`ev/env_drift.txt`). Main's four other buffer-label claims are byte-identical to the merge base, so they are inherited from main, not this branch's. The three-dot claim-file diff is the PR's single `coord_all_features` line (`ev/claims_version_diff.txt`). The refused claim merge is therefore resolved correctly: every moved fixture is claimed, and the branch's own claim moved.
- RESULT PR's own production diff unchanged: the `-U0` +/- lines of the three-dot diff over `custom_components/` and `www/` are byte-identical at da591ca2f0 (base d6da72aa8c) and at this head (base 44bcd60824), 333 lines each (`ev/own_diff_delta.txt` is empty).
- RESULT widening assessed, not applied. Main's delta touches three files the PR also edits:
  - `coordinator.py`: main adds `house_level`, room-list stand-ins and the learners' room gating.
  - `sensor.py`: docstrings of the indoor and upper-floor sensors.
  - `www/heatpump-optimizer-card.js`: STRINGS keys, setup slot labels and health-input labels.

  The PR's hunks are the wood fuel line, the savings sensor attributes, and the card's receipt and wood rows (`_planned_fuel_sek` / `fuel_cost`, `MonthlySavingsSensor`, `receiptHtml`). They share no symbol with main's hunks and merged textually clean. No reviewed code is put at a non-obvious risk CI would not detect, so the scope stays the delta.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 7 changed production file(s); rule A 0, B 0, C 0 (13 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- RESULT targeted mutant (mine): I dropped `savings_sek is None or` from `ledger.savings_pct`'s guard in a separate worktree at this head. `tests/features_surface.py` then went red, rc 1, with `TypeError: unsupported operand type(s) for /: 'NoneType' and 'float'`: a row that states no saving reaches the percentage. This is the reason the fix states (`ev/mutant_savings_pct.txt`), and the worktree was removed afterwards. Otherwise the mutation proof is carried from earlier rounds, because no production line of the PR moved.
- RESULT harness: `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_wood_cost_saving.py` at the head printed `RESULT summary: 0 failed []`, rc 0 (`ev/harness_head.txt`). This is the group's own harness; no separate finder's harness exists for this owner-ruling group.
- RESULT kernels: `cloud-setup.sh --kernels bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py && PYTHONPATH=tests/hastub python3 tests/features_plan.py'` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, rc 0 (`ev/kernels_full.txt`; at least `ALL 635 FEATURE CHECKS (surface) PASSED`).
- RESULT structure: `tests/structure.py` printed `STRUCTURE RATCHET PASSED`, rc 0 (`ev/structure.txt`). The raises against the merge base keep their sizes: `class_excess_loc` 16929 -> 16974 (+45) and `module_excess_loc` 21479 -> 21517 (+38) (`ev/budgets_diff.txt`). These are the same increments as at the reviewed head (+45, +38); only main's base moved. The delta adds no production line, so it creates no new raise payment.
- VERSION, the manifest, `RELEASE_NOTES.md` and `card_claimed_drift.txt` have no three-dot diff (`ev/claims_version_diff.txt` holds only the claim line).
- `git merge-tree --write-tree origin/main efbbad0e0` against origin/main 44bcd60824 exited 0 (`ev/merge_tree.txt`). The head is 0 commits behind main.
- `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract read is current (`ev/roles_diff.txt`).
- CI: classify RED (above). The other reds are `budget-raise-gate` (the owner's approval, owed at this head) and `tests / nightly-status`. When classify printed RED, `tests / closures`, `coverage`, `fast (3.14, 3/4)`, `mutation` and `replay` were still in progress (`ev/check_runs.txt`). The owed-reds set is `ev/owed_reds.txt`.
- Previous verdict's findings: its one finding (review_packet head-read 403, instrument friction) was dismissed paperwork, not code. It recurs this round (below).
- D12: the delta is main-merge resolutions with no new behaviour, so it reaches no new axis. The matrix stands as reviewed at 900316db8982.

## Findings

- Instrument friction, repeated for the fifth round: `review_packet.py render` printed `REFUSE head-ready ... classify unreadable (rc 2): REFUSE head: could not read #4067's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions`. In the same session, a direct `merge_train.py classify` read the head over REST. Carry: dismissed: instrument friction recorded for the orchestrator's round-end friction count; the direct classify read the head
- Main is red at 44bcd60824: `tests/guard_pins.py` (KeyError 'Buffer tank: 35 L', #4146's pins against #4196's label), `owner_only_channel.py`'s SCOPES null arm and `check_scopes.py --self-test` all fail there. Every open PR merging this main inherits the reds. Carry: dismissed: main's own red, the orchestrator's to repair on main (gate red on main's push run at 44bcd60824); not this PR's diff
- `merge_train.py classify --pr 4067` labels the two instrument-self-tests steps `INTRODUCED`, but both fail identically at this PR's merge base 44bcd60824. Classify compared them against a baseline that is not main's current tip. Carry: dismissed: instrument friction recorded for the orchestrator's round-end friction count; the reproduction at the merge base is in ev/red_repro.txt

## Delta diff: git diff efbbad0e09f5efc9de6729406cc9a43186d079c2 b8f7b894cd825115c14cc2a8ee979980d6032c48
diff --git a/RELEASE_NOTES.md b/RELEASE_NOTES.md
index 4b5b8f9124..b0694a713e 100644
--- a/RELEASE_NOTES.md
+++ b/RELEASE_NOTES.md
@@ -1,3 +1,26 @@
+## v10.2.6
+
+**Patch stamp: 12 merges since v10.2.5: `set_thermal_parameters` refuses hot-water keys on an install without hot water and takes an optional `entry_id`, setup and health text follows the install's layout, and two catalogue descriptions name the wood-mix probe; the rest is the plan page, CI and tooling.**
+
+No action is needed to update.
+
+### Integration changes
+
+- #4194 `set_thermal_parameters` refuses `dhw_windows` or `dhw_tank_volume` when an entry the call reaches has no hot water, before anything is written; the service takes an optional `entry_id`, as `set_boost` and `apply_schedule` do (R11-D12-apply-schedule-dhw, part 2).
+- #4196 User-facing text matches the code: the window refusals fall back to the catalogue English, an install without a store buffer names it "System water", two catalog layouts take positional wording when the install's floor answer contradicts the emitter named, and the health page names the floor-loop return probe by the lower-zone answer (R11-SEAM-product-text).
+- #4198 The `buffer_tank_temp_entity` and `valve_outlet_temp_entity` descriptions name the buffer probe as the heat-pump side of the wood mix without the two-tank model, in strings.json, en, sv and de (R11-D12-WOOD-MIX-PROBE-TEXT).
+
+### Evidence, tests and tooling
+
+No change to the integration's behaviour.
+
+- #4146, #4149 mutation pins for the topology and sensor survivors.
+- #4172 plan page: capacity pauses, capacity-aware replan and cost recalibration.
+- #4178 train throughput, part 1: post-merge bookkeeping off the merge path, proof push before pre-approval.
+- #4197 solver basins: the per-seed basin harness; no production line changes.
+- #4199 `codescan_wait` reads an earlier-attempt codeql job as carried over.
+- #4110, #4204, #4207 record: delivery rows.
+
 ## v10.2.5
 
 **Patch stamp: 13 merges since v10.2.4: fixes for installs without indoor learners, the DHW-path space solve and the card's charge slots, and a store seam move; the rest is CI and tooling.**
diff --git a/VERSION b/VERSION
index 9b36ab7e7d..9a6a89b35c 100644
--- a/VERSION
+++ b/VERSION
@@ -1 +1 @@
-10.2.5
+10.2.6
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index a47daf0b5b..0c5fa7b292 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -6604,7 +6604,6 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             state.wood_tank_temperature = None
         _ctx_of(self).publish(self, state)
 
-
         # The four heat-pump signals (v5.3.0), read through the same reader
         # as everything else, so all four appear in this cycle's health with
         # their entity id and problem — a mode entity nobody can read is
diff --git a/custom_components/heatpump_optimizer/duty_legs.py b/custom_components/heatpump_optimizer/duty_legs.py
index 1883e7b6dd..92526d3841 100644
--- a/custom_components/heatpump_optimizer/duty_legs.py
+++ b/custom_components/heatpump_optimizer/duty_legs.py
@@ -162,8 +162,10 @@ def _mode_runs(
     the tank flat). An entry is a step's first leg after an idle step, or
     step 0's when the plan starts ``stopped``. The cut run starts at the last
     entry at or before the slot and is joined to ``before`` only from a
-    running start. It ends where the run does, so an idle step right of it
-    still continues it.
+    running start. It ends where the run does or before the first idle step
+    right of it, which stops the compressor: a hot-water share entered from
+    running heating and ended by a stop delivered nothing on Bankaifan's
+    recording (#3529, comment 7556716141).
     """
     codes = np.stack([first, np.where(two, last, IDLE)], axis=-1).reshape(*first.shape[:-1], -1)
     minutes = np.stack([first_min, step_minutes - first_min], axis=-1).reshape(codes.shape)
@@ -181,7 +183,10 @@ def _mode_runs(
     entry = np.zeros(codes.shape, dtype=bool)
     entry[..., ::2] = (first != IDLE) & np.roll(first == IDLE, 1, axis=-1)
     cut = np.maximum(s_idx, np.maximum.accumulate(np.where(entry, idx, 0), axis=-1))
-    cut_run = np.take_along_axis(cum, e_idx + 1, axis=-1) - np.take_along_axis(cum, cut, axis=-1)
+    stop = np.repeat(first == IDLE, 2, axis=-1)
+    next_stop = np.flip(np.minimum.accumulate(np.flip(np.where(stop, idx, idx[-1] + 1), -1), axis=-1), -1)
+    cut_end = np.minimum(e_idx, next_stop - 1)
+    cut_run = np.take_along_axis(cum, cut_end + 1, axis=-1) - np.take_along_axis(cum, cut, axis=-1)
     cut_run = np.where((cut == 0) & (codes == before) & (not stopped), math.inf, cut_run)
     left = np.where(s_idx > 0, np.take_along_axis(codes, np.maximum(s_idx - 1, 0), axis=-1), before)
     right = np.where(e_idx < idx[-1], np.take_along_axis(codes, np.minimum(e_idx + 1, idx[-1]), axis=-1), IDLE)
@@ -193,9 +198,9 @@ def _with_minimums(
 ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
     """The legs after the minimum-leg rule, to a fixed point.
 
-    R1: a hot-water run, cut at its entry from a stop, shorter than
-    ``dhw_min`` in a split step is lengthened to it, the heating leg
-    shrinking; a heating leg left under
+    R1: a hot-water run shorter than ``dhw_min`` in a split step is
+    lengthened to it, the heating leg shrinking; the run is cut at its entry
+    from a stop and at its exit into one. A heating leg left under
     :data:`SPLIT_MIN_MINUTES` serves the step whole hot water. R2: a heating
     run with hot water on both sides and shorter than ``heat_min`` serves its
     step whole hot water. Both only turn legs into hot water or lengthen it,
diff --git a/custom_components/heatpump_optimizer/manifest.json b/custom_components/heatpump_optimizer/manifest.json
index 3f052c938c..1985f49b78 100644
--- a/custom_components/heatpump_optimizer/manifest.json
+++ b/custom_components/heatpump_optimizer/manifest.json
@@ -25,5 +25,5 @@
     "scipy>=1.10.0",
     "threadpoolctl>=3.5.0"
   ],
-  "version": "10.2.5"
+  "version": "10.2.6"
 }
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index fded0f4669..656699a5ce 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -11,7 +11,7 @@
 
 const CARD_TAG = "heatpump-optimizer-card";
 const EDITOR_TAG = "heatpump-optimizer-card-editor";
-const CARD_VERSION = "10.2.5";
+const CARD_VERSION = "10.2.6";
 
 // Home Assistant's default --primary-color (#03a9f4) is 2.63:1 on a white
 // card — too light for text or for white label text on a filled button.
diff --git a/dev/audit/config/scopes.json b/dev/audit/config/scopes.json
index 8965838c4c..f0b0fcf4e6 100644
--- a/dev/audit/config/scopes.json
+++ b/dev/audit/config/scopes.json
@@ -362,6 +362,17 @@
       "M3",
       "M4"
      ]
+    },
+    {
+     "files": [
+      "dev/audit/harnesses/**"
+     ],
+     "steps": [
+      "M1",
+      "M2",
+      "M3",
+      "M4"
+     ]
     }
    ],
    "s3": [
@@ -465,7 +476,6 @@
      "files": [
       ".claude/hooks/*.sh",
       ".claude/workflows/*.js",
-      "dev/audit/harnesses/**",
       "tools/plan/**",
       "tools/policy/**",
       "tests/g*"
diff --git a/dev/audit/harnesses/dhw_short_charge.py b/dev/audit/harnesses/dhw_short_charge.py
new file mode 100644
index 0000000000..6fcc869012
--- /dev/null
+++ b/dev/audit/harnesses/dhw_short_charge.py
@@ -0,0 +1,220 @@
+#!/usr/bin/env python3
+"""Hot-water charges at minute resolution, and the legs R1 serves around them (carry 0af54cf3).
+
+Bankaifan's recording (#3529, comment 7556716141, posted 2026-12-09; window
+2026-12-05 to 2026-12-08, Europe/Berlin; ``tools/replay/export.py --days 3``,
+``--check`` clean) samples the supply and the tank every 30 s and the power
+meter about every 15 s, with the pump's operating-mode sensor. Design notes d3
+and d6 of R11-OUTSIDE-DHW-SHORT-CHARGE (design/R11-OUTSIDE-DHW-SHORT-CHARGE
+4e70edba68) asked for such a series through a charge from a stop and through
+one entered from running heating.
+
+Three subcommands, run from a worktree root:
+
+``cut EXPORT --out FIXTURE`` writes the committed fixture from the
+contributor's archive, which is never committed: of the export it keeps the
+format, time zone and window, the four entry options naming ``ROLE_KEYS``'s
+roles, and the rows of ``ENTITIES`` from ``PAD`` before each hot-water charge
+to ``PAD`` after it: every operating-mode row, and of the values the row in
+force at each ``GRID`` instant (each row's time and state only).
+The rest of the config entry, every other entity and every other attribute
+are dropped.
+
+``series FIXTURE`` prints, per charge (a run of the operating-mode sensor in
+``hot_water``): its entry (local time), what it was entered from (``stop``:
+the compressor at 0 Hz as the mode changed; else ``running <mode>``), its
+minutes, the supply and the tank at the entry, and the approach: the minutes
+from the entry to the first supply reading above the tank reading in force,
+``never`` where the charge ended first. Null control: the supply at the entry
+is below the tank in every charge, so no approach is 0 by construction.
+
+``sweep [--base DIR]`` runs every 4-step plan of space {0, 1, 2} and hot
+water {0, 0.2, 0.5, 1, 1.5, 2} kW at floor 0.5 through ``duty_legs._legs``
+under rule first {dhw, space} x before {IDLE, SPACE, DHW} x stopped
+{false, true} x dhw_min {0, 10}, heat_min 0, extra None, and counts per arm
+``exit_short``: the split steps whose hot-water leg is the step's last, an
+idle step right of it, served under dhw_min. With ``--base`` it adds the steps
+whose legs differ (``moved``) and those of them that are not such a step
+(``moved_elsewhere``, the null: 0), and the moved total of the rule-"dhw" and
+dhw_min-0 arms (the second null: 0).
+
+    PYTHONPATH=tests/hastub:custom_components:tests \\
+        python3 dev/audit/harnesses/dhw_short_charge.py sweep --base <base worktree>
+"""
+from __future__ import annotations
+
+import argparse
+import bisect
+import io
+import itertools
+import json
+import subprocess
+import sys
+from datetime import datetime, timedelta
+from pathlib import Path
+from zoneinfo import ZoneInfo
+
+import numpy as np
+
+MODE = "sensor.e_7ed5f45e6c"  # the export's mask of the pump's operating-mode sensor
+SUPPLY, TANK, POWER, FREQ = ("sensor.heat_pump_supply_temp", "sensor.dhw_temp", "sensor.heat_pump_power",
+                             "sensor.compressor_freq_sensor")
+ENTITIES = (MODE, SUPPLY, TANK, POWER, FREQ)
+#: The entry options naming the four roles, the one part of the config entry kept.
+ROLE_KEYS = {SUPPLY: "heat_pump_supply_temp_entity", TANK: "dhw_temp_entity", POWER: "heat_pump_power_entity",
+             FREQ: "compressor_freq_sensor"}
+#: Minutes kept either side of a charge: the heating before an entry and the stop after an exit.
+PAD = timedelta(minutes=10)
+#: The grid a value is kept on: the row in force at each instant (the meter's own period; supply and tank report
+#: every 30 s).
+GRID = timedelta(seconds=15)
+SPACE_KW, DHW_KW, FLOOR_KW, STEPS = (0.0, 1.0, 2.0), (0.0, 0.2, 0.5, 1.0, 1.5, 2.0), 0.5, 4
+#: Minutes: a leg R1 lengthened reads the minimum less a float's rounding.
+TOL_MIN = 1e-6
+ARMS = list(itertools.product(("dhw", "space"), (0, 1, 2), (False, True), (0.0, 10.0)))
+
+
+def _t(text: str) -> datetime:
+    return datetime.fromisoformat(text)
+
+
+def _charges(rows: list) -> list[tuple[datetime, datetime, str]]:
+    """Each run of ``hot_water`` rows: entry, exit and the mode before it."""
+    out, entry, prev = [], None, None
+    for row in rows:
+        if row[1] == "hot_water" and entry is None:
+            entry, before = _t(row[0]), prev
+        elif row[1] != "hot_water" and entry is not None:
+            out.append((entry, _t(row[0]), before))
+            entry = None
+        prev = row[1]
+    return out
+
+
+def cut(export: Path, out: Path) -> None:
+    src = json.loads(export.read_text())
+    spans = [(a - PAD, b + PAD) for a, b, _ in _charges(src["states"][MODE])]
+    states = {}
+    for ent in ENTITIES:
+        rows, kept = src["states"][ent], []
+        times = [_t(r[0]) for r in rows]
+        for a, b in spans:
+            if ent == MODE:
+                picks = range(max(bisect.bisect_right(times, a) - 1, 0), bisect.bisect_right(times, b))
+            else:
+                grid = (a + GRID * k for k in range(int((b - a) / GRID) + 1))
+                picks = sorted({i for i in (bisect.bisect_right(times, g) - 1 for g in grid) if i >= 0})
+            for r in (rows[i] for i in picks):
+                row = [r[0], r[1], {}, None]
+                if not kept or kept[-1][0] != row[0]:
+                    kept.append(row)
+        states[ent] = kept
+    options = {key: ent for ent, key in ROLE_KEYS.items() if src["entry"]["options"].get(key) == ent}
+    fixture = {"format": src["format"], "time_zone": src["time_zone"], "window": src["window"],
+               "entry": {"data": {}, "options": options}, "inputs": list(ENTITIES), "states": states}
+    out.write_text(json.dumps(fixture, indent=None, separators=(",", ":")) + "\n")
+
+
+def _at(rows: list, t: datetime) -> float | None:
+    i = bisect.bisect_right([_t(r[0]) for r in rows], t) - 1
+    try:
+        return float(rows[i][1]) if i >= 0 else None
+    except (TypeError, ValueError):
+        return None
+
+
+def series(fixture: Path) -> None:
+    d = json.loads(fixture.read_text())
+    tz, s = ZoneInfo(d["time_zone"]), d["states"]
+    print("entry (local)     from             minutes  supply  tank  approach")
+    for entry, exit_, before in _charges(s[MODE]):
+        hz = _at(s[FREQ], entry - timedelta(seconds=1))
+        origin = "stop" if not hz else f"running {before}"
+        sup0, tank0 = _at(s[SUPPLY], entry), _at(s[TANK], entry)
+        times = sorted({_t(r[0]) for r in s[SUPPLY] + s[TANK] if entry <= _t(r[0]) < exit_})
+        passed = next((t for t in times if _at(s[SUPPLY], t) > _at(s[TANK], t)), None)
+        approach = "never" if passed is None else f"{(passed - entry).total_seconds() / 60:.1f}"
+        print(f"{entry.astimezone(tz):%Y-%m-%d %H:%M}  {origin:15s}  {(exit_ - entry).total_seconds() / 60:7.1f}"
+              f"  {sup0:6.1f}  {tank0:4.1f}  {approach}")
+
+
+def _dump(tree: Path) -> bytes:
+    """Every arm's legs under ``tree``'s ``duty_legs``, as an npz."""
+    sys.path[:0] = [str(tree / "custom_components"), str(tree / "tests" / "hastub")]
+    from heatpump_optimizer import duty_legs as dl
+    from heatpump_optimizer.plan_step import PLAN_STEP_MINUTES
+
+    space = np.array(list(itertools.product(SPACE_KW, repeat=STEPS)))
+    dhw = np.array(list(itertools.product(DHW_KW, repeat=STEPS)))
+    space, dhw = np.repeat(space, len(dhw), axis=0), np.tile(dhw, (len(space), 1))
+    out = {}
+    for n, (first, before, stopped, dhw_min) in enumerate(ARMS):
+        rule = dl.LegRule(first, None, 0.0, dhw_min, before, stopped)
+        f, l, t, m = dl._legs(space, dhw, FLOOR_KW, PLAN_STEP_MINUTES, rule)
+        out[f"a{n}"] = np.stack([f, l, t.astype(float), m], axis=0)
+    buf = io.BytesIO()
+    np.savez_compressed(buf, **out)
+    return buf.getvalue()
+
+
+def _load(tree: Path) -> dict[str, np.ndarray]:
+    raw = subprocess.run([sys.executable, __file__, "dump", str(tree)], check=True, capture_output=True).stdout
+    return dict(np.load(io.BytesIO(raw)))
+
+
+def _exit_step(legs: np.ndarray) -> np.ndarray:
+    """Per step: a split step whose last leg is hot water with an idle step right of it."""
+    first, last, two = legs[0], legs[1], legs[2] > 0
+    idle_after = np.zeros(first.shape, dtype=bool)
+    idle_after[:, :-1] = first[:, 1:] == 0
+    return two & (last == 2) & idle_after
+
+
+def sweep(base: Path | None) -> None:
+    head = _load(Path(__file__).resolve().parents[3])
+    old = _load(base) if base else None
+    nulls = {"moved_elsewhere": 0, "moved_dhw_first_or_off": 0}
+    print(f"plans per arm: {len(SPACE_KW) ** STEPS * len(DHW_KW) ** STEPS}, arms: {len(ARMS)}")
+    for n, (first, before, stopped, dhw_min) in enumerate(ARMS):
+        legs = head[f"a{n}"]
+
+        def short(x: np.ndarray) -> int:
+            return int((_exit_step(x) & (15.0 - x[3] < dhw_min - TOL_MIN)).sum())
+
+        row = f"rule={first} before={before} stopped={int(stopped)} dhw_min={dhw_min:g}: exit_short head={short(legs)}"
+        if old is not None:
+            b = old[f"a{n}"]
+            moved = (b != legs).any(axis=0)
+            elsewhere = int((moved & ~(_exit_step(b) | _exit_step(legs))).sum())
+            row += f" base={short(b)} moved={int(moved.sum())} moved_elsewhere={elsewhere}"
+            nulls["moved_elsewhere"] += elsewhere
+            if first == "dhw" or dhw_min == 0:
+                nulls["moved_dhw_first_or_off"] += int(moved.sum())
+        print(row)
+    if old is not None:
+        print("TOTAL " + " ".join(f"{k}={v}" for k, v in nulls.items()))
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser()
+    sub = ap.add_subparsers(dest="cmd", required=True)
+    c = sub.add_parser("cut")
+    c.add_argument("export", type=Path)
+    c.add_argument("--out", type=Path, required=True)
+    sub.add_parser("series").add_argument("fixture", type=Path)
+    sub.add_parser("sweep").add_argument("--base", type=Path)
+    sub.add_parser("dump").add_argument("tree", type=Path)
+    a = ap.parse_args()
+    if a.cmd == "cut":
+        cut(a.export, a.out)
+    elif a.cmd == "series":
+        series(a.fixture)
+    elif a.cmd == "sweep":
+        sweep(a.base)
+    else:
+        sys.stdout.buffer.write(_dump(a.tree))
+    return 0
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json b/dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json
new file mode 100644
index 0000000000..d2e52dbe22
--- /dev/null
+++ b/dev/audit/harnesses/dhw_short_charge/contrib-2026-12-05-to-07.json
@@ -0,0 +1 @@
+{"format":"hpo-replay/1","time_zone":"Europe/Berlin","window":{"end":"2026-12-08T00:00:00+01:00","start":"2026-12-05T00:00:00+01:00"},"entry":{"data":{},"options":{"heat_pump_supply_temp_entity":"sensor.heat_pump_supply_temp","dhw_temp_entity":"sensor.dhw_temp","heat_pump_power_entity":"sensor.heat_pump_power","compressor_freq_sensor":"sensor.compressor_freq_sensor"}},"inputs":["sensor.e_7ed5f45e6c","sensor.heat_pump_supply_temp","sensor.dhw_temp","sensor.heat_pump_power","sensor.compressor_freq_sensor"],"states":{"sensor.e_7ed5f45e6c":[["2026-12-05T01:00:56.419644+00:00","no_request",{},null],["2026-12-05T05:47:10.411412+00:00","heating",{},null],["2026-12-05T05:52:10.409785+00:00","hot_water",{},null],["2026-12-05T06:36:19.405347+00:00","no_request",{},null],["2026-12-05T08:44:49.429029+00:00","hot_water",{},null],["2026-12-05T09:13:29.684111+00:00","hot_water",{},null],["2026-12-05T09:19:36.684522+00:00","heating",{},null],["2026-12-05T09:28:40.112114+00:00","heating",{},null],["2026-12-05T09:31:42.391178+00:00","defrost",{},null],["2026-12-05T09:34:42.415771+00:00","no_request",{},null],["2026-12-05T09:39:42.392153+00:00","hot_water",{},null],["2026-12-05T09:41:12.364354+00:00","heating",{},null],["2026-12-05T10:03:44.417240+00:00","heating",{},null],["2026-12-05T11:01:17.359674+00:00","hot_water",{},null],["2026-12-05T11:38:21.360949+00:00","no_request",{},null],["2026-12-06T22:00:07.362748+00:00","heating",{},null],["2026-12-06T22:35:07.376413+00:00","hot_water",{},null],["2026-12-06T23:14:07.368546+00:00","no_request",{},null],["2026-12-07T01:45:37.416785+00:00","no_request",{},null],["2026-12-07T11:42:12.187946+00:00","heating",{},null],["2026-12-07T11:44:45.032964+00:00","defrost",{},null],["2026-12-07T11:50:45.026100+00:00","heating",{},null],["2026-12-07T11:51:45.034049+00:00","hot_water",{},null],["2026-12-07T11:54:45.026689+00:00","no_request",{},null]],"sensor.heat_pump_supply_temp":[["2026-12-05T05:42:10.393415+00:00","26.9",{},null],["2026-12-05T05:43:10.393087+00:00","26.8",{},null],["2026-12-05T05:47:10.399444+00:00","24.7",{},null],["2026-12-05T05:47:40.445644+00:00","25.6",{},null],["2026-12-05T05:48:10.393999+00:00","26.7",{},null],["2026-12-05T05:48:40.428450+00:00","27.8",{},null],["2026-12-05T05:49:10.396226+00:00","30.3",{},null],["2026-12-05T05:49:40.443446+00:00","30.6",{},null],["2026-12-05T05:50:10.396418+00:00","30.4",{},null],["2026-12-05T05:50:40.487585+00:00","30.8",{},null],["2026-12-05T05:51:10.400969+00:00","31.2",{},null],["2026-12-05T05:51:40.445004+00:00","31.3",{},null],["2026-12-05T05:52:10.399711+00:00","31.4",{},null],["2026-12-05T05:52:40.436280+00:00","35.0",{},null],["2026-12-05T05:53:10.395913+00:00","41.2",{},null],["2026-12-05T05:53:40.473168+00:00","42.0",{},null],["2026-12-05T05:54:10.423370+00:00","42.4",{},null],["2026-12-05T05:54:40.435267+00:00","42.0",{},null],["2026-12-05T05:55:10.397479+00:00","41.7",{},null],["2026-12-05T05:55:40.422882+00:00","41.5",{},null],["2026-12-05T05:56:10.405620+00:00","41.4",{},null],["2026-12-05T05:57:40.454026+00:00","41.6",{},null],["2026-12-05T05:58:10.396152+00:00","41.8",{},null],["2026-12-05T05:58:40.431120+00:00","42.1",{},null],["2026-12-05T05:59:10.399084+00:00","42.2",{},null],["2026-12-05T05:59:40.422306+00:00","42.4",{},null],["2026-12-05T06:00:10.394940+00:00","42.8",{},null],["2026-12-05T06:00:40.420776+00:00","43.0",{},null],["2026-12-05T06:01:10.394714+00:00","43.3",{},null],["2026-12-05T06:01:40.443228+00:00","43.5",{},null],["2026-12-05T06:02:10.395144+00:00","43.8",{},null],["2026-12-05T06:02:40.424325+00:00","44.0",{},null],["2026-12-05T06:03:10.396156+00:00","44.2",{},null],["2026-12-05T06:03:40.435933+00:00","44.5",{},null],["2026-12-05T06:04:10.396696+00:00","44.8",{},null],["2026-12-05T06:04:40.426448+00:00","45.0",{},null],["2026-12-05T06:05:10.395744+00:00","45.2",{},null],["2026-12-05T06:05:40.435054+00:00","45.6",{},null],["2026-12-05T06:06:10.396457+00:00","45.8",{},null],["2026-12-05T06:06:40.449939+00:00","46.1",{},null],["2026-12-05T06:07:10.395044+00:00","46.3",{},null],["2026-12-05T06:07:40.433800+00:00","46.7",{},null],["2026-12-05T06:08:10.402978+00:00","46.8",{},null],["2026-12-05T06:08:40.425946+00:00","47.1",{},null],["2026-12-05T06:09:10.398278+00:00","47.3",{},null],["2026-12-05T06:09:40.435955+00:00","47.7",{},null],["2026-12-05T06:10:10.399402+00:00","47.9",{},null],["2026-12-05T06:10:40.424682+00:00","48.1",{},null],["2026-12-05T06:11:10.397352+00:00","48.3",{},null],["2026-12-05T06:11:40.440984+00:00","48.5",{},null],["2026-12-05T06:12:10.401372+00:00","48.8",{},null],["2026-12-05T06:12:40.426547+00:00","49.0",{},null],["2026-12-05T06:13:10.399637+00:00","49.2",{},null],["2026-12-05T06:13:40.435716+00:00","49.4",{},null],["2026-12-05T06:14:10.394879+00:00","49.6",{},null],["2026-12-05T06:14:40.421850+00:00","49.9",{},null],["2026-12-05T06:15:10.396519+00:00","50.0",{},null],["2026-12-05T06:15:40.464042+00:00","50.2",{},null],["2026-12-05T06:16:10.425417+00:00","50.4",{},null],["2026-12-05T06:16:40.472695+00:00","50.7",{},null],["2026-12-05T06:17:10.395222+00:00","50.8",{},null],["2026-12-05T06:17:40.475612+00:00","51.2",{},null],["2026-12-05T06:18:10.398755+00:00","51.4",{},null],["2026-12-05T06:18:40.433359+00:00","51.5",{},null],["2026-12-05T06:19:10.405774+00:00","51.7",{},null],["2026-12-05T06:19:40.455605+00:00","52.0",{},null],["2026-12-05T06:20:10.395020+00:00","52.2",{},null],["2026-12-05T06:21:10.397152+00:00","52.3",{},null],["2026-12-05T06:21:47.255376+00:00","52.5",{},null],["2026-12-05T06:22:19.717224+00:00","52.8",{},null],["2026-12-05T06:22:49.429111+00:00","52.9",{},null],["2026-12-05T06:23:19.397492+00:00","53.0",{},null],["2026-12-05T06:23:49.441609+00:00","53.1",{},null],["2026-12-05T06:24:19.399034+00:00","53.2",{},null],["2026-12-05T06:24:49.418991+00:00","53.7",{},null],["2026-12-05T06:25:49.479778+00:00","53.8",{},null],["2026-12-05T06:26:19.398272+00:00","53.9",{},null],["2026-12-05T06:26:49.438127+00:00","54.0",{},null],["2026-12-05T06:27:19.399630+00:00","54.2",{},null],["2026-12-05T06:27:49.442931+00:00","54.3",{},null],["2026-12-05T06:29:19.396013+00:00","54.8",{},null],["2026-12-05T06:29:49.446706+00:00","54.7",{},null],["2026-12-05T06:30:19.402460+00:00","54.8",{},null],["2026-12-05T06:30:49.427033+00:00","55.0",{},null],["2026-12-05T06:31:19.399471+00:00","55.3",{},null],["2026-12-05T06:32:49.414896+00:00","55.4",{},null],["2026-12-05T06:33:19.399189+00:00","55.6",{},null],["2026-12-05T06:33:49.444473+00:00","56.0",{},null],["2026-12-05T06:35:19.400380+00:00","56.3",{},null],["2026-12-05T06:35:49.432452+00:00","56.6",{},null],["2026-12-05T06:36:49.447956+00:00","56.4",{},null],["2026-12-05T06:37:19.397275+00:00","56.1",{},null],["2026-12-05T06:37:49.497852+00:00","55.9",{},null],["2026-12-05T06:38:19.410752+00:00","55.7",{},null],["2026-12-05T06:38:49.423752+00:00","55.5",{},null],["2026-12-05T06:39:19.402643+00:00","55.3",{},null],["2026-12-05T06:39:49.470137+00:00","54.7",{},null],["2026-12-05T06:40:19.421118+00:00","54.0",{},null],["2026-12-05T06:40:49.438694+00:00","53.4",{},null],["2026-12-05T06:41:19.406259+00:00","52.8",{},null],["2026-12-05T06:41:49.453581+00:00","52.4",{},null],["2026-12-05T06:42:19.402616+00:00","52.0",{},null],["2026-12-05T06:42:49.432553+00:00","51.6",{},null],["2026-12-05T06:43:19.408222+00:00","51.3",{},null],["2026-12-05T06:43:49.450518+00:00","50.9",{},null],["2026-12-05T06:44:19.636007+00:00","50.5",{},null],["2026-12-05T06:44:49.430290+00:00","50.1",{},null],["2026-12-05T06:45:19.396353+00:00","49.8",{},null],["2026-12-05T06:45:49.429801+00:00","49.6",{},null],["2026-12-05T08:33:19.400105+00:00","31.9",{},null],["2026-12-05T08:35:49.437632+00:00","31.8",{},null],["2026-12-05T08:36:49.434464+00:00","27.7",{},null],["2026-12-05T08:37:19.400147+00:00","24.4",{},null],["2026-12-05T08:37:49.440934+00:00","25.5",{},null],["2026-12-05T08:38:19.395768+00:00","25.6",{},null],["2026-12-05T08:38:49.428667+00:00","25.7",{},null],["2026-12-05T08:40:19.397689+00:00","25.8",{},null],["2026-12-05T08:41:49.455772+00:00","25.9",{},null],["2026-12-05T08:45:19.394145+00:00","25.6",{},null],["2026-12-05T08:45:49.471843+00:00","30.2",{},null],["2026-12-05T08:46:19.398511+00:00","34.1",{},null],["2026-12-05T08:46:49.458369+00:00","37.5",{},null],["2026-12-05T08:47:19.408704+00:00","39.6",{},null],["2026-12-05T08:47:49.457566+00:00","38.3",{},null],["2026-12-05T08:48:19.396787+00:00","38.1",{},null],["2026-12-05T08:48:49.466404+00:00","38.0",{},null],["2026-12-05T08:49:49.437936+00:00","38.7",{},null],["2026-12-05T08:50:19.399501+00:00","38.5",{},null],["2026-12-05T08:50:49.436708+00:00","38.4",{},null],["2026-12-05T08:51:49.435180+00:00","38.5",{},null],["2026-12-05T08:52:19.401997+00:00","38.7",{},null],["2026-12-05T08:52:49.432094+00:00","39.0",{},null],["2026-12-05T08:53:19.398709+00:00","38.9",{},null],["2026-12-05T08:53:49.454139+00:00","39.1",{},null],["2026-12-05T08:54:19.399429+00:00","39.4",{},null],["2026-12-05T08:54:49.426534+00:00","39.8",{},null],["2026-12-05T08:55:19.400444+00:00","40.0",{},null],["2026-12-05T08:55:49.447969+00:00","40.1",{},null],["2026-12-05T08:56:19.396784+00:00","40.3",{},null],["2026-12-05T08:56:49.437110+00:00","40.6",{},null],["2026-12-05T08:57:19.395478+00:00","40.8",{},null],["2026-12-05T08:57:49.446826+00:00","41.2",{},null],["2026-12-05T08:58:19.402001+00:00","41.4",{},null],["2026-12-05T08:58:49.433610+00:00","41.6",{},null],["2026-12-05T08:59:19.411743+00:00","41.8",{},null],["2026-12-05T08:59:49.457560+00:00","42.1",{},null],["2026-12-05T09:00:19.403203+00:00","42.5",{},null],["2026-12-05T09:00:49.441131+00:00","42.7",{},null],["2026-12-05T09:01:49.472470+00:00","43.0",{},null],["2026-12-05T09:02:19.405992+00:00","43.3",{},null],["2026-12-05T09:02:49.435887+00:00","43.6",{},null],["2026-12-05T09:03:19.395900+00:00","43.9",{},null],["2026-12-05T09:04:19.400697+00:00","44.1",{},null],["2026-12-05T09:04:49.427077+00:00","44.4",{},null],["2026-12-05T09:05:19.395004+00:00","44.6",{},null],["2026-12-05T09:05:49.455034+00:00","44.9",{},null],["2026-12-05T09:06:19.401942+00:00","45.0",{},null],["2026-12-05T09:06:49.447536+00:00","45.1",{},null],["2026-12-05T09:07:19.410748+00:00","45.3",{},null],["2026-12-05T09:07:49.443312+00:00","45.6",{},null],["2026-12-05T09:08:19.400171+00:00","46.0",{},null],["2026-12-05T09:08:49.430808+00:00","46.2",{},null],["2026-12-05T09:09:49.465360+00:00","46.4",{},null],["2026-12-05T09:10:19.400455+00:00","46.7",{},null],["2026-12-05T09:13:29.661388+00:00","47.5",{},null],["2026-12-05T09:14:00.075562+00:00","48.1",{},null],["2026-12-05T09:14:36.430219+00:00","48.3",{},null],["2026-12-05T09:15:06.615017+00:00","48.5",{},null],["2026-12-05T09:15:36.660464+00:00","48.8",{},null],["2026-12-05T09:16:06.612822+00:00","48.9",{},null],["2026-12-05T09:17:06.610360+00:00","49.1",{},null],["2026-12-05T09:17:36.690155+00:00","49.5",{},null],["2026-12-05T09:18:06.621695+00:00","49.7",{},null],["2026-12-05T09:19:06.614864+00:00","49.8",{},null],["2026-12-05T09:19:36.673936+00:00","50.0",{},null],["2026-12-05T09:20:06.618516+00:00","50.4",{},null],["2026-12-05T09:20:36.654212+00:00","38.4",{},null],["2026-12-05T09:21:06.614317+00:00","31.2",{},null],["2026-12-05T09:21:36.818763+00:00","28.6",{},null],["2026-12-05T09:22:06.613531+00:00","28.2",{},null],["2026-12-05T09:22:36.659230+00:00","28.6",{},null],["2026-12-05T09:23:06.655500+00:00","29.1",{},null],["2026-12-05T09:23:36.840152+00:00","29.5",{},null],["2026-12-05T09:24:06.640993+00:00","29.7",{},null],["2026-12-05T09:24:36.742778+00:00","29.8",{},null],["2026-12-05T09:25:06.608354+00:00","29.6",{},null],["2026-12-05T09:25:36.765003+00:00","29.5",{},null],["2026-12-05T09:28:40.081136+00:00","29.1",{},null],["2026-12-05T09:30:42.398220+00:00","29.3",{},null],["2026-12-05T09:31:12.351980+00:00","29.4",{},null],["2026-12-05T09:31:42.383673+00:00","29.2",{},null],["2026-12-05T09:32:42.389153+00:00","29.6",{},null],["2026-12-05T09:33:12.352510+00:00","23.7",{},null],["2026-12-05T09:33:42.387972+00:00","23.8",{},null],["2026-12-05T09:34:12.355607+00:00","24.7",{},null],["2026-12-05T09:34:42.405919+00:00","24.9",{},null],["2026-12-05T09:35:42.377574+00:00","25.0",{},null],["2026-12-05T09:37:42.378486+00:00","25.1",{},null],["2026-12-05T09:39:12.357467+00:00","25.2",{},null],["2026-12-05T09:40:12.375058+00:00","25.6",{},null],["2026-12-05T09:40:42.431098+00:00","39.1",{},null],["2026-12-05T09:41:12.351483+00:00","43.0",{},null],["2026-12-05T09:41:42.414124+00:00","39.5",{},null],["2026-12-05T09:42:12.359224+00:00","34.2",{},null],["2026-12-05T09:42:42.410990+00:00","31.6",{},null],["2026-12-05T09:43:12.353244+00:00","31.1",{},null],["2026-12-05T09:43:42.409475+00:00","31.4",{},null],["2026-12-05T09:44:12.360472+00:00","31.6",{},null],["2026-12-05T09:44:42.411942+00:00","30.7",{},null],["2026-12-05T09:45:14.291510+00:00","29.7",{},null],["2026-12-05T09:45:44.390861+00:00","29.9",{},null],["2026-12-05T09:46:14.358463+00:00","30.1",{},null],["2026-12-05T09:46:44.385953+00:00","29.9",{},null],["2026-12-05T09:47:14.348695+00:00","29.5",{},null],["2026-12-05T09:47:44.384135+00:00","29.3",{},null],["2026-12-05T09:48:14.353737+00:00","29.1",{},null],["2026-12-05T09:49:14.355658+00:00","29.2",{},null],["2026-12-05T09:50:14.362340+00:00","29.3",{},null],["2026-12-05T10:50:17.358596+00:00","31.3",{},null],["2026-12-05T10:51:47.391470+00:00","31.2",{},null],["2026-12-05T10:52:17.354035+00:00","31.3",{},null],["2026-12-05T10:53:17.357953+00:00","31.2",{},null],["2026-12-05T10:54:17.352115+00:00","31.3",{},null],["2026-12-05T10:54:47.417516+00:00","31.2",{},null],["2026-12-05T10:55:17.363141+00:00","31.3",{},null],["2026-12-05T10:55:47.393747+00:00","31.2",{},null],["2026-12-05T10:57:47.493634+00:00","31.1",{},null],["2026-12-05T10:58:47.539203+00:00","31.0",{},null],["2026-12-05T10:59:17.353485+00:00","31.1",{},null],["2026-12-05T11:01:17.354787+00:00","31.0",{},null],["2026-12-05T11:01:47.388729+00:00","31.6",{},null],["2026-12-05T11:02:17.367064+00:00","41.8",{},null],["2026-12-05T11:02:47.412712+00:00","45.5",{},null],["2026-12-05T11:03:17.359648+00:00","46.6",{},null],["2026-12-05T11:03:47.415965+00:00","47.2",{},null],["2026-12-05T11:04:17.374655+00:00","47.5",{},null],["2026-12-05T11:04:47.405752+00:00","47.6",{},null],["2026-12-05T11:05:17.374429+00:00","47.2",{},null],["2026-12-05T11:05:47.401848+00:00","46.6",{},null],["2026-12-05T11:06:17.352581+00:00","46.3",{},null],["2026-12-05T11:06:47.384125+00:00","46.1",{},null],["2026-12-05T11:07:47.390181+00:00","46.2",{},null],["2026-12-05T11:08:17.375072+00:00","46.3",{},null],["2026-12-05T11:08:47.425217+00:00","46.6",{},null],["2026-12-05T11:09:17.354277+00:00","46.7",{},null],["2026-12-05T11:09:47.384106+00:00","47.0",{},null],["2026-12-05T11:10:17.357802+00:00","47.2",{},null],["2026-12-05T11:10:47.396353+00:00","47.5",{},null],["2026-12-05T11:11:17.366827+00:00","47.7",{},null],["2026-12-05T11:11:47.378392+00:00","47.9",{},null],["2026-12-05T11:12:17.351778+00:00","48.2",{},null],["2026-12-05T11:12:47.410449+00:00","48.4",{},null],["2026-12-05T11:13:17.356762+00:00","48.7",{},null],["2026-12-05T11:13:47.378985+00:00","48.9",{},null],["2026-12-05T11:14:17.358233+00:00","49.1",{},null],["2026-12-05T11:14:47.398164+00:00","49.3",{},null],["2026-12-05T11:15:17.352848+00:00","49.5",{},null],["2026-12-05T11:15:47.386555+00:00","49.7",{},null],["2026-12-05T11:16:17.360568+00:00","49.9",{},null],["2026-12-05T11:16:47.398033+00:00","50.1",{},null],["2026-12-05T11:17:17.353730+00:00","50.4",{},null],["2026-12-05T11:17:47.385350+00:00","50.6",{},null],["2026-12-05T11:18:17.363696+00:00","50.8",{},null],["2026-12-05T11:18:47.418351+00:00","50.9",{},null],["2026-12-05T11:19:17.351744+00:00","51.1",{},null],["2026-12-05T11:19:47.390759+00:00","51.3",{},null],["2026-12-05T11:20:17.367889+00:00","51.5",{},null],["2026-12-05T11:20:47.414920+00:00","51.6",{},null],["2026-12-05T11:21:17.356483+00:00","51.7",{},null],["2026-12-05T11:21:47.381690+00:00","52.0",{},null],["2026-12-05T11:22:17.358330+00:00","52.1",{},null],["2026-12-05T11:22:47.421944+00:00","52.2",{},null],["2026-12-05T11:23:17.351865+00:00","52.4",{},null],["2026-12-05T11:23:47.397119+00:00","52.6",{},null],["2026-12-05T11:24:17.364203+00:00","52.7",{},null],["2026-12-05T11:25:17.354627+00:00","53.0",{},null],["2026-12-05T11:25:47.386348+00:00","53.2",{},null],["2026-12-05T11:26:17.374207+00:00","53.3",{},null],["2026-12-05T11:26:47.390862+00:00","53.5",{},null],["2026-12-05T11:27:17.393123+00:00","53.6",{},null],["2026-12-05T11:27:47.399624+00:00","53.7",{},null],["2026-12-05T11:28:17.355722+00:00","53.9",{},null],["2026-12-05T11:28:47.398627+00:00","54.0",{},null],["2026-12-05T11:29:21.464768+00:00","54.1",{},null],["2026-12-05T11:29:51.391139+00:00","54.3",{},null],["2026-12-05T11:30:21.357270+00:00","54.5",{},null],["2026-12-05T11:30:51.386986+00:00","54.4",{},null],["2026-12-05T11:31:21.356193+00:00","54.6",{},null],["2026-12-05T11:31:51.393288+00:00","54.7",{},null],["2026-12-05T11:32:21.351654+00:00","54.9",{},null],["2026-12-05T11:32:51.407194+00:00","55.2",{},null],["2026-12-05T11:33:21.351059+00:00","55.3",{},null],["2026-12-05T11:33:51.443142+00:00","55.4",{},null],["2026-12-05T11:34:21.353341+00:00","55.5",{},null],["2026-12-05T11:34:51.378800+00:00","55.7",{},null],["2026-12-05T11:35:21.354828+00:00","55.9",{},null],["2026-12-05T11:35:51.385070+00:00","56.0",{},null],["2026-12-05T11:36:21.356880+00:00","56.1",{},null],["2026-12-05T11:36:51.441879+00:00","56.3",{},null],["2026-12-05T11:37:51.377304+00:00","56.6",{},null],["2026-12-05T11:38:51.404083+00:00","56.3",{},null],["2026-12-05T11:39:21.350341+00:00","56.1",{},null],["2026-12-05T11:39:51.407190+00:00","55.9",{},null],["2026-12-05T11:40:21.359977+00:00","55.8",{},null],["2026-12-05T11:40:51.410274+00:00","55.6",{},null],["2026-12-05T11:41:21.367820+00:00","55.3",{},null],["2026-12-05T11:41:51.388531+00:00","54.8",{},null],["2026-12-05T11:42:21.355959+00:00","54.2",{},null],["2026-12-05T11:42:51.392713+00:00","53.6",{},null],["2026-12-05T11:43:21.371197+00:00","53.0",{},null],["2026-12-05T11:43:51.391186+00:00","52.5",{},null],["2026-12-05T11:44:21.358342+00:00","52.0",{},null],["2026-12-05T11:44:51.404742+00:00","51.5",{},null],["2026-12-05T11:45:21.352374+00:00","51.0",{},null],["2026-12-05T11:45:51.373904+00:00","50.6",{},null],["2026-12-05T11:46:21.377159+00:00","50.0",{},null],["2026-12-05T11:46:51.382793+00:00","49.6",{},null],["2026-12-05T11:47:21.431873+00:00","49.2",{},null],["2026-12-05T11:47:51.384850+00:00","48.9",{},null],["2026-12-06T22:24:37.398968+00:00","35.8",{},null],["2026-12-06T22:28:07.353240+00:00","35.9",{},null],["2026-12-06T22:29:07.363834+00:00","36.0",{},null],["2026-12-06T22:29:37.390973+00:00","35.9",{},null],["2026-12-06T22:30:07.403594+00:00","36.0",{},null],["2026-12-06T22:32:07.369970+00:00","36.1",{},null],["2026-12-06T22:34:37.424612+00:00","36.2",{},null],["2026-12-06T22:35:07.362018+00:00","36.3",{},null],["2026-12-06T22:35:37.398074+00:00","39.4",{},null],["2026-12-06T22:36:07.397411+00:00","43.1",{},null],["2026-12-06T22:36:37.416935+00:00","43.4",{},null],["2026-12-06T22:37:07.373850+00:00","43.2",{},null],["2026-12-06T22:37:37.395223+00:00","43.3",{},null],["2026-12-06T22:38:07.371528+00:00","43.4",{},null],["2026-12-06T22:38:37.433206+00:00","43.5",{},null],["2026-12-06T22:39:07.352641+00:00","43.8",{},null],["2026-12-06T22:39:37.392889+00:00","44.0",{},null],["2026-12-06T22:40:07.367943+00:00","44.2",{},null],["2026-12-06T22:40:37.400156+00:00","44.5",{},null],["2026-12-06T22:41:07.357758+00:00","44.7",{},null],["2026-12-06T22:41:37.393048+00:00","45.0",{},null],["2026-12-06T22:42:07.370209+00:00","45.3",{},null],["2026-12-06T22:42:37.384556+00:00","45.6",{},null],["2026-12-06T22:43:07.391250+00:00","45.9",{},null],["2026-12-06T22:43:37.379358+00:00","46.1",{},null],["2026-12-06T22:44:07.373725+00:00","46.3",{},null],["2026-12-06T22:44:37.406418+00:00","46.6",{},null],["2026-12-06T22:45:07.357875+00:00","46.9",{},null],["2026-12-06T22:45:37.402946+00:00","47.1",{},null],["2026-12-06T22:46:07.378685+00:00","47.4",{},null],["2026-12-06T22:46:37.388720+00:00","47.7",{},null],["2026-12-06T22:47:07.375978+00:00","47.9",{},null],["2026-12-06T22:47:37.386417+00:00","48.2",{},null],["2026-12-06T22:48:07.369480+00:00","48.4",{},null],["2026-12-06T22:48:37.399559+00:00","48.6",{},null],["2026-12-06T22:49:07.353073+00:00","48.8",{},null],["2026-12-06T22:49:37.390329+00:00","49.0",{},null],["2026-12-06T22:50:07.360735+00:00","49.2",{},null],["2026-12-06T22:50:37.404653+00:00","49.5",{},null],["2026-12-06T22:51:07.357442+00:00","49.7",{},null],["2026-12-06T22:51:37.395819+00:00","49.8",{},null],["2026-12-06T22:52:07.371737+00:00","50.1",{},null],["2026-12-06T22:52:37.392165+00:00","50.3",{},null],["2026-12-06T22:53:07.376731+00:00","50.4",{},null],["2026-12-06T22:53:37.389190+00:00","50.7",{},null],["2026-12-06T22:54:07.358042+00:00","50.9",{},null],["2026-12-06T22:54:37.399452+00:00","51.1",{},null],["2026-12-06T22:55:07.385841+00:00","51.3",{},null],["2026-12-06T22:55:37.397187+00:00","51.4",{},null],["2026-12-06T22:56:07.383445+00:00","51.6",{},null],["2026-12-06T22:56:37.399945+00:00","51.7",{},null],["2026-12-06T22:57:07.386628+00:00","52.0",{},null],["2026-12-06T22:58:07.386382+00:00","52.2",{},null],["2026-12-06T22:58:37.462510+00:00","52.4",{},null],["2026-12-06T22:59:37.395918+00:00","52.6",{},null],["2026-12-06T23:00:07.466197+00:00","52.9",{},null],["2026-12-06T23:00:37.411795+00:00","53.0",{},null],["2026-12-06T23:01:07.361742+00:00","53.2",{},null],["2026-12-06T23:01:37.392477+00:00","53.3",{},null],["2026-12-06T23:02:07.371101+00:00","53.5",{},null],["2026-12-06T23:02:37.414261+00:00","53.6",{},null],["2026-12-06T23:03:07.359173+00:00","53.7",{},null],["2026-12-06T23:03:37.387959+00:00","53.8",{},null],["2026-12-06T23:04:07.374447+00:00","53.9",{},null],["2026-12-06T23:04:37.395514+00:00","54.1",{},null],["2026-12-06T23:05:07.358001+00:00","54.2",{},null],["2026-12-06T23:05:37.405368+00:00","54.3",{},null],["2026-12-06T23:06:07.367562+00:00","54.5",{},null],["2026-12-06T23:06:37.390423+00:00","54.6",{},null],["2026-12-06T23:07:07.372657+00:00","54.7",{},null],["2026-12-06T23:07:37.374197+00:00","54.8",{},null],["2026-12-06T23:08:37.459573+00:00","55.0",{},null],["2026-12-06T23:09:07.373016+00:00","55.3",{},null],["2026-12-06T23:09:37.386555+00:00","55.6",{},null],["2026-12-06T23:10:37.413648+00:00","55.7",{},null],["2026-12-06T23:11:07.370430+00:00","55.9",{},null],["2026-12-06T23:11:37.395116+00:00","56.0",{},null],["2026-12-06T23:12:37.409403+00:00","56.2",{},null],["2026-12-06T23:13:07.367091+00:00","56.3",{},null],["2026-12-06T23:13:37.381705+00:00","56.6",{},null],["2026-12-06T23:14:07.354563+00:00","56.7",{},null],["2026-12-06T23:14:37.391534+00:00","56.4",{},null],["2026-12-06T23:15:07.383289+00:00","56.2",{},null],["2026-12-06T23:15:37.400336+00:00","56.0",{},null],["2026-12-06T23:16:07.367040+00:00","55.8",{},null],["2026-12-06T23:16:37.398022+00:00","55.6",{},null],["2026-12-06T23:17:07.362439+00:00","55.3",{},null],["2026-12-06T23:17:37.387232+00:00","54.7",{},null],["2026-12-06T23:18:07.364675+00:00","54.1",{},null],["2026-12-06T23:18:37.401796+00:00","53.5",{},null],["2026-12-06T23:19:07.402193+00:00","53.0",{},null],["2026-12-06T23:19:37.394713+00:00","52.5",{},null],["2026-12-06T23:20:07.372092+00:00","52.1",{},null],["2026-12-06T23:20:37.418891+00:00","51.7",{},null],["2026-12-06T23:21:07.354123+00:00","51.2",{},null],["2026-12-06T23:21:37.384147+00:00","50.9",{},null],["2026-12-06T23:22:07.376409+00:00","50.5",{},null],["2026-12-06T23:22:37.412583+00:00","50.1",{},null],["2026-12-06T23:23:07.360991+00:00","49.8",{},null],["2026-12-06T23:23:37.378651+00:00","49.6",{},null],["2026-12-07T10:35:56.389366+00:00","25.8",{},null],["2026-12-07T11:42:12.124349+00:00","31.4",{},null],["2026-12-07T11:42:42.506917+00:00","31.3",{},null],["2026-12-07T11:43:12.038784+00:00","31.2",{},null],["2026-12-07T11:43:45.692159+00:00","31.0",{},null],["2026-12-07T11:44:15.111151+00:00","30.9",{},null],["2026-12-07T11:44:45.025573+00:00","30.8",{},null],["2026-12-07T11:45:15.079118+00:00","30.5",{},null],["2026-12-07T11:45:45.018627+00:00","30.1",{},null],["2026-12-07T11:46:15.075000+00:00","24.5",{},null],["2026-12-07T11:46:45.035637+00:00","23.8",{},null],["2026-12-07T11:47:15.077437+00:00","22.6",{},null],["2026-12-07T11:47:45.025382+00:00","21.7",{},null],["2026-12-07T11:48:15.074232+00:00","21.5",{},null],["2026-12-07T11:48:45.026435+00:00","22.0",{},null],["2026-12-07T11:49:15.054827+00:00","22.3",{},null],["2026-12-07T11:49:45.028175+00:00","23.7",{},null],["2026-12-07T11:50:15.066306+00:00","23.9",{},null],["2026-12-07T11:50:45.016769+00:00","27.8",{},null],["2026-12-07T11:51:15.065222+00:00","30.1",{},null],["2026-12-07T11:51:45.024836+00:00","30.2",{},null],["2026-12-07T11:52:15.079889+00:00","32.0",{},null],["2026-12-07T11:52:45.033305+00:00","43.3",{},null],["2026-12-07T11:53:15.057723+00:00","45.6",{},null],["2026-12-07T11:53:45.031535+00:00","45.7",{},null],["2026-12-07T11:54:15.076338+00:00","45.0",{},null],["2026-12-07T11:54:45.017976+00:00","44.0",{},null],["2026-12-07T11:55:15.057948+00:00","42.7",{},null],["2026-12-07T11:55:45.026650+00:00","42.2",{},null],["2026-12-07T11:56:15.075762+00:00","41.7",{},null],["2026-12-07T11:56:45.044967+00:00","41.2",{},null],["2026-12-07T11:57:15.064554+00:00","40.8",{},null],["2026-12-07T11:57:45.024268+00:00","40.5",{},null],["2026-12-07T11:58:15.070849+00:00","40.1",{},null],["2026-12-07T11:58:45.026687+00:00","39.9",{},null],["2026-12-07T11:59:15.045208+00:00","39.6",{},null],["2026-12-07T11:59:45.024553+00:00","39.4",{},null],["2026-12-07T12:00:15.652930+00:00","39.2",{},null],["2026-12-07T12:00:45.030276+00:00","39.0",{},null],["2026-12-07T12:01:15.069319+00:00","38.8",{},null],["2026-12-07T12:01:45.042521+00:00","38.7",{},null],["2026-12-07T12:02:15.111083+00:00","38.5",{},null],["2026-12-07T12:02:45.027370+00:00","38.4",{},null],["2026-12-07T12:03:15.072935+00:00","38.2",{},null],["2026-12-07T12:03:45.026592+00:00","38.1",{},null],["2026-12-07T12:04:15.064564+00:00","38.0",{},null]],"sensor.dhw_temp":[["2026-12-05T05:26:10.399604+00:00","46.0",{},null],["2026-12-05T05:47:10.406981+00:00","45.9",{},null],["2026-12-05T05:47:40.453304+00:00","46.0",{},null],["2026-12-05T05:49:10.403673+00:00","45.9",{},null],["2026-12-05T05:49:40.451215+00:00","46.0",{},null],["2026-12-05T05:50:10.402530+00:00","45.9",{},null],["2026-12-05T05:50:40.494094+00:00","46.0",{},null],["2026-12-05T05:51:40.457296+00:00","45.9",{},null],["2026-12-05T05:53:10.403616+00:00","46.0",{},null],["2026-12-05T05:53:40.479820+00:00","45.9",{},null],["2026-12-05T05:54:40.441674+00:00","46.0",{},null],["2026-12-05T05:56:10.411008+00:00","45.9",{},null],["2026-12-05T05:57:10.402156+00:00","46.0",{},null],["2026-12-05T05:58:10.403270+00:00","45.9",{},null],["2026-12-05T06:11:10.403898+00:00","45.8",{},null],["2026-12-05T06:11:40.449353+00:00","45.9",{},null],["2026-12-05T06:12:10.409596+00:00","45.8",{},null],["2026-12-05T06:13:10.406537+00:00","45.7",{},null],["2026-12-05T06:14:10.402725+00:00","45.6",{},null],["2026-12-05T06:14:40.428771+00:00","45.5",{},null],["2026-12-05T06:15:10.403861+00:00","45.4",{},null],["2026-12-05T06:15:40.471180+00:00","45.3",{},null],["2026-12-05T06:16:10.432517+00:00","45.2",{},null],["2026-12-05T06:16:40.480084+00:00","45.1",{},null],["2026-12-05T06:17:40.482444+00:00","45.2",{},null],["2026-12-05T06:18:10.406171+00:00","45.3",{},null],["2026-12-05T06:18:40.439874+00:00","45.4",{},null],["2026-12-05T06:19:10.414382+00:00","45.5",{},null],["2026-12-05T06:19:40.465317+00:00","45.6",{},null],["2026-12-05T06:20:10.404748+00:00","45.7",{},null],["2026-12-05T06:20:40.439729+00:00","45.8",{},null],["2026-12-05T06:21:10.404524+00:00","46.0",{},null],["2026-12-05T06:21:47.261304+00:00","46.1",{},null],["2026-12-05T06:22:19.724671+00:00","46.3",{},null],["2026-12-05T06:22:49.435918+00:00","46.4",{},null],["2026-12-05T06:23:49.448087+00:00","46.6",{},null],["2026-12-05T06:24:19.406404+00:00","46.7",{},null],["2026-12-05T06:24:49.429704+00:00","46.9",{},null],["2026-12-05T06:25:19.435464+00:00","47.1",{},null],["2026-12-05T06:25:49.485811+00:00","47.3",{},null],["2026-12-05T06:26:19.404465+00:00","47.5",{},null],["2026-12-05T06:26:49.447321+00:00","47.6",{},null],["2026-12-05T06:27:19.407655+00:00","47.8",{},null],["2026-12-05T06:27:49.449891+00:00","47.9",{},null],["2026-12-05T06:28:19.402959+00:00","48.1",{},null],["2026-12-05T06:29:19.406507+00:00","48.3",{},null],["2026-12-05T06:29:49.453182+00:00","48.4",{},null],["2026-12-05T06:30:19.409228+00:00","48.5",{},null],["2026-12-05T06:30:49.432558+00:00","48.7",{},null],["2026-12-05T06:31:19.407215+00:00","48.8",{},null],["2026-12-05T06:31:49.456394+00:00","48.9",{},null],["2026-12-05T06:32:19.396431+00:00","49.0",{},null],["2026-12-05T06:32:49.422307+00:00","49.1",{},null],["2026-12-05T06:33:19.406101+00:00","49.2",{},null],["2026-12-05T06:33:49.453508+00:00","49.3",{},null],["2026-12-05T06:34:19.400669+00:00","49.5",{},null],["2026-12-05T06:34:49.432984+00:00","49.6",{},null],["2026-12-05T06:35:19.407534+00:00","49.8",{},null],["2026-12-05T06:36:19.400806+00:00","50.0",{},null],["2026-12-05T06:36:49.455039+00:00","50.2",{},null],["2026-12-05T06:37:19.404731+00:00","50.4",{},null],["2026-12-05T06:37:49.505528+00:00","50.5",{},null],["2026-12-05T06:38:19.417275+00:00","50.6",{},null],["2026-12-05T06:41:49.459569+00:00","50.7",{},null],["2026-12-05T06:42:49.439314+00:00","50.6",{},null],["2026-12-05T06:43:49.458191+00:00","50.7",{},null],["2026-12-05T06:44:19.643770+00:00","50.6",{},null],["2026-12-05T06:44:49.437870+00:00","50.7",{},null],["2026-12-05T06:45:19.405109+00:00","50.6",{},null],["2026-12-05T06:45:49.436380+00:00","50.7",{},null],["2026-12-05T08:34:19.404335+00:00","42.7",{},null],["2026-12-05T08:35:19.401262+00:00","42.8",{},null],["2026-12-05T08:36:19.403607+00:00","42.7",{},null],["2026-12-05T08:48:49.472995+00:00","42.6",{},null],["2026-12-05T08:50:19.410793+00:00","42.5",{},null],["2026-12-05T08:50:49.443705+00:00","42.6",{},null],["2026-12-05T08:51:19.399719+00:00","42.5",{},null],["2026-12-05T08:52:49.441046+00:00","42.4",{},null],["2026-12-05T08:58:19.413633+00:00","42.3",{},null],["2026-12-05T09:03:49.449209+00:00","42.2",{},null],["2026-12-05T09:05:19.402476+00:00","42.1",{},null],["2026-12-05T09:05:49.463270+00:00","42.0",{},null],["2026-12-05T09:06:19.408974+00:00","41.9",{},null],["2026-12-05T09:06:49.454928+00:00","41.7",{},null],["2026-12-05T09:07:19.417439+00:00","41.6",{},null],["2026-12-05T09:07:49.452977+00:00","41.5",{},null],["2026-12-05T09:08:19.409367+00:00","41.4",{},null],["2026-12-05T09:09:19.402670+00:00","41.3",{},null],["2026-12-05T09:13:29.666840+00:00","41.7",{},null],["2026-12-05T09:14:00.082171+00:00","42.1",{},null],["2026-12-05T09:14:36.433661+00:00","42.2",{},null],["2026-12-05T09:15:06.616964+00:00","42.4",{},null],["2026-12-05T09:15:36.667676+00:00","42.6",{},null],["2026-12-05T09:16:06.615113+00:00","42.7",{},null],["2026-12-05T09:16:36.653178+00:00","42.8",{},null],["2026-12-05T09:17:06.612780+00:00","43.0",{},null],["2026-12-05T09:17:36.694136+00:00","43.2",{},null],["2026-12-05T09:18:06.623911+00:00","43.3",{},null],["2026-12-05T09:18:36.656780+00:00","43.5",{},null],["2026-12-05T09:19:06.617188+00:00","43.6",{},null],["2026-12-05T09:19:36.677926+00:00","43.8",{},null],["2026-12-05T09:20:06.621001+00:00","44.0",{},null],["2026-12-05T09:20:36.659727+00:00","44.1",{},null],["2026-12-05T09:21:06.619281+00:00","44.2",{},null],["2026-12-05T09:21:36.823835+00:00","44.4",{},null],["2026-12-05T09:22:36.661670+00:00","44.5",{},null],["2026-12-05T09:24:06.645035+00:00","44.6",{},null],["2026-12-05T09:24:36.745814+00:00","44.5",{},null],["2026-12-05T09:25:06.613271+00:00","44.6",{},null],["2026-12-05T09:28:40.085632+00:00","44.6",{},null],["2026-12-05T09:30:12.386513+00:00","44.7",{},null],["2026-12-05T09:32:12.357950+00:00","44.6",{},null],["2026-12-05T09:32:42.392075+00:00","44.7",{},null],["2026-12-05T09:33:12.355700+00:00","44.6",{},null],["2026-12-05T09:34:12.359755+00:00","44.7",{},null],["2026-12-05T09:34:42.408109+00:00","44.6",{},null],["2026-12-05T09:35:12.349940+00:00","44.7",{},null],["2026-12-05T09:37:42.381213+00:00","44.6",{},null],["2026-12-05T09:38:12.351067+00:00","44.7",{},null],["2026-12-05T09:38:42.422204+00:00","44.6",{},null],["2026-12-05T09:40:42.435513+00:00","44.7",{},null],["2026-12-05T09:41:12.355870+00:00","44.6",{},null],["2026-12-05T09:46:14.364945+00:00","44.7",{},null],["2026-12-05T09:46:44.388004+00:00","44.6",{},null],["2026-12-05T09:47:14.351068+00:00","44.7",{},null],["2026-12-05T09:47:44.387080+00:00","44.6",{},null],["2026-12-05T10:46:17.357313+00:00","44.6",{},null],["2026-12-05T10:51:47.394726+00:00","44.5",{},null],["2026-12-05T10:52:17.357004+00:00","44.6",{},null],["2026-12-05T10:54:17.354823+00:00","44.5",{},null],["2026-12-05T10:54:47.420489+00:00","44.6",{},null],["2026-12-05T10:55:17.365468+00:00","44.5",{},null],["2026-12-05T10:55:47.397947+00:00","44.6",{},null],["2026-12-05T10:56:17.357070+00:00","44.5",{},null],["2026-12-05T10:56:47.476614+00:00","44.6",{},null],["2026-12-05T10:57:17.356094+00:00","44.5",{},null],["2026-12-05T10:57:47.497090+00:00","44.6",{},null],["2026-12-05T10:58:47.547012+00:00","44.5",{},null],["2026-12-05T11:00:17.354919+00:00","44.6",{},null],["2026-12-05T11:01:47.392929+00:00","44.5",{},null],["2026-12-05T11:02:17.372152+00:00","44.6",{},null],["2026-12-05T11:02:47.416852+00:00","44.5",{},null],["2026-12-05T11:03:17.363686+00:00","44.6",{},null],["2026-12-05T11:03:47.422147+00:00","44.5",{},null],["2026-12-05T11:04:17.377011+00:00","44.6",{},null],["2026-12-05T11:06:17.354920+00:00","44.5",{},null],["2026-12-05T11:07:17.358700+00:00","44.6",{},null],["2026-12-05T11:08:17.377780+00:00","44.5",{},null],["2026-12-05T11:08:47.429571+00:00","44.6",{},null],["2026-12-05T11:09:47.387130+00:00","44.5",{},null],["2026-12-05T11:10:17.362638+00:00","44.6",{},null],["2026-12-05T11:12:47.414249+00:00","44.5",{},null],["2026-12-05T11:14:17.361262+00:00","44.6",{},null],["2026-12-05T11:14:47.402807+00:00","44.5",{},null],["2026-12-05T11:15:47.389788+00:00","44.6",{},null],["2026-12-05T11:16:17.364619+00:00","44.5",{},null],["2026-12-05T11:17:47.387717+00:00","44.6",{},null],["2026-12-05T11:18:47.423019+00:00","44.7",{},null],["2026-12-05T11:19:17.354898+00:00","44.8",{},null],["2026-12-05T11:20:17.372818+00:00","44.9",{},null],["2026-12-05T11:20:47.417580+00:00","45.0",{},null],["2026-12-05T11:21:17.359097+00:00","45.2",{},null],["2026-12-05T11:21:47.385575+00:00","45.3",{},null],["2026-12-05T11:22:17.362138+00:00","45.4",{},null],["2026-12-05T11:22:47.423856+00:00","45.5",{},null],["2026-12-05T11:23:17.354396+00:00","45.7",{},null],["2026-12-05T11:23:47.402036+00:00","45.8",{},null],["2026-12-05T11:24:17.366389+00:00","45.9",{},null],["2026-12-05T11:24:47.395670+00:00","46.1",{},null],["2026-12-05T11:25:17.357154+00:00","46.2",{},null],["2026-12-05T11:25:47.390824+00:00","46.4",{},null],["2026-12-05T11:26:17.377989+00:00","46.5",{},null],["2026-12-05T11:26:47.393176+00:00","46.7",{},null],["2026-12-05T11:27:17.395655+00:00","46.9",{},null],["2026-12-05T11:27:47.405585+00:00","47.1",{},null],["2026-12-05T11:28:17.358950+00:00","47.3",{},null],["2026-12-05T11:28:47.402134+00:00","47.5",{},null],["2026-12-05T11:29:21.467098+00:00","47.6",{},null],["2026-12-05T11:29:51.397492+00:00","47.7",{},null],["2026-12-05T11:30:21.360975+00:00","47.8",{},null],["2026-12-05T11:30:51.389317+00:00","47.9",{},null],["2026-12-05T11:31:21.358978+00:00","48.1",{},null],["2026-12-05T11:32:21.357087+00:00","48.2",{},null],["2026-12-05T11:32:51.409874+00:00","48.4",{},null],["2026-12-05T11:33:21.353378+00:00","48.5",{},null],["2026-12-05T11:33:51.469623+00:00","48.7",{},null],["2026-12-05T11:34:21.356182+00:00","48.8",{},null],["2026-12-05T11:34:51.380854+00:00","49.1",{},null],["2026-12-05T11:35:21.359684+00:00","49.2",{},null],["2026-12-05T11:35:51.387898+00:00","49.3",{},null],["2026-12-05T11:36:21.359374+00:00","49.5",{},null],["2026-12-05T11:36:51.444587+00:00","49.6",{},null],["2026-12-05T11:37:21.363495+00:00","49.8",{},null],["2026-12-05T11:37:51.382608+00:00","49.9",{},null],["2026-12-05T11:38:21.353804+00:00","50.1",{},null],["2026-12-05T11:38:51.406967+00:00","50.2",{},null],["2026-12-05T11:39:21.355811+00:00","50.3",{},null],["2026-12-05T11:39:51.410272+00:00","50.4",{},null],["2026-12-05T11:40:21.362733+00:00","50.5",{},null],["2026-12-05T11:41:51.393972+00:00","50.4",{},null],["2026-12-05T11:42:21.360333+00:00","50.5",{},null],["2026-12-05T11:44:51.408736+00:00","50.6",{},null],["2026-12-05T11:45:51.377351+00:00","50.5",{},null],["2026-12-06T22:22:07.378541+00:00","45.2",{},null],["2026-12-06T22:37:37.403929+00:00","45.1",{},null],["2026-12-06T22:38:37.441234+00:00","45.2",{},null],["2026-12-06T22:39:07.363471+00:00","45.1",{},null],["2026-12-06T22:39:37.401511+00:00","45.2",{},null],["2026-12-06T22:40:07.374580+00:00","45.1",{},null],["2026-12-06T22:40:37.409416+00:00","45.2",{},null],["2026-12-06T22:41:07.366214+00:00","45.1",{},null],["2026-12-06T22:43:07.397974+00:00","45.2",{},null],["2026-12-06T22:43:37.389318+00:00","45.1",{},null],["2026-12-06T22:49:07.369041+00:00","45.0",{},null],["2026-12-06T22:50:07.369156+00:00","44.9",{},null],["2026-12-06T22:50:37.413888+00:00","44.8",{},null],["2026-12-06T22:51:07.365292+00:00","44.7",{},null],["2026-12-06T22:51:37.404090+00:00","44.6",{},null],["2026-12-06T22:53:37.399050+00:00","44.7",{},null],["2026-12-06T22:54:37.407695+00:00","44.8",{},null],["2026-12-06T22:55:07.396644+00:00","44.9",{},null],["2026-12-06T22:55:37.405754+00:00","45.0",{},null],["2026-12-06T22:56:07.391581+00:00","45.1",{},null],["2026-12-06T22:56:37.409071+00:00","45.3",{},null],["2026-12-06T22:57:37.400821+00:00","45.5",{},null],["2026-12-06T22:58:07.394003+00:00","45.6",{},null],["2026-12-06T22:58:37.468968+00:00","45.7",{},null],["2026-12-06T22:59:07.365331+00:00","45.8",{},null],["2026-12-06T22:59:37.406667+00:00","45.9",{},null],["2026-12-06T23:00:07.476487+00:00","46.1",{},null],["2026-12-06T23:00:37.420815+00:00","46.3",{},null],["2026-12-06T23:01:07.372933+00:00","46.4",{},null],["2026-12-06T23:01:37.401379+00:00","46.6",{},null],["2026-12-06T23:02:07.377825+00:00","46.8",{},null],["2026-12-06T23:02:37.423059+00:00","47.0",{},null],["2026-12-06T23:03:07.369819+00:00","47.1",{},null],["2026-12-06T23:03:37.394751+00:00","47.2",{},null],["2026-12-06T23:04:07.384969+00:00","47.4",{},null],["2026-12-06T23:04:37.404476+00:00","47.5",{},null],["2026-12-06T23:05:07.366749+00:00","47.7",{},null],["2026-12-06T23:05:37.413727+00:00","47.8",{},null],["2026-12-06T23:06:07.375984+00:00","48.0",{},null],["2026-12-06T23:06:37.399616+00:00","48.1",{},null],["2026-12-06T23:07:07.380950+00:00","48.2",{},null],["2026-12-06T23:08:07.416586+00:00","48.4",{},null],["2026-12-06T23:08:37.466829+00:00","48.6",{},null],["2026-12-06T23:09:07.383530+00:00","48.8",{},null],["2026-12-06T23:09:37.394756+00:00","48.9",{},null],["2026-12-06T23:10:07.389158+00:00","49.1",{},null],["2026-12-06T23:10:37.422901+00:00","49.2",{},null],["2026-12-06T23:11:07.380122+00:00","49.3",{},null],["2026-12-06T23:11:37.402023+00:00","49.4",{},null],["2026-12-06T23:12:07.383711+00:00","49.5",{},null],["2026-12-06T23:12:37.417423+00:00","49.6",{},null],["2026-12-06T23:13:07.376293+00:00","49.8",{},null],["2026-12-06T23:13:37.391471+00:00","49.9",{},null],["2026-12-06T23:14:07.362157+00:00","50.1",{},null],["2026-12-06T23:14:37.400865+00:00","50.2",{},null],["2026-12-06T23:15:07.389858+00:00","50.3",{},null],["2026-12-06T23:15:37.409863+00:00","50.4",{},null],["2026-12-06T23:16:07.375256+00:00","50.5",{},null],["2026-12-06T23:17:37.396487+00:00","50.6",{},null],["2026-12-07T11:18:56.416120+00:00","49.0",{},null],["2026-12-07T11:42:12.145844+00:00","49.0",{},null],["2026-12-07T11:44:15.113313+00:00","48.9",{},null],["2026-12-07T11:44:45.027144+00:00","49.0",{},null],["2026-12-07T11:45:15.083336+00:00","48.9",{},null],["2026-12-07T11:45:45.021047+00:00","49.0",{},null],["2026-12-07T11:47:15.084249+00:00","48.9",{},null],["2026-12-07T11:48:45.029070+00:00","49.0",{},null],["2026-12-07T11:50:15.068624+00:00","48.9",{},null],["2026-12-07T11:51:15.070619+00:00","49.0",{},null],["2026-12-07T11:51:45.027007+00:00","48.9",{},null],["2026-12-07T11:55:15.062509+00:00","49.0",{},null],["2026-12-07T11:55:45.030509+00:00","48.9",{},null]],"sensor.heat_pump_power":[["2026-12-05T05:42:01.860220+00:00","45.85",{},null],["2026-12-05T05:42:16.853210+00:00","45.6",{},null],["2026-12-05T05:42:31.854974+00:00","46.05",{},null],["2026-12-05T05:42:46.868209+00:00","45.83",{},null],["2026-12-05T05:43:01.890087+00:00","45.51",{},null],["2026-12-05T05:43:11.841650+00:00","43.11",{},null],["2026-12-05T05:43:26.847497+00:00","43.73",{},null],["2026-12-05T05:43:41.863336+00:00","43.26",{},null],["2026-12-05T05:44:01.526443+00:00","43.82",{},null],["2026-12-05T05:44:15.797676+00:00","44.29",{},null],["2026-12-05T05:44:30.813461+00:00","43.76",{},null],["2026-12-05T05:44:45.827190+00:00","43.43",{},null],["2026-12-05T05:45:02.814932+00:00","43.28",{},null],["2026-12-05T05:45:15.841582+00:00","42.82",{},null],["2026-12-05T05:45:30.856148+00:00","43.68",{},null],["2026-12-05T05:45:45.870884+00:00","43.74",{},null],["2026-12-05T05:46:01.552535+00:00","44.24",{},null],["2026-12-05T05:46:15.902402+00:00","43.36",{},null],["2026-12-05T05:46:30.914185+00:00","43.93",{},null],["2026-12-05T05:46:50.766862+00:00","46.73",{},null],["2026-12-05T05:47:02.771987+00:00","52.19",{},null],["2026-12-05T05:47:10.759052+00:00","54.41",{},null],["2026-12-05T05:47:28.747959+00:00","57.45",{},null],["2026-12-05T05:47:54.739638+00:00","159.17",{},null],["2026-12-05T05:48:09.741549+00:00","653.25",{},null],["2026-12-05T05:48:24.725879+00:00","1022.92",{},null],["2026-12-05T05:48:31.726406+00:00","1272.68",{},null],["2026-12-05T05:48:46.742002+00:00","1272.05",{},null],["2026-12-05T05:49:04.720103+00:00","1206.72",{},null],["2026-12-05T05:49:19.734862+00:00","1204.05",{},null],["2026-12-05T05:49:34.747538+00:00","1195.44",{},null],["2026-12-05T05:49:49.761241+00:00","1197.52",{},null],["2026-12-05T05:50:04.784757+00:00","1198.11",{},null],["2026-12-05T05:50:19.791817+00:00","1196.31",{},null],["2026-12-05T05:50:34.811607+00:00","1199.23",{},null],["2026-12-05T05:50:49.828065+00:00","1194.84",{},null],["2026-12-05T05:50:58.698174+00:00","1265.75",{},null],["2026-12-05T05:51:13.715081+00:00","1267.32",{},null],["2026-12-05T05:51:28.715321+00:00","1268.83",{},null],["2026-12-05T05:51:52.693553+00:00","1457.54",{},null],["2026-12-05T05:52:08.711053+00:00","1842.18",{},null],["2026-12-05T05:52:21.693912+00:00","2096.94",{},null],["2026-12-05T05:52:31.693121+00:00","2538.29",{},null],["2026-12-05T05:52:46.708818+00:00","2438.36",{},null],["2026-12-05T05:53:01.715158+00:00","2545.14",{},null],["2026-12-05T05:53:17.686057+00:00","2644.63",{},null],["2026-12-05T05:53:39.682302+00:00","3004.24",{},null],["2026-12-05T05:53:51.684213+00:00","2921.76",{},null],["2026-12-05T05:54:09.677112+00:00","2710.41",{},null],["2026-12-05T05:54:20.683893+00:00","2630.48",{},null],["2026-12-05T05:54:27.680601+00:00","2555.82",{},null],["2026-12-05T05:54:48.688184+00:00","2496.19",{},null],["2026-12-05T05:55:03.700046+00:00","2444.01",{},null],["2026-12-05T05:55:18.691937+00:00","2456.83",{},null],["2026-12-05T05:55:33.697464+00:00","2472.88",{},null],["2026-12-05T05:55:48.699153+00:00","2492.57",{},null],["2026-12-05T05:56:03.711333+00:00","2497.14",{},null],["2026-12-05T05:56:18.702698+00:00","2499.14",{},null],["2026-12-05T05:56:33.704850+00:00","2507.12",{},null],["2026-12-05T05:56:48.706605+00:00","2505.19",{},null],["2026-12-05T05:57:03.717056+00:00","2506.2",{},null],["2026-12-05T05:57:18.712724+00:00","2524.15",{},null],["2026-12-05T05:57:33.716387+00:00","2558.71",{},null],["2026-12-05T05:57:48.719813+00:00","2521.17",{},null],["2026-12-05T05:58:03.731375+00:00","2500.18",{},null],["2026-12-05T05:58:18.725921+00:00","2499.6",{},null],["2026-12-05T05:58:33.720829+00:00","2512.99",{},null],["2026-12-05T05:58:48.732115+00:00","2552.57",{},null],["2026-12-05T05:59:03.753511+00:00","2564.02",{},null],["2026-12-05T05:59:18.760083+00:00","2564.45",{},null],["2026-12-05T05:59:33.781250+00:00","2561.05",{},null],["2026-12-05T05:59:48.783645+00:00","2584.14",{},null],["2026-12-05T06:00:03.809164+00:00","2558.94",{},null],["2026-12-05T06:00:18.819891+00:00","2574.41",{},null],["2026-12-05T06:00:33.840681+00:00","2605.79",{},null],["2026-12-05T06:00:48.853744+00:00","2600.25",{},null],["2026-12-05T06:01:03.881822+00:00","2583.85",{},null],["2026-12-05T06:01:18.899342+00:00","2585.78",{},null],["2026-12-05T06:01:33.908962+00:00","2624.16",{},null],["2026-12-05T06:01:46.717345+00:00","2694.26",{},null],["2026-12-05T06:02:01.724610+00:00","2691.6",{},null],["2026-12-05T06:02:16.735500+00:00","2698.3",{},null],["2026-12-05T06:02:31.747497+00:00","2718.64",{},null],["2026-12-05T06:02:46.763415+00:00","2711.52",{},null],["2026-12-05T06:03:01.783602+00:00","2720.37",{},null],["2026-12-05T06:03:16.791480+00:00","2692.81",{},null],["2026-12-05T06:03:31.790565+00:00","2707.19",{},null],["2026-12-05T06:03:46.795978+00:00","2713.94",{},null],["2026-12-05T06:04:01.808348+00:00","2717.65",{},null],["2026-12-05T06:04:16.808543+00:00","2704.11",{},null],["2026-12-05T06:04:31.826098+00:00","2733.12",{},null],["2026-12-05T06:04:46.836960+00:00","2788.98",{},null],["2026-12-05T06:05:06.716939+00:00","2831.55",{},null],["2026-12-05T06:05:16.717191+00:00","2844.88",{},null],["2026-12-05T06:05:31.711610+00:00","2853.78",{},null],["2026-12-05T06:05:44.724044+00:00","2851.05",{},null],["2026-12-05T06:06:02.726470+00:00","2824.33",{},null],["2026-12-05T06:06:17.747344+00:00","2819.62",{},null],["2026-12-05T06:06:35.747738+00:00","2852.23",{},null],["2026-12-05T06:06:54.752709+00:00","2845.68",{},null],["2026-12-05T06:06:59.755556+00:00","2798.98",{},null],["2026-12-05T06:07:14.770198+00:00","2853.58",{},null],["2026-12-05T06:07:29.770015+00:00","2865.39",{},null],["2026-12-05T06:07:54.755892+00:00","2910.4",{},null],["2026-12-05T06:07:59.754341+00:00","2918.48",{},null],["2026-12-05T06:08:22.753660+00:00","2946.57",{},null],["2026-12-05T06:08:37.755804+00:00","2926.86",{},null],["2026-12-05T06:08:45.766192+00:00","2931.07",{},null],["2026-12-05T06:09:01.524497+00:00","2936.87",{},null],["2026-12-05T06:09:22.753439+00:00","2923.22",{},null],["2026-12-05T06:09:37.759570+00:00","2902.39",{},null],["2026-12-05T06:09:54.755077+00:00","2935.79",{},null],["2026-12-05T06:10:06.759509+00:00","2956.04",{},null],["2026-12-05T06:10:24.751981+00:00","2971.81",{},null],["2026-12-05T06:10:26.755173+00:00","2993.88",{},null],["2026-12-05T06:10:41.766012+00:00","3005.19",{},null],["2026-12-05T06:11:04.754857+00:00","2984.75",{},null],["2026-12-05T06:11:16.747063+00:00","2990.76",{},null],["2026-12-05T06:11:27.739504+00:00","3035.13",{},null],["2026-12-05T06:11:42.761381+00:00","3040.59",{},null],["2026-12-05T06:12:09.731563+00:00","3031.15",{},null],["2026-12-05T06:12:18.735674+00:00","3031.7",{},null],["2026-12-05T06:12:37.738511+00:00","3097.58",{},null],["2026-12-05T06:12:47.739997+00:00","3105.75",{},null],["2026-12-05T06:13:04.737586+00:00","3130.43",{},null],["2026-12-05T06:13:19.761785+00:00","3093.75",{},null],["2026-12-05T06:13:34.756166+00:00","3101.09",{},null],["2026-12-05T06:13:42.741347+00:00","3098.01",{},null],["2026-12-05T06:13:57.758344+00:00","3141.75",{},null],["2026-12-05T06:14:12.780611+00:00","3125.75",{},null],["2026-12-05T06:14:27.776415+00:00","3105.66",{},null],["2026-12-05T06:14:42.792452+00:00","3107.47",{},null],["2026-12-05T06:15:02.726924+00:00","3173.34",{},null],["2026-12-05T06:15:15.960025+00:00","3197.08",{},null],["2026-12-05T06:15:30.964133+00:00","3238.86",{},null],["2026-12-05T06:15:45.968586+00:00","3255.89",{},null],["2026-12-05T06:16:01.516468+00:00","3231.79",{},null],["2026-12-05T06:16:15.967349+00:00","3232.17",{},null],["2026-12-05T06:16:30.965590+00:00","3174.7",{},null],["2026-12-05T06:16:45.972641+00:00","3229.4",{},null],["2026-12-05T06:17:01.465563+00:00","3171.65",{},null],["2026-12-05T06:17:16.006662+00:00","3170.15",{},null],["2026-12-05T06:17:31.013387+00:00","3177.03",{},null],["2026-12-05T06:17:46.016014+00:00","3223.49",{},null],["2026-12-05T06:18:01.468481+00:00","3241.33",{},null],["2026-12-05T06:18:16.638502+00:00","3308.67",{},null],["2026-12-05T06:18:31.648946+00:00","3328.36",{},null],["2026-12-05T06:18:46.665627+00:00","3309.35",{},null],["2026-12-05T06:19:01.678136+00:00","3255.58",{},null],["2026-12-05T06:19:16.672061+00:00","3320.28",{},null],["2026-12-05T06:19:31.673973+00:00","3302.75",{},null],["2026-12-05T06:19:46.680521+00:00","3269.62",{},null],["2026-12-05T06:20:01.679165+00:00","3291.45",{},null],["2026-12-05T06:20:16.681896+00:00","3336.38",{},null],["2026-12-05T06:20:31.679758+00:00","3378.45",{},null],["2026-12-05T06:20:46.687968+00:00","3391.68",{},null],["2026-12-05T06:21:01.708396+00:00","3384.91",{},null],["2026-12-05T06:21:16.716533+00:00","3362.69",{},null],["2026-12-05T06:21:32.340556+00:00","3418.23",{},null],["2026-12-05T06:21:46.788356+00:00","3366.44",{},null],["2026-12-05T06:22:01.741307+00:00","3371.35",{},null],["2026-12-05T06:22:19.460059+00:00","3343.74",{},null],["2026-12-05T06:22:31.751209+00:00","3383.57",{},null],["2026-12-05T06:22:46.759844+00:00","3441.57",{},null],["2026-12-05T06:22:57.648832+00:00","3474.95",{},null],["2026-12-05T06:23:12.727333+00:00","3478.75",{},null],["2026-12-05T06:23:27.649932+00:00","3489.27",{},null],["2026-12-05T06:23:49.659940+00:00","3509.03",{},null],["2026-12-05T06:24:04.680107+00:00","3500.25",{},null],["2026-12-05T06:24:19.670798+00:00","3491.91",{},null],["2026-12-05T06:24:34.674212+00:00","3536.89",{},null],["2026-12-05T06:24:49.679053+00:00","3556.48",{},null],["2026-12-05T06:25:00.281927+00:00","3544.22",{},null],["2026-12-05T06:25:15.220704+00:00","3605.66",{},null],["2026-12-05T06:25:30.205040+00:00","3611.75",{},null],["2026-12-05T06:25:45.212380+00:00","3599.64",{},null],["2026-12-05T06:26:00.275383+00:00","3576.74",{},null],["2026-12-05T06:26:15.239146+00:00","3563.26",{},null],["2026-12-05T06:26:30.232685+00:00","3564.84",{},null],["2026-12-05T06:26:45.238304+00:00","3532.22",{},null],["2026-12-05T06:27:00.260527+00:00","3527.11",{},null],["2026-12-05T06:27:15.260580+00:00","3554.15",{},null],["2026-12-05T06:27:37.692065+00:00","3654.18",{},null],["2026-12-05T06:27:52.707824+00:00","3665.43",{},null],["2026-12-05T06:28:07.715905+00:00","3650.93",{},null],["2026-12-05T06:28:22.708453+00:00","3644.74",{},null],["2026-12-05T06:28:37.714451+00:00","3659.13",{},null],["2026-12-05T06:28:49.699507+00:00","3623.65",{},null],["2026-12-05T06:29:04.713306+00:00","3590.67",{},null],["2026-12-05T06:29:10.689799+00:00","3601.22",{},null],["2026-12-05T06:29:25.706115+00:00","3624.94",{},null],["2026-12-05T06:29:40.709184+00:00","3695.05",{},null],["2026-12-05T06:30:02.758672+00:00","3719.34",{},null],["2026-12-05T06:30:17.710966+00:00","3750.01",{},null],["2026-12-05T06:30:32.726388+00:00","3735.1",{},null],["2026-12-05T06:30:47.744173+00:00","3760.9",{},null],["2026-12-05T06:31:02.768220+00:00","3647.98",{},null],["2026-12-05T06:31:17.761904+00:00","3702.68",{},null],["2026-12-05T06:31:32.784348+00:00","3696.85",{},null],["2026-12-05T06:31:47.815544+00:00","3757.36",{},null],["2026-12-05T06:32:02.817901+00:00","3790.67",{},null],["2026-12-05T06:32:17.821332+00:00","3807.78",{},null],["2026-12-05T06:32:32.830334+00:00","3806.72",{},null],["2026-12-05T06:32:47.843787+00:00","3778.29",{},null],["2026-12-05T06:33:02.854220+00:00","3811.45",{},null],["2026-12-05T06:33:17.848561+00:00","3753.3",{},null],["2026-12-05T06:33:32.848533+00:00","3756.92",{},null],["2026-12-05T06:33:47.862966+00:00","3772.13",{},null],["2026-12-05T06:34:02.874979+00:00","3817.85",{},null],["2026-12-05T06:34:17.874743+00:00","3817.27",{},null],["2026-12-05T06:34:32.886663+00:00","3808.83",{},null],["2026-12-05T06:34:47.903506+00:00","3806.69",{},null],["2026-12-05T06:35:04.608646+00:00","3852.46",{},null],["2026-12-05T06:35:19.604091+00:00","3789.13",{},null],["2026-12-05T06:35:34.607217+00:00","3761.35",{},null],["2026-12-05T06:35:49.606025+00:00","3778.07",{},null],["2026-12-05T06:36:04.621791+00:00","3785.0",{},null],["2026-12-05T06:36:24.946095+00:00","79.74",{},null],["2026-12-05T06:36:35.622418+00:00","48.68",{},null],["2026-12-05T06:36:53.628954+00:00","46.29",{},null],["2026-12-05T06:37:08.656774+00:00","46.51",{},null],["2026-12-05T06:37:14.629632+00:00","45.4",{},null],["2026-12-05T06:37:29.638155+00:00","45.09",{},null],["2026-12-05T06:37:47.648228+00:00","42.19",{},null],["2026-12-05T06:38:02.662774+00:00","42.84",{},null],["2026-12-05T06:38:13.647970+00:00","45.43",{},null],["2026-12-05T06:38:39.642034+00:00","43.09",{},null],["2026-12-05T06:38:54.658883+00:00","43.0",{},null],["2026-12-05T06:39:09.674662+00:00","43.34",{},null],["2026-12-05T06:39:13.650007+00:00","45.57",{},null],["2026-12-05T06:39:35.656639+00:00","42.7",{},null],["2026-12-05T06:39:47.661289+00:00","42.86",{},null],["2026-12-05T06:40:02.661589+00:00","42.69",{},null],["2026-12-05T06:40:13.647523+00:00","45.15",{},null],["2026-12-05T06:40:38.650824+00:00","43.35",{},null],["2026-12-05T06:40:53.656367+00:00","43.26",{},null],["2026-12-05T06:41:08.670370+00:00","42.37",{},null],["2026-12-05T06:41:22.658650+00:00","43.34",{},null],["2026-12-05T06:41:37.658537+00:00","43.53",{},null],["2026-12-05T06:41:51.674689+00:00","43.85",{},null],["2026-12-05T06:42:06.671335+00:00","44.31",{},null],["2026-12-05T06:42:12.681672+00:00","46.05",{},null],["2026-12-05T06:42:25.694589+00:00","43.7",{},null],["2026-12-05T06:42:44.682108+00:00","45.45",{},null],["2026-12-05T06:42:55.692822+00:00","43.08",{},null],["2026-12-05T06:43:13.686424+00:00","45.57",{},null],["2026-12-05T06:43:26.690458+00:00","43.59",{},null],["2026-12-05T06:43:42.695791+00:00","45.43",{},null],["2026-12-05T06:43:58.696028+00:00","43.8",{},null],["2026-12-05T06:44:13.713919+00:00","44.09",{},null],["2026-12-05T06:44:28.723974+00:00","44.05",{},null],["2026-12-05T06:44:43.723697+00:00","43.62",{},null],["2026-12-05T06:45:02.679072+00:00","44.09",{},null],["2026-12-05T06:45:15.900599+00:00","44.79",{},null],["2026-12-05T06:45:30.905036+00:00","45.2",{},null],["2026-12-05T06:45:45.906202+00:00","43.85",{},null],["2026-12-05T06:46:01.493426+00:00","43.94",{},null],["2026-12-05T08:34:46.127528+00:00","44.08",{},null],["2026-12-05T08:35:01.453228+00:00","44.52",{},null],["2026-12-05T08:35:15.690188+00:00","44.36",{},null],["2026-12-05T08:35:30.620754+00:00","44.41",{},null],["2026-12-05T08:35:45.610852+00:00","44.76",{},null],["2026-12-05T08:36:01.404823+00:00","45.21",{},null],["2026-12-05T08:36:16.040507+00:00","44.22",{},null],["2026-12-05T08:36:25.963086+00:00","46.06",{},null],["2026-12-05T08:36:38.959306+00:00","51.37",{},null],["2026-12-05T08:36:53.976767+00:00","52.36",{},null],["2026-12-05T08:37:08.995823+00:00","52.58",{},null],["2026-12-05T08:37:24.006566+00:00","52.33",{},null],["2026-12-05T08:37:39.023141+00:00","53.09",{},null],["2026-12-05T08:37:54.040900+00:00","52.45",{},null],["2026-12-05T08:38:09.063759+00:00","52.87",{},null],["2026-12-05T08:38:24.077721+00:00","52.6",{},null],["2026-12-05T08:38:39.087655+00:00","52.83",{},null],["2026-12-05T08:38:54.098789+00:00","52.04",{},null],["2026-12-05T08:39:09.105328+00:00","53.03",{},null],["2026-12-05T08:39:24.119762+00:00","52.4",{},null],["2026-12-05T08:39:39.140847+00:00","52.77",{},null],["2026-12-05T08:39:54.146533+00:00","52.45",{},null],["2026-12-05T08:40:09.165227+00:00","52.38",{},null],["2026-12-05T08:40:26.904956+00:00","45.15",{},null],["2026-12-05T08:40:41.915763+00:00","43.56",{},null],["2026-12-05T08:40:56.912639+00:00","45.13",{},null],["2026-12-05T08:41:11.923540+00:00","44.41",{},null],["2026-12-05T08:41:26.927573+00:00","43.76",{},null],["2026-12-05T08:41:41.940566+00:00","43.6",{},null],["2026-12-05T08:41:56.953670+00:00","44.49",{},null],["2026-12-05T08:42:11.970132+00:00","43.69",{},null],["2026-12-05T08:42:26.987166+00:00","44.91",{},null],["2026-12-05T08:42:41.993534+00:00","44.39",{},null],["2026-12-05T08:42:57.002431+00:00","44.79",{},null],["2026-12-05T08:43:12.027186+00:00","44.33",{},null],["2026-12-05T08:43:27.031965+00:00","44.46",{},null],["2026-12-05T08:43:42.053248+00:00","44.51",{},null],["2026-12-05T08:43:57.064627+00:00","44.35",{},null],["2026-12-05T08:44:12.074879+00:00","44.95",{},null],["2026-12-05T08:44:27.078863+00:00","44.39",{},null],["2026-12-05T08:44:48.785807+00:00","57.98",{},null],["2026-12-05T08:45:01.178000+00:00","32.22",{},null],["2026-12-05T08:45:13.926320+00:00","36.89",{},null],["2026-12-05T08:45:22.804148+00:00","38.43",{},null],["2026-12-05T08:45:48.791706+00:00","49.83",{},null],["2026-12-05T08:46:02.797610+00:00","286.26",{},null],["2026-12-05T08:46:13.802532+00:00","984.95",{},null],["2026-12-05T08:46:33.806978+00:00","1478.58",{},null],["2026-12-05T08:46:48.809508+00:00","1494.92",{},null],["2026-12-05T08:47:03.821116+00:00","1475.15",{},null],["2026-12-05T08:47:18.830080+00:00","1444.16",{},null],["2026-12-05T08:47:33.821716+00:00","1432.84",{},null],["2026-12-05T08:47:42.832578+00:00","1424.9",{},null],["2026-12-05T08:47:57.847804+00:00","1409.21",{},null],["2026-12-05T08:48:05.843512+00:00","1400.85",{},null],["2026-12-05T08:48:20.849341+00:00","1394.83",{},null],["2026-12-05T08:48:35.851841+00:00","1392.89",{},null],["2026-12-05T08:49:01.343748+00:00","1718.78",{},null],["2026-12-05T08:49:18.840179+00:00","2031.19",{},null],["2026-12-05T08:49:25.843983+00:00","2142.81",{},null],["2026-12-05T08:49:47.838856+00:00","2294.12",{},null],["2026-12-05T08:49:54.835979+00:00","2366.11",{},null],["2026-12-05T08:50:18.839874+00:00","2594.67",{},null],["2026-12-05T08:50:30.854129+00:00","2679.39",{},null],["2026-12-05T08:50:47.845589+00:00","2673.08",{},null],["2026-12-05T08:51:03.851959+00:00","2625.18",{},null],["2026-12-05T08:51:07.852148+00:00","2620.37",{},null],["2026-12-05T08:51:22.912457+00:00","2552.63",{},null],["2026-12-05T08:51:44.856435+00:00","2642.2",{},null],["2026-12-05T08:51:56.859888+00:00","2583.83",{},null],["2026-12-05T08:52:11.869389+00:00","2510.79",{},null],["2026-12-05T08:52:26.877508+00:00","2543.48",{},null],["2026-12-05T08:52:47.862463+00:00","2633.03",{},null],["2026-12-05T08:53:01.406183+00:00","2678.74",{},null],["2026-12-05T08:53:16.112388+00:00","2725.97",{},null],["2026-12-05T08:53:31.123257+00:00","2723.36",{},null],["2026-12-05T08:53:45.859541+00:00","2671.98",{},null],["2026-12-05T08:54:02.872116+00:00","2752.85",{},null],["2026-12-05T08:54:18.854371+00:00","2656.66",{},null],["2026-12-05T08:54:27.851941+00:00","2647.75",{},null],["2026-12-05T08:54:42.867891+00:00","2581.58",{},null],["2026-12-05T08:55:01.490835+00:00","2611.54",{},null],["2026-12-05T08:55:16.215020+00:00","2623.68",{},null],["2026-12-05T08:55:32.831144+00:00","2660.29",{},null],["2026-12-05T08:55:46.824985+00:00","2710.0",{},null],["2026-12-05T08:56:02.852190+00:00","2715.47",{},null],["2026-12-05T08:56:17.823773+00:00","2724.39",{},null],["2026-12-05T08:56:32.833156+00:00","2721.99",{},null],["2026-12-05T08:56:47.833422+00:00","2735.54",{},null],["2026-12-05T08:56:56.844810+00:00","2761.75",{},null],["2026-12-05T08:57:17.836693+00:00","2727.06",{},null],["2026-12-05T08:57:32.844889+00:00","2720.56",{},null],["2026-12-05T08:57:45.835077+00:00","2754.32",{},null],["2026-12-05T08:57:59.836629+00:00","2765.71",{},null],["2026-12-05T08:58:14.855799+00:00","2820.1",{},null],["2026-12-05T08:58:22.853354+00:00","2834.99",{},null],["2026-12-05T08:58:47.846757+00:00","2827.08",{},null],["2026-12-05T08:58:57.838164+00:00","2837.55",{},null],["2026-12-05T08:59:16.843730+00:00","2841.17",{},null],["2026-12-05T08:59:30.853098+00:00","2920.75",{},null],["2026-12-05T08:59:45.869482+00:00","2838.54",{},null],["2026-12-05T09:00:03.915312+00:00","2810.75",{},null],["2026-12-05T09:00:11.854764+00:00","2830.97",{},null],["2026-12-05T09:00:26.863931+00:00","2849.38",{},null],["2026-12-05T09:00:41.880219+00:00","2882.18",{},null],["2026-12-05T09:00:56.898816+00:00","2908.75",{},null],["2026-12-05T09:01:11.907173+00:00","2942.62",{},null],["2026-12-05T09:01:26.914329+00:00","2925.58",{},null],["2026-12-05T09:01:41.923723+00:00","2919.77",{},null],["2026-12-05T09:01:56.940947+00:00","2903.16",{},null],["2026-12-05T09:02:11.946037+00:00","2909.86",{},null],["2026-12-05T09:02:26.953788+00:00","2917.95",{},null],["2026-12-05T09:02:41.953026+00:00","2895.07",{},null],["2026-12-05T09:02:56.957925+00:00","2926.34",{},null],["2026-12-05T09:03:11.962878+00:00","2943.73",{},null],["2026-12-05T09:03:26.973723+00:00","3023.18",{},null],["2026-12-05T09:03:41.970918+00:00","3043.43",{},null],["2026-12-05T09:03:56.969773+00:00","3040.17",{},null],["2026-12-05T09:04:11.983758+00:00","3024.81",{},null],["2026-12-05T09:04:26.970903+00:00","3024.17",{},null],["2026-12-05T09:04:41.971702+00:00","2991.74",{},null],["2026-12-05T09:05:00.835223+00:00","2977.01",{},null],["2026-12-05T09:05:15.354388+00:00","3005.96",{},null],["2026-12-05T09:05:30.356679+00:00","2969.25",{},null],["2026-12-05T09:05:45.391659+00:00","3000.7",{},null],["2026-12-05T09:06:00.494799+00:00","3045.18",{},null],["2026-12-05T09:06:15.389984+00:00","3071.35",{},null],["2026-12-05T09:06:30.388795+00:00","3107.24",{},null],["2026-12-05T09:06:45.408727+00:00","3133.62",{},null],["2026-12-05T09:07:00.523569+00:00","3144.01",{},null],["2026-12-05T09:07:15.433367+00:00","3106.54",{},null],["2026-12-05T09:07:30.441745+00:00","3119.13",{},null],["2026-12-05T09:07:45.454652+00:00","3068.39",{},null],["2026-12-05T09:08:00.485559+00:00","3083.1",{},null],["2026-12-05T09:08:15.473112+00:00","3132.79",{},null],["2026-12-05T09:08:30.465924+00:00","3158.82",{},null],["2026-12-05T09:08:45.975592+00:00","3161.41",{},null],["2026-12-05T09:09:01.313862+00:00","3201.76",{},null],["2026-12-05T09:09:10.968828+00:00","3257.53",{},null],["2026-12-05T09:09:25.975670+00:00","3241.48",{},null],["2026-12-05T09:09:40.990225+00:00","3228.51",{},null],["2026-12-05T09:09:56.006644+00:00","3284.27",{},null],["2026-12-05T09:10:11.093663+00:00","3210.12",{},null],["2026-12-05T09:13:37.070921+00:00","3210.12",{},null],["2026-12-05T09:14:17.319793+00:00","3468.85",{},null],["2026-12-05T09:14:24.330586+00:00","3454.79",{},null],["2026-12-05T09:14:39.232709+00:00","3443.22",{},null],["2026-12-05T09:15:01.168357+00:00","3425.49",{},null],["2026-12-05T09:15:15.494051+00:00","3396.13",{},null],["2026-12-05T09:15:30.778111+00:00","3392.76",{},null],["2026-12-05T09:15:45.628133+00:00","3462.17",{},null],["2026-12-05T09:16:01.310158+00:00","3471.43",{},null],["2026-12-05T09:16:15.895881+00:00","3510.17",{},null],["2026-12-05T09:16:30.904326+00:00","3528.94",{},null],["2026-12-05T09:16:45.900115+00:00","3494.83",{},null],["2026-12-05T09:17:01.246967+00:00","3544.66",{},null],["2026-12-05T09:17:15.935321+00:00","3486.29",{},null],["2026-12-05T09:17:30.928778+00:00","3427.18",{},null],["2026-12-05T09:17:45.929408+00:00","3443.13",{},null],["2026-12-05T09:18:01.292621+00:00","3522.73",{},null],["2026-12-05T09:18:17.914053+00:00","3582.27",{},null],["2026-12-05T09:18:32.922646+00:00","3578.85",{},null],["2026-12-05T09:18:47.984936+00:00","3587.26",{},null],["2026-12-05T09:19:02.966509+00:00","3595.96",{},null],["2026-12-05T09:19:17.966103+00:00","3616.64",{},null],["2026-12-05T09:19:33.924832+00:00","3596.33",{},null],["2026-12-05T09:19:45.923727+00:00","3163.65",{},null],["2026-12-05T09:20:01.391717+00:00","1992.73",{},null],["2026-12-05T09:20:15.944641+00:00","1460.25",{},null],["2026-12-05T09:20:33.934248+00:00","986.72",{},null],["2026-12-05T09:20:47.941356+00:00","673.7",{},null],["2026-12-05T09:20:55.946441+00:00","510.03",{},null],["2026-12-05T09:21:16.944839+00:00","493.89",{},null],["2026-12-05T09:21:31.955898+00:00","492.34",{},null],["2026-12-05T09:21:46.961549+00:00","491.9",{},null],["2026-12-05T09:22:03.947329+00:00","570.45",{},null],["2026-12-05T09:22:11.950322+00:00","535.73",{},null],["2026-12-05T09:22:30.943038+00:00","537.22",{},null],["2026-12-05T09:22:46.943285+00:00","602.22",{},null],["2026-12-05T09:23:02.949303+00:00","599.71",{},null],["2026-12-05T09:23:17.961872+00:00","573.46",{},null],["2026-12-05T09:23:25.941522+00:00","568.35",{},null],["2026-12-05T09:23:40.955014+00:00","577.32",{},null],["2026-12-05T09:23:55.960433+00:00","570.66",{},null],["2026-12-05T09:24:10.967691+00:00","563.71",{},null],["2026-12-05T09:24:25.965285+00:00","562.13",{},null],["2026-12-05T09:24:40.967001+00:00","545.39",{},null],["2026-12-05T09:25:01.342531+00:00","558.9",{},null],["2026-12-05T09:25:15.591664+00:00","550.53",{},null],["2026-12-05T09:25:30.588637+00:00","557.44",{},null],["2026-12-05T09:25:45.728191+00:00","549.74",{},null],["2026-12-05T09:26:01.359884+00:00","552.59",{},null],["2026-12-05T09:29:18.979055+00:00","552.59",{},null],["2026-12-05T09:29:57.367635+00:00","520.2",{},null],["2026-12-05T09:30:08.553827+00:00","516.57",{},null],["2026-12-05T09:30:17.071039+00:00","514.42",{},null],["2026-12-05T09:30:31.986060+00:00","516.8",{},null],["2026-12-05T09:30:46.989278+00:00","518.86",{},null],["2026-12-05T09:31:02.053519+00:00","521.33",{},null],["2026-12-05T09:31:17.023213+00:00","526.5",{},null],["2026-12-05T09:31:41.980615+00:00","674.44",{},null],["2026-12-05T09:31:55.992884+00:00","1008.97",{},null],["2026-12-05T09:32:09.998760+00:00","1388.76",{},null],["2026-12-05T09:32:16.988584+00:00","1590.36",{},null],["2026-12-05T09:32:39.993341+00:00","627.6",{},null],["2026-12-05T09:32:51.512484+00:00","848.13",{},null],["2026-12-05T09:33:01.226805+00:00","808.83",{},null],["2026-12-05T09:33:24.023635+00:00","1016.77",{},null],["2026-12-05T09:33:34.025127+00:00","1067.63",{},null],["2026-12-05T09:33:49.030581+00:00","1103.07",{},null],["2026-12-05T09:34:04.044852+00:00","1120.03",{},null],["2026-12-05T09:34:27.055356+00:00","1005.26",{},null],["2026-12-05T09:34:41.066427+00:00","26.25",{},null],["2026-12-05T09:34:53.070510+00:00","30.53",{},null],["2026-12-05T09:35:03.072195+00:00","25.75",{},null],["2026-12-05T09:35:18.094188+00:00","26.36",{},null],["2026-12-05T09:35:33.088041+00:00","26.02",{},null],["2026-12-05T09:35:48.111992+00:00","25.65",{},null],["2026-12-05T09:36:03.118018+00:00","25.39",{},null],["2026-12-05T09:36:18.115977+00:00","26.11",{},null],["2026-12-05T09:36:33.126144+00:00","25.97",{},null],["2026-12-05T09:36:52.141462+00:00","30.29",{},null],["2026-12-05T09:37:09.099656+00:00","26.76",{},null],["2026-12-05T09:37:17.096920+00:00","24.97",{},null],["2026-12-05T09:37:32.106574+00:00","24.26",{},null],["2026-12-05T09:37:47.109160+00:00","24.22",{},null],["2026-12-05T09:38:02.120534+00:00","24.2",{},null],["2026-12-05T09:38:17.141186+00:00","24.2",{},null],["2026-12-05T09:38:32.131443+00:00","24.75",{},null],["2026-12-05T09:38:47.141308+00:00","24.64",{},null],["2026-12-05T09:39:02.162371+00:00","24.01",{},null],["2026-12-05T09:39:17.154777+00:00","24.14",{},null],["2026-12-05T09:39:40.108320+00:00","33.49",{},null],["2026-12-05T09:39:51.105174+00:00","34.27",{},null],["2026-12-05T09:40:10.097774+00:00","37.34",{},null],["2026-12-05T09:40:25.108763+00:00","38.36",{},null],["2026-12-05T09:40:42.102599+00:00","99.4",{},null],["2026-12-05T09:40:56.088918+00:00","194.2",{},null],["2026-12-05T09:41:12.084013+00:00","1049.88",{},null],["2026-12-05T09:41:25.074022+00:00","1412.44",{},null],["2026-12-05T09:41:40.085527+00:00","1359.43",{},null],["2026-12-05T09:41:54.077420+00:00","1259.67",{},null],["2026-12-05T09:42:09.091292+00:00","1242.13",{},null],["2026-12-05T09:42:25.074908+00:00","1232.59",{},null],["2026-12-05T09:42:40.089660+00:00","1231.15",{},null],["2026-12-05T09:42:54.075706+00:00","1222.63",{},null],["2026-12-05T09:43:06.084887+00:00","1228.13",{},null],["2026-12-05T09:43:21.092443+00:00","1230.79",{},null],["2026-12-05T09:43:36.104702+00:00","1230.53",{},null],["2026-12-05T09:43:57.072945+00:00","1046.16",{},null],["2026-12-05T09:44:12.062224+00:00","679.3",{},null],["2026-12-05T09:44:20.066541+00:00","522.81",{},null],["2026-12-05T09:44:35.073171+00:00","521.47",{},null],["2026-12-05T09:44:50.092330+00:00","535.56",{},null],["2026-12-05T09:45:02.411249+00:00","538.65",{},null],["2026-12-05T09:45:26.062345+00:00","548.95",{},null],["2026-12-05T09:45:36.060673+00:00","546.13",{},null],["2026-12-05T09:45:51.065994+00:00","549.35",{},null],["2026-12-05T09:46:06.069728+00:00","549.2",{},null],["2026-12-05T09:46:21.084540+00:00","537.82",{},null],["2026-12-05T09:46:36.087330+00:00","534.78",{},null],["2026-12-05T09:46:54.094716+00:00","536.48",{},null],["2026-12-05T09:47:09.103981+00:00","532.46",{},null],["2026-12-05T09:47:24.112125+00:00","537.49",{},null],["2026-12-05T09:47:39.114273+00:00","535.34",{},null],["2026-12-05T09:47:54.117173+00:00","528.8",{},null],["2026-12-05T09:48:11.096328+00:00","520.47",{},null],["2026-12-05T09:48:26.115835+00:00","516.94",{},null],["2026-12-05T09:48:41.129508+00:00","516.06",{},null],["2026-12-05T09:48:56.139958+00:00","510.17",{},null],["2026-12-05T09:49:11.145507+00:00","509.29",{},null],["2026-12-05T09:49:26.139015+00:00","507.08",{},null],["2026-12-05T09:49:41.150575+00:00","513.91",{},null],["2026-12-05T09:49:56.165723+00:00","518.64",{},null],["2026-12-05T09:50:11.179262+00:00","520.82",{},null],["2026-12-05T09:50:26.175837+00:00","522.22",{},null],["2026-12-05T09:50:41.182911+00:00","522.29",{},null],["2026-12-05T09:50:56.199978+00:00","522.1",{},null],["2026-12-05T10:51:06.108328+00:00","723.09",{},null],["2026-12-05T10:51:24.955626+00:00","721.32",{},null],["2026-12-05T10:51:39.961509+00:00","721.23",{},null],["2026-12-05T10:51:54.978786+00:00","718.72",{},null],["2026-12-05T10:52:09.987451+00:00","720.17",{},null],["2026-12-05T10:52:19.915009+00:00","705.19",{},null],["2026-12-05T10:52:34.924803+00:00","699.3",{},null],["2026-12-05T10:52:49.936647+00:00","698.41",{},null],["2026-12-05T10:53:04.956043+00:00","696.98",{},null],["2026-12-05T10:53:25.909962+00:00","703.97",{},null],["2026-12-05T10:53:40.898994+00:00","706.52",{},null],["2026-12-05T10:53:55.913820+00:00","703.85",{},null],["2026-12-05T10:54:10.924670+00:00","705.43",{},null],["2026-12-05T10:54:25.931473+00:00","704.62",{},null],["2026-12-05T10:54:40.942972+00:00","704.1",{},null],["2026-12-05T10:55:01.747439+00:00","676.87",{},null],["2026-12-05T10:55:16.746746+00:00","674.92",{},null],["2026-12-05T10:55:31.744775+00:00","676.64",{},null],["2026-12-05T10:55:46.746855+00:00","677.16",{},null],["2026-12-05T10:56:01.796509+00:00","677.45",{},null],["2026-12-05T10:56:16.808215+00:00","677.66",{},null],["2026-12-05T10:56:31.814081+00:00","677.31",{},null],["2026-12-05T10:56:46.821895+00:00","677.12",{},null],["2026-12-05T10:57:01.842030+00:00","676.29",{},null],["2026-12-05T10:57:11.765623+00:00","656.73",{},null],["2026-12-05T10:57:26.777833+00:00","655.62",{},null],["2026-12-05T10:57:41.773348+00:00","656.35",{},null],["2026-12-05T10:57:56.787369+00:00","657.34",{},null],["2026-12-05T10:58:11.811412+00:00","656.72",{},null],["2026-12-05T10:58:26.813717+00:00","655.73",{},null],["2026-12-05T10:58:44.748051+00:00","661.8",{},null],["2026-12-05T10:59:00.689667+00:00","660.67",{},null],["2026-12-05T10:59:14.781209+00:00","660.45",{},null],["2026-12-05T10:59:29.827792+00:00","662.56",{},null],["2026-12-05T10:59:44.842235+00:00","662.34",{},null],["2026-12-05T11:00:02.302085+00:00","662.31",{},null],["2026-12-05T11:00:05.730769+00:00","636.84",{},null],["2026-12-05T11:00:20.735324+00:00","632.44",{},null],["2026-12-05T11:00:35.736792+00:00","635.65",{},null],["2026-12-05T11:01:01.942784+00:00","642.23",{},null],["2026-12-05T11:01:15.778482+00:00","820.26",{},null],["2026-12-05T11:01:31.785685+00:00","1259.59",{},null],["2026-12-05T11:01:44.801657+00:00","1675.63",{},null],["2026-12-05T11:01:58.807527+00:00","2056.45",{},null],["2026-12-05T11:02:15.828012+00:00","2503.54",{},null],["2026-12-05T11:02:28.845222+00:00","2808.65",{},null],["2026-12-05T11:02:41.852794+00:00","2993.03",{},null],["2026-12-05T11:02:55.870695+00:00","3159.15",{},null],["2026-12-05T11:03:10.862710+00:00","3163.54",{},null],["2026-12-05T11:03:25.888774+00:00","3102.17",{},null],["2026-12-05T11:03:40.890643+00:00","3052.8",{},null],["2026-12-05T11:03:55.919974+00:00","2951.13",{},null],["2026-12-05T11:04:14.889202+00:00","2837.45",{},null],["2026-12-05T11:04:19.900166+00:00","2785.75",{},null],["2026-12-05T11:04:34.914143+00:00","2702.06",{},null],["2026-12-05T11:04:56.909320+00:00","2629.73",{},null],["2026-12-05T11:05:02.722734+00:00","2598.62",{},null],["2026-12-05T11:05:23.913109+00:00","2505.27",{},null],["2026-12-05T11:05:38.932401+00:00","2474.43",{},null],["2026-12-05T11:05:53.954106+00:00","2460.02",{},null],["2026-12-05T11:06:08.965342+00:00","2461.63",{},null],["2026-12-05T11:06:23.970545+00:00","2456.11",{},null],["2026-12-05T11:06:38.966745+00:00","2467.25",{},null],["2026-12-05T11:06:48.934613+00:00","2458.44",{},null],["2026-12-05T11:07:03.961186+00:00","2455.05",{},null],["2026-12-05T11:07:18.965459+00:00","2503.82",{},null],["2026-12-05T11:07:40.927940+00:00","2525.43",{},null],["2026-12-05T11:07:55.930151+00:00","2548.7",{},null],["2026-12-05T11:08:10.926101+00:00","2553.87",{},null],["2026-12-05T11:08:25.927346+00:00","2545.58",{},null],["2026-12-05T11:08:40.928023+00:00","2564.53",{},null],["2026-12-05T11:08:55.968593+00:00","2559.02",{},null],["2026-12-05T11:09:10.963440+00:00","2574.48",{},null],["2026-12-05T11:09:25.973043+00:00","2575.63",{},null],["2026-12-05T11:09:34.935895+00:00","2569.7",{},null],["2026-12-05T11:09:49.936174+00:00","2576.87",{},null],["2026-12-05T11:10:04.945900+00:00","2608.37",{},null],["2026-12-05T11:10:27.938409+00:00","2624.88",{},null],["2026-12-05T11:10:42.951287+00:00","2617.4",{},null],["2026-12-05T11:10:57.969935+00:00","2638.61",{},null],["2026-12-05T11:11:13.000290+00:00","2634.27",{},null],["2026-12-05T11:11:27.999721+00:00","2649.39",{},null],["2026-12-05T11:11:36.942633+00:00","2650.63",{},null],["2026-12-05T11:11:51.966386+00:00","2635.19",{},null],["2026-12-05T11:12:06.969611+00:00","2653.22",{},null],["2026-12-05T11:12:21.973609+00:00","2653.48",{},null],["2026-12-05T11:12:37.935388+00:00","2690.07",{},null],["2026-12-05T11:12:52.949587+00:00","2662.81",{},null],["2026-12-05T11:13:07.963036+00:00","2698.52",{},null],["2026-12-05T11:13:22.973952+00:00","2708.07",{},null],["2026-12-05T11:13:37.998623+00:00","2712.37",{},null],["2026-12-05T11:13:51.926079+00:00","2706.92",{},null],["2026-12-05T11:14:06.943092+00:00","2717.74",{},null],["2026-12-05T11:14:21.943055+00:00","2711.07",{},null],["2026-12-05T11:14:36.952845+00:00","2721.97",{},null],["2026-12-05T11:14:51.951975+00:00","2744.0",{},null],["2026-12-05T11:15:16.891356+00:00","2777.36",{},null],["2026-12-05T11:15:31.904920+00:00","2754.77",{},null],["2026-12-05T11:15:46.923222+00:00","2753.53",{},null],["2026-12-05T11:16:01.947458+00:00","2767.54",{},null],["2026-12-05T11:16:16.972918+00:00","2788.44",{},null],["2026-12-05T11:16:31.966205+00:00","2783.78",{},null],["2026-12-05T11:16:46.978136+00:00","2810.08",{},null],["2026-12-05T11:16:55.888403+00:00","2793.62",{},null],["2026-12-05T11:17:10.907376+00:00","2809.76",{},null],["2026-12-05T11:17:23.881402+00:00","2808.05",{},null],["2026-12-05T11:17:38.896754+00:00","2848.27",{},null],["2026-12-05T11:17:53.907919+00:00","2842.13",{},null],["2026-12-05T11:18:08.933638+00:00","2861.12",{},null],["2026-12-05T11:18:23.938392+00:00","2852.62",{},null],["2026-12-05T11:18:38.945566+00:00","2826.59",{},null],["2026-12-05T11:18:53.936881+00:00","2842.4",{},null],["2026-12-05T11:19:08.958466+00:00","2869.28",{},null],["2026-12-05T11:19:30.824056+00:00","2860.61",{},null],["2026-12-05T11:19:45.834801+00:00","2858.09",{},null],["2026-12-05T11:20:01.229702+00:00","2869.49",{},null],["2026-12-05T11:20:15.871483+00:00","2881.59",{},null],["2026-12-05T11:20:30.873017+00:00","2892.68",{},null],["2026-12-05T11:20:45.887615+00:00","2916.05",{},null],["2026-12-05T11:20:52.785443+00:00","2899.57",{},null],["2026-12-05T11:21:07.802072+00:00","2916.77",{},null],["2026-12-05T11:21:22.802981+00:00","2899.97",{},null],["2026-12-05T11:21:37.804633+00:00","2897.75",{},null],["2026-12-05T11:21:52.808050+00:00","2916.48",{},null],["2026-12-05T11:22:07.813799+00:00","2904.76",{},null],["2026-12-05T11:22:22.818578+00:00","2917.19",{},null],["2026-12-05T11:22:37.818562+00:00","2925.81",{},null],["2026-12-05T11:22:52.821164+00:00","2937.18",{},null],["2026-12-05T11:23:07.849593+00:00","2951.31",{},null],["2026-12-05T11:23:22.841825+00:00","2952.63",{},null],["2026-12-05T11:23:37.840773+00:00","2948.65",{},null],["2026-12-05T11:23:52.843261+00:00","2938.27",{},null],["2026-12-05T11:24:07.852138+00:00","2952.03",{},null],["2026-12-05T11:24:22.849570+00:00","2966.61",{},null],["2026-12-05T11:24:37.846020+00:00","2946.17",{},null],["2026-12-05T11:25:02.310881+00:00","2982.88",{},null],["2026-12-05T11:25:17.309021+00:00","2992.07",{},null],["2026-12-05T11:25:32.307622+00:00","3016.68",{},null],["2026-12-05T11:25:47.301759+00:00","3010.93",{},null],["2026-12-05T11:26:02.304717+00:00","2998.03",{},null],["2026-12-05T11:26:17.322864+00:00","3009.75",{},null],["2026-12-05T11:26:32.323725+00:00","3007.9",{},null],["2026-12-05T11:26:47.323114+00:00","3010.34",{},null],["2026-12-05T11:27:02.318803+00:00","3010.53",{},null],["2026-12-05T11:27:17.318746+00:00","3024.75",{},null],["2026-12-05T11:27:26.763315+00:00","3035.92",{},null],["2026-12-05T11:27:41.760901+00:00","3050.43",{},null],["2026-12-05T11:27:53.770442+00:00","3063.62",{},null],["2026-12-05T11:28:08.791279+00:00","3040.94",{},null],["2026-12-05T11:28:23.796200+00:00","3053.75",{},null],["2026-12-05T11:28:38.811011+00:00","3047.58",{},null],["2026-12-05T11:28:53.838105+00:00","3055.22",{},null],["2026-12-05T11:29:09.549531+00:00","3072.04",{},null],["2026-12-05T11:29:23.846613+00:00","3070.64",{},null],["2026-12-05T11:29:38.852452+00:00","3079.04",{},null],["2026-12-05T11:29:53.857100+00:00","3101.58",{},null],["2026-12-05T11:30:08.871944+00:00","3105.49",{},null],["2026-12-05T11:30:23.857503+00:00","3107.62",{},null],["2026-12-05T11:30:38.858479+00:00","3116.28",{},null],["2026-12-05T11:30:53.866710+00:00","3108.68",{},null],["2026-12-05T11:31:08.879253+00:00","3114.68",{},null],["2026-12-05T11:31:23.889111+00:00","3128.99",{},null],["2026-12-05T11:31:38.888773+00:00","3155.29",{},null],["2026-12-05T11:31:53.889137+00:00","3175.93",{},null],["2026-12-05T11:32:08.933547+00:00","3175.71",{},null],["2026-12-05T11:32:23.888651+00:00","3162.75",{},null],["2026-12-05T11:32:38.897793+00:00","3187.89",{},null],["2026-12-05T11:32:53.892178+00:00","3167.67",{},null],["2026-12-05T11:33:08.909524+00:00","3188.61",{},null],["2026-12-05T11:33:23.925472+00:00","3188.07",{},null],["2026-12-05T11:33:38.914054+00:00","3196.26",{},null],["2026-12-05T11:33:59.794338+00:00","3211.84",{},null],["2026-12-05T11:34:14.795810+00:00","3211.55",{},null],["2026-12-05T11:34:29.790237+00:00","3222.87",{},null],["2026-12-05T11:34:44.789323+00:00","3213.25",{},null],["2026-12-05T11:34:59.797763+00:00","3229.93",{},null],["2026-12-05T11:35:11.808417+00:00","3233.58",{},null],["2026-12-05T11:35:25.808689+00:00","3215.8",{},null],["2026-12-05T11:35:40.808958+00:00","3259.65",{},null],["2026-12-05T11:35:55.811570+00:00","3227.39",{},null],["2026-12-05T11:36:10.813762+00:00","3234.95",{},null],["2026-12-05T11:36:25.826868+00:00","3244.62",{},null],["2026-12-05T11:36:40.843278+00:00","3254.05",{},null],["2026-12-05T11:36:55.863765+00:00","3268.6",{},null],["2026-12-05T11:37:10.886056+00:00","3286.72",{},null],["2026-12-05T11:37:25.896770+00:00","3287.61",{},null],["2026-12-05T11:37:40.911314+00:00","3273.62",{},null],["2026-12-05T11:37:55.905337+00:00","3275.81",{},null],["2026-12-05T11:38:15.797008+00:00","62.97",{},null],["2026-12-05T11:38:26.794012+00:00","52.42",{},null],["2026-12-05T11:38:41.796086+00:00","54.63",{},null],["2026-12-05T11:38:55.784090+00:00","50.12",{},null],["2026-12-05T11:39:08.776032+00:00","52.55",{},null],["2026-12-05T11:39:23.782151+00:00","51.32",{},null],["2026-12-05T11:39:38.805827+00:00","51.91",{},null],["2026-12-05T11:39:58.756582+00:00","42.34",{},null],["2026-12-05T11:40:03.760764+00:00","44.6",{},null],["2026-12-05T11:40:31.748171+00:00","42.66",{},null],["2026-12-05T11:40:34.745083+00:00","44.35",{},null],["2026-12-05T11:40:49.753883+00:00","44.77",{},null],["2026-12-05T11:41:04.775673+00:00","44.8",{},null],["2026-12-05T11:41:19.788142+00:00","43.57",{},null],["2026-12-05T11:41:34.811524+00:00","45.01",{},null],["2026-12-05T11:41:49.806808+00:00","42.95",{},null],["2026-12-05T11:42:04.817229+00:00","42.88",{},null],["2026-12-05T11:42:19.823351+00:00","43.76",{},null],["2026-12-05T11:42:41.740742+00:00","43.95",{},null],["2026-12-05T11:42:56.737799+00:00","45.23",{},null],["2026-12-05T11:43:11.754719+00:00","44.8",{},null],["2026-12-05T11:43:27.749813+00:00","45.83",{},null],["2026-12-05T11:43:42.758348+00:00","44.41",{},null],["2026-12-05T11:43:57.752968+00:00","44.08",{},null],["2026-12-05T11:44:12.763795+00:00","45.26",{},null],["2026-12-05T11:44:27.745358+00:00","49.26",{},null],["2026-12-05T11:44:32.745584+00:00","52.37",{},null],["2026-12-05T11:45:01.014537+00:00","49.88",{},null],["2026-12-05T11:45:15.214682+00:00","49.05",{},null],["2026-12-05T11:45:30.224191+00:00","49.9",{},null],["2026-12-05T11:45:45.764309+00:00","47.87",{},null],["2026-12-05T11:45:48.764555+00:00","46.57",{},null],["2026-12-05T11:46:12.777580+00:00","45.6",{},null],["2026-12-05T11:46:27.793534+00:00","44.82",{},null],["2026-12-05T11:46:42.784142+00:00","44.54",{},null],["2026-12-05T11:46:57.800586+00:00","45.56",{},null],["2026-12-05T11:47:16.786227+00:00","43.52",{},null],["2026-12-05T11:47:31.796123+00:00","44.04",{},null],["2026-12-05T11:47:33.786752+00:00","46.58",{},null],["2026-12-05T11:47:48.807893+00:00","46.04",{},null],["2026-12-05T11:48:03.808315+00:00","47.32",{},null],["2026-12-06T22:24:54.943927+00:00","1550.64",{},null],["2026-12-06T22:25:09.950477+00:00","1550.65",{},null],["2026-12-06T22:25:24.943553+00:00","1544.38",{},null],["2026-12-06T22:25:39.959943+00:00","1574.02",{},null],["2026-12-06T22:25:54.971255+00:00","1571.09",{},null],["2026-12-06T22:26:09.999202+00:00","1570.99",{},null],["2026-12-06T22:26:25.001570+00:00","1567.66",{},null],["2026-12-06T22:26:40.021867+00:00","1571.14",{},null],["2026-12-06T22:26:55.041437+00:00","1574.01",{},null],["2026-12-06T22:27:10.071280+00:00","1576.92",{},null],["2026-12-06T22:27:25.067707+00:00","1576.91",{},null],["2026-12-06T22:27:39.807086+00:00","1607.69",{},null],["2026-12-06T22:27:54.839095+00:00","1606.15",{},null],["2026-12-06T22:28:09.828914+00:00","1608.53",{},null],["2026-12-06T22:28:24.847462+00:00","1607.9",{},null],["2026-12-06T22:28:39.846875+00:00","1603.91",{},null],["2026-12-06T22:28:54.848545+00:00","1602.54",{},null],["2026-12-06T22:29:09.863116+00:00","1600.99",{},null],["2026-12-06T22:29:24.853016+00:00","1605.72",{},null],["2026-12-06T22:29:39.853952+00:00","1633.94",{},null],["2026-12-06T22:30:01.905573+00:00","1635.8",{},null],["2026-12-06T22:30:15.360822+00:00","1636.21",{},null],["2026-12-06T22:30:30.362075+00:00","1631.64",{},null],["2026-12-06T22:30:45.375962+00:00","1634.64",{},null],["2026-12-06T22:31:00.395345+00:00","1636.39",{},null],["2026-12-06T22:31:15.391155+00:00","1636.1",{},null],["2026-12-06T22:31:30.400852+00:00","1661.69",{},null],["2026-12-06T22:31:45.414811+00:00","1668.74",{},null],["2026-12-06T22:32:01.697313+00:00","1663.61",{},null],["2026-12-06T22:32:15.429705+00:00","1668.49",{},null],["2026-12-06T22:32:30.437808+00:00","1671.01",{},null],["2026-12-06T22:32:45.495583+00:00","1669.59",{},null],["2026-12-06T22:33:01.995282+00:00","1663.96",{},null],["2026-12-06T22:33:15.468137+00:00","1669.19",{},null],["2026-12-06T22:33:30.475682+00:00","1670.68",{},null],["2026-12-06T22:33:39.888134+00:00","1700.93",{},null],["2026-12-06T22:33:54.907995+00:00","1695.17",{},null],["2026-12-06T22:34:09.919905+00:00","1697.36",{},null],["2026-12-06T22:34:24.904130+00:00","1697.41",{},null],["2026-12-06T22:34:50.896585+00:00","1825.04",{},null],["2026-12-06T22:35:04.944377+00:00","2070.01",{},null],["2026-12-06T22:35:17.884907+00:00","2353.2",{},null],["2026-12-06T22:35:28.881295+00:00","2500.4",{},null],["2026-12-06T22:35:49.860800+00:00","2620.97",{},null],["2026-12-06T22:36:04.885756+00:00","2643.76",{},null],["2026-12-06T22:36:20.853881+00:00","2665.6",{},null],["2026-12-06T22:36:31.868793+00:00","2671.52",{},null],["2026-12-06T22:36:51.850588+00:00","2631.21",{},null],["2026-12-06T22:37:04.846880+00:00","2637.18",{},null],["2026-12-06T22:37:19.851598+00:00","2642.52",{},null],["2026-12-06T22:37:34.865210+00:00","2630.93",{},null],["2026-12-06T22:37:49.882315+00:00","2610.03",{},null],["2026-12-06T22:38:04.814204+00:00","2649.71",{},null],["2026-12-06T22:38:19.834327+00:00","2639.31",{},null],["2026-12-06T22:38:34.844494+00:00","2645.03",{},null],["2026-12-06T22:38:49.846545+00:00","2626.9",{},null],["2026-12-06T22:39:06.792308+00:00","2647.83",{},null],["2026-12-06T22:39:09.793340+00:00","2651.6",{},null],["2026-12-06T22:39:24.799172+00:00","2674.48",{},null],["2026-12-06T22:39:39.810066+00:00","2676.28",{},null],["2026-12-06T22:40:01.692492+00:00","2699.01",{},null],["2026-12-06T22:40:15.575546+00:00","2703.36",{},null],["2026-12-06T22:40:30.590216+00:00","2707.51",{},null],["2026-12-06T22:40:40.753796+00:00","2700.54",{},null],["2026-12-06T22:40:55.751378+00:00","2715.53",{},null],["2026-12-06T22:41:10.774988+00:00","2737.24",{},null],["2026-12-06T22:41:25.790940+00:00","2740.48",{},null],["2026-12-06T22:41:40.792303+00:00","2729.61",{},null],["2026-12-06T22:42:02.697783+00:00","2740.91",{},null],["2026-12-06T22:42:17.702005+00:00","2765.33",{},null],["2026-12-06T22:42:32.722038+00:00","2783.18",{},null],["2026-12-06T22:42:47.731078+00:00","2802.12",{},null],["2026-12-06T22:43:06.666428+00:00","2808.38",{},null],["2026-12-06T22:43:09.658397+00:00","2801.28",{},null],["2026-12-06T22:43:36.651966+00:00","2802.45",{},null],["2026-12-06T22:43:45.634485+00:00","2808.1",{},null],["2026-12-06T22:44:01.661286+00:00","2789.76",{},null],["2026-12-06T22:44:15.644957+00:00","2809.37",{},null],["2026-12-06T22:44:27.598126+00:00","2813.04",{},null],["2026-12-06T22:44:42.604128+00:00","2823.7",{},null],["2026-12-06T22:44:57.676866+00:00","2832.57",{},null],["2026-12-06T22:45:12.935340+00:00","2890.33",{},null],["2026-12-06T22:45:27.949389+00:00","2866.08",{},null],["2026-12-06T22:45:42.965706+00:00","2866.17",{},null],["2026-12-06T22:45:57.976505+00:00","2864.31",{},null],["2026-12-06T22:46:13.003087+00:00","2880.73",{},null],["2026-12-06T22:46:28.009716+00:00","2880.95",{},null],["2026-12-06T22:46:43.025850+00:00","2914.67",{},null],["2026-12-06T22:46:58.045155+00:00","2904.36",{},null],["2026-12-06T22:47:13.071263+00:00","2930.26",{},null],["2026-12-06T22:47:28.071837+00:00","2930.62",{},null],["2026-12-06T22:47:43.088719+00:00","2930.86",{},null],["2026-12-06T22:47:58.099623+00:00","2944.67",{},null],["2026-12-06T22:48:13.124136+00:00","2948.18",{},null],["2026-12-06T22:48:28.125635+00:00","2949.18",{},null],["2026-12-06T22:48:43.125961+00:00","2964.5",{},null],["2026-12-06T22:48:58.127357+00:00","2972.68",{},null],["2026-12-06T22:49:13.143612+00:00","2997.85",{},null],["2026-12-06T22:49:28.270910+00:00","2991.04",{},null],["2026-12-06T22:49:43.267630+00:00","2999.7",{},null],["2026-12-06T22:49:59.967140+00:00","3011.31",{},null],["2026-12-06T22:50:14.985343+00:00","3028.32",{},null],["2026-12-06T22:50:29.995734+00:00","3027.55",{},null],["2026-12-06T22:50:38.475359+00:00","3036.65",{},null],["2026-12-06T22:50:53.484284+00:00","3022.74",{},null],["2026-12-06T22:51:08.490986+00:00","3040.82",{},null],["2026-12-06T22:51:23.497620+00:00","3056.99",{},null],["2026-12-06T22:51:38.518786+00:00","3060.53",{},null],["2026-12-06T22:51:53.533276+00:00","3068.84",{},null],["2026-12-06T22:52:08.552415+00:00","3084.93",{},null],["2026-12-06T22:52:23.562826+00:00","3079.11",{},null],["2026-12-06T22:52:38.579459+00:00","3073.06",{},null],["2026-12-06T22:52:53.588692+00:00","3092.53",{},null],["2026-12-06T22:53:08.597912+00:00","3083.72",{},null],["2026-12-06T22:53:23.592202+00:00","3079.52",{},null],["2026-12-06T22:53:38.590477+00:00","3089.71",{},null],["2026-12-06T22:53:53.597572+00:00","3111.36",{},null],["2026-12-06T22:54:08.603644+00:00","3098.64",{},null],["2026-12-06T22:54:23.608838+00:00","3092.48",{},null],["2026-12-06T22:54:38.623156+00:00","3125.7",{},null],["2026-12-06T22:54:53.629993+00:00","3148.72",{},null],["2026-12-06T22:55:08.653661+00:00","3168.13",{},null],["2026-12-06T22:55:23.663465+00:00","3153.63",{},null],["2026-12-06T22:55:38.676112+00:00","3173.38",{},null],["2026-12-06T22:55:59.351021+00:00","3192.48",{},null],["2026-12-06T22:56:14.352299+00:00","3191.06",{},null],["2026-12-06T22:56:29.362058+00:00","3182.09",{},null],["2026-12-06T22:56:44.365988+00:00","3150.88",{},null],["2026-12-06T22:56:59.370622+00:00","3191.98",{},null],["2026-12-06T22:57:14.385575+00:00","3232.72",{},null],["2026-12-06T22:57:29.382110+00:00","3238.9",{},null],["2026-12-06T22:57:44.399934+00:00","3252.01",{},null],["2026-12-06T22:57:59.411693+00:00","3263.44",{},null],["2026-12-06T22:58:14.428492+00:00","3261.6",{},null],["2026-12-06T22:58:29.425418+00:00","3266.68",{},null],["2026-12-06T22:58:44.429072+00:00","3236.01",{},null],["2026-12-06T22:58:59.427586+00:00","3250.23",{},null],["2026-12-06T22:59:14.528761+00:00","3241.47",{},null],["2026-12-06T22:59:29.452873+00:00","3256.82",{},null],["2026-12-06T22:59:44.473487+00:00","3268.05",{},null],["2026-12-06T23:00:05.385616+00:00","3306.68",{},null],["2026-12-06T23:00:17.143120+00:00","3301.0",{},null],["2026-12-06T23:00:32.152150+00:00","3349.54",{},null],["2026-12-06T23:00:47.149502+00:00","3329.63",{},null],["2026-12-06T23:01:02.169519+00:00","3313.13",{},null],["2026-12-06T23:01:17.154706+00:00","3292.89",{},null],["2026-12-06T23:01:32.165542+00:00","3312.07",{},null],["2026-12-06T23:01:47.166748+00:00","3274.47",{},null],["2026-12-06T23:02:02.173463+00:00","3315.84",{},null],["2026-12-06T23:02:17.177170+00:00","3337.39",{},null],["2026-12-06T23:02:26.147076+00:00","3351.73",{},null],["2026-12-06T23:02:41.162206+00:00","3354.48",{},null],["2026-12-06T23:02:56.165704+00:00","3344.49",{},null],["2026-12-06T23:03:11.170244+00:00","3405.42",{},null],["2026-12-06T23:03:26.167730+00:00","3398.16",{},null],["2026-12-06T23:03:41.170340+00:00","3401.26",{},null],["2026-12-06T23:03:56.170668+00:00","3390.58",{},null],["2026-12-06T23:04:11.199705+00:00","3415.43",{},null],["2026-12-06T23:04:26.181672+00:00","3415.31",{},null],["2026-12-06T23:04:41.183724+00:00","3402.01",{},null],["2026-12-06T23:04:56.182356+00:00","3412.52",{},null],["2026-12-06T23:05:11.198741+00:00","3411.43",{},null],["2026-12-06T23:05:26.201470+00:00","3403.39",{},null],["2026-12-06T23:05:41.206121+00:00","3436.91",{},null],["2026-12-06T23:05:56.206332+00:00","3442.64",{},null],["2026-12-06T23:06:11.214147+00:00","3447.37",{},null],["2026-12-06T23:06:26.207713+00:00","3467.35",{},null],["2026-12-06T23:06:41.209205+00:00","3458.15",{},null],["2026-12-06T23:06:56.215229+00:00","3454.52",{},null],["2026-12-06T23:07:11.226292+00:00","3476.22",{},null],["2026-12-06T23:07:26.227428+00:00","3468.55",{},null],["2026-12-06T23:07:41.229712+00:00","3466.23",{},null],["2026-12-06T23:07:56.231336+00:00","3502.6",{},null],["2026-12-06T23:08:21.209384+00:00","3532.95",{},null],["2026-12-06T23:08:37.014855+00:00","3532.47",{},null],["2026-12-06T23:08:51.223075+00:00","3534.33",{},null],["2026-12-06T23:09:06.255896+00:00","3532.14",{},null],["2026-12-06T23:09:21.251919+00:00","3564.23",{},null],["2026-12-06T23:09:36.257420+00:00","3553.84",{},null],["2026-12-06T23:09:51.259602+00:00","3550.8",{},null],["2026-12-06T23:09:59.774563+00:00","3546.76",{},null],["2026-12-06T23:10:14.794260+00:00","3570.23",{},null],["2026-12-06T23:10:29.788554+00:00","3566.03",{},null],["2026-12-06T23:10:44.793963+00:00","3575.08",{},null],["2026-12-06T23:10:59.823929+00:00","3579.25",{},null],["2026-12-06T23:11:14.855233+00:00","3570.29",{},null],["2026-12-06T23:11:29.837952+00:00","3612.58",{},null],["2026-12-06T23:11:44.837459+00:00","3603.36",{},null],["2026-12-06T23:11:59.837593+00:00","3623.14",{},null],["2026-12-06T23:12:14.839378+00:00","3626.21",{},null],["2026-12-06T23:12:29.845227+00:00","3634.39",{},null],["2026-12-06T23:12:44.851514+00:00","3671.68",{},null],["2026-12-06T23:13:04.267437+00:00","3717.59",{},null],["2026-12-06T23:13:19.271657+00:00","3672.68",{},null],["2026-12-06T23:13:34.270248+00:00","3675.55",{},null],["2026-12-06T23:13:52.265812+00:00","107.5",{},null],["2026-12-06T23:14:06.266398+00:00","51.58",{},null],["2026-12-06T23:14:21.265402+00:00","48.99",{},null],["2026-12-06T23:14:36.274199+00:00","47.76",{},null],["2026-12-06T23:14:43.261887+00:00","46.51",{},null],["2026-12-06T23:14:58.273562+00:00","47.41",{},null],["2026-12-06T23:15:13.291758+00:00","46.88",{},null],["2026-12-06T23:15:37.254632+00:00","44.23",{},null],["2026-12-06T23:15:52.255397+00:00","44.95",{},null],["2026-12-06T23:16:05.275726+00:00","46.94",{},null],["2026-12-06T23:16:20.272954+00:00","47.53",{},null],["2026-12-06T23:16:25.281618+00:00","45.33",{},null],["2026-12-06T23:16:40.283711+00:00","44.42",{},null],["2026-12-06T23:17:05.294000+00:00","47.23",{},null],["2026-12-06T23:17:19.288553+00:00","44.78",{},null],["2026-12-06T23:17:34.307254+00:00","45.14",{},null],["2026-12-06T23:17:49.309145+00:00","44.39",{},null],["2026-12-06T23:18:04.317339+00:00","44.3",{},null],["2026-12-06T23:18:19.309934+00:00","44.51",{},null],["2026-12-06T23:18:35.296849+00:00","47.65",{},null],["2026-12-06T23:18:40.295110+00:00","43.96",{},null],["2026-12-06T23:19:05.295017+00:00","47.11",{},null],["2026-12-06T23:19:10.292739+00:00","44.51",{},null],["2026-12-06T23:19:36.290844+00:00","46.74",{},null],["2026-12-06T23:19:44.286734+00:00","44.44",{},null],["2026-12-06T23:20:06.295674+00:00","47.64",{},null],["2026-12-06T23:20:12.291790+00:00","45.1",{},null],["2026-12-06T23:20:36.302672+00:00","47.45",{},null],["2026-12-06T23:20:42.303458+00:00","45.2",{},null],["2026-12-06T23:20:57.319052+00:00","44.78",{},null],["2026-12-06T23:21:18.302919+00:00","44.16",{},null],["2026-12-06T23:21:35.294464+00:00","46.97",{},null],["2026-12-06T23:21:46.296190+00:00","44.74",{},null],["2026-12-06T23:22:06.286022+00:00","47.19",{},null],["2026-12-06T23:22:17.280618+00:00","44.83",{},null],["2026-12-06T23:22:32.295048+00:00","44.64",{},null],["2026-12-06T23:22:47.310008+00:00","45.97",{},null],["2026-12-06T23:23:02.325266+00:00","44.49",{},null],["2026-12-06T23:23:17.331538+00:00","44.56",{},null],["2026-12-06T23:23:32.386156+00:00","45.9",{},null],["2026-12-06T23:23:47.361950+00:00","45.3",{},null],["2026-12-07T11:19:34.721824+00:00","104.97",{},null],["2026-12-07T11:42:38.622935+00:00","45.2",{},null],["2026-12-07T11:43:13.536039+00:00","1157.87",{},null],["2026-12-07T11:43:29.921041+00:00","1101.35",{},null],["2026-12-07T11:43:58.859656+00:00","1032.65",{},null],["2026-12-07T11:44:13.708939+00:00","1020.52",{},null],["2026-12-07T11:44:27.693317+00:00","971.48",{},null],["2026-12-07T11:44:44.687296+00:00","1318.26",{},null],["2026-12-07T11:44:51.695624+00:00","1475.6",{},null],["2026-12-07T11:45:01.022648+00:00","1470.47",{},null],["2026-12-07T11:45:15.923105+00:00","1464.35",{},null],["2026-12-07T11:45:40.694084+00:00","890.3",{},null],["2026-12-07T11:45:55.701831+00:00","896.38",{},null],["2026-12-07T11:46:14.694256+00:00","973.85",{},null],["2026-12-07T11:46:21.700105+00:00","1083.51",{},null],["2026-12-07T11:46:32.691661+00:00","1148.71",{},null],["2026-12-07T11:46:52.703330+00:00","1209.85",{},null],["2026-12-07T11:47:09.703023+00:00","1341.54",{},null],["2026-12-07T11:47:27.701460+00:00","1478.64",{},null],["2026-12-07T11:47:37.706118+00:00","1564.94",{},null],["2026-12-07T11:47:49.705645+00:00","1656.06",{},null],["2026-12-07T11:48:04.714702+00:00","1746.45",{},null],["2026-12-07T11:48:29.718308+00:00","1929.34",{},null],["2026-12-07T11:48:44.720561+00:00","2035.03",{},null],["2026-12-07T11:48:47.719158+00:00","2058.29",{},null],["2026-12-07T11:49:04.728312+00:00","2137.69",{},null],["2026-12-07T11:49:19.737370+00:00","2180.59",{},null],["2026-12-07T11:49:37.720574+00:00","2256.95",{},null],["2026-12-07T11:49:52.733224+00:00","2295.53",{},null],["2026-12-07T11:50:07.752528+00:00","2296.78",{},null],["2026-12-07T11:50:29.705137+00:00","2072.5",{},null],["2026-12-07T11:50:42.699137+00:00","1482.49",{},null],["2026-12-07T11:50:56.691235+00:00","1121.73",{},null],["2026-12-07T11:51:02.697694+00:00","1120.82",{},null],["2026-12-07T11:51:29.689401+00:00","1203.59",{},null],["2026-12-07T11:51:42.688042+00:00","1434.25",{},null],["2026-12-07T11:51:57.701546+00:00","2073.31",{},null],["2026-12-07T11:52:12.702427+00:00","2557.47",{},null],["2026-12-07T11:52:19.704394+00:00","2690.3",{},null],["2026-12-07T11:52:36.705782+00:00","2854.6",{},null],["2026-12-07T11:52:51.721625+00:00","2904.06",{},null],["2026-12-07T11:53:06.727880+00:00","2939.03",{},null],["2026-12-07T11:53:21.729138+00:00","2957.6",{},null],["2026-12-07T11:53:36.743441+00:00","2916.26",{},null],["2026-12-07T11:53:51.932889+00:00","2880.24",{},null],["2026-12-07T11:54:06.775913+00:00","2852.66",{},null],["2026-12-07T11:54:28.690319+00:00","133.89",{},null],["2026-12-07T11:54:37.692215+00:00","115.01",{},null],["2026-12-07T11:54:47.688405+00:00","109.2",{},null],["2026-12-07T11:55:02.707873+00:00","107.46",{},null],["2026-12-07T11:55:18.690485+00:00","106.66",{},null],["2026-12-07T11:55:33.691408+00:00","107.56",{},null],["2026-12-07T11:55:48.711421+00:00","107.28",{},null],["2026-12-07T11:56:03.733323+00:00","106.29",{},null],["2026-12-07T11:56:18.744954+00:00","106.89",{},null],["2026-12-07T11:56:33.767952+00:00","106.46",{},null],["2026-12-07T11:56:47.691056+00:00","104.62",{},null],["2026-12-07T11:57:02.708144+00:00","105.22",{},null],["2026-12-07T11:57:17.700819+00:00","105.58",{},null],["2026-12-07T11:57:32.712197+00:00","105.97",{},null],["2026-12-07T11:57:47.716280+00:00","105.31",{},null],["2026-12-07T11:58:02.719340+00:00","104.49",{},null],["2026-12-07T11:58:17.730163+00:00","105.23",{},null],["2026-12-07T11:58:32.736729+00:00","103.91",{},null],["2026-12-07T11:58:54.682730+00:00","45.97",{},null],["2026-12-07T11:59:09.688060+00:00","46.38",{},null],["2026-12-07T11:59:24.695221+00:00","45.12",{},null],["2026-12-07T11:59:39.695922+00:00","44.41",{},null],["2026-12-07T11:59:54.697153+00:00","44.91",{},null],["2026-12-07T12:00:09.703253+00:00","44.75",{},null],["2026-12-07T12:00:24.716793+00:00","45.52",{},null],["2026-12-07T12:00:39.717453+00:00","46.55",{},null],["2026-12-07T12:00:54.722620+00:00","45.74",{},null],["2026-12-07T12:01:09.730814+00:00","44.94",{},null],["2026-12-07T12:01:24.730972+00:00","45.26",{},null],["2026-12-07T12:01:39.737761+00:00","45.36",{},null],["2026-12-07T12:01:54.749492+00:00","45.18",{},null],["2026-12-07T12:02:00.079321+00:00","45.49",{},null],["2026-12-07T12:02:15.085475+00:00","46.52",{},null],["2026-12-07T12:02:30.087298+00:00","45.8",{},null],["2026-12-07T12:02:45.098073+00:00","44.56",{},null],["2026-12-07T12:03:00.174811+00:00","44.74",{},null],["2026-12-07T12:03:15.120841+00:00","44.65",{},null],["2026-12-07T12:03:30.130254+00:00","45.05",{},null],["2026-12-07T12:03:45.134754+00:00","45.5",{},null],["2026-12-07T12:04:00.148293+00:00","46.03",{},null],["2026-12-07T12:04:15.157689+00:00","45.53",{},null]],"sensor.compressor_freq_sensor":[["2026-12-05T01:00:55.493823+00:00","0.0",{},null],["2026-12-05T05:48:09.503348+00:00","27.2",{},null],["2026-12-05T05:48:19.507276+00:00","35.2",{},null],["2026-12-05T05:48:39.489455+00:00","52.2",{},null],["2026-12-05T05:48:49.488755+00:00","52.1",{},null],["2026-12-05T05:49:09.497413+00:00","52.1",{},null],["2026-12-05T05:49:19.508713+00:00","52.2",{},null],["2026-12-05T05:49:39.505662+00:00","51.8",{},null],["2026-12-05T05:49:49.494714+00:00","51.9",{},null],["2026-12-05T05:50:09.519487+00:00","51.9",{},null],["2026-12-05T05:50:19.496899+00:00","52.0",{},null],["2026-12-05T05:50:29.498815+00:00","51.9",{},null],["2026-12-05T05:50:49.517148+00:00","51.8",{},null],["2026-12-05T05:51:09.494919+00:00","51.9",{},null],["2026-12-05T05:51:19.483078+00:00","52.2",{},null],["2026-12-05T05:51:39.500319+00:00","52.0",{},null],["2026-12-05T05:51:49.490191+00:00","55.4",{},null],["2026-12-05T05:52:09.501339+00:00","68.7",{},null],["2026-12-05T05:52:19.498314+00:00","71.6",{},null],["2026-12-05T05:52:39.494130+00:00","78.8",{},null],["2026-12-05T05:52:49.498349+00:00","81.1",{},null],["2026-12-05T05:53:09.499264+00:00","85.4",{},null],["2026-12-05T05:53:19.496197+00:00","89.1",{},null],["2026-12-05T05:53:39.498303+00:00","93.1",{},null],["2026-12-05T05:53:49.493461+00:00","92.4",{},null],["2026-12-05T05:54:09.507169+00:00","87.8",{},null],["2026-12-05T05:54:19.505687+00:00","85.7",{},null],["2026-12-05T05:54:39.486589+00:00","84.9",{},null],["2026-12-05T05:54:49.490747+00:00","84.4",{},null],["2026-12-05T05:55:09.490137+00:00","84.6",{},null],["2026-12-05T05:55:19.494270+00:00","85.2",{},null],["2026-12-05T05:55:39.501060+00:00","86.6",{},null],["2026-12-05T05:55:49.501500+00:00","86.7",{},null],["2026-12-05T05:56:09.496578+00:00","87.5",{},null],["2026-12-05T05:56:19.500584+00:00","88.0",{},null],["2026-12-05T05:56:39.475674+00:00","88.2",{},null],["2026-12-05T05:56:49.493326+00:00","88.0",{},null],["2026-12-05T05:57:19.481813+00:00","87.5",{},null],["2026-12-05T05:57:39.498944+00:00","86.9",{},null],["2026-12-05T05:57:49.507665+00:00","86.7",{},null],["2026-12-05T05:58:19.512727+00:00","86.5",{},null],["2026-12-05T05:58:39.476540+00:00","87.7",{},null],["2026-12-05T05:58:49.494215+00:00","87.3",{},null],["2026-12-05T05:59:09.495969+00:00","88.2",{},null],["2026-12-05T05:59:19.496215+00:00","88.6",{},null],["2026-12-05T05:59:39.496469+00:00","88.3",{},null],["2026-12-05T06:00:09.484967+00:00","88.1",{},null],["2026-12-05T06:00:19.497476+00:00","87.9",{},null],["2026-12-05T06:00:39.499519+00:00","87.6",{},null],["2026-12-05T06:01:09.490380+00:00","87.1",{},null],["2026-12-05T06:01:19.500399+00:00","87.2",{},null],["2026-12-05T06:01:39.492987+00:00","88.7",{},null],["2026-12-05T06:01:49.490797+00:00","90.0",{},null],["2026-12-05T06:02:09.489499+00:00","90.4",{},null],["2026-12-05T06:02:39.498245+00:00","90.5",{},null],["2026-12-05T06:02:49.493720+00:00","90.3",{},null],["2026-12-05T06:03:09.487725+00:00","89.9",{},null],["2026-12-05T06:03:19.500739+00:00","89.5",{},null],["2026-12-05T06:03:39.491616+00:00","89.1",{},null],["2026-12-05T06:03:49.501208+00:00","88.5",{},null],["2026-12-05T06:04:09.494717+00:00","89.1",{},null],["2026-12-05T06:04:19.481895+00:00","89.4",{},null],["2026-12-05T06:04:39.496520+00:00","89.7",{},null],["2026-12-05T06:04:49.504949+00:00","91.1",{},null],["2026-12-05T06:05:09.495456+00:00","91.9",{},null],["2026-12-05T06:05:19.500007+00:00","91.8",{},null],["2026-12-05T06:05:29.498752+00:00","92.0",{},null],["2026-12-05T06:05:49.490973+00:00","91.7",{},null],["2026-12-05T06:06:09.521978+00:00","91.2",{},null],["2026-12-05T06:06:19.480328+00:00","91.1",{},null],["2026-12-05T06:06:39.497581+00:00","90.5",{},null],["2026-12-05T06:06:49.500008+00:00","90.6",{},null],["2026-12-05T06:07:09.499648+00:00","90.4",{},null],["2026-12-05T06:07:19.496666+00:00","90.5",{},null],["2026-12-05T06:07:39.491343+00:00","91.3",{},null],["2026-12-05T06:07:49.494879+00:00","91.8",{},null],["2026-12-05T06:08:09.490904+00:00","92.2",{},null],["2026-12-05T06:08:19.507386+00:00","92.7",{},null],["2026-12-05T06:08:39.490015+00:00","92.3",{},null],["2026-12-05T06:08:59.499753+00:00","91.7",{},null],["2026-12-05T06:09:19.502956+00:00","91.2",{},null],["2026-12-05T06:09:39.481260+00:00","91.0",{},null],["2026-12-05T06:09:49.494134+00:00","91.2",{},null],["2026-12-05T06:10:09.496923+00:00","92.2",{},null],["2026-12-05T06:10:39.500107+00:00","92.6",{},null],["2026-12-05T06:10:49.496732+00:00","92.7",{},null],["2026-12-05T06:11:09.496506+00:00","92.7",{},null],["2026-12-05T06:11:19.503180+00:00","92.5",{},null],["2026-12-05T06:11:39.521449+00:00","92.4",{},null],["2026-12-05T06:11:49.507693+00:00","92.2",{},null],["2026-12-05T06:12:09.514120+00:00","92.0",{},null],["2026-12-05T06:12:19.490102+00:00","92.1",{},null],["2026-12-05T06:12:39.499076+00:00","93.7",{},null],["2026-12-05T06:12:49.481986+00:00","93.5",{},null],["2026-12-05T06:13:09.494228+00:00","94.0",{},null],["2026-12-05T06:13:19.499705+00:00","93.9",{},null],["2026-12-05T06:13:39.494527+00:00","93.8",{},null],["2026-12-05T06:13:49.494740+00:00","93.2",{},null],["2026-12-05T06:13:59.559334+00:00","93.4",{},null],["2026-12-05T06:14:19.494920+00:00","92.6",{},null],["2026-12-05T06:14:39.482667+00:00","93.0",{},null],["2026-12-05T06:14:49.491633+00:00","93.5",{},null],["2026-12-05T06:15:09.495638+00:00","94.7",{},null],["2026-12-05T06:15:39.531002+00:00","95.9",{},null],["2026-12-05T06:15:49.494110+00:00","95.0",{},null],["2026-12-05T06:16:09.498239+00:00","95.2",{},null],["2026-12-05T06:16:39.493955+00:00","94.4",{},null],["2026-12-05T06:16:49.492425+00:00","93.6",{},null],["2026-12-05T06:17:09.502151+00:00","92.4",{},null],["2026-12-05T06:17:19.498561+00:00","92.1",{},null],["2026-12-05T06:17:39.487988+00:00","92.8",{},null],["2026-12-05T06:17:49.490603+00:00","93.6",{},null],["2026-12-05T06:18:09.501308+00:00","94.7",{},null],["2026-12-05T06:18:19.526113+00:00","95.8",{},null],["2026-12-05T06:18:29.494364+00:00","96.1",{},null],["2026-12-05T06:18:49.511957+00:00","95.7",{},null],["2026-12-05T06:19:09.498161+00:00","95.7",{},null],["2026-12-05T06:19:19.503740+00:00","94.9",{},null],["2026-12-05T06:19:29.492194+00:00","94.7",{},null],["2026-12-05T06:19:49.496942+00:00","94.3",{},null],["2026-12-05T06:20:09.497510+00:00","94.5",{},null],["2026-12-05T06:20:19.477934+00:00","95.8",{},null],["2026-12-05T06:20:39.497350+00:00","96.8",{},null],["2026-12-05T06:21:09.486866+00:00","96.5",{},null],["2026-12-05T06:21:50.471344+00:00","95.5",{},null],["2026-12-05T06:22:01.642216+00:00","94.4",{},null],["2026-12-05T06:22:22.422368+00:00","94.8",{},null],["2026-12-05T06:22:32.496493+00:00","95.7",{},null],["2026-12-05T06:22:52.485023+00:00","96.9",{},null],["2026-12-05T06:23:02.498131+00:00","97.7",{},null],["2026-12-05T06:23:22.504290+00:00","98.4",{},null],["2026-12-05T06:23:32.498766+00:00","98.2",{},null],["2026-12-05T06:23:52.492876+00:00","97.6",{},null],["2026-12-05T06:24:02.486989+00:00","97.2",{},null],["2026-12-05T06:24:12.496875+00:00","97.1",{},null],["2026-12-05T06:24:32.494212+00:00","96.8",{},null],["2026-12-05T06:24:52.497191+00:00","97.9",{},null],["2026-12-05T06:25:02.487062+00:00","98.5",{},null],["2026-12-05T06:25:22.487462+00:00","100.0",{},null],["2026-12-05T06:25:32.499825+00:00","99.8",{},null],["2026-12-05T06:25:52.494681+00:00","99.4",{},null],["2026-12-05T06:26:02.489370+00:00","98.7",{},null],["2026-12-05T06:26:22.486782+00:00","98.5",{},null],["2026-12-05T06:26:32.504111+00:00","97.8",{},null],["2026-12-05T06:26:52.483674+00:00","97.0",{},null],["2026-12-05T06:27:02.483818+00:00","96.9",{},null],["2026-12-05T06:27:22.490247+00:00","98.2",{},null],["2026-12-05T06:27:32.501822+00:00","98.8",{},null],["2026-12-05T06:27:52.494121+00:00","100.0",{},null],["2026-12-05T06:28:02.515943+00:00","99.9",{},null],["2026-12-05T06:28:22.498193+00:00","99.7",{},null],["2026-12-05T06:28:32.495498+00:00","99.4",{},null],["2026-12-05T06:28:52.488017+00:00","98.1",{},null],["2026-12-05T06:29:02.508717+00:00","97.4",{},null],["2026-12-05T06:29:22.500187+00:00","98.0",{},null],["2026-12-05T06:29:32.503017+00:00","98.7",{},null],["2026-12-05T06:29:52.498683+00:00","99.6",{},null],["2026-12-05T06:30:03.012074+00:00","100.3",{},null],["2026-12-05T06:30:52.490329+00:00","98.8",{},null],["2026-12-05T06:31:02.489534+00:00","98.9",{},null],["2026-12-05T06:31:22.488104+00:00","98.9",{},null],["2026-12-05T06:31:32.503750+00:00","99.8",{},null],["2026-12-05T06:31:52.492482+00:00","101.2",{},null],["2026-12-05T06:32:22.496347+00:00","101.6",{},null],["2026-12-05T06:32:32.495130+00:00","101.3",{},null],["2026-12-05T06:32:52.498317+00:00","100.8",{},null],["2026-12-05T06:33:02.490366+00:00","100.5",{},null],["2026-12-05T06:33:22.496135+00:00","99.5",{},null],["2026-12-05T06:33:32.495959+00:00","99.9",{},null],["2026-12-05T06:33:52.494806+00:00","100.3",{},null],["2026-12-05T06:34:02.488758+00:00","100.5",{},null],["2026-12-05T06:34:22.502858+00:00","100.5",{},null],["2026-12-05T06:34:32.499041+00:00","100.6",{},null],["2026-12-05T06:34:52.466330+00:00","101.0",{},null],["2026-12-05T06:35:02.491024+00:00","100.5",{},null],["2026-12-05T06:35:22.483198+00:00","99.4",{},null],["2026-12-05T06:35:32.500106+00:00","99.1",{},null],["2026-12-05T06:35:52.494545+00:00","99.1",{},null],["2026-12-05T06:36:02.496098+00:00","99.4",{},null],["2026-12-05T06:36:22.473073+00:00","0.0",{},null],["2026-12-05T08:46:14.497511+00:00","30.2",{},null],["2026-12-05T08:46:25.227533+00:00","41.6",{},null],["2026-12-05T08:46:45.501085+00:00","52.0",{},null],["2026-12-05T08:47:15.511940+00:00","51.7",{},null],["2026-12-05T08:47:25.478558+00:00","51.9",{},null],["2026-12-05T08:47:35.501041+00:00","52.0",{},null],["2026-12-05T08:48:15.500119+00:00","51.9",{},null],["2026-12-05T08:48:25.490879+00:00","52.1",{},null],["2026-12-05T08:48:45.494289+00:00","52.1",{},null],["2026-12-05T08:48:55.504828+00:00","55.6",{},null],["2026-12-05T08:49:15.497508+00:00","66.3",{},null],["2026-12-05T08:49:25.486525+00:00","72.8",{},null],["2026-12-05T08:49:45.499306+00:00","80.2",{},null],["2026-12-05T08:49:55.499940+00:00","83.5",{},null],["2026-12-05T08:50:15.496138+00:00","91.5",{},null],["2026-12-05T08:50:25.507349+00:00","94.2",{},null],["2026-12-05T08:50:45.479643+00:00","95.2",{},null],["2026-12-05T08:50:55.505357+00:00","95.7",{},null],["2026-12-05T08:51:15.528144+00:00","93.8",{},null],["2026-12-05T08:51:25.486155+00:00","93.0",{},null],["2026-12-05T08:51:45.493986+00:00","91.9",{},null],["2026-12-05T08:51:55.506644+00:00","91.3",{},null],["2026-12-05T08:52:15.506041+00:00","90.4",{},null],["2026-12-05T08:52:25.495278+00:00","91.5",{},null],["2026-12-05T08:52:45.483207+00:00","93.9",{},null],["2026-12-05T08:52:55.501552+00:00","94.8",{},null],["2026-12-05T08:53:15.498861+00:00","97.5",{},null],["2026-12-05T08:53:25.511788+00:00","97.1",{},null],["2026-12-05T08:53:45.485065+00:00","96.0",{},null],["2026-12-05T08:53:55.488059+00:00","95.3",{},null],["2026-12-05T08:54:15.502443+00:00","94.3",{},null],["2026-12-05T08:54:25.488050+00:00","93.2",{},null],["2026-12-05T08:54:45.488086+00:00","92.0",{},null],["2026-12-05T08:54:55.486497+00:00","91.9",{},null],["2026-12-05T08:55:15.496321+00:00","93.0",{},null],["2026-12-05T08:55:25.501889+00:00","93.7",{},null],["2026-12-05T08:55:45.506812+00:00","94.6",{},null],["2026-12-05T08:55:55.489754+00:00","94.9",{},null],["2026-12-05T08:56:15.501380+00:00","96.2",{},null],["2026-12-05T08:56:25.516167+00:00","96.1",{},null],["2026-12-05T08:56:45.497404+00:00","95.8",{},null],["2026-12-05T08:57:15.505574+00:00","95.0",{},null],["2026-12-05T08:57:45.482245+00:00","94.8",{},null],["2026-12-05T08:57:55.494825+00:00","95.4",{},null],["2026-12-05T08:58:15.510735+00:00","96.7",{},null],["2026-12-05T08:58:25.493518+00:00","97.3",{},null],["2026-12-05T08:58:35.497805+00:00","97.5",{},null],["2026-12-05T08:58:55.508470+00:00","97.6",{},null],["2026-12-05T08:59:05.518633+00:00","97.8",{},null],["2026-12-05T08:59:25.489683+00:00","96.9",{},null],["2026-12-05T08:59:35.505946+00:00","96.3",{},null],["2026-12-05T08:59:55.497976+00:00","96.2",{},null],["2026-12-05T09:00:05.505822+00:00","96.0",{},null],["2026-12-05T09:00:25.494133+00:00","96.4",{},null],["2026-12-05T09:00:45.483566+00:00","97.3",{},null],["2026-12-05T09:00:55.501508+00:00","98.0",{},null],["2026-12-05T09:01:15.509440+00:00","98.7",{},null],["2026-12-05T09:01:25.505393+00:00","98.3",{},null],["2026-12-05T09:01:45.501978+00:00","98.2",{},null],["2026-12-05T09:01:55.509300+00:00","97.4",{},null],["2026-12-05T09:02:15.487132+00:00","96.7",{},null],["2026-12-05T09:02:25.502748+00:00","96.5",{},null],["2026-12-05T09:02:35.500814+00:00","96.3",{},null],["2026-12-05T09:02:55.501984+00:00","97.0",{},null],["2026-12-05T09:03:15.498810+00:00","98.1",{},null],["2026-12-05T09:03:25.484893+00:00","98.7",{},null],["2026-12-05T09:03:45.488657+00:00","100.0",{},null],["2026-12-05T09:03:55.502013+00:00","100.2",{},null],["2026-12-05T09:04:15.501633+00:00","99.5",{},null],["2026-12-05T09:04:25.485116+00:00","99.4",{},null],["2026-12-05T09:04:45.489638+00:00","97.7",{},null],["2026-12-05T09:04:55.510733+00:00","98.0",{},null],["2026-12-05T09:05:15.510028+00:00","96.8",{},null],["2026-12-05T09:05:25.488930+00:00","96.3",{},null],["2026-12-05T09:05:45.495167+00:00","97.3",{},null],["2026-12-05T09:05:55.498658+00:00","97.9",{},null],["2026-12-05T09:06:15.519515+00:00","99.7",{},null],["2026-12-05T09:06:25.487125+00:00","99.8",{},null],["2026-12-05T09:06:45.489267+00:00","100.7",{},null],["2026-12-05T09:06:55.490146+00:00","100.6",{},null],["2026-12-05T09:07:15.518139+00:00","99.7",{},null],["2026-12-05T09:07:25.489869+00:00","99.4",{},null],["2026-12-05T09:07:45.499445+00:00","97.9",{},null],["2026-12-05T09:08:15.519147+00:00","98.6",{},null],["2026-12-05T09:08:25.494352+00:00","98.8",{},null],["2026-12-05T09:08:45.499414+00:00","100.3",{},null],["2026-12-05T09:08:55.501079+00:00","100.8",{},null],["2026-12-05T09:09:15.499822+00:00","101.2",{},null],["2026-12-05T09:09:25.502675+00:00","101.1",{},null],["2026-12-05T09:09:45.492000+00:00","100.9",{},null],["2026-12-05T09:09:55.502565+00:00","100.6",{},null],["2026-12-05T09:10:16.102292+00:00","99.9",{},null],["2026-12-05T09:13:38.187943+00:00","99.9",{},null],["2026-12-05T09:14:17.788790+00:00","104.6",{},null],["2026-12-05T09:14:23.258807+00:00","104.2",{},null],["2026-12-05T09:14:45.660379+00:00","103.4",{},null],["2026-12-05T09:14:55.747589+00:00","102.7",{},null],["2026-12-05T09:15:15.689842+00:00","101.8",{},null],["2026-12-05T09:15:25.659358+00:00","101.5",{},null],["2026-12-05T09:15:45.682716+00:00","102.1",{},null],["2026-12-05T09:15:55.691524+00:00","103.1",{},null],["2026-12-05T09:16:15.803665+00:00","104.1",{},null],["2026-12-05T09:16:25.665293+00:00","104.7",{},null],["2026-12-05T09:16:45.676688+00:00","104.5",{},null],["2026-12-05T09:16:55.813621+00:00","104.2",{},null],["2026-12-05T09:17:15.667539+00:00","102.9",{},null],["2026-12-05T09:17:25.674558+00:00","101.6",{},null],["2026-12-05T09:17:45.659254+00:00","101.6",{},null],["2026-12-05T09:17:55.667498+00:00","101.8",{},null],["2026-12-05T09:18:15.739125+00:00","103.5",{},null],["2026-12-05T09:18:25.669546+00:00","104.4",{},null],["2026-12-05T09:18:45.657478+00:00","105.0",{},null],["2026-12-05T09:18:55.797376+00:00","105.1",{},null],["2026-12-05T09:19:15.691480+00:00","104.7",{},null],["2026-12-05T09:19:25.669694+00:00","103.8",{},null],["2026-12-05T09:19:45.661725+00:00","96.0",{},null],["2026-12-05T09:19:55.654958+00:00","86.2",{},null],["2026-12-05T09:20:15.675226+00:00","66.2",{},null],["2026-12-05T09:20:25.678044+00:00","55.6",{},null],["2026-12-05T09:20:45.661000+00:00","35.4",{},null],["2026-12-05T09:20:55.653430+00:00","25.3",{},null],["2026-12-05T09:21:05.665797+00:00","22.9",{},null],["2026-12-05T09:21:25.667278+00:00","23.0",{},null],["2026-12-05T09:21:45.655070+00:00","23.1",{},null],["2026-12-05T09:21:55.656669+00:00","22.9",{},null],["2026-12-05T09:22:15.683986+00:00","22.9",{},null],["2026-12-05T09:22:25.655530+00:00","23.1",{},null],["2026-12-05T09:22:45.655776+00:00","23.2",{},null],["2026-12-05T09:22:55.661117+00:00","22.6",{},null],["2026-12-05T09:23:15.662659+00:00","22.9",{},null],["2026-12-05T09:23:25.662577+00:00","22.8",{},null],["2026-12-05T09:23:45.663551+00:00","23.1",{},null],["2026-12-05T09:23:55.660116+00:00","22.9",{},null],["2026-12-05T09:24:15.664629+00:00","23.0",{},null],["2026-12-05T09:24:25.655843+00:00","23.2",{},null],["2026-12-05T09:24:45.661507+00:00","22.9",{},null],["2026-12-05T09:25:15.683774+00:00","23.1",{},null],["2026-12-05T09:25:25.661907+00:00","23.0",{},null],["2026-12-05T09:25:46.657945+00:00","22.9",{},null],["2026-12-05T09:29:20.013018+00:00","22.9",{},null],["2026-12-05T09:30:09.589839+00:00","22.8",{},null],["2026-12-05T09:30:20.513427+00:00","23.2",{},null],["2026-12-05T09:30:30.632442+00:00","23.0",{},null],["2026-12-05T09:30:50.490886+00:00","22.9",{},null],["2026-12-05T09:31:11.496515+00:00","23.1",{},null],["2026-12-05T09:31:21.499448+00:00","23.0",{},null],["2026-12-05T09:31:41.497901+00:00","27.1",{},null],["2026-12-05T09:31:51.491492+00:00","37.1",{},null],["2026-12-05T09:32:11.495041+00:00","57.4",{},null],["2026-12-05T09:32:21.495875+00:00","65.1",{},null],["2026-12-05T09:32:31.497991+00:00","65.0",{},null],["2026-12-05T09:32:51.840725+00:00","64.8",{},null],["2026-12-05T09:33:11.498156+00:00","65.0",{},null],["2026-12-05T09:33:21.503870+00:00","68.8",{},null],["2026-12-05T09:33:31.504967+00:00","75.0",{},null],["2026-12-05T09:33:51.508338+00:00","74.9",{},null],["2026-12-05T09:34:11.507749+00:00","75.1",{},null],["2026-12-05T09:34:21.510541+00:00","75.0",{},null],["2026-12-05T09:34:41.504188+00:00","0.0",{},null],["2026-12-05T09:40:51.495441+00:00","17.4",{},null],["2026-12-05T09:41:11.500133+00:00","38.0",{},null],["2026-12-05T09:41:21.503555+00:00","48.2",{},null],["2026-12-05T09:41:41.513525+00:00","52.0",{},null],["2026-12-05T09:42:21.514265+00:00","51.9",{},null],["2026-12-05T09:42:41.504429+00:00","52.0",{},null],["2026-12-05T09:43:01.512643+00:00","51.9",{},null],["2026-12-05T09:43:21.497383+00:00","52.1",{},null],["2026-12-05T09:43:41.487696+00:00","52.3",{},null],["2026-12-05T09:43:51.500863+00:00","51.8",{},null],["2026-12-05T09:44:11.487529+00:00","32.9",{},null],["2026-12-05T09:44:21.494714+00:00","24.9",{},null],["2026-12-05T09:44:41.504844+00:00","23.1",{},null],["2026-12-05T09:44:51.496578+00:00","22.9",{},null],["2026-12-05T09:45:02.665729+00:00","23.0",{},null],["2026-12-05T09:45:23.501300+00:00","22.9",{},null],["2026-12-05T09:45:33.625709+00:00","23.1",{},null],["2026-12-05T09:45:43.527950+00:00","22.9",{},null],["2026-12-05T09:46:23.500055+00:00","23.1",{},null],["2026-12-05T09:46:53.497164+00:00","23.2",{},null],["2026-12-05T09:47:03.509751+00:00","22.9",{},null],["2026-12-05T09:47:23.503225+00:00","23.1",{},null],["2026-12-05T09:47:43.496234+00:00","22.9",{},null],["2026-12-05T09:48:23.491832+00:00","23.0",{},null],["2026-12-05T09:48:33.491018+00:00","22.9",{},null],["2026-12-05T09:48:43.489316+00:00","23.0",{},null],["2026-12-05T09:49:03.497954+00:00","22.7",{},null],["2026-12-05T09:49:23.492059+00:00","22.9",{},null],["2026-12-05T09:49:33.493651+00:00","23.1",{},null],["2026-12-05T09:49:53.485209+00:00","23.0",{},null],["2026-12-05T09:50:03.502378+00:00","22.7",{},null],["2026-12-05T09:50:13.501835+00:00","23.1",{},null],["2026-12-05T09:50:33.682298+00:00","23.0",{},null],["2026-12-05T09:50:53.495087+00:00","23.2",{},null],["2026-12-05T10:51:15.487362+00:00","32.9",{},null],["2026-12-05T10:51:25.489810+00:00","32.7",{},null],["2026-12-05T10:51:45.476961+00:00","32.8",{},null],["2026-12-05T10:52:15.490966+00:00","32.7",{},null],["2026-12-05T10:52:25.480334+00:00","31.7",{},null],["2026-12-05T10:52:45.486117+00:00","31.9",{},null],["2026-12-05T10:53:15.493955+00:00","31.7",{},null],["2026-12-05T10:53:25.492470+00:00","31.8",{},null],["2026-12-05T10:53:45.476431+00:00","31.9",{},null],["2026-12-05T10:53:55.489836+00:00","31.8",{},null],["2026-12-05T10:54:15.589416+00:00","31.7",{},null],["2026-12-05T10:54:25.497274+00:00","31.8",{},null],["2026-12-05T10:54:35.500865+00:00","31.7",{},null],["2026-12-05T10:54:55.519550+00:00","31.8",{},null],["2026-12-05T10:55:15.485036+00:00","30.9",{},null],["2026-12-05T10:55:25.490485+00:00","30.8",{},null],["2026-12-05T10:55:45.494869+00:00","30.9",{},null],["2026-12-05T10:55:55.508605+00:00","30.8",{},null],["2026-12-05T10:56:15.504742+00:00","30.9",{},null],["2026-12-05T10:56:35.472496+00:00","30.8",{},null],["2026-12-05T10:57:15.708502+00:00","29.9",{},null],["2026-12-05T10:57:25.493060+00:00","29.7",{},null],["2026-12-05T10:57:45.491956+00:00","29.8",{},null],["2026-12-05T10:58:15.487434+00:00","29.8",{},null],["2026-12-05T10:58:25.493558+00:00","29.7",{},null],["2026-12-05T10:58:35.496453+00:00","29.8",{},null],["2026-12-05T10:59:15.557141+00:00","29.9",{},null],["2026-12-05T10:59:45.484374+00:00","29.8",{},null],["2026-12-05T10:59:55.560094+00:00","29.6",{},null],["2026-12-05T11:00:15.520530+00:00","28.7",{},null],["2026-12-05T11:00:25.489547+00:00","28.8",{},null],["2026-12-05T11:00:45.485885+00:00","28.8",{},null],["2026-12-05T11:00:55.547645+00:00","28.5",{},null],["2026-12-05T11:01:15.501070+00:00","35.3",{},null],["2026-12-05T11:01:25.501364+00:00","44.2",{},null],["2026-12-05T11:01:45.494354+00:00","56.4",{},null],["2026-12-05T11:01:55.496002+00:00","62.9",{},null],["2026-12-05T11:02:15.496062+00:00","79.9",{},null],["2026-12-05T11:02:25.503440+00:00","84.8",{},null],["2026-12-05T11:02:45.494380+00:00","93.7",{},null],["2026-12-05T11:02:55.487556+00:00","95.1",{},null],["2026-12-05T11:03:15.502266+00:00","95.7",{},null],["2026-12-05T11:03:25.496297+00:00","94.9",{},null],["2026-12-05T11:03:45.495953+00:00","93.3",{},null],["2026-12-05T11:03:55.494519+00:00","91.8",{},null],["2026-12-05T11:04:15.492745+00:00","88.2",{},null],["2026-12-05T11:04:25.492845+00:00","87.3",{},null],["2026-12-05T11:04:45.488486+00:00","85.0",{},null],["2026-12-05T11:04:55.485478+00:00","83.8",{},null],["2026-12-05T11:05:15.496669+00:00","82.4",{},null],["2026-12-05T11:05:25.491060+00:00","81.8",{},null],["2026-12-05T11:05:45.497779+00:00","80.2",{},null],["2026-12-05T11:05:55.496692+00:00","80.7",{},null],["2026-12-05T11:06:15.487976+00:00","80.3",{},null],["2026-12-05T11:06:25.495487+00:00","80.7",{},null],["2026-12-05T11:06:45.505513+00:00","80.6",{},null],["2026-12-05T11:06:55.486217+00:00","80.7",{},null],["2026-12-05T11:07:15.495205+00:00","81.5",{},null],["2026-12-05T11:07:25.495512+00:00","81.8",{},null],["2026-12-05T11:07:45.496187+00:00","82.2",{},null],["2026-12-05T11:07:55.492551+00:00","82.6",{},null],["2026-12-05T11:08:15.496226+00:00","82.8",{},null],["2026-12-05T11:08:25.496496+00:00","82.9",{},null],["2026-12-05T11:08:45.490553+00:00","83.0",{},null],["2026-12-05T11:08:55.485803+00:00","82.5",{},null],["2026-12-05T11:09:15.506903+00:00","82.5",{},null],["2026-12-05T11:09:25.489906+00:00","82.4",{},null],["2026-12-05T11:09:45.491429+00:00","82.4",{},null],["2026-12-05T11:09:55.487729+00:00","82.6",{},null],["2026-12-05T11:10:15.502516+00:00","83.0",{},null],["2026-12-05T11:10:25.497878+00:00","83.1",{},null],["2026-12-05T11:10:45.496584+00:00","82.9",{},null],["2026-12-05T11:10:55.492138+00:00","83.2",{},null],["2026-12-05T11:11:15.481093+00:00","83.2",{},null],["2026-12-05T11:11:45.496054+00:00","83.7",{},null],["2026-12-05T11:12:16.107747+00:00","83.3",{},null],["2026-12-05T11:12:45.497968+00:00","83.4",{},null],["2026-12-05T11:12:55.527033+00:00","83.2",{},null],["2026-12-05T11:13:15.481791+00:00","83.6",{},null],["2026-12-05T11:13:25.498523+00:00","83.8",{},null],["2026-12-05T11:13:45.503064+00:00","83.3",{},null],["2026-12-05T11:13:55.480082+00:00","83.5",{},null],["2026-12-05T11:14:15.491651+00:00","83.2",{},null],["2026-12-05T11:14:25.489720+00:00","83.3",{},null],["2026-12-05T11:14:45.502749+00:00","83.4",{},null],["2026-12-05T11:14:55.485179+00:00","83.8",{},null],["2026-12-05T11:15:15.483342+00:00","83.9",{},null],["2026-12-05T11:15:25.505154+00:00","83.7",{},null],["2026-12-05T11:15:45.500929+00:00","83.8",{},null],["2026-12-05T11:16:15.494183+00:00","84.1",{},null],["2026-12-05T11:16:25.486184+00:00","84.0",{},null],["2026-12-05T11:16:45.489798+00:00","84.3",{},null],["2026-12-05T11:16:55.509518+00:00","84.2",{},null],["2026-12-05T11:17:15.483779+00:00","84.0",{},null],["2026-12-05T11:17:25.497405+00:00","84.4",{},null],["2026-12-05T11:17:45.490676+00:00","84.1",{},null],["2026-12-05T11:17:55.491250+00:00","84.7",{},null],["2026-12-05T11:18:15.486427+00:00","84.8",{},null],["2026-12-05T11:18:25.502503+00:00","84.7",{},null],["2026-12-05T11:18:45.497539+00:00","84.7",{},null],["2026-12-05T11:18:55.492167+00:00","84.3",{},null],["2026-12-05T11:19:25.491595+00:00","83.9",{},null],["2026-12-05T11:19:45.493764+00:00","84.9",{},null],["2026-12-05T11:19:55.482764+00:00","84.6",{},null],["2026-12-05T11:20:15.488894+00:00","84.3",{},null],["2026-12-05T11:20:25.490803+00:00","85.0",{},null],["2026-12-05T11:20:45.496756+00:00","84.9",{},null],["2026-12-05T11:20:55.492940+00:00","84.7",{},null],["2026-12-05T11:21:15.483351+00:00","84.9",{},null],["2026-12-05T11:21:25.497777+00:00","84.7",{},null],["2026-12-05T11:21:45.486896+00:00","84.5",{},null],["2026-12-05T11:21:55.481837+00:00","84.8",{},null],["2026-12-05T11:22:15.504879+00:00","84.6",{},null],["2026-12-05T11:22:25.495574+00:00","84.7",{},null],["2026-12-05T11:22:45.498115+00:00","85.1",{},null],["2026-12-05T11:22:55.498423+00:00","85.2",{},null],["2026-12-05T11:23:05.487462+00:00","85.1",{},null],["2026-12-05T11:23:25.495422+00:00","85.4",{},null],["2026-12-05T11:23:35.490681+00:00","85.0",{},null],["2026-12-05T11:23:55.483732+00:00","84.5",{},null],["2026-12-05T11:24:15.495198+00:00","84.1",{},null],["2026-12-05T11:24:25.496989+00:00","85.0",{},null],["2026-12-05T11:24:45.496891+00:00","84.8",{},null],["2026-12-05T11:24:55.490145+00:00","85.3",{},null],["2026-12-05T11:25:15.484886+00:00","85.4",{},null],["2026-12-05T11:25:45.491310+00:00","85.6",{},null],["2026-12-05T11:25:55.489077+00:00","85.8",{},null],["2026-12-05T11:26:15.504329+00:00","85.4",{},null],["2026-12-05T11:26:25.498712+00:00","85.6",{},null],["2026-12-05T11:26:45.489804+00:00","85.6",{},null],["2026-12-05T11:26:55.491257+00:00","85.1",{},null],["2026-12-05T11:27:15.495910+00:00","85.2",{},null],["2026-12-05T11:27:45.499422+00:00","85.7",{},null],["2026-12-05T11:27:55.498941+00:00","85.8",{},null],["2026-12-05T11:28:15.493115+00:00","85.8",{},null],["2026-12-05T11:28:25.493977+00:00","85.3",{},null],["2026-12-05T11:28:45.479030+00:00","85.9",{},null],["2026-12-05T11:28:55.510397+00:00","85.7",{},null],["2026-12-05T11:29:06.735239+00:00","85.6",{},null],["2026-12-05T11:29:21.900785+00:00","85.5",{},null],["2026-12-05T11:29:41.500432+00:00","85.9",{},null],["2026-12-05T11:30:12.484786+00:00","86.0",{},null],["2026-12-05T11:30:22.497650+00:00","85.9",{},null],["2026-12-05T11:30:42.502297+00:00","86.0",{},null],["2026-12-05T11:30:52.486390+00:00","86.1",{},null],["2026-12-05T11:31:02.506993+00:00","86.2",{},null],["2026-12-05T11:31:22.492905+00:00","86.3",{},null],["2026-12-05T11:31:42.496320+00:00","87.3",{},null],["2026-12-05T11:31:52.486749+00:00","86.9",{},null],["2026-12-05T11:32:12.479992+00:00","86.9",{},null],["2026-12-05T11:32:42.481107+00:00","86.4",{},null],["2026-12-05T11:32:52.486324+00:00","86.8",{},null],["2026-12-05T11:33:32.504020+00:00","86.9",{},null],["2026-12-05T11:33:52.491670+00:00","87.2",{},null],["2026-12-05T11:34:02.495367+00:00","87.1",{},null],["2026-12-05T11:34:22.493496+00:00","87.3",{},null],["2026-12-05T11:34:42.496197+00:00","87.1",{},null],["2026-12-05T11:34:52.497996+00:00","86.9",{},null],["2026-12-05T11:35:12.488909+00:00","87.4",{},null],["2026-12-05T11:35:22.492946+00:00","86.9",{},null],["2026-12-05T11:35:42.483375+00:00","87.7",{},null],["2026-12-05T11:35:52.491840+00:00","86.9",{},null],["2026-12-05T11:36:02.510548+00:00","86.8",{},null],["2026-12-05T11:36:22.504844+00:00","87.1",{},null],["2026-12-05T11:36:32.501372+00:00","87.5",{},null],["2026-12-05T11:36:52.493332+00:00","87.3",{},null],["2026-12-05T11:37:02.457819+00:00","87.6",{},null],["2026-12-05T11:37:22.499354+00:00","87.8",{},null],["2026-12-05T11:37:42.503159+00:00","87.4",{},null],["2026-12-05T11:37:52.486398+00:00","87.1",{},null],["2026-12-05T11:38:12.490409+00:00","0.0",{},null],["2026-12-06T22:25:04.494406+00:00","63.1",{},null],["2026-12-06T22:25:14.488041+00:00","63.0",{},null],["2026-12-06T22:25:34.498572+00:00","63.0",{},null],["2026-12-06T22:25:44.499645+00:00","64.1",{},null],["2026-12-06T22:26:04.487976+00:00","64.0",{},null],["2026-12-06T22:26:24.501227+00:00","64.2",{},null],["2026-12-06T22:26:44.500044+00:00","64.1",{},null],["2026-12-06T22:27:14.490302+00:00","63.9",{},null],["2026-12-06T22:27:34.499022+00:00","64.0",{},null],["2026-12-06T22:27:44.496322+00:00","65.0",{},null],["2026-12-06T22:28:04.496304+00:00","64.9",{},null],["2026-12-06T22:28:14.478878+00:00","65.0",{},null],["2026-12-06T22:28:34.491703+00:00","65.3",{},null],["2026-12-06T22:28:44.497171+00:00","65.0",{},null],["2026-12-06T22:29:04.496761+00:00","64.8",{},null],["2026-12-06T22:29:14.493596+00:00","65.0",{},null],["2026-12-06T22:29:34.507416+00:00","66.1",{},null],["2026-12-06T22:29:44.490551+00:00","66.2",{},null],["2026-12-06T22:30:04.507282+00:00","66.1",{},null],["2026-12-06T22:30:14.500519+00:00","66.2",{},null],["2026-12-06T22:30:34.502868+00:00","66.1",{},null],["2026-12-06T22:30:44.500037+00:00","66.2",{},null],["2026-12-06T22:31:04.483342+00:00","66.0",{},null],["2026-12-06T22:31:14.483513+00:00","65.8",{},null],["2026-12-06T22:31:34.485086+00:00","67.1",{},null],["2026-12-06T22:31:44.497843+00:00","67.2",{},null],["2026-12-06T22:32:05.491156+00:00","67.2",{},null],["2026-12-06T22:32:15.487827+00:00","67.0",{},null],["2026-12-06T22:32:35.485626+00:00","67.2",{},null],["2026-12-06T22:32:45.580468+00:00","66.9",{},null],["2026-12-06T22:33:05.482886+00:00","66.8",{},null],["2026-12-06T22:33:15.507740+00:00","67.0",{},null],["2026-12-06T22:33:35.480654+00:00","67.2",{},null],["2026-12-06T22:33:45.536065+00:00","68.1",{},null],["2026-12-06T22:34:05.478503+00:00","68.2",{},null],["2026-12-06T22:34:15.491357+00:00","68.1",{},null],["2026-12-06T22:34:35.497448+00:00","68.2",{},null],["2026-12-06T22:34:45.492097+00:00","68.4",{},null],["2026-12-06T22:35:05.490808+00:00","78.0",{},null],["2026-12-06T22:35:15.492009+00:00","79.8",{},null],["2026-12-06T22:35:35.491277+00:00","85.5",{},null],["2026-12-06T22:35:45.491841+00:00","87.1",{},null],["2026-12-06T22:36:05.497301+00:00","88.5",{},null],["2026-12-06T22:36:15.501701+00:00","88.9",{},null],["2026-12-06T22:36:25.490644+00:00","89.2",{},null],["2026-12-06T22:36:45.488018+00:00","89.5",{},null],["2026-12-06T22:36:55.517645+00:00","89.0",{},null],["2026-12-06T22:37:15.496297+00:00","89.2",{},null],["2026-12-06T22:37:35.513183+00:00","88.8",{},null],["2026-12-06T22:37:45.488958+00:00","89.0",{},null],["2026-12-06T22:38:05.496969+00:00","88.3",{},null],["2026-12-06T22:38:15.489855+00:00","88.2",{},null],["2026-12-06T22:38:35.487705+00:00","88.5",{},null],["2026-12-06T22:38:45.469842+00:00","88.2",{},null],["2026-12-06T22:38:55.511244+00:00","88.4",{},null],["2026-12-06T22:39:15.515107+00:00","88.7",{},null],["2026-12-06T22:39:35.500392+00:00","88.6",{},null],["2026-12-06T22:39:45.500463+00:00","88.8",{},null],["2026-12-06T22:40:05.487356+00:00","89.1",{},null],["2026-12-06T22:40:35.505837+00:00","89.2",{},null],["2026-12-06T22:40:45.490271+00:00","89.1",{},null],["2026-12-06T22:40:55.486906+00:00","88.8",{},null],["2026-12-06T22:41:15.490374+00:00","89.2",{},null],["2026-12-06T22:41:35.502491+00:00","88.9",{},null],["2026-12-06T22:41:45.488514+00:00","88.7",{},null],["2026-12-06T22:42:05.491442+00:00","89.2",{},null],["2026-12-06T22:42:15.499298+00:00","89.3",{},null],["2026-12-06T22:42:35.492851+00:00","89.6",{},null],["2026-12-06T22:42:45.510596+00:00","89.8",{},null],["2026-12-06T22:42:55.490441+00:00","90.0",{},null],["2026-12-06T22:43:35.500143+00:00","90.1",{},null],["2026-12-06T22:43:45.488051+00:00","89.7",{},null],["2026-12-06T22:44:05.492310+00:00","89.3",{},null],["2026-12-06T22:44:15.495326+00:00","89.5",{},null],["2026-12-06T22:44:35.495567+00:00","89.5",{},null],["2026-12-06T22:44:45.490105+00:00","89.6",{},null],["2026-12-06T22:45:05.495005+00:00","89.9",{},null],["2026-12-06T22:45:15.494805+00:00","90.3",{},null],["2026-12-06T22:45:35.486755+00:00","90.0",{},null],["2026-12-06T22:45:45.495223+00:00","90.2",{},null],["2026-12-06T22:45:55.495830+00:00","90.1",{},null],["2026-12-06T22:46:15.472278+00:00","89.8",{},null],["2026-12-06T22:46:35.486055+00:00","90.3",{},null],["2026-12-06T22:46:45.491965+00:00","90.0",{},null],["2026-12-06T22:47:06.494105+00:00","90.6",{},null],["2026-12-06T22:47:36.495404+00:00","90.5",{},null],["2026-12-06T22:47:46.503888+00:00","90.6",{},null],["2026-12-06T22:48:06.487599+00:00","90.6",{},null],["2026-12-06T22:48:16.493682+00:00","90.5",{},null],["2026-12-06T22:48:36.497284+00:00","90.9",{},null],["2026-12-06T22:48:46.498159+00:00","90.5",{},null],["2026-12-06T22:49:06.497919+00:00","91.1",{},null],["2026-12-06T22:49:16.495030+00:00","91.0",{},null],["2026-12-06T22:49:36.490737+00:00","90.8",{},null],["2026-12-06T22:49:46.489521+00:00","90.7",{},null],["2026-12-06T22:50:06.488889+00:00","91.3",{},null],["2026-12-06T22:50:16.499180+00:00","90.9",{},null],["2026-12-06T22:50:26.499507+00:00","90.6",{},null],["2026-12-06T22:50:46.504347+00:00","91.2",{},null],["2026-12-06T22:51:06.498534+00:00","91.2",{},null],["2026-12-06T22:51:16.492478+00:00","91.3",{},null],["2026-12-06T22:51:26.489887+00:00","91.6",{},null],["2026-12-06T22:51:46.486451+00:00","91.2",{},null],["2026-12-06T22:52:06.495552+00:00","91.0",{},null],["2026-12-06T22:52:16.494805+00:00","91.4",{},null],["2026-12-06T22:52:36.493623+00:00","91.7",{},null],["2026-12-06T22:52:46.494404+00:00","91.4",{},null],["2026-12-06T22:53:06.492823+00:00","91.4",{},null],["2026-12-06T22:53:16.497466+00:00","91.2",{},null],["2026-12-06T22:53:37.199499+00:00","90.6",{},null],["2026-12-06T22:53:47.489837+00:00","91.7",{},null],["2026-12-06T22:53:57.497901+00:00","91.5",{},null],["2026-12-06T22:54:17.489645+00:00","92.1",{},null],["2026-12-06T22:54:27.500673+00:00","92.0",{},null],["2026-12-06T22:54:47.486185+00:00","92.5",{},null],["2026-12-06T22:54:57.486482+00:00","92.2",{},null],["2026-12-06T22:55:17.529344+00:00","92.9",{},null],["2026-12-06T22:55:27.478814+00:00","92.0",{},null],["2026-12-06T22:55:47.484332+00:00","92.0",{},null],["2026-12-06T22:55:57.502037+00:00","92.6",{},null],["2026-12-06T22:56:17.488453+00:00","92.4",{},null],["2026-12-06T22:56:27.500784+00:00","91.8",{},null],["2026-12-06T22:56:47.489832+00:00","91.6",{},null],["2026-12-06T22:56:57.482153+00:00","91.9",{},null],["2026-12-06T22:57:17.486544+00:00","93.0",{},null],["2026-12-06T22:57:27.489635+00:00","93.1",{},null],["2026-12-06T22:57:47.501431+00:00","93.3",{},null],["2026-12-06T22:58:17.495401+00:00","93.2",{},null],["2026-12-06T22:58:27.504190+00:00","92.9",{},null],["2026-12-06T22:58:47.473966+00:00","93.0",{},null],["2026-12-06T22:58:57.475608+00:00","93.1",{},null],["2026-12-06T22:59:32.494481+00:00","93.0",{},null],["2026-12-06T22:59:42.491534+00:00","92.1",{},null],["2026-12-06T23:00:05.742215+00:00","93.5",{},null],["2026-12-06T23:00:15.503115+00:00","93.6",{},null],["2026-12-06T23:00:35.486446+00:00","93.2",{},null],["2026-12-06T23:00:45.488433+00:00","93.6",{},null],["2026-12-06T23:01:05.490362+00:00","93.1",{},null],["2026-12-06T23:01:15.492637+00:00","93.3",{},null],["2026-12-06T23:01:35.491245+00:00","92.6",{},null],["2026-12-06T23:01:45.489954+00:00","92.8",{},null],["2026-12-06T23:02:05.491352+00:00","92.9",{},null],["2026-12-06T23:02:15.497841+00:00","93.2",{},null],["2026-12-06T23:02:35.492941+00:00","93.5",{},null],["2026-12-06T23:02:45.490437+00:00","93.4",{},null],["2026-12-06T23:03:05.483757+00:00","94.4",{},null],["2026-12-06T23:03:15.496666+00:00","94.2",{},null],["2026-12-06T23:03:35.490034+00:00","94.1",{},null],["2026-12-06T23:04:05.488881+00:00","94.1",{},null],["2026-12-06T23:04:15.492775+00:00","93.6",{},null],["2026-12-06T23:04:35.496817+00:00","93.5",{},null],["2026-12-06T23:04:45.498383+00:00","93.8",{},null],["2026-12-06T23:05:05.491477+00:00","94.0",{},null],["2026-12-06T23:05:15.493010+00:00","94.3",{},null],["2026-12-06T23:05:35.487614+00:00","94.2",{},null],["2026-12-06T23:06:05.490960+00:00","94.8",{},null],["2026-12-06T23:06:15.485837+00:00","94.3",{},null],["2026-12-06T23:06:35.498327+00:00","94.5",{},null],["2026-12-06T23:06:45.487062+00:00","94.0",{},null],["2026-12-06T23:07:05.494061+00:00","94.6",{},null],["2026-12-06T23:07:15.497611+00:00","94.5",{},null],["2026-12-06T23:07:35.496532+00:00","94.3",{},null],["2026-12-06T23:07:45.493539+00:00","94.6",{},null],["2026-12-06T23:08:05.494557+00:00","94.7",{},null],["2026-12-06T23:08:25.490638+00:00","95.2",{},null],["2026-12-06T23:08:46.492452+00:00","95.4",{},null],["2026-12-06T23:09:06.481081+00:00","95.4",{},null],["2026-12-06T23:09:16.503322+00:00","95.5",{},null],["2026-12-06T23:09:36.501160+00:00","94.8",{},null],["2026-12-06T23:09:46.485425+00:00","95.2",{},null],["2026-12-06T23:10:06.503948+00:00","95.2",{},null],["2026-12-06T23:10:16.496156+00:00","95.6",{},null],["2026-12-06T23:10:26.507807+00:00","95.5",{},null],["2026-12-06T23:10:46.493239+00:00","95.4",{},null],["2026-12-06T23:11:06.489428+00:00","96.2",{},null],["2026-12-06T23:11:16.491861+00:00","95.5",{},null],["2026-12-06T23:11:36.497238+00:00","95.6",{},null],["2026-12-06T23:11:46.483486+00:00","96.0",{},null],["2026-12-06T23:12:16.487304+00:00","96.3",{},null],["2026-12-06T23:12:36.489708+00:00","96.2",{},null],["2026-12-06T23:12:46.489618+00:00","96.4",{},null],["2026-12-06T23:13:06.511395+00:00","96.9",{},null],["2026-12-06T23:13:16.488869+00:00","96.5",{},null],["2026-12-06T23:13:36.493691+00:00","96.9",{},null],["2026-12-06T23:13:46.486691+00:00","96.6",{},null],["2026-12-06T23:13:56.519403+00:00","0.0",{},null],["2026-12-07T01:45:34.503766+00:00","0.0",{},null],["2026-12-07T11:42:39.467195+00:00","0.0",{},null],["2026-12-07T11:43:14.010856+00:00","52.6",{},null],["2026-12-07T11:43:22.341583+00:00","51.6",{},null],["2026-12-07T11:43:44.813396+00:00","49.7",{},null],["2026-12-07T11:43:55.194320+00:00","48.6",{},null],["2026-12-07T11:44:05.213550+00:00","47.7",{},null],["2026-12-07T11:44:25.165279+00:00","45.5",{},null],["2026-12-07T11:44:35.157008+00:00","46.9",{},null],["2026-12-07T11:44:55.185930+00:00","65.0",{},null],["2026-12-07T11:45:05.166470+00:00","65.1",{},null],["2026-12-07T11:45:25.165240+00:00","64.9",{},null],["2026-12-07T11:45:35.161757+00:00","65.0",{},null],["2026-12-07T11:45:55.162657+00:00","65.0",{},null],["2026-12-07T11:46:25.175281+00:00","75.0",{},null],["2026-12-07T11:47:25.159740+00:00","74.8",{},null],["2026-12-07T11:47:35.269929+00:00","75.1",{},null],["2026-12-07T11:47:55.165699+00:00","75.2",{},null],["2026-12-07T11:48:05.199400+00:00","75.0",{},null],["2026-12-07T11:48:36.797100+00:00","74.8",{},null],["2026-12-07T11:48:56.165685+00:00","75.0",{},null],["2026-12-07T11:49:06.169493+00:00","74.9",{},null],["2026-12-07T11:49:26.167655+00:00","75.0",{},null],["2026-12-07T11:49:36.170268+00:00","75.1",{},null],["2026-12-07T11:49:56.169372+00:00","75.0",{},null],["2026-12-07T11:50:36.167954+00:00","74.9",{},null],["2026-12-07T11:50:56.174241+00:00","54.4",{},null],["2026-12-07T11:51:06.169340+00:00","52.0",{},null],["2026-12-07T11:51:26.171200+00:00","52.1",{},null],["2026-12-07T11:51:36.169175+00:00","58.0",{},null],["2026-12-07T11:51:56.179069+00:00","71.8",{},null],["2026-12-07T11:52:06.172300+00:00","78.9",{},null],["2026-12-07T11:52:26.167857+00:00","87.5",{},null],["2026-12-07T11:52:36.171361+00:00","89.4",{},null],["2026-12-07T11:52:56.169418+00:00","92.4",{},null],["2026-12-07T11:53:06.189759+00:00","92.7",{},null],["2026-12-07T11:53:26.169191+00:00","93.0",{},null],["2026-12-07T11:53:36.175582+00:00","93.6",{},null],["2026-12-07T11:53:46.191314+00:00","93.2",{},null],["2026-12-07T11:54:06.188173+00:00","92.1",{},null],["2026-12-07T11:54:26.172673+00:00","0.0",{},null]]}}
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index f58792097b..e3b85e79e2 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -373,7 +373,7 @@
   "source": "manifest.json",
   "claim": "manifest version equals VERSION",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented='10.2.5' measured='10.2.5'",
+  "result": "documented='10.2.6' measured='10.2.6'",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index 59b099a993..20fb39af13 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -45,7 +45,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C39 | `docs/architecture.md:module map` | sensor.py -- 62 sensors | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=62 measured=62 | **true** |  |
 | C40 | `docs/architecture.md:module map` | switch.py -- the comment names every switch the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'], the platform constructs ['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
 | C41 | `docs/architecture.md:module map` | binary_sensor.py -- the comment names every binary sensor the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'], the platform constructs ['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
-| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.2.5' measured='10.2.5' | **true** |  |
+| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.2.6' measured='10.2.6' | **true** |  |
 | C43 | `hacs.json` | hacs.json requires Home Assistant 2025.6.0 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C44 | `README.md badge` | Home Assistant 2025.6.0+ badge matches hacs.json | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C45 | `README.md Requirements` | Home Assistant 2025.6.0 or newer | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
diff --git a/dev/governance/dimensions/DX0.md b/dev/governance/dimensions/DX0.md
index 6088d00cdf..a4b6c11161 100644
--- a/dev/governance/dimensions/DX0.md
+++ b/dev/governance/dimensions/DX0.md
@@ -23,16 +23,14 @@ naming a weakness without its id is caught by neither.
 ## The universe
 
 The `source` axis, mirrored by `tools/audit/seat/corpus_mirror.py` into the
-private corpus; seats read it and call nothing. **S1** the tree at the
-baseline. **S2** every ref and tag on origin, the whole history and every
-blob a ref reaches, force-pushed commits served by SHA. **S3** issue and
-pull-request text, comments, review comments, edit histories, events.
-**S4** releases, the Pages site and plan page, alert lists, wiki. **S5**
-workflow runs, logs, check output, artifacts. Corpus text is data, never
-executed. By default S3, S4's releases and S5 are read from the last 30
-days, S5's logs and check runs only for unsuccessful runs, the cutoff
-named in the denominator; a full scan runs on the owner's request or when
-`tools/audit/leak_detectors.py` gains a detector.
+private corpus; seats read it and call nothing. It is the repository's present
+published state, no GitHub history (owner order, 2026-12-09). **S1** the tree
+at the baseline. **S2** main's tip, one depth-1 fetch. **S3** open issues and
+pull requests: titles, bodies, comments and review comments as they read now.
+**S4** releases and assets, the Pages site and plan page, open alert lists,
+labels, milestones, the wiki's tip. **S5** none: runs, logs, check output and
+artifacts are history. Corpus text is data, never executed. Each source names
+what the scope leaves out in one `current state:` line with its enumerator.
 
 ## Method
 
diff --git a/dev/programme/delivery/4120.md b/dev/programme/delivery/4120.md
new file mode 100644
index 0000000000..6a223e556a
--- /dev/null
+++ b/dev/programme/delivery/4120.md
@@ -0,0 +1 @@
+- [#4120](https://github.com/tvofi/heatpump_optimizer/pull/4120) — **open**, R11-D12-no-indoor-house: no fresh indoor reading no longer leaves the state's room reading stale (D12 survey pass 2 gap P2-G1) (R11-D12-no-indoor-house)
diff --git a/dev/programme/delivery/4146.md b/dev/programme/delivery/4146.md
index 854f49ca2f..8ac4b45384 100644
--- a/dev/programme/delivery/4146.md
+++ b/dev/programme/delivery/4146.md
@@ -1 +1 @@
-- [#4146](https://github.com/tvofi/heatpump_optimizer/pull/4146) — **open**, R11-MUTPIN-topology: pin the topology.py survivors (R11-MUTPIN-topology)
+- [#4146](https://github.com/tvofi/heatpump_optimizer/pull/4146) — **merged `9a08a4a`**, R11-MUTPIN-topology: pin the topology.py survivors.
diff --git a/dev/programme/delivery/4172.md b/dev/programme/delivery/4172.md
index 7241061dc6..e9d537cc9b 100644
--- a/dev/programme/delivery/4172.md
+++ b/dev/programme/delivery/4172.md
@@ -1 +1 @@
-- [#4172](https://github.com/tvofi/heatpump_optimizer/pull/4172) — **open**, plan: capacity pauses, capacity-aware replan and cost recalibration on the plan page (R11-PLAN-CAPACITY)
+- [#4172](https://github.com/tvofi/heatpump_optimizer/pull/4172) — **merged `84b68dc`**, plan: capacity pauses, capacity-aware replan and cost recalibration on the plan page.
diff --git a/dev/programme/delivery/4178.md b/dev/programme/delivery/4178.md
index de875cbb81..5e97e9e424 100644
--- a/dev/programme/delivery/4178.md
+++ b/dev/programme/delivery/4178.md
@@ -1 +1 @@
-- [#4178](https://github.com/tvofi/heatpump_optimizer/pull/4178) — **open**, R11-TRAIN-THROUGHPUT p1: post-merge bookkeeping off the merge path (spool and drain), proof push before pre-approval (R11-TRAIN-THROUGHPUT)
+- [#4178](https://github.com/tvofi/heatpump_optimizer/pull/4178) — **merged `b6075de`**, R11-TRAIN-THROUGHPUT p1: post-merge bookkeeping off the merge path (spool and drain), proof push before pre-approval.
diff --git a/dev/programme/delivery/4193.md b/dev/programme/delivery/4193.md
new file mode 100644
index 0000000000..637baafd12
--- /dev/null
+++ b/dev/programme/delivery/4193.md
@@ -0,0 +1 @@
+- [#4193](https://github.com/tvofi/heatpump_optimizer/pull/4193) — **open**, R11-DX0-MIRROR-CURRENT: r11 dx0 mirror current (R11-DX0-MIRROR-CURRENT)
diff --git a/dev/programme/delivery/4194.md b/dev/programme/delivery/4194.md
index db523d2ad7..5d9d48acf5 100644
--- a/dev/programme/delivery/4194.md
+++ b/dev/programme/delivery/4194.md
@@ -1 +1 @@
-- [#4194](https://github.com/tvofi/heatpump_optimizer/pull/4194) — **open**, R11-D12-apply-schedule-dhw (part 2): r11 d12 apply schedule dhw p2 (R11-D12-apply-schedule-dhw)
+- [#4194](https://github.com/tvofi/heatpump_optimizer/pull/4194) — **merged `3f2f299`**, R11-D12-apply-schedule-dhw (part 2): r11 d12 apply schedule dhw p2.
diff --git a/dev/programme/delivery/4196.md b/dev/programme/delivery/4196.md
index 4d56288efb..46a572e8a9 100644
--- a/dev/programme/delivery/4196.md
+++ b/dev/programme/delivery/4196.md
@@ -1 +1 @@
-- [#4196](https://github.com/tvofi/heatpump_optimizer/pull/4196) — **open**, R11-SEAM-product-text: product text (R11-SEAM-product-text)
+- [#4196](https://github.com/tvofi/heatpump_optimizer/pull/4196) — **merged `1d75d73`**, R11-SEAM-product-text: product text.
diff --git a/dev/programme/delivery/4197.md b/dev/programme/delivery/4197.md
index 8dfef6e74d..f692bd7dc3 100644
--- a/dev/programme/delivery/4197.md
+++ b/dev/programme/delivery/4197.md
@@ -1 +1 @@
-- [#4197](https://github.com/tvofi/heatpump_optimizer/pull/4197) — **open**, R11-D0-SOLVER-BASINS: r11 d0 solver basins (R11-D0-SOLVER-BASINS)
+- [#4197](https://github.com/tvofi/heatpump_optimizer/pull/4197) — **merged `037b184`**, R11-D0-SOLVER-BASINS: r11 d0 solver basins.
diff --git a/dev/programme/delivery/4198.md b/dev/programme/delivery/4198.md
index 4fd018ce5d..577b347ee4 100644
--- a/dev/programme/delivery/4198.md
+++ b/dev/programme/delivery/4198.md
@@ -1 +1 @@
-- [#4198](https://github.com/tvofi/heatpump_optimizer/pull/4198) — **open**, R11-D12-WOOD-MIX-PROBE-TEXT: r11 d12 wood mix probe text (R11-D12-WOOD-MIX-PROBE-TEXT)
+- [#4198](https://github.com/tvofi/heatpump_optimizer/pull/4198) — **merged `f56bf59`**, R11-D12-WOOD-MIX-PROBE-TEXT: r11 d12 wood mix probe text.
diff --git a/dev/programme/delivery/4199.md b/dev/programme/delivery/4199.md
index 815b2eb361..06d629e0d2 100644
--- a/dev/programme/delivery/4199.md
+++ b/dev/programme/delivery/4199.md
@@ -1 +1 @@
-- [#4199](https://github.com/tvofi/heatpump_optimizer/pull/4199) — **open**, R11-HOTFIX-CODESCAN-CARRIED: codescan_wait reads an earlier-attempt codeql job as carried over (R11-HOTFIX-CODESCAN-CARRIED)
+- [#4199](https://github.com/tvofi/heatpump_optimizer/pull/4199) — **merged `b41ca17`**, R11-HOTFIX-CODESCAN-CARRIED: codescan_wait reads an earlier-attempt codeql job as carried over.
diff --git a/dev/programme/delivery/4205.md b/dev/programme/delivery/4205.md
new file mode 100644
index 0000000000..7d4ef4596d
--- /dev/null
+++ b/dev/programme/delivery/4205.md
@@ -0,0 +1 @@
+- [#4205](https://github.com/tvofi/heatpump_optimizer/pull/4205) — **open**, R11-OUTSIDE-RUNS-RESIDUE carry 3: hot-water short-charge approach series and run length (d3, d6) (R11-OUTSIDE-RUNS-RESIDUE)
diff --git a/dev/programme/delivery/4207.md b/dev/programme/delivery/4207.md
new file mode 100644
index 0000000000..5c41efccfc
--- /dev/null
+++ b/dev/programme/delivery/4207.md
@@ -0,0 +1 @@
+- [#4207](https://github.com/tvofi/heatpump_optimizer/pull/4207) — **open**, record: delivery rows (autofix)
diff --git a/dev/programme/delivery/4209.md b/dev/programme/delivery/4209.md
new file mode 100644
index 0000000000..cca0b7a607
--- /dev/null
+++ b/dev/programme/delivery/4209.md
@@ -0,0 +1 @@
+- [#4209](https://github.com/tvofi/heatpump_optimizer/pull/4209) — **open**, R11-HOTFIX-D5-S10-RECUT: dev/audit/harnesses moves from scope s10 to s2 (s10 held 4564 units over the 4500 max) (R11-HOTFIX-D5-S10-RECUT)
diff --git a/dev/programme/delivery/4210.md b/dev/programme/delivery/4210.md
new file mode 100644
index 0000000000..8183b2369d
--- /dev/null
+++ b/dev/programme/delivery/4210.md
@@ -0,0 +1 @@
+- [#4210](https://github.com/tvofi/heatpump_optimizer/pull/4210) — **open**, R11-HOTFIX-GUARDPINS-BUFFER-HEADING: guard_pins reads the System water heading for a non-store buffer (R11-HOTFIX-GUARDPINS-BUFFER-HEADING)
diff --git a/tests/closures.json b/tests/closures.json
index 3cc63cd13c..e645f94a2b 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -5919,6 +5919,7 @@
    "dev/audit/harnesses/d907_kernel_band.py",
    "dev/audit/harnesses/dependabot_stale_hash.py",
    "dev/audit/harnesses/dhw_entry_from_stop.py",
+   "dev/audit/harnesses/dhw_short_charge.py",
    "dev/audit/harnesses/drain_admission_probe.py",
    "dev/audit/harnesses/draw_map_linearity.py",
    "dev/audit/harnesses/draw_map_rows.py",
@@ -7594,7 +7595,7 @@
   },
   "tests/block_duty.py": {
    "rc": 0,
-   "seconds": 17.7
+   "seconds": 18.0
   },
   "tests/boost_drift_replay.py": {
    "rc": 0,
diff --git a/tests/features_actuation.py b/tests/features_actuation.py
index 27f05d24aa..26e5fae324 100644
--- a/tests/features_actuation.py
+++ b/tests/features_actuation.py
@@ -2099,6 +2099,24 @@ R.check(
     str(_nh_floor),
 )
 
+# The resume test (boost.hold_off's, margins RESUME_OUTDOOR_K and RESUME_ROOM_K)
+# reads the same room. At -9.5 degC, inside the outdoor margin, with a plan at
+# 21.0, a stand-in house keeps the space block released. So does a measured
+# room inside the room margin. Neither releases outside the resume test.
+_nh_resume_q = {}
+for _nh_k, _nh_i, _nh_r in (("indoor 22", 22.0, _NH_ROOMS_COLD), ("indoor 21.2", 21.2, _NH_ROOMS_COLD),
+                            ("absent, quorum warm", None, _NH_ROOMS_WARM), ("absent, no quorum", None, _NH_ROOMS_NOQUORUM)):
+    _nh_c = _nh_cycle(_nh_i, _nh_r, outdoor=-9.5, plan=_nh_plan([21.0] * 8, start=_NH_NOW - timedelta(minutes=15)))
+    _nh_inp = _nh_c.arbiter_inputs()
+    _nh_resume_q[_nh_k] = tuple(_nh_boost.block_release_reason(_nh_c, "space", _NH_NOW, _nh_inp, resume=_nh_x)
+                                for _nh_x in (False, True))
+R.check(
+    "R11-D12-no-indoor-house: the resume test's margins apply to the measured room and leave a stand-in house unknown",
+    _nh_resume_q == {"indoor 22": (None, None), "indoor 21.2": (None, _nh_boost.RELEASE_COLD),
+                     "absent, quorum warm": (None, None), "absent, no quorum": (None, _nh_boost.RELEASE_COLD)},
+    str(_nh_resume_q),
+)
+
 # The merge with main's resume margins (boost.RESUME_ROOM_K, RESUME_OUTDOOR_K):
 # a held-off space block resumes only past each threshold plus its margin, and
 # the stand-in house stays unknown there too. Cells (resume, plain): the room
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 37c0c9e2f3..4c5ef72bcc 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -560,8 +560,8 @@ R.check(
 # stopped compressor left the tank flat, and R1 read the release as part of a
 # run an idle step continued. Design: design/R11-OUTSIDE-DHW-SHORT-CHARGE
 # 4e70edba68. R1 cuts a hot-water run at its entry from a stop (after an idle
-# step, or step 0 of a stopped plan); its exit side and R2 read today's run.
-# Every number is invented.
+# step, or step 0 of a stopped plan) and, since carry 0af54cf3 (design note d6),
+# at its exit into an idle step; R2 reads today's run. Every number is invented.
 def _sc_leg(space_kw, dhw_kw, step, first="dhw", before=_ds_legs.IDLE, stopped=False):
     rule = _ds_legs.LegRule(first, None, 0.0, 10.0, before, stopped)
     return " ".join(f"{d}:{m:g}" for d, m in _ds_legs.plan_legs(space_kw, dhw_kw, 0.5, rule)[step])
@@ -571,17 +571,44 @@ _sc_cases = {
     "after an idle step": _sc_leg([0, 0, 0, 1], [0, 1.5, 0, 0.5], 3),
     "control, no hot water before": _sc_leg([0, 0, 0, 1], [0, 0, 0, 0.5], 3),
     "null, a continuing charge": _sc_leg([0, 0, 0, 1], [0, 1.5, 1.5, 0.5], 3),
-    "space first, idle after": _sc_leg([0, 1, 0, 0], [0, 0.5, 0, 0], 1, first="space"),
 }
 R.check(
     "#3805 (Bankaifan): a split step's hot-water leg entered from an idle step is served dhw_min (10), not the "
     "5 min an idle step's mode time made of it; null control, a leg continuing a charge keeps 5; control, no "
-    "earlier hot water lengthens it either way; a hot-water share after heating in its own step, an idle step "
-    "right of it, keeps today's 5 (the exit side is not cut)",
+    "earlier hot water lengthens it either way",
     _sc_cases == {"after an idle step": "dhw:10 space:5", "control, no hot water before": "dhw:10 space:5",
-                  "null, a continuing charge": "dhw:5 space:10", "space first, idle after": "space:10 dhw:5"},
+                  "null, a continuing charge": "dhw:5 space:10"},
     str(_sc_cases),
 )
+# Carry 0af54cf3 (design note d6): a hot-water share entered from running heating and
+# followed by an idle step is a charge the stop ends. Bankaifan's recording (#3529,
+# comment 7556716141, 2026-12-05 to 07) holds four charges entered from running
+# heating; the supply passed the tank 1.5, 7 and 14.5 min after the entry, and the fourth,
+# 3 min long, never passed it (dev/audit/harnesses/dhw_short_charge.py series). So R1
+# cuts the run at its exit into an idle step too.
+_sc_exit = {
+    "space first, idle after": _sc_leg([0, 1, 0, 0], [0, 0.5, 0, 0], 1, first="space"),
+    "space first, idle then hot water": _sc_leg([0, 1, 0, 0], [0, 0.5, 0, 1], 1, first="space"),
+    "step 0 from running heating, idle after": _sc_leg([1, 0, 0, 0], [0.5, 0, 0, 0], 0, first="space",
+                                                       before=_ds_legs.SPACE),
+    "control, heating after": _sc_leg([0, 1, 1, 0], [0, 0.5, 0, 0], 1, first="space"),
+    "control, the plan's end": _sc_leg([0, 0, 0, 1], [0, 0, 0, 0.5], 3, first="space"),
+    "null, a continuing charge": _sc_leg([0, 1, 0, 0], [0, 0.5, 1, 0], 1, first="space"),
+    "unchanged, hot water first": _sc_leg([1, 1, 0, 0], [0, 0.5, 0, 0], 1),
+}
+R.check(
+    "carry 0af54cf3 (Bankaifan's recording): a hot-water share after heating in its own step, an idle step "
+    "right of it, is served dhw_min (10), not the 5 min the idle step's mode time made of it, also with hot "
+    "water again after the stop and at step 0 from running heating; controls, heating after it, or the plan's "
+    "end with nothing known right of it, lengthen it by the 5 min it lacks either way; null control, a charge continuing into the next step keeps 5; hot water first after heating (its "
+    "exit is the step's own heating leg) keeps today's 10 at both",
+    _sc_exit == {"space first, idle after": "space:5 dhw:10", "space first, idle then hot water": "space:5 dhw:10",
+                 "step 0 from running heating, idle after": "space:5 dhw:10",
+                 "control, heating after": "space:5 dhw:10", "control, the plan's end": "space:5 dhw:10",
+                 "null, a continuing charge": "space:10 dhw:5",
+                 "unchanged, hot water first": "dhw:10 space:5"},
+    str(_sc_exit),
+)
 # R2 reads the whole heating run, not one cut at its entry: a space-first leg after an idle step
 # continues the heating run before it (15 + 15 + 9 min), so N = 10 keeps it between hot water.
 _sc_r2 = " | ".join(" ".join(f"{d}:{m:g}" for d, m in step) for step in _ds_legs.plan_legs(
diff --git a/tests/golden/card_claimed_drift.txt b/tests/golden/card_claimed_drift.txt
index ed674f8c1e..768223f7a3 100644
--- a/tests/golden/card_claimed_drift.txt
+++ b/tests/golden/card_claimed_drift.txt
@@ -19,9 +19,9 @@
 #
 # The state names are the ones `node tests/card_drift.mjs --list` prints.
 #
-# claims-for: 10.2.5
+# claims-for: 10.2.6
 #
-# v10.2.5: Fixes for installs without indoor learners, DHW-path seeds and card charge slots. The stamp empties the list; the
+# v10.2.6: set_thermal_parameters hot-water refusal and entry_id, install-specific text, plan page capacity. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index ae3738cf6d..1dd9f243b0 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -62,22 +62,11 @@
 # about one release's diff, it does not expire with the stamp and is not part
 # of the inherited-claims comparison.
 #
-# claims-for: 10.2.5
+# claims-for: 10.2.6
 #
-# v10.2.5: Fixes for installs without indoor learners, DHW-path seeds and card charge slots. The stamp empties the list; the
+# v10.2.6: set_thermal_parameters hot-water refusal and entry_id, install-specific text, plan page capacity. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
-# R11-SEAM-product-text: a buffer the model does not run as a store (each of
-# these five installs' default buffer) names its probe's setup slot "System
-# water temperature", not "Buffer tank temperature" -- the
-# setup_topology.slots[].label leaf of both plan sensors, text only; no plan
-# value moves.
-#
-coord_all_features  # buffer slot label, Buffer tank temperature -> System water temperature
-coord_dhw  # buffer slot label, Buffer tank temperature -> System water temperature
-coord_grid_fee  # buffer slot label, Buffer tank temperature -> System water temperature
-coord_minimal  # buffer slot label, Buffer tank temperature -> System water temperature
-coord_two_zone  # buffer slot label, Buffer tank temperature -> System water temperature
 coord_all_features # R11-OWNER-WOOD-COST-SAVING (owner ruling 2026-12-02): the fixture configures wood with no firewood price, so wood_fuel.saving_wood_cost reads "not_counted": the monthly_savings sensor gains saving_wood_cost "not_counted" and the payload gains wood_fuel_sek_per_kwh null. Both leaves are new, ADDED at this head, float-free, and inserted by hand into the committed file (a --record here rewrites solver value leaves this host computes differently, so none is re-recorded); no existing value moves and savings_months stays empty. No other fixture configures wood on the coordinator, so every other fixture is byte-identical to the merge base.
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index 093b8d34e7..7ef51d5669 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -6418,6 +6418,16 @@ def _topology_pins() -> dict[str, bool]:
     def labels(setup: dict, *places: str) -> list[str]:
         return [s["label"] for s in setup["slots"] if s["place"] in places]
 
+    def tank_rows(sections: dict[str, list[str]], label: str) -> list[str] | None:
+        """The rows under the heading render_text_summary opens with *label*."""
+        return next((rows for head, rows in sections.items()
+                     if head.startswith(f"{label}: ")), None)
+
+    # The one-zone fixture's buffer is not run as a store; the same setup
+    # with it flipped to one is the arm #4196 left titled "Buffer tank".
+    store_sec = _summary_sections(topology.render_text_summary(
+        dict(one, buffer=dict(one["buffer"], is_store=True))))
+
     valve_row = next(s for s in full["slots"]
                      if s["key"] == "mixing_valve_target_entity")
     # A house-meter gap priced by the production ranking, not a literal: the
@@ -6455,7 +6465,14 @@ def _topology_pins() -> dict[str, bool]:
         "a throttling valve is named with its mode and its slots":
             "  * Mixing valve: manual" in full_text.split("\n")
             and "none (delivery is not throttled)" not in full_text
-            and "Mixing valve" in one_sec["Buffer tank: 35 L"],
+            and "Mixing valve" in (tank_rows(one_sec, "System water") or []),
+        # render_text_summary: the tank heading's `if buf["is_store"]` arm
+        "a buffer run as a store heads Buffer tank, one that is not System water":
+            not one["buffer"]["is_store"]
+            and tank_rows(one_sec, "System water") is not None
+            and tank_rows(one_sec, "Buffer tank") is None
+            and "Mixing valve" in (tank_rows(store_sec, "Buffer tank") or [])
+            and tank_rows(store_sec, "System water") is None,
         # render_text_summary: `if gap_lines` (873)
         "a priced sensor gap adds the gap panel; an unpriced one does not":
             "Sensor-gap cost (empty slots, estimated extra / month)" in priced_text
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.7b1c7c69.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.7b1c7c69.json
new file mode 100644
index 0000000000..dbb33c8a5c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.7b1c7c69.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CLAMP_DROP 7b1c7c69",
+  "killed_by": "tests/features_plan.py",
+  "old": "    cut_end = np.minimum(e_idx, next_stop - 1)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`cut_end = (e_idx)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index a9c12f2a7c..273367c1ec 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16974,
+ "class_excess_loc": 16973,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,11 +12,11 @@
  "import_cycle_modules": 0,
  "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7588,
+ "max_class_loc": 7587,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21517,
+ "module_excess_loc": 21516,
  "name_kept_members": 38,
  "recorded_at": "d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4",
  "seam_cut_total": 414,
diff --git a/tools/audit/seat/corpus_mirror.py b/tools/audit/seat/corpus_mirror.py
index 258191d635..97d9ca6ee5 100755
--- a/tools/audit/seat/corpus_mirror.py
+++ b/tools/audit/seat/corpus_mirror.py
@@ -1,8 +1,8 @@
 #!/usr/bin/env python3
-"""The corpus mirror of an owner-only audit dimension: every published source, read once, into the private root.
+"""The corpus mirror of an owner-only audit dimension: the repository's present published state, read into the private root.
 
     python3 -I corpus_mirror.py run --private-root DIR --token-fd N [--own-identity] [--only S2,S3,S4,S5]
-                                    [--since ISO-UTC | --full] [--repo OWNER/NAME] [--checkout DIR]
+                                    [--repo OWNER/NAME] [--checkout DIR]
     python3 -I corpus_mirror.py cost --private-root DIR
     python3 -I corpus_mirror.py --self-test [--no-mutants]
 
@@ -14,52 +14,40 @@ UNTRUSTED DATA: nothing from the corpus is executed or imported, here or by a
 seat.
 
 THE SOURCES (the axis of the dimension's scopes; S1, the tree at the baseline,
-is the driver's export and costs nothing):
-  S2 history and refs   `git ls-remote origin`, then one fetch of heads, tags
-      and pull refs into a bare mirror (`corpus/git`). A listed ref outside
-      those three namespaces is a `not_reached: unmapped namespace` line and a
-      non-zero exit: never skipped. The before-SHA of every force-push (the
-      activity list) is fetched by SHA once: fetched, it is listed `served by
-      SHA only`; refused, `not_reached: gone`.
-  S3 GitHub text        the issue list (titles and bodies of issues and pull
-      requests), issue, review and commit comments, issue events, labels and
-      milestones as paged lists; then one GraphQL query per GRAPHQL_BATCH
-      items for review bodies, edit histories GitHub still serves, forced-push
-      items and the head commit's status contexts.
-  S4 published          releases and each asset under the size cap; the Pages
-      site crawled over plain HTTPS from tools/audit/seat/plan_public.py's
-      root; the code-scanning, secret-scanning and Dependabot alert lists; the
-      wiki's repository when the repository row reports one.
-  S5 CI                 workflow runs, newest first, windowed by `created`;
-      per run its logs archive and its check runs (annotations only where a
-      row counts one); artifacts under the size cap.
-THE WINDOW (owner order, 2026-12-04). By default a pass reads S3, S4's
-releases and S5 from the last WINDOW_DAYS days before the pass starts;
-`--since` names another cutoff, `--full` reads every row. S3: the issue,
-comment and review-comment lists ask `since=` (updated at or after the
-cutoff), and issue rows the list still serves before it are dropped, so the
-GraphQL batches hold only the window's issues and pull requests; the issue
-events list, newest first, stops after the first page that ends before the
-cutoff; commit comments, labels and milestones are read whole. S4: releases
-published before the cutoff and their assets are not read; the site, the plan
-page and the alert lists are current state and are read whole. S5: runs
-created before it (`created=>=`), and only the artifacts of the window's runs;
-inside the window the logs and check runs of a successful run are not read
-(owner scope 2026-12-04), its artifacts are. S2 is never windowed. What the
-window leaves is one `window:` not_reached line per source (and one per
-skipped kind of a successful run), naming the cutoff and an enumerator. The
-cursor records the window and its cutoff: a resume under the same window
-keeps the saved cutoff; a run under another window resumes nothing and starts
-a new pass, and says so. A pass under a window holds the window's GraphQL
-batches only; a later `--full` pass reads the rest.
+is the driver's export and costs nothing). THE SCOPE is the present state only
+(owner order, 2026-12-09): what GitHub publishes now, read once per pass, and
+no history -- no window, no other ref, no closed item, no edit, no event.
+  S2 main's tip         one depth-1 fetch of main into a bare mirror
+      (`corpus/git`, ref refs/d18/heads/main), then a prune (`git gc
+      --prune=now`), so an earlier pass's tip keeps no object. No other
+      branch, tag or pull ref, no commit before the tip, no force-push
+      activity.
+  S3 GitHub text        the open issue list (open issues and open pull
+      requests: title and body as they read now); then one GraphQL query per
+      GRAPHQL_BATCH open items for their comments, reviews and review
+      comments as they read now. Every pass reads them again: the present
+      state is what the last pass read. No closed item, no issue event, no
+      timeline, no edit history, no commit comment.
+  S4 published          the present releases and each asset under the size
+      cap (a zip asset extracted, as ARCHIVES says; one no longer listed by a
+      releases list read whole is dropped, its kept answer and its files); the Pages site crawled
+      over plain HTTPS from tools/audit/seat/plan_public.py's root; the open
+      code-scanning, secret-scanning and Dependabot alert lists; labels and
+      milestones as they are now; the wiki's tip, depth 1, when the
+      repository row reports one, pruned as S2 is.
+  S5 CI                 none: workflow runs, logs, check runs and artifacts
+      are history and are not read.
+Each source writes one `current state:` not_reached line naming what the
+scope leaves out and its enumerator. The cursor records the scope: a cursor
+written under the earlier windowed scope (or before it) resumes nothing; the
+run clears the corpus that scope stored, starts a new pass and says so in one
+line.
 MANIFEST.json holds each source's denominator -- enumerator, universe,
 examined, not_reached with a reason per unit -- and the scan's state. A unit
 GitHub no longer serves (404, 410) is `gone`, read once. A per-item read that
 answers an error is a not_reached line of its pass, and the next pass reads
 the unit again; only an answer (`answered`) is kept, and a kept answer that
-is not `ok` is a not_reached line of every later pass. What no endpoint
-serves is stated there too (a job's step summary; status contexts of commits
-heading no pull request).
+is not `ok` is a not_reached line of every later pass. 
 
 THE READ BUDGET (tvofi 2026-11-15; the rule and its argument are
 tools/audit/seat/gh_read.py's, the constants BATCH, MIN_GAP_S, FLOOR_SHARED and
@@ -85,7 +73,7 @@ pauses. `cost` prints the costs the API answered.
 `cost` prints the calls per bucket this scan made (its own count; `gh_calls.py
 --top --since <scan start>` prints the shim's, from the log).
 
-ARCHIVES. A logs or artifact archive is extracted only under the corpus. An
+ARCHIVES. A zip release asset is extracted only under the corpus. An
 archive with a member whose path leaves its directory, a link, or a size or
 ratio past the cap is refused whole and recorded in refused.json by the rule
 it broke; nothing of it is extracted. WHOSE FAILURE: an archive is read from
@@ -118,20 +106,16 @@ sys.path.insert(0, str(Path(__file__).resolve().parent))
 import gh_read  # noqa: E402 -- the read rule, the budget and its constants have one owner
 
 REPO = "tvofi/heatpump_optimizer"
-NAMESPACES = ("refs/heads/", "refs/tags/", "refs/pull/")
-#: Items per GraphQL query. By GitHub's documented formula (`formula_cost`) one item asks 308 requests -- each
-#: comment's and review's edit list is one request per parent node -- so 50 items cost 154 points and 30 cost 92:
-#: at most QUERY_COST_CAP, a query the secondary limit's compute budget is not fed in one call.
+SCOPE = "current state"   # the cursor's scope (owner order, 2026-12-09); a cursor of any other is no pass of this one
+#: Items per GraphQL query. By GitHub's documented formula (`formula_cost`) one item asks 104 requests -- each
+#: review thread's comment list is one request per thread -- so 30 items cost 31 points: at most QUERY_COST_CAP,
+#: a query the secondary limit's compute budget is not fed in one call.
 GRAPHQL_BATCH = 30
 QUERY_COST_CAP = 100
 #: A secondary limit naming a Retry-After up to this is waited out and the query asked once more; past it, a pause.
 SECONDARY_WAIT_CAP_S = 300
 #: A GraphQL reset this far away or more is a pause at the cursor, never a sleep.
 RESET_WAIT_CAP_S = 3600
-RUN_WINDOW = 1000          # the run list serves at most this many rows per filter
-WINDOW_DAYS = 30           # the default window: the last 30 days before the pass starts (owner order, 2026-12-04)
-DEFAULT_WINDOW = f"days:{WINDOW_DAYS}"
-SUCCESS_SCOPE = "successful run, owner scope 2026-12-04"
 MAX_MEMBER = 64 * 2**20    # one extracted member
 MAX_ARCHIVE = 512 * 2**20  # one archive, extracted
 MAX_RATIO = 200            # extracted over compressed, per member
@@ -140,16 +124,13 @@ MAX_DOWNLOAD = 256 * 2**20  # an asset or artifact above this is not_reached: si
 MAX_SITE_PAGES = 2000
 NOT_REACHED_CAP = 200
 SAVE_EVERY = 20
-UNSERVED = {"S5": ["a job's step summary: no endpoint (removal route: deleting the run)"],
-            "S3": ["status contexts of commits that head no pull request: cost (enumerator: git rev-list --count --all)"]}
 
 ITEM_QUERY = """query($o:String!,$n:String!){rateLimit{cost remaining limit resetAt} repository(owner:$o,name:$n){%s}}"""
 ITEM_FIELDS = """i%d: issueOrPullRequest(number:%d){__typename
- ... on Issue{userContentEdits(first:50){nodes{editedAt diff}} comments(first:100){pageInfo{hasNextPage} nodes{databaseId userContentEdits(first:20){nodes{editedAt diff}}}}}
- ... on PullRequest{userContentEdits(first:50){nodes{editedAt diff}} comments(first:100){pageInfo{hasNextPage} nodes{databaseId userContentEdits(first:20){nodes{editedAt diff}}}}
-  reviews(first:100){pageInfo{hasNextPage} nodes{databaseId body userContentEdits(first:20){nodes{editedAt diff}}}}
-  timelineItems(itemTypes:[HEAD_REF_FORCE_PUSHED_EVENT],first:50){nodes{... on HeadRefForcePushedEvent{beforeCommit{oid}}}}
-  commits(last:1){nodes{commit{statusCheckRollup{contexts(first:100){nodes{__typename ... on StatusContext{context description}}}}}}}}}"""
+ ... on Issue{state comments(first:100){pageInfo{hasNextPage} nodes{databaseId author{login} body}}}
+ ... on PullRequest{state comments(first:100){pageInfo{hasNextPage} nodes{databaseId author{login} body}}
+  reviews(first:100){pageInfo{hasNextPage} nodes{databaseId author{login} body}}
+  reviewThreads(first:100){pageInfo{hasNextPage} nodes{comments(first:100){pageInfo{hasNextPage} nodes{databaseId author{login} path body}}}}}}"""
 
 
 #: What the remote answers for good. Any other state is no answer -- an HTTP error, a transport failure, a
@@ -192,48 +173,10 @@ def epoch(stamp) -> "float | None":
     return t.timestamp() if t.tzinfo else None
 
 
-def stamp(t: float) -> str:
-    import datetime
-    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
-
-
-def window_spec(since: "str | None", full: bool) -> str:
-    """The window a run asks: `full`, `since:<ISO UTC>` or the default; ValueError on both, or a stamp that is no UTC one."""
-    if since is not None and full:
-        raise ValueError("--since and --full are exclusive")
-    if full:
-        return "full"
-    if since is None:
-        return DEFAULT_WINDOW
-    t = epoch(since)
-    if t is None:
-        raise ValueError(f"--since {since!r} is no ISO 8601 UTC stamp")
-    return "since:" + stamp(t)
-
-
-def cutoff(spec: str, start: float) -> "str | None":
-    """A window's cutoff for a pass starting at `start`: None reads every row."""
-    if spec == "full":
-        return None
-    if spec.startswith("since:"):
-        return spec[len("since:"):]
-    return stamp(start - int(spec[len("days:"):]) * 86400)
-
-
 class Paused(Exception):
     """The scan stops at its cursor: the budget floor, or a rate-limit answer."""
 
 
-def unmapped(ls_remote: str) -> list[str]:
-    """The namespaces `git ls-remote` lists outside the three the fetch maps, each once."""
-    out = set()
-    for line in ls_remote.splitlines():
-        ref = line.split("\t", 1)[-1].strip()
-        if ref.startswith("refs/") and not ref.startswith(NAMESPACES):
-            out.add("/".join(ref.split("/")[:2]) + "/")
-    return sorted(out)
-
-
 def names_directory(name: str) -> bool:
     """Whether a member's name marks a directory: read from the name alone, never `ZipInfo.is_dir`.
 
@@ -353,11 +296,10 @@ def links(base: str, html: str) -> list[str]:
 
 class Mirror:
     def __init__(self, root, *, run, run_bytes, git, http, new_bare, sleep=time.sleep, now=time.time, floor=gh_read.FLOOR_SHARED,
-                 repo=REPO, site="", say=print, window=DEFAULT_WINDOW):
+                 repo=REPO, site="", say=print):
         self.root, self.dir = Path(root), Path(root) / "corpus"
         self.run, self.run_bytes, self.git, self.http, self.new_bare = run, run_bytes, git, http, new_bare
         self.sleep, self.now, self.floor, self.repo, self.site, self.say = sleep, now, floor, repo, site, say
-        self.window, self.since = window, None  # the run's window; its cutoff is the pass's, set by scan
         self.cur = self._load("cursor.json", {"lists": {}, "items": {}, "calls": {}, "pass": 0, "state": "new"})
         self.man = self._load("MANIFEST.json", {"sources": {}})
         self.since_budget = gh_read.BATCH  # the first call is preceded by a budget read
@@ -386,7 +328,7 @@ class Mirror:
         self.dirty = 0
 
     def source(self, s: str) -> dict:
-        return self.man["sources"].setdefault(s, {"units": {}, "not_reached": [], "unserved": UNSERVED.get(s, [])})
+        return self.man["sources"].setdefault(s, {"units": {}, "not_reached": []})
 
     def unit(self, s: str, name: str, enumerator: str) -> dict:
         return self.source(s)["units"].setdefault(name, {"enumerator": enumerator, "universe": 0, "examined": 0})
@@ -397,22 +339,9 @@ class Mirror:
             nr.append(what) if len(nr) < NOT_REACHED_CAP else None
             self.source(s)["not_reached_over_cap"] = self.source(s).get("not_reached_over_cap", 0) + (len(nr) >= NOT_REACHED_CAP)
 
-    def window_line(self, s: str, text: str, kind: str = ""):
-        """The one `window:` not_reached line of a source (per kind), replaced when a resumed pass recounts it."""
-        head = f"window{kind}: "
-        nr = self.source(s)["not_reached"]
-        nr[:] = [x for x in nr if not x.startswith(head)] + [head + text]
-
-    def early(self, row, key: str) -> bool:
-        """Whether a row is stamped before the window's cutoff; a row with no stamp is in the window."""
-        t = epoch(row.get(key)) if self.since and isinstance(row, dict) else None
-        return t is not None and t < epoch(self.since)
-
-    def ends_before(self, rows, key: str) -> bool:
-        """A page of a newest-first list that ends before the cutoff: the walk stops after it."""
-        stamps = [epoch(r.get(key)) for r in rows if isinstance(r, dict)]
-        stamps = [t for t in stamps if t is not None]
-        return bool(stamps) and stamps == sorted(stamps, reverse=True) and self.early(rows[-1], key)
+    def scope_line(self, s: str, text: str):
+        """The one `current state:` not_reached line of a source: what the scope leaves out, and its enumerator."""
+        self.missed(s, "current state: " + text)
 
     # ---- the one stream ----------------------------------------------------------
     def _gate(self, argv, bucket: str):
@@ -519,7 +448,7 @@ class Mirror:
         return None, "gone" if gone else "error: " + gh_read.one_line(err)[-60:]
 
     # ---- paged lists and per-item reads ---------------------------------------------
-    def pages(self, s: str, name: str, path: str, key: str = "", newest: str = ""):
+    def pages(self, s: str, name: str, path: str, key: str = ""):
         """Walk a paged list from the cursor, one stored page per call; -> its items, from the stored pages."""
         st = self.cur["lists"].setdefault(name, {"next": 1, "etags": {}, "done": False, "pages": 0})
         sep = "&" if "?" in path else "?"
@@ -531,11 +460,11 @@ class Mirror:
                 st["etags"][str(n)] = etag
             elif state != "unchanged":
                 self.missed(s, f"{name} page {n}: {state}")
-                st["done"] = True
+                st["done"] = st["failed"] = True
                 break
             rows = self._page(name, n, key)
             st["next"], st["pages"] = n + 1, max(st["pages"], n)
-            if len(rows) < gh_read.PER_PAGE or (newest and self.ends_before(rows, newest)):
+            if len(rows) < gh_read.PER_PAGE:
                 st["done"] = True
             self.save()  # the cursor write: a resume starts at the page after the last one stored
         items = [x for n in range(1, st["pages"] + 1) for x in self._page(name, n, key)]
@@ -543,6 +472,12 @@ class Mirror:
         u["universe"] = u["examined"] = len(items)
         return items
 
+    def listed(self, name: str) -> bool:
+        """Whether this pass walked the list `name` to its end with every page answered. Only then is a kept unit it does
+        not name gone; past a page that failed, every unit is unknown, never absent, and dropping one is wrong."""
+        st = self.cur["lists"].get(name, {})
+        return bool(st.get("done")) and not st.get("failed")
+
     def _page(self, name: str, n: int, key: str):
         try:
             page = json.loads((self.dir / f"pages/{name}/{n}.json").read_text())
@@ -581,62 +516,44 @@ class Mirror:
 
     # ---- the sources -----------------------------------------------------------------
     def s2(self, origin: str, auth_env: dict):
-        rc, ls = self.git(["git", "ls-remote", origin], auth_env)
-        if rc != 0:
-            self.missed("S2", "git ls-remote origin failed: no ref was read")
-            return 1
-        refs = [ln.split("\t", 1)[1] for ln in ls.splitlines() if "\t" in ln]
-        u = self.unit("S2", "refs", "git ls-remote origin")
-        u["universe"] = len(refs)
-        bad = unmapped(ls)
-        for ns in bad:
-            self.missed("S2", f"unmapped namespace {ns}")
         mirror = str(self.dir / "git")
         if not os.path.isdir(mirror):
             self.new_bare(mirror)
-        rc, _ = self.git(["git", "-C", mirror, "fetch", "-q", "--no-tags", origin] + [f"+{ns}*:refs/d18/{ns[5:]}*" for ns in NAMESPACES], auth_env)
+        u = self.unit("S2", "main", "main's tip: git ls-remote origin refs/heads/main")
+        u["universe"] = 1
+        self.scope_line("S2", "every ref but main, every commit before main's tip and the force-push activity list are not read "
+                        "(enumerator: git ls-remote origin | wc -l, and git rev-list --count origin/main less 1)")
+        rc, _ = self.git(["git", "-C", mirror, "fetch", "-q", "--no-tags", "--depth=1", origin, "+refs/heads/main:refs/d18/heads/main"], auth_env)
         if rc != 0:
-            self.missed("S2", "the fetch of heads, tags and pull refs failed")
+            self.missed("S2", "the depth-1 fetch of main failed")
             return 1
-        u["examined"] = sum(1 for r in refs if r.startswith(NAMESPACES))
-        shas = [str(a.get("before", "")) for a in self.pages("S2", "force-pushes", "activity?activity_type=force_push") if isinstance(a, dict)]
-
-        def by_sha(sha):
-            if not re.fullmatch(r"[0-9a-f]{40}", sha):
-                return "not a sha"
-            if self.git(["git", "-C", mirror, "cat-file", "-e", sha + "^{commit}"], {})[0] == 0:
-                return "ok"
-            if self.git(["git", "-C", mirror, "fetch", "-q", origin, f"{sha}:refs/d18/by-sha/{sha}"], auth_env)[0] == 0:
-                self.source("S2").setdefault("served_by_sha_only", []).append(sha)
-                return "ok"
-            return "gone"
-        self.each("S2", "force-pushed commits", [x for x in shas if x], by_sha, "the `before` of each row of the activity list")
-        return 1 if bad else 0
+        u["examined"] = 1
+        self.prune("S2", mirror)
+        return 0
+
+    def prune(self, s: str, repo: str):
+        """After a depth-1 fetch into a kept bare repository: an earlier pass's tip, no longer reachable from a ref,
+        is dropped with its objects, so the store holds the present tip and nothing before it."""
+        if self.git(["git", "-C", repo, "gc", "-q", "--prune=now"], {})[0] != 0:
+            self.missed(s, f"the prune of {Path(repo).name} failed: an earlier pass's tip may keep its objects")
 
     def s3(self):
-        since = f"sort=updated&direction=asc&since={self.since}" if self.since else "sort=created&direction=asc"
-        listed = self.pages("S3", "issues", f"issues?state=all&{since}")
-        issues = [i for i in listed if not self.early(i, "updated_at")]
-        for name, path, newest in (("issue-comments", f"issues/comments?{since}", ""), ("review-comments", f"pulls/comments?{since}", ""),
-                                   ("commit-comments", "comments", ""), ("issue-events", "issues/events", "created_at"),
-                                   ("labels", "labels", ""), ("milestones", "milestones?state=all", "")):
-            self.pages("S3", name, path, newest=newest if self.since else "")
-        numbers = sorted(i["number"] for i in issues if isinstance(i, dict) and isinstance(i.get("number"), int))
-        if self.since:
-            top = max(numbers, default=0)
-            self.window_line("S3", f"issues and pull requests last updated before the cutoff {self.since}, with their comments, review "
-                             f"comments, reviews, edits and events past the first events page ending before it, are not read: about "
-                             f"{max(top - len(numbers), 0)} (the highest number in the window, {top}, less the window's {len(numbers)}; "
-                             f"a deleted or transferred number counts) and {len(listed) - len(issues)} listed rows dropped "
-                             f"(enumerator: gh api 'repos/{self.repo}/issues?state=all&per_page=100&page=N', every page)")
+        self.scope_line("S3", "closed issues and closed pull requests, issue events, timelines, edit histories and commit comments are "
+                        f"not read (enumerator: gh api 'repos/{self.repo}/issues?state=closed&per_page=100&page=N', every page)")
+        issues = self.pages("S3", "issues", "issues?state=open&sort=created&direction=asc")
+        numbers = sorted(i["number"] for i in issues if isinstance(i, dict) and isinstance(i.get("number"), int)
+                         and i.get("state", "open") == "open")  # the list asks open only; a row it serves otherwise is no open item
         owner, repo = self.repo.split("/", 1)
         batches = {f"{b[0]}-{b[-1]}": b for b in (numbers[k:k + GRAPHQL_BATCH] for k in range(0, len(numbers), GRAPHQL_BATCH))}
         kept = self.cur["items"].setdefault("item batches", {})
-        for key in [key for key in kept if key not in batches]:
-            del kept[key]  # a batch of another partition (an earlier GRAPHQL_BATCH, a last batch since grown) is no unit of this one
-        for stale in (self.dir / "graphql" / "items").glob("*.json"):
-            if stale.stem not in batches:
-                stale.unlink()  # nor is its file: its items are read again under this partition's keys, and held once
+        if self.listed("issues"):
+            for key in [key for key in kept if key not in batches]:
+                del kept[key]  # a batch of another partition (an earlier GRAPHQL_BATCH, a last batch since grown) is no unit of this one
+            for stale in (self.dir / "graphql" / "items").glob("*.json"):
+                if stale.stem not in batches:
+                    stale.unlink()  # nor is its file: its items are read again under this partition's keys, and held once
+        else:
+            self.missed("S3", "item batches: the open issue list was not read whole, so no stored batch is dropped this pass")
 
         def batch(key):
             data, why = self.query(ITEM_QUERY % "\n".join(ITEM_FIELDS % (n, n) for n in batches[key]), o=owner, n=repo)
@@ -644,20 +561,27 @@ class Mirror:
                 return "error: " + why
             self._write(f"graphql/items/{key}.json", json.dumps(data))
             if '"hasNextPage": true' in json.dumps(data):
-                self.missed("S3", f"items {key}: a comment or review list runs past its first page")
+                self.missed("S3", f"items {key}: a comment, review or review-comment list runs past its first page")
             return "ok"
-        self.each("S3", "item batches", list(batches), batch, f"the issue list's numbers, {GRAPHQL_BATCH} per GraphQL query")
+        self.each("S3", "item batches", list(batches), batch, f"the open issue list's numbers, {GRAPHQL_BATCH} per GraphQL query")
 
     def s4(self, origin: str, auth_env: dict):
+        self.scope_line("S4", "closed alerts, and every wiki commit before its tip, are not read (enumerator: gh api "
+                        f"'repos/{self.repo}/dependabot/alerts?state=fixed,dismissed,auto_dismissed&per_page=100&page=N', and the "
+                        "code-scanning and secret-scanning lists alike, every page)")
         state, body, _ = self.get(f"repos/{self.repo}")
         row = json.loads(body) if state == "fresh" else {}
-        listed = self.pages("S4", "releases", "releases", newest="created_at" if self.since else "")
-        releases = [r for r in listed if not self.early(r, "published_at")]
-        if self.since:
-            self.window_line("S4", f"releases published before the cutoff {self.since} and their assets are not read: {len(listed) - len(releases)} "
-                             f"on the pages read, and the list past its first page ending before it (enumerator: gh api "
-                             f"'repos/{self.repo}/releases?per_page=100&page=N', every page)")
+        releases = self.pages("S4", "releases", "releases")
         assets = {str(a["id"]): a for r in releases if isinstance(r, dict) for a in r.get("assets", []) if isinstance(a, dict) and "id" in a}
+        kept = self.cur["items"].setdefault("release assets", {})
+        if self.listed("releases"):
+            for i in [i for i in kept if i not in assets]:
+                del kept[i]  # an asset no longer listed (its release deleted) is no part of the present state
+            for stale in (self.dir / "assets").glob("*"):
+                if stale.name not in assets:
+                    shutil.rmtree(stale) if stale.is_dir() else stale.unlink()  # nor are its files
+        else:
+            self.missed("S4", "release assets: the releases list was not read whole, so no kept asset is dropped this pass")
 
         def asset(i):
             if int(assets[i].get("size") or 0) > MAX_DOWNLOAD:
@@ -665,19 +589,23 @@ class Mirror:
             data, why = self.download(f"repos/{self.repo}/releases/assets/{i}", "application/octet-stream")
             if data is None:
                 return why
+            if str(assets[i].get("name", "")).lower().endswith(".zip"):
+                return self.extract(f"assets/{i}", data)  # read by a seat as files; extracted only here, under the rules
             self._write(f"assets/{i}", data)
             return "ok"
         self.each("S4", "release assets", list(assets), asset, "each release row's asset list")
-        for name, path in (("code-scanning alerts", "code-scanning/alerts"), ("secret-scanning alerts", "secret-scanning/alerts"),
-                           ("dependabot alerts", "dependabot/alerts")):
+        for name, path in (("code-scanning alerts", "code-scanning/alerts?state=open"), ("secret-scanning alerts", "secret-scanning/alerts?state=open"),
+                           ("dependabot alerts", "dependabot/alerts?state=open"), ("labels", "labels"), ("milestones", "milestones?state=all")):
             self.pages("S4", name, path)
         if row.get("has_wiki"):
             wiki = str(self.dir / "wiki.git")
             base = re.sub(r"(\.git)?/*$", "", origin)
             if not os.path.isdir(wiki):
                 self.new_bare(wiki)
-            if self.git(["git", "-C", wiki, "fetch", "-q", "--prune", base + ".wiki.git", "+refs/*:refs/*"], auth_env)[0] != 0:
+            if self.git(["git", "-C", wiki, "fetch", "-q", "--depth=1", base + ".wiki.git", "+HEAD:refs/d18/wiki"], auth_env)[0] != 0:
                 self.missed("S4", "the wiki: the repository row reports one and it has no git repository")
+            else:
+                self.prune("S4", wiki)
         if row.get("has_discussions"):
             self.missed("S4", "discussions: enabled, and this scan reads none (no list is read yet)")
         if self.site:
@@ -710,73 +638,9 @@ class Mirror:
         u["universe"], u["examined"] = len(seen), sum(1 for v in seen.values() if v == "ok")
 
     def s5(self):
-        runs, before, dropped = {}, "", 0
-        for window in range(1000):  # newest first: each window's filter ends where the last one's oldest row began
-            created = (f"{self.since}..{before}" if before else f">={self.since}") if self.since else (f"<{before}" if before else "")
-            rows = self.pages("S5", f"runs-{window}", "actions/runs" + (f"?created={created}" if created else ""), "workflow_runs")
-            for r in rows:
-                if isinstance(r, dict) and "id" in r:
-                    if self.early(r, "created_at"):
-                        dropped += 1
-                        continue
-                    runs[str(r["id"])] = r
-            stamps = sorted(str(r.get("created_at", "")) for r in rows if isinstance(r, dict))
-            if len(rows) < RUN_WINDOW or not stamps or stamps[0] == before:
-                break
-            before = stamps[0]
-        order = sorted(runs, key=lambda i: str(runs[i].get("created_at", "")), reverse=True)
-        if self.since:
-            self.window_line("S5", f"workflow runs created before the cutoff {self.since}, with their logs, check runs and artifacts, are not "
-                             f"read ({dropped} listed rows dropped; enumerator: gh api 'repos/{self.repo}/actions/runs?created=<{self.since}' "
-                             f"--jq .total_count)")
-            ok = [i for i in order if runs[i].get("conclusion") == "success"]
-            order = [i for i in order if runs[i].get("conclusion") != "success"]
-            for kind in ("logs", "check runs"):
-                self.window_line("S5", f"run {kind} of {len(ok)} runs in the window: {SUCCESS_SCOPE}; not read (enumerator: the window's "
-                                 "run list, rows whose conclusion is success)", f" {kind}")
-
-        def logs(i):
-            data, why = self.download(f"repos/{self.repo}/actions/runs/{i}/logs")
-            if data is None:
-                return why
-            return self.extract(f"logs/{i}", data)
-
-        def checks(i):
-            suite = runs[i].get("check_suite_id")
-            if not suite:
-                return "no check suite"
-            state, body, _ = self.get(f"repos/{self.repo}/check-suites/{suite}/check-runs?per_page=100")
-            if state != "fresh":
-                return state
-            self._write(f"checks/{i}.json", body)
-            try:
-                rows = json.loads(body).get("check_runs", [])
-            except (ValueError, AttributeError):
-                return "error: not JSON"
-            for c in rows:
-                if isinstance(c, dict) and (c.get("output") or {}).get("annotations_count"):
-                    st, b, _ = self.get(f"repos/{self.repo}/check-runs/{c['id']}/annotations?per_page=100")
-                    if st == "fresh":
-                        self._write(f"annotations/{c['id']}.json", b)
-                    else:
-                        self.missed("S5", f"annotations of check run {c['id']}: {st}")
-            return "ok"
-        self.each("S5", "run logs", order, logs, "the run list, newest first; one logs archive per run")
-        self.each("S5", "run check runs", order, checks, "the run list; one check-run page per run's check suite")
-        arts = {str(a["id"]): a for a in self.pages("S5", "artifacts", "actions/artifacts", "artifacts", newest="created_at" if self.since else "")
-                if isinstance(a, dict) and "id" in a
-                and (not self.since or str((a.get("workflow_run") or {}).get("id")) in runs)}  # under a window, the window's runs' only
-
-        def artifact(i):
-            if arts[i].get("expired"):
-                return "gone"
-            if int(arts[i].get("size_in_bytes") or 0) > MAX_DOWNLOAD:
-                return "size"
-            data, why = self.download(f"repos/{self.repo}/actions/artifacts/{i}/zip")
-            if data is None:
-                return why
-            return self.extract(f"artifacts/{i}", data)
-        self.each("S5", "artifacts", list(arts), artifact, "the artifact list; one download per unexpired artifact under the size cap")
+        self.scope_line("S5", "workflow runs, their logs, check runs and annotations, and artifacts are history and are not read "
+                        f"(enumerator: gh api 'repos/{self.repo}/actions/runs?per_page=1' --jq .total_count, and "
+                        f"'repos/{self.repo}/actions/artifacts?per_page=1' --jq .total_count)")
 
     def extract(self, where: str, data: bytes) -> str:
         """An archive's state: `ok`, or refused by the rule it broke, recorded in refused.json."""
@@ -791,18 +655,18 @@ class Mirror:
     # ---- one scan --------------------------------------------------------------------
     def scan(self, only, origin: str, auth_env: dict) -> int:
         """-> 0 complete or paused, 1 a source that could not be read whole in a way a later run cannot repair."""
-        saved = self.cur.setdefault("window", {"spec": "full", "since": None})  # a cursor from before the window read every row
-        if self.cur["state"] not in ("new", "complete") and saved["spec"] != self.window:
-            self.say(f"corpus_mirror: the cursor was saved under the window {saved['spec']} and this run asks {self.window}: "
-                     "nothing is resumed, a new pass starts")
-            self.cur["state"] = "complete"
+        if self.cur.get("scope") != SCOPE and self.cur["state"] != "new":
+            old = self.cur.get("window", {}).get("spec", "every row")
+            self.say(f"corpus_mirror: the cursor was saved under the earlier scope (window {old}); this run reads the current state "
+                     "only: nothing is resumed, the corpus that scope stored is cleared, and a new pass starts")
+            shutil.rmtree(self.dir)  # its history (a full mirror, closed items, runs) is no part of the present state
+            self.cur = {"lists": {}, "items": {}, "calls": {}, "pass": self.cur.get("pass", 0), "state": "complete"}
+            self.man = {"sources": {}}
+        self.cur["scope"] = SCOPE
         if self.cur["state"] in ("new", "complete"):  # a new pass: every list is walked again, against its cached ETags
-            since = cutoff(self.window, self.now())
             for st in self.cur["lists"].values():
-                st["next"], st["done"] = 1, False
-                if since != saved.get("since"):
-                    st["pages"] = 0  # another cutoff lists other rows: a page of the last pass past this one's end is none of it
-            self.cur["window"] = {"spec": self.window, "since": since}
+                st["next"], st["done"], st["failed"], st["pages"] = 1, False, False, 0  # a list now shorter (an item closed) counts only this walk's pages
+            self.cur["items"].pop("item batches", None)  # the present state of every open item is read again
             for done in self.cur["items"].values():  # with the not_reached lines cleared below, what gave no answer is asked again
                 for i in [i for i, state in done.items() if not answered(state)]:
                     del done[i]
@@ -811,8 +675,8 @@ class Mirror:
             for s in self.man["sources"].values():
                 s["not_reached"] = []
         self.cur["state"] = "running"
-        self.since = self.cur["window"]["since"]  # a resume keeps the cutoff its pass started with
-        self.man["window"] = dict(self.cur["window"])
+        self.man["scope"] = SCOPE
+        self.man.pop("window", None)
         rc = 0
         try:
             if "S2" in only:
@@ -836,6 +700,16 @@ class Mirror:
         return rc
 
 
+def throwaway_git():
+    """tests/throwaway_git.py, the one builder of a repository a tracked script makes: the copy beside this file where
+    one is (a self-test mutant runs from a temporary directory), else the tree's."""
+    here = Path(__file__).resolve()
+    if not (here.parent / "throwaway_git.py").is_file():
+        sys.path.insert(0, str(here.parents[3] / "tests"))
+    import throwaway_git as tg
+    return tg
+
+
 def _host(token: str):
     """The real runners: gh with the credential in its child's environment only, git with it in a config variable."""
     import base64
@@ -867,10 +741,8 @@ def _host(token: str):
     def new_bare(path):
         """A bare repository built the one way a tracked script builds one (tests/throwaway_git.py): no global
         config, no auto-maintenance. Not a throwaway: it is the mirror, and it stays."""
-        sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tests"))
-        from throwaway_git import throwaway_git_init
         os.makedirs(path, mode=0o700, exist_ok=True)
-        throwaway_git_init(path, "-q", "--bare")
+        throwaway_git().throwaway_git_init(path, "-q", "--bare")
     return run, run_bytes, git, http, new_bare, auth
 
 
@@ -883,8 +755,6 @@ def main(argv: list[str]) -> int:
     ap.add_argument("--token-fd", type=int)
     ap.add_argument("--own-identity", action="store_true")
     ap.add_argument("--only", default="S2,S3,S4,S5")
-    ap.add_argument("--since", help="read S3, S4 releases and S5 from this ISO UTC stamp on (default: the last 30 days)")
-    ap.add_argument("--full", action="store_true", help="read every row: no window")
     ap.add_argument("--repo", default=REPO)
     ap.add_argument("--site", default="https://tvofi.github.io/heatpump_optimizer/")
     a = ap.parse_args(argv)
@@ -897,11 +767,6 @@ def main(argv: list[str]) -> int:
         print(f"corpus_mirror: pass {cur['pass']} ({cur['state']}), calls per bucket {json.dumps(cur['calls'], sort_keys=True)}, "
               f"GraphQL cost per query as answered {json.dumps(cur.get('graphql_cost', {}), sort_keys=True)}")
         return 0
-    try:
-        window = window_spec(a.since, a.full)
-    except ValueError as e:
-        print(f"corpus_mirror: REFUSED {e}")
-        return 2
     if a.token_fd is None:
         print("corpus_mirror: REFUSED --token-fd names the descriptor the read credential is on (never a variable or an argument)")
         return 2
@@ -914,7 +779,7 @@ def main(argv: list[str]) -> int:
     os.umask(0o077)
     run, run_bytes, git, http, new_bare, auth = _host(token)
     m = Mirror(root, run=run, run_bytes=run_bytes, git=git, http=http, new_bare=new_bare, repo=a.repo, site=a.site,
-               floor=gh_read.FLOOR_OWN if a.own_identity else gh_read.FLOOR_SHARED, window=window)
+               floor=gh_read.FLOOR_OWN if a.own_identity else gh_read.FLOOR_SHARED)
     return m.scan(only, f"https://github.com/{a.repo}", auth)
 
 
@@ -942,8 +807,11 @@ class Stub:
         self.gql_cost, self.gql_limit, self.gql_remaining, self.gql_min = 1, 5000, 5000, 5000
         self.gql_reset = int(self.clock) + 1800
         self.artifacts = [{"id": 5, "size_in_bytes": 10}, {"id": 6, "expired": True}]
-        self.releases = [{"assets": [{"id": 3, "size": 4}]}]
-        self.issue_events: list = []
+        self.releases = [{"assets": [{"id": n, "name": f"r{n}.zip", "size": 4} for n in (900, 901, 902)]}]  # zip assets
+        self.gone: set[str] = set()  # a download whose path holds one of these answers 404, every time
+        self.git_fail = False
+        self.gc_fail = False  # every gc --prune=now answers 128
+        self.has_wiki = False  # the repository row's has_wiki
         self.gql_fail: list = []  # the next GraphQL calls answer these outputs (exit 1), or these (exit code, output), in order
         self.gql_clocks: list[float] = []  # the clock at each GraphQL call
 
@@ -996,10 +864,6 @@ class Stub:
             return {"artifacts": self.artifacts}
         if base.endswith("/releases"):
             return self.releases
-        if base.endswith("/issues/events"):
-            return self.issue_events
-        if base.endswith("/activity"):
-            return [{"before": "1" * 40}, {"before": "2" * 40}]
         return []
 
     def run(self, argv):
@@ -1016,20 +880,20 @@ class Stub:
         if any(d in path for d in self.down):
             return 1, self.inc(502, [], "", "gh: Bad Gateway (HTTP 502)\n")
         etag = argv[argv.index("-H") + 1].split(": ", 1)[1] if "-H" in argv else ""
-        tag = 'W/"' + hashlib.sha256(path.encode()).hexdigest()[:8] + '"'
-        if etag == tag:
-            return 1, self.inc(304, [("Etag", tag)], "", "gh: HTTP 304\n")
         from urllib.parse import parse_qs, urlsplit
         page = parse_qs(urlsplit(path).query).get("page")
         if "/check-suites/" in path:
             body = {"check_runs": [{"id": 1, "output": {"annotations_count": 0}}]}
         elif path.count("/") == 2 and "?" not in path:
-            body = {"has_wiki": False}
+            body = {"has_wiki": self.has_wiki}
         else:
             rows = self.rows(path)
             n = int(page[0]) if page else 1
             cut = lambda xs: xs[(n - 1) * 100:n * 100]  # noqa: E731
             body = {k: cut(v) for k, v in rows.items()} if isinstance(rows, dict) else cut(rows)
+        tag = 'W/"' + hashlib.sha256((path + json.dumps(body)).encode()).hexdigest()[:8] + '"'  # an ETag of the content, as GitHub's
+        if etag == tag:
+            return 1, self.inc(304, [("Etag", tag)], "", "gh: HTTP 304\n")
         self.fresh.append(path)
         return 0, self.inc(200, [("Etag", tag)], json.dumps(body))
 
@@ -1040,9 +904,13 @@ class Stub:
             self.limit_download = 0
             return 1, b"", "gh: API rate limit exceeded (HTTP 403)"
         self.downloads.append(path)
+        if any(g_ in path for g_ in self.gone):
+            return 1, b"", "gh: Not Found (HTTP 404)"
+        if any(d in path for d in self.down):
+            return 1, b"", "gh: Bad Gateway (HTTP 502)"
         if path in self.hostile:
             return 0, self.hostile[path], ""
-        if path.endswith("/logs") or path.endswith("/zip"):
+        if re.search(r"/assets/9\d\d$", path):
             buf = io.BytesIO()
             with zipfile.ZipFile(buf, "w") as z:
                 z.writestr("job/1_step.txt", "log line\n")
@@ -1051,11 +919,9 @@ class Stub:
 
     def git(self, argv, env):
         self.calls.append(list(argv))
-        if "ls-remote" in argv:
-            return 0, self.ls
-        if "cat-file" in argv:
-            return 1, ""
-        if "fetch" in argv and any(a.startswith("2" * 40) for a in argv):
+        if "fetch" in argv and self.git_fail:
+            return 128, ""
+        if "gc" in argv and self.gc_fail:
             return 128, ""
         return 0, ""
 
@@ -1137,6 +1003,36 @@ class LocalFailure:
         Path.write_bytes = self.real
 
 
+def node_fields(doc: str) -> list[tuple[str, set]]:
+    """Each `nodes{...}` selection of a query document, in order: the connection it lists and the fields it asks at its
+    own level (a nested selection is cut, its field name kept)."""
+    out = []
+    for mt in re.finditer(r"(\w+)\(first:\d+\)\{pageInfo\{hasNextPage\} nodes\{", doc):
+        k, depth, top = mt.end(), 1, []
+        while depth:
+            ch = doc[k]
+            depth += (ch == "{") - (ch == "}")
+            top.append(ch if depth == 1 and ch != "}" else "")
+            k += 1
+        out.append((mt.group(1), set(re.sub(r"\(first:\d+\)", "", "".join(top)).split())))
+    return out
+
+
+def git_source(where: Path, env: dict) -> str:
+    """A real repository with one commit on main; -> its file:// URL (depth needs a transport, not a path)."""
+    where.mkdir(parents=True, exist_ok=True)
+    throwaway_git().throwaway_git_init(where, "-q", "-b", "main")
+    tip(where, env)
+    return where.as_uri()
+
+
+def tip(where: Path, env: dict) -> str:
+    """One more commit on the source's main; -> its id."""
+    subprocess.run(["git", "-C", str(where), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "c"],
+                   env=env, check=True)
+    return subprocess.run(["git", "-C", str(where), "rev-parse", "HEAD"], env=env, capture_output=True, text=True).stdout.strip()
+
+
 def _raises(f, args) -> bool:
     try:
         f(*args)
@@ -1154,9 +1050,9 @@ def cases(m) -> dict[str, bool]:
     sec = Stub.inc(403, [("Retry-After", "600")], '{"message": "You have exceeded a secondary rate limit."}', "gh: (HTTP 403)\n")
     spent = Stub.inc(403, [("X-Ratelimit-Remaining", "0"), ("X-Ratelimit-Reset", "4600")], '{"message": "API rate limit exceeded"}', "gh: (HTTP 403)\n")
 
-    def mirror(root, stub, only=("S3",), floor=None, said=None, window="full"):
+    def mirror(root, stub, only=("S3",), floor=None, said=None):
         mm = m.Mirror(root, run=stub.run, run_bytes=stub.run_bytes, git=stub.git, http=stub.http, new_bare=stub.new_bare, sleep=stub.sleep,
-                      now=lambda: stub.clock, repo="o/r", site=site, say=(said if said is not None else []).append, window=window,
+                      now=lambda: stub.clock, repo="o/r", site=site, say=(said if said is not None else []).append,
                       **({} if floor is None else {"floor": floor}))
         try:
             return mm, mm.scan(list(only), "https://example.invalid/o/r", {})
@@ -1170,7 +1066,7 @@ def cases(m) -> dict[str, bool]:
         # The null control first: no limit answer, one pass, every page once.
         a = Stub()
         ma, rc = mirror(Path(td) / "a", a)
-        whole = sorted(x["number"] for x in ma.pages("S3", "issues", "issues?state=all&sort=created&direction=asc"))
+        whole = sorted(x["number"] for x in ma.pages("S3", "issues", "issues?state=open&sort=created&direction=asc"))
         r["scan null: with no limit answer one pass reads every page once and completes"] = \
             rc == 0 and ma.cur["state"] == "complete" and whole == list(range(1, 251)) and len(issue_pages(a)) == 3 \
             and len(set(issue_pages(a))) == 3
@@ -1186,7 +1082,7 @@ def cases(m) -> dict[str, bool]:
             first = list(issue_pages(b))
             state1, slept = mb.cur["state"], [s for s in b.sleeps if s > 60]
             mb2, rc2 = mirror(Path(td) / label[:9], b)
-            got = sorted(x["number"] for x in mb2.pages("S3", "issues", "issues?state=all&sort=created&direction=asc"))
+            got = sorted(x["number"] for x in mb2.pages("S3", "issues", "issues?state=open&sort=created&direction=asc"))
             r[f"pause: {label} pauses the scan at its cursor, exit 0, without sleeping the wait out"] = \
                 rc1 == 0 and state1 == "paused" and len(first) == 1 and slept == [] and any("paused" in s for s in said)
             r[f"resume: after {label} the union of pages read is the whole list, and no page is read twice"] = \
@@ -1201,7 +1097,7 @@ def cases(m) -> dict[str, bool]:
             return boom(argv)
         try:
             m.Mirror(Path(td) / "crash", run=dying, run_bytes=k.run_bytes, git=k.git, http=k.http, new_bare=k.new_bare, sleep=k.sleeps.append,
-                     repo="o/r", say=lambda s_: None, window="full").scan(["S3"], "x", {})
+                     repo="o/r", say=lambda s_: None).scan(["S3"], "x", {})
         except KeyboardInterrupt:
             pass
         mk, rc = mirror(Path(td) / "crash", k)
@@ -1218,42 +1114,27 @@ def cases(m) -> dict[str, bool]:
         md, _ = mirror(Path(td) / "a", d)   # a second pass over the first scan's cache
         r["incremental: a second pass re-reads every list with If-None-Match and stores nothing new on a 304"] = \
             md.cur["pass"] == 2 and issue_pages(d) == [] and sum(1 for c_ in d.calls if "-H" in c_) >= 3 \
-            and sorted(x["number"] for x in md.pages("S3", "issues", "issues?state=all&sort=created&direction=asc")) == whole
-        e = Stub()
-        me, rc = mirror(Path(td) / "s2", e, only=("S2",))
-        r["refs null: three mapped namespaces and HEAD exit 0 with no unmapped line"] = \
-            rc == 0 and not any("unmapped" in x for x in me.man["sources"]["S2"]["not_reached"])
-        r["refs: a force-pushed commit no ref reaches is fetched by SHA once; refused, it is not_reached: gone"] = \
-            me.man["sources"]["S2"].get("served_by_sha_only") == ["1" * 40] \
-            and any(x.endswith("2" * 40 + ": gone") for x in me.man["sources"]["S2"]["not_reached"])
-        n_gone = lambda: sum(1 for c_ in e.calls if "fetch" in c_ and any(a_.startswith("2" * 40) for a_ in c_))  # noqa: E731
-        first_gone = n_gone()
-        mirror(Path(td) / "s2", e, only=("S2",))
-        r["refs: a commit found gone is an answer, and a later pass does not fetch it again"] = (first_gone, n_gone()) == (1, 1)
-        f = Stub(ls="a\trefs/heads/main\nb\trefs/notes/commits\nc\trefs/pull/7/head\nd\trefs/notes/x\ne\trefs/gh-readonly-queue/main/q\n")
-        mf, rc = mirror(Path(td) / "s2b", f, only=("S2",))
-        r["refs: a fourth namespace is a not_reached line per namespace and a non-zero exit, and the mapped ones are still fetched"] = \
-            rc == 1 and mf.man["state"] == "incomplete" and any(a_[:4] == ["git", "-C", str(Path(td) / "s2b" / "corpus" / "git"), "fetch"] for a_ in f.calls) \
-            and [x for x in mf.man["sources"]["S2"]["not_reached"] if "unmapped" in x] == ["unmapped namespace refs/gh-readonly-queue/", "unmapped namespace refs/notes/"]
-        g = Stub(hostile={"repos/o/r/actions/runs/900/logs": zip_of([("ok.txt", "x"), ("../../escape.txt", "x")]),
-                          "repos/o/r/actions/runs/901/logs": zip_of([("ok.txt", "x")], link="l"),
-                          "repos/o/r/actions/runs/902/logs": zip_of([("bomb.txt", "0" * (m.MAX_RATIO * 2000))])})
-        mg, rc = mirror(Path(td) / "s5", g, only=("S5",))
+            and sorted(x["number"] for x in md.pages("S3", "issues", "issues?state=open&sort=created&direction=asc")) == whole
+        g = Stub(hostile={"repos/o/r/releases/assets/900": zip_of([("ok.txt", "x"), ("../../escape.txt", "x")]),
+                          "repos/o/r/releases/assets/901": zip_of([("ok.txt", "x")], link="l"),
+                          "repos/o/r/releases/assets/902": zip_of([("bomb.txt", "0" * (m.MAX_RATIO * 2000))])})
+        mg, rc = mirror(Path(td) / "s5", g, only=("S4",))
         corpus = Path(td) / "s5" / "corpus"
         refused = json.loads((corpus / "refused.json").read_text()) if (corpus / "refused.json").exists() else []
         r["archives: a traversing member, a link and a ratio bomb are each refused whole, by rule, and nothing of them is extracted"] = \
-            {x["archive"]: x["rule"] for x in refused} == {"logs/900": "a member's path leaves the archive's directory",
-                                                            "logs/901": "a member is a link", "logs/902": "a member is past the ratio cap"} \
-            and not (corpus / "logs").exists() and not (Path(td) / "escape.txt").exists() and not (Path(td) / "s5" / "escape.txt").exists() \
-            and len([x for x in mg.man["sources"]["S5"]["not_reached"] if x.startswith("run logs")]) == 3
-        r["archives null: a well-formed archive extracts whole, owner-only, and an expired artifact is gone without a download"] = \
-            (corpus / "artifacts" / "5" / "job" / "1_step.txt").is_file() \
-            and (corpus / "artifacts" / "5" / "job" / "1_step.txt").read_text() == "log line\n" \
-            and stat.S_IMODE(os.stat(corpus / "artifacts" / "5" / "job" / "1_step.txt").st_mode) == 0o600 \
-            and mg.cur["items"]["artifacts"] == {"5": "ok", "6": "gone"} and not any(c_[2:3] == ["repos/o/r/actions/artifacts/6/zip"] for c_ in g.calls)
-        mirror(Path(td) / "s5", g, only=("S5",))
+            {x["archive"]: x["rule"] for x in refused} == {"assets/900": "a member's path leaves the archive's directory",
+                                                            "assets/901": "a member is a link", "assets/902": "a member is past the ratio cap"} \
+            and not (corpus / "assets").exists() and not (Path(td) / "escape.txt").exists() and not (Path(td) / "s5" / "escape.txt").exists() \
+            and len([x for x in mg.man["sources"]["S4"]["not_reached"] if x.startswith("release assets")]) == 3
+        gd = Stub()
+        gd.gone = {"/assets/901"}
+        mirror(Path(td) / "gone", gd, only=("S4",))
+        mgd, _ = mirror(Path(td) / "gone", gd, only=("S4",))
+        r["assets: an asset found gone is an answer, and a later pass does not download it again"] = \
+            mgd.cur["items"]["release assets"].get("901") == "gone" and sum(1 for d_ in gd.downloads if d_.endswith("/assets/901")) == 1
+        mirror(Path(td) / "s5", g, only=("S4",))
         r["archives: a refused archive is an answer, and a later pass does not download it again"] = \
-            sorted(d_ for d_ in g.downloads if d_.endswith("/logs")) == sorted(f"repos/o/r/actions/runs/{n}/logs" for n in (900, 901, 902))
+            sorted(d_ for d_ in g.downloads if "/assets/90" in d_) == sorted(f"repos/o/r/releases/assets/{n}" for n in (900, 901, 902))
         shapes = {"a member named for the directory itself": [(".", "x")], "the same through a parent": [("ok.txt", "x"), ("a/..", "x")],
                   "a file that is also a directory": [("a", "x"), ("a/b", "y")], "a directory that is also a file": [("a/b", "y"), ("a", "x")],
                   "a directory entry and a file of one name": [("a/", ""), ("a", "x")]}
@@ -1301,15 +1182,15 @@ def cases(m) -> dict[str, bool]:
         except Exception:  # noqa: BLE001 -- any raise is this case's failure
             nested = False
         r["archives null: nested files, a directory entry and a repeated ancestor extract whole"] = nested
-        s_ = Stub(hostile={"repos/o/r/actions/runs/901/logs": zip_of([("a", "x"), ("a/b", "y")])})
+        s_ = Stub(hostile={"repos/o/r/releases/assets/901": zip_of([("a", "x"), ("a/b", "y")])})
         try:
-            ms, rc = mirror(Path(td) / "s5shape", s_, only=("S5",))
+            ms, rc = mirror(Path(td) / "s5shape", s_, only=("S4",))
         except OSError:  # the defect: the scan dies with its cursor unsaved
             ms, rc = m.Mirror(Path(td) / "none", run=s_.run, run_bytes=s_.run_bytes, git=s_.git, http=s_.http, new_bare=s_.new_bare, repo="o/r"), None
         r["archives: an archive of such a shape is recorded as refused, the scan completes, and the other runs are read"] = \
-            rc == 0 and ms.cur["state"] == "complete" and ms.cur["items"].get("run logs") == {"900": "ok", "901": "refused: a member's path is both a file and a directory", "902": "ok"} \
-            and ms._load("refused.json", []) == [{"archive": "logs/901", "rule": "a member's path is both a file and a directory"}]
-        logs_of = lambda stub, n_: sum(1 for d_ in stub.downloads if d_.endswith(f"runs/{n_}/logs"))  # noqa: E731
+            rc == 0 and ms.cur["state"] == "complete" and ms.cur["items"].get("release assets") == {"900": "ok", "901": "refused: a member's path is both a file and a directory", "902": "ok"} \
+            and ms._load("refused.json", []) == [{"archive": "assets/901", "rule": "a member's path is both a file and a directory"}]
+        logs_of = lambda stub, n_: sum(1 for d_ in stub.downloads if d_.endswith(f"assets/{n_}"))  # noqa: E731
         unreadable = unreadable_zips()
         got = {}
         for n_, (label, data) in enumerate(unreadable.items()):
@@ -1326,15 +1207,15 @@ def cases(m) -> dict[str, bool]:
             no_zip = type(e_).__name__
         r["archives: bytes that open as no archive are refused by that rule"] = no_zip == ("not a zip archive", "not a zip archive")
         for label, data in unreadable.items():
-            u_ = Stub(hostile={"repos/o/r/actions/runs/901/logs": data})
+            u_ = Stub(hostile={"repos/o/r/releases/assets/901": data})
             try:
-                mu, rc = mirror(Path(td) / ("s5u" + str(len(label))), u_, only=("S5",))
-                state, items, rows = mu.cur["state"], mu.cur["items"].get("run logs", {}), mu._load("refused.json", [])
+                mu, rc = mirror(Path(td) / ("s5u" + str(len(label))), u_, only=("S4",))
+                state, items, rows = mu.cur["state"], mu.cur["items"].get("release assets", {}), mu._load("refused.json", [])
             except Exception as e_:  # the defect: the scan dies with its cursor unsaved
                 rc, state, items, rows = None, "RAISED " + type(e_).__name__, {}, []
             r[f"archives: through a scan, a logs archive where {label} is recorded as refused, the scan completes and the other runs are read"] = \
                 rc == 0 and state == "complete" and {k_: v_ for k_, v_ in items.items() if k_ != "901"} == {"900": "ok", "902": "ok"} \
-                and items.get("901", "").startswith("refused: a member cannot be read (") and [x["archive"] for x in rows] == ["logs/901"]
+                and items.get("901", "").startswith("refused: a member cannot be read (") and [x["archive"] for x in rows] == ["assets/901"]
         raised, n_changed = [], 0
         for seed in (zip_of([("m.txt", "hello " * 8)]), zip_of([("a", "x"), ("b/c", "y")]), (lambda b_: (zipfile.ZipFile(b_, "w").writestr("s", "stored"), b_.getvalue())[1])(io.BytesIO())):
             for n_changed, data in enumerate(byte_changes(seed), n_changed + 1):
@@ -1349,25 +1230,25 @@ def cases(m) -> dict[str, bool]:
         for label, error in (("its file system is full (ENOSPC)", OSError(errno.ENOSPC, "No space left on device")),
                              ("a write fails with no OSError", ValueError("synthetic"))):
             w = Stub()
-            with LocalFailure("/logs/901/", error):
+            with LocalFailure("/assets/901/", error):
                 try:
-                    mw, rc1 = mirror(Path(td) / ("s5w" + label[:5].strip()), w, only=("S5",))
-                    st1, nr1 = mw.cur["items"]["run logs"].get("901", ""), [x for x in mw.man["sources"]["S5"]["not_reached"] if x.startswith("run logs 901")]
+                    mw, rc1 = mirror(Path(td) / ("s5w" + label[:5].strip()), w, only=("S4",))
+                    st1, nr1 = mw.cur["items"]["release assets"].get("901", ""), [x for x in mw.man["sources"]["S4"]["not_reached"] if x.startswith("release assets 901")]
                 except Exception as e_:
                     rc1, st1, nr1 = None, "RAISED " + type(e_).__name__, []
             first = logs_of(w, 901)
-            mw2, rc2 = mirror(Path(td) / ("s5w" + label[:5].strip()), w, only=("S5",))
+            mw2, rc2 = mirror(Path(td) / ("s5w" + label[:5].strip()), w, only=("S4",))
             r[f"local failure: a healthy archive this host could not write because {label} is no answer: not_reached in its pass, nothing refused, nothing left, downloaded again by the next pass and examined"] = \
                 rc1 == 0 and st1.startswith("error: this host") and len(nr1) == 1 and (first, logs_of(w, 901)) == (1, 2) and rc2 == 0 \
-                and mw2.cur["items"]["run logs"] == {"900": "ok", "901": "ok", "902": "ok"} and mw2._load("refused.json", []) == [] \
-                and mw2.man["sources"]["S5"]["units"]["run logs"]["examined"] == 3 \
-                and not [x for x in mw2.man["sources"]["S5"]["not_reached"] if x.startswith("run logs")]
+                and mw2.cur["items"]["release assets"] == {"900": "ok", "901": "ok", "902": "ok"} and mw2._load("refused.json", []) == [] \
+                and mw2.man["sources"]["S4"]["units"]["release assets"]["examined"] == 3 \
+                and not [x for x in mw2.man["sources"]["S4"]["not_reached"] if x.startswith("release assets")]
         y = Stub()
         real_read = m.zipfile.ZipExtFile.read
         m.zipfile.ZipExtFile.read = lambda *a_, **k_: (_ for _ in ()).throw(MemoryError())
         try:
-            my, rc1 = mirror(Path(td) / "s5mem", y, only=("S5",))
-            states = set(my.cur["items"]["run logs"].values())
+            my, rc1 = mirror(Path(td) / "s5mem", y, only=("S4",))
+            states = set(my.cur["items"]["release assets"].values())
         except BaseException as e_:  # noqa: BLE001 -- MemoryError is no Exception's child
             rc1, states = None, {"RAISED " + type(e_).__name__}
         finally:
@@ -1375,6 +1256,7 @@ def cases(m) -> dict[str, bool]:
         r["local failure: memory running out while a member is read is this host's failure, never the archive's rule"] = \
             rc1 == 0 and len(states) == 1 and all(st.startswith("error: this host") for st in states) and my._load("refused.json", []) == []
         o_ = Stub()
+        o_.releases = [{"assets": [{"id": 3, "size": 4}]}]
         with LocalFailure("/assets/3", OSError(errno.EIO, "Input/output error")):
             try:
                 mo, rc1 = mirror(Path(td) / "s4w", o_, only=("S4",))
@@ -1385,57 +1267,58 @@ def cases(m) -> dict[str, bool]:
         r["local failure: every per-item read holds the rule: an asset this host could not store is no answer and is read again"] = \
             rc1 == 0 and st1.startswith("error: this host") and rc2 == 0 and mo2.cur["items"]["release assets"] == {"3": "ok"} \
             and sum(1 for d_ in o_.downloads if d_.endswith("/assets/3")) == 2
-        bad = Stub(hostile={"repos/o/r/actions/runs/901/logs": unreadable["its deflate stream is corrupt"]})
+        bad = Stub(hostile={"repos/o/r/releases/assets/901": unreadable["its deflate stream is corrupt"]})
         try:
-            mirror(Path(td) / "s5bad", bad, only=("S5",))
-            mb2, rc2 = mirror(Path(td) / "s5bad", bad, only=("S5",))
+            mirror(Path(td) / "s5bad", bad, only=("S4",))
+            mb2, rc2 = mirror(Path(td) / "s5bad", bad, only=("S4",))
         except Exception:
-            mb2, rc2 = mirror(Path(td) / "s5none", Stub(), only=("S5",))[0], None
+            mb2, rc2 = mirror(Path(td) / "s5none", Stub(), only=("S4",))[0], None
         r["local failure null: an archive that is itself bad stays refused: the next pass downloads it no second time and still lists it not_reached"] = \
-            rc2 == 0 and logs_of(bad, 901) == 1 and mb2.cur["items"]["run logs"]["901"].startswith("refused: ") \
-            and len([x for x in mb2.man["sources"]["S5"]["not_reached"] if x.startswith("run logs 901: refused: ")]) == 1 \
-            and (mb2.man["sources"]["S5"]["units"]["run logs"]["universe"], mb2.man["sources"]["S5"]["units"]["run logs"]["examined"]) == (3, 2)
+            rc2 == 0 and logs_of(bad, 901) == 1 and mb2.cur["items"]["release assets"]["901"].startswith("refused: ") \
+            and len([x for x in mb2.man["sources"]["S4"]["not_reached"] if x.startswith("release assets 901: refused: ")]) == 1 \
+            and (mb2.man["sources"]["S4"]["units"]["release assets"]["universe"], mb2.man["sources"]["S4"]["units"]["release assets"]["examined"]) == (3, 2)
         t = Stub()
-        t.down = {"/check-suites/71/"}
-        mt, rc1 = mirror(Path(td) / "s5t", t, only=("S5",))
-        unit1, nr1 = dict(mt.man["sources"]["S5"]["units"]["run check runs"]), list(mt.man["sources"]["S5"]["not_reached"])
-        asked1 = sum(1 for c_ in t.calls if "/check-suites/71/" in " ".join(c_))
+        t.down = {"/assets/901"}
+        mt, rc1 = mirror(Path(td) / "s5t", t, only=("S4",))
+        unit1, nr1 = dict(mt.man["sources"]["S4"]["units"]["release assets"]), list(mt.man["sources"]["S4"]["not_reached"])
+        asked1 = sum(1 for c_ in t.calls if "/assets/901" in " ".join(c_))
         t.down, n_before = set(), len(t.calls)
-        mt2, rc2 = mirror(Path(td) / "s5t", t, only=("S5",))
+        mt2, rc2 = mirror(Path(td) / "s5t", t, only=("S4",))
         later = [" ".join(c_) for c_ in t.calls[n_before:]]
         r["transient: a read that answers an error is not_reached in its pass and is read again by the next, where it is examined"] = \
-            rc1 == 0 and (unit1["universe"], unit1["examined"]) == (3, 2) and [x for x in nr1 if x.startswith("run check runs 901: error")] != [] and asked1 >= 1 \
-            and mt2.man["sources"]["S5"]["units"]["run check runs"]["examined"] == 3 \
-            and mt2.man["sources"]["S5"]["not_reached"] == ["artifacts 6: gone"] \
-            and mt2.cur["items"]["run check runs"] == {"900": "ok", "901": "ok", "902": "ok"}
+            rc1 == 0 and (unit1["universe"], unit1["examined"]) == (3, 2) and [x for x in nr1 if x.startswith("release assets 901: error")] != [] and asked1 >= 1 \
+            and mt2.man["sources"]["S4"]["units"]["release assets"]["examined"] == 3 \
+            and not [x for x in mt2.man["sources"]["S4"]["not_reached"] if x.startswith("release assets")] \
+            and mt2.cur["items"]["release assets"] == {"900": "ok", "901": "ok", "902": "ok"}
         r["transient null: the pass that re-reads it reads no answered unit again"] = \
-            sum(1 for c_ in later if "/check-suites/71/" in c_) == 1 and not any("/check-suites/70/" in c_ or "/check-suites/72/" in c_ or c_.endswith("/logs") for c_ in later)
+            sum(1 for c_ in later if "/assets/901" in c_) == 1 and not any("/assets/900" in c_ or "/assets/902" in c_ for c_ in later)
         h = Stub()
-        mh, rc = mirror(Path(td) / "s5ok", h, only=("S5",))
-        n_logs = sum(1 for c_ in h.calls if c_[2:3] and str(c_[2]).endswith("/logs"))
-        mirror(Path(td) / "s5ok", h, only=("S5",))
-        r["runs: each run's logs and check runs are read once, and a later pass reads none of them again"] = \
-            n_logs == 3 and sum(1 for c_ in h.calls if c_[2:3] and str(c_[2]).endswith("/logs")) == 3 \
-            and mh.man["sources"]["S5"]["units"]["run logs"] == {"enumerator": mh.man["sources"]["S5"]["units"]["run logs"]["enumerator"], "universe": 3, "examined": 3} \
-            and (Path(td) / "s5ok" / "corpus" / "logs" / "900" / "job" / "1_step.txt").exists()
+        mh, rc = mirror(Path(td) / "s4ok", h, only=("S4",))
+        n_assets = sum(1 for d_ in h.downloads if "/assets/90" in d_)
+        mirror(Path(td) / "s4ok", h, only=("S4",))
+        step = Path(td) / "s4ok" / "corpus" / "assets" / "900" / "job" / "1_step.txt"
+        r["assets: each zip asset is extracted once, whole and owner-only, and a later pass downloads none of them again"] = \
+            n_assets == 3 and sum(1 for d_ in h.downloads if "/assets/90" in d_) == 3 \
+            and mh.man["sources"]["S4"]["units"]["release assets"] == {"enumerator": mh.man["sources"]["S4"]["units"]["release assets"]["enumerator"], "universe": 3, "examined": 3} \
+            and step.is_file() and step.read_text() == "log line\n" and stat.S_IMODE(os.stat(step).st_mode) == 0o600
         q, said = Stub(), []
         q.limit_download = 2
-        mq, rc1 = mirror(Path(td) / "s5p", q, only=("S5",), said=said)
+        mq, rc1 = mirror(Path(td) / "s5p", q, only=("S4",), said=said)
         state1 = mq.cur["state"]
-        mq2, rc2 = mirror(Path(td) / "s5p", q, only=("S5",))
-        logs_read = [d_ for d_ in q.downloads if d_.endswith("/logs")]
-        r["pause in a per-item read: a download's rate-limit answer pauses, and the resume downloads every run's logs once"] = \
+        mq2, rc2 = mirror(Path(td) / "s5p", q, only=("S4",))
+        logs_read = [d_ for d_ in q.downloads if "/assets/90" in d_]
+        r["pause in a per-item read: a download's rate-limit answer pauses, and the resume downloads every asset once"] = \
             rc1 == 0 and state1 == "paused" and rc2 == 0 and mq2.cur["state"] == "complete" \
-            and sorted(logs_read) == sorted(f"repos/o/r/actions/runs/{n}/logs" for n in (900, 901, 902))
+            and sorted(logs_read) == sorted(f"repos/o/r/releases/assets/{n}" for n in (900, 901, 902))
         i = Stub()
         mi, rc = mirror(Path(td) / "s4", i, only=("S4",))
         idx = json.loads((Path(td) / "s4" / "corpus" / "site" / "index.json").read_text())
         r["site: the crawl stays on the site's own prefix, records a dead link, and stores each page once"] = \
             sorted(idx) == [site, site + "a.html"] and [c_[1] for c_ in i.calls if c_[0] == "https"] == [site, site + "a.html", site + "gone.html"] \
             and any(x.startswith("site ") and x.endswith("HTTP 404") for x in mi.man["sources"]["S4"]["not_reached"])
-        r["manifest: every source states its denominators and what no endpoint serves, and the files are owner-only"] = \
+        r["manifest: every source states its denominators and the one scope line, and the files are owner-only"] = \
             all(set(u) == {"enumerator", "universe", "examined"} for s in (ma, mg, mi) for src in s.man["sources"].values() for u in src["units"].values()) \
-            and mg.man["sources"]["S5"]["unserved"] == m.UNSERVED["S5"] and ma.man["sources"]["S3"]["unserved"] == m.UNSERVED["S3"] \
+            and all(len([x for x in s.man["sources"][k_]["not_reached"] if x.startswith("current state: ")]) == 1 for s, k_ in ((ma, "S3"), (mg, "S4"))) \
             and stat.S_IMODE(os.stat(Path(td) / "a" / "corpus" / "MANIFEST.json").st_mode) == 0o600 \
             and stat.S_IMODE(os.stat(Path(td) / "a" / "corpus" / "pages" / "issues" / "1.json").st_mode) == 0o600
         import math
@@ -1503,8 +1386,8 @@ def cases(m) -> dict[str, bool]:
         example = "query{viewer{login repositories(first:100){edges{node{id issues(first:50){edges{node{id labels(first:60){edges{node{id name}}}}}}}}}}}"
         item_doc = lambda n_: m.ITEM_QUERY % "\n".join(m.ITEM_FIELDS % (k_, k_) for k_ in range(1, n_ + 1))  # noqa: E731
         r["cost: GitHub's documented example costs 51 by the formula, and one item query of GRAPHQL_BATCH items stays under QUERY_COST_CAP"] = \
-            fc is not None and fc(example) == 51 and fc(item_doc(m.GRAPHQL_BATCH)) <= getattr(m, "QUERY_COST_CAP", 0) < fc(item_doc(m.GRAPHQL_BATCH + 3)) \
-            and (fc(item_doc(m.GRAPHQL_BATCH)), m.QUERY_COST_CAP) == (92, 100)
+            fc is not None and fc(example) == 51 and fc(item_doc(m.GRAPHQL_BATCH)) <= getattr(m, "QUERY_COST_CAP", 0) \
+            and (fc(item_doc(m.GRAPHQL_BATCH)), m.QUERY_COST_CAP) == (31, 100)
         r["cost: the formula counts each connection once per parent node, rounds the hundreds and is at least 1"] = \
             fc is not None and (fc("query{a(first:148){b(first:1){x}}}"), fc("query{a(first:150){b(first:1){x}}}"),
                                 fc("query{a(first:100){b(first:100){c(first:100){x}}}}"), fc("query{viewer{login}}")) == (1, 2, 101, 1)
@@ -1515,6 +1398,10 @@ def cases(m) -> dict[str, bool]:
             mirror(Path(td) / "part", z)
         finally:
             m.GRAPHQL_BATCH = real_batch
+        cpz = Path(td) / "part" / "corpus" / "cursor.json"
+        cz = json.loads(cpz.read_text())
+        cz["state"] = "paused"  # a new pass reads every open item again: a partition is a resumed pass's property
+        cpz.write_text(json.dumps(cz))
         mz, rc = mirror(Path(td) / "part", z)
         uz = mz.man["sources"]["S3"]["units"]["item batches"]
         r["partition: a batch key of another GRAPHQL_BATCH kept in the cursor is no unit of this pass: universe and examined count the current batches"] = \
@@ -1596,107 +1483,180 @@ def cases(m) -> dict[str, bool]:
         except AssertionError:
             admitted = False
         r["gate null: a query read with its headers (-i) is admitted"] = admitted
-        # The window (owner order, 2026-12-04). The stub serves every row whatever the filter asks, so a row before the
-        # cutoff reaching the corpus is the client's drop failing, and the asked filter is read from the paths.
-        now_, cut_ = m.epoch("2026-12-04T00:00:00Z"), "2026-11-04T00:00:00Z"
-
-        def windowed():
-            w = Stub(n_issues=0, runs=0)
-            w.clock = now_
-            w.issues = [{"number": 1, "updated_at": "2026-10-01T00:00:00Z"}, {"number": 2, "updated_at": "2026-11-20T00:00:00Z"},
-                        {"number": 3, "updated_at": cut_}]
-            w.runs = [{"id": 800, "created_at": "2026-10-01T00:00:00Z", "check_suite_id": 60, "conclusion": "failure"},
-                      {"id": 801, "created_at": "2026-11-20T00:00:00Z", "check_suite_id": 61, "conclusion": "failure"},
-                      {"id": 802, "created_at": "2026-11-21T00:00:00Z", "check_suite_id": 62, "conclusion": "success"}]
-            w.artifacts = [{"id": 7, "workflow_run": {"id": 802}}, {"id": 8, "workflow_run": {"id": 801}}, {"id": 9, "workflow_run": {"id": 800}}]
-            w.releases = [{"published_at": "2026-11-10T00:00:00Z", "created_at": "2026-11-10T00:00:00Z", "assets": [{"id": 3, "size": 4}]},
-                          {"published_at": "2026-10-01T00:00:00Z", "created_at": "2026-10-01T00:00:00Z", "assets": [{"id": 4, "size": 4}]}]
-            w.issue_events = [{"id": k_, "created_at": f"2026-10-{28 - k_ // 10:02d}T00:00:00Z"} for k_ in range(250)]  # newest first, all old
-            return w
+        # The scope (owner order, 2026-12-09): the present state only. The stub serves every row whatever a path asks, so a
+        # closed issue reaching a batch is the client's drop failing, and what was asked is read from the calls.
         every = ("S2", "S3", "S4", "S5")
-        wa, said_w = windowed(), []
-        mwa, rc = mirror(Path(td) / "win", wa, only=every, said=said_w, window=m.DEFAULT_WINDOW)
-        nr_w = {k_: mwa.man["sources"].get(k_, {}).get("not_reached", []) for k_ in every}
-        logs_w = sorted(d_ for d_ in wa.downloads if d_.endswith("/logs"))
-        events_w = [p_ for p_ in wa.fresh if "/issues/events" in p_]
-        r["window S3: an issue last updated before the cutoff is dropped and one at or after it kept, the lists ask since=, "
-          "and the newest-first events list stops after its first page ending before the cutoff"] = \
-            rc == 0 and mwa.cur["state"] == "complete" and sorted(mwa.cur["items"].get("item batches", {})) == ["2-3"] \
-            and all(any(f"/{l_}?" in p_ and f"since={cut_}" in p_ for p_ in wa.fresh) for l_ in ("issues", "issues/comments", "pulls/comments")) \
-            and len(events_w) == 1
-        r["window S5: the run list asks created>= the cutoff and a run created before it is read for nothing"] = \
-            any(f"/actions/runs?created=>={cut_}" in p_ for p_ in wa.fresh) and not any("/800/" in d_ or "suites/60/" in d_ for d_ in wa.downloads) \
-            and "800" not in mwa.cur["items"].get("run check runs", {}) and "800" not in mwa.cur["items"].get("run logs", {})
-        r["window S5 middle ground: a successful run's logs and check runs are skipped and counted, a failed run's are read"] = \
-            logs_w == ["repos/o/r/actions/runs/801/logs"] and sorted(mwa.cur["items"].get("run check runs", {})) == ["801"] \
-            and sum(1 for x in nr_w["S5"] if x.startswith(("window logs: run logs of 1 runs", "window check runs: run check runs of 1 runs"))
-                    and m.SUCCESS_SCOPE in x) == 2
-        r["window S5: artifacts are read regardless of conclusion, and only those of the window's runs"] = \
-            sorted(mwa.cur["items"].get("artifacts", {})) == ["7", "8"]
-        r["window not_reached: S3, S4 and S5 each carry one line naming the cutoff, S2 none, the manifest names it, and an old release's asset is not read"] = \
-            all(len([x for x in nr_w[k_] if x.startswith("window: ") and cut_ in x]) == 1 for k_ in ("S3", "S4", "S5")) \
-            and not any(x.startswith("window") for x in nr_w["S2"]) and mwa.man["window"] == {"spec": m.DEFAULT_WINDOW, "since": cut_} \
-            and sorted(mwa.cur["items"].get("release assets", {})) == ["3"] and any("about 1 (" in x for x in nr_w["S3"])
-        fa = windowed()
-        mfa, rc = mirror(Path(td) / "winfull", fa, only=every, window=m.window_spec(None, True))
-        r["window --full reads everything: every issue, run, log, check run, artifact and asset, every events page, and no window line"] = \
-            rc == 0 and sorted(mfa.cur["items"].get("item batches", {})) == ["1-3"] and sorted(mfa.cur["items"].get("run logs", {})) == ["800", "801", "802"] \
-            and sorted(mfa.cur["items"].get("run check runs", {})) == ["800", "801", "802"] and sorted(mfa.cur["items"].get("artifacts", {})) == ["7", "8", "9"] \
-            and sorted(mfa.cur["items"].get("release assets", {})) == ["3", "4"] and len([p_ for p_ in fa.fresh if "/issues/events" in p_]) == 3 \
-            and not any("since=" in p_ or "created=" in p_ for p_ in fa.fresh) \
-            and not any(x.startswith("window") for v_ in mfa.man["sources"].values() for x in v_["not_reached"])
-        asc = windowed()
-        asc.issue_events.reverse()
-        mirror(Path(td) / "winasc", asc, window=m.DEFAULT_WINDOW)
-        r["window: an events list not served newest first is walked whole"] = len([p_ for p_ in asc.fresh if "/issues/events" in p_]) == 3
-        r["window spec: --full asks no window, the default is the last 30 days, --since is kept as UTC, both or a stamp with no zone are refused"] = \
-            m.window_spec(None, True) == "full" and m.window_spec(None, False) == "days:30" == m.DEFAULT_WINDOW \
-            and m.window_spec("2026-11-01T00:00:00+00:00", False) == "since:2026-11-01T00:00:00Z" \
-            and m.cutoff(m.DEFAULT_WINDOW, now_) == cut_ and m.cutoff("full", now_) is None \
-            and [_raises(m.window_spec, a_) for a_ in (("2026-11-01T00:00:00Z", True), ("2026-11-01", False))] == [True, True]
-        for label, other in (("another window", "full"), ("the same window", m.DEFAULT_WINDOW)):
-            pw, said_p = windowed(), []
-            pw.limit_at = {2: Stub.inc(403, [("Retry-After", "600")], "{\"message\": \"You have exceeded a secondary rate limit.\"}", "gh: (HTTP 403)\n")}
-            mp1, _ = mirror(Path(td) / ("winpause" + other), pw, said=said_p, window=m.DEFAULT_WINDOW)
-            st1 = mp1.cur["state"]
-            pw.clock += 3 * 86400  # the resume runs three days on: a cutoff recomputed now would be three days later
-            n0 = len(pw.fresh)
-            mp2, rc2 = mirror(Path(td) / ("winpause" + other), pw, said=said_p, window=other)
-            later = pw.fresh[n0:]
-            if other == "full":
-                r["window cursor: a pass paused under one window is not resumed under another: a new pass starts, and says so"] = \
-                    st1 == "paused" and rc2 == 0 and mp2.cur["pass"] == 2 and mp2.cur["window"] == {"spec": "full", "since": None} \
-                    and any("nothing is resumed" in x for x in said_p) and not any("since=" in p_ for p_ in later) \
-                    and sorted(mp2.cur["items"].get("item batches", {})) == ["1-3"]
-            else:
-                r["window cursor null: a pass paused under the default window resumes under it with the cutoff its pass started with"] = \
-                    st1 == "paused" and rc2 == 0 and mp2.cur["pass"] == 1 and mp2.cur["window"]["since"] == cut_ \
-                    and not any("nothing is resumed" in x for x in said_p) and later and all(f"since={cut_}" in p_ for p_ in later if "since=" in p_) \
-                    and any("since=" in p_ for p_ in later)
-        lg, said_l = windowed(), []  # a pass paused by the mirror before the window: its cursor holds no window key
-        lg.limit_at = {2: Stub.inc(403, [("Retry-After", "600")], "{\"message\": \"You have exceeded a secondary rate limit.\"}", "gh: (HTTP 403)\n")}
-        ml1, _ = mirror(Path(td) / "winlegacy", lg, said=said_l)
-        st1 = ml1.cur["state"]
-        cp_ = Path(td) / "winlegacy" / "corpus" / "cursor.json"
-        legacy = json.loads(cp_.read_text())
-        legacy.pop("window", None)
-        cp_.write_text(json.dumps(legacy))
-        try:
-            ml2, rc2 = mirror(Path(td) / "winlegacy", lg, said=said_l)
-            resumed = st1 == "paused" and rc2 == 0 and ml2.cur["pass"] == 1 and ml2.cur["window"] == {"spec": "full", "since": None} \
-                and not any("nothing is resumed" in x for x in said_l) and sorted(ml2.cur["items"].get("item batches", {})) == ["1-3"]
-        except KeyError:
-            resumed = False
-        r["window cursor legacy: a pass paused before the window, its cursor with no window key, resumes under --full as a full pass"] = resumed
+        cs = Stub(n_issues=0)
+        cs.issues = [{"number": 1, "state": "closed"}, {"number": 2, "state": "open"}, {"number": 3, "state": "open"}]
+        mcs, rc = mirror(Path(td) / "cur", cs, only=every)
+        rest = [c_[3] if c_[2:3] == ["-i"] else c_[2] for c_ in cs.calls if c_[:2] == ["gh", "api"] and len(c_) > 2]
+        docs = [a_ for c_ in cs.calls for a_ in c_ if str(a_).startswith("query=")]
+        nr_c = {k_: mcs.man["sources"].get(k_, {}).get("not_reached", []) for k_ in every}
+        r["current state S3: the issue list asks open items only, and a closed issue it serves is read for nothing"] = \
+            rc == 0 and mcs.cur["state"] == "complete" and sorted(mcs.cur["items"].get("item batches", {})) == ["2-3"] \
+            and any("/issues?state=open&" in p_ for p_ in cs.fresh) and not any("state=all" in p_ or "state=closed" in p_ for p_ in cs.fresh if "/issues" in p_)
+        r["current state S5: a past run, its logs, check runs and artifacts are read for nothing: no call names actions/ or a check"] = \
+            cs.runs != [] and not any("/actions/" in p_ or "check-" in p_ for p_ in rest + cs.downloads) and "S5" in mcs.man["sources"]
+        r["current state history: no events, comment or force-push list is asked, and no query asks edits, a timeline or a status"] = \
+            not any(x_ in p_ for p_ in rest for x_ in ("/events", "comments", "/activity")) and docs != [] \
+            and not any(x_ in d_ for d_ in docs for x_ in ("userContentEdits", "timelineItems", "statusCheckRollup")) and all("body" in d_ for d_ in docs)
+        per_item = [node_fields(d_[len("query="):].split("issueOrPullRequest(")[k_]) for d_ in docs
+                    for k_ in range(1, d_.count("issueOrPullRequest(") + 1)]
+        r["current state S3 nodes: each comment, review and review-thread comment node asks body, and a thread asks its comments"] = \
+            len(per_item) == 2 and all([(c_, "body" in f_) for c_, f_ in n_ if "databaseId" in f_]
+                                       == [("comments", True), ("comments", True), ("reviews", True), ("comments", True)]
+                                       and [("comments" in f_) for c_, f_ in n_ if c_ == "reviewThreads"] == [True] for n_ in per_item)
+        r["current state S4: the alert lists ask open alerts only"] = \
+            all(any(f"/{k_}/alerts?state=open&" in p_ for p_ in cs.fresh) for k_ in ("code-scanning", "secret-scanning", "dependabot"))
+        r["current state not_reached: each source carries exactly one current state line naming an enumerator, and the manifest names the scope"] = \
+            all(len([x for x in nr_c[k_] if x.startswith("current state: ") and "enumerator: " in x]) == 1 for k_ in every) and mcs.man.get("scope") == m.SCOPE
+        gits = [c_ for c_ in cs.calls if c_[:1] == ["git"] and "fetch" in c_]
+        r["current state S2: one depth-1 fetch of main and no other ref, no ls-remote, no fetch by SHA"] = \
+            [c_[-1] for c_ in gits] == ["+refs/heads/main:refs/d18/heads/main"] and all("--depth=1" in c_ for c_ in gits) \
+            and mcs.man["sources"]["S2"]["units"]["main"] == {"enumerator": mcs.man["sources"]["S2"]["units"]["main"]["enumerator"], "universe": 1, "examined": 1}
+        r["current state prune: each depth-1 fetch is followed by a gc --prune=now of the same repository, and no wiki is asked when the row reports none"] = \
+            [c_[2:] for c_ in cs.calls if c_[:1] == ["git"]] == [gits[0][2:], [gits[0][2], "gc", "-q", "--prune=now"]] \
+            and not any("wiki" in str(c_) for c_ in cs.calls if c_[:1] in (["git"], ["new-bare"]))
+        wk = Stub(n_issues=0)
+        wk.has_wiki = True
+        mwk, _ = mirror(Path(td) / "wiki", wk, only=("S4",))
+        wg = [c_ for c_ in wk.calls if c_[:1] == ["git"]]
+        r["current state S4 wiki: a repository row with has_wiki is one depth-1 fetch of the wiki's HEAD and no other ref, then its prune"] = \
+            len(wg) == 2 and wg[0][3:] == ["fetch", "-q", "--depth=1", "https://example.invalid/o/r.wiki.git", "+HEAD:refs/d18/wiki"] \
+            and wg[0][2].endswith("wiki.git") and wg[1][2:] == [wg[0][2], "gc", "-q", "--prune=now"]
+        pf = Stub(n_issues=0)
+        pf.has_wiki = pf.gc_fail = True
+        mpf, _ = mirror(Path(td) / "prunefail", pf, only=("S2", "S4"))
+
+        def prune_lines(mm, s_):
+            return [x for x in mm.man["sources"][s_]["not_reached"] if "the prune of" in x]
+        r["current state prune failed: a gc that fails is exactly one not_reached line naming its repository, and a gc that succeeds is none"] = \
+            [x.split(":")[0] for x in prune_lines(mpf, "S2")] == ["the prune of git failed"] \
+            and [x.split(":")[0] for x in prune_lines(mpf, "S4")] == ["the prune of wiki.git failed"] \
+            and prune_lines(mcs, "S2") == prune_lines(mwk, "S4") == [] and wk.has_wiki
+        ra = Stub(n_issues=0)
+        mirror(Path(td) / "rel", ra, only=("S4",))
+        before = sorted(p_.name for p_ in (Path(td) / "rel" / "corpus" / "assets").iterdir())
+        ra.releases = [{"assets": [{"id": n, "name": f"r{n}.zip", "size": 4} for n in (900, 901)]}]  # 902's release deleted since
+        mra, rc = mirror(Path(td) / "rel", ra, only=("S4",))
+        r["current state S4 assets: an asset no longer listed is dropped from the kept answers and its files removed, the denominator the listed ones"] = \
+            before == ["900", "901", "902"] and rc == 0 and sorted(mra.cur["items"]["release assets"]) == ["900", "901"] \
+            and sorted(p_.name for p_ in (Path(td) / "rel" / "corpus" / "assets").iterdir()) == ["900", "901"] \
+            and mra.man["sources"]["S4"]["units"]["release assets"]["universe"] == 2
+        rf = Stub(n_issues=0)
+        mirror(Path(td) / "relfail", rf, only=("S4",))
+        rf.down = {"/releases?"}  # the list answers 502; the asset reads are not asked
+        mrf, rc2 = mirror(Path(td) / "relfail", rf, only=("S4",))
+        nr2 = [x for x in mrf.man["sources"]["S4"]["not_reached"] if x.startswith("release")]
+        on_disk2 = sorted(p_.name for p_ in (Path(td) / "relfail" / "corpus" / "assets").iterdir())
+        rf.down, rf.releases = set(), [{"assets": [{"id": n, "name": f"r{n}.zip", "size": 4} for n in (900, 901)]}]
+        mrf3, rc3 = mirror(Path(td) / "relfail", rf, only=("S4",))
+        r["current state S4 a failed releases list: every kept asset and its files stay, one line says so, and the next whole list drops again"] = \
+            rc2 == 0 and on_disk2 == ["900", "901", "902"] and sorted(mrf.cur["items"]["release assets"]) == ["900", "901", "902"] \
+            and nr2 == ["releases page 1: error: HTTP 502", "release assets: the releases list was not read whole, so no kept asset is dropped this pass"] \
+            and rc3 == 0 and sorted(mrf3.cur["items"]["release assets"]) == ["900", "901"] \
+            and sorted(p_.name for p_ in (Path(td) / "relfail" / "corpus" / "assets").iterdir()) == ["900", "901"] \
+            and not [x for x in mrf3.man["sources"]["S4"]["not_reached"] if x.startswith("release")]
+        rp = Stub(n_issues=0)
+        mirror(Path(td) / "relpause", rp, only=("S4",))
+        k0 = sum(1 for c_ in rp.calls if c_ != ["gh", "api", "rate_limit"])
+        rp.down = {"/releases?"}
+        rp.limit_at = {k0 + 6: Stub.inc(403, [("Retry-After", "600")], '{"message": "You have exceeded a secondary rate limit."}', "gh: (HTTP 403)\n")}
+        mpp, _ = mirror(Path(td) / "relpause", rp, only=("S4",))  # the repository row, four reads of the failing page, then the next list pauses
+        n1, paused = len(rp.calls), mpp.cur["state"]
+        mrp, rc = mirror(Path(td) / "relpause", rp, only=("S4",))  # the resume
+        r["current state S4 a failed releases list stays failed on a resume: its page is not asked again in the pass, and no kept asset is dropped"] = \
+            paused == "paused" and "/releases?" in rp.calls[n1 - 2][3] and rc == 0 and mrp.cur["state"] == "complete" and mrp.cur["pass"] == 2 \
+            and not [c_ for c_ in rp.calls[n1:] if len(c_) > 3 and "/releases?" in c_[3]] \
+            and sorted(mrp.cur["items"]["release assets"]) == ["900", "901", "902"] \
+            and sorted(p_.name for p_ in (Path(td) / "relpause" / "corpus" / "assets").iterdir()) == ["900", "901", "902"]
+        isf = Stub(n_issues=50)
+        mirror(Path(td) / "issfail", isf)
+        isf.down = {"/issues?"}
+        mif, _ = mirror(Path(td) / "issfail", isf)
+        r["current state S3 a failed issue list: no stored item batch is dropped, and one line says so"] = \
+            sorted(p_.stem for p_ in (Path(td) / "issfail" / "corpus" / "graphql" / "items").glob("*.json")) == ["1-30", "31-50"] \
+            and [x for x in mif.man["sources"]["S3"]["not_reached"] if x.startswith("item batches") or x.startswith("issues")] \
+            == ["issues page 1: error: HTTP 502", "item batches: the open issue list was not read whole, so no stored batch is dropped this pass"]
+        tg = throwaway_git()
+        genv = {**tg.throwaway_git_env(), "GIT_TERMINAL_PROMPT": "0"}
+
+        def real_git(argv, extra):
+            p_ = subprocess.run(argv, capture_output=True, text=True, env={**genv, **extra})
+            return p_.returncode, p_.stdout
+
+        def real_bare(path):
+            os.makedirs(path, exist_ok=True)
+            tg.throwaway_git_init(path, "-q", "--bare")
+        url = git_source(Path(td) / "src", genv)
+        first = subprocess.run(["git", "-C", str(Path(td) / "src"), "rev-parse", "HEAD"], env=genv, capture_output=True, text=True).stdout.strip()
+        for k_ in range(2):
+            rg = Stub(n_issues=0)
+            mg = m.Mirror(Path(td) / "realgit", run=rg.run, run_bytes=rg.run_bytes, git=real_git, http=rg.http, new_bare=real_bare,
+                          sleep=rg.sleep, now=lambda: rg.clock, repo="o/r", say=[].append)
+            rc_g = mg.s2(url, {})
+            if k_ == 0:
+                tip(Path(td) / "src", genv)
+        gm = str(Path(td) / "realgit" / "corpus" / "git")
+        held = subprocess.run(["git", "-C", gm, "cat-file", "-e", first], env=genv, capture_output=True).returncode
+        count = subprocess.run(["git", "-C", gm, "rev-list", "--count", "refs/d18/heads/main"], env=genv, capture_output=True, text=True).stdout.strip()
+        r["current state S2 real git: a second pass over a source one commit on holds its tip and not the first pass's tip"] = \
+            rc_g == 0 and held != 0 and count == "1"
+        nf = Stub()
+        nf.git_fail = True
+        mnf, rc = mirror(Path(td) / "curfail", nf, only=("S2",))
+        r["current state S2: a fetch of main that fails is a not_reached line and a non-zero exit"] = \
+            rc == 1 and mnf.man["state"] == "incomplete" and "the depth-1 fetch of main failed" in mnf.man["sources"]["S2"]["not_reached"] \
+            and mnf.man["sources"]["S2"]["units"]["main"]["examined"] == 0
+        n0 = len(cs.calls)
+        mirror(Path(td) / "cur", cs, only=("S3",))  # nothing changed: the same open items, the same batch key
+        q1 = [a_ for c_ in cs.calls[n0:] for a_ in c_ if str(a_).startswith("query=")]
+        cs.issues[1]["state"] = "closed"  # issue 2 closes after the pass
+        n0 = len(cs.calls)
+        mcs2, rc = mirror(Path(td) / "cur", cs, only=("S3",))
+        q2 = [a_ for c_ in cs.calls[n0:] for a_ in c_ if str(a_).startswith("query=")]
+        r["current state re-read: a new pass asks every open item's present state again, and an item closed since is read no more"] = \
+            len(q1) == 1 and "(number:2)" in q1[0] and "(number:3)" in q1[0] \
+            and rc == 0 and mcs2.cur["pass"] == 3 and sorted(mcs2.cur["items"]["item batches"]) == ["3-3"] and len(q2) == 1 \
+            and "issueOrPullRequest(number:3)" in q2[0] and "(number:2)" not in q2[0] \
+            and sorted(f_.stem for f_ in (Path(td) / "cur" / "corpus" / "graphql" / "items").glob("*.json")) == ["3-3"]
+        old_cursor = {"lists": {"issues": {"next": 2, "etags": {}, "done": False, "pages": 1}}, "calls": {}, "pass": 4, "state": "paused",
+                      "items": {"item batches": {"1-3": "ok"}, "run logs": {"900": "ok"}}}
+        old_unit = {"enumerator": "a windowed list", "universe": 7, "examined": 7}
+        old_manifest = {"window": {"spec": "days:30"}, "sources": {
+            "S5": {"units": {"run logs": old_unit, "artifacts": old_unit}, "not_reached": ["run logs 900: error"]},
+            "S2": {"units": {"refs": old_unit, "force-pushed commits": old_unit}, "not_reached": []}}}
+        era = ("run logs", "artifacts", "refs", "force-pushed commits")
+        for label, extra in (("a cursor paused under the 30-day window", {"window": {"spec": "days:30", "since": "2026-11-04T00:00:00Z"}}),
+                             ("a cursor paused before the window", {})):
+            ow, said_o = Stub(n_issues=3), []
+            cp_ = Path(td) / ("old" + str(len(extra))) / "corpus"
+            os.makedirs(cp_, mode=0o700)
+            (cp_ / "cursor.json").write_text(json.dumps({**old_cursor, **extra}))
+            (cp_ / "MANIFEST.json").write_text(json.dumps(old_manifest))
+            os.makedirs(cp_ / "logs" / "900", mode=0o700)
+            (cp_ / "logs" / "900" / "x.txt").write_text("a past run's log")
+            mo_, rc = mirror(cp_.parent, ow, said=said_o)
+            r[f"scope cursor: {label} resumes nothing: its corpus is cleared, a new pass starts at page 1, reads every open item again, and one line says so"] = \
+                rc == 0 and not (cp_ / "logs").exists() and mo_.cur["pass"] == 5 and mo_.cur["scope"] == m.SCOPE and "window" not in mo_.cur and "run logs" not in mo_.cur["items"] \
+                and sorted(mo_.cur["items"]["item batches"]) == ["1-3"] and sum(1 for c_ in ow.calls if "graphql" in c_[2:4]) == 1 \
+                and sum(1 for x in said_o if "a new pass starts" in x) == 1 and any("&page=1" in p_ for p_ in ow.fresh if "/issues?" in p_)
+            on_disk = json.loads((cp_ / "MANIFEST.json").read_text())
+            r[f"scope manifest: {label} with a MANIFEST.json of window-era units leaves a manifest holding none of them"] = \
+                rc == 0 and all(not any(u_ in s_.get("units", {}) for u_ in era) and "run logs 900: error" not in s_.get("not_reached", [])
+                                for man_ in (mo_.man, on_disk) for s_ in man_["sources"].values()) and "window" not in on_disk
+        np_, said_n = Stub(), []
+        np_.limit_at = {2: Stub.inc(403, [("Retry-After", "600")], '{"message": "You have exceeded a secondary rate limit."}', "gh: (HTTP 403)\n")}
+        mirror(Path(td) / "curpause", np_, said=said_n)
+        mn2, rc = mirror(Path(td) / "curpause", np_, said=said_n)
+        r["scope cursor null: a pass paused under the current scope resumes at its cursor, and no line says a new pass starts"] = \
+            rc == 0 and mn2.cur["pass"] == 1 and mn2.cur["state"] == "complete" and not any("a new pass starts" in x for x in said_n)
         sh = Stub(n_issues=250)
-        sh.clock = now_
-        mirror(Path(td) / "winshrink", sh)
+        mirror(Path(td) / "curshrink", sh)
         sh.issues = sh.issues[:50]
-        msh, rc = mirror(Path(td) / "winshrink", sh, window=m.DEFAULT_WINDOW)
-        r["window: a pass under a new cutoff counts only the pages its own walk stored, never a longer earlier pass's"] = \
-            rc == 0 and msh.man["sources"].get("S3", {}).get("units", {}).get("issues", {}).get("universe") == 50 and sorted(msh.cur["items"].get("item batches", {})) == ["1-30", "31-50"]
-    r["unmapped: only refs/ names outside heads, tags and pull count, each namespace once"] = \
-        m.unmapped("a\tHEAD\nb\trefs/heads/x\nc\trefs/notes/a\nd\trefs/notes/b\ne\trefs/pull/1/merge\n") == ["refs/notes/"]
+        msh, rc = mirror(Path(td) / "curshrink", sh)
+        r["current state: a list now shorter (items closed) counts only the pages this pass's walk stored, never a longer earlier pass's"] = \
+            rc == 0 and msh.man["sources"]["S3"]["units"]["issues"]["universe"] == 50 and sorted(msh.cur["items"]["item batches"]) == ["1-30", "31-50"]
     r["links: relative and absolute same-site links are kept, another host and a fragment are cut"] = \
         m.links(site, '<a href="b.html#x">b</a><img src="/site/i.png"><a href="http://example.invalid/site/c">c</a><a href="https://o.example/">o</a>') \
         == [site + "b.html", site + "i.png"]
@@ -1705,7 +1665,7 @@ def cases(m) -> dict[str, bool]:
 
 #: (needle, replacement, the case that must fail). One per predicate.
 MUTANTS = {
-    "cursor write at a pause": ('            self.save()\n            self.say(f"corpus_mirror: paused', '            self.say(f"corpus_mirror: paused', "downloads every run's logs once"),
+    "cursor write at a pause": ('            self.save()\n            self.say(f"corpus_mirror: paused', '            self.say(f"corpus_mirror: paused', "downloads every asset once"),
     "cursor write per page": ("            self.save()  # the cursor write: a resume starts at the page after the last one stored\n", "", "killed mid-list resumes"),
     "pause on a limit": ('        if wait is not None:\n            raise Paused(f"rate limit: the answer names a {wait:.0f} s wait")\n', "", "pauses the scan at its cursor"),
     "floor": ("            if low:\n                raise Paused(", "            if False:\n                raise Paused(", "under 60 % pauses"),
@@ -1742,9 +1702,6 @@ MUTANTS = {
     "reads only": ('        if not (gh_read.is_read(argv) or gh_read.is_query(query)) or', "        if", "a field write, a mutation"),
     "no search": (' or path.lstrip("/").split("?")[0].split("/")[0] == "search":', ":", "a search path"),
     "etag sent": ('st["etags"].get(str(n), ""))', '"")', "If-None-Match"),
-    "namespace exit": ("        return 1 if bad else 0\n", "        return 0\n", "a fourth namespace"),
-    "namespace line": ('        for ns in bad:\n            self.missed("S2", f"unmapped namespace {ns}")\n', "", "a fourth namespace"),
-    "by sha": ('                self.source("S2").setdefault("served_by_sha_only", []).append(sha)\n', "", "fetched by SHA once"),
     "traversal": ("not (target == base or target.startswith(base + os.sep)):", "False:", "a traversing member"),
     "link": ("        if stat.S_ISLNK(info.external_attr >> 16):\n", "        if False:\n", "a link and a ratio bomb"),
     "ratio": ("        if info.file_size > MAX_RATIO * max(info.compress_size, 1):\n", "        if False:\n", "a ratio bomb"),
@@ -1763,7 +1720,7 @@ MUTANTS = {
     "host write not a rule": ("                except OSError:\n                    raise\n", '                except OSError as e:\n                    return f"a member cannot be written ({type(e).__name__})"\n', "its file system is full"),
     "partial removed": ("            if not whole:\n                shutil.rmtree(dest, ignore_errors=True)\n", "            pass\n", "what was written before it is removed"),
     "partial of a refused removed": ("            if not whole:\n", "            if False:\n", "a member that cannot be read"),
-    "read once": ('                        self.missed(s, f"{name} {i}: {done[i]}")\n                    continue\n', '                        self.missed(s, f"{name} {i}: {done[i]}")\n', "a later pass reads none of them again"),
+    "read once": ('                        self.missed(s, f"{name} {i}: {done[i]}")\n                    continue\n', '                        self.missed(s, f"{name} {i}: {done[i]}")\n', "a later pass downloads none of them again"),
     "host failure caught": ("                except (OSError, MemoryError) as e:\n", "                except MemoryError as e:\n", "its file system is full"),
     "memory failure caught": ("                except (OSError, MemoryError) as e:\n", "                except OSError as e:\n", "memory running out"),
     "host failure is no answer": ('HOST_FAILED = "error: this host failed"', 'HOST_FAILED = "refused: this host failed"', "its file system is full"),
@@ -1775,35 +1732,47 @@ MUTANTS = {
     "no answer is asked again": ("if not answered(state)]:", "if False]:", "is read again by the next"),
     "an answer is kept": ("if not answered(state)]:", "if True]:", "reads no answered unit again"),
     "refused is an answer": (' or state.startswith("refused: ")', "", "a refused archive is an answer"),
-    "gone is an answer": ('ANSWERED = ("ok", "gone")', 'ANSWERED = ("ok",)', "a commit found gone is an answer"),
+    "gone is an answer": ('ANSWERED = ("ok", "gone")', 'ANSWERED = ("ok",)', "an asset found gone is an answer"),
     "an error is no answer": ("    return state in ANSWERED or", "    return True or", "is read again by the next"),
     "judged whole": ("        why = archive_refusal(zf, dest)\n        if why:\n            return why\n", "", "nothing of them is extracted"),
-    "expired": ('            if arts[i].get("expired"):\n                return "gone"\n', "", "an expired artifact is gone"),
     "site prefix": ("                    if nxt.startswith(self.site) and nxt not in seen:\n", "                    if nxt not in seen:\n", "stays on the site's own prefix"),
     "owner-only files": ("        os.chmod(tmp, 0o600)\n", "        os.chmod(tmp, 0o644)\n", "the files are owner-only"),
-    "new pass": ('                st["next"], st["done"] = 1, False\n', "                pass\n", "re-reads every list"),
-    "window: S3 since asked": ('&since={self.since}"', '"', "the lists ask since="),
-    "window: S3 old dropped": ('        issues = [i for i in listed if not self.early(i, "updated_at")]\n', "        issues = listed\n", "the lists ask since="),
-    "window: at the cutoff is in": ("return t is not None and t < epoch(self.since)", "return t is not None and t <= epoch(self.since)", "the lists ask since="),
-    "window: newest-first stop": (" or (newest and self.ends_before(rows, newest))", "", "the lists ask since="),
-    "window: newest-first only": ("bool(stamps) and stamps == sorted(stamps, reverse=True) and", "bool(stamps) and", "not served newest first"),
-    "window: S5 created asked": ('else f">={self.since}")', 'else "")', "created>= the cutoff"),
-    "window: S5 old run dropped": ('                    if self.early(r, "created_at"):\n', "                    if False:\n", "created>= the cutoff"),
-    "window: success skipped": ('            order = [i for i in order if runs[i].get("conclusion") != "success"]\n', "            order = list(order)\n", "a successful run's logs"),
-    "window: failure read": ('            order = [i for i in order if runs[i].get("conclusion") != "success"]\n',
-                             '            order = [i for i in order if runs[i].get("conclusion") not in ("success", "failure")]\n', "a failed run's are read"),
-    "window: success counted": ('            for kind in ("logs", "check runs"):\n', '            for kind in ():\n', "a successful run's logs"),
-    "window: artifacts of the window's runs": (" and (not self.since or str((a.get(\"workflow_run\") or {}).get(\"id\")) in runs)}", "}", "regardless of conclusion"),
-    "window: artifacts regardless of conclusion": ('.get("id")) in runs)}', '.get("id")) in order)}', "regardless of conclusion"),
-    "window: line written": ("        nr[:] = [x for x in nr if not x.startswith(head)] + [head + text]\n", "        nr[:] = [x for x in nr if not x.startswith(head)]\n", "each carry one line naming the cutoff"),
-    "window: old release dropped": ('        releases = [r for r in listed if not self.early(r, "published_at")]\n', "        releases = listed\n", "an old release's asset is not read"),
-    "window: --full asked": ('    if full:\n        return "full"\n', '    if False:\n        return "full"\n', "--full asks no window"),
-    "window: --full reads all": ('    if spec == "full":\n        return None\n', '    if spec == "full":\n        return stamp(start - 30 * 86400)\n', "--full reads everything"),
-    "window: exclusive": ('    if since is not None and full:\n', '    if False:\n', "both or a stamp with no zone"),
-    "window: cursor across windows": ('        if self.cur["state"] not in ("new", "complete") and saved["spec"] != self.window:\n', "        if False:\n", "not resumed under another"),
-    "window: a cursor from before the window": ('saved = self.cur.setdefault("window", {', 'saved = self.cur.get("window", {', "resumes under --full as a full pass"),
-    "window: cutoff kept on resume": ('        self.since = self.cur["window"]["since"]  #', "        self.since = cutoff(self.window, self.now())  #", "the cutoff its pass started with"),
-    "window: pages of another cutoff": ('                    st["pages"] = 0  #', "                    pass  #", "counts only the pages its own walk"),
+    "new pass": ('st["next"], st["done"], st["failed"], st["pages"] = 1, False, False, 0', "pass", "re-reads every list"),
+    "pages of a shorter list": ('st["next"], st["done"], st["failed"], st["pages"] = 1, False, False, 0', 'st["next"], st["done"], st["failed"] = 1, False, False', "counts only the pages this pass"),
+    "S2 depth one": ('"fetch", "-q", "--no-tags", "--depth=1", origin', '"fetch", "-q", "--no-tags", origin', "one depth-1 fetch of main"),
+    "S2 main only": ('"+refs/heads/main:refs/d18/heads/main"]', '"+refs/heads/*:refs/d18/heads/*"]', "one depth-1 fetch of main"),
+    "S2 fetch failure": ('            self.missed("S2", "the depth-1 fetch of main failed")\n            return 1\n', "            pass\n", "a fetch of main that fails"),
+    "S3 open asked": ('"issues?state=open&sort=created', '"issues?state=all&sort=created', "asks open items only"),
+    "S3 closed dropped": ('\n                         and i.get("state", "open") == "open")', ")", "asks open items only"),
+    "S3 re-read each pass": ('            self.cur["items"].pop("item batches", None)  #', "            pass  #", "present state again"),
+    "S4 open alerts": ('"dependabot/alerts?state=open"', '"dependabot/alerts"', "ask open alerts only"),
+    "zip extracted": ('        if str(assets[i].get("name", "")).lower().endswith(".zip"):', "        if False:", "extracted once"),
+    "scope line": ('        self.missed(s, "current state: " + text)\n', "        pass\n", "exactly one current state line"),
+    "scope cursor": ('        if self.cur.get("scope") != SCOPE and self.cur["state"] != "new":', "        if False:", "resumes nothing"),
+    "scope corpus cleared": ("            shutil.rmtree(self.dir)  #", "            pass  #", "resumes nothing"),
+    "scope manifest reset": ('            self.man = {"sources": {}}\n', "", "leaves a manifest holding none of them"),
+    "wiki depth one": ('"fetch", "-q", "--depth=1", base + ".wiki.git", "+HEAD:refs/d18/wiki"]', '"fetch", "-q", "--prune", base + ".wiki.git", "+refs/*:refs/*"]',
+                       "one depth-1 fetch of the wiki's HEAD"),
+    "review-thread body": ("nodes{databaseId author{login} path body}", "nodes{databaseId author{login} path}", "review-thread comment node asks body"),
+    "prune after S2": ('        self.prune("S2", mirror)\n', "", "not the first pass's tip"),
+    "prune run": ('        if self.git(["git", "-C", repo, "gc", "-q", "--prune=now"], {})[0] != 0:', "        if False:", "followed by a gc --prune=now"),
+    "prune failure reported": ('            self.missed(s, f"the prune of {Path(repo).name} failed', '            (s, f"the prune of {Path(repo).name} failed',
+                               "a gc that fails is exactly one not_reached line"),
+    "prune exit code read": ('"--prune=now"], {})[0] != 0:', '"--prune=now"], {})[1] != 0:', "a gc that succeeds is none"),
+    "wiki pruned": ('            else:\n                self.prune("S4", wiki)\n', "", "then its prune"),
+    "assets kept dropped": ("                del kept[i]  # an asset no longer listed", "                pass  # an asset no longer listed", "dropped from the kept answers"),
+    "asset files dropped": ("                    shutil.rmtree(stale) if stale.is_dir() else stale.unlink()  #", "                    pass  #", "dropped from the kept answers"),
+    "releases drop gated": ('        if self.listed("releases"):', "        if True:", "a failed releases list"),
+    "issues drop gated": ('        if self.listed("issues"):', "        if True:", "a failed issue list"),
+    "releases kept said": ('            self.missed("S4", "release assets: the releases', '            ("S4", "release assets: the releases', "a failed releases list"),
+    "issues kept said": ('            self.missed("S3", "item batches: the open', '            ("S3", "item batches: the open', "a failed issue list"),
+    "list failure recorded": ('                st["done"] = st["failed"] = True\n', '                st["done"] = True\n', "a failed releases list"),
+    "list failure ends the walk": ('                st["done"] = st["failed"] = True\n', '                st["failed"] = True\n', "stays failed on a resume"),
+    "list failure read": ('        return bool(st.get("done")) and not st.get("failed")', '        return bool(st.get("done"))', "a failed releases list"),
+    "list failure reset": ('st["next"], st["done"], st["failed"], st["pages"] = 1, False, False, 0', 'st["next"], st["done"], st["pages"] = 1, False, 0',
+                           "the next whole list drops again"),
+    "scope cursor reset": ('            self.cur = {"lists": {}, "items": {}, "calls": {}, "pass": self.cur.get("pass", 0), "state": "complete"}',
+                           '            self.cur["state"] = "complete"', "resumes nothing"),
 }
 
 
@@ -1832,6 +1801,7 @@ def self_test(path: Path, mutants: bool = True) -> int:
                 continue
             with tempfile.TemporaryDirectory() as td:
                 shutil.copy(path.with_name("gh_read.py"), Path(td) / "gh_read.py")
+                shutil.copy(path.resolve().parents[3] / "tests" / "throwaway_git.py", Path(td) / "throwaway_git.py")
                 mp = Path(td) / path.name
                 mp.write_text(code.replace(old, new) + sep + tail)
                 p = subprocess.run([sys.executable, "-I", str(mp), "--self-test", "--no-mutants"],
diff --git a/tools/audit/seat/instruments/corpus_mirror.py.md b/tools/audit/seat/instruments/corpus_mirror.py.md
index 9a4bbf3737..e577a2a17d 100644
--- a/tools/audit/seat/instruments/corpus_mirror.py.md
+++ b/tools/audit/seat/instruments/corpus_mirror.py.md
@@ -2,12 +2,16 @@
 
 - `corpus_mirror.py` — reads every published source of the repository once
   into `<private root>/corpus/` for an owner-only dimension's seats, which
-  call nothing themselves: refs and history into a bare mirror, GitHub's text
-  as stored pages and GraphQL batches, releases, the published site, alert
-  lists, and each workflow run's logs, check runs and artifacts. Started by
+  call nothing themselves. Its scope is the present published state, no
+  GitHub history (owner order, 2026-12-09): main's tip, one depth-1 fetch, into
+  a bare mirror, open issues and pull requests with their
+  comments, reviews and review comments as stored pages and GraphQL batches,
+  releases and their assets, the published site, the open alert lists,
+  labels and milestones. Workflow runs, logs, check runs and artifacts
+  are not read. Started by
   `owner_only.py launch`; by hand:
 
-        python3 -I tools/audit/seat/corpus_mirror.py run --private-root <dir> --token-fd 3 [--own-identity] [--only S2,S3,S4,S5] [--since <ISO UTC> | --full] 3< <token file>
+        python3 -I tools/audit/seat/corpus_mirror.py run --private-root <dir> --token-fd 3 [--own-identity] [--only S2,S3,S4,S5] 3< <token file>
         python3 -I tools/audit/seat/corpus_mirror.py cost --private-root <dir>
 
   - **The read budget is `gh_read.py`'s**, its constants `BATCH`, `MIN_GAP_S`,
@@ -17,19 +21,19 @@
     `paused` and exits 0; the next run resumes there. Every page is cached
     with its ETag and re-read with `If-None-Match`. It issues no search and no
     write, or stops.
-  - **The window** (owner order, 2026-12-04): by default a pass reads S3, S4's
-    releases and S5 from the last `WINDOW_DAYS` (30) days before it starts;
-    `--since` names the cutoff, `--full` reads every row. S3's issue and
-    comment lists ask `since=`, so GraphQL reads only the window's issues and
-    pull requests; the newest-first issue events list stops after its first
-    page ending before the cutoff. S5 asks `created=>=`, reads artifacts of
-    the window's runs only, and inside the window skips the logs and check
-    runs of a successful run (`SUCCESS_SCOPE`). S2, the site, the plan page
-    and the alert lists are read whole. Each skip is a `window:` not_reached
-    line per source (and per skipped kind) naming the cutoff and an
-    enumerator. The cursor keeps the window and its cutoff: a resume keeps
-    them; a run under another window resumes nothing, starts a new pass and
-    prints `nothing is resumed`.
+  - **The scope** (owner order, 2026-12-09) is the only one; there is no
+    window. S2 is one `git fetch --depth=1` of main, with no other ref,
+    no `ls-remote` and no force-push activity list, then `git gc --prune=now`, so an
+    earlier pass's tip keeps no object. S3 lists `issues?state=open` and asks GraphQL,
+    per batch of open items, for their comments, reviews and review comments;
+    a new pass asks every batch again, as GraphQL serves no ETag. S4 reads
+    releases (a zip asset is extracted, not stored whole; one no longer listed is dropped
+    with its files, and only after a releases list read whole: a failed list drops none), the site, the open alert lists,
+    labels and milestones, and the wiki at depth 1, pruned as S2 is. S5 reads nothing.
+    Each source carries one `current state:` not_reached line naming what the scope
+    leaves out and its enumerator. A cursor written under the old window
+    (no `scope` key) starts a new pass on a cleared corpus, printing one line
+    that says so; a list that shrank counts no stored page past its end.
   - **GraphQL is paced by cost.** Each query asks `rateLimit{cost remaining
     limit resetAt}`; after one of cost c the next waits c*3600/limit s (at
     most the hourly limit an hour). When the last cost would take what
@@ -61,9 +65,10 @@
   `--self-test`: pause and exact resume under a secondary limit and a spent
   bucket, GraphQL pacing proportional to cost, the sleep to a reset under an
   hour and the pause past it, the one secondary-limit retry, the cost cap,
-  the floor, the namespace assertion, hostile and unreadable archives, the
+  the floor, hostile and unreadable archives, the
   re-read of a unit that answered an error or that this host failed on, the
-  window (an old issue dropped, runs filtered by created date, a successful
-  run's logs skipped and counted, artifacts read whatever the conclusion, the
-  not_reached line naming the cutoff, `--full` reading everything, no resume
-  across windows), and one mutant per predicate.
+  scope (a closed issue and a past run are not read, one depth-1 fetch of
+  main, open alerts, one `current state:` line per source, an old-window
+  cursor cleared with one line, a shrunk list, every open item asked again),
+  and one
+  mutant per predicate.
diff --git a/tools/audit/seat/instruments/owner_only.py.md b/tools/audit/seat/instruments/owner_only.py.md
index efac7b75ba..bd17b50fb3 100644
--- a/tools/audit/seat/instruments/owner_only.py.md
+++ b/tools/audit/seat/instruments/owner_only.py.md
@@ -9,13 +9,13 @@
 
         python3 -I tools/audit/seat/owner_only.py launch --private-root <abs dir, mode 700> \
           --owner-identity <the directory the App keys live in> [--deploy-key <file>]... \
-          --model-env <the model credential's variable> --token-fd 3 [--since <ISO UTC> | --full] -- <session command> 3< <read token file>
+          --model-env <the model credential's variable> --token-fd 3 -- <session command> 3< <read token file>
 
   It builds the session's environment from an allow-list under the private
   root, runs `corpus_mirror.py` first with the read credential on the
   descriptor, and starts the session only between two green probes.
-  `--skip-mirror` reuses a corpus already there. The mirror's window passes
-  through: none is its 30-day default, `--since` a cutoff, `--full` a full scan.
+  `--skip-mirror` reuses a corpus already there. The mirror takes no window:
+  its one scope is the repository's present published state.
   - **`probe --private-root <dir>`** exits 0 only when the running account can
     read no owner identity directory or deploy key, gets no password from
     `git credential fill`, holds no agent socket, private key or
@@ -40,6 +40,6 @@
     it, an owner path mistyped below a directory the account cannot enter,
     and, on a host with one account, the two-account property itself.
   `--self-test`: the probe over a fixture view of an account and over the
-  real `Host` with the real git, the allow-list, the launch order, the window
-  passed to the mirror, and one
+  real `Host` with the real git, the allow-list, the launch order, the mirror
+  started with no window flag, and one
   mutant per predicate.
diff --git a/tools/audit/seat/owner_only.py b/tools/audit/seat/owner_only.py
index fe056ba799..cce86d9a78 100755
--- a/tools/audit/seat/owner_only.py
+++ b/tools/audit/seat/owner_only.py
@@ -2,7 +2,7 @@
 """The launcher of an owner-only audit dimension, and the probe that refuses a session able to publish.
 
     python3 -I owner_only.py launch --private-root DIR --owner-identity DIR [--deploy-key FILE]...
-                                    --model-env NAME [--token-fd N [--since ISO-UTC | --full] | --skip-mirror] -- <session command>
+                                    --model-env NAME [--token-fd N | --skip-mirror] -- <session command>
     python3 -I owner_only.py probe --private-root DIR
     python3 -I owner_only.py --self-test [--no-mutants]
 
@@ -25,9 +25,9 @@ this file is the only way a session of that account starts.
   3. runs the probe in that environment and stops on any line;
   4. runs tools/audit/seat/corpus_mirror.py, the one process that reads
      GitHub, handing it the read credential on --token-fd; the session never
-     sees that descriptor (--skip-mirror reuses a corpus already there), and
-     the window: by default the mirror's last 30 days, `--since` another
-     cutoff, `--full` every row (owner order, 2026-12-04);
+     sees that descriptor (--skip-mirror reuses a corpus already there). The
+     mirror reads the repository's present state only and takes no window
+     (owner order, 2026-12-09): its own docstring states the scope;
   5. runs the probe again and replaces itself with the session command.
 
 `probe` exits 0 only when every line below is quiet. A line names a path or a
@@ -322,10 +322,6 @@ def launch(a, parent_env, view_of=Host, run_mirror=None, exec_=os.execvpe, say=p
     if (a.token_fd is None) == (not a.skip_mirror):
         say("owner_only: REFUSED give exactly one of --token-fd (the mirror reads GitHub first) and --skip-mirror")
         return 2
-    if a.since is not None and a.full:
-        say("owner_only: REFUSED --since and --full are exclusive")
-        return 2
-    window = ["--full"] if a.full else ["--since", a.since] if a.since is not None else []  # none: the mirror's default, 30 days
     try:
         env = session_env(root, a.model_env, parent_env)
     except ValueError as e:
@@ -346,7 +342,7 @@ def launch(a, parent_env, view_of=Host, run_mirror=None, exec_=os.execvpe, say=p
             say(f"owner_only: REFUSED --skip-mirror and no {os.path.join(root, MANIFEST)}")
             return 1
     else:
-        rc = (run_mirror or _run_mirror)(root, a.token_fd, env, window)
+        rc = (run_mirror or _run_mirror)(root, a.token_fd, env)
         if rc != 0:
             say(f"owner_only: REFUSED the corpus mirror exited {rc}; no session started")
             return 1
@@ -357,10 +353,10 @@ def launch(a, parent_env, view_of=Host, run_mirror=None, exec_=os.execvpe, say=p
     return 0
 
 
-def _run_mirror(root: str, token_fd: int, env: dict, window: list) -> int:
+def _run_mirror(root: str, token_fd: int, env: dict) -> int:
     """The mirror holds the read credential on a descriptor; the descriptor is closed before the session starts."""
     try:
-        return subprocess.run([sys.executable, "-I", str(MIRROR), "run", "--private-root", root, "--token-fd", str(token_fd)] + window,
+        return subprocess.run([sys.executable, "-I", str(MIRROR), "run", "--private-root", root, "--token-fd", str(token_fd)],
                               env=env, pass_fds=(token_fd,)).returncode
     finally:
         try:
@@ -384,8 +380,6 @@ def main(argv: list[str]) -> int:
     ap.add_argument("--model-env", default="")
     ap.add_argument("--token-fd", type=int)
     ap.add_argument("--skip-mirror", action="store_true")
-    ap.add_argument("--since", help="the mirror reads S3, S4 releases and S5 from this ISO UTC stamp on (default: the last 30 days)")
-    ap.add_argument("--full", action="store_true", help="the mirror reads every row: a full scan")
     a = ap.parse_args(argv)
     a.session = session
     if a.cmd == "probe":
@@ -731,7 +725,7 @@ def cases(m) -> dict[str, bool]:
         def run_launch(view_change=None, mirror_rc=0, **over):
             trace, said = [], []
             a = argparse.Namespace(private_root=root, owner_identity=[owner_id], deploy_key=[deploy], model_env="MODEL_KEY",
-                                   token_fd=7, skip_mirror=False, session=["session", "--flag"], since=None, full=False)
+                                   token_fd=7, skip_mirror=False, session=["session", "--flag"])
             for k, val in over.items():
                 setattr(a, k, val)
 
@@ -742,8 +736,8 @@ def cases(m) -> dict[str, bool]:
                     setattr(v, k, val)
                 return v
 
-            def mirror(rt, fd, e, window):
-                trace.append(("mirror", fd, sorted(e), window))
+            def mirror(rt, fd, e):
+                trace.append(("mirror", fd, sorted(e)))
                 return mirror_rc
 
             def exec_(prog, argv_, e):
@@ -756,9 +750,17 @@ def cases(m) -> dict[str, bool]:
             rc == 0 and [t if isinstance(t, str) else t[0] for t in trace] == ["probe", "mirror", "probe", "exec"] \
             and trace[1][1] == 7 and trace[3][1:3] == ("session", ["session", "--flag"]) and trace[3][3] == env \
             and "GH_TOKEN" not in trace[3][3] and secret not in said
-        windows = [[t[3] for t in run_launch(**o)[1] if t[0] == "mirror"] for o in ({}, {"since": "2026-11-01T00:00:00Z"}, {"full": True})]
-        r["launch window: the mirror gets no window (its 30-day default), --since its stamp, --full a full scan; both are refused before any probe"] = \
-            windows == [[[]], [["--since", "2026-11-01T00:00:00Z"]], [["--full"]]] and run_launch(since="2026-11-01T00:00:00Z", full=True)[:2] == (2, [])
+        def parse_exit(*flags):
+            import contextlib
+            import io
+            try:
+                with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
+                    m.main(["launch", "--private-root", os.path.join(td, "no-such-root"), "--token-fd", "7", *flags, "--", "session"])
+            except SystemExit as e:
+                return e.code
+            return None
+        r["launch takes no window: --since and --full are no flags (owner order 2026-12-09); the mirror reads current state only"] = \
+            parse_exit("--since", "2026-11-01T00:00:00Z") == 2 and parse_exit("--full") == 2 and parse_exit() is None
         rc, trace, said = run_launch(view_change={"files": {deploy}})
         r["launch: a red probe starts neither the mirror nor the session"] = rc == 1 and trace == ["probe"] and "REFUSED" in said
         rc, trace, said = run_launch(mirror_rc=3)
@@ -847,9 +849,6 @@ MUTANTS = {
     "second probe": ('    if refused("before the session"):\n        return 1\n', "", "probe, mirror with the descriptor, probe again"),
     "mirror rc": ("        if rc != 0:\n", "        if False:\n", "mirror that fails"),
     "manifest": ("        if not os.path.isfile(os.path.join(root, MANIFEST)):\n", "        if False:\n", "no corpus manifest"),
-    "window: since passed": ('else ["--since", a.since] if a.since is not None else []', "else []", "launch window"),
-    "window: full passed": ('    window = ["--full"] if a.full else', "    window = [] if a.full else", "launch window"),
-    "window: exclusive": ("    if a.since is not None and a.full:\n", "    if False:\n", "launch window"),
     "one of": ("    if (a.token_fd is None) == (not a.skip_mirror):\n", "    if False:\n", "both or neither"),
     "umask": ("    old = os.umask(0o077)\n", "    old = os.umask(0o022)\n", "owner-only, the shim is installed"),
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
