# Review packet #4067
head: 900316db898276b19b692f371b6832cb139b44cb
base: f6ac703681eb68fc7d03ea01a0b4e97d13dccf40

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=145902488987 success
arch-score / arch-score id=145972679312 success
budget-raise-gate / budget-raise-gate id=145972710504 failure
cancel-superseded id=145972678415 success
codeql id=145972678827 skipped
codeql / Analyze (actions) id=145949437390 success
codeql / Analyze (javascript-typescript) id=145949437296 success
codeql / Analyze (python) id=145949437270 success
gate id=145972678856 failure
governance id=145972679190 skipped
governance / env-matrix id=145949437256 success
governance / instrument-self-tests id=145949437262 success
governance / policy-docs id=145949437244 success
governance / record id=145949438698 skipped
governance / wave-script id=145949437316 success
hassfest id=145972679154 skipped
hassfest / hassfest id=145949437283 success
kernel-points id=145972679303 skipped
pr-contract / pr-contract id=145972679815 success
prelude id=145972678680 success
sweep-self id=145973039011 skipped
tests id=145972679274 skipped
tests / arch-instrument id=145950351917 success
tests / briefs id=145949437346 success
tests / browser id=145950351929 success
tests / ci-ratchet id=145971263494 skipped
tests / claims-autofix id=145961343522 skipped
tests / closure-scope id=145949437317 success
tests / closures id=145950351979 success
tests / closures-autofix id=145971263408 skipped
tests / coverage id=145950351880 success
tests / coverage-ratchet id=145963210649 success
tests / fast (3.14, 1/4) id=145950351904 success
tests / fast (3.14, 2/4) id=145950351908 success
tests / fast (3.14, 3/4) id=145950351921 success
tests / fast (3.14, 4/4) id=145950351934 success
tests / graders-head-copy id=145963211368 success
tests / lane-proofs id=145963210661 success
tests / mutation id=145949437294 success
tests / mutation-autofix id=145966365051 skipped
tests / mutation-pins id=145966364663 skipped
tests / nightly-ha id=145950353034 skipped
tests / nightly-status id=145949437281 success
tests / replay id=145950351928 failure
tests / typing id=145950351950 success
validate id=145972678775 skipped
validate / validate-hacs id=145949437195 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4067's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
required-red: required context `gate` concluded failure at 900316db898276b19b692f371b6832cb139b44cb (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4067's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
NOTE body item 1199c51d: R11-OUTSIDE-HYBRID-SOURCE: R11-OUTSIDE-HYBRID-SOURCE resolved on origin/handoff/audit-r11-roster
NOTE body item 80bfe324: dismissed:M2 reads only the owner's local store, and the design routes its trigger to the designer, not to a fixer
NOTE body item 7b4e34e1: dismissed:corrected in the tree where it is measured; the design is closed
NOTE body item 9dbce653: dismissed:recorded for the orchestrator's round-end friction count; the code head is the plain chain on `handoff/r11-owner-wood-cost-saving
NOTE body item eaba98ed: dismissed:recorded for the orchestrator's round-end friction count; the instrument's `cmd_scripts` reads the argv it is given
NOTE body item a74d8a6c: dismissed:recorded for the orchestrator's round-end friction count; the code head is the plain chain on `handoff/r11-owner-wood-cost-saving
NOTE body item d81900db: dismissed:recorded for the orchestrator's round-end friction count; the step ref is the resume point the brief already names
NOTE body item 7ce1a466: dismissed:recorded for the orchestrator's round-end friction count; the code head is the plain chain on `handoff/r11-owner-wood-cost-saving
NOTE body item 47c83cfb: dismissed:recorded for the orchestrator's round-end friction count; the code head is on `handoff/r11-owner-wood-cost-saving
CARRY-AUDIT: 9 finding item(s): 9 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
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
  ok         node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         tests/plan_view.py
             `tests/plan_view.py` is in the tree at this head
  ok         node tests/card_drift.mjs
             `tests/card_drift.mjs` is in the tree at this head
  ok         tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  unverified bash tools/audit/seat/cloud-setup.sh --kernels bash -c 'PYTHONPATH=tests/hastub python3 tests/features_surface.py'
             bash runs an inline script rather than a file
  ok         PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_wood_cost_saving.py
             `dev/audit/harnesses/r11_owner_wood_cost_saving.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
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

FIGURES: 42 resolved, 4 not verified, 0 refused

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


## Review scope: delta (later round over the reviewed head 18a499c9f19caf153b93fa46edb117a6551571b6)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at 18a499c9f19caf153b93fa46edb117a6551571b6
Fix review: blocked 18a499c9f19caf153b93fa46edb117a6551571b6 class-open: axis d12 unenumerated (e.g. wood removed after months were booked with it: a priced month still subtracts firewood with no saving_wood_cost, and an unpriced month withholds its saving with no label)

bus-nonce: 96967c371d2d871dd6fbf5ff3c343e07

Round 2 (scope: delta over the reviewed head 7c412fc19c87). Head measured: 18a499c9f19caf153b93fa46edb117a6551571b6, which is the PR's live head (`ev/HEAD.txt`). `review_carry.py 7c412fc19c87 18a499c9f19c` printed `FRESH-REVIEW`. The PR's own delta is c5652137bb, 214fcee22c, f0279f4666, 2b35061372 and 8ecf274f43, plus main merges.

## Block

- **D12 row missing: wood configured, then removed, with months already booked (custom_components/heatpump_optimizer/ledger.py `MonthlyLedger._fuel_columns`, reached through `coordinator.py` `savings_months(..., wood_configured=wood_furnace_on(config))`).** This round makes every surface read the month row's own `saving_wood_cost` (the receipt event, the card's receipt, the table badge and the page notes). That resolves round 1's block for houses that keep wood configured. But the row writes the label only `if wood_configured`, and `wood_configured` is the config in force now, not the month's. The fuel line and the `_unpriced_hours` meta stay in the stored month. The reviewer's probe `ev/probe_wood_removed.py` (output in `ev/probe_wood_removed.out`, run with `PYTHONPATH=tests/hastub:custom_components:tests` at the head) shows two cases:
  - A priced wood month read after wood is removed: `{'savings_sek': -78.42, 'fuel_sek': {'wood': 118.42}, 'saving_wood_cost': 'ABSENT'}`. The saving still subtracts 118.42 SEK of estimated firewood, but no label says so. The receipt event omits the key, and the card shows no note and no badge.
  - An unpriced wood month read after wood is removed: `{'savings_sek': None, 'fuel_sek': 'ABSENT', 'saving_wood_cost': 'ABSENT'}`. The saving is withheld, because `_unpriced_hours` meta still makes `unpriced` true, but there is no badge and no note to say why. This is round 1's "withheld wood months go unexplained" on the absent end of the secondary-heat axis.
  - Null control: the same two ledgers read with wood configured give `estimated` and `not_counted` with the same figures.

  The body's D12 matrix has row 8 for wood configured mid-month, but no row for wood removed after booking. Before this PR, no month subtracted fuel, so the removal case had nothing to label. This PR introduces it. A likely repair: the row's label is decided by the month's own record (`FUEL_BASIS_META`, a `savings_fuel_*` line or an `_unpriced_hours` meta present), not by `wood_configured`, and the matrix row has its check on both the ledger and the card.
- **Rule C of the round's vacuous probe** (`ev/vacuous_probe.txt`: `VACUOUS-PROBE: FAIL -- 7 changed production file(s); rule A 0, B 0, C 11`). The body records no result for 11 line reverts against the merge base 004f30d3f57a. The reviewer ran all 11 with `mutant_run.py --spec ev/vacuous_probe_spec.json` and the cmd `features_surface.py && features_plan.py`, NULL first (`ev/vacuous_probe_mutant_run.txt`):
  - KILLED: coordinator.py:9886, ledger.py:221, 386, 387, 590, 596 and 597.
  - SURVIVED: ledger.py:368 (`pending: Mapping[str, Any],` restored to `dict[str, float | None]`), ledger.py:410 (`-> bool:` restored to `-> None:`) and ledger.py:425 (`return False` restored to `return`). The reviewer reads all three as equivalent: two are annotations, and the one caller (`observe_spot_and_settle_savings`) reads the result only by truth. As equivalent survivors under `custom_components/`, they still owe a `survivor_triage` record and an answer in the body.
  - SURVIVED under this driver: notifier.py:324 (`_event_data(...)` restored to the `EVENT_DATA` comprehension). This one is not equivalent: a house without wood would fire `saving_wood_cost: null`. `tests/features.py:75974` asserts that fired keys exclude `OPTIONAL_EVENT_DATA`, so it likely kills the mutant. The reviewer did not run it, because the body measures that script at 1033 s. The body owes the kill record.

## Findings

- Instrument friction: `review_packet.py render` printed `REFUSE head-ready ... classify unreadable (rc 2): REFUSE head: could not read #4067's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions`. In the same session, a direct `merge_train.py classify 18a499c9f19c --pr 4067` read the head and printed `APPROVAL-OWED` with rc 4 (`ev/classify.txt`). So the packet's `head-ready` and `required-red` refusals on this seat measure the packet's own read path, not the head. Carry: dismissed: instrument friction recorded for the orchestrator's round-end friction count; the direct classify read the head

## Evidence

- RESULT delta mutants (reviewer's `ev/mutants_delta.py`; each is one textual edit in a worktree at the head, then restored):
  - Python, cmd `features_surface.py`: SURVIVED NULL_py; KILLED r1_receipt_label_from_payload, r2_receipt_label_dropped, m2_fuel_unscaled, m4_basis_every_booking and m11_no_tank_top (`ev/mutants_delta_py.txt`).
  - Card, cmd `card.mjs`: SURVIVED NULL_js; KILLED c1_receipt_from_sensor, c2_no_badge, c3_page_note_estimated_only, c4_notcounted_key_empty, c5_receipt_withheld_no_note and c6_receipt_saved_no_note (`ev/mutants_delta_js.txt`).
  - Round 1's three survivors (m2, m4, m11) are killed at this head, and each failing check names its case.
  - c5 and c6 were re-run on a clean card, after a timed-out c4 run had left its edit in place. Their re-run lines are the ones recorded.
- RESULT seam scripts at head: `ALL 523 FEATURE CHECKS (surface) PASSED`; `ALL CARD CHECKS PASSED` (after `tests/plan_view.py`).
- RESULT kernels: `cloud-setup.sh --kernels` running `features_surface.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels_features_surface.txt`).
- RESULT drift: `GOLDEN_MODE=drift env_drift.py --all 004f30d3f57a` printed `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE` (`ev/env_drift_tail.txt`). The only claim is `coord_all_features`, under `claims-for: 10.2.1`, which equals `VERSION` 10.2.1. `card_claimed_drift.txt` is unchanged against the merge base.
- `VERSION`, the manifest and `RELEASE_NOTES.md`: the three-dot diff against the merge base is empty.
- `git merge-tree --write-tree origin/main <head>`: rc 0, no conflict (`ev/merge_tree.txt`).
- `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract read is current.
- CI: `merge_train.py classify 18a499c9f19c --pr 4067` printed `APPROVAL-OWED ... class_excess_loc: 16995 -> 17040 (a cap went up) ...` with rc 4, so this review judges the head as GREEN. The live digest shows `gate` and `budget-raise-gate` red only on that approval. No other required check is red, so no `## Red checks` answer is owed.
- Round 1's other findings: the receipt, card and `docs/automations.md` null reasons are resolved, as checked by the mutants above and by reading the docs diff. The budget raises are unchanged at +45, +1 and +38 under mandate 6893738184. The reviewer did not re-derive them, and CI's `arch-score` reads success.

## Delta diff: git diff 18a499c9f19caf153b93fa46edb117a6551571b6 900316db898276b19b692f371b6832cb139b44cb
diff --git a/custom_components/heatpump_optimizer/circulation.py b/custom_components/heatpump_optimizer/circulation.py
index fa456b1dc7..80c7d578d3 100644
--- a/custom_components/heatpump_optimizer/circulation.py
+++ b/custom_components/heatpump_optimizer/circulation.py
@@ -73,13 +73,13 @@ def _pump_restored(entry: Any, entity_id: str, _value: float) -> None:
     commanded(entry).pop(entity_id, None)
 
 
-def _register(pump: str, stale: bool) -> None:
+def _register(pump: str, stale: bool, cooling: bool) -> None:
     def restorer(config: Any) -> off_restore.Restorer | None:
         entity_id = _ENTITY_OF[pump](EntryConfig.from_mapping(config))
         return off_restore.Restorer(str(entity_id), _send, neutral=1.0, restored=_pump_restored) if entity_id else None
 
-    off_restore.register_consumer(pump, restorer, stale=stale)
+    off_restore.register_consumer(pump, restorer, stale=stale, cooling=cooling)
 
 
-_register(SPACE, stale=True)
-_register(DHW, stale=False)
+_register(SPACE, stale=True, cooling=True)  # the space circuit carries the cooling
+_register(DHW, stale=False, cooling=False)  # the tap-water loop, no season's
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index ce37c80a7b..1a8e322a76 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -86,6 +86,7 @@ from .const import (
     CONF_MIXING_VALVE_WRITE_ENTITY,
     CONF_MIXING_VALVE_WRITE_TARGET_KIND,
     DEFAULT_BUFFER_MAX_TEMP,
+    DEFAULT_TANK_ROOM_TEMP,
     DEFAULT_MIXING_VALVE_TARGET,
     DEFAULT_MIXING_VALVE_WRITE_TARGET_KIND,
     CONF_FLOW_CURVE_COP_ENABLED,
@@ -161,6 +162,7 @@ from .const import (
     CONF_RADIATOR_POWER_FRACTION,
     CONF_UPPER_FLOOR_AREA_RATIO,
     CONF_BUFFER_TANK_VOLUME,
+    CONF_TANK_ROOM_TEMP,
     COMBI_TANK_CUSTOM,
     COMBI_TANK_PRESETS,
     CONF_COMBI_DHW_EFFECTIVENESS,
@@ -1816,6 +1818,7 @@ _OPTION_FIELDS: Final[tuple[_F, ...]] = (
     _F("building", CONF_FLOW_CURVE_COP_ENABLED, DEFAULT_FLOW_CURVE_COP_ENABLED, selector.BooleanSelector(), group="valve"),
     _F("building", CONF_BUFFER_TANK_VOLUME, DEFAULT_BUFFER_TANK_VOLUME, _number(10, 1500, 5, 'L'), group="buffer"),
     _F("building", CONF_BUFFER_MAX_TEMP, DEFAULT_BUFFER_MAX_TEMP, _number(40, 90, 1, '°C', slider=True), group="buffer"),
+    _F("building", CONF_TANK_ROOM_TEMP, DEFAULT_TANK_ROOM_TEMP, _number(-10, 35, 0.5, '°C'), group="plant_room"),
     _F("building", CONF_DHW_COMBI_TANK_ENABLED, DEFAULT_DHW_COMBI_TANK_ENABLED, selector.BooleanSelector(), group="combi"),
     _F("building", CONF_DHW_COMBI_TANK_TYPE, DEFAULT_DHW_COMBI_TANK_TYPE, _select([*COMBI_TANK_PRESETS, COMBI_TANK_CUSTOM], 'dhw_combi_tank_type'), group="combi"),
     _F("building", CONF_COMBI_DHW_EFFECTIVENESS, DEFAULT_COMBI_DHW_EFFECTIVENESS, _number(0.1, 1.0, 0.01), group="combi"),
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index 94af4cfa57..d6a3afff59 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -1009,6 +1009,7 @@ DEFAULT_DHW_INLET_TEMP: Final = 10.0
 CONF_DHW_INLET_SEASONAL_AMPLITUDE: Final = "dhw_inlet_seasonal_amplitude"
 DEFAULT_DHW_INLET_SEASONAL_AMPLITUDE: Final = 0.0
 CONF_DHW_INLET_ENTITY: Final = "dhw_inlet_entity"  # live sensor wins over model
+CONF_TANK_ROOM_TEMP: Final = "tank_room_temperature"  # °C air every storage tank loses heat to
 #: Fraction of drain heat a greywater recovery unit returns to the inlet.
 CONF_GREYWATER_RECOVERY: Final = "greywater_recovery_effectiveness"
 DEFAULT_GREYWATER_RECOVERY: Final = 0.0
@@ -1481,6 +1482,7 @@ DHW_COOLING_REFERENCE_AMBIENT_TEMP: Final = 20.0  # °C
 DHW_COOLING_REFERENCE_DELTA: Final = (
     DHW_COOLING_REFERENCE_TANK_TEMP - DHW_COOLING_REFERENCE_AMBIENT_TEMP
 )
+DEFAULT_TANK_ROOM_TEMP: Final = DHW_COOLING_REFERENCE_AMBIENT_TEMP  # °C, the reference room
 # Plausible bounds for the learned rate — a tank that appears to cool outside
 # these is being contaminated by draws or a bad sensor reading.
 DHW_COOLING_RATE_MIN: Final = 0.05  # °C/h
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 4ed41f258f..2f56b2b277 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -356,7 +356,6 @@ from .wood_fuel import (
     wood_settlement,
 )
 from .thermal_model import (
-    TANK_ROOM_AMBIENT_TEMP,
     ThermalModel,
     ThermalParameters,
     ThermalState,
@@ -3403,16 +3402,9 @@ def _power_windows(coord: Any) -> tuple[list[float], list[float]]:
 
 
 def _space_pump_to_drive(coord: Any) -> str | None:
-    """The space pump entity to command, or None when it must be left alone.
-
-    None both when none is configured and when the plan is stale in a mode
-    that actuates it (#1449): `_apply_action` refuses a plan `_plan_is_stale`
-    has declared unfit, and the space pump reads the same retained plan --
-    its `idx` is the expired horizon's last step -- so it is held with it.
-    The VVC's half of the same method is not held: it follows the user's DHW
-    window schedule, which cannot go stale.
-    """
-    if _plan_let_go(coord):
+    """The space pump entity to command, or None: none configured, or its writers let go
+    (`_space_let_go`, #1449). The VVC is not held: its DHW window schedule cannot go stale."""
+    if _space_let_go(coord):
         return None
     entity = getattr(coord, "_ctx", coord)._config.space_circulation_pump_entity
     return str(entity) if entity else None
@@ -3428,6 +3420,12 @@ def _plan_let_go(coord: Any) -> bool:
     return coord._mode in (MODE_AUTO, MODE_ECONOMY) and bool(coord._plan_is_stale())
 
 
+def _space_let_go(coord: Any) -> bool:
+    """Whether the space circuit's writers (its pump, the valve, the displace) stop: the plan
+    let go, or the pump's mode reads cooling, the user's season (``supply_hold.cycle_pass``)."""
+    return _plan_let_go(coord) or pump_arbiter.cooling_mode(coord.arbiter_inputs(), coord._pump_signals) is not None
+
+
 def _tail_freeze(coord: Any) -> str | None:
     """The early cut-off freeze, then the unmetered-power freeze (#1955).
 
@@ -4429,7 +4427,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             t = float(setpoint)
             standby_kwh = (
                 params.dhw_store.ua_kw_per_c
-                * max(0.5 * (t + params.dhw_min_temp) - TANK_ROOM_AMBIENT_TEMP, 0.0)
+                * max(0.5 * (t + params.dhw_min_temp) - params.dhw_store.ambient_c, 0.0)
                 * 24.0
             )
             cop = max(float(self._thermal_model.compute_cop_dhw(outdoor, t)), 0.5)
@@ -5535,8 +5533,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
 
         dt_h = utc_elapsed_seconds(now, previous_time) / 3600.0
         fold = fold_buffer_cooling(
-            self._buffer_cooling_rate, previous_temp, buffer_temp, dt_h, self._buffer_cooling_bounds()
-        )
+            self._buffer_cooling_rate, previous_temp, buffer_temp, dt_h, self._buffer_cooling_bounds(),
+            getattr(self, "_ctx", self)._thermal_params.tank_room_temp)
         if fold is None:
             return
         observed, rate = fold
@@ -7474,7 +7472,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
     async def async_publish_current_action(self, reason: str = "optimizer", *, boundary: bool = False) -> None:
         """Publish the current action's MQTT command: the cycle's supply, the displace less
         the peak guard's nudge while it suppresses; at a step ``boundary`` only a change."""
-        if not (action := self._current_action) or self._mode == MODE_OFF or _plan_let_go(self):
+        if not (action := self._current_action) or self._mode == MODE_OFF or _space_let_go(self):
             return
         nudge = PEAK_GUARD_DISPLACE_NUDGE_C if self._peak_guard.suppressing else 0.0
         await self.async_publish_ecl110_command(displace_value=float(action.get("displace_value", 0.0)) - nudge,
@@ -7518,7 +7516,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         """
         ctx = getattr(self, "_ctx", self)
         params = ctx._thermal_params
-        if params.mixing_valve_mode != mixing_valve.MODE_SMART_WRITE or self._mode == MODE_OFF or _plan_let_go(self):
+        if params.mixing_valve_mode != mixing_valve.MODE_SMART_WRITE or self._mode == MODE_OFF or _space_let_go(self):
             return
         entity_id = ctx._config.mixing_valve_write_entity
         if not entity_id:
diff --git a/custom_components/heatpump_optimizer/dhw_learning.py b/custom_components/heatpump_optimizer/dhw_learning.py
index c4021ac988..428f4b4ff1 100644
--- a/custom_components/heatpump_optimizer/dhw_learning.py
+++ b/custom_components/heatpump_optimizer/dhw_learning.py
@@ -41,7 +41,7 @@ from .const import (
 from .dhw_schedule import hour_in_windows, windows_in_force
 from .dhw_draws import DrawStats, labels_for, window_label as draw_window_label
 from .inputs import plausible_c
-from .thermal_model import TANK_ROOM_AMBIENT_TEMP, ThermalParameters
+from .thermal_model import ThermalParameters
 from .learning_freeze import Evidence, Sample
 
 _LOGGER = logging.getLogger(__name__)
@@ -483,7 +483,7 @@ class DhwProfileLearner:
         """The modelled standby cooling, in °C/h, of a tank at ``previous_temp``."""
         return (
             self.cooling_rate
-            * max(0.0, previous_temp - TANK_ROOM_AMBIENT_TEMP)
+            * max(0.0, previous_temp - self._params().tank_room_temp)
             / DHW_COOLING_REFERENCE_DELTA
         )
 
@@ -540,7 +540,8 @@ class DhwProfileLearner:
             UA/C = -ln((T_end - T_amb) / (T_start - T_amb)) / Δt
 
         Scaled to the reference condition that gives a cooling rate in °C/h
-        directly comparable to the configured default.
+        directly comparable to the configured default. ``T_amb`` is ``tank_room_temp``;
+        a conductance at the reference *difference*, the rate survives a room change.
 
         Any hot water drawn during the interval inflates the estimate, which is
         why the result is folded in as a lower envelope rather than a plain
@@ -553,8 +554,9 @@ class DhwProfileLearner:
         if dhw_temp > previous_temp:
             return
 
-        start_delta = previous_temp - TANK_ROOM_AMBIENT_TEMP
-        end_delta = dhw_temp - TANK_ROOM_AMBIENT_TEMP
+        room = self._params().tank_room_temp
+        start_delta = previous_temp - room
+        end_delta = dhw_temp - room
         if start_delta < DHW_COOLING_MIN_DELTA or end_delta < DHW_COOLING_MIN_DELTA:
             return
 
diff --git a/custom_components/heatpump_optimizer/dhw_planner.py b/custom_components/heatpump_optimizer/dhw_planner.py
index 40d901f1e8..706042b66e 100644
--- a/custom_components/heatpump_optimizer/dhw_planner.py
+++ b/custom_components/heatpump_optimizer/dhw_planner.py
@@ -45,7 +45,6 @@ from .dhw_start import dhw_start_temps, place_startable, startable_steps
 from .heat_energy import recount_dhw
 from .manual_plan import _pin_is_free
 from .thermal_model import (
-    TANK_ROOM_AMBIENT_TEMP,
     DhwStore,
     ThermalModel,
     ThermalParameters,
@@ -121,12 +120,13 @@ _DHW_REFILL_WINDOW_HOURS = 6.0
 _DHW_MIN_RUN_CHUNK = 8
 
 
-def _tank_decay(ua: float, dt: float, c_dhw: float) -> tuple[float, float]:
-    """The tank's per-step recursion ``T' = decay * T + gain - draw``: the share of stored heat kept,
-    guarded so an absurdly leaky tank or a long step cannot make it negative (unstable), and the
-    standby gain from the room around the tank. The one copy the LP, the run-up walk and the
-    floor repair share."""
-    return float(np.clip(1.0 - ua * dt / c_dhw, 0.0, 1.0)), ua * TANK_ROOM_AMBIENT_TEMP * dt / c_dhw
+def _tank_decay(store: DhwStore, dt: float) -> tuple[float, float]:
+    """The store's per-step recursion ``T' = decay * T + gain - draw``: the share of stored heat
+    kept, guarded so an absurdly leaky tank or a long step cannot make it negative (unstable), and
+    the standby gain from the room around the store. The one copy the LP, the run-up walk and the
+    floor repair share; the caller guarantees a positive capacity."""
+    ua, c_dhw, room = store.ua_kw_per_c, store.capacity_kwh_per_c, store.ambient_c
+    return float(np.clip(1.0 - ua * dt / c_dhw, 0.0, 1.0)), ua * room * dt / c_dhw
 
 
 def _exo_at(exo_kw: np.ndarray | None, i: int) -> float:
@@ -304,7 +304,7 @@ class _DhwPlanContext:
     @property
     def tank_decay(self) -> tuple[float, float]:
         """The store's per-step ``_tank_decay`` (share kept, standby gain), for a positive capacity."""
-        return _tank_decay(self.store.ua_kw_per_c, self.dt, self.c_dhw)
+        return _tank_decay(self.store, self.dt)
 
     def coast(self, draw_rates: np.ndarray, i: int, temp: Any) -> Any:
         """The linear store one step on from ``temp`` with no charge: what it
@@ -435,9 +435,8 @@ class DhwPlanner:
             ),
             1e-3,
         )
-        standby_loss = p.dhw_store.ua_kw_per_c * max(
-            dhw_setpoint - TANK_ROOM_AMBIENT_TEMP, 0.0
-        )
+        store = p.dhw_store
+        standby_loss = store.ua_kw_per_c * max(dhw_setpoint - store.ambient_c, 0.0)
         # The reference house has no wood side, so no refill coil: whatever the
         # coil saves counts in the saving (owner ruling, 2026-11-04).
         baseline_dhw = np.full(
@@ -674,7 +673,7 @@ class DhwPlanner:
         if c_dhw > 0.0 and legionella_step is not None and n_steps > 0 and (
             boost_top > float(store.charge_max_temp)
         ):
-            decay, gain = _tank_decay(store.ua_kw_per_c, dt, c_dhw)
+            decay, gain = _tank_decay(store, dt)
             everyday = float(store.charge_max_temp)
             max_temp[legionella_step] = boost_top
 
@@ -939,7 +938,7 @@ class DhwPlanner:
                         )
             standby_energy = (
                 store.ua_kw_per_c
-                * max(0.5 * (dhw_setpoint + dhw_min_temp) - TANK_ROOM_AMBIENT_TEMP, 0.0)
+                * max(0.5 * (dhw_setpoint + dhw_min_temp) - store.ambient_c, 0.0)
                 * window_hours
             )
             needed_delta = (draw_energy + standby_energy) / c_dhw if c_dhw else 0.0
@@ -1882,7 +1881,7 @@ class DhwPlanner:
             # so the hours after a disinfection cycle stay closed to
             # re-heating exactly as before.
             q_draw = float(draw_rates[i]) * dhw_draw_scale(store.tap_temp_for_store(temp), inlet)
-            q_loss = ua * (temp - TANK_ROOM_AMBIENT_TEMP)
+            q_loss = ua * (temp - store.ambient_c)
             headroom_c = float(ceiling[i]) - temp
             exo_i = _exo_at(exo_kw, i)
             allowed = power_for_heat_per_cop_kw(
diff --git a/custom_components/heatpump_optimizer/entry_config.py b/custom_components/heatpump_optimizer/entry_config.py
index d34022a7bd..161a604a9d 100644
--- a/custom_components/heatpump_optimizer/entry_config.py
+++ b/custom_components/heatpump_optimizer/entry_config.py
@@ -277,6 +277,7 @@ class EntryConfig(Mapping[str, Any]):
     dhw_legionella_temperature: float = _key(const.DEFAULT_DHW_LEGIONELLA_TEMP, finite_float)
     dhw_min_temperature: float = _key(const.DEFAULT_DHW_MIN_TEMP, finite_float)
     dhw_setpoint: float = _key(const.DEFAULT_DHW_SETPOINT, finite_float)
+    tank_room_temperature: float = _key(const.DEFAULT_TANK_ROOM_TEMP, finite_float)
     ecl110_pid_time_constant_hours: float = _key(const.DEFAULT_ECL110_PID_TIME_CONSTANT, finite_float)
     flow_heat_c: float = _key(const.DEFAULT_FLOW_HEAT_C, finite_float)
     flow_min_lift_k: float = _key(const.DEFAULT_FLOW_MIN_LIFT_K, finite_float)
diff --git a/custom_components/heatpump_optimizer/fabric_learning.py b/custom_components/heatpump_optimizer/fabric_learning.py
index 11f6a5743c..5bb5a94312 100644
--- a/custom_components/heatpump_optimizer/fabric_learning.py
+++ b/custom_components/heatpump_optimizer/fabric_learning.py
@@ -17,6 +17,7 @@ from typing import Any, NamedTuple
 import numpy as np
 
 from .const import (
+    DEFAULT_TANK_ROOM_TEMP,
     DHW_COOLING_REFERENCE_DELTA,
     HOUSE_HEAT_LOSS_SCALE_MAX,
     HOUSE_HEAT_LOSS_SCALE_MIN,
@@ -47,7 +48,6 @@ BUFFER_COOLING_ALPHA_UP = 0.02
 BUFFER_COOLING_MIN_SAMPLE_HOURS = 0.15
 BUFFER_COOLING_MAX_SAMPLE_HOURS = 3.0
 BUFFER_COOLING_MIN_DELTA = 4.0
-BUFFER_AMBIENT_TEMP = 20.0
 
 # House heat loss learning.
 #
@@ -123,12 +123,14 @@ def zone_capacity(params: ThermalParameters) -> float:
 
 
 def fold_buffer_cooling(
-    rate: float, previous_temp: float, buffer_temp: float, dt_h: float, bounds: tuple[float, float]
+    rate: float, previous_temp: float, buffer_temp: float, dt_h: float, bounds: tuple[float, float],
+    room_temp: float = DEFAULT_TANK_ROOM_TEMP,
 ) -> tuple[float, float] | None:
     """``(observed, new rate)`` of one quiet decay interval, or ``None`` when a gate refuses it.
 
     ``rate`` is the standing cooling rate, ``bounds`` its ``(low, high)``
     plausibility range; an observation outside it is refused, not clipped.
+    ``room_temp`` is the air the tank decays toward (``tank_room_temp``).
     The envelope is one-sided: an observation below the standing rate is
     adopted fast, one above it slowly.
     """
@@ -139,8 +141,8 @@ def fold_buffer_cooling(
     if buffer_temp > previous_temp:
         return None
 
-    start_delta = previous_temp - BUFFER_AMBIENT_TEMP
-    end_delta = buffer_temp - BUFFER_AMBIENT_TEMP
+    start_delta = previous_temp - room_temp
+    end_delta = buffer_temp - room_temp
     # The tank did not warm, so the start is at least as far above ambient.
     if end_delta < BUFFER_COOLING_MIN_DELTA:
         return None
diff --git a/custom_components/heatpump_optimizer/heat_curve.py b/custom_components/heatpump_optimizer/heat_curve.py
index b54df1fab1..7eea07835c 100644
--- a/custom_components/heatpump_optimizer/heat_curve.py
+++ b/custom_components/heatpump_optimizer/heat_curve.py
@@ -150,7 +150,7 @@ def _persistent_restored(entry: Any, entity_id: str, value: float) -> None:
     _record_write(state, value, dt_util.utcnow(), state.get("written"))
 
 
-off_restore.register_consumer(CONSUMER, _restorer, write=write_setpoint)
+off_restore.register_consumer(CONSUMER, _restorer, write=write_setpoint, cooling=True)
 
 
 def _mqtt_restorer(config: Any) -> off_restore.Restorer | None:
@@ -177,7 +177,7 @@ def _mqtt_restorer(config: Any) -> off_restore.Restorer | None:
     return off_restore.Restorer(set_topic or command_topic, write_neutral, neutral=0.0)
 
 
-off_restore.register_consumer(MQTT_CONSUMER, _mqtt_restorer)
+off_restore.register_consumer(MQTT_CONSUMER, _mqtt_restorer, cooling=True)
 
 
 def ecl110_legacy_payload(
diff --git a/custom_components/heatpump_optimizer/ledger.py b/custom_components/heatpump_optimizer/ledger.py
index 73e68af00e..78599e728d 100644
--- a/custom_components/heatpump_optimizer/ledger.py
+++ b/custom_components/heatpump_optimizer/ledger.py
@@ -34,6 +34,7 @@ from .payload import (
     REASON_UNTAGGED,
     SavingsMonth,
 )
+from .wood_fuel import WOOD_SOURCE
 
 _LOGGER = logging.getLogger(__name__)
 
@@ -248,6 +249,16 @@ def applied_calibration(
     return max(1.0, measured), "wood_floor"
 
 
+def wood_month(month: Mapping[str, Any], wood_configured: bool) -> bool:
+    """Whether a month's row reads as wood's: wood is configured, or its record
+    holds what only a wood house's snapshot books. That is its fuel basis, a
+    wood-free pair, a wood fuel line or wood's unpriced hours. Removing wood
+    later leaves the row as booked."""
+    lines, meta = month.get("lines") or {}, month.get("meta") or {}
+    return (wood_configured or FUEL_BASIS_META in meta or SAVINGS_WOOD_FREE_LINES[0] in lines
+            or FUEL_LINE_PREFIX + WOOD_SOURCE in lines or WOOD_SOURCE + UNPRICED_META_SUFFIX in meta)
+
+
 def below_meter_floor(booked_kwh: float, metered_kwh: float) -> bool:
     """Whether a row's booked reference kWh is under ``METER_FLOOR`` of its
     metered kWh, over at least ``MIN_CALIBRATION_KWH`` metered."""
@@ -548,8 +559,8 @@ class MonthlyLedger:
         reference has no wood, so a heat source's heat counts in the saving.
         Its booked fuel (``FUEL_LINE_PREFIX``, published per source as
         ``fuel_sek``) is subtracted from it (owner ruling, 2026-12-02). A month
-        with unpriced hours of a source states no saving. With wood configured
-        the row says how firewood's cost is counted, ``saving_wood_cost``.
+        with unpriced hours of a source states no saving. With wood configured or booked (``wood_month``),
+        the row calibrates as wood's and ``saving_wood_cost`` says how firewood's cost is counted.
         The plan's stored-heat change settles into ``baseline_sek``
         (owner ruling, 2026-11-04; ``SAVINGS_STORED_LINE``); ``comfort_sek``, in
         the saving and published beside it, scales as the thermostat does. The
@@ -567,8 +578,9 @@ class MonthlyLedger:
             lines = self.months[key].get("lines") or {}
             if "savings_baseline" not in lines:
                 continue
+            wood = wood_month(self.months[key], wood_configured)
             calibration, calibration_basis = applied_calibration(
-                self.meter_calibration(key), self.meter_calibration(key, wood_free=True), wood_configured)
+                self.meter_calibration(key), self.meter_calibration(key, wood_free=True), wood)
             scale = 1.0 if calibration is None else calibration
             actual, cop = self.line(key, "savings_actual"), self.meta_mean(key, STEADY_COP_META)
             stored_sek = 0.0 if cop is None or actual["kwh"] <= 0 else scale * (
@@ -582,7 +594,7 @@ class MonthlyLedger:
                 continue
             baseline_sek, actual_sek = round(baseline_sek * factor, 2), round(actual_sek * factor, 2)
             stored_sek, comfort_sek = stored_sek * factor, comfort_sek * factor
-            fuel_sek, unpriced, extra = self._fuel_columns(key, factor, wood_configured)
+            fuel_sek, unpriced, extra = self._fuel_columns(key, factor, wood)
             saved = round(baseline_sek - actual_sek - fuel_sek, 2)
             old_basis = self.meta_mean(key, REFERENCE_BASIS_META) != REFERENCE_BASIS
             # The booked lines, never the calibrated column, which cancels the meter.
@@ -607,7 +619,7 @@ class MonthlyLedger:
             )
         return rows
 
-    def _fuel_columns(self, key: str, factor: float, wood_configured: bool) -> tuple[float, bool, SavingsMonth]:
+    def _fuel_columns(self, key: str, factor: float, wood: bool) -> tuple[float, bool, SavingsMonth]:
         """A row's fuel: the SEK its sources' fuel lines subtract, scaled by
         ``factor`` and never by calibration. Also whether a source heated
         unpriced, or a wood month predates its line (``FUEL_BASIS_META``),
@@ -618,9 +630,9 @@ class MonthlyLedger:
                 for name in sorted(month.get("lines") or {}) if name.startswith(FUEL_LINE_PREFIX)}
         meta = month.get("meta") or {}
         unpriced = any(name.endswith(UNPRICED_META_SUFFIX) for name in meta) or (
-            wood_configured and FUEL_BASIS_META not in meta)
+            wood and FUEL_BASIS_META not in meta)
         extra: SavingsMonth = {"fuel_sek": {source: round(sek, 2) for source, sek in fuel.items()}} if fuel else {}
-        if wood_configured:
+        if wood:
             extra["saving_wood_cost"] = "not_counted" if unpriced else "estimated"
         return sum(fuel.values()), unpriced, extra
 
diff --git a/custom_components/heatpump_optimizer/number_restore.py b/custom_components/heatpump_optimizer/number_restore.py
index ec19c302ed..565d7a7778 100644
--- a/custom_components/heatpump_optimizer/number_restore.py
+++ b/custom_components/heatpump_optimizer/number_restore.py
@@ -3,8 +3,9 @@
 The compressor frequency (``freq_control.FrequencyWatchdog``) and the mixing
 valve's target (``mixing_valve.ValveTarget``) are each restored to the
 reading captured before the first write, on Off, on unload and on a stale
-plan. A restore that lands empties its owner's record, so the first command
-after it is sent whatever was last sent.
+plan; the valve also while the pump's mode reads cooling. A restore that
+lands empties its owner's record, so the first command after it is sent
+whatever was last sent.
 
 The owners are kept per config entry, as :mod:`off_restore` keys everything,
 so the restore reaches them with no coordinator.
@@ -26,14 +27,14 @@ FREQUENCY_RESTORE = "compressor_frequency"
 VALVE_RESTORE = "mixing_valve_target"
 
 
-def _register_number_restore(key: str, entity_of: Any, restored: Any, write: Any, reading: Any) -> None:
+def _register_number_restore(key: str, entity_of: Any, restored: Any, write: Any, reading: Any, *, cooling: bool) -> None:
     """Register the entity ``entity_of(config)`` under ``key``; ``restored`` empties its owner's record."""
     def restorer(config: Any) -> off_restore.Restorer | None:
         entity_id = entity_of(EntryConfig.from_mapping(config))
         return off_restore.Restorer(
             str(entity_id), write, baseline_of=reading, restored=restored, write_unread=True) if entity_id else None
 
-    off_restore.register_consumer(key, restorer, write, stale=True)
+    off_restore.register_consumer(key, restorer, write, stale=True, cooling=cooling)
 
 
 #: Config entry -> the two numbers' write owners, set by the entry's
@@ -62,5 +63,7 @@ def _number_reading(hass: HomeAssistant, entity_id: str) -> float | None:
     return value
 
 
-_register_number_restore(FREQUENCY_RESTORE, lambda c: c.compressor_freq_entity, _frequency_restored, write_setpoint, _number_reading)
-_register_number_restore(VALVE_RESTORE, lambda c: c.mixing_valve_write_entity, _valve_restored, write_setpoint_c, read_setpoint)
+_register_number_restore(FREQUENCY_RESTORE, lambda c: c.compressor_freq_entity, _frequency_restored, write_setpoint, _number_reading,
+                         cooling=False)  # the compressor serves hot water in cooling too
+_register_number_restore(VALVE_RESTORE, lambda c: c.mixing_valve_write_entity, _valve_restored, write_setpoint_c, read_setpoint,
+                         cooling=True)  # the space circuit's
diff --git a/custom_components/heatpump_optimizer/off_restore.py b/custom_components/heatpump_optimizer/off_restore.py
index 07d4282735..6d63c92f40 100644
--- a/custom_components/heatpump_optimizer/off_restore.py
+++ b/custom_components/heatpump_optimizer/off_restore.py
@@ -19,8 +19,11 @@ entities whose baseline is a computed row registers a release function
 instead (:func:`register_release`), armed as a neutral entry. Restores run
 in registration order, and :func:`async_cycle` runs them from every cycle:
 all of them while the mode is Off, which retries a restore that failed and
-catches a write that raced the mode change, and those registered
-``stale=True`` while the plan is stale, when the cycle stops actuating.
+catches a write that raced the mode change, those registered
+``stale=True`` while the plan is stale, when the cycle stops actuating, and
+those registered ``cooling=True`` while the pump's mode reads cooling: the
+space circuit's entities, which the user's season takes back
+(``supply_hold``).
 
 **Baseline.** A consumer with a fixed ``neutral`` (the heat curve's offset
 kind: 0) is restored to it, on the entity its current config names; its armed
@@ -110,15 +113,21 @@ _RELEASES: dict[str, Release] = {}
 #: Every registered key in registration order, the order restores run in ->
 #: whether a stale plan restores it too.
 _STALE: dict[str, bool] = {}
+#: Consumer key -> whether the pump's mode reading cooling restores it too.
+_COOLING_RESTORES: dict[str, bool] = {}
 
 
-def register_consumer(key: str, factory: Factory, write: Writer | None = None, *, stale: bool = False) -> None:
+def register_consumer(
+    key: str, factory: Factory, write: Writer | None = None, *, stale: bool = False, cooling: bool = False,
+) -> None:
     """Make ``key`` restorable: ``factory(config)`` is its restorer, or None unconfigured.
 
     ``stale``: restored on a stale plan too, for an entity whose command is cut from the plan.
+    ``cooling``: restored while the pump's mode reads cooling, for an entity of the space circuit.
     """
     _CONSUMERS[key] = factory
     _STALE[key] = stale
+    _COOLING_RESTORES[key] = cooling
     if write is not None:
         _WRITERS[key] = write
 
@@ -127,6 +136,7 @@ def register_release(key: str, release: Release) -> None:
     """Make ``key`` restorable by ``release``, which owns what it writes and to which entities."""
     _RELEASES[key] = release
     _STALE[key] = False
+    _COOLING_RESTORES[key] = False
 
 
 @dataclass
@@ -303,13 +313,13 @@ async def _land(
 
 async def async_restore(
     hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, reason: str,
-    *, stale_only: bool = False,
+    *, only: Mapping[str, bool] | None = None,
 ) -> int:
     """Restore every armed consumer; the number of restores that landed.
 
     Called on the transition into ``MODE_OFF``, from ``async_unload_entry``
-    and by :func:`async_cycle`; ``stale_only`` keeps it to the consumers a
-    stale plan restores. In registration order, one attempt per key, a key
+    and by :func:`async_cycle`; ``only`` keeps it to the keys it maps to
+    True. In registration order, one attempt per key, a key
     whose restore is in flight left to that restore; saved only when the
     armed set changed. A consumer no longer configured is disarmed
     unwritten: its entity is no longer the optimizer's to write.
@@ -317,7 +327,7 @@ async def async_restore(
     held = await _armed_record(hass, entry)
     before, sent = dict(held.armed), 0
     for key in [k for k in _STALE if k in before] + [k for k in before if k not in _STALE]:
-        if key in held.busy or key not in held.armed or (stale_only and not _STALE.get(key)):
+        if key in held.busy or key not in held.armed or (only is not None and not only.get(key)):
             continue
         held.busy.add(key)
         try:
@@ -357,18 +367,21 @@ async def _restore_key(
 
 
 async def async_cycle(
-    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, off: bool, stale: bool
+    hass: HomeAssistant, entry: HeatPumpOptimizerConfigEntry, config: Any, off: bool, stale: bool,
+    cooling: bool = False,
 ) -> int:
     """Once per cycle: restore what is still armed while the optimizer has let go.
 
     ``off`` (the mode is Off) restores every armed key, which retries a
-    restore that failed at the mode change (D16-s3-04); ``stale`` (the plan
-    is stale in a plan mode) restores the ``stale=True`` keys (D16-s1-04);
-    neither writes nothing. Nothing armed is a dictionary test.
+    restore that failed at the mode change (D16-s3-04). ``stale`` (the plan
+    is stale in a plan mode) restores the ``stale=True`` keys (D16-s1-04),
+    and ``cooling`` (the pump's mode reads cooling) the ``cooling=True`` keys.
+    With none set nothing is written. Nothing armed is a dictionary test.
     """
-    if not (off or stale) or not (await _armed_record(hass, entry)).armed:
+    if not (off or stale or cooling) or not (await _armed_record(hass, entry)).armed:
         return 0
-    return await async_restore(hass, entry, config, "mode_off" if off else "plan_stale", stale_only=not off)
+    only = None if off else {k: (stale and _STALE[k]) or (cooling and _COOLING_RESTORES[k]) for k in _STALE}
+    return await async_restore(hass, entry, config, "mode_off" if off else "plan_stale" if stale else "cooling", only=only)
 
 
 async def async_mode_change(
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index e96284037c..274c1fa14f 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -59,7 +59,7 @@ from . import mixing_valve, pv, slot_drivers
 from .const import (
     DEFAULT_CYCLING_COST,
     DEFAULT_PRICE_RISK_LAMBDA,
-    DHW_COOLING_REFERENCE_AMBIENT_TEMP,
+    DEFAULT_TANK_ROOM_TEMP,
     WOOD_TANK_MAX_TEMP,
 )
 from .batchmath import row_sums
@@ -94,7 +94,6 @@ from .payload import (
 from .wood_fuel import WOOD_SOURCE
 from .thermal_model import (
     CHANNEL_ACTIVE_KW,
-    TANK_ROOM_AMBIENT_TEMP,
     ThermalModel,
     ThermalParameters,
     ThermalState,
@@ -1358,7 +1357,7 @@ def _thermostat_demand(
         )
     if p.two_zone_enabled:
         need += p.buffer_tank_heat_loss_coefficient * max(
-            0.0, state.buffer_tank_temperature - TANK_ROOM_AMBIENT_TEMP
+            0.0, state.buffer_tank_temperature - p.tank_room_temp
         )
     return need
 
@@ -3339,7 +3338,7 @@ def hold_demand_kw(
 
 
 def stored_heat_survival(
-    ua: float, cap: float, demand: float, ambient: float = DHW_COOLING_REFERENCE_AMBIENT_TEMP
+    ua: float, cap: float, demand: float, ambient: float = DEFAULT_TANK_ROOM_TEMP
 ) -> float:
     """Fraction of tank heat left at the horizon end the next window can use.
 
@@ -3799,7 +3798,7 @@ class HeatPumpOptimizer:
             solar_mean,
         )
         return stored_heat_survival(
-            params.buffer_tank_heat_loss_coefficient, float(cap), demand
+            params.buffer_tank_heat_loss_coefficient, float(cap), demand, params.tank_room_temp,
         )
 
     def _terminal_cost(
@@ -6237,7 +6236,7 @@ class HeatPumpOptimizer:
                 out_mean, "buffer", store_temp=temp, humidity=humidity
             )
             heat: float = delivered_heat_kw(p, cop, p.max_electrical_power)
-            return heat - q_house - ua_tank * max(0.0, temp - TANK_ROOM_AMBIENT_TEMP)
+            return heat - q_house - ua_tank * max(0.0, temp - p.tank_room_temp)
 
         if net(hi) > 0.0:
             return hi
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index da0d59f15d..d036fc20cf 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -854,6 +854,15 @@
               "buffer_tank_volume": "Litres. The tank between the heat pump and the heating circuits. The optimizer plans around it as a store of cheap heat only once a throttling mixing valve is set up in Options and the tank holds at least 100 litres; otherwise the volume only sizes the tank in the model."
             }
           },
+          "plant_room": {
+            "name": "Room the tanks stand in",
+            "data": {
+              "tank_room_temperature": "Tank room temperature"
+            },
+            "data_description": {
+              "tank_room_temperature": "Average air temperature around the storage tanks (hot water, buffer, wood and combi alike), which they lose standing heat to. Keep 20 °C for tanks indoors; set the yearly average of an unheated cellar, garage or outbuilding where yours stand there."
+            }
+          },
           "combi": {
             "name": "Combi tank (hot water from the buffer)",
             "data": {
diff --git a/custom_components/heatpump_optimizer/supply_hold.py b/custom_components/heatpump_optimizer/supply_hold.py
index 96f48bd024..f1bd1af272 100644
--- a/custom_components/heatpump_optimizer/supply_hold.py
+++ b/custom_components/heatpump_optimizer/supply_hold.py
@@ -73,7 +73,7 @@ from typing import Any
 
 from homeassistant.util import dt as dt_util
 
-from . import fault_hold, issues, pump_mode
+from . import fault_hold, issues, off_restore, pump_mode
 from .boost import CHANNEL_DHW, CHANNEL_SPACE
 from .const import MODE_AUTO, MODE_ECONOMY, MODE_OFF
 from .entry_config import EntryConfig
@@ -261,9 +261,12 @@ def note_cooling(held: ArbiterState, inp: ArbiterInputs, signals: Any, asks_heat
 
 async def cycle_pass(entry: Any, held: ArbiterState, inp: ArbiterInputs, signals: Any) -> None:
     """The cycle's cooling pass, before it reads the signals: :func:`return_heating`
-    where due, then :func:`note_cooling` asking no heat, which clears the notices."""
+    where due, then :func:`note_cooling` asking no heat, which clears the notices;
+    in cooling the space circuit's writers hand back what they armed (``off_restore``'s
+    ``cooling=True`` keys), which a latched fault holds."""
     await return_heating(entry, held, inp)
-    note_cooling(held, inp, signals)
+    if note_cooling(held, inp, signals) is not None and not fault_hold.held(entry):
+        await off_restore.async_cycle(inp.hass, entry, inp.config, off=False, stale=False, cooling=True)
 
 
 async def return_heating(entry: Any, held: ArbiterState, inp: ArbiterInputs, now: datetime | None = None) -> bool:
diff --git a/custom_components/heatpump_optimizer/sysid.py b/custom_components/heatpump_optimizer/sysid.py
index 00548cd496..e9489bc335 100644
--- a/custom_components/heatpump_optimizer/sysid.py
+++ b/custom_components/heatpump_optimizer/sysid.py
@@ -46,7 +46,6 @@ from .mixing_valve import is_throttling
 from .payload import REASON_SYSTEM_IDENTIFICATION, CurrentAction, SysIdResultView, SysIdView
 from .plan_step import PLAN_STEP_MINUTES
 from .thermal_model import (
-    TANK_ROOM_AMBIENT_TEMP,
     ThermalModel,
     ThermalParameters,
     ThermalState,
@@ -249,7 +248,7 @@ def _held_state(model: ThermalModel, observed: float, outdoor: float) -> Thermal
                 [0.0, k_slab, -(a_f + k_slab), a_f],
                 [1.0, 0.0, a_f, -(a_r + a_f + k_b)],
             ]),
-            np.array([up_rhs + a_r * observed, lo_rhs, 0.0, -a_r * observed - TANK_ROOM_AMBIENT_TEMP * k_b]),
+            np.array([up_rhs + a_r * observed, lo_rhs, 0.0, -a_r * observed - p.tank_room_temp * k_b]),
             rcond=None,
         )
     return ThermalState(
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index 0b8462c3a8..a276f9014b 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -81,7 +81,7 @@ from .const import (
     DEFAULT_DHW_DAILY_CONSUMPTION,
     DEFAULT_DHW_COOLING_RATE,
     DHW_COOLING_REFERENCE_DELTA,
-    DHW_COOLING_REFERENCE_AMBIENT_TEMP,
+    DEFAULT_TANK_ROOM_TEMP,
     DHW_MIXED_USE_TEMP,
     DHW_COOLING_RATE_MIN,
     DHW_COOLING_RATE_MAX,
@@ -130,11 +130,9 @@ _LOGGER = logging.getLogger(__name__)
 # re-exported here so the many uses below read unchanged.
 WATER_SPECIFIC_HEAT: float = _WATER_SPECIFIC_HEAT
 
-# Air temperature around the storage tanks -- DHW, buffer and wood alike; they
-# are assumed to stand indoors. The one name every tank's standing loss is
-# taken against (#1741), and the reference ambient the learned DHW cooling
-# rate is stated against.
-TANK_ROOM_AMBIENT_TEMP: float = DHW_COOLING_REFERENCE_AMBIENT_TEMP
+# The storage tanks' room when the entry names none; every standing loss is taken
+# against ``ThermalParameters.tank_room_temp`` (#1741), which defaults to it.
+TANK_ROOM_AMBIENT_TEMP: float = DEFAULT_TANK_ROOM_TEMP
 
 # Physical floor for the thermal-mass stores the per-step model divides by.
 # 0.1 kWh/°C is about 90 litres of water — already implausibly small for a
@@ -515,6 +513,7 @@ class ThermalParameters:
     # The cold-water inlet (annual mean): the one default `from_config` and
     # the options flow also read, so moving it moves every site at once.
     dhw_inlet_temp: float = DEFAULT_DHW_INLET_TEMP  # °C
+    tank_room_temp: float = TANK_ROOM_AMBIENT_TEMP  # °C air every tank loses standby heat to
     #: Seasonal swing amplitude, °C; 0 keeps the inlet constant year-round.
     dhw_inlet_seasonal_amplitude: float = 0.0
     #: The inlet the coordinator resolved for "now" (live sensor, or the
@@ -991,6 +990,7 @@ class ThermalParameters:
             # enable hot water on an entry that has none.
             "dhw_inlet_temp": "DHW_INLET_TEMP",
             "dhw_inlet_seasonal_amplitude": "DHW_INLET_SEASONAL_AMPLITUDE",
+            "tank_room_temp": "TANK_ROOM_TEMP",
             "greywater_recovery": "GREYWATER_RECOVERY",
             "dhw_legionella_min_interval_days": "DHW_LEGIONELLA_MIN_INTERVAL_DAYS",
             # Learned corrections
@@ -2099,6 +2099,8 @@ class DhwStore:
     effectiveness: float
     inlet_c: float
     combi: bool
+    #: The air the store stands in, °C (``ThermalParameters.tank_room_temp``).
+    ambient_c: float = TANK_ROOM_AMBIENT_TEMP
 
     def store_temp_for_tap(self, tap_c: float) -> float:
         """The store temperature at which the tap delivers ``tap_c``."""
@@ -2138,7 +2140,7 @@ def dhw_store_of(p: ThermalParameters) -> DhwStore:
         return DhwStore(
             p.dhw_tank_thermal_mass, p.dhw_tank_heat_loss_coefficient,
             p.dhw_tank_volume, p.dhw_max_temp, p.dhw_hard_max_temp, 1.0,
-            p.dhw_inlet_reference, False,
+            p.dhw_inlet_reference, False, p.tank_room_temp,
         )
     eps = float(p.combi_dhw_effectiveness)
     eps = min(1.0, eps) if eps >= COMBI_DHW_EFFECTIVENESS_FLOOR else COMBI_DHW_EFFECTIVENESS_FLOOR
@@ -2146,7 +2148,7 @@ def dhw_store_of(p: ThermalParameters) -> DhwStore:
         _buffer_capacity(p), p.buffer_tank_heat_loss_coefficient,
         p.buffer_store_volume, min(p.dhw_max_temp, p.buffer_max_temp),
         min(p.dhw_hard_max_temp, p.buffer_max_temp), eps,
-        p.dhw_inlet_reference, True,
+        p.dhw_inlet_reference, True, p.tank_room_temp,
     )
 
 
@@ -2262,7 +2264,7 @@ def combi_space_net_kw(
     is counted once and the loss once (R10-COMBI-TANK design, Solver)."""
     temps = np.asarray(buffer_temps, dtype=float)
     gained = store.capacity_kwh_per_c * np.diff(temps) / max(dt_hours, 1e-6)
-    loss = store.ua_kw_per_c * (temps[:-1] - TANK_ROOM_AMBIENT_TEMP)
+    loss = store.ua_kw_per_c * (temps[:-1] - store.ambient_c)
     return gained + loss - np.asarray(dhw_net_kw, dtype=float)
 
 
@@ -2354,7 +2356,7 @@ def _single_valve_rates(
     c_buf = _buffer_capacity(p)
     flow_set = _valve_flow_set(p, valve_target, outdoor_temp, u_eff, ua)
     q_buf_loss = p.buffer_tank_heat_loss_coefficient * (
-        T_buf - TANK_ROOM_AMBIENT_TEMP
+        T_buf - p.tank_room_temp
     )
     drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab))
     q_slab = _tank_bounded_draw(
@@ -2501,7 +2503,7 @@ def valve_charge_demand(
     tank = state.buffer_tank_temperature
     goal = valve_hold_temperature(
         model, state, need_kw, outdoor_temp, wind_speed, precipitation)
-    loss = p.buffer_tank_heat_loss_coefficient * (tank - TANK_ROOM_AMBIENT_TEMP)
+    loss = p.buffer_tank_heat_loss_coefficient * (tank - p.tank_room_temp)
     return (
         _circuit_draw(circuits, tank) + loss
         + _buffer_capacity(p) * (goal - tank) / dt_hours
@@ -2599,7 +2601,7 @@ def _valve_two_zone_delivery(
         # written with `* (1/dt)`.
         T_w = T_buf if wood_temp is None else wood_temp
         C_w = p.wood_tank_thermal_mass
-        q_wood_loss = p.wood_tank_heat_loss_coefficient * (T_w - TANK_ROOM_AMBIENT_TEMP)
+        q_wood_loss = p.wood_tank_heat_loss_coefficient * (T_w - p.tank_room_temp)
         w = wood_share(T_w, T_buf, flow_set, floor_temp)
         avail_wood = ext - q_wood_loss + C_w * max(
             0.0, T_w - floor_temp
@@ -3662,11 +3664,10 @@ class ThermalModel:
         self,
         from_temp: float,
         to_temp: float,
-        ambient_temp: float = TANK_ROOM_AMBIENT_TEMP,
     ) -> float:
         """Hours of pure standby decay between two tank temperatures.
 
-        Exact solution of ``C·dT/dt = -UA·(T - T_ambient)``:
+        Exact solution of ``C·dT/dt = -UA·(T - T_ambient)``, the store's room:
 
             t = (C / UA) · ln((T_from - T_amb) / (T_to - T_amb))
 
@@ -3681,8 +3682,8 @@ class ThermalModel:
         # disagreement, not a guard. A zero coefficient is the only guard left.
         store = p.dhw_store
         c_dhw, ua = store.capacity_kwh_per_c, store.ua_kw_per_c
-        hot = from_temp - ambient_temp
-        cold = to_temp - ambient_temp
+        hot = from_temp - store.ambient_c
+        cold = to_temp - store.ambient_c
         if hot <= 0.0:
             return 0.0
         if cold <= 0.0 or ua <= 0.0:
@@ -3695,7 +3696,6 @@ class ThermalModel:
         dhw_temp: float,
         dhw_power_thermal: float,
         hour_of_day: float,
-        ambient_temp: float = TANK_ROOM_AMBIENT_TEMP,
         dt_hours: float = 0.25,
         draw_power: float | None = None,
         exo_kw: float = 0.0,
@@ -3707,23 +3707,23 @@ class ThermalModel:
             dhw_temp: Current DHW tank temperature (°C)
             dhw_power_thermal: Thermal power from HP to DHW (kW)
             hour_of_day: Current hour (0-24) for draw pattern
-            ambient_temp: Ambient temperature near the tank (°C)
             dt_hours: Time step (hours)
             draw_power: Pre-computed nominal draw power (kW); avoids recomputing
                 the hourly pattern inside hot optimization loops.
             exo_kw: In combi, the space side's net flux into the shared store.
-            store: The parameters' ``dhw_store``, hoisted by a walk; None reads it.
+            store: The parameters' ``dhw_store`` (its room included), hoisted by a walk; None reads it.
 
         Returns:
             New DHW tank temperature (°C); the refused, floor-injected and
             debited heat of the step are booked on the ``_step_dhw_*`` ledgers.
         """
         q_draw = self.dhw_draw_rate(hour_of_day) if draw_power is None else draw_power
+        store = self.params.dhw_store if store is None else store
         (new_temp, self._step_dhw_refused, self._step_dhw_floor_injected,
          self._step_dhw_draw_kw) = store_step(
-            self.params.dhw_store if store is None else store, dhw_temp,
+            store, dhw_temp,
             dhw_power_thermal + exo_kw if exo_kw else dhw_power_thermal,
-            q_draw, ambient_temp, dt_hours,
+            q_draw, store.ambient_c, dt_hours,
         )
         return new_temp
 
@@ -3993,7 +3993,7 @@ class ThermalModel:
         rad_fraction = p.radiator_power_fraction
 
         # Buffer tank loss to the room it stands in
-        q_buf_loss = p.buffer_tank_heat_loss_coefficient * (T_buf - TANK_ROOM_AMBIENT_TEMP)
+        q_buf_loss = p.buffer_tank_heat_loss_coefficient * (T_buf - p.tank_room_temp)
 
         if throttled:
             (q_rad_from_buf, q_floor_from_buf, wood_draw, q_wood_loss,
@@ -4647,7 +4647,7 @@ class ThermalModel:
                 if p.two_zone_enabled:
                     u_upper, u_lower = u_first, u_second
                     q_buf_loss = p.buffer_tank_heat_loss_coefficient * (
-                        T_buf - TANK_ROOM_AMBIENT_TEMP
+                        T_buf - p.tank_room_temp
                     )
                     # COP: only the flow-temp correction varies per element
                     # (the scalar law is _batch_cop's); the draws' heat per
@@ -4675,7 +4675,7 @@ class ThermalModel:
                         drawn = q_rad + q_floor
                         if two_tank and T_wood is not None:
                             q_wood_loss = p.wood_tank_heat_loss_coefficient * (
-                                T_wood - TANK_ROOM_AMBIENT_TEMP
+                                T_wood - p.tank_room_temp
                             )
                             w = _wood_share_vec(
                                 T_wood, T_buf, flow_set, floor_temp
@@ -4947,7 +4947,6 @@ class ThermalModel:
                         self, state.dhw_temperature, dhw_power_schedule[i],
                         outdoor_temps[i], _step_humidity(humidity, i)),
                     hour_of_day=float(hours[i]),
-                    ambient_temp=TANK_ROOM_AMBIENT_TEMP,
                     dt_hours=dt_hours,
                     draw_power=draw_i,
                 )
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index c07980d5f8..be237ae667 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -854,6 +854,15 @@
               "buffer_tank_volume": "Liter. Der Speicher zwischen Wärmepumpe und Heizkreisen. Der Optimierer plant ihn erst dann als Speicher für günstige Wärme ein, wenn in den Optionen ein drosselndes Mischventil eingerichtet ist und der Speicher mindestens 100 Liter fasst; andernfalls legt das Volumen nur die Größe des Speichers im Modell fest."
             }
           },
+          "plant_room": {
+            "name": "Raum, in dem die Speicher stehen",
+            "data": {
+              "tank_room_temperature": "Temperatur im Speicherraum"
+            },
+            "data_description": {
+              "tank_room_temperature": "Mittlere Lufttemperatur um die Speicher (Warmwasser, Puffer, Holz und Kombispeicher gleichermaßen), an die sie Stillstandswärme verlieren. Behalte 20 °C für Speicher im Haus; trage den Jahresmittelwert eines unbeheizten Kellers, einer Garage oder eines Nebengebäudes ein, wenn deine dort stehen."
+            }
+          },
           "combi": {
             "name": "Kombispeicher (Warmwasser aus dem Pufferspeicher)",
             "data": {
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index da0d59f15d..d036fc20cf 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -854,6 +854,15 @@
               "buffer_tank_volume": "Litres. The tank between the heat pump and the heating circuits. The optimizer plans around it as a store of cheap heat only once a throttling mixing valve is set up in Options and the tank holds at least 100 litres; otherwise the volume only sizes the tank in the model."
             }
           },
+          "plant_room": {
+            "name": "Room the tanks stand in",
+            "data": {
+              "tank_room_temperature": "Tank room temperature"
+            },
+            "data_description": {
+              "tank_room_temperature": "Average air temperature around the storage tanks (hot water, buffer, wood and combi alike), which they lose standing heat to. Keep 20 °C for tanks indoors; set the yearly average of an unheated cellar, garage or outbuilding where yours stand there."
+            }
+          },
           "combi": {
             "name": "Combi tank (hot water from the buffer)",
             "data": {
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index e2e229e4ce..0bab5a2dda 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -854,6 +854,15 @@
               "buffer_tank_volume": "Liter. Tanken mellan värmepumpen och värmekretsarna. Optimeraren planerar kring den som ett lager av billig värme först när en strypande shuntventil är inställd under Inställningar och tanken rymmer minst 100 liter; annars dimensionerar volymen bara tanken i modellen."
             }
           },
+          "plant_room": {
+            "name": "Rummet tankarna står i",
+            "data": {
+              "tank_room_temperature": "Temperatur i tankrummet"
+            },
+            "data_description": {
+              "tank_room_temperature": "Medeltemperaturen i luften runt förrådstankarna (varmvatten, ackumulator, ved och kombitank lika), som de förlorar stilleståndsvärme till. Behåll 20 °C för tankar inomhus; ange årsmedelvärdet för en ouppvärmd källare, ett garage eller en uthusbyggnad om dina står där."
+            }
+          },
           "combi": {
             "name": "Kombitank (varmvatten från ackumulatortanken)",
             "data": {
diff --git a/dev/audit/harnesses/r11_fabric_alpha_tie.py b/dev/audit/harnesses/r11_fabric_alpha_tie.py
index 5e79fdc87c..4fcff2ef34 100644
--- a/dev/audit/harnesses/r11_fabric_alpha_tie.py
+++ b/dev/audit/harnesses/r11_fabric_alpha_tie.py
@@ -46,8 +46,8 @@ def main() -> None:
     ties = tie_diff = ctl = ctl_diff = 0
     max_ulps = 0
     for _ in range(CASES):
-        prev = rng.uniform(f.BUFFER_AMBIENT_TEMP + f.BUFFER_COOLING_MIN_DELTA + 1.0, 90.0)
-        cur = rng.uniform(f.BUFFER_AMBIENT_TEMP + f.BUFFER_COOLING_MIN_DELTA, prev)
+        prev = rng.uniform(f.DEFAULT_TANK_ROOM_TEMP + f.BUFFER_COOLING_MIN_DELTA + 1.0, 90.0)
+        cur = rng.uniform(f.DEFAULT_TANK_ROOM_TEMP + f.BUFFER_COOLING_MIN_DELTA, prev)
         dt = rng.uniform(f.BUFFER_COOLING_MIN_SAMPLE_HOURS, f.BUFFER_COOLING_MAX_SAMPLE_HOURS)
         first = f.fold_buffer_cooling(1.0, prev, cur, dt, BOUNDS)
         if first is None:
diff --git a/dev/audit/harnesses/r11_owner_wood_cost_saving.py b/dev/audit/harnesses/r11_owner_wood_cost_saving.py
index 34697c7bb5..dab58188af 100644
--- a/dev/audit/harnesses/r11_owner_wood_cost_saving.py
+++ b/dev/audit/harnesses/r11_owner_wood_cost_saving.py
@@ -25,6 +25,13 @@ and exiting non-zero on a failed assertion:
   floor <= raw wherever u - o >= |b - 1|. Ties are printed, never counted.
   The design's stated second condition (u >= |b - 1|) is printed as a
   counter-example where it fails.
+* ``removed``: the D12 row wood removed after months were booked with it
+  (review block on 18a499c9f19c). Each month kind the ledger can book with
+  wood (priced, unpriced, fireless, detector off; wood configured mid-month
+  with a fire, without one, unpriced; a wood-floor month) is read with wood
+  configured and removed: the two rows must be equal and labelled. The
+  domain is every mark ``ledger.wood_month`` reads, each alone. Null: a month
+  with no wood record carries no label with wood removed.
 """
 from __future__ import annotations
 
@@ -155,6 +162,43 @@ def arm_ledger() -> None:
           f"gap {horizon - line['kwh']:.3f}")
 
 
+# -- removed ------------------------------------------------------------------
+
+def removed_month(snapshot: dict, late: bool = False, actual: float = 0.4) -> ledger.MonthlyLedger:
+    """January of 400 quarter-hours at 1.6 kW planned, 2.0 kW reference; with
+    ``late`` the first 200 book no wood keys (wood configured mid-month)."""
+    led = ledger.MonthlyLedger()
+    t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
+    for i in range(400):
+        snap = {} if late and i < 200 else snapshot
+        led.observe_spot_and_settle_savings(t0 + timedelta(minutes=15 * i), 1.0,
+                                            {"power": 1.6, "baseline_kw": 2.0, **snap}, actual, 0.25)
+    return led
+
+
+def arm_removed() -> None:
+    no_valve = {k: v for k, v in WOOD_CFG.items() if k != const.CONF_VALVE_OUTLET_TEMP_ENTITY}
+    no_detect = {**WOOD_CFG, const.CONF_EXTERNAL_HEAT_ENABLED: False, const.CONF_DHW_WOOD_COIL_ENABLED: True}
+    kinds = {
+        "priced": removed_month(wood_fuel.wood_settlement(WOOD_CFG, True, 3.0)),
+        "unpriced": removed_month(wood_fuel.wood_settlement(no_valve, True, 3.0)),
+        "fireless": removed_month(wood_fuel.wood_settlement(WOOD_CFG, False, 0.0)),
+        "detector_off": removed_month(wood_fuel.wood_settlement(no_detect, False, 0.0)),
+        "mid_fire": removed_month(wood_fuel.wood_settlement(WOOD_CFG, True, 3.0), late=True),
+        "mid_fireless": removed_month(wood_fuel.wood_settlement(WOOD_CFG, False, 0.0), late=True),
+        "mid_unpriced": removed_month(wood_fuel.wood_settlement(no_valve, True, 3.0), late=True),
+        "floor": removed_month({"wood_heated": True}, actual=0.32),
+    }
+    now = datetime(2026, 2, 10, tzinfo=timezone.utc)
+    for name, led in kinds.items():
+        kept, gone = (led.savings_months(now, wood_configured=w)[0] for w in (True, False))
+        result("removed", name, kept == gone and "saving_wood_cost" in gone,
+               f"label {gone.get('saving_wood_cost', 'ABSENT')} saving {gone['savings_sek']} "
+               f"fuel {gone.get('fuel_sek')} basis {gone['calibration_basis']}")
+    plain = removed_month({}).savings_months(now, wood_configured=False)[0]
+    result("removed", "null_no_record", "saving_wood_cost" not in plain, f"label {plain.get('saving_wood_cost', 'ABSENT')}")
+
+
 # -- floor --------------------------------------------------------------------
 
 def floor_month(b: float, u: float, o: float) -> tuple[float, float, float]:
@@ -190,5 +234,6 @@ if __name__ == "__main__":
     arm_plan()
     arm_ledger()
     arm_floor()
+    arm_removed()
     print(f"RESULT summary: {len(FAILS)} failed {FAILS}")
     sys.exit(1 if FAILS else 0)
diff --git a/dev/audit/rounds/round11/D2/s1/golden_identities.py b/dev/audit/rounds/round11/D2/s1/golden_identities.py
index c53b67990a..23efc6509d 100644
--- a/dev/audit/rounds/round11/D2/s1/golden_identities.py
+++ b/dev/audit/rounds/round11/D2/s1/golden_identities.py
@@ -117,9 +117,9 @@ def balance_2z(self, a, out_state):
     u_up, u_lo = self._zone_loss(a["wind_speed"], a["precipitation"]) if a["_loss"] is None else a["_loss"]
     to = a["outdoor_temp"]
     loss = (u_up * (s.upper_floor_temperature - to) + u_lo * (s.lower_floor_temperature - to)
-            + p.buffer_tank_heat_loss_coefficient * (s.buffer_tank_temperature - TM.TANK_ROOM_AMBIENT_TEMP))
+            + p.buffer_tank_heat_loss_coefficient * (s.buffer_tank_temperature - p.tank_room_temp))
     if two_tank:
-        loss += p.wood_tank_heat_loss_coefficient * (s.wood_tank_temperature - TM.TANK_ROOM_AMBIENT_TEMP)
+        loss += p.wood_tank_heat_loss_coefficient * (s.wood_tank_temperature - p.tank_room_temp)
     gains = _gains(self, True, a["solar_radiation"], a["hour_of_day"])
     refused = self._step_buffer_refused + self._step_wood_refused
     dt = a["dt_hours"]
@@ -148,7 +148,7 @@ def balance_1z(self, a, out_state):
     refused = 0.0
     if thr:
         q_in += a["buffer_exo_kw"]
-        loss += p.buffer_tank_heat_loss_coefficient * (s.buffer_tank_temperature - TM.TANK_ROOM_AMBIENT_TEMP)
+        loss += p.buffer_tank_heat_loss_coefficient * (s.buffer_tank_temperature - p.tank_room_temp)
         lhs += TM._buffer_capacity(p) * (out_state.buffer_tank_temperature - s.buffer_tank_temperature)
         refused = self._step_buffer_refused
     gains = _gains(self, False, a["solar_radiation"], a["hour_of_day"])
@@ -181,13 +181,13 @@ def wrap_1z(self, *args, **kw):
     return out
 
 
-def wrap_dhw(self, dhw_temp, dhw_power_thermal, hour_of_day, ambient_temp=TM.TANK_ROOM_AMBIENT_TEMP,
-             dt_hours=0.25, draw_power=None, exo_kw=0.0, store=None):
-    new = ORIG_DHW(self, dhw_temp, dhw_power_thermal, hour_of_day, ambient_temp, dt_hours, draw_power, exo_kw, store)
+def wrap_dhw(self, dhw_temp, dhw_power_thermal, hour_of_day, dt_hours=0.25, draw_power=None, exo_kw=0.0,
+             store=None):
+    new = ORIG_DHW(self, dhw_temp, dhw_power_thermal, hour_of_day, dt_hours, draw_power, exo_kw, store)
     if L.armed:
         st = self.params.dhw_store if store is None else store
         if st.capacity_kwh_per_c > 0:
-            rhs = (dhw_power_thermal + exo_kw - self._step_dhw_draw_kw - st.ua_kw_per_c * (dhw_temp - ambient_temp)
+            rhs = (dhw_power_thermal + exo_kw - self._step_dhw_draw_kw - st.ua_kw_per_c * (dhw_temp - st.ambient_c)
                    - self._step_dhw_refused + self._step_dhw_floor_injected) * dt_hours
             r = st.capacity_kwh_per_c * (new - dhw_temp) - rhs
             L.dhw_n += 1
@@ -434,16 +434,16 @@ def bounds(name, model, a, arrays, T0, outdoor):
 
     b0 = T0["buffer_tank_temperature"]
     if buf is not None and len(buf):
-        hi_b = max(b0, p.buffer_max_temp) if thr else max(b0, TM.TANK_ROOM_AMBIENT_TEMP)
-        lo_b = min(b0, TM.TANK_ROOM_AMBIENT_TEMP, omin)
+        hi_b = max(b0, p.buffer_max_temp) if thr else max(b0, p.tank_room_temp)
+        lo_b = min(b0, p.tank_room_temp, omin)
         chk("buffer", buf, lo_b, hi_b)
     if dhw is not None and len(dhw) and p.dhw_enabled:
         st = p.dhw_store
-        chk("dhw", dhw, min(st.inlet_c, TM.TANK_ROOM_AMBIENT_TEMP, T0["dhw_temperature"]),
+        chk("dhw", dhw, min(st.inlet_c, p.tank_room_temp, T0["dhw_temperature"]),
             max(T0["dhw_temperature"], st.rating_max_temp))
     if wood is not None and len(wood):
         w0 = T0["wood_tank_temperature"]
-        chk("wood", wood, min(w0, p.dhw_inlet_reference, TM.TANK_ROOM_AMBIENT_TEMP), max(w0, TM.WOOD_TANK_MAX_TEMP))
+        chk("wood", wood, min(w0, p.dhw_inlet_reference, p.tank_room_temp), max(w0, TM.WOOD_TANK_MAX_TEMP))
     src = max(p.buffer_max_temp, b0) if thr else 75.0
     for lab, z, key in (("room", room, "room_temperature"), ("slab", slab, "slab_temperature"),
                         ("upper", upper, "upper_floor_temperature"), ("lower", lower, "lower_floor_temperature")):
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index 95b4079796..f54c8cb77b 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -263,18 +263,18 @@
  {
   "id": "C30",
   "source": "docs/configuration.md",
-  "claim": "every documented Default (97 rows) is the default the rendered options page actually carries",
+  "claim": "every documented Default (98 rows) is the default the rendered options page actually carries",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "97 compared, mismatches=[]",
+  "result": "98 compared, mismatches=[]",
   "verdict": "true",
   "truth": ""
  },
  {
   "id": "C31",
   "source": "docs/configuration.md",
-  "claim": "every documented Range (104 rows) is the NumberSelector min/max the rendered options page actually carries",
+  "claim": "every documented Range (105 rows) is the NumberSelector min/max the rendered options page actually carries",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "104 compared, mismatches=[]",
+  "result": "105 compared, mismatches=[]",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index 97d2eff4b1..38ad977161 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -33,8 +33,8 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C27 | `docs/configuration.md` | There are 25 pages | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=25 measured=25 | **true** |  |
 | C28 | `docs/configuration.md` | eight on the first menu and seventeen more behind Advanced settings | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=(8, 17) measured=(8, 17) | **true** |  |
 | C29 | `docs/architecture.md:module map` | config_flow.py -- Setup flow plus 25 option pages behind two menus | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=25 measured=25 | **true** |  |
-| C30 | `docs/configuration.md` | every documented Default (97 rows) is the default the rendered options page actually carries | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 97 compared, mismatches=[] | **true** |  |
-| C31 | `docs/configuration.md` | every documented Range (104 rows) is the NumberSelector min/max the rendered options page actually carries | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 104 compared, mismatches=[] | **true** |  |
+| C30 | `docs/configuration.md` | every documented Default (98 rows) is the default the rendered options page actually carries | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 98 compared, mismatches=[] | **true** |  |
+| C31 | `docs/configuration.md` | every documented Range (105 rows) is the NumberSelector min/max the rendered options page actually carries | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 105 compared, mismatches=[] | **true** |  |
 | C32 | `docs/architecture.md` | fewer than half of the modules import the `homeassistant` package at module level | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | sentence present=True, the module-level importers are fewer than half the package=True | **true** |  |
 | C33 | `docs/architecture.md` | the module map is the package's module list | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | missing=[], phantom=[] | **true** | 0 modules are absent from the map:  |
 | C34 | `docs/architecture.md:The Home Assistant boundary` | the boundary sentence names each module once, and only modules on disk | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | named twice=[], not on disk=[] | **true** |  |
diff --git a/dev/audit/rounds/round4/D6/claims.py b/dev/audit/rounds/round4/D6/claims.py
index eed1c5f456..4d927d80fa 100644
--- a/dev/audit/rounds/round4/D6/claims.py
+++ b/dev/audit/rounds/round4/D6/claims.py
@@ -51,8 +51,8 @@ against a document that is CORRECT.
     RESULT claims_false=0
     RESULT claims_stale=0
     RESULT claims_unverifiable=2    (1 with --links; the checker runs the default)
-    RESULT config_defaults_compared=97
-    RESULT config_ranges_compared=104
+    RESULT config_defaults_compared=98
+    RESULT config_ranges_compared=105
     RESULT arch_map_missing=0
     RESULT arch_map_phantom=0
     RESULT ha_importers_unnamed=0
diff --git a/dev/programme/delivery/4113.md b/dev/programme/delivery/4113.md
new file mode 100644
index 0000000000..d707339ea9
--- /dev/null
+++ b/dev/programme/delivery/4113.md
@@ -0,0 +1 @@
+- [#4113](https://github.com/tvofi/heatpump_optimizer/pull/4113) — **open**, R11-D12-tank-ambient: a tank's standing loss is taken against its own room, not a fixed 20 C (R11-D12-tank-ambient)
diff --git a/dev/programme/delivery/4114.md b/dev/programme/delivery/4114.md
new file mode 100644
index 0000000000..da0a28ea10
--- /dev/null
+++ b/dev/programme/delivery/4114.md
@@ -0,0 +1 @@
+- [#4114](https://github.com/tvofi/heatpump_optimizer/pull/4114) — **open**, R11-D12-cooling-writers: no space-circuit writer writes while the pump reads cooling (R11-D12-cooling-writers)
diff --git a/docs/configuration.md b/docs/configuration.md
index b2b876bbee..a7a14a3505 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -980,7 +980,13 @@ writes, at every 15-minute plan step:
   When the plan or a boost asks for heat while the mode reads cooling, a
   warning repair notice is raised once, and it clears when the mode leaves
   cooling. The power switch is left alone with *Pump duty control* on Observe
-  too. The one exception is **No cooling circuit** on the Heat pump telemetry
+  too. So, under every *Pump duty control* setting, are the space circulation
+  pump, the mixing valve target and the heat curve displace (the ECL110 topics
+  and the heat curve entity). What the optimizer had written to them is handed
+  back once when the mode turns to cooling: the pump switched on, the displace
+  to 0 or the curve's own value, the valve to the value read before its first
+  write; while the [fault hold](#a-pump-that-reports-a-fault) holds, once it
+  clears. The one exception is **No cooling circuit** on the Heat pump telemetry
   page: with it on, a cooling mode is written back to heating, and the
   switch-on follows.
 - **A pump switched off is left alone.** While the heat pump power switch
@@ -1095,6 +1101,7 @@ catalog below keys off.
 | Price the supply temperature lift (no mixing valve) | off | on/off | For a plant with **no** mixing valve, where the pump feeds the emitters directly. When on, every plan and cost accounts for the pump working harder to make hotter water: the supply temperature is the model's own weather curve plus the offset learned from the *Supply (flow) water temperature* sensor, if you set one. With that sensor the efficiency health watch also judges the pump at a common water temperature, so a hotter supply is not reported as a failing compressor, and it skips any interval where the sensor has no fresh reading — **so while that sensor is dead the watch does not judge space heating at all**. Readings judged this way keep their own baseline, so switching the option or the sensor on or off starts that baseline afresh rather than comparing unlike numbers. **The learned offset lowers the supply at most 15 K below the modelled curve and raises it at most to a 75 °C supply**; a reading above 75 °C is not learned from. The lift is only charged above a 35 °C supply. Refused together with a throttling valve, whose tank temperature already sets the price. |
 | Buffer tank size | 35 L | 10–1500, 5 steps | The tank between pump and circuits. It is only planned around as a store when a throttling valve exists and the volume is at least 100 L; below that it holds less than one optimizer step of heat. |
 | Maximum buffer tank temperature | 70 °C | 40–90 | A hard ceiling. The tank is never charged above this, however cheap electricity is. |
+| Tank room temperature | 20 °C | −10–35 | The average air temperature around the storage tanks: the hot-water tank, the buffer, the wood tank and a combi store alike lose their standing heat to it. Keep 20 °C for tanks indoors. For tanks in an unheated cellar, garage or outbuilding, enter that room's yearly average: a 55 °C tank in a 10 °C cellar loses heat across 45 °C, not the 35 °C an indoor tank does. A learned cooling rate is kept as it is when you change this. |
 | Hot water is made from the buffer tank (combi tank) | off | on/off | For one tank of heating water that serves both heating and hot water with no separate hot water tank: a multifunction or hygiene store with an internal coil, a tank-in-tank, or a fresh-water station on the buffer. The buffer and the hot water are then planned as **one** store, so its heat is counted once. Refused unless the buffer is a store (a throttling valve and at least 100 L), hot water is on and no wood coil heats the hot water. Enter the tank's heating-water volume as the buffer size. For the buffer cooling rate, prefer the datasheet's ErP standing loss S in watts at 65 °C: the loss per kelvin is S / 45 K, assuming a 20 °C room. Example: 111 W over 504 L is 2.47 W/K, about 0.106 °C/h at the 25 K reference. One probe is read as the whole tank's mean, so point the buffer sensor at the middle well (with a hot water sensor only, that one is used). A tall, stratified store without a middle well has no single probe that reads its mean, and a top probe alone reads high, so the plan believes the tank holds more heat than it does. Make the buffer temperature entity a template sensor averaging a top and a bottom probe instead. That average is an estimate of the mean, not the mean itself: the temperature between the two probes does not change in a straight line. As an example, not a guarantee: on one user's 600 L store the top and bottom probes differed by a median 24.8 K, and the top probe alone overstated the stored heat by about 9 kWh. Two tanks in one shell, a buffer section under a hot water section, are not a combi tank: set them up as two tanks. While it is on, DHW Heating Cost (next 24 h), DHW Energy (lifetime) and DHW Cost (lifetime) are counted by use. The heat pump's hot-water mode also buys the space heat drawn from the tank, and no meter can split one store by use, so each counts the tap's share of the heat the plan draws from the tank over its day, and the space heat drawn from the tank counts as space heating. Each says so in its `dhw_split` attribute, and so does the climate entity. |
 | How the tank makes hot water | Internal coil | Internal coil / Tank-in-tank / Fresh-water station / Custom | Changing it fills in the two numbers below (coil 0.85 and 30 L, tank-in-tank 0.95 and 150 L, station 0.75 and 0 L); edit them afterwards, or choose Custom. A multifunction store with a 40 L coil is Internal coil with 40 L. |
 | Exchanger effectiveness | 0.85 | 0.1–1 | (tap − cold inlet) / (tank − cold inlet) at your usual draw flow. It moves the tank temperature a tap minimum needs (45 °C at the tap from a 10 °C inlet needs 51.2 °C in the tank at 0.85); the legionella target stays a tank temperature. A station's effectiveness falls with flow (one table: 0.88 at 16 L/min, 0.58 at 38 L/min), so read it at your typical flow; manufacturers recommend at most 60 °C on the primary side. **To measure yours:** charge the tank, then let hot water run at full flow for a few minutes with a thermometer in the stream, until the tap temperature stops changing; read the tank sensor the optimizer uses at the same moment (the ratio belongs to that sensor, wherever it sits in the tank); then let the cold tap run until it settles and enter that reading as *Cold water inlet temperature* (Hot water tank and inlet), or fit a sensor on the cold pipe and set *Cold water inlet sensor*. Divide as above. Do this with a fully charged tank: when the tank is warmer at the top than at the sensor, as after a few showers, the same install read 1.10–1.15 against 0.96 when full. Read the tap value in the stream, not on the pipe, and a hot tank (50 °C and up) gives a larger difference to divide by and so a steadier result than a cool one. |
diff --git a/tests/card.mjs b/tests/card.mjs
index 02d4124c39..ee39d65ab6 100644
--- a/tests/card.mjs
+++ b/tests/card.mjs
@@ -3191,13 +3191,16 @@ check("the hand-scheduled reason has a label",
   // is the month row's own: the sensor's attribute, which follows the price in
   // force now, is set to the other label and must not move a note. The null
   // control is the page above: no wood, no note and no badge.
-  const rcpWood = (lang, rowCost) => {
+  // removed: wood taken out of the config after the month was booked, so the
+  // sensor carries no label and the plan no wood view; only the row does.
+  const rcpWood = (lang, rowCost, removed = false) => {
     const st = JSON.parse(JSON.stringify(rcpStates));
     const sav = st["sensor.heat_pump_optimizer_monthly_savings"].attributes;
     sav.saving_wood_cost = rowCost === "estimated" ? "not_counted" : "estimated";
     Object.assign(sav.savings_months[0], { saving_wood_cost: rowCost },
       rowCost === "not_counted" ? { savings_sek: null, savings_pct: null } : {});
-    st[DEFAULT_SPACE].attributes.wood_fuel = { ready: true, cheaper: false, show_whatif: true, slots: [] };
+    if (removed) delete sav.saving_wood_cost;
+    else st[DEFAULT_SPACE].attributes.wood_fuel = { ready: true, cheaper: false, show_whatif: true, slots: [] };
     const c = build(st);
     c.hass = { states: st, language: lang };
     c._onCardClick({});
@@ -3230,6 +3233,11 @@ check("the hand-scheduled reason has a label",
     `${rcpWoodEstEn.join("|")} || ${rcpWoodEstSv.join("|")}`);
   check("no wood note and no wood badge without wood",
     rcpWoodNotes(rcpPage).join("") === "");
+  const rcpWoodGone = ["not_counted", "estimated"].map((cost) => rcpWoodNotes(rcpWood("en", cost, true)).join("|"));
+  check("a month booked with wood keeps its note and badge once wood is removed from the config, by its own row",
+    rcpWoodGone[0] === rcpWoodUnEn.join("|") && rcpWoodGone[1] === rcpWoodEstEn.join("|") &&
+    /Saved 148\.00 SEK/.test(rcpWood("en", "estimated", true)) && !/Saved [0-9.]+ SEK/.test(rcpWood("en", "not_counted", true)),
+    rcpWoodGone.join(" || "));
   // R10-SAV-METER-FLOOR: a month whose booked reference fell under the meter
   // floor states no saving; the receipt and the table say why, in en and sv.
   // The null control is the page above: no row under the floor, no note.
diff --git a/tests/closures.json b/tests/closures.json
index fa9bfdd39c..b646fd913b 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -3314,8 +3314,11 @@
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/battery.py",
+   "custom_components/heatpump_optimizer/binary_sensor.py",
    "custom_components/heatpump_optimizer/boost.py",
+   "custom_components/heatpump_optimizer/button.py",
    "custom_components/heatpump_optimizer/circulation.py",
+   "custom_components/heatpump_optimizer/climate.py",
    "custom_components/heatpump_optimizer/comfort_band.py",
    "custom_components/heatpump_optimizer/comfort_floor.py",
    "custom_components/heatpump_optimizer/comfort_learning.py",
@@ -3325,6 +3328,8 @@
    "custom_components/heatpump_optimizer/cop_law.py",
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
+   "custom_components/heatpump_optimizer/datetime.py",
+   "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
@@ -3334,6 +3339,7 @@
    "custom_components/heatpump_optimizer/dhw_schedule.py",
    "custom_components/heatpump_optimizer/dhw_start.py",
    "custom_components/heatpump_optimizer/diagnosis.py",
+   "custom_components/heatpump_optimizer/diagnostics.py",
    "custom_components/heatpump_optimizer/disinfection.py",
    "custom_components/heatpump_optimizer/draw_range.py",
    "custom_components/heatpump_optimizer/drift.py",
@@ -3347,11 +3353,13 @@
    "custom_components/heatpump_optimizer/external_heat.py",
    "custom_components/heatpump_optimizer/fabric_learning.py",
    "custom_components/heatpump_optimizer/fault_hold.py",
+   "custom_components/heatpump_optimizer/fault_log.py",
    "custom_components/heatpump_optimizer/flow_anchor.py",
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/flow_limit.py",
    "custom_components/heatpump_optimizer/flow_meter.py",
    "custom_components/heatpump_optimizer/freq_control.py",
+   "custom_components/heatpump_optimizer/frontend.py",
    "custom_components/heatpump_optimizer/frost_hold.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
    "custom_components/heatpump_optimizer/heat_curve.py",
@@ -3368,6 +3376,7 @@
    "custom_components/heatpump_optimizer/modbus_prefill.py",
    "custom_components/heatpump_optimizer/name_match.py",
    "custom_components/heatpump_optimizer/narrative.py",
+   "custom_components/heatpump_optimizer/notifier.py",
    "custom_components/heatpump_optimizer/number_restore.py",
    "custom_components/heatpump_optimizer/off_restore.py",
    "custom_components/heatpump_optimizer/open_meteo.py",
@@ -3380,6 +3389,7 @@
    "custom_components/heatpump_optimizer/presets.py",
    "custom_components/heatpump_optimizer/price_model.py",
    "custom_components/heatpump_optimizer/price_tiles.py",
+   "custom_components/heatpump_optimizer/process_worker.py",
    "custom_components/heatpump_optimizer/pump_arbiter.py",
    "custom_components/heatpump_optimizer/pump_mode.py",
    "custom_components/heatpump_optimizer/pump_schedule.py",
@@ -3387,19 +3397,24 @@
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/quick_setup.py",
    "custom_components/heatpump_optimizer/quiet_windows.py",
+   "custom_components/heatpump_optimizer/repairs.py",
+   "custom_components/heatpump_optimizer/replay_doc.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/room_record.py",
    "custom_components/heatpump_optimizer/rooms.py",
    "custom_components/heatpump_optimizer/running_signal.py",
    "custom_components/heatpump_optimizer/runs.py",
    "custom_components/heatpump_optimizer/sensor.py",
+   "custom_components/heatpump_optimizer/services.py",
    "custom_components/heatpump_optimizer/setpoint_check.py",
+   "custom_components/heatpump_optimizer/silent_mode.py",
    "custom_components/heatpump_optimizer/slab_seed.py",
    "custom_components/heatpump_optimizer/slot_drivers.py",
    "custom_components/heatpump_optimizer/snapshots.py",
    "custom_components/heatpump_optimizer/solve_gate.py",
    "custom_components/heatpump_optimizer/store.py",
    "custom_components/heatpump_optimizer/supply_hold.py",
+   "custom_components/heatpump_optimizer/switch.py",
    "custom_components/heatpump_optimizer/sysid.py",
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
@@ -7478,7 +7493,7 @@
   },
   "tests/card_drift.mjs": {
    "rc": 0,
-   "seconds": 4.3
+   "seconds": 10.6
   },
   "tests/config_flow_steps.py": {
    "rc": 0,
@@ -7530,11 +7545,11 @@
   },
   "tests/features_model.py": {
    "rc": 0,
-   "seconds": 1.7
+   "seconds": 3.6
   },
   "tests/features_plan.py": {
    "rc": 0,
-   "seconds": 77.1
+   "seconds": 158.4
   },
   "tests/features_surface.py": {
    "rc": 0,
@@ -7598,7 +7613,7 @@
   },
   "tests/structure.py": {
    "rc": 0,
-   "seconds": 29.2
+   "seconds": 66.5
   },
   "tests/typing_ruler.py": {
    "rc": 0,
diff --git a/tests/features.py b/tests/features.py
index 519adde72f..e8b97d768e 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -49255,11 +49255,11 @@ R.check(
 _sb_fields = ("meter_calibration", "baseline_sek", "actual_sek", "savings_sek", "savings_pct")
 _sb_plain_rows = {f: {k: _sb_meter_row(f, False)[k] for k in _sb_fields} for f in (1.0, 0.5, 0.25)}
 R.check(
-    "a no-wood row is unchanged field by field at a meter of 1.0, 0.5 and 0.25 of the plan, the pair or not",
+    "a no-wood row is unchanged field by field at a meter of 1.0, 0.5 and 0.25 of the plan; a booked pair is wood's",
     _sb_plain_rows == {f: {"meter_calibration": f, "baseline_sek": 48.0 * f, "actual_sek": 24.0 * f,
                            "savings_sek": 24.0 * f, "savings_pct": 50.0} for f in (1.0, 0.5, 0.25)}
-    and {k: _sb_wood_free_row(0.8, 0.2, wood=False)[k] for k in _sb_fields}
-    == {k: _sb_wood_free_row(0.8, 0.2, wood=False, flag=False)[k] for k in _sb_fields},
+    and {k: _sb_wood_free_row(0.8, 0.2, wood=False)[k] for k in _sb_fields}  # wood removed after booking
+    == {k: _sb_wood_free_row(0.8, 0.2)[k] for k in _sb_fields} != {k: _sb_wood_free_row(0.8, 0.2, wood=False, flag=False)[k] for k in _sb_fields},
     repr(_sb_plain_rows),
 )
 _sb_fallback = {k: _sb_wood_free_row(0.8, 0.2, free_hours=0)[k] for k in _sb_fields}
@@ -50512,13 +50512,13 @@ R.check(
 
 
 # R10-SAV-WOOD-HEAT: the published row takes the wood floor from the house's
-# own configuration, read where the coordinator publishes it (a meter at half
-# the plan books 75 % on a wood house, 50 % on a plain one: _sb_meter_row's).
+# configuration, read where the coordinator publishes it. A meter at half the plan
+# books 75 % on a wood house and 50 % on a plain one. Its snapshots carry no wood keys.
 def _sv_published_pct(**config):
     coord = _t2_coord(**config)
     for hour in range(24):
         coord._ledger.observe_spot_and_settle_savings(
-            _SavDT(2026, 2, 9, hour, 0), 1.0, {"baseline_kw": 2.0, "power": 1.0, "wood_heated": True}, 0.5, 1.0
+            _SavDT(2026, 2, 9, hour, 0), 1.0, {"baseline_kw": 2.0, "power": 1.0, "wood_heated": True if config else None}, 0.5, 1.0
         )
     try:
         _dt_sav.now = lambda: NOW
@@ -67848,7 +67848,7 @@ def _r11ar_space_drive(stale):
     from types import SimpleNamespace
     from heatpump_optimizer import coordinator as _cm
     from heatpump_optimizer.const import MODE_AUTO
-    coord = SimpleNamespace(_mode=MODE_AUTO, _plan_is_stale=lambda: stale,
+    coord = SimpleNamespace(_mode=MODE_AUTO, _plan_is_stale=lambda: stale, _pump_signals=None, arbiter_inputs=lambda: SimpleNamespace(hass=None, config={}),
                             _config=SimpleNamespace(space_circulation_pump_entity="switch.space_pump"))
     return _cm._space_pump_to_drive(coord), _cm._plan_let_go(coord)
 
@@ -76754,10 +76754,10 @@ R.check(
     list(_eg_req) == [50.0, 60.0, 64.0] and list(_eg_ceil) == [60.0, 60.0, 65.0],
     f"{list(_eg_req)} under {list(_eg_ceil)}",
 )
-_eg_decay, _eg_gain = _eg_dhw._tank_decay(ua=2.0, dt=1.0, c_dhw=0.5)
+_eg_decay, _eg_gain = _eg_dhw._tank_decay(_eg_dhw.DhwStore(0.5, 2.0, 0.0, 0.0, 0.0, 1.0, 0.0, False), 1.0)
 R.check(
     "EG-A2 an absurdly leaky tank's decay is clamped at 0, never a negative (unstable) factor",
-    _eg_decay == 0.0 and _eg_dhw._tank_decay(0.0, 1.0, 0.5)[0] == 1.0,
+    _eg_decay == 0.0 and _eg_dhw._tank_decay(_eg_dhw.DhwStore(0.5, 0.0, 0.0, 0.0, 0.0, 1.0, 0.0, False), 1.0)[0] == 1.0,
     f"decay {_eg_decay}",
 )
 _eg_conf, _ = _eg_sysid._r2_confidence(np.array([5.0, -5.0, 5.0]), np.array([1.0, 2.0, 3.0]), 12)
diff --git a/tests/features_actuation.py b/tests/features_actuation.py
index 3a33680653..461a143659 100644
--- a/tests/features_actuation.py
+++ b/tests/features_actuation.py
@@ -389,6 +389,203 @@ for _ca_name, _ca_case, _ca_want in (
     R.check(f"pump_mode.write_mode: {_ca_name}", _ca_got == _ca_want, f"{_ca_got}")
 
 
+R.section("R11-D12-cooling-writers: the space circuit's writers leave the user's cooling season alone")
+# P2-G3 (D12 survey pass 2). The space circulation pump, the heat-curve displace
+# (ECL110 topic and curve entity) and the valve target read the one predicate the
+# supply switch reads (``pump_arbiter.cooling_mode``, via ``coordinator._space_let_go``).
+# What they armed is handed back by ``supply_hold.cycle_pass`` on the
+# ``cooling=True`` keys. The writers run as the cycle and the step tick run them
+# (``_async_step_tail``) at a warm idle step, with a displace the plan asks.
+from heatpump_optimizer import circulation as _cw_circ  # noqa: E402
+from heatpump_optimizer import fault_hold as _cw_fh  # noqa: E402
+from heatpump_optimizer import heat_curve as _cw_hc  # noqa: E402
+from heatpump_optimizer import number_restore as _cw_nr  # noqa: E402
+from heatpump_optimizer import off_restore as _cw_or  # noqa: E402
+
+_CW_T0 = datetime(2026, 7, 10, 12, 0, tzinfo=UTC)
+_CW_OPTS = ["Heating", "DHW", "Heating + DHW", "Cool", "Cool + DHW", "Auto"]
+_CW_SURF = {"pump": "switch.circ", "valve": "number.valve", "ecl110": "ecl110/displace/set",
+            "curve": "number.curve_off", "supply": "switch.hp"}
+_CW_NUM = {"unit_of_measurement": "°C", "step": 1}
+
+
+def _cw_coord(mode, *, pump=True, valve=True, curve=True, dhw=False, zones=1, displace=-2.0, fault=False):
+    """A warm idle step (indoor 24.5, outdoor 24 C) on a fresh plan; ``mode`` the select's state, None unmapped."""
+    hass = FakeHass({"sensor.indoor": FakeState("24.5", unit="°C"), "sensor.outdoor": FakeState("24.0", unit="°C"),
+                     "switch.hp": FakeState("on"), "switch.circ": FakeState("on"),
+                     "number.valve": FakeState("21", attributes={**_CW_NUM, "min": 15, "max": 30}),
+                     "number.curve_off": FakeState("-3", attributes={**_CW_NUM, "min": -4, "max": 4})})
+    cfg = {"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
+           "heat_pump_switch_entity": "switch.hp"}
+    if mode is not None:
+        hass.states.set("select.hp_mode", FakeState(mode, attributes={"options": _CW_OPTS}))
+        cfg["heat_pump_mode_entity"] = "select.hp_mode"
+    if pump:
+        cfg["space_circulation_pump_entity"] = "switch.circ"
+    if valve:
+        cfg.update(mixing_valve_mode="smart_write", mixing_valve_write_entity="number.valve", mixing_valve_target=22.0)
+    if curve:
+        cfg.update(ecl110_displace_set_topic="ecl110/displace/set", ecl110_displace_min=-5.0, ecl110_displace_max=5.0,
+                   heat_curve_displace_entity="number.curve_off", heat_curve_target_kind="offset")
+    if fault:
+        cfg["heat_pump_fault_entity"] = "binary_sensor.fault"
+        hass.states.set("binary_sensor.fault", FakeState("off", last_updated=_CW_T0 - timedelta(hours=1)))
+    if dhw:
+        cfg.update(dhw_temp_entity="sensor.dhw", dhw_tank_volume=180.0)
+        hass.states.set("sensor.dhw", FakeState("47", unit="°C"))
+    if zones == 2:
+        cfg.update(two_zone_mode="on", upper_floor_temp_entity="sensor.up", lower_floor_temp_entity="sensor.lo")
+        hass.states.set("sensor.up", FakeState("24", unit="°C"))
+        hass.states.set("sensor.lo", FakeState("24.2", unit="°C"))
+    # Each install its own entry: the off-restore record is persisted per entry id.
+    coord = Coord(hass, FakeEntry(data=cfg, entry_id=f"cw_{mode}_{pump}{valve}{curve}{dhw}{zones}{displace}{fault}"))
+    coord._mode = "auto"
+    coord._optimization_result = SimpleNamespace(
+        power_schedule=[0.0] * 8, dhw_power_schedule=[0.0] * 8, optimal_setpoints=[21.0] * 8,
+        timestamps=[_CW_T0 + timedelta(minutes=15 * i) for i in range(8)])
+    coord._current_action = {"heat_pump_on": False, "displace_value": displace}
+    coord._plan_is_stale = lambda *a, **k: False  # a fresh plan; staleness is not the axis
+    return hass, coord
+
+
+async def _cw_pass(coord, apply=False):
+    """The cycle's read, its restore pass where ``apply``, then the step-derived writers."""
+    _ca_dt.freeze(_CW_T0)
+    try:
+        await coord._update_current_state()
+        if apply:
+            await coord._apply_action()
+        await coord._async_step_tail()
+    finally:
+        _ca_dt.freeze(None)
+
+
+def _cw_writes(hass, since=0):
+    """Service calls production sent per surface, from call ``since`` on."""
+    out = dict.fromkeys(_CW_SURF, 0)
+    for _dom, _svc, data in hass.services.calls[since:]:
+        for k, target in _CW_SURF.items():
+            out[k] += (data or {}).get("entity_id") == target or (data or {}).get("topic") == target
+    return out
+
+
+# The matrix: the mode slot (heating, cooling, cooling with hot water, a mode the
+# pump table does not know, unmapped) x hot water x zones x the curve surfaces x
+# the space pump x the valve. Each row's expectation: one write per configured
+# space writer outside cooling, none in it; the supply switch none (the step
+# writers never write it). The heating rows are the null control: they read the
+# same at the merge base. Each row asserts its own preconditions (two zones and hot
+# water as configured), so a row that stopped building its axis refuses.
+_CW_MODES = ("Heating", "Cool", "Cool + DHW", "Auto", None)
+_cw_rows, _cw_bad = 0, []
+for _m in _CW_MODES:
+    for _dhw in (False, True):
+        for _z in (1, 2):
+            for _curve in (False, True):
+                for _pump in (False, True):
+                    for _valve in (False, True):
+                        _h, _c = _cw_coord(_m, pump=_pump, valve=_valve, curve=_curve, dhw=_dhw, zones=_z)
+                        _ca_run(_cw_pass(_c))
+                        _cool = _m is not None and _ca_pm.capability(_m).cooling
+                        _want = {"pump": _pump, "valve": _valve, "ecl110": _curve, "curve": _curve, "supply": False}
+                        _want = {k: int(v and not _cool) for k, v in _want.items()}
+                        _pre = (_c._thermal_params.two_zone_enabled == (_z == 2)
+                                and _c._thermal_params.dhw_enabled == _dhw)
+                        _cw_rows += 1
+                        if _cw_writes(_h) != _want or not _pre:
+                            _cw_bad.append((_m, _dhw, _z, _curve, _pump, _valve, _cw_writes(_h), _pre))
+R.check(
+    "every row of the matrix: the space writers write outside cooling and not in it "
+    "(mode Cool and Cool + DHW), the null control rows (Heating, Auto, unmapped) unchanged",
+    _cw_rows == 160 and not _cw_bad,
+    f"rows={_cw_rows} bad_by_mode={ {m: sum(b[0] == m for b in _cw_bad) for m in _CW_MODES} }",
+)
+
+
+# The hand-back. A heating pass arms each writer (and the cycle writes the supply
+# switch off). The select turned to cooling restores each to its baseline once:
+# curve offset and topic to neutral 0, the valve to the 21 it read, the pump idled
+# off by the heating pass back on. It writes the supply switch nothing, and a
+# second cooling pass writes nothing. Null control: back to Heating, the pump, the
+# valve and the topic are written again (the curve entity's own rate guard holds).
+async def _cw_handback():
+    hass, coord = _cw_coord("Heating", displace=0.0)
+    await _cw_pass(coord, apply=True)
+    heat = _cw_writes(hass)
+    hass.states.set("select.hp_mode", FakeState("Cool", attributes={"options": _CW_OPTS}))
+    n0 = len(hass.services.calls)
+    await _cw_pass(coord, apply=True)
+    n1 = len(hass.services.calls)
+    back = hass.services.calls[n0:n1]
+    await _cw_pass(coord, apply=True)
+    n2 = len(hass.services.calls)
+    hass.states.set("select.hp_mode", FakeState("Heating", attributes={"options": _CW_OPTS}))
+    hass.states.set("switch.circ", FakeState("on"))
+    await _cw_pass(coord, apply=True)
+    return heat, back, n2 - n1, _cw_writes(hass, n2)
+
+
+_cw_hb = _ca_run(_cw_handback())
+R.check(
+    "the cooling hand-back: each armed space writer restored once to its baseline, the "
+    "supply switch untouched, nothing at the next cooling pass, the writers back in heating",
+    not isinstance(_cw_hb, str)
+    and _cw_hb[0] == {"pump": 1, "valve": 1, "ecl110": 1, "curve": 1, "supply": 1}
+    and sorted((c[1], (c[2] or {}).get("entity_id") or (c[2] or {}).get("topic"),
+                (c[2] or {}).get("value", (c[2] or {}).get("payload"))) for c in _cw_hb[1])
+    == [("publish", "ecl110/displace/set", "0"), ("set_value", "number.curve_off", 0),
+        ("set_value", "number.valve", 21), ("turn_on", "switch.circ", None)]
+    and _cw_hb[2] == 0
+    and (_cw_hb[3]["pump"], _cw_hb[3]["valve"], _cw_hb[3]["ecl110"]) == (1, 1, 1),
+    f"{_cw_hb}",
+)
+
+# The hand-back waits out a latched fault hold, as the stale one does. With the alarm
+# on for 11 minutes (past FAULT_HOLD_AFTER, latched by the production consult) and
+# the select turned to cooling, a pass restores nothing. Once the alarm clears, the
+# next pass hands the four back. Null control: the same install with no alarm hands them
+# back at the first cooling pass (the hand-back check above).
+async def _cw_fault_hold():
+    hass, coord = _cw_coord("Heating", displace=0.0, fault=True)
+    await _cw_pass(coord, apply=True)
+    hass.states.set("select.hp_mode", FakeState("Cool", attributes={"options": _CW_OPTS}))
+    seen = []
+    for alarm, since in (("on", -11), ("off", 0)):
+        hass.states.set("binary_sensor.fault", FakeState(alarm, last_updated=_CW_T0 + timedelta(minutes=since)))
+        held = _cw_fh.consult(coord.entry, coord.arbiter_inputs(), _CW_T0)
+        n0 = len(hass.services.calls)
+        await _cw_pass(coord, apply=True)
+        seen.append((held, sorted(_cw_writes(hass, n0).items())))
+    return seen
+
+
+_cw_fhb = _ca_run(_cw_fault_hold())
+_cw_four = sorted({"pump": 1, "valve": 1, "ecl110": 1, "curve": 1, "supply": 0}.items())
+R.check(
+    "the cooling hand-back is held while the fault hold latches, and lands once it clears",
+    _cw_fhb == [(True, sorted(dict.fromkeys(_CW_SURF, 0).items())), (False, _cw_four)],
+    f"{_cw_fhb}",
+)
+
+
+# The census of the enumeration rule (``grep -n register_consumer``): every registered
+# off-restore key carries a deliberate cooling disposition, and a key added without one
+# refuses here. The space circuit's are handed back; the supply switch and the space
+# set-point are the arbiter's own cooling guard (``pump_arbiter.desired``), the hot-water
+# loop and the frequency serve hot water in a cooling mode too, the row is a release.
+_CW_DISPOSITION = {
+    _cw_circ.SPACE: True, _cw_hc.CONSUMER: True, _cw_hc.MQTT_CONSUMER: True, _cw_nr.VALVE_RESTORE: True,
+    _cw_circ.DHW: False, _cw_nr.FREQUENCY_RESTORE: False,
+    _ca_pa.SUPPLY: False, _ca_pa.CONSUMER: False, _ca_pa.ROW: False,
+}
+R.check(
+    "every off-restore key has its cooling disposition, the space circuit's four handed back",
+    set(_cw_or._STALE) == set(_CW_DISPOSITION)
+    and {k: _cw_or._COOLING_RESTORES[k] for k in _cw_or._STALE} == _CW_DISPOSITION,
+    f"{sorted(_cw_or._STALE)} {_cw_or._COOLING_RESTORES}",
+)
+
+
 # --- R10-DRAW-MAP-EVIDENCE part B (design/R10-DRAW-MAP-EVIDENCE at 9aa450f5,
 # approved at design-verdict f10dd418, its notes r12 and r14 to r18, and the
 # owner's rulings of 2026-11-14). This is the power-response sweep, armed only by its
diff --git a/tests/features_model.py b/tests/features_model.py
index ced140acbf..6f975084b2 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -14,20 +14,37 @@ the law moves.
 """
 from __future__ import annotations
 
+import ast
 import asyncio
+import io
 import sys
-from dataclasses import replace
+import tokenize
+from dataclasses import astuple, replace
+from datetime import timedelta
+from pathlib import Path
+from types import SimpleNamespace
+from unittest import mock
 
 import numpy as np
 
 from harness import FakeEntry, FakeHass, Results
 
+from heatpump_optimizer import const as _tr_const
+from heatpump_optimizer import config_flow as _tr_cf
 from heatpump_optimizer import cop_law as _cm_law
+from heatpump_optimizer import entry_config as _tr_ec
+from heatpump_optimizer import dhw_planner as _tr_dp
+from heatpump_optimizer import mixing_valve as _tr_mv
+from heatpump_optimizer import optimizer as _tr_opt
+from heatpump_optimizer import sysid as _tr_sysid
+from heatpump_optimizer import thermal_model as _tr_tm
+from heatpump_optimizer.dhw_learning import DhwProfileLearner as _TrLearner
 from heatpump_optimizer import sensor as _cm_sensor
 from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
 from heatpump_optimizer.coordinator import _publish_params as _cm_publish, _watch_lift as _cm_watch_lift
 from homeassistant.helpers import storage as _cm_storage
-from heatpump_optimizer.thermal_model import ThermalModel as _CmTM, ThermalParameters as _CmTP
+from homeassistant.util import dt as _tr_dt
+from heatpump_optimizer.thermal_model import ThermalModel as _CmTM, ThermalParameters as _CmTP, ThermalState
 
 R = Results("Feature modules: the model seam")
 
@@ -376,4 +393,431 @@ R.check("a baseline key reads as its bucket and curve, writes back as itself, an
         and (_cm_law.lift_curve(None), _cm_law.lift_curve(_cm_model().params.cop_map)) == ("lift", "maplift"),
         f"{[_cm_law.baseline_bucket(k) for k in _CM_KEYS]} {_cm_unknown}")
 
+R.section("every tank loses standing heat to the room it stands in (R11-D12-tank-ambient)")
+
+# One option, ``tank_room_temperature``, names the air around every storage
+# tank. The census drives each production reader of it at three rooms: the
+# option unset, set to the 20 °C default (the null control: bitwise equal to
+# unset), and an 8 °C cellar, where each reader must lose more heat. Its
+# precondition is an AST enumeration of the readers, so a new one the census
+# does not drive refuses here rather than reading the default silently.
+_TR_ROOMS = (None, 20.0, 8.0)
+_TR_PKG = Path(_cm_law.__file__).parent
+
+
+def _tr_params(room, **fields):
+    config = {} if room is None else {_tr_const.CONF_TANK_ROOM_TEMP: room}
+    return replace(_CmTP.from_config(config), **fields)
+
+
+def _tr_readers():
+    """``{(module, qualname)}`` of every production function reading the tank's room."""
+    found = set()
+    for path in sorted(_TR_PKG.glob("*.py")):
+        tree = ast.parse(path.read_text())
+
+        def walk(node, scope):
+            for child in ast.iter_child_nodes(node):
+                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
+                    walk(child, scope + (child.name,))
+                    continue
+                if isinstance(child, ast.Attribute) and child.attr in ("tank_room_temp", "ambient_c") \
+                        and isinstance(child.ctx, ast.Load):
+                    found.add((path.stem, ".".join(s for s in scope if not s.startswith("<"))))
+                walk(child, scope)
+        walk(tree, ())
+    return found
+
+
+def _tr_fixed_ambients():
+    """``{(module, NAME): count}`` of every upper-case *AMBIENT* name a production module's code holds."""
+    counts = {}
+    for path in sorted(_TR_PKG.glob("*.py")):
+        for tok in tokenize.generate_tokens(io.StringIO(path.read_text()).readline):
+            if tok.type == tokenize.NAME and "AMBIENT" in tok.string and tok.string.isupper():
+                counts[(path.stem, tok.string)] = counts.get((path.stem, tok.string), 0) + 1
+    return counts
+
+
+R.check("the fixed ambient names survive only as the default's definition and the two dataclass defaults",
+        _tr_fixed_ambients() == {("const", "DHW_COOLING_REFERENCE_AMBIENT_TEMP"): 3,
+                                 ("thermal_model", "TANK_ROOM_AMBIENT_TEMP"): 3},
+        f"{_tr_fixed_ambients()}")
+
+_tr_p = {r: _tr_params(r) for r in _TR_ROOMS}
+R.check("the option reads into the parameters and the hot-water store; unset is the 20 °C reference room",
+        [(_tr_p[r].tank_room_temp, _tr_p[r].dhw_store.ambient_c) for r in _TR_ROOMS]
+        == [(20.0, 20.0), (20.0, 20.0), (8.0, 8.0)]
+        and _tr_const.DEFAULT_TANK_ROOM_TEMP == _tr_const.DHW_COOLING_REFERENCE_AMBIENT_TEMP,
+        f"{[(_tr_p[r].tank_room_temp, _tr_p[r].dhw_store.ambient_c) for r in _TR_ROOMS]}")
+
+_tr_field = [f for f in _tr_cf._OPTION_FIELDS if f.key == _tr_const.CONF_TANK_ROOM_TEMP]
+R.check("the options flow asks for the room once, on the heat-storage page, -10..35 °C, default the reference room",
+        [(f.step, f.group, f.default, f.widget.config["min"], f.widget.config["max"]) for f in _tr_field]
+        == [("building", "plant_room", 20.0, -10, 35)], f"{_tr_field}")
+R.check("a stored non-number repairs to its number, or to the reference room when it is none",
+        _tr_ec.number_repairs({_tr_const.CONF_TANK_ROOM_TEMP: "12.5", "x": 1})
+        == {_tr_const.CONF_TANK_ROOM_TEMP: 12.5}
+        and _tr_ec.number_repairs({_tr_const.CONF_TANK_ROOM_TEMP: "cellar"})
+        == {_tr_const.CONF_TANK_ROOM_TEMP: 20.0},
+        f"{_tr_ec.number_repairs({_tr_const.CONF_TANK_ROOM_TEMP: '12.5'})}")
+_TR_W = 8
+_tr_weather = _tr_tm.WeatherSeries(outdoor_temps=np.full(_TR_W, -5.0), wind_speeds=np.zeros(_TR_W),
+                                   precipitation=np.zeros(_TR_W), solar_radiation=np.zeros(_TR_W),
+                                   humidity=np.full(_TR_W, 80.0), external_heat_kw=np.zeros(_TR_W))
+_TR_PLANTS = {
+    # The D12 axes this change reaches: zones x valve x wood x hot water x combi.
+    "one zone, no valve": {},
+    "one zone, valve": {"mixing_valve_mode": _tr_mv.MODE_MANUAL, "buffer_tank_volume": 300.0},
+    "two zones, no valve": {"two_zone_enabled": True, "buffer_tank_volume": 300.0},
+    "two zones, valve": {"two_zone_enabled": True, "buffer_tank_volume": 300.0,
+                         "mixing_valve_mode": _tr_mv.MODE_MANUAL},
+    "two zones, valve, wood tank": {"two_zone_enabled": True, "buffer_tank_volume": 300.0,
+                                    "mixing_valve_mode": _tr_mv.MODE_MANUAL, "wood_tank_configured": True,
+                                    "wood_tank_volume": 1000.0},
+    "two zones, valve, combi": {"two_zone_enabled": True, "buffer_tank_volume": 300.0, "dhw_enabled": True,
+                                "mixing_valve_mode": _tr_mv.MODE_MANUAL, "dhw_combi_tank_enabled": True},
+}
+
+_tr_combi_flags = (_tr_p[8.0].dhw_store.combi, _tr_params(8.0, **_TR_PLANTS["two zones, valve, combi"]).dhw_store.combi)
+R.check("the room rides the store without moving its combi flag (separate tank: no; combi: yes)",
+        _tr_combi_flags == (False, True), f"{_tr_combi_flags}")
+
+
+def _tr_state(wood):
+    return ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=-5.0,
+                        upper_floor_temperature=21.0, lower_floor_temperature=21.0,
+                        buffer_tank_temperature=50.0, dhw_temperature=55.0,
+                        wood_tank_temperature=70.0 if wood else None)
+
+
+def _tr_walk(room, plant):
+    """(scalar trajectory, batch row, hot-water trajectory) of one plant at one room, pump off."""
+    fields = _TR_PLANTS[plant]
+    model = _CmTM(_tr_params(room, **fields))
+    state = _tr_state(fields.get("wood_tank_configured", False))
+    hours = np.arange(_TR_W) * 0.25
+    scalar = model.simulate_trajectory(state, np.zeros(_TR_W), _tr_weather, step_hours=hours)
+    batch = model.simulate_trajectory_batch(state, np.zeros((1, _TR_W)), _tr_weather, step_hours=hours)
+    dhw = model.simulate_trajectory_with_dhw(state, np.zeros(_TR_W), np.zeros(_TR_W), _tr_weather,
+                                             step_hours=hours, dhw_draw_rates=np.zeros(_TR_W))
+    return scalar, batch, dhw
+
+
+_tr_walks = {(r, k): _tr_walk(r, k) for r in _TR_ROOMS for k in _TR_PLANTS}
+
+
+def _tr_same(a, b):
+    if isinstance(a, dict):
+        return a.keys() == b.keys() and all(_tr_same(a[k], b[k]) for k in a)
+    if isinstance(a, (tuple, list)):
+        return len(a) == len(b) and all(_tr_same(x, y) for x, y in zip(a, b))
+    if a is None or b is None:
+        return a is b
+    return np.array_equal(np.asarray(a), np.asarray(b))
+
+
+_tr_null = [k for k in _TR_PLANTS if not _tr_same(_tr_walks[(None, k)], _tr_walks[(20.0, k)])]
+R.check("null control: every plant's trajectories at an explicit 20 °C room equal the option unset, bit for bit",
+        not _tr_null, f"{_tr_null}")
+_tr_parity = [k for k in _TR_PLANTS
+              if not np.array_equal(_tr_walks[(8.0, k)][0][4], _tr_walks[(8.0, k)][1]["buffer"][0])
+              or (_tr_walks[(8.0, k)][0][6] is not None
+                  and not np.array_equal(_tr_walks[(8.0, k)][0][6], _tr_walks[(8.0, k)][1]["wood"][0]))]
+R.check("in an 8 °C room the batch twin still equals the scalar walk's buffer and wood tank, bit for bit",
+        not _tr_parity, f"{_tr_parity}")
+# The buffer is modelled as a store everywhere but a one-zone plant with no
+# valve; the separate hot-water tank everywhere but combi, where the buffer is it.
+_tr_buf_cold = {k: float(_tr_walks[(20.0, k)][0][4][-1] - _tr_walks[(8.0, k)][0][4][-1]) for k in _TR_PLANTS}
+_tr_dhw_cold = {k: float(_tr_walks[(20.0, k)][2][4][-1] - _tr_walks[(8.0, k)][2][4][-1]) for k in _TR_PLANTS}
+R.check("a colder room ends every modelled buffer colder; the unmodelled one-zone tank is untouched",
+        all((v > 1e-6) == (k != "one zone, no valve") for k, v in _tr_buf_cold.items())
+        and _tr_buf_cold["one zone, no valve"] == 0.0, f"{_tr_buf_cold}")
+R.check("a colder room ends every hot-water store colder, combi's shared one included",
+        all(v > 1e-6 for v in _tr_dhw_cold.values()), f"{_tr_dhw_cold}")
+_tr_wood = {r: _tr_walks[(r, "two zones, valve, wood tank")][0][6][-1] for r in (20.0, 8.0)}
+R.check("a colder room ends the wood tank colder", _tr_wood[8.0] < _tr_wood[20.0] - 1e-6, f"{_tr_wood}")
+
+# Decay depends on the height above the room alone: the coast from 55 to 45 °C
+# in an 8 °C room is the coast from 67 to 57 °C in a 20 °C one.
+_tr_coast = (_CmTM(_tr_p[8.0]).dhw_coast_hours(55.0, 45.0), _CmTM(_tr_p[None]).dhw_coast_hours(67.0, 57.0))
+R.check("a tank's coast between two temperatures depends only on their height above its room",
+        _tr_coast[0] == _tr_coast[1] and 0.0 < _tr_coast[0] < 168.0, f"{_tr_coast}")
+
+# Each remaining reader, one driver each: (option unset, 20 °C, 8 °C) and the
+# direction a colder room must move it.
+_tr_store = _tr_p[8.0].dhw_store
+_tr_combi = {r: _tr_tm.dhw_store_of(_tr_params(r, **_TR_PLANTS["two zones, valve, combi"])) for r in _TR_ROOMS}
+
+
+def _tr_tm_model(room, plant="two zones, valve"):
+    return _CmTM(_tr_params(room, **_TR_PLANTS[plant]))
+
+
+def _tr_optimizer(room, plant="two zones, valve", **fields):
+    return _tr_opt.HeatPumpOptimizer(
+        _CmTM(_tr_params(room, **{**_TR_PLANTS[plant], **fields})),
+        _tr_opt.OptimizationConfig(horizon_hours=24, time_step_minutes=15, target_temp=21.0,
+                                   min_temp=19.0, max_temp=23.0))
+
+
+def _tr_learner(room):
+    learner = _TrLearner(FakeHass(), f"tr{room}", lambda: _tr_params(room, dhw_enabled=True),
+                         publish=lambda *a, **k: None, frozen=lambda *a, **k: None,
+                         heating_active=lambda: False, external_heat_active=lambda: False)
+    asyncio.run(learner.async_learn_cooling(50.0, 49.0, 2.0))
+    return learner.cooling_rate, learner._standby_rate(50.0)
+
+
+# Standing loss is a function of the tank's height above its room alone: half a
+# kelvin above it, the modelled standby rate is half a kelvin's share of the
+# reference difference, in either room.
+_tr_half = [_TrLearner(FakeHass(), f"trh{r}", lambda r=r: _tr_params(r, dhw_enabled=True),
+                       publish=lambda *a, **k: None, frozen=lambda *a, **k: None, heating_active=lambda: False,
+                       external_heat_active=lambda: False)._standby_rate(r + 0.5) for r in (20.0, 8.0)]
+R.check("half a kelvin above its room, a tank's standby rate is the rate x 0.5 / 25 in a 20 and an 8 °C room",
+        _tr_half == [_tr_params(None).dhw_cooling_rate * 0.5 / _tr_const.DHW_COOLING_REFERENCE_DELTA] * 2,
+        f"{_tr_half}")
+_tr_below = _TrLearner(FakeHass(), "trb8", lambda: _tr_params(8.0, dhw_enabled=True), publish=None, frozen=None,
+                       heating_active=None, external_heat_active=None)._standby_rate(7.0)
+R.check("a tank below its room is modelled with no standby cooling, never a negative one", _tr_below == 0.0,
+        f"{_tr_below}")
+
+
+def _tr_ceiling(room):
+    """The charge ceiling with no house draw (25 °C out) and a COP falling to 0 at 90 °C."""
+    opt = _tr_optimizer(room, buffer_tank_volume=750.0, buffer_max_temp=90.0)
+    with mock.patch.object(opt.model, "marginal_cop", lambda *a, store_temp, **k: 0.002 * (90.0 - store_temp)):
+        return opt._buffer_charge_ceiling(25.0)
+
+
+def _tr_planner(room, **fields):
+    planner = _tr_dp.DhwPlanner(_CmTM(_tr_params(room, dhw_enabled=True, **fields)),
+                                _tr_opt.OptimizationConfig(horizon_hours=24, time_step_minutes=15))
+    return planner
+
+
+def _tr_floors(room):
+    planner = _tr_planner(room, dhw_tank_volume=1500.0, dhw_daily_consumption=50.0)
+    windows, _ = planner._effective_dhw_windows()
+    n = 96
+    return planner._dhw_window_floors(planner.model.params, windows, np.arange(n) * 0.25 % 24.0,
+                                      None, 0.25, n, None)[6]
+
+
+def _tr_clamp(room):
+    planner = _tr_planner(room)
+    n = 8
+    return planner._clamp_dhw_to_capacity(np.full(n, 3.0), 59.0, np.full(n, 0.0), np.zeros(n), 0.25,
+                                          np.full(n, 60.0))
+
+
+def _tr_baseline(room):
+    planner = _tr_planner(room)
+    n = 8
+    return planner._baseline_dhw_economics(np.zeros(n), n, 55.0, lambda x: float(np.sum(x)),
+                                           np.zeros(n), np.zeros(n), np.zeros(n))[0]
+
+
+def _tr_sweep(room):
+    opts = {} if room is None else {_tr_const.CONF_TANK_ROOM_TEMP: room}
+    coord = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor",
+                                              "outdoor_temp_entity": "sensor.outdoor"},
+                                        options=opts, entry_id=f"trs{room}"))
+    coord._thermal_params.dhw_enabled = True
+    coord._prices = [{"total": 1.0}] * 24
+    return [c["cost_per_day"] for c in coord._dhw_setpoint_sweep()["candidates"]]
+
+
+def _tr_buffer_learn(room):
+    opts = {} if room is None else {_tr_const.CONF_TANK_ROOM_TEMP: room}
+    coord = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor",
+                                              "outdoor_temp_entity": "sensor.outdoor"},
+                                        options=opts, entry_id=f"trb{room}"))
+    rates = []
+    coord._buffer_cooling_bounds = lambda: (0.0, 1e9)
+    coord._apply_buffer_cooling_rate = rates.append
+
+    async def no_save():
+        return None
+
+    coord._async_save_thermal_learning = no_save
+    coord._learning_frozen = lambda *a, **k: None
+    coord._current_action = {"power": 0.0}
+    base = _tr_dt.now()
+    coord._last_buffer_temp_sample, coord._last_buffer_sample_time = 50.0, base - timedelta(hours=1)
+    coord._buffer_heating_since_sample = False
+    _tr_dt.freeze(base)
+    try:
+        asyncio.run(coord._async_learn_buffer_cooling(48.0))
+    finally:
+        _tr_dt.freeze(None)
+    return rates[0] if rates else float("nan")
+
+
+_TR_DRIVERS = {
+    # (module, reader): (driver(room), "colder must": "less" | "more" | "differ")
+    ("thermal_model", "dhw_store_of"): (lambda r: _tr_tm.dhw_store_of(_tr_params(r)).ambient_c, "less"),
+    ("thermal_model", "combi_space_net_kw"): (
+        lambda r: _tr_tm.combi_space_net_kw(_tr_combi[r], [50.0, 50.0], [0.0], 0.25)[0], "more"),
+    ("thermal_model", "_single_valve_rates"): (
+        lambda r: _tr_tm._single_valve_rates(_tr_tm_model(r, "one zone, valve").params, 50.0, 24.0, 0.0,
+                                             -5.0, 0.1, None, 0.25)[1], "less"),
+    ("thermal_model", "valve_charge_demand"): (
+        lambda r: _tr_tm.valve_charge_demand(_tr_tm_model(r), _tr_state(False), 2.0, -5.0, 0.0, 0.0, 0.25),
+        "more"),
+    ("thermal_model", "_valve_two_zone_delivery"): (
+        lambda r: _tr_walks[(r, "two zones, valve, wood tank")][0][6][-1], "less"),
+    ("thermal_model", "ThermalModel.dhw_coast_hours"): (
+        lambda r: _tr_tm_model(r).dhw_coast_hours(55.0, 45.0), "less"),
+    ("thermal_model", "ThermalModel.simulate_dhw_step"): (
+        lambda r: _tr_tm_model(r).simulate_dhw_step(55.0, 0.0, 0.0, draw_power=0.0), "less"),
+    ("thermal_model", "ThermalModel._simulate_step_two_zone"): (
+        lambda r: _tr_walks[(r, "two zones, no valve")][0][4][-1], "less"),
+    ("thermal_model", "ThermalModel.simulate_trajectory_batch"): (
+        lambda r: _tr_walks[(r, "two zones, valve, wood tank")][1]["buffer"][0][-1], "less"),
+    ("optimizer", "_thermostat_demand"): (
+        lambda r: _tr_opt._thermostat_demand(_tr_tm_model(r, "two zones, no valve"), _tr_state(False), 21.0,
+                                             -5.0, 0.0, 0.0, 0.0, 0.25, 1.0), "more"),
+    ("optimizer", "HeatPumpOptimizer._buffer_survival"): (
+        lambda r: _tr_optimizer(r, buffer_tank_volume=750.0)._buffer_survival(np.full(96, 15.0), None, 70.0),
+        "less"),
+    ("optimizer", "HeatPumpOptimizer._buffer_charge_ceiling.net"): (_tr_ceiling, "less"),
+    ("dhw_planner", "_tank_decay"): (lambda r: _tr_dp._tank_decay(_tr_p[r].dhw_store, 0.25)[1], "less"),
+    ("dhw_planner", "DhwPlanner._baseline_dhw_economics"): (lambda r: float(_tr_baseline(r)[0]), "more"),
+    ("dhw_planner", "DhwPlanner._dhw_window_floors"): (lambda r: float(np.max(_tr_floors(r))), "more"),
+    # Held on its ceiling, the clamp buys exactly the standing loss at 60 °C:
+    # the 8 °C room's (60 - 8) over the 20 °C room's (60 - 20), at one COP.
+    ("dhw_planner", "DhwPlanner._clamp_dhw_to_capacity"): (lambda r: float(_tr_clamp(r)[1]), "more"),
+    ("dhw_learning", "DhwProfileLearner._standby_rate"): (lambda r: _tr_learner(r)[1], "more"),
+    ("dhw_learning", "DhwProfileLearner.async_learn_cooling"): (lambda r: _tr_learner(r)[0], "less"),
+    # The tank's room enters the held balance's tank row only, which fixes the
+    # hold power Q -- a value _held_state discards -- so its state is inert to it.
+    ("sysid", "_held_state"): (
+        lambda r: astuple(_tr_sysid._held_state(_tr_tm_model(r), 21.0, -5.0))[:6], "inert"),
+    ("coordinator", "HeatPumpOptimizerCoordinator._dhw_setpoint_sweep"): (lambda r: _tr_sweep(r)[-1], "more"),
+    ("coordinator", "HeatPumpOptimizerCoordinator._async_learn_buffer_cooling"): (
+        lambda r: _tr_buffer_learn(r), "less"),
+}
+# No hot-water tank: the sweep reads no room (it answers nothing). Stored or
+# seeded learner state reads none either: a rate learned before the option was
+# set is kept as stored, unconverted, in every room.
+_tr_nodhw = []
+for _tr_r in _TR_ROOMS:
+    _tr_c = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"},
+                                        options={} if _tr_r is None else {_tr_const.CONF_TANK_ROOM_TEMP: _tr_r},
+                                        entry_id=f"trn{_tr_r}"))
+    _tr_c._prices = [{"total": 1.0}] * 24
+    _tr_nodhw.append((_tr_c._dhw_setpoint_sweep(), _tr_c._buffer_cooling_rate,
+                      _TrLearner(FakeHass(), f"trl{_tr_r}", lambda r=_tr_r: _tr_params(r, dhw_cooling_rate=0.7),
+                                 publish=None, frozen=None, heating_active=None, external_heat_active=None).cooling_rate))
+R.check("no hot-water tank: no sweep in any room; the buffer and hot-water rates seed the same in every room",
+        _tr_nodhw[0] == _tr_nodhw[1] == _tr_nodhw[2] and _tr_nodhw[0][0] == {} and _tr_nodhw[0][2] == 0.7,
+        f"{_tr_nodhw}")
+_tr_hold = (_tr_clamp(8.0)[1], _tr_clamp(None)[1])
+R.check("on its ceiling the clamp buys the standing loss: 8 °C room / 20 °C room = (60 - 8) / (60 - 20)",
+        abs(_tr_hold[0] / _tr_hold[1] - 52.0 / 40.0) < 1e-9, f"{_tr_hold}")
+
+
+def _tr_sweep_at(room, dhw_min):
+    coord = Coord(FakeHass(), FakeEntry(data={"indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"},
+                                        options={_tr_const.CONF_TANK_ROOM_TEMP: room, _tr_const.CONF_DHW_MIN_TEMP: dhw_min},
+                                        entry_id=f"trw{room}{dhw_min}"))
+    coord._thermal_params.dhw_enabled = True
+    coord._prices = [{"total": 1.0}] * 24
+    return [c["cost_per_day"] for c in coord._dhw_setpoint_sweep()["candidates"]]
+
+
+# The sweep's standby is taken at the band's mean, 0.5 x (setpoint + minimum),
+# above the room: a 12 K colder room with a 24 K lower minimum prices the same.
+_tr_sweeps = (_tr_sweep_at(8.0, 16.0), _tr_sweep_at(20.0, 40.0))
+R.check("the setpoint sweep's standby depends on the band's mean height above the room alone",
+        _tr_sweeps[0] == _tr_sweeps[1], f"{_tr_sweeps}")
+
+
+def _tr_base_at(room, setpoint):
+    planner = _tr_planner(room)
+    return float(planner._baseline_dhw_economics(np.zeros(4), 4, setpoint, lambda x: float(np.sum(x)),
+                                                 np.zeros(4), np.zeros(4), np.zeros(4))[0][0])
+
+
+# A 30 °C setpoint (the services' minimum) in a 29.5, 30 and 35 °C room: half a
+# kelvin of standby, then none, and none again -- never a gain from the room.
+_tr_bases = [_tr_base_at(r, 30.0) for r in (29.5, 30.0, 35.0)]
+R.check("the always-hot baseline's standby stops at the room: a setpoint at or below it loses nothing",
+        _tr_bases[0] > _tr_bases[1] == _tr_bases[2], f"{_tr_bases}")
+
+
+def _tr_edge_ceiling():
+    """The charge ceiling in a 35 °C room, the pump's heat falling to the standing loss half a kelvin above it."""
+    opt = _tr_optimizer(35.0, buffer_tank_volume=750.0, buffer_max_temp=90.0)
+    p = opt.model.params
+    k = p.buffer_tank_heat_loss_coefficient / (9.0 * p.max_electrical_power)
+    with mock.patch.object(opt.model, "marginal_cop", lambda *a, store_temp, **kw: k * (40.0 - store_temp)):
+        return opt._buffer_charge_ceiling(25.0)
+
+
+R.check("in a 35 °C room the charge ceiling closes where the heat meets the loss, 35.5 °C, not at the floor",
+        abs(_tr_edge_ceiling() - 35.5) < 1e-6, f"{_tr_edge_ceiling()!r}")
+_tr_decay = _tr_dp._tank_decay(_tr_p[None].dhw_store, 0.25)
+R.check("the planner's decay keeps less than all of a lossy store's heat per step",
+        0.0 < _tr_decay[0] < 1.0, f"{_tr_decay}")
+
+
+def _tr_runup(room):
+    """The legionella run-up floor the step before a noon cycle needs, the tank idle and undrawn."""
+    params = _tr_params(room, dhw_enabled=True)
+    planner = _tr_dp.DhwPlanner(_CmTM(params), _tr_opt.OptimizationConfig(horizon_hours=24, time_step_minutes=15))
+    horizon = SimpleNamespace(n_steps=96, dt=0.25, outdoor_temps=np.zeros(96), humidity=None)
+    return planner._dhw_legionella_ceilings(
+        horizon, params=params, draw_rates=np.zeros(96), floor_temps=np.full(96, 40.0), p_dhw_run=2.0,
+        legionella_due=True, legionella_hour=12.0, legionella_step=48).runup_temps[47]
+
+
+_tr_runups = (_tr_runup(None), _tr_runup(20.0), _tr_runup(8.0))
+R.check("the legionella run-up must start hotter in a colder room, and reads the reference room unset",
+        _tr_runups[0] == _tr_runups[1] < _tr_runups[2], f"{_tr_runups}")
+_tr_ctx = _tr_dp._DhwPlanContext(prices=np.zeros(4), import_prices=np.zeros(4), outdoor_temps=np.zeros(4),
+                                 humidity=None, n_steps=4, dt=0.25, store=_tr_p[8.0].dhw_store, p_dhw_max=2.0,
+                                 min_run_power=0.5, max_lead_steps=4)
+R.check("the planners' shared context decays its store toward the store's own room",
+        _tr_ctx.tank_decay == _tr_dp._tank_decay(_tr_p[8.0].dhw_store, 0.25) != _tr_dp._tank_decay(_tr_p[None].dhw_store, 0.25),
+        f"{_tr_ctx.tank_decay}")
+_tr_thermo_m = _tr_tm_model(None, "two zones, no valve")
+_tr_thermo = [_tr_opt._thermostat_demand(_tr_thermo_m, replace(_tr_state(False), buffer_tank_temperature=b), 21.0,
+                                         -5.0, 0.0, 0.0, 0.0, 0.25, 1.0) for b in (20.0, 20.5, 19.0)]
+R.check("the reference thermostat buys a buffer's loss above its room only: half a kelvin up costs 0.5 UA, below it nothing",
+        _tr_thermo[0] == _tr_thermo[2]
+        and abs((_tr_thermo[1] - _tr_thermo[0]) - 0.5 * _tr_thermo_m.params.buffer_tank_heat_loss_coefficient) < 1e-12,
+        f"{_tr_thermo}")
+
+
+def _tr_ready_at(room, dhw_min):
+    planner = _tr_planner(room, dhw_tank_volume=1500.0, dhw_daily_consumption=50.0, dhw_min_temp=dhw_min)
+    windows, _ = planner._effective_dhw_windows()
+    ready = planner._dhw_window_floors(planner.model.params, windows, np.arange(96) * 0.25 % 24.0,
+                                       None, 0.25, 96, None)[6]
+    return ready[ready > 0.0] - dhw_min
+
+
+# The ready floor's standby is taken at the band's mean above the room, like the
+# sweep's: a 12 K colder room with a 24 K lower minimum asks the same rise.
+_tr_readies = (_tr_ready_at(8.0, 16.0), _tr_ready_at(20.0, 40.0))
+R.check("the ready floor's standby depends on the band's mean height above the room alone",
+        len(_tr_readies[0]) > 0 and np.allclose(_tr_readies[0], _tr_readies[1], rtol=0.0, atol=1e-9),
+        f"{_tr_readies}")
+_tr_unread = sorted(set(_tr_readers()) ^ set(_TR_DRIVERS))
+R.check("the census drives exactly the readers the AST enumerates (no reader undriven, no driver stale)",
+        not _tr_unread, f"{_tr_unread}")
+_tr_got = {k: [d(r) for r in _TR_ROOMS] for k, (d, _w) in _TR_DRIVERS.items()}
+_tr_bad = {}
+for _tr_k, (_tr_d, _tr_way) in _TR_DRIVERS.items():
+    _tr_unset, _tr_20, _tr_8 = _tr_got[_tr_k]
+    _tr_moved = {"less": lambda: _tr_8 < _tr_20, "more": lambda: _tr_8 > _tr_20,
+                 "inert": lambda: np.allclose(_tr_8, _tr_20, rtol=1e-12, atol=0.0)}[_tr_way]()
+    if not (_tr_unset == _tr_20 and _tr_moved):
+        _tr_bad[_tr_k] = _tr_got[_tr_k]
+R.check("every reader equals the unset option at 20 °C and moves the physical way in an 8 °C room (or is inert)",
+        not _tr_bad, f"{_tr_bad}")
+
 sys.exit(R.close("FEATURE CHECKS (MODEL SEAM)"))
diff --git a/tests/features_surface.py b/tests/features_surface.py
index 519c73fd33..c2dad4a91a 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -2354,6 +2354,59 @@ R.check(
     and _wc_mid_rows[1]["saving_wood_cost"] == "estimated" and _wc_mid_rows[1]["savings_sek"] is not None,
     repr(_wc_mid_rows),
 )
+# D12 row, wood removed after months were booked with it (review block on
+# 18a499c9f19c): a month's wood is its own record's, never the config in force
+# when it is read. The months: priced, unpriced, fireless and detector-off, and
+# mid-month ones marked by a fuel line, a wood-free pair or unpriced hours.
+# Each reads the same row with wood removed: label, fuel, saving and
+# calibration alike, and so does its receipt event. The floor month's meter
+# reads under its plan, so a meter basis would move its figures. Null: no wood
+# record, no label.
+def _wc_rows_led(led) -> tuple:
+    return tuple(led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), wood_configured=w)[0]
+                 for w in (True, False))
+
+
+_wc_gone_floor = _wc_ledger.MonthlyLedger()
+for _hour in range(24):
+    _wc_gone_floor.observe_spot_and_settle_savings(datetime(2026, 1, 9, _hour, tzinfo=timezone.utc), 1.0,
+                                                   {"baseline_kw": 2.0, "power": 1.0, "wood_heated": True}, 0.8, 1.0)
+def _wc_mid_led(snapshot: dict):
+    """January booked plain for its first 200 quarter-hours, then with ``snapshot``:
+    wood configured mid-month, so no fuel basis, only the later bookings' marks."""
+    led = _wc_ledger.MonthlyLedger()
+    for i in range(400):
+        led.observe_spot_and_settle_savings(datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(minutes=15 * i),
+                                            1.0, {"power": 1.6, "baseline_kw": 2.0, **(snapshot if i >= 200 else {})},
+                                            0.4, 0.25)
+    return led
+
+
+_wc_gone = {
+    "mid_fireless": _wc_rows_led(_wc_mid_led(_wc_wf.wood_settlement(_WC_WOOD_CFG, False, 0.0))),
+    "mid_unpriced": _wc_rows_led(_wc_mid_led(_wc_wf.wood_settlement(_WC_NO_SENSOR, True, 3.0))),
+    "priced": (_wc_priced[0], _wc_month(_wc_wf.wood_settlement(_WC_WOOD_CFG, True, 3.0), wood=False)[0]),
+    "unpriced": (_wc_unpriced[0], _wc_month(_wc_wf.wood_settlement(_WC_NO_SENSOR, True, 3.0), wood=False)[0]),
+    "fireless": (_wc_on_cold[0], _wc_month(_wc_wf.wood_settlement(_WC_WOOD_CFG, False, 0.0), wood=False)[0]),
+    "detector_off": (_wc_off[0], _wc_month(_wc_wf.wood_settlement(_WC_NO_DETECT, False, 0.0), wood=False)[0]),
+    "mid_month": _wc_rows_led(_wc_mid[0]),
+    "floor": _wc_rows_led(_wc_gone_floor),
+}
+R.check(
+    "a month booked with wood reads the same row once wood is removed: its label, fuel, saving and calibration "
+    "are its own record's; a month with no wood record carries no label without wood",
+    all(kept == gone and "saving_wood_cost" in gone for kept, gone in _wc_gone.values())
+    and _wc_gone["priced"][1]["saving_wood_cost"] == "estimated" and "wood" in _wc_gone["priced"][1]["fuel_sek"]
+    and _wc_gone["unpriced"][1]["saving_wood_cost"] == "not_counted"
+    and all(_wc_gone[name][1]["savings_sek"] is None for name in ("mid_fireless", "mid_unpriced", "mid_month"))
+    and _wc_gone["unpriced"][1]["savings_sek"] is None
+    and _wc_gone["floor"][1]["calibration_basis"] == "wood_floor"
+    and _wc_gone["floor"][1]["meter_calibration"] == 1.0
+    and tuple(_wc_receipt([_wc_gone[name][1]], {}).get("saving_wood_cost") for name in ("priced", "unpriced"))
+    == ("estimated", "not_counted")
+    and "saving_wood_cost" not in _wc_old_plain[0],
+    repr(_wc_gone),
+)
 # The open month is an estimate: its fuel scales by coverage_factor, as its two
 # columns do, so the saving subtracts the scaled fuel. Read mid-month the factor
 # is not 1, which every closed-month check above leaves unread.
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index 9161f04bb1..12598657ae 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -67,6 +67,7 @@
 # v10.2.1: COP performance map; combi-tank hot water counted by use. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
+config_flow # R11-D12-tank-ambient: the heat-storage page gains a collapsed plant_room section holding tank_room_temperature (a NumberSelector, -10..35 °C, default 20.0), so the seed and the seeded and plain renders each gain the section; every moved leaf is "present on one side only", ADDED at this head. Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow). No solve fixture stores the option, so every other fixture is byte-identical to the merge base (env_drift.py --all), which is the null.
 coord_all_features # R11-OWNER-WOOD-COST-SAVING (owner ruling 2026-12-02): the fixture configures wood with no firewood price, so wood_fuel.saving_wood_cost reads "not_counted": the monthly_savings sensor gains saving_wood_cost "not_counted" and the payload gains wood_fuel_sek_per_kwh null. Both leaves are new, ADDED at this head, float-free, and inserted by hand into the committed file (a --record here rewrites solver value leaves this host computes differently, so none is re-recorded); no existing value moves and savings_months stays empty. No other fixture configures wood on the coordinator, so every other fixture is byte-identical to the merge base.
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
diff --git a/tests/golden/config_flow.json b/tests/golden/config_flow.json
index 39a1db0195..7d9cd5ff49 100644
--- a/tests/golden/config_flow.json
+++ b/tests/golden/config_flow.json
@@ -1308,6 +1308,28 @@
     "required": "str",
     "selector": "section"
    },
+   "plant_room": {
+    "config": {
+     "collapsed": "True"
+    },
+    "default": null,
+    "fields": {
+     "tank_room_temperature": {
+      "config": {
+       "max": "35",
+       "min": "-10",
+       "mode": "'box'",
+       "step": "'any'",
+       "unit_of_measurement": "'\u00b0C'"
+      },
+      "default": "20.0",
+      "required": "Optional",
+      "selector": "NumberSelector"
+     }
+    },
+    "required": "str",
+    "selector": "section"
+   },
    "valve": {
     "config": {
      "collapsed": "False"
@@ -4277,6 +4299,28 @@
    "required": "str",
    "selector": "section"
   },
+  "plant_room": {
+   "config": {
+    "collapsed": "True"
+   },
+   "default": null,
+   "fields": {
+    "tank_room_temperature": {
+     "config": {
+      "max": "35",
+      "min": "-10",
+      "mode": "'box'",
+      "step": "'any'",
+      "unit_of_measurement": "'\u00b0C'"
+     },
+     "default": "20.0",
+     "required": "Optional",
+     "selector": "NumberSelector"
+    }
+   },
+   "required": "str",
+   "selector": "section"
+  },
   "valve": {
    "config": {
     "collapsed": "False"
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index bf49a0a927..f6719088d3 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -1197,13 +1197,13 @@ def _plant_pins() -> dict[str, bool]:
         ecl(0.0, 10.0, 24.0) == (10.0, 10.0) and ecl(0.0, 10.0, 1.5) == (10.0, 10.0))
     out["the ECL110 effective displace is held inside the range (D3-wave-36117bb3a189672b)"] = (
         ecl(-25.0, -29.0, 0.0) == (-20.0, -20.0) and ecl(25.0, 29.0, 0.0) == (20.0, 20.0))
-    # DHW hours of storage.
+    # DHW hours of storage, the tank standing in a room at ``amb``.
+    def coast(hot, cold, amb):
+        return TM(dataclasses.replace(ref.params, tank_room_temp=amb)).dhw_coast_hours(hot, cold)
     out["a tank at exactly ambient coasts 0 h (D3-wave-402ffd06ddbd856a)"] = (
-        ref.dhw_coast_hours(20.0, 10.0, 20.0) == 0.0
-        and ref.dhw_coast_hours(30.0, 10.0, 30.0) == 0.0)
+        coast(20.0, 10.0, 20.0) == 0.0 and coast(30.0, 10.0, 30.0) == 0.0)
     out["a tank below ambient coasts 0 h (D3-wave-d90533f4d17cfa14)"] = (
-        ref.dhw_coast_hours(10.0, 5.0, 20.0) == 0.0
-        and ref.dhw_coast_hours(15.0, 10.0, 20.0) == 0.0)
+        coast(10.0, 5.0, 20.0) == 0.0 and coast(15.0, 10.0, 20.0) == 0.0)
     slow = TM(ThermalParameters(dhw_cooling_rate=0.0))
     out["dhw_coast_hours is capped at 168 h for a near-lossless tank (D3-wave-011b9e2e975b5e98)"] = (
         slow.dhw_coast_hours(60.0, 40.0) == 168.0
@@ -4116,9 +4116,8 @@ def _svc_caps(initial):
 def _svc_ceiling(cop):
     """_buffer_charge_ceiling with no house draw (25 C outside), no standby loss (the tank's
     room hotter than the tank) and the pump's COP answered by ``cop(store_temp)``."""
-    import heatpump_optimizer.optimizer as om
     o = _svc_opt()
-    with mock.patch.object(om, "TANK_ROOM_AMBIENT_TEMP", 100.0), mock.patch.object(
+    with mock.patch.object(o.model.params, "tank_room_temp", 100.0), mock.patch.object(
             o.model, "marginal_cop", lambda *a, store_temp, **k: cop(store_temp)):
         return o._buffer_charge_ceiling(25.0)
 
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_valve_target.GUARD_OFF.d042de76.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_valve_target.GUARD_OFF.8522272e.json
similarity index 65%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_valve_target.GUARD_OFF.d042de76.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_valve_target.GUARD_OFF.8522272e.json
index 1a4a4776d1..8a2a03f454 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_valve_target.GUARD_OFF.d042de76.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._command_valve_target.GUARD_OFF.8522272e.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._command_valve_target GUARD_OFF d042de76",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._command_valve_target GUARD_OFF 8522272e",
   "killed_by": "tests/features.py",
-  "old": "        if params.mixing_valve_mode != mixing_valve.MODE_SMART_WRITE or self._mode == MODE_OFF or _plan_let_go(self):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+  "old": "        if params.mixing_valve_mode != mixing_valve.MODE_SMART_WRITE or self._mode == MODE_OFF or _space_let_go(self):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=10."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.27b38651.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.27b38651.json
new file mode 100644
index 0000000000..17aa51e21e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.27b38651.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_setpoint_sweep CLAMP_DROP 27b38651",
+  "killed_by": "tests/features.py",
+  "old": "                * max(0.5 * (t + params.dhw_min_temp) - params.dhw_store.ambient_c, 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`* (0.5 * (t + params.dhw_min_temp) - params.dhw_store.ambient_c)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.76290152.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.76290152.json
deleted file mode 100644
index 2481ec6dc7..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._dhw_setpoint_sweep.CLAMP_DROP.76290152.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._dhw_setpoint_sweep CLAMP_DROP 76290152",
-  "killed_by": "tests/features.py",
-  "old": "                * max(0.5 * (t + params.dhw_min_temp) - TANK_ROOM_AMBIENT_TEMP, 0.0)",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 404a5fb0fb6041a9d430cbff08be9aae6fab4a21: CLAMP_DROP (`* (0.5 * (t + params.dhw_min_temp) - TANK_ROOM_AMBIENT_TEMP)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.5a4585ae.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.0c472c98.json
similarity index 85%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.5a4585ae.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.0c472c98.json
index 1c02fbe55a..8f299a434a 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.5a4585ae.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator.async_publish_current_action.GUARD_OFF.0c472c98.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_current_action GUARD_OFF 5a4585ae",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator.async_publish_current_action GUARD_OFF 0c472c98",
   "killed_by": "tests/features.py",
-  "old": "        if not (action := self._current_action) or self._mode == MODE_OFF or _plan_let_go(self):",
+  "old": "        if not (action := self._current_action) or self._mode == MODE_OFF or _space_let_go(self):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_space_let_go.RETURN_DEL.1a4d7737.json b/tests/mutation_ledger/killed_by/coordinator.py/_space_let_go.RETURN_DEL.1a4d7737.json
new file mode 100644
index 0000000000..3b93f8ddc2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_space_let_go.RETURN_DEL.1a4d7737.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_space_let_go RETURN_DEL 1a4d7737",
+  "killed_by": "tests/features.py",
+  "old": "    return _plan_let_go(coord) or pump_arbiter.cooling_mode(coord.arbiter_inputs(), coord._pump_signals) is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=10."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/_space_pump_to_drive.GUARD_OFF.ae7c0c4a.json b/tests/mutation_ledger/killed_by/coordinator.py/_space_pump_to_drive.GUARD_OFF.e887f73a.json
similarity index 74%
rename from tests/mutation_ledger/killed_by/coordinator.py/_space_pump_to_drive.GUARD_OFF.ae7c0c4a.json
rename to tests/mutation_ledger/killed_by/coordinator.py/_space_pump_to_drive.GUARD_OFF.e887f73a.json
index eebebeac60..cbfbd8e5c6 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/_space_pump_to_drive.GUARD_OFF.ae7c0c4a.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/_space_pump_to_drive.GUARD_OFF.e887f73a.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_space_pump_to_drive GUARD_OFF ae7c0c4a",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:_space_pump_to_drive GUARD_OFF e887f73a",
   "killed_by": "tests/features.py",
-  "old": "    if _plan_let_go(coord):",
+  "old": "    if _space_let_go(coord):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._standby_rate.CLAMP_DROP.145fdc23.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._standby_rate.CLAMP_DROP.d15b8675.json
similarity index 64%
rename from tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._standby_rate.CLAMP_DROP.145fdc23.json
rename to tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._standby_rate.CLAMP_DROP.d15b8675.json
index 4baa897368..f7d612696e 100644
--- a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._standby_rate.CLAMP_DROP.145fdc23.json
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner._standby_rate.CLAMP_DROP.d15b8675.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner._standby_rate CLAMP_DROP 145fdc23",
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner._standby_rate CLAMP_DROP d15b8675",
   "killed_by": "tests/features.py",
-  "old": "            * max(0.0, previous_temp - TANK_ROOM_AMBIENT_TEMP)",
+  "old": "            * max(0.0, previous_temp - self._params().tank_room_temp)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`* (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._baseline_dhw_economics.CLAMP_DROP.64e5312b.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._baseline_dhw_economics.CLAMP_DROP.64e5312b.json
new file mode 100644
index 0000000000..15afd7cf1f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._baseline_dhw_economics.CLAMP_DROP.64e5312b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._baseline_dhw_economics CLAMP_DROP 64e5312b",
+  "killed_by": "tests/features.py",
+  "old": "        standby_loss = store.ua_kw_per_c * max(dhw_setpoint - store.ambient_c, 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`standby_loss = store.ua_kw_per_c * (dhw_setpoint - store.ambient_c)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_window_floors.CLAMP_DROP.84bf5434.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_window_floors.CLAMP_DROP.84bf5434.json
deleted file mode 100644
index fd656ff2f8..0000000000
--- a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_window_floors.CLAMP_DROP.84bf5434.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_window_floors CLAMP_DROP 84bf5434",
-  "killed_by": "tests/features.py",
-  "old": "                * max(0.5 * (dhw_setpoint + dhw_min_temp) - TANK_ROOM_AMBIENT_TEMP, 0.0)",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 404a5fb0fb6041a9d430cbff08be9aae6fab4a21: CLAMP_DROP (`* (0.5 * (dhw_setpoint + dhw_min_temp) - TANK_ROOM_AMBIENT_TEMP)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_window_floors.CLAMP_DROP.db3f245e.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_window_floors.CLAMP_DROP.db3f245e.json
new file mode 100644
index 0000000000..0883980c94
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._dhw_window_floors.CLAMP_DROP.db3f245e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_window_floors CLAMP_DROP db3f245e",
+  "killed_by": "tests/features.py",
+  "old": "                * max(0.5 * (dhw_setpoint + dhw_min_temp) - store.ambient_c, 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`* (0.5 * (dhw_setpoint + dhw_min_temp) - store.ambient_c)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/_DhwPlanContext.tank_decay.RETURN_DEL.22d7e1e8.json b/tests/mutation_ledger/killed_by/dhw_planner.py/_DhwPlanContext.tank_decay.RETURN_DEL.f3909a61.json
similarity index 65%
rename from tests/mutation_ledger/killed_by/dhw_planner.py/_DhwPlanContext.tank_decay.RETURN_DEL.22d7e1e8.json
rename to tests/mutation_ledger/killed_by/dhw_planner.py/_DhwPlanContext.tank_decay.RETURN_DEL.f3909a61.json
index b08441fc87..3c75cce410 100644
--- a/tests/mutation_ledger/killed_by/dhw_planner.py/_DhwPlanContext.tank_decay.RETURN_DEL.22d7e1e8.json
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/_DhwPlanContext.tank_decay.RETURN_DEL.f3909a61.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:_DhwPlanContext.tank_decay RETURN_DEL 22d7e1e8",
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:_DhwPlanContext.tank_decay RETURN_DEL f3909a61",
   "killed_by": "tests/manual_plan.py",
-  "old": "        return _tank_decay(self.store.ua_kw_per_c, self.dt, self.c_dhw)",
+  "old": "        return _tank_decay(self.store, self.dt)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/_tank_decay.CLAMP_DROP.0fb21cc6.json b/tests/mutation_ledger/killed_by/dhw_planner.py/_tank_decay.CLAMP_DROP.0fb21cc6.json
new file mode 100644
index 0000000000..52f25ae74d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/_tank_decay.CLAMP_DROP.0fb21cc6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:_tank_decay CLAMP_DROP 0fb21cc6",
+  "killed_by": "tests/features.py",
+  "old": "    return float(np.clip(1.0 - ua * dt / c_dhw, 0.0, 1.0)), ua * room * dt / c_dhw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return float((1.0 - ua * dt / c_dhw)), ua * room * dt / c_dhw`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/_tank_decay.CLAMP_DROP.15da5df3.json b/tests/mutation_ledger/killed_by/dhw_planner.py/_tank_decay.CLAMP_DROP.15da5df3.json
deleted file mode 100644
index 8eb3765804..0000000000
--- a/tests/mutation_ledger/killed_by/dhw_planner.py/_tank_decay.CLAMP_DROP.15da5df3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:_tank_decay CLAMP_DROP 15da5df3",
-  "killed_by": "tests/features.py",
-  "old": "    return float(np.clip(1.0 - ua * dt / c_dhw, 0.0, 1.0)), ua * TANK_ROOM_AMBIENT_TEMP * dt / c_dhw",
-  "reason": "Recorded by hand for R9-EG-A2 (#1874) on an export of the branch, 2026-10-03, because `mutation_table.py --pin-killed` refuses on this machine (tests/features.py's baseline is red for the environment: R9-F2.1 P3, BLAS): a kill is a red run naming a FAIL line or traceback the unmutated baseline does not. CLAMP_DROP (`return float((1.0 - ua * dt / c_dhw)), ua * TANK_ROOM_AMBIENT_TEMP * dt / c_dhw`) took tests/features.py from rc=1 failed=2 to rc=1 failed=3, newly failing [\"EG-A2 an absurdly leaky tank's decay is clamped at 0, never a negative (unstable) factor\"]."
-}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/_tank_decay.RETURN_DEL.0fb21cc6.json b/tests/mutation_ledger/killed_by/dhw_planner.py/_tank_decay.RETURN_DEL.0fb21cc6.json
new file mode 100644
index 0000000000..576181fe74
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/_tank_decay.RETURN_DEL.0fb21cc6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:_tank_decay RETURN_DEL 0fb21cc6",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    return float(np.clip(1.0 - ua * dt / c_dhw, 0.0, 1.0)), ua * room * dt / c_dhw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/_tank_decay.RETURN_DEL.15da5df3.json b/tests/mutation_ledger/killed_by/dhw_planner.py/_tank_decay.RETURN_DEL.15da5df3.json
deleted file mode 100644
index 0c228280fc..0000000000
--- a/tests/mutation_ledger/killed_by/dhw_planner.py/_tank_decay.RETURN_DEL.15da5df3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:_tank_decay RETURN_DEL 15da5df3",
-  "killed_by": "tests/features.py",
-  "old": "    return float(np.clip(1.0 - ua * dt / c_dhw, 0.0, 1.0)), ua * TANK_ROOM_AMBIENT_TEMP * dt / c_dhw",
-  "reason": "Recorded by hand for R9-EG-A2 (#1874) on an export of the branch, 2026-10-03, because `mutation_table.py --pin-killed` refuses on this machine (tests/features.py's baseline is red for the environment: R9-F2.1 P3, BLAS): a kill is a red run naming a FAIL line or traceback the unmutated baseline does not. RETURN_DEL (`pass`) took tests/features.py from rc=1 failed=2 to rc=1 failed=0, newly failing [\"AttributeError: 'NoneType' object has no attribute 'dhw_temp_trajectory'\"]."
-}
diff --git a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.6b93afbe.json b/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.6b93afbe.json
deleted file mode 100644
index 45f6066b1e..0000000000
--- a/tests/mutation_ledger/killed_by/fabric_learning.py/@module.CONST.6b93afbe.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/fabric_learning.py:<module> CONST 6b93afbe",
-  "killed_by": "tests/debug_collect.py",
-  "old": "BUFFER_AMBIENT_TEMP = 20.0",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`BUFFER_AMBIENT_TEMP = 40.0`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
-}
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
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.BOOLOP.7f3de534.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.BOOLOP.7f3de534.json
deleted file mode 100644
index 146f10edce..0000000000
--- a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.BOOLOP.7f3de534.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger._fuel_columns BOOLOP 7f3de534",
-  "killed_by": "tests/features_surface.py",
-  "old": "            wood_configured and FUEL_BASIS_META not in meta)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`wood_configured or FUEL_BASIS_META not in meta)`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.GUARD_OFF.ebad9247.json b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.GUARD_OFF.14271954.json
similarity index 75%
rename from tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.GUARD_OFF.ebad9247.json
rename to tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.GUARD_OFF.14271954.json
index 9584a92d8c..2c4b00f97c 100644
--- a/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.GUARD_OFF.ebad9247.json
+++ b/tests/mutation_ledger/killed_by/ledger.py/MonthlyLedger._fuel_columns.GUARD_OFF.14271954.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger._fuel_columns GUARD_OFF ebad9247",
+  "anchor": "custom_components/heatpump_optimizer/ledger.py:MonthlyLedger._fuel_columns GUARD_OFF 14271954",
   "killed_by": "tests/features_surface.py",
-  "old": "        if wood_configured:",
+  "old": "        if wood:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/off_restore.py/async_cycle.GUARD_OFF.338c972b.json b/tests/mutation_ledger/killed_by/off_restore.py/async_cycle.GUARD_OFF.338c972b.json
deleted file mode 100644
index 774ac16da3..0000000000
--- a/tests/mutation_ledger/killed_by/off_restore.py/async_cycle.GUARD_OFF.338c972b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/off_restore.py:async_cycle GUARD_OFF 338c972b",
-  "killed_by": "tests/features.py",
-  "old": "    if not (off or stale) or not (await _armed_record(hass, entry)).armed:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=31."
-}
diff --git a/tests/mutation_ledger/killed_by/off_restore.py/async_cycle.RETURN_DEL.7aad1e96.json b/tests/mutation_ledger/killed_by/off_restore.py/async_cycle.RETURN_DEL.4b0d05ed.json
similarity index 70%
rename from tests/mutation_ledger/killed_by/off_restore.py/async_cycle.RETURN_DEL.7aad1e96.json
rename to tests/mutation_ledger/killed_by/off_restore.py/async_cycle.RETURN_DEL.4b0d05ed.json
index 402366ebff..684405a151 100644
--- a/tests/mutation_ledger/killed_by/off_restore.py/async_cycle.RETURN_DEL.7aad1e96.json
+++ b/tests/mutation_ledger/killed_by/off_restore.py/async_cycle.RETURN_DEL.4b0d05ed.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/off_restore.py:async_cycle RETURN_DEL 7aad1e96",
+  "anchor": "custom_components/heatpump_optimizer/off_restore.py:async_cycle RETURN_DEL 4b0d05ed",
   "killed_by": "tests/features.py",
-  "old": "    return await async_restore(hass, entry, config, \"mode_off\" if off else \"plan_stale\", stale_only=not off)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=10."
+  "old": "    return await async_restore(hass, entry, config, \"mode_off\" if off else \"plan_stale\" if stale else \"cooling\", only=only)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=13."
 }
diff --git a/tests/mutation_ledger/killed_by/off_restore.py/async_restore.BOOLOP.157987de.json b/tests/mutation_ledger/killed_by/off_restore.py/async_restore.BOOLOP.157987de.json
deleted file mode 100644
index 9dd93bf7a7..0000000000
--- a/tests/mutation_ledger/killed_by/off_restore.py/async_restore.BOOLOP.157987de.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/off_restore.py:async_restore BOOLOP 157987de",
-  "killed_by": "tests/features.py",
-  "old": "        if key in held.busy or key not in held.armed or (stale_only and not _STALE.get(key)):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if key in held.busy or key not in held.armed or (stale_only or not _STALE.get(key)):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=76."
-}
diff --git a/tests/mutation_ledger/killed_by/off_restore.py/async_restore.BOOLOP.b90c3908.json b/tests/mutation_ledger/killed_by/off_restore.py/async_restore.BOOLOP.b90c3908.json
new file mode 100644
index 0000000000..595e1e9308
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/off_restore.py/async_restore.BOOLOP.b90c3908.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/off_restore.py:async_restore BOOLOP b90c3908",
+  "killed_by": "tests/features.py",
+  "old": "        if key in held.busy or key not in held.armed or (only is not None and not only.get(key)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if key in held.busy or key not in held.armed or (only is not None or not only.get(key)):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/off_restore.py/async_restore.GUARD_OFF.157987de.json b/tests/mutation_ledger/killed_by/off_restore.py/async_restore.GUARD_OFF.b90c3908.json
similarity index 79%
rename from tests/mutation_ledger/killed_by/off_restore.py/async_restore.GUARD_OFF.157987de.json
rename to tests/mutation_ledger/killed_by/off_restore.py/async_restore.GUARD_OFF.b90c3908.json
index 730f01f216..64a1b4736d 100644
--- a/tests/mutation_ledger/killed_by/off_restore.py/async_restore.GUARD_OFF.157987de.json
+++ b/tests/mutation_ledger/killed_by/off_restore.py/async_restore.GUARD_OFF.b90c3908.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/off_restore.py:async_restore GUARD_OFF 157987de",
+  "anchor": "custom_components/heatpump_optimizer/off_restore.py:async_restore GUARD_OFF b90c3908",
   "killed_by": "tests/features.py",
-  "old": "        if key in held.busy or key not in held.armed or (stale_only and not _STALE.get(key)):",
+  "old": "        if key in held.busy or key not in held.armed or (only is not None and not only.get(key)):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
 }
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.0531d42a.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.0531d42a.json
deleted file mode 100644
index 4c267f1261..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.0531d42a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net RETURN_DEL 0531d42a",
-  "killed_by": "tests/features.py",
-  "old": "            return heat - q_house - ua_tank * max(0.0, temp - TANK_ROOM_AMBIENT_TEMP)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json
new file mode 100644
index 0000000000..2a79c7c170
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net RETURN_DEL c52b53d0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.tank_room_temp)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/supply_hold.py/cycle_pass.BOOLOP.bd00de88.json b/tests/mutation_ledger/killed_by/supply_hold.py/cycle_pass.BOOLOP.bd00de88.json
new file mode 100644
index 0000000000..a0d336e859
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/supply_hold.py/cycle_pass.BOOLOP.bd00de88.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/supply_hold.py:cycle_pass BOOLOP bd00de88",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    if note_cooling(held, inp, signals) is not None and not fault_hold.held(entry):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if note_cooling(held, inp, signals) is not None or not fault_hold.held(entry):`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/supply_hold.py/cycle_pass.GUARD_OFF.bd00de88.json b/tests/mutation_ledger/killed_by/supply_hold.py/cycle_pass.GUARD_OFF.bd00de88.json
new file mode 100644
index 0000000000..6f2a7e3591
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/supply_hold.py/cycle_pass.GUARD_OFF.bd00de88.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/supply_hold.py:cycle_pass GUARD_OFF bd00de88",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    if note_cooling(held, inp, signals) is not None and not fault_hold.held(entry):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/survivor_triage/off_restore.py/async_cycle.GUARD_OFF.4e85e78b.json b/tests/mutation_ledger/survivor_triage/off_restore.py/async_cycle.GUARD_OFF.4e85e78b.json
new file mode 100644
index 0000000000..97eac96926
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/off_restore.py/async_cycle.GUARD_OFF.4e85e78b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/off_restore.py:async_cycle GUARD_OFF 4e85e78b",
+  "old": "    if not (off or stale or cooling) or not (await _armed_record(hass, entry)).armed:",
+  "reason": "Equivalent (GUARD_OFF, the guard -> `if False:`), measured at the R11-D12-cooling-writers head with tools/audit/seat/mutant_run.py --probe over tests/features_actuation.py: survived. The guard is the no-op fast path the docstring names (`Nothing armed is a dictionary test`). With it gone and none of off, stale or cooling set, the call reaches async_restore with `only` mapping every registered key to False (the map is built over _STALE, every key async_restore orders, and a key absent from it reads None), so no key is restored, `restores` and `last_restore` keep their values and nothing is saved; with off, stale or cooling set the guard passes in both arms. The one difference is that the per-entry record is loaded on a cycle that restores nothing, a cost and not an output. Its predecessor (anchor 338c972b, text `if not (off or stale) or ...`) was killable because a stale-only restore ran with neither flag set; the `only` map this diff introduces removed that path.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.0531d42a.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.0531d42a.json
deleted file mode 100644
index 8456afa0cf..0000000000
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.0531d42a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net CLAMP_DROP 0531d42a",
-  "old": "            return heat - q_house - ua_tank * max(0.0, temp - TANK_ROOM_AMBIENT_TEMP)",
-  "reason": "Equivalent by construction, and measured. `net` is only ever evaluated at `hi`, `lo` and bisection midpoints between them, and `lo = max(20.0, cop_flow_reference_temp)` with TANK_ROOM_AMBIENT_TEMP = 20.0, so `temp - TANK_ROOM_AMBIENT_TEMP >= 0` at every call and `max(0.0, x)` is `x`. Measured on the F1.10 round-2 head (#1808, review of e964fb78): a differential driver (buffer_probe.py, kept with the PR's evidence) calls _buffer_charge_ceiling over 20736 inputs -- flow_curve_cop on/off, buffer_max_temp 25-75, cop_flow_reference_temp 0-50 (below and above the 20 \u00b0C ambient), one and two zones, three standby-loss scales incl. 0, max power 0.5-9 kW, outdoor -30 to 15 \u00b0C, humidity None/90 -- and spies the tank temperature every `net` call hands marginal_cop: 24468 evaluations, minimum 20.0 \u00b0C. Head vs the CLAMP_DROP mutant: 0 of 20736 ceilings differ. Re-anchored at R10-COP-PARTLOAD: the line now returns `heat` for what was `p_max * cop`, and the measurement above was taken with the part-load derate at its default 0, where `heat` is exactly `p_max * cop`, so that run still describes this tree on a default install. For a configured derate the equivalence is analytic rather than measured: the term only scales `heat` down, which lowers `net` at every `temp` and cannot make the clamp's argument `temp - TANK_ROOM_AMBIENT_TEMP` negative, so `max(0.0, x)` stays `x` on every input the bisection can reach.",
-  "verdict": "equivalent"
-}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json
new file mode 100644
index 0000000000..2e41077496
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net CLAMP_DROP c52b53d0",
+  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.tank_room_temp)",
+  "reason": "Equivalent on every input production can reach, re-anchored at R11-D12-tank-ambient, which replaced the fixed 20 \u00b0C room with ThermalParameters.tank_room_temp. `net` is only evaluated at `hi`, `lo` and bisection midpoints between them, and `lo = max(20.0, cop_flow_reference_temp)`; cop_flow_reference_temp is a dataclass default of 35.0 that no option, service or loader sets (`git grep -n cop_flow_reference_temp custom_components` names only its declaration and two readers), and the options flow bounds tank_room_temperature to -10..35 \u00b0C (a NumberSelector, max 35). So `temp >= 35 >= tank_room_temp` at every call and `max(0.0, x)` is `x`. The clamp binds only on a tank below its room, which needs cop_flow_reference_temp below the room, a value no install can set. The F1.10 measurement this record carried before (#1808: 20736 inputs, 0 ceilings differing) was taken against the fixed 20 \u00b0C room and is superseded by the bound above.",
+  "verdict": "equivalent"
+}
diff --git a/tests/seam_map.json b/tests/seam_map.json
index 449be16c21..28771a0be9 100644
--- a/tests/seam_map.json
+++ b/tests/seam_map.json
@@ -251,6 +251,7 @@
   "coordinator._republish_handover_ages": "core",
   "coordinator._settle_interval_diag": "core",
   "coordinator._plan_let_go": "core",
+  "coordinator._space_let_go": "core",
   "coordinator._space_pump_to_drive": "core",
   "coordinator._store_diagnosis": "core",
   "coordinator._tail_freeze": "learning",
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index abb27bbf5e..74e6438b3f 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 17040,
+ "class_excess_loc": 17038,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -16,9 +16,9 @@
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21709,
+ "module_excess_loc": 21708,
  "name_kept_members": 38,
- "recorded_at": "3a02542a1216f3bc8165fd8ad08515d420938d0a",
+ "recorded_at": "004f30d3f57ac9e9c82076b3eeba6d30821c2e62",
  "seam_cut_total": 414,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
