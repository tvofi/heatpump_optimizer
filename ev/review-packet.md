# Review packet #4201
head: 740d740f2e384ce33f8842d49032585b9dda1578
base: 1d75d73a3111e09ce6f26472792a65855aeb3028

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=148697020539 success
arch-score / arch-score id=148695864591 success
budget-raise-gate / budget-raise-gate id=148695864641 success
cancel-superseded id=148695170494 success
codeql / Analyze (actions) id=148695864699 success
codeql / Analyze (javascript-typescript) id=148695864635 success
codeql / Analyze (python) id=148695864545 success
governance / env-matrix id=148695864853 success
governance / instrument-self-tests id=148695864973 in_progress
governance / policy-docs id=148695865006 in_progress
governance / record id=148695867787 skipped
governance / wave-script id=148695865013 success
hassfest / hassfest id=148695864737 success
kernel-points id=148695868059 skipped
prelude id=148695170960 success
tests / arch-instrument id=148700623917 queued
tests / briefs id=148695864796 success
tests / browser id=148700623844 in_progress
tests / closure-scope id=148695865355 success
tests / closures id=148700623794 queued
tests / coverage id=148700623872 in_progress
tests / fast (3.14, 1/4) id=148700623926 queued
tests / fast (3.14, 2/4) id=148700623828 queued
tests / fast (3.14, 3/4) id=148700624042 queued
tests / fast (3.14, 4/4) id=148700623923 queued
tests / mutation id=148695864979 in_progress
tests / nightly-ha id=148700626510 skipped
tests / nightly-status id=148695864950 failure
tests / replay id=148700623927 queued
tests / typing id=148700623945 queued
validate / validate-hacs id=148695864740 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4201's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 148695864973: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE body item 898423b4: R11-DOCS-SCREENSHOTS-CARD: R11-DOCS-SCREENSHOTS-CARD resolved on origin/handoff/audit-r11-roster
NOTE body item 481c7570: R11-OWNER-LANGUAGES
NOTE body item 2c593fbb: R11-OUTSIDE-HYBRID-SOURCE-P2: R11-OUTSIDE-HYBRID-SOURCE-P2 resolved on origin/handoff/audit-r11-roster
NOTE body item 937f6dd0: dismissed:unmeasured observation, outside this group's seam
NOTE body item c3415892: dismissed:the identity is the dispatcher's to settle; no code effect
NOTE body item 4aa1d94a: dismissed:repaired in this diff
NOTE body item 216b914b: dismissed:repaired in this diff
NOTE body item e62f6af7: dismissed:one-off, the full script is the resolvable killing check
CARRY-AUDIT: 8 finding item(s): 8 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_plan.py
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  ok         tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         tests/card_drift.mjs
             `tests/card_drift.mjs` is in the tree at this head
  ok         tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/validate.py
             `tests/validate.py` is in the tree at this head
  ok         tests/edge.py
             `tests/edge.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head

FIGURES: 16 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.at.BOOLOP.36d3769d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.at.BOOLOP.36d3769d.json
new file mode 100644
index 0000000000..3d2ce059fe
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.at.BOOLOP.36d3769d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views.at BOOLOP 36d3769d",
+  "killed_by": "tests/features.py",
+  "old": "            return values[index] if values and index < len(values) else fill",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return values[index] if values or index < len(values) else fill`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.at.CMP_BOUND.36d3769d.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.at.CMP_BOUND.36d3769d.json
new file mode 100644
index 0000000000..42ed72c9ef
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.at.CMP_BOUND.36d3769d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views.at CMP_BOUND 36d3769d",
+  "killed_by": "tests/features.py",
+  "old": "            return values[index] if values and index < len(values) else fill",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return values[index] if values and index <= len(values) else fill`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.price_known_at.CMP_BOUND.c3e4b79c.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.price_known_at.CMP_BOUND.c3e4b79c.json
deleted file mode 100644
index 68162672da..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.price_known_at.CMP_BOUND.c3e4b79c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views.price_known_at CMP_BOUND c3e4b79c",
-  "killed_by": "tests/features.py",
-  "old": "            return bool(known[index]) if index < len(known) else True",
-  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`return bool(known[index]) if index <= len(known) else True`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.reason_at.BOOLOP.51d5f34e.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.reason_at.BOOLOP.51d5f34e.json
deleted file mode 100644
index f41d1d9399..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.reason_at.BOOLOP.51d5f34e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views.reason_at BOOLOP 51d5f34e",
-  "killed_by": "tests/features.py",
-  "old": "            return codes[index] if codes and index < len(codes) else None",
-  "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`return codes[index] if codes or index < len(codes) else None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.reason_at.CMP_BOUND.51d5f34e.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.reason_at.CMP_BOUND.51d5f34e.json
deleted file mode 100644
index e1c39d27cb..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.reason_at.CMP_BOUND.51d5f34e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views.reason_at CMP_BOUND 51d5f34e",
-  "killed_by": "tests/features.py",
-  "old": "            return codes[index] if codes and index < len(codes) else None",
-  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`return codes[index] if codes and index <= len(codes) else None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.surplus_at.CMP_BOUND.08741441.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.surplus_at.CMP_BOUND.08741441.json
deleted file mode 100644
index 7d0cd1f913..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._build_plan_views.surplus_at.CMP_BOUND.08741441.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._build_plan_views.surplus_at CMP_BOUND 08741441",
-  "killed_by": "tests/features.py",
-  "old": "            return surplus[index] if index < len(surplus) else None",
-  "reason": "Recorded by `mutation_table.py --drain` against e30b24bbc45afd1174f64f7051d05021e31b6a89: CMP_BOUND (`return surplus[index] if index <= len(surplus) else None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/@module.CONST.36a67d48.json b/tests/mutation_ledger/killed_by/heat_price.py/@module.CONST.36a67d48.json
new file mode 100644
index 0000000000..2a55bcb2aa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/@module.CONST.36a67d48.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:<module> CONST 36a67d48",
+  "killed_by": "tests/features_plan.py",
+  "old": "HEAT_PRICE_DECIMALS = 3",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`HEAT_PRICE_DECIMALS = 6`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.CMP_BOUND.49115b76.json b/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.CMP_BOUND.49115b76.json
new file mode 100644
index 0000000000..f2e047154a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.CMP_BOUND.49115b76.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:dhw_cops CMP_BOUND 49115b76",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if combi_dhw_fraction is not None or dhw_temps is None or len(dhw_temps) < n:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if combi_dhw_fraction is not None or dhw_temps is None or len(dhw_temps) <= n:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.GUARD_OFF.49115b76.json b/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.GUARD_OFF.49115b76.json
new file mode 100644
index 0000000000..d0aeb6dfb9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.GUARD_OFF.49115b76.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:dhw_cops GUARD_OFF 49115b76",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if combi_dhw_fraction is not None or dhw_temps is None or len(dhw_temps) < n:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.RETURN_DEL.d7d8451d.json b/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.RETURN_DEL.d7d8451d.json
new file mode 100644
index 0000000000..9ee8b38384
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/dhw_cops.RETURN_DEL.d7d8451d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:dhw_cops RETURN_DEL d7d8451d",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return [float(c) for c in planner._dhw_cop_profile(outdoor_temps, dhw_temps[:n], humidity)]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.02f90347.json b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.02f90347.json
new file mode 100644
index 0000000000..051ebd8359
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.02f90347.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:heat_prices CMP_BOUND 02f90347",
+  "killed_by": "tests/features_plan.py",
+  "old": "        price = prices[i] if i < len(prices) else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`price = prices[i] if i <= len(prices) else None`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.590cbb01.json b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.590cbb01.json
new file mode 100644
index 0000000000..416fda766a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.590cbb01.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:heat_prices CMP_BOUND 590cbb01",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if cooling or price is None or cop is None or not math.isfinite(cop) or cop <= 0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if cooling or price is None or cop is None or not math.isfinite(cop) or cop < 0:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.dc9df288.json b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.dc9df288.json
new file mode 100644
index 0000000000..09296a04f4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.CMP_BOUND.dc9df288.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:heat_prices CMP_BOUND dc9df288",
+  "killed_by": "tests/plan_view.py",
+  "old": "        cop = cops[i] if i < len(cops) else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`cop = cops[i] if i <= len(cops) else None`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.GUARD_OFF.590cbb01.json b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.GUARD_OFF.590cbb01.json
new file mode 100644
index 0000000000..7944917f29
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.GUARD_OFF.590cbb01.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:heat_prices GUARD_OFF 590cbb01",
+  "killed_by": "tests/plan_view.py",
+  "old": "        if cooling or price is None or cop is None or not math.isfinite(cop) or cop <= 0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.RETURN_DEL.a8227ccf.json b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.RETURN_DEL.a8227ccf.json
new file mode 100644
index 0000000000..2f9b493efe
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/heat_prices.RETURN_DEL.a8227ccf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:heat_prices RETURN_DEL a8227ccf",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/space_cops.CMP_BOUND.00a5c8dd.json b/tests/mutation_ledger/killed_by/heat_price.py/space_cops.CMP_BOUND.00a5c8dd.json
new file mode 100644
index 0000000000..3770017832
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/space_cops.CMP_BOUND.00a5c8dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:space_cops CMP_BOUND 00a5c8dd",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if buffer_temps is None or len(buffer_temps) < n:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if buffer_temps is None or len(buffer_temps) <= n:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/space_cops.GUARD_OFF.00a5c8dd.json b/tests/mutation_ledger/killed_by/heat_price.py/space_cops.GUARD_OFF.00a5c8dd.json
new file mode 100644
index 0000000000..9b0eb700c1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/space_cops.GUARD_OFF.00a5c8dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:space_cops GUARD_OFF 00a5c8dd",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if buffer_temps is None or len(buffer_temps) < n:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_price.py/space_cops.GUARD_OFF.323b210c.json b/tests/mutation_ledger/killed_by/heat_price.py/space_cops.GUARD_OFF.323b210c.json
new file mode 100644
index 0000000000..22d41fe8b3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_price.py/space_cops.GUARD_OFF.323b210c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_price.py:space_cops GUARD_OFF 323b210c",
+  "killed_by": "tests/structure.py",
+  "old": "    if mixing_valve.is_throttling(model.params.mixing_valve_mode):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_float_list.BOOLOP.ce59168f.json b/tests/mutation_ledger/killed_by/optimizer.py/_float_list.BOOLOP.ce59168f.json
new file mode 100644
index 0000000000..2b912b308d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_float_list.BOOLOP.ce59168f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_float_list BOOLOP ce59168f",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return [float(v) for v in values] if values is not None and keep else []",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return [float(v) for v in values] if values is not None or keep else []`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_float_list.RETURN_DEL.ce59168f.json b/tests/mutation_ledger/killed_by/optimizer.py/_float_list.RETURN_DEL.ce59168f.json
new file mode 100644
index 0000000000..978d420411
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_float_list.RETURN_DEL.ce59168f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_float_list RETURN_DEL ce59168f",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return [float(v) for v in values] if values is not None and keep else []",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}


## Review scope: delta (later round over the reviewed head 00402c88114db946375f1022f359b6ee18fcfa2c)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at 00402c88114db946375f1022f359b6ee18fcfa2c
Fix review: blocked 00402c88114db946375f1022f359b6ee18fcfa2c class-open: axis d12 unenumerated (e.g. humidity forecast present with a learned defrost derate)

bus-nonce: 9dca0ee5a7a77a0e9b9c25787be414c5

Round 1 (no earlier verdict on #4201).

## Block

- The D12 row "optional entities: humidity forecast present" is claimed pinned by `tests/features_plan.py`'s first heat-price check ("... and a humidity forecast (#4167)"). That row solves with `humidity=92.0` and the default `defrost_derate=None`, and `compute_cop` reads humidity only through the defrost derate (`thermal_model.py` `_cop_law` -> `_derate_factor`). So the row's harness does not move under its own perturbation, which makes it void (`judge.md`), and the row is in effect untested. Reviewer mutant `humidity_none` (in `optimizer.py` `_build_result`, `space_cop=heat_price.space_cops(..., [_step_humidity(h.humidity, i) for i in range(h.n_steps)], ...)` -> `[None] * h.n_steps`) SURVIVED the full `tests/features_plan.py` (driver NULL survived first; `ev/py_mut.log`). It is not an equivalent mutant: with a learned `DefrostDerate`, `compute_cop(2.0, humidity=92)` = 2.695 against 3.0625 with `None` (`ev/humidity_derate_probe.txt`). That is a 14% error in the published space COP, and so in the heat price, on any install that has learned a defrost derate and supplies a humidity forecast. Repair: give the humidity row a learned (or seeded) `defrost_derate` in the frost band so humidity moves the COP, and show this mutant killed.

## Findings

- Survivor `price_rounded_view` (`coordinator.py` `_build_plan_views`: `heat_price.heat_prices(result.prices, c, n, cooling)` -> `heat_price.heat_prices(prices, c, n, cooling)`, which divides the view's rounded price instead of the unrounded `result.prices` the body states) SURVIVED `tests/features_plan.py`. The effect is bounded by the price's rounding over the COP, at most one unit in the third decimal, so it does not block, but nothing pins the body's "unrounded" claim. Add a check with a price whose rounding moves the 3-decimal quotient, or drop the claim. Carry: R11-OUTSIDE-THERMAL-PRICE

## Evidence

- Head: `00402c88114db946375f1022f359b6ee18fcfa2c` (github-actions "ci: merge main" over the fixer's bc93b1fb). Merge base 53a7d0b2c4. The body names bc93b1fb / 47b15796 as heads; the delta to 00402c88 is a merge of main only. `git merge-tree --write-tree origin/main <head>` rc 0, no conflict (`ev/merge_tree.txt`).
- Role diff `git diff $(merge-base)...origin/main -- dev/governance/roles/`: empty.
- VERSION, manifest version, RELEASE_NOTES heading: untouched (three-dot diff empty).
- vacuous_probe (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- Reviewer mutants, `mutant_run.py --spec`, killing check `env PYTHONPATH=tests/hastub python3 tests/features_plan.py` (copy-tree, NULL survived): 12 mutants, 10 KILLED (del_space_row, del_dhw_row, cooling_false, del_dhw_cop, swap_channel_cops, valve_flow_none, dhw_end_of_step, buffer_end_of_step, no_round, combi_guard_off), 2 SURVIVED (humidity_none, price_rounded_view) (`ev/py_mutants.json`, `ev/py_mut.log`).
- Card mutants, `mutant_run.py --in-place --spec`, killing check `node tests/card.mjs` (after `tests/plan_view.py` wrote its payload; NULL survived): 7 of 7 KILLED (seed_off, cfg_true_off, chip_needs_off, save_old_rule, form_old_rule, note_off, fill_guard_off) (`ev/js_mut.log`).
- `tests/features_plan.py` at the head: 180 ok, rc 0, 4m06s (`ev/features_plan_head.tail.txt`). `cloud-setup.sh --kernels` on the same command: ran SkylakeX Haswell Sandybridge Nehalem; red on none (`ev/kernels.tail.txt`).
- Claims: `tests/env_drift.py --all`: NO UNCLAIMED DRIFT, 56 scenarios; NO STALE FIXTURE, 56 (`ev/env_drift_all.tail.txt`). `node tests/card_drift.mjs`: 50 states moved and claimed, which matches the body's 50 (`ev/card_drift.tail.txt`).
- Structure: `tests/structure.py` STRUCTURE RATCHET PASSED. The budget file moves down only (class_excess_loc 16929->16912, max_class_loc 7588->7585, module_excess_loc 21479->21470 at this head), from the `at` / `_float_list` folds of code the diff touches.
- Simulator-law claim: read `thermal_model.py` `_simulate_step_single` / `_simulate_step_two_zone`. The tank is the flow when throttled, else the unvalved precomputed `compute_cop(out, humidity=hums[i])`. This matches `heat_price.space_cops`.
- Forward-carries: R11-OWNER-LANGUAGES, R11-DOCS-SCREENSHOTS-CARD and R11-OUTSIDE-HYBRID-SOURCE-P2 each hold this PR's item in its `carry` on origin/handoff/audit-r11-roster.
- CI: `merge_train.py classify <head> --pr 4201` read WAIT (`pending: gate red: none`, rc 3) on every poll from 18:30 to about 19:40 UTC (`ev/classify_poll.log`, `ev/classify_last.txt`). No red was read at this head. `review_packet.py` refused head-ready because its live-head read uses GraphQL, which this seat cannot reach; classify read the checks over REST.
- Reviewer-built instruments (mine, not the finder's): `ev/py_mutants.json`, `ev/js_mutants.json`, and the derate probe in `ev/humidity_derate_probe.txt`.

## Delta diff: git diff 00402c88114db946375f1022f359b6ee18fcfa2c 740d740f2e384ce33f8842d49032585b9dda1578
diff --git a/custom_components/heatpump_optimizer/services.py b/custom_components/heatpump_optimizer/services.py
index e385dd92ab..3a200972b3 100644
--- a/custom_components/heatpump_optimizer/services.py
+++ b/custom_components/heatpump_optimizer/services.py
@@ -13,10 +13,12 @@ unload: the services belong to the domain for the life of the process.
 """
 from __future__ import annotations
 
+import json
 import logging
 from collections.abc import Mapping
 from datetime import timedelta
 from functools import partial
+from pathlib import Path
 from typing import Any
 
 import voluptuous as vol
@@ -442,15 +444,35 @@ def _refuse_quiet_conflicts(
         )
 
 
-def _windows_refused(message: str, reason: str, token: str) -> ServiceValidationError:
+#: The English exception catalogue Home Assistant itself translates from,
+#: read once at import (outside the event loop): the untranslated fallback of
+#: a refusal whose key is chosen at run time is its catalogue message.
+_ENGLISH_EXCEPTIONS: dict[str, dict[str, str]] = json.loads(
+    (Path(__file__).parent / "translations" / "en.json").read_text(encoding="utf-8")
+)["exceptions"]
+
+
+def _english(key: str, placeholders: Mapping[str, str]) -> str:
+    """The catalogue's English for ``key``, filled from ``placeholders`` (#3798).
+
+    A refusal's fallback states what its translation states, filled with the
+    caller's own values, never an exception's English. A key or placeholder
+    the catalogue does not hold leaves the key itself.
+    """
+    try:
+        return _ENGLISH_EXCEPTIONS[key]["message"].format(**placeholders)
+    except (KeyError, IndexError, ValueError):
+        return key
+
+
+def _windows_refused(reason: str, token: str) -> ServiceValidationError:
     """The refusal of a window spec, in the user's language (#3798).
 
     One translation key per rule the text broke (``DHWWindowError.reason``),
-    filled with the part of the user's own text that broke it: no
-    exception's English reaches the message.
+    filled with the part of the user's own text that broke it.
     """
     return ServiceValidationError(
-        message,
+        _english(f"windows_{reason}", {"token": token}),
         translation_domain=DOMAIN,
         translation_key=f"windows_{reason}",
         translation_placeholders={"token": token},
@@ -467,10 +489,7 @@ def _simulate_refused(entry_ids: str, answer: dict[str, Any]) -> HomeAssistantEr
     """
     error = answer["error"]
     if error.startswith("invalid_windows:"):
-        return _windows_refused(
-            f"Invalid time window: {error[len('invalid_windows: '):]}",
-            answer["error_reason"], answer["error_token"],
-        )
+        return _windows_refused(answer["error_reason"], answer["error_token"])
     if error == "no_plan":
         return HomeAssistantError(
             f"The what-if simulation could not run for {entry_ids}: "
@@ -515,7 +534,7 @@ def _refuse_quiet(
     try:
         updates = _canonical_quiet_updates(data)
     except DHWWindowError as err:
-        raise _windows_refused(f"Invalid time window: {err}", err.reason, err.token) from err
+        raise _windows_refused(err.reason, err.token) from err
     effective = {
         CONF_QUIET_SILENT_WINDOWS: str(
             updates.get(CONF_QUIET_SILENT_WINDOWS, stored_silent) or ""
@@ -608,6 +627,7 @@ SERVICE_SCHEMA_SET_THERMAL_PARAMS = vol.Schema(
         vol.Optional("ecl110_displace_max"): vol.All(
             vol.Coerce(float), vol.Range(min=0, max=30)
         ),
+        vol.Optional("entry_id"): cv.string,
     }
 )
 
@@ -767,6 +787,28 @@ def _refuse_block_shape(call: ServiceCall, channel: str, block: bool) -> None:
     )
 
 
+def _refuse_hot_water_without_tank(
+    coords: list[tuple[str, Any]], translation_key: str, consequence: str,
+    **placeholders: str,
+) -> None:
+    """Refuse a hot-water request when a targeted entry has no hot water.
+
+    The one tank-less check of the services that act on a tank: an entry
+    without hot water (``has_hot_water``) is named and the whole call refused
+    before anything is written to any target.
+    """
+    tankless = [entry_id for entry_id, coord in coords if not has_hot_water(coord)]
+    if not tankless:
+        return
+    entry_ids = ", ".join(tankless)
+    raise ServiceValidationError(
+        f"No hot water is configured for {entry_ids}: {consequence}",
+        translation_domain=DOMAIN,
+        translation_key=translation_key,
+        translation_placeholders={"entry_ids": entry_ids, **placeholders},
+    )
+
+
 async def handle_set_boost(hass: HomeAssistant, call: ServiceCall) -> None:
     """Start, extend or cancel one boost channel, or a block, of each targeted entry (``boost.press``)."""
     channel, active, block = call.data["channel"], call.data["active"], call.data["block"]
@@ -775,15 +817,10 @@ async def handle_set_boost(hass: HomeAssistant, call: ServiceCall) -> None:
     duration = _boost_minutes(call, "duration")
     extend = _boost_minutes(call, "extend")
     targets = _loaded_entries(hass, call.data.get("entry_id"))
-    tankless = [e.entry_id for e in targets if not has_hot_water(e.runtime_data)]
-    if active and channel == boost.CHANNEL_DHW and tankless:
-        entry_ids = ", ".join(tankless)
-        raise ServiceValidationError(
-            f"No hot water is configured for {entry_ids}: there is no tank to boost",
-            translation_domain=DOMAIN,
-            translation_key="boost_no_hot_water",
-            translation_placeholders={"entry_ids": entry_ids},
-        )
+    if active and channel == boost.CHANNEL_DHW:
+        _refuse_hot_water_without_tank(
+            [(e.entry_id, e.runtime_data) for e in targets],
+            "boost_no_hot_water", "there is no tank to boost")
     for entry in targets:
         coord = entry.runtime_data
         setter = boost.set_block if block else boost.set_channel
@@ -803,7 +840,9 @@ async def handle_set_mode(hass: HomeAssistant, call: ServiceCall) -> None:
     for _entry_id, coord in _loaded_coordinators(hass):
         await coord.async_set_mode(mode)
 
-def _refuse_zone_fields_on_one_zone(hass: HomeAssistant, params: Mapping[str, Any]) -> None:
+def _refuse_zone_fields_on_one_zone(
+    targets: list[tuple[str, Any]], params: Mapping[str, Any]
+) -> None:
     """Refuse a floor's mass, the inter-zone transfer or the radiator share
     for a one-zone model (R11-LATE-P2-ZONE-GATE), the mirror of the rule below.
 
@@ -816,7 +855,7 @@ def _refuse_zone_fields_on_one_zone(hass: HomeAssistant, params: Mapping[str, An
     asked = {k: v for k, v in params.items() if k in TWO_ZONE_FIELDS and v is not None}
     if not asked:
         return
-    for _entry_id, coord in _loaded_coordinators(hass):
+    for _entry_id, coord in targets:
         if not two_zone_from_config({**coord.effective_config, **asked}):
             field = next(iter(asked))
             raise ServiceValidationError(
@@ -830,7 +869,9 @@ def _refuse_zone_fields_on_one_zone(hass: HomeAssistant, params: Mapping[str, An
             )
 
 
-def _refuse_house_fields_on_two_zones(hass: HomeAssistant, params: Mapping[str, Any]) -> None:
+def _refuse_house_fields_on_two_zones(
+    targets: list[tuple[str, Any]], params: Mapping[str, Any]
+) -> None:
     """Refuse a whole-house mass or loss for a two-zone model (D17-s3-02).
 
     Only a one-zone model reads them (``SINGLE_ZONE_HOUSE_FIELDS``), so on
@@ -842,7 +883,7 @@ def _refuse_house_fields_on_two_zones(hass: HomeAssistant, params: Mapping[str,
     field = next((k for k in SINGLE_ZONE_HOUSE_FIELDS if params.get(k) is not None), None)
     if field is None:
         return
-    for _entry_id, coord in _loaded_coordinators(hass):
+    for _entry_id, coord in targets:
         if two_zone_from_config(coord.effective_config):
             raise ServiceValidationError(
                 f"{field} applies to a one-zone model only; this install runs "
@@ -855,10 +896,29 @@ def _refuse_house_fields_on_two_zones(hass: HomeAssistant, params: Mapping[str,
             )
 
 
+def _refuse_presence_without_tank(
+    params: Mapping[str, Any], targets: list[tuple[str, Any]]
+) -> None:
+    """Refuse ``dhw_windows`` or ``dhw_tank_volume`` naming an entry with no hot water.
+
+    Both are presence keys (``dhw_enabled_from_config``): stored on such an
+    entry they configured a tank it never had, and the plan heated it (carry 0
+    of R11-D12-apply-schedule-dhw). Switching hot water on is apply_topology's
+    ``dhw`` field, so the call is refused, as set_boost refuses a hot-water
+    boost there.
+    """
+    presence = sorted(k for k in _HOT_WATER_PRESENCE_KEYS if params.get(k) is not None)
+    if presence:
+        keys = ", ".join(presence)
+        _refuse_hot_water_without_tank(
+            targets, "set_thermal_params_no_hot_water",
+            f"{keys} would configure a tank it does not have", keys=keys)
+
+
 async def handle_set_thermal_params(hass: HomeAssistant, call: ServiceCall) -> None:
     """Handle the set_thermal_parameters service call."""
     params = dict(call.data)
-    targets = _loaded_coordinators(hass)
+    targets = _loaded_coordinators(hass, params.pop("entry_id", None))
 
     # The hot water windows are parsed before anything is written. The
     # coordinator used to log a WARNING and silently drop an unparseable
@@ -878,7 +938,9 @@ async def handle_set_thermal_params(hass: HomeAssistant, call: ServiceCall) -> N
             parse_windows(raw_windows)
             parse_weekly_windows(raw_windows)
         except DHWWindowError as err:
-            raise _windows_refused(f"Invalid time window: {err}", err.reason, err.token) from err
+            raise _windows_refused(err.reason, err.token) from err
+
+    _refuse_presence_without_tank(params, targets)
 
     # #1910: the quiet specs get the same pre-write refusal, canonicalised
     # so what is stored is what the optimizer will read back, plus the
@@ -938,13 +1000,12 @@ async def handle_set_thermal_params(hass: HomeAssistant, call: ServiceCall) -> N
                     },
                 )
 
-    _refuse_house_fields_on_two_zones(hass, params)
-    _refuse_zone_fields_on_one_zone(hass, params)
+    _refuse_house_fields_on_two_zones(targets, params)
+    _refuse_zone_fields_on_one_zone(targets, params)
 
     _LOGGER.info("Updating thermal parameters: %s", params)
     for _entry_id, coord in targets:
-        await coord.async_update_thermal_params(
-            _hot_water_kept(params, coord.effective_config, _HOT_WATER_PRESENCE_KEYS))
+        await coord.async_update_thermal_params(params)
 
 async def handle_simulate_plan(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
     """Price a hypothetical comfort choice without disturbing operation.
@@ -1171,7 +1232,7 @@ async def handle_apply_schedule(hass: HomeAssistant, call: ServiceCall) -> dict[
                 else format_windows(parse_windows(raw))
             )
         except DHWWindowError as err:
-            raise _windows_refused(f"Invalid time window: {err}", err.reason, err.token) from err
+            raise _windows_refused(err.reason, err.token) from err
 
     updates.update(_quiet_schedule_fields(data))  # #1910: quiet rows + fraction
 
@@ -1271,7 +1332,8 @@ async def handle_apply_schedule(hass: HomeAssistant, call: ServiceCall) -> dict[
 #: usable minimum and its setpoint (R11-D12-apply-schedule-dhw).
 _HOT_WATER_SCHEDULE_KEYS = frozenset({CONF_DHW_WINDOWS, CONF_DHW_MIN_TEMP, CONF_DHW_SETPOINT})
 #: The set_thermal_parameters keys that ``dhw_enabled_from_config`` reads as a
-#: tank's presence (R11-D12-apply-schedule-dhw, carry 0).
+#: tank's presence, refused on an entry with no hot water
+#: (R11-D12-apply-schedule-dhw, carry 0).
 _HOT_WATER_PRESENCE_KEYS = frozenset({CONF_DHW_WINDOWS, CONF_DHW_TANK_VOLUME})
 
 
@@ -1281,9 +1343,9 @@ def _hot_water_kept(
     """The part of a validated service call one entry stores.
 
     An entry with no hot water (``dhw_enabled_from_config``) stores none of
-    ``hot_water_keys``. ``dhw_windows`` and ``dhw_tank_volume`` are presence
-    keys: stored on an entry with no explicit switch, they configured a tank
-    the install never had, and the plan heated it (survey P2-G2). The minimum
+    ``hot_water_keys``. ``dhw_windows`` is a presence key: stored on an entry
+    with no explicit switch, it configured a tank the install never had, and
+    the plan heated it (survey P2-G2). The minimum
     and setpoint of an absent tank are settings nothing reads until a
     topology change adopts them unseen. Switching hot water on is
     ``apply_topology``'s ``dhw`` field.
@@ -1343,7 +1405,7 @@ async def handle_apply_manual_plan(hass: HomeAssistant, call: ServiceCall) -> di
         )
     except ManualPlanError as err:
         raise ServiceValidationError(
-            str(err),
+            _english(f"manual_plan_{err.reason}", err.placeholders),
             translation_domain=DOMAIN,
             translation_key=f"manual_plan_{err.reason}",
             translation_placeholders=err.placeholders,
diff --git a/custom_components/heatpump_optimizer/services.yaml b/custom_components/heatpump_optimizer/services.yaml
index b7fb86a16a..c2259fd854 100644
--- a/custom_components/heatpump_optimizer/services.yaml
+++ b/custom_components/heatpump_optimizer/services.yaml
@@ -335,6 +335,9 @@ set_thermal_parameters:
           max: 30
           step: 1
           unit_of_measurement: °C
+    entry_id:
+      selector:
+        text: null
 simulate_plan:
   fields:
     target_temp:
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index 32d72486f7..bd35476625 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -207,7 +207,7 @@
           "solar_radiation_entity": "Solar radiation sensor",
           "solar_forecast_source": "Solar irradiance source",
           "solar_location": "Solar irradiance location",
-          "floor_return_temp_entity": "Floor heating return temperature sensor",
+          "floor_return_temp_entity": "Floor or radiator loop return temperature sensor",
           "lower_floor_temp_entity": "Lower floor temperature sensor",
           "dhw_temp_entity": "Hot water tank temperature sensor",
           "buffer_tank_temp_entity": "Buffer tank temperature sensor",
@@ -223,10 +223,10 @@
           "solar_radiation_entity": "Optional. Sunshine in W/m² measured at your house. It tells the optimizer how much solar heat the house is getting right now, which it uses for the current state and for learning. Expected sun later in the day comes from the Solar irradiance source, not from this sensor.",
           "solar_forecast_source": "Where to get solar irradiance from. \"Weather entity\" uses your weather integration, which often does not publish irradiance at all. \"Open-Meteo\" fetches a free forecast for the location below; no account is needed.",
           "solar_location": "Coordinate used for the Open-Meteo irradiance forecast. Defaults to your Home Assistant home location. Only used when the source is Open-Meteo.",
-          "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
+          "floor_return_temp_entity": "Optional. A sensor in the floor loop itself (on a lower floor heated by radiators, in the radiator loop): the water coming back from that loop, after any buffer tank or mixing valve. It gauges how much heat that loop is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than that loop, and the plan would believe it is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in that loop.",
           "lower_floor_temp_entity": "Optional, two-zone only. A real thermometer in the lower zone. Without one the lower floor is planned and plotted at whatever the main room sensor reads, so a downstairs that runs warmer or cooler than upstairs is invisible.",
           "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
-          "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate.",
+          "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate. With a wood furnace and no two-tank model, this probe is also the heat-pump side of the wood mix: without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads.",
           "heat_pump_mode_entity": "Optional. The pump's own mode selector - cooling, heating, hot water, or a combination of two. Read only, unless Pump duty control is set to Control. A pump in a cooling or hot-water-only mode cannot heat the house, and one in a heating-only mode cannot make hot water, so without this the plan can promise heat the pump is not currently able to deliver. Left empty, the optimizer assumes the pump can do everything.",
           "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
           "heat_pump_online_entity": "Optional, and strongly recommended for a cloud-connected pump. On while the pump is actually reachable. A cloud integration can keep republishing its last known readings while the pump itself has dropped off the network, which leaves every other sensor looking perfectly fresh; this is the one signal that says otherwise. On a local (LAN) connection the sensors go unavailable by themselves and this adds little.",
@@ -262,7 +262,7 @@
             "data": {
               "buffer_tank_temp_entity": "Buffer tank temperature sensor",
               "dhw_temp_entity": "Hot water tank temperature sensor",
-              "floor_return_temp_entity": "Floor heating return temperature sensor",
+              "floor_return_temp_entity": "Floor or radiator loop return temperature sensor",
               "heat_pump_defrost_entity": "Defrosting",
               "heat_pump_fault_entity": "Fault alarm",
               "heat_pump_mode_entity": "Heat pump operating mode",
@@ -271,9 +271,9 @@
               "lower_floor_temp_entity": "Lower floor temperature sensor"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate.",
+              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate. With a wood furnace and no two-tank model, this probe is also the heat-pump side of the wood mix: without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads.",
               "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
-              "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
+              "floor_return_temp_entity": "Optional. A sensor in the floor loop itself (on a lower floor heated by radiators, in the radiator loop): the water coming back from that loop, after any buffer tank or mixing valve. It gauges how much heat that loop is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than that loop, and the plan would believe it is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in that loop.",
               "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
               "heat_pump_fault_entity": "Optional. On while the pump is reporting a fault. The optimizer pauses its learning while it is on. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex. With Fault hold on (the default), a fault on for 10 minutes also suspends actuation until it clears.",
               "heat_pump_mode_entity": "Optional. The pump's own mode selector - cooling, heating, hot water, or a combination of two. Read only, unless Pump duty control is set to Control. A pump in a cooling or hot-water-only mode cannot heat the house, and one in a heating-only mode cannot make hot water, so without this the plan can promise heat the pump is not currently able to deliver. Left empty, the optimizer assumes the pump can do everything.",
@@ -415,6 +415,9 @@
     "no_loaded_config_entry": {
       "message": "No loaded Heat Pump Optimizer config entry matched this call"
     },
+    "set_thermal_params_no_hot_water": {
+      "message": "No hot water is configured for {entry_ids}: {keys} would configure a tank it does not have; switch hot water on first, or pass entry_id to target an entry that has hot water"
+    },
     "set_thermal_params_dhw_min_no_deadband": {
       "message": "A hot water minimum of {minimum} °C leaves no deadband below the {setpoint} °C setpoint; it must be at most {ceiling} °C"
     },
@@ -672,14 +675,14 @@
             "data": {
               "buffer_tank_temp_entity": "Buffer tank temperature sensor",
               "dhw_temp_entity": "Hot water tank temperature sensor",
-              "floor_return_temp_entity": "Floor heating return temperature sensor",
+              "floor_return_temp_entity": "Floor or radiator loop return temperature sensor",
               "heat_pump_switch_entity": "Heat pump on/off switch",
               "lower_floor_temp_entity": "Lower floor temperature sensor"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate.",
+              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate. With a wood furnace and no two-tank model, this probe is also the heat-pump side of the wood mix: without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads.",
               "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
-              "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
+              "floor_return_temp_entity": "Optional. A sensor in the floor loop itself (on a lower floor heated by radiators, in the radiator loop): the water coming back from that loop, after any buffer tank or mixing valve. It gauges how much heat that loop is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than that loop, and the plan would believe it is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in that loop.",
               "heat_pump_switch_entity": "Optional. A switch used to turn the heat pump off during expensive hours.",
               "lower_floor_temp_entity": "Optional, two-zone only. A real thermometer in the lower zone. Without one the lower floor is planned and plotted at whatever the main room sensor reads, so a downstairs that runs warmer or cooler than upstairs is invisible."
             }
@@ -938,7 +941,7 @@
               "external_heat_detection_enabled": "Spots the tanks warming up when the heat pump is not running. While that is happening, planned electric hot water is held back — paying to heat water that is already being heated for free is the most expensive mistake available.",
               "external_heat_entity": "If you have a flue thermostat or a stove switch, use it. It is trusted over the automatic detection in both directions — it can say a fire is lit, and it can say one is not. A switch or a helper toggle stays trusted until you change it. A flue probe reporting a temperature is trusted for an hour after it last reported: a probe stuck reading hot on a flat battery would otherwise hold heating back indefinitely.",
               "external_heat_min_rise": "Raise this if normal operation triggers it. Missing a fire costs one unnecessary heating cycle; wrongly assuming one can leave you without hot water.",
-              "valve_outlet_temp_entity": "Temperature of the blended flow leaving the valve that mixes wood and heat-pump water. With the tank sensors it tells the plan how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing.",
+              "valve_outlet_temp_entity": "Temperature of the blended flow leaving the valve that mixes wood and heat-pump water. With the tank sensors it tells the plan how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing. Without the two-tank model the heat-pump side of that mix comes from the buffer tank temperature sensor: if it is not set, a fire earns no credit unless a combi tank's hot water probe reads.",
               "wood_furnace_efficiency": "Share of the wood's energy that reaches the tank, percent.",
               "wood_lighting_lead_minutes": "How long before a window where wood beats the heat pump to light the furnace, so it is past its warm-up and charging the tank as the window opens. Sets the lighting window on the Wood Cheaper Than Heat Pump sensor.",
               "wood_furnace_enabled": "Off hides the wood probes, detection and fuel price; stored values are kept. A lone 500 L tank volume does not turn this on.",
@@ -2615,6 +2618,10 @@
         "silent_mode_power_fraction": {
           "name": "Silent power fraction",
           "description": "The fraction of nameplate electrical power the heat pump keeps inside a silent window, 0.6 to 1.0 (a lower value is raised to 0.6); a measured silent-mode ceiling, where the pump exposes one, takes its place. 1.0 caps nothing."
+        },
+        "entry_id": {
+          "name": "Config entry",
+          "description": "Restrict the update to one heat pump. Omit to apply to all of them."
         }
       }
     },
diff --git a/custom_components/heatpump_optimizer/topology.py b/custom_components/heatpump_optimizer/topology.py
index ad57d301c5..6dddb32cfa 100644
--- a/custom_components/heatpump_optimizer/topology.py
+++ b/custom_components/heatpump_optimizer/topology.py
@@ -28,7 +28,7 @@ from typing import Any, Final
 import numpy as np
 
 from . import mixing_valve
-from .presets import EMITTERS
+from .presets import EMITTER_FLOOR, EMITTER_RADIATORS, EMITTERS
 from .payload import SensorAdvisor, SensorAdvisorRow
 from .tariff import metering_windows
 from .wood_fuel import wood_furnace_on
@@ -208,6 +208,8 @@ _SV: dict[str, str] = {
     "Heat pump": "Värmepump",
     "Heat pump tank": "Värmepumpstank",
     "Buffer tank": "Buffertank",
+    "System water": "Systemvatten",
+    "System water temperature": "Systemvattnets temperatur",
     "Mixing valve": "Blandningsventil",
     "Hot water tank": "Varmvattentank",
     "Wood furnace tank": "Vedpannans tank",
@@ -227,6 +229,21 @@ _SV: dict[str, str] = {
     "Valve on the radiators, slab fed direct":
         "Ventil på elementen, plattan matas direkt",
     "Separate slab shunt": "Separat plattshunt",
+    "Valve on the upper floor, lower floor fed direct":
+        "Ventil på övervåningen, nedervåningen matas direkt",
+    "Separate lower floor shunt": "Separat shunt för nedervåningen",
+    "Only the upper floor circuit sits behind the valve; the lower "
+    "floor circuit drinks raw tank water.":
+        "Bara övervåningens krets sitter bakom ventilen; nedervåningens "
+        "krets får outblandat tankvatten.",
+    "A second shunt on the lower floor circuit. Recorded as a known "
+    "layout; not selectable until physics exists for it.":
+        "En andra shunt på nedervåningens krets. Känd layout; går inte att "
+        "välja förrän fysiken för den finns.",
+    "a throttling valve, two zones, and no wood-tank probe (no "
+    "model exists for two tanks with a direct-fed lower floor)":
+        "en strypande ventil, två zoner och ingen vedtanksgivare (modell "
+        "saknas för två tankar med direktmatad nedervåning)",
     "Everything the pump makes reaches the emitters; the tank is a "
     "pass-through with a standing loss.":
         "Allt pumpen producerar når värmeavgivarna; tanken är en "
@@ -319,6 +336,10 @@ _DE: dict[str, str] = {
         "Wärmepumpenspeicher",
     "Buffer tank":
         "Pufferspeicher",
+    "System water":
+        "Systemwasser",
+    "System water temperature":
+        "Systemwassertemperatur",
     "Mixing valve":
         "Mischventil",
     "Hot water tank":
@@ -351,6 +372,16 @@ _DE: dict[str, str] = {
         "Ventil am Heizkörperkreis, Estrich direkt versorgt",
     "Separate slab shunt":
         "Separate Estrich-Beimischung",
+    "Valve on the upper floor, lower floor fed direct":
+        "Ventil am Obergeschoss, Untergeschoss direkt versorgt",
+    "Separate lower floor shunt":
+        "Separate Beimischung im Untergeschoss",
+    "Only the upper floor circuit sits behind the valve; the lower floor circuit drinks raw tank water.":
+        "Nur der Kreis des Obergeschosses liegt hinter dem Ventil; der Kreis des Untergeschosses bezieht ungemischtes Speicherwasser.",
+    "A second shunt on the lower floor circuit. Recorded as a known layout; not selectable until physics exists for it.":
+        "Eine zweite Beimischung im Kreis des Untergeschosses. Als bekanntes Layout erfasst; nicht wählbar, bis es dafür ein Physikmodell gibt.",
+    "a throttling valve, two zones, and no wood-tank probe (no model exists for two tanks with a direct-fed lower floor)":
+        "ein drosselndes Ventil, zwei Zonen und kein Holzspeicher-Fühler (es gibt kein Modell für zwei Speicher mit direkt versorgtem Untergeschoss)",
     "Everything the pump makes reaches the emitters; the tank is a pass-through with a standing loss.":
         "Alles, was die Pumpe erzeugt, erreicht die Heizflächen; der Speicher ist nur ein Durchlauf mit Standverlust.",
     "The valve regulates one shared flow to every circuit; wood heat, if any, is folded into the heat-pump tank.":
@@ -507,6 +538,66 @@ LAYOUTS: dict[str, Layout] = {
     )
 }
 
+#: The two layouts whose catalog text names each floor by an emitter: the
+#: valve's floor by radiators, the direct-fed or shunted floor by its slab.
+#: Where the install's own emitter answer for that floor says otherwise
+#: (R11-SEAM-product-text), the text names the floor by its position, as the
+#: card's zone boxes do; an answer not given keeps the emitter names.
+_LAYOUT_TEXT_POSITIONAL: dict[str, tuple[str, str, str]] = {
+    TOPOLOGY_VALVE_UPPER_DIRECT_SLAB: (
+        "Valve on the upper floor, lower floor fed direct",
+        "Only the upper floor circuit sits behind the valve; the lower "
+        "floor circuit drinks raw tank water.",
+        "a throttling valve, two zones, and no wood-tank probe (no "
+        "model exists for two tanks with a direct-fed lower floor)",
+    ),
+    TOPOLOGY_SLAB_SHUNT: (
+        "Separate lower floor shunt",
+        "A second shunt on the lower floor circuit. Recorded as a known "
+        "layout; not selectable until physics exists for it.",
+        "not selectable: no model variant exists yet",
+    ),
+}
+
+
+def _layouts_for(config: Mapping[str, Any]) -> list[Layout]:
+    """The catalog's layouts, each worded for this install.
+
+    The emitter names in a layout's text hold only while the answers agree
+    with them: the upper floor on radiators and the lower floor a slab. Any
+    answer that contradicts one gives those layouts their positional text.
+    """
+    answers = _zone_emitters(config, two_zone=True)
+    contradicted = answers["upper_zone"] not in (None, EMITTER_RADIATORS) or (
+        answers["lower_zone"] not in (None, EMITTER_FLOOR))
+    return [
+        _positional(layout) if contradicted and layout.key in _LAYOUT_TEXT_POSITIONAL else layout
+        for layout in LAYOUTS.values()
+    ]
+
+
+def _positional(layout: Layout) -> Layout:
+    """``layout`` with its text naming each floor by position."""
+    label, description, requirement = _LAYOUT_TEXT_POSITIONAL[layout.key]
+    return dataclass_replace(layout, label=label, description=description, requirement=requirement)
+
+
+def _slot_labels(p: ThermalParameters, zone_emitters: Mapping[str, str | None]) -> dict[str, str]:
+    """The slots titled by what their probe measures on this install.
+
+    The floor-loop return probe is drawn in the lower-zone box and sits on
+    that zone's emitter loop, so a radiator answer names it as such. A buffer
+    the model does not run as a store is the system's water, and its probe is
+    titled by that role, as the card titles the box (R11 D12 G6).
+    """
+    labels = {}
+    if zone_emitters["lower_zone"] == "radiators":
+        labels[CONF_FLOOR_RETURN_TEMP_ENTITY] = "Radiator loop return"
+    if not p.buffer_is_store:
+        labels[CONF_BUFFER_TANK_TEMP_ENTITY] = "System water temperature"
+    return labels
+
+
 def layout_edges(
     key: str,
     *,
@@ -627,10 +718,7 @@ def describe_setup(
     p = ThermalParameters.from_config(config)
     valve = mixing_valve.is_throttling(p.mixing_valve_mode)
     zone_emitters = _zone_emitters(config, two_zone=p.two_zone_enabled)
-    # The floor-loop return probe is drawn in the lower-zone box and sits on
-    # that zone's emitter loop, so a radiator answer names it as such.
-    labels = {CONF_FLOOR_RETURN_TEMP_ENTITY: "Radiator loop return"} if (
-        zone_emitters["lower_zone"] == "radiators") else {}
+    labels = _slot_labels(p, zone_emitters)
     # Whether the wood tank is simulated as its own store, or folded into the
     # heat-pump tank. Both read from the model, never re-derived here, so a
     # picture cannot claim physics the model does not run (issue #40) — the
@@ -707,7 +795,7 @@ def describe_setup(
                 combi=p.combi_tank_active,
             )],
         }
-        for layout in LAYOUTS.values()
+        for layout in _layouts_for(config)
     ]
     positions = config.get(CONF_TOPOLOGY_POSITIONS) or {}
     setup: dict[str, Any] = {
@@ -821,8 +909,11 @@ def render_text_summary(setup: dict[str, Any]) -> str:
     buf = setup["buffer"]
     tank = [
         # With a second modelled store the bare word "buffer" stops
-        # identifying which tank is meant, so name it by what fills it.
-        t("Heat pump tank" if two_tank else "Buffer tank")
+        # identifying which tank is meant, so name it by what fills it. A
+        # buffer the model does not run as a store is the system's water, as
+        # the card titles it (R11 D12 G6).
+        t(("Heat pump tank" if two_tank else "Buffer tank") if buf["is_store"]
+          else "System water")
         + f": {buf['volume_l']:.0f} L"
         + (
             f", {t('used as a store up to')} {buf['max_temp']:.0f} °C"
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index b8bde9c28a..9b33c701bb 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -207,7 +207,7 @@
           "solar_radiation_entity": "Sensor für Sonneneinstrahlung",
           "solar_forecast_source": "Quelle der Sonneneinstrahlung",
           "solar_location": "Standort der Sonneneinstrahlung",
-          "floor_return_temp_entity": "Rücklauftemperatursensor Fußbodenheizung",
+          "floor_return_temp_entity": "Rücklauftemperatursensor Fußboden- oder Heizkörperkreis",
           "lower_floor_temp_entity": "Temperatursensor Untergeschoss",
           "dhw_temp_entity": "Temperatursensor Warmwasserspeicher",
           "buffer_tank_temp_entity": "Temperatursensor Pufferspeicher",
@@ -223,10 +223,10 @@
           "solar_radiation_entity": "Optional. Sonneneinstrahlung in W/m², an deinem Haus gemessen. Sie sagt dem Optimierer, wie viel Solarwärme das Haus gerade erhält; er nutzt das für den aktuellen Zustand und für das Lernen. Die erwartete Sonne später am Tag stammt aus „Quelle der Sonneneinstrahlung“, nicht von diesem Sensor.",
           "solar_forecast_source": "Woher die Sonneneinstrahlung stammt. „Wetter-Entität“ nutzt deine Wetter-Integration, die Einstrahlung oft gar nicht bereitstellt. „Open-Meteo“ ruft eine kostenlose Vorhersage für den unten angegebenen Standort ab; ein Konto ist nicht nötig.",
           "solar_location": "Koordinaten für die Open-Meteo-Einstrahlungsvorhersage. Standardmäßig der Standort deines Zuhauses in Home Assistant. Wird nur verwendet, wenn die Quelle Open-Meteo ist.",
-          "floor_return_temp_entity": "Optional. Ein Sensor im Fußbodenkreis selbst: das Wasser, das aus den Fußbodenkreisen zurückkommt, nach Pufferspeicher oder Mischventil. Damit wird geschätzt, wie viel Wärme der Estrich hält. Nicht den Rücklaufsensor der Wärmepumpe verwenden: Bei einer Anlage mit Pufferspeicher misst er den Kreis der Wärmepumpe, weit wärmer als der Boden, und der Plan hielte den Estrich für voll und plante keine Heizung. Ein Wert mehr als 12 K über dem Raum wird ignoriert und meldet einen Reparaturhinweis. Leer lassen, wenn es keinen Sensor im Fußbodenkreis gibt.",
+          "floor_return_temp_entity": "Optional. Ein Sensor im Fußbodenkreis selbst (bei einem Untergeschoss mit Heizkörpern im Heizkörperkreis): das Wasser, das aus diesem Kreis zurückkommt, nach Pufferspeicher oder Mischventil. Damit wird geschätzt, wie viel Wärme dieser Kreis hält. Nicht den Rücklaufsensor der Wärmepumpe verwenden: Bei einer Anlage mit Pufferspeicher misst er den Kreis der Wärmepumpe, weit wärmer als dieser Kreis, und der Plan hielte ihn für voll und plante keine Heizung. Ein Wert mehr als 12 K über dem Raum wird ignoriert und meldet einen Reparaturhinweis. Leer lassen, wenn es keinen Sensor in diesem Kreis gibt.",
           "lower_floor_temp_entity": "Optional, nur Zwei-Zonen. Ein echtes Thermometer in der unteren Zone. Ohne eines wird das Untergeschoss mit dem Wert des Hauptraumsensors geplant und dargestellt, sodass ein Erdgeschoss, das wärmer oder kälter ist als oben, unsichtbar bleibt.",
           "dhw_temp_entity": "Optional, aber empfohlen. Die tatsächliche Speichertemperatur. Ermöglicht außerdem, dass ein manueller Warmwasser-Boost den Legionellen-Timer zurücksetzt.",
-          "buffer_tank_temp_entity": "Optional. Wenn gesetzt, lernt die Integration, wie schnell der Pufferspeicher Wärme verliert, statt sich auf die konfigurierte Schätzung zu verlassen.",
+          "buffer_tank_temp_entity": "Optional. Wenn gesetzt, lernt die Integration, wie schnell der Pufferspeicher Wärme verliert, statt sich auf die konfigurierte Schätzung zu verlassen. Mit Holzkessel und ohne Zwei-Speicher-Modell ist dieser Fühler zudem die Wärmepumpenseite der Holzmischung: ohne ihn rechnet der Plan einem Feuer nichts an, außer der Puffer ist ein Kombispeicher, dessen Warmwasserfühler einen Wert liefert.",
           "heat_pump_mode_entity": "Optional. Die eigene Betriebsartwahl der Pumpe – Kühlen, Heizen, Warmwasser oder eine Kombination aus zwei. Nur lesend, es sei denn, die Steuerung der Pumpenaufgabe ist auf „Steuern“ gesetzt. Eine Pumpe im Kühl- oder reinen Warmwasserbetrieb kann das Haus nicht heizen, und eine im reinen Heizbetrieb kann kein Warmwasser bereiten; ohne diese Angabe kann der Plan also Wärme versprechen, die die Pumpe gerade nicht liefern kann. Bleibt das Feld leer, geht der Optimierer davon aus, dass die Pumpe alles kann.",
           "heat_pump_defrost_entity": "Optional. Ein, solange die Pumpe den Kreislauf umkehrt, um Reif vom Außenregister zu schmelzen. Der während einer Abtauung eingekaufte Strom geht ins Register statt ins Haus. Beachte, dass viele Pumpen nur alle paar Minuten abgefragt werden, sodass kurze Abtauungen völlig übersehen werden: Dies ist eine Stichprobe der Abtauaktivität, keine Stoppuhr.",
           "heat_pump_online_entity": "Optional, aber bei einer cloudverbundenen Pumpe dringend empfohlen. Ein, solange die Pumpe tatsächlich erreichbar ist. Eine Cloud-Integration kann ihre zuletzt bekannten Werte weiter veröffentlichen, obwohl die Pumpe selbst vom Netzwerk getrennt ist; dadurch wirken alle anderen Sensoren völlig aktuell, und dies ist das einzige Signal, das etwas anderes anzeigt. Bei einer lokalen Verbindung (LAN) werden die Sensoren von selbst nicht verfügbar und dies bringt wenig.",
@@ -262,7 +262,7 @@
             "data": {
               "buffer_tank_temp_entity": "Temperatursensor Pufferspeicher",
               "dhw_temp_entity": "Temperatursensor Warmwasserspeicher",
-              "floor_return_temp_entity": "Rücklauftemperatursensor Fußbodenheizung",
+              "floor_return_temp_entity": "Rücklauftemperatursensor Fußboden- oder Heizkörperkreis",
               "heat_pump_defrost_entity": "Abtauen",
               "heat_pump_fault_entity": "Störungsmeldung",
               "heat_pump_mode_entity": "Betriebsart der Wärmepumpe",
@@ -271,9 +271,9 @@
               "lower_floor_temp_entity": "Temperatursensor Untergeschoss"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Optional. Wenn gesetzt, lernt die Integration, wie schnell der Pufferspeicher Wärme verliert, statt sich auf die konfigurierte Schätzung zu verlassen.",
+              "buffer_tank_temp_entity": "Optional. Wenn gesetzt, lernt die Integration, wie schnell der Pufferspeicher Wärme verliert, statt sich auf die konfigurierte Schätzung zu verlassen. Mit Holzkessel und ohne Zwei-Speicher-Modell ist dieser Fühler zudem die Wärmepumpenseite der Holzmischung: ohne ihn rechnet der Plan einem Feuer nichts an, außer der Puffer ist ein Kombispeicher, dessen Warmwasserfühler einen Wert liefert.",
               "dhw_temp_entity": "Optional, aber empfohlen. Die tatsächliche Speichertemperatur. Ermöglicht außerdem, dass ein manueller Warmwasser-Boost den Legionellen-Timer zurücksetzt.",
-              "floor_return_temp_entity": "Optional. Ein Sensor im Fußbodenkreis selbst: das Wasser, das aus den Fußbodenkreisen zurückkommt, nach Pufferspeicher oder Mischventil. Damit wird geschätzt, wie viel Wärme der Estrich hält. Nicht den Rücklaufsensor der Wärmepumpe verwenden: Bei einer Anlage mit Pufferspeicher misst er den Kreis der Wärmepumpe, weit wärmer als der Boden, und der Plan hielte den Estrich für voll und plante keine Heizung. Ein Wert mehr als 12 K über dem Raum wird ignoriert und meldet einen Reparaturhinweis. Leer lassen, wenn es keinen Sensor im Fußbodenkreis gibt.",
+              "floor_return_temp_entity": "Optional. Ein Sensor im Fußbodenkreis selbst (bei einem Untergeschoss mit Heizkörpern im Heizkörperkreis): das Wasser, das aus diesem Kreis zurückkommt, nach Pufferspeicher oder Mischventil. Damit wird geschätzt, wie viel Wärme dieser Kreis hält. Nicht den Rücklaufsensor der Wärmepumpe verwenden: Bei einer Anlage mit Pufferspeicher misst er den Kreis der Wärmepumpe, weit wärmer als dieser Kreis, und der Plan hielte ihn für voll und plante keine Heizung. Ein Wert mehr als 12 K über dem Raum wird ignoriert und meldet einen Reparaturhinweis. Leer lassen, wenn es keinen Sensor in diesem Kreis gibt.",
               "heat_pump_defrost_entity": "Optional. Ein, solange die Pumpe den Kreislauf umkehrt, um Reif vom Außenregister zu schmelzen. Der während einer Abtauung eingekaufte Strom geht ins Register statt ins Haus. Beachte, dass viele Pumpen nur alle paar Minuten abgefragt werden, sodass kurze Abtauungen völlig übersehen werden: Dies ist eine Stichprobe der Abtauaktivität, keine Stoppuhr.",
               "heat_pump_fault_entity": "Optional. Ein, solange die Wärmepumpe eine Störung meldet. Der Optimierer pausiert sein Lernen, solange sie ein ist. Ohne eine Störungstext-Entität werden Beginn und Ende jeder Störung für Diagnose herunterladen gespeichert, bei einem numerischen Wert mit dem Code in Hex. Mit Störungspause ein (Standard) setzt eine Störung, die 10 Minuten lang ein ist, auch die Ansteuerung der Pumpe aus, bis sie vorbei ist.",
               "heat_pump_mode_entity": "Optional. Die eigene Betriebsartwahl der Pumpe – Kühlen, Heizen, Warmwasser oder eine Kombination aus zwei. Nur lesend, es sei denn, die Steuerung der Pumpenaufgabe ist auf „Steuern“ gesetzt. Eine Pumpe im Kühl- oder reinen Warmwasserbetrieb kann das Haus nicht heizen, und eine im reinen Heizbetrieb kann kein Warmwasser bereiten; ohne diese Angabe kann der Plan also Wärme versprechen, die die Pumpe gerade nicht liefern kann. Bleibt das Feld leer, geht der Optimierer davon aus, dass die Pumpe alles kann.",
@@ -415,6 +415,9 @@
     "no_loaded_config_entry": {
       "message": "Kein geladener Konfigurationseintrag von Heat Pump Optimizer passte zu diesem Aufruf"
     },
+    "set_thermal_params_no_hot_water": {
+      "message": "Für {entry_ids} ist kein Warmwasser konfiguriert: {keys} würde einen Speicher einrichten, den es nicht gibt; schalte zuerst Warmwasser ein, oder entry_id angeben, um einen Eintrag mit Warmwasser zu wählen"
+    },
     "set_thermal_params_dhw_min_no_deadband": {
       "message": "Ein Warmwasser-Minimum von {minimum} °C lässt keine Hysterese unterhalb des Sollwerts von {setpoint} °C; es darf höchstens {ceiling} °C betragen"
     },
@@ -672,14 +675,14 @@
             "data": {
               "buffer_tank_temp_entity": "Temperatursensor Pufferspeicher",
               "dhw_temp_entity": "Temperatursensor Warmwasserspeicher",
-              "floor_return_temp_entity": "Rücklauftemperatursensor Fußbodenheizung",
+              "floor_return_temp_entity": "Rücklauftemperatursensor Fußboden- oder Heizkörperkreis",
               "heat_pump_switch_entity": "Ein/Aus-Schalter der Wärmepumpe",
               "lower_floor_temp_entity": "Temperatursensor Untergeschoss"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Optional. Wenn gesetzt, lernt die Integration, wie schnell der Pufferspeicher Wärme verliert, statt sich auf die konfigurierte Schätzung zu verlassen.",
+              "buffer_tank_temp_entity": "Optional. Wenn gesetzt, lernt die Integration, wie schnell der Pufferspeicher Wärme verliert, statt sich auf die konfigurierte Schätzung zu verlassen. Mit Holzkessel und ohne Zwei-Speicher-Modell ist dieser Fühler zudem die Wärmepumpenseite der Holzmischung: ohne ihn rechnet der Plan einem Feuer nichts an, außer der Puffer ist ein Kombispeicher, dessen Warmwasserfühler einen Wert liefert.",
               "dhw_temp_entity": "Optional, aber empfohlen. Die tatsächliche Speichertemperatur. Ermöglicht außerdem, dass ein manueller Warmwasser-Boost den Legionellen-Timer zurücksetzt.",
-              "floor_return_temp_entity": "Optional. Ein Sensor im Fußbodenkreis selbst: das Wasser, das aus den Fußbodenkreisen zurückkommt, nach Pufferspeicher oder Mischventil. Damit wird geschätzt, wie viel Wärme der Estrich hält. Nicht den Rücklaufsensor der Wärmepumpe verwenden: Bei einer Anlage mit Pufferspeicher misst er den Kreis der Wärmepumpe, weit wärmer als der Boden, und der Plan hielte den Estrich für voll und plante keine Heizung. Ein Wert mehr als 12 K über dem Raum wird ignoriert und meldet einen Reparaturhinweis. Leer lassen, wenn es keinen Sensor im Fußbodenkreis gibt.",
+              "floor_return_temp_entity": "Optional. Ein Sensor im Fußbodenkreis selbst (bei einem Untergeschoss mit Heizkörpern im Heizkörperkreis): das Wasser, das aus diesem Kreis zurückkommt, nach Pufferspeicher oder Mischventil. Damit wird geschätzt, wie viel Wärme dieser Kreis hält. Nicht den Rücklaufsensor der Wärmepumpe verwenden: Bei einer Anlage mit Pufferspeicher misst er den Kreis der Wärmepumpe, weit wärmer als dieser Kreis, und der Plan hielte ihn für voll und plante keine Heizung. Ein Wert mehr als 12 K über dem Raum wird ignoriert und meldet einen Reparaturhinweis. Leer lassen, wenn es keinen Sensor in diesem Kreis gibt.",
               "heat_pump_switch_entity": "Optional. Ein Schalter, mit dem die Wärmepumpe in teuren Stunden ausgeschaltet wird.",
               "lower_floor_temp_entity": "Optional, nur bei zwei Zonen. Ein echtes Thermometer in der unteren Zone. Ohne eines wird das untere Geschoss mit dem Wert des Haupt-Raumsensors geplant und dargestellt, sodass ein Erdgeschoss, das wärmer oder kühler als das Obergeschoss ist, unsichtbar bleibt."
             }
@@ -938,7 +941,7 @@
               "external_heat_detection_enabled": "Erkennt, wenn sich die Speicher erwärmen, während die Wärmepumpe nicht läuft. Solange das geschieht, wird geplantes elektrisches Warmwasser zurückgehalten – dafür zu bezahlen, Wasser zu erhitzen, das schon kostenlos erhitzt wird, wäre der teuerste mögliche Fehler.",
               "external_heat_entity": "Wenn du einen Abgasthermostat oder einen Ofenschalter hast, verwende ihn. Ihm wird mehr vertraut als der automatischen Erkennung, in beide Richtungen – er kann sagen, dass ein Feuer brennt, und auch, dass keines brennt. Einem Schalter oder Helfer-Umschalter wird vertraut, bis du ihn änderst. Einem Abgasfühler, der eine Temperatur meldet, wird eine Stunde nach seiner letzten Meldung vertraut: Ein Fühler, der mit leerer Batterie heiß anzeigt, würde die Heizung sonst unbegrenzt zurückhalten.",
               "external_heat_min_rise": "Erhöhe den Wert, wenn der Normalbetrieb ihn auslöst. Ein verpasstes Feuer kostet einen unnötigen Heizzyklus; fälschlich eines anzunehmen kann dich ohne Warmwasser lassen.",
-              "valve_outlet_temp_entity": "Temperatur des gemischten Vorlaufs, der das Ventil verlässt, das Holz- und Wärmepumpenwasser mischt. Zusammen mit den Speichersensoren sagt sie dem Plan, wie viel der Heizung ein Feuer gerade abdeckt, sodass die elektrische Heizung um genau diesen Anteil zurückfahren kann, statt ganz oder gar nicht.",
+              "valve_outlet_temp_entity": "Temperatur des gemischten Vorlaufs, der das Ventil verlässt, das Holz- und Wärmepumpenwasser mischt. Zusammen mit den Speichersensoren sagt sie dem Plan, wie viel der Heizung ein Feuer gerade abdeckt, sodass die elektrische Heizung um genau diesen Anteil zurückfahren kann, statt ganz oder gar nicht. Ohne Zwei-Speicher-Modell kommt die Wärmepumpenseite dieser Mischung vom Temperaturfühler des Pufferspeichers: fehlt er, rechnet der Plan einem Feuer nichts an, außer der Warmwasserfühler eines Kombispeichers liefert einen Wert.",
               "wood_furnace_efficiency": "Anteil der Holzenergie, der den Speicher erreicht, in Prozent.",
               "wood_lighting_lead_minutes": "Wie lange vor einem Zeitfenster, in dem Holz günstiger als die Wärmepumpe ist, der Kessel angefeuert wird, damit er die Anlaufphase hinter sich hat und den Speicher lädt, wenn das Fenster beginnt. Legt das Anfeuerfenster am Sensor „Holz günstiger als Wärmepumpe“ fest.",
               "wood_furnace_enabled": "Aus blendet die Holzfühler, die Erkennung und den Brennstoffpreis aus; gespeicherte Werte bleiben erhalten. Ein einzelnes Speichervolumen von 500 l schaltet dies nicht ein.",
@@ -2615,6 +2618,10 @@
         "silent_mode_power_fraction": {
           "name": "Leistungsanteil im Flüstermodus",
           "description": "Der Anteil der elektrischen Nennleistung, den die Wärmepumpe innerhalb eines Ruhezeitraums beibehält, 0,6 bis 1,0 (ein kleinerer Wert wird auf 0,6 angehoben); eine gemessene Flüstermodus-Obergrenze, sofern die Pumpe eine liefert, tritt an ihre Stelle. 1,0 begrenzt nichts."
+        },
+        "entry_id": {
+          "name": "Konfigurationseintrag",
+          "description": "Beschränkt die Änderung auf eine Wärmepumpe. Weglassen, um alle zu betreffen."
         }
       }
     },
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index 32d72486f7..bd35476625 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -207,7 +207,7 @@
           "solar_radiation_entity": "Solar radiation sensor",
           "solar_forecast_source": "Solar irradiance source",
           "solar_location": "Solar irradiance location",
-          "floor_return_temp_entity": "Floor heating return temperature sensor",
+          "floor_return_temp_entity": "Floor or radiator loop return temperature sensor",
           "lower_floor_temp_entity": "Lower floor temperature sensor",
           "dhw_temp_entity": "Hot water tank temperature sensor",
           "buffer_tank_temp_entity": "Buffer tank temperature sensor",
@@ -223,10 +223,10 @@
           "solar_radiation_entity": "Optional. Sunshine in W/m² measured at your house. It tells the optimizer how much solar heat the house is getting right now, which it uses for the current state and for learning. Expected sun later in the day comes from the Solar irradiance source, not from this sensor.",
           "solar_forecast_source": "Where to get solar irradiance from. \"Weather entity\" uses your weather integration, which often does not publish irradiance at all. \"Open-Meteo\" fetches a free forecast for the location below; no account is needed.",
           "solar_location": "Coordinate used for the Open-Meteo irradiance forecast. Defaults to your Home Assistant home location. Only used when the source is Open-Meteo.",
-          "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
+          "floor_return_temp_entity": "Optional. A sensor in the floor loop itself (on a lower floor heated by radiators, in the radiator loop): the water coming back from that loop, after any buffer tank or mixing valve. It gauges how much heat that loop is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than that loop, and the plan would believe it is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in that loop.",
           "lower_floor_temp_entity": "Optional, two-zone only. A real thermometer in the lower zone. Without one the lower floor is planned and plotted at whatever the main room sensor reads, so a downstairs that runs warmer or cooler than upstairs is invisible.",
           "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
-          "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate.",
+          "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate. With a wood furnace and no two-tank model, this probe is also the heat-pump side of the wood mix: without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads.",
           "heat_pump_mode_entity": "Optional. The pump's own mode selector - cooling, heating, hot water, or a combination of two. Read only, unless Pump duty control is set to Control. A pump in a cooling or hot-water-only mode cannot heat the house, and one in a heating-only mode cannot make hot water, so without this the plan can promise heat the pump is not currently able to deliver. Left empty, the optimizer assumes the pump can do everything.",
           "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
           "heat_pump_online_entity": "Optional, and strongly recommended for a cloud-connected pump. On while the pump is actually reachable. A cloud integration can keep republishing its last known readings while the pump itself has dropped off the network, which leaves every other sensor looking perfectly fresh; this is the one signal that says otherwise. On a local (LAN) connection the sensors go unavailable by themselves and this adds little.",
@@ -262,7 +262,7 @@
             "data": {
               "buffer_tank_temp_entity": "Buffer tank temperature sensor",
               "dhw_temp_entity": "Hot water tank temperature sensor",
-              "floor_return_temp_entity": "Floor heating return temperature sensor",
+              "floor_return_temp_entity": "Floor or radiator loop return temperature sensor",
               "heat_pump_defrost_entity": "Defrosting",
               "heat_pump_fault_entity": "Fault alarm",
               "heat_pump_mode_entity": "Heat pump operating mode",
@@ -271,9 +271,9 @@
               "lower_floor_temp_entity": "Lower floor temperature sensor"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate.",
+              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate. With a wood furnace and no two-tank model, this probe is also the heat-pump side of the wood mix: without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads.",
               "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
-              "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
+              "floor_return_temp_entity": "Optional. A sensor in the floor loop itself (on a lower floor heated by radiators, in the radiator loop): the water coming back from that loop, after any buffer tank or mixing valve. It gauges how much heat that loop is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than that loop, and the plan would believe it is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in that loop.",
               "heat_pump_defrost_entity": "Optional. On while the pump reverses to melt frost off the outdoor coil. The electricity bought during a defrost goes into the coil rather than into the house. Note that many pumps are only polled every few minutes, so short defrosts are missed entirely: this is a sample of defrost activity, not a stopwatch.",
               "heat_pump_fault_entity": "Optional. On while the pump is reporting a fault. The optimizer pauses its learning while it is on. Without a Fault text entity, each fault's start and end are kept for Download diagnostics, with a numeric reading's code in hex. With Fault hold on (the default), a fault on for 10 minutes also suspends actuation until it clears.",
               "heat_pump_mode_entity": "Optional. The pump's own mode selector - cooling, heating, hot water, or a combination of two. Read only, unless Pump duty control is set to Control. A pump in a cooling or hot-water-only mode cannot heat the house, and one in a heating-only mode cannot make hot water, so without this the plan can promise heat the pump is not currently able to deliver. Left empty, the optimizer assumes the pump can do everything.",
@@ -415,6 +415,9 @@
     "no_loaded_config_entry": {
       "message": "No loaded Heat Pump Optimizer config entry matched this call"
     },
+    "set_thermal_params_no_hot_water": {
+      "message": "No hot water is configured for {entry_ids}: {keys} would configure a tank it does not have; switch hot water on first, or pass entry_id to target an entry that has hot water"
+    },
     "set_thermal_params_dhw_min_no_deadband": {
       "message": "A hot water minimum of {minimum} °C leaves no deadband below the {setpoint} °C setpoint; it must be at most {ceiling} °C"
     },
@@ -672,14 +675,14 @@
             "data": {
               "buffer_tank_temp_entity": "Buffer tank temperature sensor",
               "dhw_temp_entity": "Hot water tank temperature sensor",
-              "floor_return_temp_entity": "Floor heating return temperature sensor",
+              "floor_return_temp_entity": "Floor or radiator loop return temperature sensor",
               "heat_pump_switch_entity": "Heat pump on/off switch",
               "lower_floor_temp_entity": "Lower floor temperature sensor"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate.",
+              "buffer_tank_temp_entity": "Optional. When set, the integration learns how fast the buffer tank loses heat instead of relying on the configured estimate. With a wood furnace and no two-tank model, this probe is also the heat-pump side of the wood mix: without it a fire earns no credit in the plan, unless the buffer is a combi tank whose hot water probe reads.",
               "dhw_temp_entity": "Optional but recommended. The real tank temperature. Also lets a manual hot water boost reset the anti-legionella timer.",
-              "floor_return_temp_entity": "Optional. A sensor in the floor loop itself: the water coming back from the floor loops, after any buffer tank or mixing valve. It gauges how much heat the slab is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than the floor, and the plan would believe the slab is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in the floor loop.",
+              "floor_return_temp_entity": "Optional. A sensor in the floor loop itself (on a lower floor heated by radiators, in the radiator loop): the water coming back from that loop, after any buffer tank or mixing valve. It gauges how much heat that loop is holding. Do not use the heat pump's own return sensor: on a plant with a buffer tank it reads the heat pump's circuit, far warmer than that loop, and the plan would believe it is already full and plan no heating. A reading more than 12 K above the room is ignored and raises a repair notice. Leave empty if there is no sensor in that loop.",
               "heat_pump_switch_entity": "Optional. A switch used to turn the heat pump off during expensive hours.",
               "lower_floor_temp_entity": "Optional, two-zone only. A real thermometer in the lower zone. Without one the lower floor is planned and plotted at whatever the main room sensor reads, so a downstairs that runs warmer or cooler than upstairs is invisible."
             }
@@ -938,7 +941,7 @@
               "external_heat_detection_enabled": "Spots the tanks warming up when the heat pump is not running. While that is happening, planned electric hot water is held back — paying to heat water that is already being heated for free is the most expensive mistake available.",
               "external_heat_entity": "If you have a flue thermostat or a stove switch, use it. It is trusted over the automatic detection in both directions — it can say a fire is lit, and it can say one is not. A switch or a helper toggle stays trusted until you change it. A flue probe reporting a temperature is trusted for an hour after it last reported: a probe stuck reading hot on a flat battery would otherwise hold heating back indefinitely.",
               "external_heat_min_rise": "Raise this if normal operation triggers it. Missing a fire costs one unnecessary heating cycle; wrongly assuming one can leave you without hot water.",
-              "valve_outlet_temp_entity": "Temperature of the blended flow leaving the valve that mixes wood and heat-pump water. With the tank sensors it tells the plan how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing.",
+              "valve_outlet_temp_entity": "Temperature of the blended flow leaving the valve that mixes wood and heat-pump water. With the tank sensors it tells the plan how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing. Without the two-tank model the heat-pump side of that mix comes from the buffer tank temperature sensor: if it is not set, a fire earns no credit unless a combi tank's hot water probe reads.",
               "wood_furnace_efficiency": "Share of the wood's energy that reaches the tank, percent.",
               "wood_lighting_lead_minutes": "How long before a window where wood beats the heat pump to light the furnace, so it is past its warm-up and charging the tank as the window opens. Sets the lighting window on the Wood Cheaper Than Heat Pump sensor.",
               "wood_furnace_enabled": "Off hides the wood probes, detection and fuel price; stored values are kept. A lone 500 L tank volume does not turn this on.",
@@ -2615,6 +2618,10 @@
         "silent_mode_power_fraction": {
           "name": "Silent power fraction",
           "description": "The fraction of nameplate electrical power the heat pump keeps inside a silent window, 0.6 to 1.0 (a lower value is raised to 0.6); a measured silent-mode ceiling, where the pump exposes one, takes its place. 1.0 caps nothing."
+        },
+        "entry_id": {
+          "name": "Config entry",
+          "description": "Restrict the update to one heat pump. Omit to apply to all of them."
         }
       }
     },
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index 2876e01cdf..c32f1f24f8 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -207,7 +207,7 @@
           "solar_radiation_entity": "Solinstrålningsgivare",
           "solar_forecast_source": "Källa för solinstrålning",
           "solar_location": "Plats för solinstrålning",
-          "floor_return_temp_entity": "Givare för golvvärmens returtemperatur",
+          "floor_return_temp_entity": "Givare för golv- eller radiatorkretsens returtemperatur",
           "lower_floor_temp_entity": "Givare för temperaturen på nedre plan",
           "dhw_temp_entity": "Givare för varmvattenberedarens temperatur",
           "buffer_tank_temp_entity": "Temperaturgivare för buffertank",
@@ -223,10 +223,10 @@
           "solar_radiation_entity": "Valfritt. Solinstrålning i W/m² uppmätt vid ditt hus. Den talar om för optimeringen hur mycket solvärme huset får just nu, vilket används för aktuellt tillstånd och för inlärning. Väntad sol senare på dagen kommer från Källa för solinstrålning, inte från den här givaren.",
           "solar_forecast_source": "Var solinstrålningen ska hämtas ifrån. \"Väderentitet\" använder din väderintegration, som ofta inte publicerar solinstrålning alls. \"Open-Meteo\" hämtar en kostnadsfri prognos för platsen nedan; inget konto behövs.",
           "solar_location": "Koordinat som används för Open-Meteos solinstrålningsprognos. Utgår från Home Assistants hemposition. Används bara när källan är Open-Meteo.",
-          "floor_return_temp_entity": "Valfri. En givare i själva golvslingan: vattnet som kommer tillbaka från golvslingorna, efter ackumulatortank eller shuntventil. Den används för att uppskatta hur mycket värme plattan håller. Använd inte värmepumpens egen returgivare: i en anläggning med ackumulatortank mäter den värmepumpens krets, långt varmare än golvet, och planen skulle tro att plattan redan är full och inte planera någon värme. Ett värde mer än 12 K över rummet ignoreras och ger ett reparationsmeddelande. Lämna tomt om det inte finns någon givare i golvslingan.",
+          "floor_return_temp_entity": "Valfri. En givare i själva golvslingan (på en nedervåning med radiatorer, i radiatorkretsen): vattnet som kommer tillbaka från den kretsen, efter ackumulatortank eller shuntventil. Den används för att uppskatta hur mycket värme den kretsen håller. Använd inte värmepumpens egen returgivare: i en anläggning med ackumulatortank mäter den värmepumpens krets, långt varmare än den kretsen, och planen skulle tro att den redan är full och inte planera någon värme. Ett värde mer än 12 K över rummet ignoreras och ger ett reparationsmeddelande. Lämna tomt om det inte finns någon givare i den kretsen.",
           "lower_floor_temp_entity": "Valfritt, endast tvåzonsläge. En riktig givare på nedre plan. Utan en sådan planeras och ritas nedre plan efter vad rumsgivaren visar, så ett nedre plan som är varmare eller kallare än övre plan syns inte.",
           "dhw_temp_entity": "Valfritt men rekommenderas. Beredarens verkliga temperatur. Gör också att en manuell varmvattenkörning nollställer legionellatimern.",
-          "buffer_tank_temp_entity": "Valfritt. När den anges lär sig integrationen hur snabbt buffertanken svalnar i stället för att förlita sig på det konfigurerade värdet.",
+          "buffer_tank_temp_entity": "Valfritt. När den anges lär sig integrationen hur snabbt buffertanken svalnar i stället för att förlita sig på det konfigurerade värdet. Med vedpanna och utan tvåtanksmodellen är givaren också värmepumpssidan i vedblandningen: utan den ger en brasa ingen avräkning i planen, om inte bufferten är en kombitank vars varmvattengivare ger ett värde.",
           "heat_pump_mode_entity": "Valfritt. Pumpens eget lägesval - kyla, värme, varmvatten eller en kombination av två. Läses bara av, om inte Styrning av pumpens uppgift står på Styrning. En pump som står i kylläge eller enbart varmvatten kan inte värma huset, och en som står i enbart värmeläge kan inte göra varmvatten. Utan det här kan planen alltså lova värme som pumpen just då inte kan leverera. Lämnas fältet tomt antar optimeringen att pumpen klarar allt.",
           "heat_pump_defrost_entity": "Valfritt. På medan pumpen vänder cykeln för att smälta bort frost från utomhusbatteriet. Elen som köps under en avfrostning går till batteriet i stället för in i huset. Tänk på att många pumpar bara avfrågas med några minuters mellanrum, så korta avfrostningar missas helt: det här är ett stickprov på avfrostning, inte ett tidtagarur.",
           "heat_pump_online_entity": "Valfritt, men varmt rekommenderat för en molnansluten pump. På medan pumpen faktiskt går att nå. En molnintegration kan fortsätta publicera sina senast kända värden medan pumpen själv har tappat nätverket, vilket får alla andra givare att se alldeles färska ut. Det här är den enda signal som avslöjar det. Vid lokal anslutning (LAN) blir givarna otillgängliga av sig själva och fältet tillför då lite.",
@@ -262,7 +262,7 @@
             "data": {
               "buffer_tank_temp_entity": "Temperaturgivare för buffertank",
               "dhw_temp_entity": "Givare för varmvattenberedarens temperatur",
-              "floor_return_temp_entity": "Givare för golvvärmens returtemperatur",
+              "floor_return_temp_entity": "Givare för golv- eller radiatorkretsens returtemperatur",
               "heat_pump_defrost_entity": "Avfrostning",
               "heat_pump_fault_entity": "Felindikering",
               "heat_pump_mode_entity": "Värmepumpens driftläge",
@@ -271,9 +271,9 @@
               "lower_floor_temp_entity": "Givare för temperaturen på nedre plan"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Valfritt. När den anges lär sig integrationen hur snabbt buffertanken svalnar i stället för att förlita sig på det konfigurerade värdet.",
+              "buffer_tank_temp_entity": "Valfritt. När den anges lär sig integrationen hur snabbt buffertanken svalnar i stället för att förlita sig på det konfigurerade värdet. Med vedpanna och utan tvåtanksmodellen är givaren också värmepumpssidan i vedblandningen: utan den ger en brasa ingen avräkning i planen, om inte bufferten är en kombitank vars varmvattengivare ger ett värde.",
               "dhw_temp_entity": "Valfritt men rekommenderas. Beredarens verkliga temperatur. Gör också att en manuell varmvattenkörning nollställer legionellatimern.",
-              "floor_return_temp_entity": "Valfri. En givare i själva golvslingan: vattnet som kommer tillbaka från golvslingorna, efter ackumulatortank eller shuntventil. Den används för att uppskatta hur mycket värme plattan håller. Använd inte värmepumpens egen returgivare: i en anläggning med ackumulatortank mäter den värmepumpens krets, långt varmare än golvet, och planen skulle tro att plattan redan är full och inte planera någon värme. Ett värde mer än 12 K över rummet ignoreras och ger ett reparationsmeddelande. Lämna tomt om det inte finns någon givare i golvslingan.",
+              "floor_return_temp_entity": "Valfri. En givare i själva golvslingan (på en nedervåning med radiatorer, i radiatorkretsen): vattnet som kommer tillbaka från den kretsen, efter ackumulatortank eller shuntventil. Den används för att uppskatta hur mycket värme den kretsen håller. Använd inte värmepumpens egen returgivare: i en anläggning med ackumulatortank mäter den värmepumpens krets, långt varmare än den kretsen, och planen skulle tro att den redan är full och inte planera någon värme. Ett värde mer än 12 K över rummet ignoreras och ger ett reparationsmeddelande. Lämna tomt om det inte finns någon givare i den kretsen.",
               "heat_pump_defrost_entity": "Valfritt. På medan pumpen vänder cykeln för att smälta bort frost från utomhusbatteriet. Elen som köps under en avfrostning går till batteriet i stället för in i huset. Tänk på att många pumpar bara avfrågas med några minuters mellanrum, så korta avfrostningar missas helt: det här är ett stickprov på avfrostning, inte ett tidtagarur.",
               "heat_pump_fault_entity": "Valfritt. På medan pumpen larmar om ett fel. Optimeringen pausar sin inlärning medan den är på. Utan en feltextentitet sparas varje fels start och slut för Ladda ned diagnostik, med en numerisk avläsnings kod i hex. Med Felpaus på (standard) pausar ett fel som varit på i 10 minuter också styrningen av pumpen tills det går över.",
               "heat_pump_mode_entity": "Valfritt. Pumpens eget lägesval - kyla, värme, varmvatten eller en kombination av två. Läses bara av, om inte Styrning av pumpens uppgift står på Styrning. En pump som står i kylläge eller enbart varmvatten kan inte värma huset, och en som står i enbart värmeläge kan inte göra varmvatten. Utan det här kan planen alltså lova värme som pumpen just då inte kan leverera. Lämnas fältet tomt antar optimeringen att pumpen klarar allt.",
@@ -415,6 +415,9 @@
     "no_loaded_config_entry": {
       "message": "Ingen inläst konfigurationspost för Heat Pump Optimizer motsvarade det här anropet"
     },
+    "set_thermal_params_no_hot_water": {
+      "message": "Inget varmvatten är konfigurerat för {entry_ids}: {keys} skulle konfigurera en tank som inte finns; slå på varmvatten först, eller ange entry_id för att välja en post som har varmvatten"
+    },
     "set_thermal_params_dhw_min_no_deadband": {
       "message": "Ett varmvattenminimum på {minimum} °C lämnar inget arbetsband under börvärdet {setpoint} °C; det måste vara högst {ceiling} °C"
     },
@@ -672,14 +675,14 @@
             "data": {
               "buffer_tank_temp_entity": "Temperaturgivare för buffertank",
               "dhw_temp_entity": "Givare för varmvattenberedarens temperatur",
-              "floor_return_temp_entity": "Givare för golvvärmens returtemperatur",
+              "floor_return_temp_entity": "Givare för golv- eller radiatorkretsens returtemperatur",
               "heat_pump_switch_entity": "Strömbrytare för värmepumpen",
               "lower_floor_temp_entity": "Givare för temperaturen på nedre plan"
             },
             "data_description": {
-              "buffer_tank_temp_entity": "Valfritt. När den anges lär sig integrationen hur snabbt buffertanken svalnar i stället för att förlita sig på det konfigurerade värdet.",
+              "buffer_tank_temp_entity": "Valfritt. När den anges lär sig integrationen hur snabbt buffertanken svalnar i stället för att förlita sig på det konfigurerade värdet. Med vedpanna och utan tvåtanksmodellen är givaren också värmepumpssidan i vedblandningen: utan den ger en brasa ingen avräkning i planen, om inte bufferten är en kombitank vars varmvattengivare ger ett värde.",
               "dhw_temp_entity": "Valfritt men rekommenderas. Beredarens verkliga temperatur. Gör också att en manuell varmvattenkörning nollställer legionellatimern.",
-              "floor_return_temp_entity": "Valfri. En givare i själva golvslingan: vattnet som kommer tillbaka från golvslingorna, efter ackumulatortank eller shuntventil. Den används för att uppskatta hur mycket värme plattan håller. Använd inte värmepumpens egen returgivare: i en anläggning med ackumulatortank mäter den värmepumpens krets, långt varmare än golvet, och planen skulle tro att plattan redan är full och inte planera någon värme. Ett värde mer än 12 K över rummet ignoreras och ger ett reparationsmeddelande. Lämna tomt om det inte finns någon givare i golvslingan.",
+              "floor_return_temp_entity": "Valfri. En givare i själva golvslingan (på en nedervåning med radiatorer, i radiatorkretsen): vattnet som kommer tillbaka från den kretsen, efter ackumulatortank eller shuntventil. Den används för att uppskatta hur mycket värme den kretsen håller. Använd inte värmepumpens egen returgivare: i en anläggning med ackumulatortank mäter den värmepumpens krets, långt varmare än den kretsen, och planen skulle tro att den redan är full och inte planera någon värme. Ett värde mer än 12 K över rummet ignoreras och ger ett reparationsmeddelande. Lämna tomt om det inte finns någon givare i den kretsen.",
               "heat_pump_switch_entity": "Valfritt. En strömbrytare som används för att stänga av värmepumpen under dyra timmar.",
               "lower_floor_temp_entity": "Valfritt, endast tvåzonsläge. En riktig givare på nedre plan. Utan en sådan planeras och ritas nedre plan efter vad rumsgivaren visar, så ett nedre plan som är varmare eller kallare än övre plan syns inte."
             }
@@ -938,7 +941,7 @@
               "external_heat_detection_enabled": "Upptäcker att tankarna blir varmare utan att värmepumpen går. Under tiden hålls planerad eldriven varmvattenberedning tillbaka — att betala för att värma vatten som redan värms gratis är det dyraste misstag som finns.",
               "external_heat_entity": "Har du en rökgastermostat eller en brytare på pannan, använd den. Den litas på framför den automatiska upptäckten åt båda hållen — den kan säga att en eld brinner, och den kan säga att den inte gör det. En brytare eller ett hjälpobjekt litas på tills du ändrar det. En rökgasgivare som rapporterar en temperatur litas på i en timme efter sin senaste rapport: en givare som fastnat på ett högt värde med tomt batteri skulle annars hålla tillbaka värmen i all evighet.",
               "external_heat_min_rise": "Höj om normal drift utlöser den. Att missa en brasa kostar en onödig uppvärmningscykel; att felaktigt anta en kan lämna dig utan varmvatten.",
-              "valve_outlet_temp_entity": "Temperaturen på det blandade flödet som lämnar ventilen som blandar ved- och värmepumpsvatten. Tillsammans med tankgivarna talar den om hur stor del av uppvärmningen en brasa täcker just nu, så att elvärmen kan stå tillbaka lika mycket i stället för allt eller inget.",
+              "valve_outlet_temp_entity": "Temperaturen på det blandade flödet som lämnar ventilen som blandar ved- och värmepumpsvatten. Tillsammans med tankgivarna talar den om hur stor del av uppvärmningen en brasa täcker just nu, så att elvärmen kan stå tillbaka lika mycket i stället för allt eller inget. Utan tvåtanksmodellen läses blandningens värmepumpssida från buffertankens temperaturgivare: saknas den ger en brasa ingen avräkning, om inte en kombitanks varmvattengivare ger ett värde.",
               "wood_furnace_efficiency": "Andel av vedens energi som når tanken, i procent.",
               "wood_lighting_lead_minutes": "Hur långt innan ett fönster där ved är billigare än värmepumpen pannan ska tändas, så att den är förbi uppeldningen och laddar tanken när fönstret börjar. Styr tändfönstret på sensorn Ved billigare än värmepump.",
               "wood_furnace_enabled": "Av döljer vedgivare, detektering och bränslepris; sparade värden ligger kvar. En ensam volym på 500 L slår inte på detta.",
@@ -2615,6 +2618,10 @@
         "silent_mode_power_fraction": {
           "name": "Tyst effektfaktor",
           "description": "Andelen av märkeffekten som värmepumpen behåller inom ett tyst fönster, 0,6 till 1,0 (ett lägre värde höjs till 0,6); ett uppmätt tystlägestak, där pumpen har ett, används i stället. 1,0 begränsar inget."
+        },
+        "entry_id": {
+          "name": "Konfigurationspost",
+          "description": "Begränsa ändringen till en värmepump. Utelämna för att gälla alla."
         }
       }
     },
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index e2ae74267e..5d51e459c2 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -85,13 +85,16 @@ const STRINGS = {
     "health.solve_time": "{s} s",
     "health.input_away_presence_entity": "Away indicator",
     "health.input_buffer_tank_temp_entity": "Buffer tank temperature sensor",
+    "health.input_buffer_tank_temp_entity_system_water": "System water temperature sensor",
     "health.input_compressor_freq_entity": "Compressor frequency entity",
     "health.input_dhw_disinfection_switch_entity": "Pump's disinfection switch",
     "health.input_dhw_inlet_entity": "Cold water inlet sensor",
     "health.input_dhw_setpoint_entity": "Heat pump DHW set-point entity",
     "health.input_dhw_temp_entity": "Hot water tank temperature sensor",
     "health.input_external_heat_entity": "Stove or flue sensor",
-    "health.input_floor_return_temp_entity": "Floor heating return temperature sensor",
+    "health.input_floor_return_temp_entity": "Floor or radiator loop return temperature sensor",
+    "health.input_floor_return_temp_entity_floor": "Floor heating return temperature sensor",
+    "health.input_floor_return_temp_entity_radiators": "Radiator loop return temperature sensor",
     "health.input_flow_meter_entity": "Water flow sensor",
     "health.input_grid_fee_entity": "Live fee sensor",
     "health.input_heat_pump_backup_heater_entity": "Space backup heater",
@@ -1030,13 +1033,16 @@ const STRINGS = {
     "health.solve_time": "{s} s",
     "health.input_away_presence_entity": "Indikator för bortavaro",
     "health.input_buffer_tank_temp_entity": "Temperaturgivare för buffertank",
+    "health.input_buffer_tank_temp_entity_system_water": "Temperaturgivare för systemvatten",
     "health.input_compressor_freq_entity": "Entitet för kompressorfrekvens",
     "health.input_dhw_disinfection_switch_entity": "Pumpens desinfektionsbrytare",
     "health.input_dhw_inlet_entity": "Givare för inkommande kallvatten",
     "health.input_dhw_setpoint_entity": "Värmepumpens börvärdesenhet för varmvatten",
     "health.input_dhw_temp_entity": "Givare för varmvattenberedarens temperatur",
     "health.input_external_heat_entity": "Givare för panna eller rökgas",
-    "health.input_floor_return_temp_entity": "Givare för golvvärmens returtemperatur",
+    "health.input_floor_return_temp_entity": "Givare för golv- eller radiatorkretsens returtemperatur",
+    "health.input_floor_return_temp_entity_floor": "Givare för golvvärmens returtemperatur",
+    "health.input_floor_return_temp_entity_radiators": "Givare för radiatorkretsens returtemperatur",
     "health.input_flow_meter_entity": "Givare för vattenflöde",
     "health.input_grid_fee_entity": "Sensor för aktuell avgift",
     "health.input_heat_pump_backup_heater_entity": "Elpatron för värme",
@@ -1923,13 +1929,16 @@ const STRINGS = {
     "health.solve_time": "{s} s",
     "health.input_away_presence_entity": "Abwesenheitsanzeige",
     "health.input_buffer_tank_temp_entity": "Temperatursensor Pufferspeicher",
+    "health.input_buffer_tank_temp_entity_system_water": "Temperatursensor Systemwasser",
     "health.input_compressor_freq_entity": "Entität der Verdichterfrequenz",
     "health.input_dhw_disinfection_switch_entity": "Desinfektionsschalter der Pumpe",
     "health.input_dhw_inlet_entity": "Sensor für Kaltwasserzulauf",
     "health.input_dhw_setpoint_entity": "Warmwasser-Sollwert-Entität der Wärmepumpe",
     "health.input_dhw_temp_entity": "Temperatursensor Warmwasserspeicher",
     "health.input_external_heat_entity": "Kaminofen- oder Abgassensor",
-    "health.input_floor_return_temp_entity": "Rücklauftemperatursensor Fußbodenheizung",
+    "health.input_floor_return_temp_entity": "Rücklauftemperatursensor Fußboden- oder Heizkörperkreis",
+    "health.input_floor_return_temp_entity_floor": "Rücklauftemperatursensor Fußbodenheizung",
+    "health.input_floor_return_temp_entity_radiators": "Rücklauftemperatursensor Heizkörperkreis",
     "health.input_flow_meter_entity": "Wasserdurchflusssensor",
     "health.input_grid_fee_entity": "Live-Entgelt-Sensor",
     "health.input_heat_pump_backup_heater_entity": "Zuheizer für Raumheizung",
@@ -3715,15 +3724,20 @@ const PLACE_LABELS = {
   slab_shunt: "places.slab_shunt",
 };
 
-/** A place id as something a person can read; unknown ids stay as-is. */
-function placeLabel(id) {
+/** A place id as something a person can read; unknown ids stay as-is. A
+ * buffer the model does not run as a store (`topo.buffer.is_store` false) is
+ * named by that role, as its box is titled (R11 D12 G6). */
+function placeLabel(id, topo) {
+  if (id === "buffer_tank" && topo && topo.buffer && topo.buffer.is_store === false) {
+    return L("setup.box_system_water");
+  }
   return PLACE_LABELS[id] ? L(PLACE_LABELS[id]) : id;
 }
 
 /** "mixing_valve>lower_zone" as something a person can read. */
-function edgeLabel(name) {
+function edgeLabel(name, topo) {
   const [a, b] = String(name).split(">");
-  return `${placeLabel(a)} → ${placeLabel(b)}`;
+  return `${placeLabel(a, topo)} → ${placeLabel(b, topo)}`;
 }
 
 // The options page each place's inputs are configured on, by place id, as the
@@ -4736,7 +4750,7 @@ function setupSvgHtml(topo, ctx) {
     // button that cannot say which step it opens says what it is for,
     // rather than "undefined".
     const page = SETUP_CONFIGURE_PAGE[b.place];
-    b.cfgPage = page ? L(page) : placeLabel(b.place);
+    b.cfgPage = page ? L(page) : placeLabel(b.place, topo);
     const cfgW = inner - 2 * SETUP_CHIP_PAD;
     b.cfgLines = wrapText(b.cfgPage, cfgW, cfgW, 3, 11);
     b.cfgH = SETUP_CHIP_H + SETUP_CHIP_LINE * (b.cfgLines.length - 1);
@@ -4867,7 +4881,7 @@ function setupSvgHtml(topo, ctx) {
   const pipeKb = editing
     ? (edge) =>
         ` tabindex="0" role="button" aria-label="${esc(
-          L("setup.pipe_remove_aria", { label: edgeLabel(edge) })
+          L("setup.pipe_remove_aria", { label: edgeLabel(edge, topo) })
         )}"`
     : () => "";
   // The coil's pipe carries mains water, not heating water, so it is the one
@@ -11197,11 +11211,26 @@ function healthPillHtml(plan) {
  * holds the two equal). A key outside the table has no name here, so the
  * caller says "Input" and shows the entity id; never a name derived from the
  * key, which read as the user's own entity names beside it. */
-function healthInputLabel(key) {
-  const k = `health.input_${key}`;
+function healthInputLabel(key, topo) {
+  const k = HEALTH_INPUT_BY_ROLE[key] && HEALTH_INPUT_BY_ROLE[key](topo) || `health.input_${key}`;
   return STRINGS.en[k] !== undefined ? L(k) : null;
 }
 
+/** The inputs whose probe the setup description names by what it measures
+ * on this install. The floor-loop return probe sits on the lower zone's
+ * emitter loop, so the published lower answer (`zone_emitters`) names it, as
+ * the setup diagram's slot does; with no answer it keeps the options flow's
+ * own label, which names both loops. A buffer the model does not run as a
+ * store is the system's water, as its box and slot are titled. */
+const HEALTH_INPUT_BY_ROLE = {
+  buffer_tank_temp_entity: (topo) => (topo && topo.buffer && topo.buffer.is_store === false
+    ? "health.input_buffer_tank_temp_entity_system_water" : undefined),
+  floor_return_temp_entity: (topo) => ({
+    floor: "health.input_floor_return_temp_entity_floor",
+    radiators: "health.input_floor_return_temp_entity_radiators",
+  })[((topo && topo.zone_emitters) || {}).lower_zone],
+};
+
 /** Whether a setup slot has an entity: from the topology the card reads, or
  * from an input the Input Problem sensor ages. One predicate for the
  * checklist and the model block. */
@@ -11227,7 +11256,7 @@ function healthInputsHtml(plan) {
   const pill = (tone, text) => `<span class="status-pill tone-${tone}">${esc(text)}</span>`;
   // A key the table does not name says "Input" and leads with its entity id.
   const row = (key, entityId, tone, parts, word) => {
-    const label = healthInputLabel(key);
+    const label = healthInputLabel(key, topo);
     return healthRow(` data-health-input="${esc(key)}" data-tone="${tone}"`, label || L("health.input_other"),
       [label ? "" : entityId, ...parts].filter(Boolean).join(" · "), pill(tone, word));
   };
@@ -11235,7 +11264,7 @@ function healthInputsHtml(plan) {
     const word = p.problem === "stale" ? L("health.stale")
       : L(`health.p_${p.problem}`) === `health.p_${p.problem}` ? String(p.problem) : L(`health.p_${p.problem}`);
     const age = Number(p.age_minutes), limit = Number(p.max_age_minutes);
-    return row(p.input, p.entity_id, "warn", [healthInputLabel(p.input) ? p.entity_id : "",
+    return row(p.input, p.entity_id, "warn", [healthInputLabel(p.input, topo) ? p.entity_id : "",
       Number.isFinite(age) && p.age_minutes !== null ? L("health.ago", { age: fmtMinutes(age) }) : L("health.no_age"),
       Number.isFinite(limit) && p.max_age_minutes !== null ? L("health.limit", { limit: fmtMinutes(limit) }) : ""], word);
   });
diff --git a/dev/README.md b/dev/README.md
index 435a35b391..4539a5cb8c 100644
--- a/dev/README.md
+++ b/dev/README.md
@@ -331,6 +331,7 @@ flowchart TB
     jobs -->|"runs"| docs
     jobs -->|"runs"| rq
     jobs -->|"runs"| opr
+    jobs -->|"runs"| post
     docs -->|"runs"| page
     docs -->|"writes"| sdoc
     rq -->|"runs"| redit
@@ -385,6 +386,7 @@ cites any file but that script.
 | beat_jobs.py | runs | state_docs.py | `tools/audit/seat/beat_jobs.py`: `"tools/audit/seat/state_docs.py", "--push"` |
 | beat_jobs.py | runs | roster_queue.py | `tools/audit/seat/beat_jobs.py`: `"tools/audit/seat/roster_queue.py", "pass"` |
 | beat_jobs.py | runs | open_pr.sh | `tools/audit/seat/beat_jobs.py`: `"tools/audit/seat/open_driver.py", "--board"` |
+| beat_jobs.py | runs | postmerge.py | `tools/audit/seat/beat_jobs.py`: `"tools/audit/seat/postmerge.py", "drain"` |
 | state_docs.py | runs | plan_page.py | `tools/audit/seat/state_docs.py`: `str(SEAT / "plan_page.py")` |
 | state_docs.py | writes | state documents and plan page | `tools/audit/seat/state_docs.py`: `f"{commit}:refs/heads/{state_ref}"` |
 | roster_queue.py | runs | roster_edit.py | `tools/audit/seat/roster_queue.py`: `"--lint-cwd", a.lint_clone, "--push"]` |
@@ -395,7 +397,7 @@ cites any file but that script.
 | merge_train.py | writes | main | `tools/audit/seat/merge_train.py`: `"--merge", "--match-head-commit"` |
 | merge_train.py | writes | train-hold ref | `tools/audit/seat/merge_train.py`: `git/refs/heads/train-hold` |
 | merge_train.py | writes | pull request | `tools/audit/seat/merge_train.py`: `["gh", "pr", "ready", str(pr), "--repo", t.repo]` |
-| merge_train.py | runs | postmerge.py | `tools/audit/seat/merge_train.py`: `tool("postmerge"), str(pr), "--repo"` |
+| merge_train.py | runs | postmerge.py | `tools/audit/seat/merge_train.py`: `"--queue-state", q, "--defer"` |
 | postmerge.py | runs | roster_sync.py | `tools/audit/seat/postmerge.py`: `/roster_sync.py", "--repo", repo, "--apply"` |
 | postmerge.py | writes | obligations ledger | `tools/audit/seat/postmerge.py`: `"open", "postmerge-owed"` |
 | roster_sync.py | runs | roster_edit.py | `tools/audit/seat/roster_sync.py`: `roster_edit.write_roster(` |
@@ -487,8 +489,10 @@ The parts, one by one:
   run is live it creates and refreshes the `train-hold` ref and deletes it
   on release, and the record beat in `.github/workflows/nightly.yml` skips
   while that ref's commit is under an hour old.
-  After each merge it runs `tools/audit/seat/postmerge.py`, which opens
-  `postmerge-owed` for a step that failed.
+  After each merge it spools the merge with `tools/audit/seat/postmerge.py
+  --defer` and starts a detached `postmerge.py drain`, which opens
+  `postmerge-owed` for a step that failed; the `postmerge-drain` job is its
+  backstop.
 - **The relay's hold list** is a file under the state directory, one pull
   request number per line. No script writes it; the relay's header says
   only the orchestrator does.
@@ -497,8 +501,9 @@ The parts, one by one:
   the relay's carry fold each call. `tools/audit/seat/roster_queue.py`,
   the `roster-drain` job, drains queued edits into it, and
   `tools/audit/seat/roster_sync.py`, run by `tools/audit/seat/postmerge.py`
-  after a merge, derives a group's stage from its pull request's state. No
-  beat job runs `tools/audit/seat/roster_sync.py`.
+  after a merge (once per drain pass under the roster writer lease),
+  derives a group's stage from its pull request's state. The only beat job
+  that reaches it is `postmerge-drain`, through that drain.
 - **The plan model** is `tools/plan/replan.py`. The `plan-beat` job runs it,
   then `tools/audit/seat/state_docs.py`, which renders the state documents,
   runs `tools/audit/seat/plan_page.py` for the plan page and pushes both in
diff --git a/dev/audit/harnesses/r11_d0_solver_basins.py b/dev/audit/harnesses/r11_d0_solver_basins.py
new file mode 100644
index 0000000000..9e1a688582
--- /dev/null
+++ b/dev/audit/harnesses/r11_d0_solver_basins.py
@@ -0,0 +1,211 @@
+#!/usr/bin/env python3
+"""R11-D0-SOLVER-BASINS (D0-s1-01): which seed of the DHW path's first space multi-start wins, and can a cheaper descent reach it.
+
+Records the first ``optimizer._multi_start_minimize`` call that carries
+``args`` (the DHW path's ``_solve_space`` multi-start) on each cell, with its
+objective, bounds, candidates and the reference thermostat's schedule, then
+drives that same callable. Because the solve memo is evaluation-only, a seed
+set's result is the minimum over its seeds refined alone, so a per-seed
+refinement says which set holds the winning basin.
+
+  probe   every production candidate (prodN), the clipped reference (ref),
+          the reference-energy price-ranked seeds at 1.0x, 0.35x and 0.2x
+          (refrankF: the thermostat-anchored seeds the space-only path has
+          and the DHW path lacks) and the guess-energy 0.2x seed (guessdeep),
+          each refined alone through production's ``_multi_start_minimize``.
+          One CELL line (prod = the shipped first-call objective) and one
+          seed line per seed: refined objective and d = refined - prod.
+  screen  truncated-descent screening: every probe seed K L-BFGS-B
+          iterations (K in 5, 10, 20), then the top 3 or 5 by short value
+          refined in full. d < 0 at every K on a cell is a screen that finds
+          the winning basin; cpu is the screen plus the refinement.
+  conv    iterated polish: each production seed and the two thermostat
+          seeds through six successive ``_lbfgsb_run`` restarts, printing the
+          objective after each and the first and last stop message.
+
+Cells: winter_typical and winter_moderate (the finder's two-zone cells),
+flat two-zone (the null control: no thermostat seed should beat the shipped
+plan where the prices hold no arbitrage), flat-48h, combi, priced-stops,
+wood-coil and wood-coil-unsensed (the other DHW arms the seed set serves).
+
+    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_d0_solver_basins.py probe [cell ...]
+    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_d0_solver_basins.py screen [cell ...]
+    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_d0_solver_basins.py conv cell [cell ...]
+
+Count key: the call's own objective at the x production returns, never an
+input attribute. Values are BLAS-dependent floats: run under
+``tools/audit/seat/cloud-setup.sh`` (OPENBLAS_CORETYPE pinned) and compare
+runs from one kernel class. cpu figures are process seconds on a shared box.
+Writes nothing.
+"""
+def repo_root(start):
+    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
+    from pathlib import Path
+    here = Path(start).resolve()
+    if here.is_file():
+        here = here.parent
+    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
+    for cand in (here, *here.parents):
+        if (cand / marker).is_file():
+            return cand
+    raise RuntimeError(f"no repository root above {start}")
+
+import os
+import sys
+import time
+from unittest import mock
+
+ROOT = repo_root(__file__)
+sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "custom_components")]
+
+import numpy as np  # noqa: E402
+
+import golden  # noqa: E402
+from profiles import DT, solve_inputs  # noqa: E402
+import heatpump_optimizer.optimizer as m  # noqa: E402
+
+REAL = m._multi_start_minimize
+WOOD = dict(golden.SCENARIOS["wood_coil"])
+CELLS = {
+    "winter_typical": dict(two_zone=True, price_profile="winter_typical"),
+    "winter_moderate": dict(two_zone=True, price_profile="winter_moderate"),
+    "flat": dict(two_zone=True, price_profile="flat"),
+    "flat-48h": dict(price_profile="flat", hours=48),
+    "combi": dict(config_overrides={
+        "mixing_valve_mode": "smart_write", "buffer_tank_volume": 504.0,
+        "dhw_combi_tank_enabled": True, "combi_potable_volume_l": 40.0}),
+    "priced-stops": dict(two_zone=True, opt_overrides={
+        "cycling_cost": 0.5, "duty_switch_stop_probability": (0.3, 0.3),
+        "duty_switch_off_seconds": (600.0, 600.0)}),
+    "wood-coil": WOOD,
+    "wood-coil-unsensed": dict(WOOD, state_overrides=dict(
+        WOOD["state_overrides"], wood_tank_temperature=None)),
+}
+
+
+def record(spec):
+    """Solve one cell, keeping the first multi-start call that has ``args``."""
+    s = golden.make(dhw=True, **spec)
+    o = s["optimizer"]
+    first = {}
+    real_base = o._compute_baseline_power
+
+    def rec_ms(objective, candidates, bounds, *a, **kw):
+        t = time.process_time()
+        res = REAL(objective, candidates, bounds, *a, **kw)
+        if "objective" not in first and kw.get("args"):
+            first.update(objective=objective, candidates=list(candidates), bounds=bounds,
+                         kw=dict(kw), x=np.asarray(res.x, float), cpu=time.process_time() - t)
+        return res
+
+    def rec_base(*a, **kw):
+        out = real_base(*a, **kw)
+        first.setdefault("reference", np.asarray(out[0], float))
+        return out
+
+    t0 = time.process_time()
+    with mock.patch.object(m, "_multi_start_minimize", rec_ms), \
+            mock.patch.object(o, "_compute_baseline_power", rec_base):
+        o.optimize(inputs=solve_inputs(
+            initial_state=s["state"], prices=s["prices"], outdoor_temps=s["outdoor"],
+            wind_speeds=s["wind"], precipitation=s["rain"], solar_radiation=s["solar"],
+            start_time=golden.START))
+    first["solve_cpu"] = time.process_time() - t0
+    first["prices"] = s["prices"]
+    first["p_max"] = o.model.params.max_electrical_power
+    return first
+
+
+def seeds_of(f, fractions):
+    """Production's candidates, then the reference- and guess-anchored seeds."""
+    lo, hi = (np.array(b, float) for b in zip(*f["bounds"]))
+    p = f["prices"][:len(lo)]
+    seeds = {f"prod{i}": c for i, c in enumerate(f["candidates"])}
+    if "reference" in f:
+        ref = f["reference"][:len(lo)]
+        e = float(np.sum(np.minimum(ref, hi)) * DT)
+        if 1.0 in fractions:
+            seeds["ref"] = np.clip(ref, lo, hi)
+        for fr in fractions:
+            seeds[f"refrank{fr}"] = np.clip(m._price_ranked_start(p, e * fr, f["p_max"], DT), lo, hi)
+    if 1.0 in fractions:
+        gk = float(np.sum(f["candidates"][0]) * DT)
+        seeds["guessdeep"] = np.clip(m._price_ranked_start(
+            p, gk * m._DEEP_LOW_ENERGY_START_FRACTION, f["p_max"], DT), lo, hi)
+    return seeds
+
+
+FULL = (1.0, m._LOW_ENERGY_START_FRACTION, m._DEEP_LOW_ENERGY_START_FRACTION)
+
+
+def probe(name):
+    f = record(CELLS[name])
+    obj, args = f["objective"], f["kw"]["args"]
+    prod = float(obj(f["x"], *args))
+    print(f"CELL {name} prod={prod:.6f} ncand={len(f['candidates'])} "
+          f"first_cpu={f['cpu']:.2f}s solve_cpu={f['solve_cpu']:.2f}s", flush=True)
+    for k, c in seeds_of(f, FULL).items():
+        t = time.process_time()
+        r = REAL(obj, [c], f["bounds"], **f["kw"])
+        v = float(obj(np.asarray(r.x, float), *args))
+        print(f"  seed {k:14s} start={float(obj(c, *args)):12.4f} refined={v:.6f} "
+              f"d={v - prod:+.6f} cpu={time.process_time() - t:.2f}s", flush=True)
+
+
+def screen(name):
+    f = record(CELLS[name])
+    kw = f["kw"]
+    obj, args = f["objective"], kw["args"]
+    prod = float(obj(f["x"], *args))
+    seeds = seeds_of(f, FULL)
+    print(f"CELL {name} prod={prod:.6f} first_cpu={f['cpu']:.2f} maxiter={kw.get('maxiter')}", flush=True)
+    for K in (5, 10, 20):
+        t = time.process_time()
+        short = {}
+        for k, c in seeds.items():
+            r = m._lbfgsb_run(obj, kw.get("batch_objective"), c, f["bounds"], args, K)
+            short[k] = (float(obj(r.x, *args)), np.asarray(r.x, float))
+        tshort = time.process_time() - t
+        order = sorted(short, key=lambda k: short[k][0])
+        for keep in (3, 5):
+            t = time.process_time()
+            res = REAL(obj, [short[k][1] for k in order[:keep]], f["bounds"], **kw)
+            v = float(obj(res.x, *args))
+            print(f"  K={K:2d} keep={keep} top={order[:keep]} result={v:.6f} d={v - prod:+.6f} "
+                  f"cpu={tshort + time.process_time() - t:.2f}", flush=True)
+
+
+def conv(name):
+    f = record(CELLS[name])
+    kw = f["kw"]
+    obj, args = f["objective"], kw["args"]
+    lo, hi = (np.array(b, float) for b in zip(*f["bounds"]))
+    seeds = seeds_of(f, (m._LOW_ENERGY_START_FRACTION, m._DEEP_LOW_ENERGY_START_FRACTION))
+    print(f"CELL {name} n={len(lo)} maxiter={kw.get('maxiter')}", flush=True)
+    for k, c in seeds.items():
+        x, vals, info = c, [], []
+        for _ in range(6):
+            r = m._lbfgsb_run(obj, kw.get("batch_objective"), x, f["bounds"], args, kw.get("maxiter", 300))
+            x = np.asarray(r.x, float)
+            vals.append(float(obj(x, *args)))
+            info.append(f"{r.nit}/{str(r.message)[:22]}")
+        interior = int(np.sum((x > lo + 1e-6) & (x < hi - 1e-6)))
+        print(f"  {k:12s} " + " ".join(f"{v:.4f}" for v in vals)
+              + f" interior={interior} | {info[0]} | {info[-1]}", flush=True)
+
+
+def main(argv):
+    if not argv or argv[0] not in ("probe", "screen", "conv"):
+        sys.exit(__doc__)
+    cmd, cells = argv[0], argv[1:]
+    if cmd == "conv" and not cells:
+        sys.exit("conv needs at least one cell: " + ", ".join(CELLS))
+    for name in cells or list(CELLS):
+        if name not in CELLS:
+            sys.exit(f"unknown cell {name!r}: " + ", ".join(CELLS))
+        {"probe": probe, "screen": screen, "conv": conv}[cmd](name)
+
+
+if __name__ == "__main__":
+    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
+    main(sys.argv[1:])
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index 9ecd88915a..371a34f935 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -155,7 +155,7 @@
  {
   "id": "C18",
   "source": "README.md + docs/configuration.md",
-  "claim": "set_thermal_parameters takes 31 fields",
+  "claim": "set_thermal_parameters takes 31 model fields plus entry_id",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
   "result": "documented=31 measured=31",
   "verdict": "true",
@@ -173,9 +173,9 @@
  {
   "id": "C20",
   "source": "docs/configuration.md",
-  "claim": "eleven services accept an optional entry_id",
+  "claim": "twelve services accept an optional entry_id",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented=11 measured=11",
+  "result": "documented=12 measured=12",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index e9fb801b3c..81e3465ceb 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -21,9 +21,9 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C15 | `README.md:## Services` | 16 services are registered under the heatpump_optimizer domain | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=16 measured=16 | **true** |  |
 | C16 | `docs/configuration.md:## Services` | 16 services are registered | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=16 measured=16 | **true** |  |
 | C17 | `README.md:## Services` | the Services table names exactly services.yaml's keys | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan'] measured=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan'] | **true** |  |
-| C18 | `README.md + docs/configuration.md` | set_thermal_parameters takes 31 fields | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=31 measured=31 | **true** |  |
+| C18 | `README.md + docs/configuration.md` | set_thermal_parameters takes 31 model fields plus entry_id | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=31 measured=31 | **true** |  |
 | C19 | `docs/configuration.md` | simulate_plan takes 19 optional fields | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=19 measured=19 | **true** |  |
-| C20 | `docs/configuration.md` | eleven services accept an optional entry_id | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=11 measured=11 | **true** |  |
+| C20 | `docs/configuration.md` | twelve services accept an optional entry_id | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=12 measured=12 | **true** |  |
 | C21 | `services.yaml` | services.yaml documents exactly the fields each voluptuous schema accepts | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | symmetric differences={}, catalogue gap=[] | **true** |  |
 | C22 | `services.yaml` | every services.yaml `example` payload passes its own service schema | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | services with examples=10, failures=[] | **true** |  |
 | C23 | `README.md:## Services` | the Returns column is each service's registered SupportsResponse (— = none, Always = ONLY, Optional = OPTIONAL) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented={'run_optimization': '—', 'set_away': '—', 'set_mode': '—', 'set_boost': '—', 'set_thermal_parameters': '—', 'simulate_plan': 'Always', 'apply_schedule': 'Optional', 'apply_manual_plan': 'Optional', 'clear_manual_plan': 'Optional', 'restore_learned_snapshot': 'Optional', 'reset_heat_loss_learners': 'Optional', 'factory_reset': 'Optional', 'diagnose_interval': 'Optional', 'debug_collect': 'Optional', 'assign_entity': 'Optional', 'apply_topology': 'Optional'}, registered={'run_optimization': 'none', 'set_mode': 'none', 'set_away': 'none', 'set_boost': 'none', 'set_thermal_parameters': 'none', 'simulate_plan': 'only', 'apply_schedule': 'optional', 'assign_entity': 'optional', 'apply_topology': 'optional', 'apply_manual_plan': 'optional', 'clear_manual_plan': 'optional', 'restore_learned_snapshot': 'optional', 'reset_heat_loss_learners': 'optional', 'factory_reset': 'optional', 'diagnose_interval': 'optional', 'debug_collect': 'optional'}, mismatches=[] | **true** |  |
diff --git a/dev/audit/rounds/round4/D6/claims.py b/dev/audit/rounds/round4/D6/claims.py
index 4d927d80fa..867fd119be 100644
--- a/dev/audit/rounds/round4/D6/claims.py
+++ b/dev/audit/rounds/round4/D6/claims.py
@@ -469,8 +469,9 @@ eq("C17", "README.md:## Services", "the Services table names exactly services.ya
    sorted(m.group(1) for m in re.finditer(r"^\| `([a-z_]+)` \|",
           re.search(r"^## Services\n(.*?)(?=^## )", README, re.M | re.S).group(1), re.M)),
    sorted(SERVICES_YAML))
-eq("C18", "README.md + docs/configuration.md", "set_thermal_parameters takes 31 fields",
-   CMD, 31, len(schema_keys(SCHEMAS["set_thermal_parameters"])))
+eq("C18", "README.md + docs/configuration.md",
+   "set_thermal_parameters takes 31 model fields plus entry_id",
+   CMD, 31, len(schema_keys(SCHEMAS["set_thermal_parameters"]) - {"entry_id"}))
 eq("C19", "docs/configuration.md", "simulate_plan takes 19 optional fields", CMD,
    19, len(schema_keys(SCHEMAS["simulate_plan"])))
 # Same shape as C28: the documented side is the sentence, not a literal 7
diff --git a/dev/programme/delivery/4136.md b/dev/programme/delivery/4136.md
index 754d526a21..64cc220363 100644
--- a/dev/programme/delivery/4136.md
+++ b/dev/programme/delivery/4136.md
@@ -1 +1 @@
-- [#4136](https://github.com/tvofi/heatpump_optimizer/pull/4136) — **open**, R11 D12 no-indoor learners (R11-D12-no-indoor-learners)
+- [#4136](https://github.com/tvofi/heatpump_optimizer/pull/4136) — **merged `02e8a1e`**, R11 D12 no-indoor learners.
diff --git a/dev/programme/delivery/4146.md b/dev/programme/delivery/4146.md
new file mode 100644
index 0000000000..854f49ca2f
--- /dev/null
+++ b/dev/programme/delivery/4146.md
@@ -0,0 +1 @@
+- [#4146](https://github.com/tvofi/heatpump_optimizer/pull/4146) — **open**, R11-MUTPIN-topology: pin the topology.py survivors (R11-MUTPIN-topology)
diff --git a/dev/programme/delivery/4161.md b/dev/programme/delivery/4161.md
index b05643936c..fcc6d3f258 100644
--- a/dev/programme/delivery/4161.md
+++ b/dev/programme/delivery/4161.md
@@ -1 +1 @@
-- [#4161](https://github.com/tvofi/heatpump_optimizer/pull/4161) — **open**, R11-MUTPIN-narrative: pin the narrative mutation survivors (R11-MUTPIN-narrative)
+- [#4161](https://github.com/tvofi/heatpump_optimizer/pull/4161) — **merged `8b023e8`**, R11-MUTPIN-narrative: pin the narrative mutation survivors.
diff --git a/dev/programme/delivery/4162.md b/dev/programme/delivery/4162.md
index 6776719c9d..c6493a7cd6 100644
--- a/dev/programme/delivery/4162.md
+++ b/dev/programme/delivery/4162.md
@@ -1 +1 @@
-- [#4162](https://github.com/tvofi/heatpump_optimizer/pull/4162) — **open**, R11-MUTPIN-manual-plan: pin the manual_plan mutation survivors (R11-MUTPIN-manual-plan)
+- [#4162](https://github.com/tvofi/heatpump_optimizer/pull/4162) — **merged `1f49ccb`**, R11-MUTPIN-manual-plan: pin the manual_plan mutation survivors.
diff --git a/dev/programme/delivery/4169.md b/dev/programme/delivery/4169.md
index f3add046af..102773f8b2 100644
--- a/dev/programme/delivery/4169.md
+++ b/dev/programme/delivery/4169.md
@@ -1 +1 @@
-- [#4169](https://github.com/tvofi/heatpump_optimizer/pull/4169) — **open**, Floor the card's charge slots on the re-intake seeds (R11-REINTAKE-card-slot-floor)
+- [#4169](https://github.com/tvofi/heatpump_optimizer/pull/4169) — **merged `14c9247`**, Floor the card's charge slots on the re-intake seeds.
diff --git a/dev/programme/delivery/4170.md b/dev/programme/delivery/4170.md
index 7050d51615..0cb1aefae1 100644
--- a/dev/programme/delivery/4170.md
+++ b/dev/programme/delivery/4170.md
@@ -1 +1 @@
-- [#4170](https://github.com/tvofi/heatpump_optimizer/pull/4170) — **open**, Move the store's cell loaders into their own seam (R11-SEAM-store-cells-loaders)
+- [#4170](https://github.com/tvofi/heatpump_optimizer/pull/4170) — **merged `f2a3169`**, Move the store's cell loaders into their own seam.
diff --git a/dev/programme/delivery/4174.md b/dev/programme/delivery/4174.md
index e7ce49a451..d8bf4baf87 100644
--- a/dev/programme/delivery/4174.md
+++ b/dev/programme/delivery/4174.md
@@ -1 +1 @@
-- [#4174](https://github.com/tvofi/heatpump_optimizer/pull/4174) — **open**, Anchor DHW-path space solve seeds on thermostat demand (R11-REINTAKE-dhw-seeds)
+- [#4174](https://github.com/tvofi/heatpump_optimizer/pull/4174) — **merged `b1c63d0`**, Anchor DHW-path space solve seeds on thermostat demand.
diff --git a/dev/programme/delivery/4178.md b/dev/programme/delivery/4178.md
new file mode 100644
index 0000000000..de875cbb81
--- /dev/null
+++ b/dev/programme/delivery/4178.md
@@ -0,0 +1 @@
+- [#4178](https://github.com/tvofi/heatpump_optimizer/pull/4178) — **open**, R11-TRAIN-THROUGHPUT p1: post-merge bookkeeping off the merge path (spool and drain), proof push before pre-approval (R11-TRAIN-THROUGHPUT)
diff --git a/dev/programme/delivery/4180.md b/dev/programme/delivery/4180.md
index f562e6965e..1c7d1bd10b 100644
--- a/dev/programme/delivery/4180.md
+++ b/dev/programme/delivery/4180.md
@@ -1 +1 @@
-- [#4180](https://github.com/tvofi/heatpump_optimizer/pull/4180) — **open**, R11-OUTSIDE-RUNS-RESIDUE: a cheaper runs commit stage, and the carries it leaves (R11-OUTSIDE-RUNS-RESIDUE)
+- [#4180](https://github.com/tvofi/heatpump_optimizer/pull/4180) — **merged `436c55a`**, R11-OUTSIDE-RUNS-RESIDUE: a cheaper runs commit stage, and the carries it leaves.
diff --git a/dev/programme/delivery/4187.md b/dev/programme/delivery/4187.md
index 38cc64da33..fe9328fa1a 100644
--- a/dev/programme/delivery/4187.md
+++ b/dev/programme/delivery/4187.md
@@ -1 +1 @@
-- [#4187](https://github.com/tvofi/heatpump_optimizer/pull/4187) — **open**, R11-PROMPT-CACHE: r11 prompt cache (R11-PROMPT-CACHE)
+- [#4187](https://github.com/tvofi/heatpump_optimizer/pull/4187) — **merged `da79d96`**, R11-PROMPT-CACHE: r11 prompt cache.
diff --git a/dev/programme/delivery/4188.md b/dev/programme/delivery/4188.md
index 5055f1d1cf..78ffdab1c2 100644
--- a/dev/programme/delivery/4188.md
+++ b/dev/programme/delivery/4188.md
@@ -1 +1 @@
-- [#4188](https://github.com/tvofi/heatpump_optimizer/pull/4188) — **open**, R11-HOTFIX-CI-RATCHET-D09: r11 hotfix ci ratchet d09 (R11-HOTFIX-CI-RATCHET-D09)
+- [#4188](https://github.com/tvofi/heatpump_optimizer/pull/4188) — **merged `8ce7dae`**, R11-HOTFIX-CI-RATCHET-D09: r11 hotfix ci ratchet d09.
diff --git a/dev/programme/delivery/4189.md b/dev/programme/delivery/4189.md
index 841b85768d..134cd8c294 100644
--- a/dev/programme/delivery/4189.md
+++ b/dev/programme/delivery/4189.md
@@ -1 +1 @@
-- [#4189](https://github.com/tvofi/heatpump_optimizer/pull/4189) — **open**, R11-MUTPIN-optimizer: r11 mutpin optimizer (R11-MUTPIN-optimizer)
+- [#4189](https://github.com/tvofi/heatpump_optimizer/pull/4189) — **merged `d6da72a`**, R11-MUTPIN-optimizer: r11 mutpin optimizer.
diff --git a/dev/programme/delivery/4190.md b/dev/programme/delivery/4190.md
index e626092ae5..90b0976094 100644
--- a/dev/programme/delivery/4190.md
+++ b/dev/programme/delivery/4190.md
@@ -1 +1 @@
-- [#4190](https://github.com/tvofi/heatpump_optimizer/pull/4190) — **open**, R11-TOOLCHAIN-FRESHNESS (part 2): r11 toolchain freshness p2 (R11-TOOLCHAIN-FRESHNESS)
+- [#4190](https://github.com/tvofi/heatpump_optimizer/pull/4190) — **merged `584a1f9`**, R11-TOOLCHAIN-FRESHNESS (part 2): r11 toolchain freshness p2.
diff --git a/dev/programme/delivery/4191.md b/dev/programme/delivery/4191.md
index 8ca3407a12..139ac8c8cb 100644
--- a/dev/programme/delivery/4191.md
+++ b/dev/programme/delivery/4191.md
@@ -1 +1 @@
-- [#4191](https://github.com/tvofi/heatpump_optimizer/pull/4191) — **open**, R11-CI-RATE-BUDGET-P2: r11 ci rate budget p2 (R11-CI-RATE-BUDGET-P2)
+- [#4191](https://github.com/tvofi/heatpump_optimizer/pull/4191) — **merged `e9204b7`**, R11-CI-RATE-BUDGET-P2: r11 ci rate budget p2.
diff --git a/dev/programme/delivery/4194.md b/dev/programme/delivery/4194.md
new file mode 100644
index 0000000000..db523d2ad7
--- /dev/null
+++ b/dev/programme/delivery/4194.md
@@ -0,0 +1 @@
+- [#4194](https://github.com/tvofi/heatpump_optimizer/pull/4194) — **open**, R11-D12-apply-schedule-dhw (part 2): r11 d12 apply schedule dhw p2 (R11-D12-apply-schedule-dhw)
diff --git a/dev/programme/delivery/4196.md b/dev/programme/delivery/4196.md
new file mode 100644
index 0000000000..4d56288efb
--- /dev/null
+++ b/dev/programme/delivery/4196.md
@@ -0,0 +1 @@
+- [#4196](https://github.com/tvofi/heatpump_optimizer/pull/4196) — **open**, R11-SEAM-product-text: product text (R11-SEAM-product-text)
diff --git a/dev/programme/delivery/4197.md b/dev/programme/delivery/4197.md
new file mode 100644
index 0000000000..8dfef6e74d
--- /dev/null
+++ b/dev/programme/delivery/4197.md
@@ -0,0 +1 @@
+- [#4197](https://github.com/tvofi/heatpump_optimizer/pull/4197) — **open**, R11-D0-SOLVER-BASINS: r11 d0 solver basins (R11-D0-SOLVER-BASINS)
diff --git a/dev/programme/delivery/4198.md b/dev/programme/delivery/4198.md
new file mode 100644
index 0000000000..4fd018ce5d
--- /dev/null
+++ b/dev/programme/delivery/4198.md
@@ -0,0 +1 @@
+- [#4198](https://github.com/tvofi/heatpump_optimizer/pull/4198) — **open**, R11-D12-WOOD-MIX-PROBE-TEXT: r11 d12 wood mix probe text (R11-D12-WOOD-MIX-PROBE-TEXT)
diff --git a/dev/programme/delivery/4199.md b/dev/programme/delivery/4199.md
new file mode 100644
index 0000000000..815b2eb361
--- /dev/null
+++ b/dev/programme/delivery/4199.md
@@ -0,0 +1 @@
+- [#4199](https://github.com/tvofi/heatpump_optimizer/pull/4199) — **open**, R11-HOTFIX-CODESCAN-CARRIED: codescan_wait reads an earlier-attempt codeql job as carried over (R11-HOTFIX-CODESCAN-CARRIED)
diff --git a/dev/programme/delivery/4204.md b/dev/programme/delivery/4204.md
new file mode 100644
index 0000000000..ddc38ee2a7
--- /dev/null
+++ b/dev/programme/delivery/4204.md
@@ -0,0 +1 @@
+- [#4204](https://github.com/tvofi/heatpump_optimizer/pull/4204) — **open**, record: delivery rows (autofix)
diff --git a/docs/configuration.md b/docs/configuration.md
index eaa806ec9d..2cedf55483 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -89,7 +89,7 @@ Every picker on this second screen is optional; skip any you do not have. Withou
 | Solar radiation sensor | none | Irradiance in W/m², the sun on the house now, which the learners read. The plan's later steps take the sun from the weather forecast; the sensor's reading stands in for the whole horizon only when no forecast is available. |
 | Solar irradiance source | Weather entity | `Weather entity` reads irradiance from your weather integration, which often does not publish any. `Open-Meteo` fetches a free forecast for the location below; no account needed. |
 | Solar irradiance location | your Home Assistant home location | The coordinate Open-Meteo is asked about. Only used when the source is Open-Meteo. |
-| Floor heating return temperature sensor | none | Water coming back from the floor loops. Used to gauge how much heat the slab is holding. |
+| Floor or radiator loop return temperature sensor | none | Water coming back from the floor loops (on a lower floor heated by radiators, from the radiator loop). Used to gauge how much heat that loop is holding. |
 | Lower floor temperature sensor | none | Two-zone houses only. Without it the lower zone is modelled from the main room sensor and labelled as modelled on the plan chart; a repair notice says so. |
 | Hot water tank temperature sensor | none | Recommended. Lets a manual hot-water boost reset the anti-legionella timer, and unlocks the learned draw quantiles. Without one, a disinfection cycle the plan commands resets the countdown but is recorded as an *attempt* rather than a verified cycle, and a note in Repairs says the cycle cannot be verified. |
 | Buffer tank temperature sensor | none | When set, the tank's cooling rate is learned instead of assumed. |
@@ -626,7 +626,7 @@ are on **Power and solar sensors**; mode / defrost / online / fault are on
 | Outdoor temperature sensor | the setup value | a temperature sensor | As on Optional sensors. |
 | Hot water tank temperature sensor | the setup value | a temperature sensor | As on Optional sensors. |
 | Buffer tank temperature sensor | the setup value | a temperature sensor | As on Optional sensors. |
-| Floor heating return temperature sensor | the setup value | a temperature sensor | As on Optional sensors. |
+| Floor or radiator loop return temperature sensor | the setup value | a temperature sensor | As on Optional sensors. |
 | Lower floor temperature sensor | the setup value | a temperature sensor | As on Optional sensors. Two-zone houses only. |
 | Heat pump on/off switch | the setup value | a `switch` | As on Optional sensors. |
 | Space-heating set-point entity | none | `number` / `input_number` / `climate` | Optional. Used to notice when the entity cannot be read. Written only with **Pump duty control** at Control, and then with the plan's own number, or during a space boost or Boost mode on a flow or return set-point the entity's own maximum (see below), never a recommended optimum. |
@@ -687,10 +687,10 @@ are on **Power and solar sensors**; mode / defrost / online / fault are on
 **The return slot is the pump loop's return, not necessarily the floor's.**
 If the pump feeds your floor loops directly, with no buffer tank and no mixing
 valve in between, the two are the same water and the same sensor may go in both
-this field and *Floor heating return temperature sensor* on the sensors page. Behind a buffer
+this field and *Floor or radiator loop return temperature sensor* on the sensors page. Behind a buffer
 tank or a mixing valve they are **different water**: the pump's return comes
 back from the tank, the floor's from the slab, and they can differ by ten
-degrees or more. *Floor heating return temperature sensor* is what the optimizer estimates
+degrees or more. *Floor or radiator loop return temperature sensor* is what the optimizer estimates
 your slab temperature from, so filling it with the pump's return on such a
 system tells it the slab is far hotter or colder than it is, and it will
 under- or over-heat the lower floor accordingly.
@@ -1484,16 +1484,15 @@ feeding the buffer tank — its heat is folded in rather than stored separately.
 
 ## Services
 
-16 services are registered under the `heatpump_optimizer` domain. The eleven
+16 services are registered under the `heatpump_optimizer` domain. The twelve
 that act on a specific config entry also accept an `entry_id`: optional on
-ten, where omitting it applies the call to every loaded entry, which is what a
-single-heat-pump install wants, and required on `factory_reset`. Of those eleven,
-`assign_entity`, `apply_topology`, `apply_schedule`, `debug_collect` and
-`factory_reset` write configuration back into the entry —
+eleven, where omitting it applies the call to every loaded entry, which is what a
+single-heat-pump install wants, and required on `factory_reset`. Of those twelve,
+`assign_entity`, `apply_topology`, `apply_schedule`, `debug_collect`,
+`factory_reset` and `set_thermal_parameters` write configuration back into the entry —
 `debug_collect`'s start turns the collection option on, which reloads the
 entry — and the other six act on the running coordinator. `run_optimization`,
-`set_away`, `set_mode`, `set_thermal_parameters` and `simulate_plan` always act
-on every loaded entry.
+`set_away`, `set_mode` and `simulate_plan` always act on every loaded entry.
 
 Eight services need an administrator: `set_thermal_parameters`,
 `apply_schedule`, `apply_topology`, `assign_entity`, `factory_reset`,
@@ -1513,7 +1512,7 @@ or is not loaded — fails with a validation error rather than doing nothing.
 | `run_optimization` | none | — |
 | `set_away` | `active`, `return_time` (at least one required) | — |
 | `set_mode` | `mode` (required) | — |
-| `set_thermal_parameters` | 31 optional model fields | — |
+| `set_thermal_parameters` | 31 optional model fields + `entry_id` | — |
 | `simulate_plan` | 19 optional comfort, wood and quiet-window fields | always |
 | `apply_schedule` | 10 optional schedule fields + `entry_id` | optional |
 | `assign_entity` | `key`, `entity_id` (both required) + `manual_setpoint`, `entry_id` | optional |
@@ -1558,8 +1557,9 @@ heating, cooling and hot water for `duration` minutes, `extend` adds to it and
 `active` false clears it, as the card's block panel does; a single channel's
 block takes no length and is its switch's two hours.
 
-**`set_thermal_parameters`** writes model parameters at runtime. All 31 fields
-are optional and anything omitted is left alone. Unparseable `dhw_windows`
+**`set_thermal_parameters`** writes model parameters at runtime. All 31 model
+fields are optional and anything omitted is left alone; `entry_id` names the
+entry, and omitting it applies the call to every loaded entry. Unparseable `dhw_windows`
 frames are rejected — the call refuses rather than silently keeping the old
 windows. On an entry with no hot water, `dhw_windows` and `dhw_tank_volume`
 are validated but not stored, so the call never switches hot water on; that is
diff --git a/tests/card.mjs b/tests/card.mjs
index 8f109db723..2e5a797ca4 100644
--- a/tests/card.mjs
+++ b/tests/card.mjs
@@ -6064,6 +6064,57 @@ const restartStates = (patch = {}) => {
       setupPage({ ...base, zone_emitters: { upper_zone: null, lower_zone: null } }));
 }
 
+// --- Scenario: the health page and the layout editor name a probe and a
+// place by what the setup description publishes (R11-SEAM-product-text). The
+// floor-loop return probe is named by the lower answer (`zone_emitters`), as
+// the diagram's slot is; a buffer the model does not run as a store is the
+// system's water, as its box is titled. Null control: no answer, or a store,
+// reads the options flow's label and the place's own name.
+{
+  const healthInputLabel = fn("healthInputLabel");
+  const placeLabel = fn("placeLabel");
+  const edgeLabel = fn("edgeLabel");
+  const STR = fn("STRINGS");
+  const key = "floor_return_temp_entity";
+  const rows = [];
+  for (const lower of ["floor", "radiators", null, "steam"]) {
+    for (const topo of [{ zone_emitters: { upper_zone: null, lower_zone: lower } }, null]) {
+      const want = topo && lower === "radiators" ? "Radiator loop return temperature sensor"
+        : topo && lower === "floor" ? "Floor heating return temperature sensor"
+          : STR.en[`health.input_${key}`];
+      const got = healthInputLabel(key, topo);
+      if (got !== want) rows.push(`${lower}/${!!topo}: ${got}`);
+    }
+  }
+  check("the floor-loop return probe's health label is named by the lower answer (8 rows)",
+    rows.length === 0, rows.join("; "));
+  check("an input the role table does not name keeps its own label",
+    healthInputLabel("buffer_tank_temp_entity", { zone_emitters: { lower_zone: "radiators" } })
+      === STR.en["health.input_buffer_tank_temp_entity"]);
+  const sysTopo = { buffer: { volume_l: 35, is_store: false, max_temp: 70 } };
+  check("a buffer that is not a store names its probe the system water on the health page; a store keeps the options flow's label",
+    healthInputLabel("buffer_tank_temp_entity", sysTopo) === "System water temperature sensor"
+      && healthInputLabel("buffer_tank_temp_entity", { buffer: { ...sysTopo.buffer, is_store: true } })
+        === STR.en["health.input_buffer_tank_temp_entity"]
+      && healthInputLabel("buffer_tank_temp_entity", null) === STR.en["health.input_buffer_tank_temp_entity"],
+    healthInputLabel("buffer_tank_temp_entity", sysTopo));
+  const variants = ["health.input_floor_return_temp_entity_floor",
+    "health.input_floor_return_temp_entity_radiators",
+    "health.input_buffer_tank_temp_entity_system_water"];
+  check("each role label exists in every language the card carries",
+    Object.keys(STR).every((lang) => variants.every((k) => typeof STR[lang][k] === "string")),
+    Object.keys(STR).join(","));
+  const sys = { buffer: { volume_l: 35, is_store: false, max_temp: 70 } };
+  const store = { buffer: { volume_l: 750, is_store: true, max_temp: 70 } };
+  check("a buffer that is not a store is named the system water in the layout editor",
+    placeLabel("buffer_tank", sys) === STR.en["setup.box_system_water"]
+      && edgeLabel("heat_pump>buffer_tank", sys) === `Heat pump → ${STR.en["setup.box_system_water"]}`,
+    edgeLabel("heat_pump>buffer_tank", sys));
+  check("a store, or a description without a buffer, keeps the place's own name (null control)",
+    [store, null, {}].every((t) => placeLabel("buffer_tank", t) === STR.en["places.buffer_tank"])
+      && placeLabel("heat_pump", sys) === STR.en["places.heat_pump"]);
+}
+
 // --- Scenario: the Outside box and the plan's real irradiance (T3b) --------
 // With no radiation sensor configured the plan still runs on Open-Meteo or
 // weather-derived irradiance every cycle; the setup diagram used to call
diff --git a/tests/closures.json b/tests/closures.json
index 6a8cb46a52..8a65be3f11 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -762,6 +762,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
@@ -3215,6 +3216,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
@@ -3639,6 +3641,7 @@
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
+   "dev/audit/config/supported_installs.json",
    "tests/features_plan.py",
    "tests/golden.py",
    "tests/harness.py",
@@ -4952,6 +4955,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
@@ -6238,6 +6242,7 @@
    "dev/audit/harnesses/r11_comments_ratchet_reconcile.py",
    "dev/audit/harnesses/r11_cop_map.py",
    "dev/audit/harnesses/r11_cycle_p2_mutants.py",
+   "dev/audit/harnesses/r11_d0_solver_basins.py",
    "dev/audit/harnesses/r11_dead_state_mutants.sh",
    "dev/audit/harnesses/r11_denominator_planted.py",
    "dev/audit/harnesses/r11_dhw_seeds_sweep.py",
@@ -7629,7 +7634,7 @@
   },
   "tests/boost_duration.py": {
    "rc": 0,
-   "seconds": 1.0
+   "seconds": 1.4
   },
   "tests/card.mjs": {
    "rc": 0,
@@ -7657,7 +7662,7 @@
   },
   "tests/doc_claims.py": {
    "rc": 0,
-   "seconds": 148.6
+   "seconds": 212.3
   },
   "tests/dst_checks.py": {
    "rc": 0,
@@ -7681,7 +7686,7 @@
   },
   "tests/features_actuation.py": {
    "rc": 0,
-   "seconds": 5.2
+   "seconds": 5.6
   },
   "tests/features_inputs.py": {
    "rc": 0,
@@ -7713,7 +7718,7 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 23.2
+   "seconds": 24.0
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -7745,7 +7750,7 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 0.8
+   "seconds": 2.1
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -7753,7 +7758,7 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 765.3
+   "seconds": 1540.0
   },
   "tests/structure.py": {
    "rc": 0,
diff --git a/tests/doc_claims.py b/tests/doc_claims.py
index 1c37e00736..6b010fe05f 100644
--- a/tests/doc_claims.py
+++ b/tests/doc_claims.py
@@ -5064,6 +5064,50 @@ def menu_title_mismatches(strings: dict) -> tuple[int, list[str]]:
     return pairs, bad
 
 
+#: R11-D12-WOOD-MIX-PROBE-TEXT (design W5): per language, its two-tank-model term, wood term and buffer-tank term.
+_WOOD_MIX_TERMS = {"en": ("two-tank model", "wood", "buffer tank"), "sv": ("tvåtanksmodellen", "ved", "buffertank"),
+                   "de": ("Zwei-Speicher-Modell", "Holz", "Pufferspeicher")}
+
+
+def _json_dicts(node):
+    if isinstance(node, dict):
+        yield node
+        for v in node.values():
+            yield from _json_dicts(v)
+
+
+def wood_mix_probe_text_gaps(rel: str, cat: dict) -> list:
+    """The (catalogue, defect) pairs one catalogue leaves open (R11-D12-WOOD-MIX-PROBE-TEXT)."""
+    lang = "en" if rel == "strings.json" else rel.rsplit("/", 1)[1].removesuffix(".json")
+    terms = _WOOD_MIX_TERMS.get(lang)
+    descs = {key: [n["data_description"][key].casefold() for n in _json_dicts(cat)
+                   if isinstance(n.get("data_description"), dict) and key in n["data_description"]]
+             for key in ("buffer_tank_temp_entity", "valve_outlet_temp_entity")}
+    two, wood, buf = (t.casefold() for t in terms or ("", "", ""))
+    return [(rel, what) for what, ok in (
+        ("no terms for language %r" % lang, terms is not None),
+        ("a description key missing", all(descs.values())),
+        ("buffer description silent on the wood mix off the two-tank model",
+         terms is not None and all(two in d and wood in d for d in descs["buffer_tank_temp_entity"])),
+        ("valve-outlet description does not name the buffer probe off the two-tank model",
+         terms is not None and all(two in d and buf in d for d in descs["valve_outlet_temp_entity"]))) if not ok]
+
+
+def check_wood_mix_probe_text() -> None:
+    """Off the two-tank model a wood install's mix credit needs the buffer probe (or a combi tank's hot-water probe).
+
+    The behaviour is pinned by tests/features.py's R11-D12-wood-hp-tank-probe matrix (every non-two-tank cell with no
+    buffer probe reads hp_tank_temp None: no free heat, no wood energy); this pins that both setup descriptions say so,
+    in strings.json and every shipped catalogue, matched case-blind. A shipped language missing from the table fails.
+    """
+    R.section("R11-D12-WOOD-MIX-PROBE-TEXT: the wood mix's buffer-probe role is named at setup")
+    off = [bad for rel in ("strings.json", *SHIPPED_CATALOGUES)
+           for bad in wood_mix_probe_text_gaps(rel, json.loads((PKG / rel).read_text("utf-8")))]
+    R.check("R11-D12-WOOD-MIX-PROBE-TEXT: the buffer-probe and valve-outlet descriptions name the buffer probe as the wood "
+            "mix's cold side off the two-tank model, in strings.json and every shipped catalogue",
+            len(SHIPPED_CATALOGUES) >= 3 and not off, "catalogues=%r off=%r" % (SHIPPED_CATALOGUES, off))
+
+
 def check_docs_strings_residue() -> None:
     R.section("reader text against the code that produces it (R10-DOCS-STRINGS-RESIDUE carries 5 to 13)")
     import inspect
@@ -5829,6 +5873,7 @@ def main() -> int:
     check_late_delta_claims()
     check_flow_text_claims()
     check_docs_strings_residue()
+    check_wood_mix_probe_text()
     check_stateless()
     check_combi_dhw_split()
     check_ha_free_imports()
diff --git a/tests/features.py b/tests/features.py
index 4620d48928..e8e609bc6e 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -42765,6 +42765,7 @@ _ET_KEYS = {
     "manual_plan_slots_overlap": {"start", "end", "next_start"}, "manual_plan_expiry_not_future": {"expires_at"},
     "manual_plan_slot_beyond_window": {"start", "hours"},
     "away_invalid_return_time": {"return_time"}, "boost_no_hot_water": {"entry_ids"},
+    "set_thermal_params_no_hot_water": {"entry_ids", "keys"},
     "boost_invalid_duration": {"field", "value", "min", "max"},
     "run_optimization_no_prices": {"entry_ids"},
     # D10-s1-02: the system-identification press's two refusals.
@@ -52700,7 +52701,7 @@ _f14_tp = {
     f: _asyncio.run(_f14_param_field(f, v))
     for f, v in _F14_PARAM_VALUES.items()
 }
-_f14_schema_keys = set(_f14_services.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema)
+_f14_schema_keys = set(_f14_services.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema) - {"entry_id"}  # routing, popped before any write
 _f14_tp_lost = [
     f for f, (foot, ok) in _f14_tp.items() if foot and not ok
 ]
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 9f77aafe75..dd1237e8ca 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -4024,6 +4024,7 @@ from profiles import prices as _hp_prices, weather as _hp_weather  # noqa: E402
 _hp = _dsp_om.heat_price
 _HpDhwPlanner, _HpState, _HpTM, _HpTP = _dsp_om.DhwPlanner, _dsp_om.ThermalState, _dsp_om.ThermalModel, _dsp_om.ThermalParameters
 _hp_mode = _sa_pa.pump_mode
+from heatpump_optimizer.defrost import DefrostDerate as _HpDerate  # noqa: E402
 
 _HP_T0 = datetime(2025, 1, 13)
 _HP_MAP = "-7 2 7\n35 2.0 3.0 4.0\n55 1.5 2.2 3.0\n"
@@ -4078,6 +4079,16 @@ def _hp_coord():
     return Coord(FakeHass({}), _DsFakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"}))
 
 
+def _hp_learned_derate():
+    """A defrost derate learned in the humid frosting band the winter_cold profile spans (-17 to -3 degC,
+    90 % humidity), past its trust ramp; the dry bucket keeps no evidence, so no humidity reads no derate."""
+    derate = _HpDerate()
+    for t in (-17.0, -12.0, -8.0, -3.0):
+        for _ in range(30):
+            derate.observe(t, 90.0, 0.75)
+    return derate
+
+
 _hp_hum = np.full(96, 92.0)
 _hp_cases = {
     "nameplate law": _hp_solve(),
@@ -4086,10 +4097,12 @@ _hp_cases = {
     "valve, flow-priced COP": _hp_solve(mixing_valve_mode="manual", cop_flow_carnot=True),
     "two zones": _hp_solve(two_zone_enabled=True),
     "humidity forecast": _hp_solve(humidity=_hp_hum, ambient_humidity=None),
+    "humidity forecast, learned defrost derate": _hp_solve(
+        humidity=_hp_hum, ambient_humidity=None, defrost_derate=_hp_learned_derate()),
 }
 _hp_mismatch = {}
 for _hp_name, (_hp_m, _hp_r, _hp_w) in _hp_cases.items():
-    _hp_h = _hp_hum if _hp_name == "humidity forecast" else None
+    _hp_h = _hp_hum if _hp_name.startswith("humidity forecast") else None
     for _hp_i in _HP_STEPS:
         _hp_flow, _hp_seen = _hp_sim_cops(_hp_m, _hp_r, _hp_w, _hp_i, _hp_h)
         if not _hp_seen or (_hp_flow, _hp_r.space_cop[_hp_i]) != _hp_seen[0]:
@@ -4101,6 +4114,14 @@ R.check(
     str(_hp_mismatch),
 )
 _hp_np = _hp_cases["nameplate law"][1].space_cop
+R.check(
+    "a humidity forecast moves the published space COP only through a learned defrost derate: with one it"
+    " differs from the nameplate law, without one it equals it (#4201 verdict 56ec2387; null control)",
+    _hp_cases["humidity forecast, learned defrost derate"][1].space_cop != _hp_np
+    and _hp_cases["humidity forecast"][1].space_cop == _hp_np,
+    str({k: _hp_cases[k][1].space_cop[:2] for k in ("nameplate law", "humidity forecast",
+                                                     "humidity forecast, learned defrost derate")}),
+)
 R.check(
     "the COP source moves the published COP: map, learned scale and flow-priced valve each differ from the"
     " nameplate law (#4167 perturbation)",
@@ -4237,4 +4258,165 @@ R.check(
     str([(p, r["heat_price"]) for r, p in zip(_hp_nv, _hp_nr.prices)][:4]),
 )
 
+# The view divides the unrounded plan price, not the row's 2-decimal one: a
+# price 0.0049 off a cent moves the 3-decimal quotient on some step.
+_hp_fine = _hp_replace(_hp_dr, prices=[p + 0.0049 for p in _hp_dr.prices])
+_hp_fv = _hp_coord()._build_plan_views(_hp_fine)["space_plan"]["forecast"]
+_hp_fine_rows = list(zip(_hp_fv, _hp_fine.prices, _hp_fine.space_cop))
+R.check(
+    "a row's heat price divides the plan's unrounded price, not the row's rounded one (#4201 price_rounded_view)",
+    all(r["heat_price"] == round(p / c, 3) for r, p, c in _hp_fine_rows)
+    and any(round(p / c, 3) != round(r["price"] / c, 3) for r, p, c in _hp_fine_rows),
+    str([(r["price"], p, r["heat_price"]) for r, p, c in _hp_fine_rows[:3]]),
+)
+
+# --- D12 combination matrix of the heat price's COP inputs (#4201 verdict 56ec2387) ---
+# Rule: every install of dev/audit/config/supported_installs.json's axes whose
+# `present` config moves a ThermalParameters field (2^k installs), crossed with
+# every optional COP input the plan's laws read: COP source (nameplate, a map
+# declaring defrost, one declaring none, a learned scale, a weather-curve lift
+# with a learned bias), defrost derate (none, learned) and humidity (absent,
+# configured ambient, forecast). The rest reach no COP, asserted below: axes,
+# control levels and invariants moving no parameter; PV surplus, price source
+# and sign, and cooling act on the price side, pinned by the checks above.
+R.section("D12: the published COPs over every supported install crossed with each optional COP input (#4201)")
+
+import dataclasses as _hpx_dc  # noqa: E402
+import itertools as _hpx_it  # noqa: E402
+from pathlib import Path as _HpxPath  # noqa: E402
+
+from heatpump_optimizer import const as _hpx_const, mixing_valve as _hpx_mv  # noqa: E402
+
+_hpx_reg = json.loads((_HpxPath(__file__).resolve().parents[1] / "dev/audit/config/supported_installs.json").read_text())
+
+
+def _hpx_cfg(keys):
+    return {getattr(_hpx_const, k): v for k, v in keys.items()}
+
+
+_hpx_base = _HpTP.from_config({})
+_hpx_reach = [a for a in _hpx_reg["axes"] if _HpTP.from_config(_hpx_cfg(a["present"])) != _hpx_base]
+_hpx_inert = ([_hpx_cfg(a["present"]) for a in _hpx_reg["axes"] if a not in _hpx_reach]
+              + [_hpx_cfg(a.get("absent_also", {})) for a in _hpx_reg["axes"]]
+              + [_hpx_cfg(v) for v in _hpx_reg["control"]["levels"].values()]
+              + [_hpx_cfg(v) for v in _hpx_reg["invariant"]])
+R.check(
+    "census precondition: every supported-install axis, control level and invariant either moves a"
+    " ThermalParameters field and is crossed below, or moves none and so reaches no COP (#4201)",
+    {a["id"] for a in _hpx_reach} >= {"dhw", "valve", "buffer", "two_zone"}
+    and all(_HpTP.from_config(c) == _hpx_base for c in _hpx_inert),
+    str([a["id"] for a in _hpx_reach]),
+)
+
+_hpx_out, _hpx_wind, _hpx_rain, _hpx_sun = _hp_weather("winter_cold", _HP_T0)
+_hpx_n = len(_hpx_out)
+_hpx_buf = np.linspace(35.0, 45.0, _hpx_n + 1)
+_hpx_dhw_t = np.linspace(45.0, 55.0, _hpx_n + 1)
+_hpx_der = _hp_learned_derate()
+_hpx_map = _HpTP.from_config({"heat_pump_cop_map": _HP_MAP}).cop_map
+_HPX_SRC = {
+    "nameplate": ({}, {}),
+    "map, defrost declared": ({"heat_pump_cop_map": _HP_MAP}, {}),
+    "map, no defrost": ({"heat_pump_cop_map": _HP_MAP}, {"cop_map": _hpx_dc.replace(_hpx_map, includes_defrost=False)}),
+    "learned scale 0.8": ({}, {"cop_scale": 0.8}),
+    "curve lift, learned bias 15 K": ({_hpx_const.CONF_FLOW_CURVE_COP_ENABLED: True}, {"flow_curve_bias": 15.0}),
+}
+_HPX_HUM = {"absent": (None, None), "ambient": (92.0, None), "forecast": (None, np.full(_hpx_n, 92.0))}
+_HPX_DER = {"none": None, "learned": _hpx_der}
+_hpx_cells, _hpx_disagree = {}, []
+for _hpx_bits in _hpx_it.product((0, 1), repeat=len(_hpx_reach)):
+    _hpx_ic = {}
+    for _b, _a in zip(_hpx_bits, _hpx_reach):
+        if _b:
+            _hpx_ic.update(_hpx_cfg(_a["present"]))
+    for _hpx_s, (_hpx_sc, _hpx_sf) in _HPX_SRC.items():
+        _hpx_p0 = _HpTP.from_config({**_hpx_ic, **_hpx_sc})
+        for (_hpx_d, _hpx_dv), (_hpx_h, (_hpx_amb, _hpx_fc)) in _hpx_it.product(_HPX_DER.items(), _HPX_HUM.items()):
+            _hpx_m = _HpTM(_hpx_dc.replace(_hpx_p0, defrost_derate=_hpx_dv, ambient_humidity=_hpx_amb, **_hpx_sf))
+            _hpx_hs = [None if _hpx_fc is None else float(_hpx_fc[i]) for i in range(_hpx_n)]
+            _hpx_sp = _hp.space_cops(_hpx_m, _hpx_out, _hpx_hs, _hpx_buf)
+            _hpx_flow = _hpx_mv.is_throttling(_hpx_m.params.mixing_valve_mode)
+            for _i in _HP_STEPS:
+                _res = SimpleNamespace(buffer_temp_trajectory=list(_hpx_buf) if _hpx_flow else [],
+                                       room_temp_trajectory=[21.0] * _hpx_n, slab_temp_trajectory=[22.0] * _hpx_n,
+                                       power_schedule=[3.0] * _hpx_n)
+                _f, _seen = _hp_sim_cops(_hpx_m, _res, (_hpx_out, _hpx_wind, _hpx_rain, _hpx_sun), _i, _hpx_fc)
+                if not _seen or _seen[0] != (_f, _hpx_sp[_i]):
+                    _hpx_disagree.append((_hpx_bits, _hpx_s, _hpx_d, _hpx_h, _i))
+            _hpx_dh = _hp.dhw_cops(_HpDhwPlanner(_hpx_m, _DspCfg(horizon_hours=24, time_step_minutes=15), None, None),
+                                   _hpx_out, _hpx_fc, _hpx_dhw_t, None) if _hpx_m.params.dhw_enabled else []
+            _hpx_cells[(_hpx_bits, _hpx_s, _hpx_d, _hpx_h)] = (
+                _hpx_sp, _hp.space_cops(_hpx_m, _hpx_out, _hpx_hs, _hpx_buf + 5.0), _hpx_dh)
+_hpx_ax = {a["id"]: j for j, a in enumerate(_hpx_reach)}
+print(f"  D12 heat-price matrix: {len(_hpx_reach)} install axes -> {2 ** len(_hpx_reach)} installs x"
+      f" {len(_HPX_SRC)} COP sources x {len(_HPX_DER)} derates x {len(_HPX_HUM)} humidities = {len(_hpx_cells)} cells")
+R.check(
+    "in every cell each published space COP is the first COP the simulator prices that step at (#4201)",
+    len(_hpx_cells) == 2 ** len(_hpx_reach) * len(_HPX_SRC) * len(_HPX_DER) * len(_HPX_HUM) and not _hpx_disagree,
+    str(_hpx_disagree[:4]),
+)
+
+
+def _hpx_flip(kind, flips, expect):
+    """Per cell, the cells ``flips(cell)`` names (one input flipped); the count whose space COP (``kind`` 0)
+    or hot-water COP (``kind`` 2) moved, and the pairs where moving disagrees with ``expect(cell, other)``."""
+    bad, moved = [], 0
+    for key, cell in _hpx_cells.items():
+        for other in flips(key):
+            got = cell[kind] != _hpx_cells[other][kind]
+            moved += got
+            if got != expect(key, other):
+                bad.append((key, other))
+    return moved, bad
+
+
+def _hpx_reads_derate(key):
+    return key[2] == "learned" and key[1] != "map, defrost declared"
+
+
+_hpx_rows = []
+for _name, _kind, _flips, _expect in (
+    ("humidity (ambient or forecast, against absent) moves the space COP iff a learned derate is read"
+     " (not under a map declaring defrost)", 0,
+     lambda k: [(k[0], k[1], k[2], h) for h in ("ambient", "forecast")] if k[3] == "absent" else [],
+     lambda k, o: _hpx_reads_derate(k)),
+    ("a learned derate moves the space COP iff humidity is present and the law reads it", 0,
+     lambda k: [(k[0], k[1], "learned", k[3])] if k[2] == "none" else [],
+     lambda k, o: o[3] != "absent" and o[1] != "map, defrost declared"),
+    ("each COP source moves the space COP from the nameplate law; the curve lift only off a valve, whose tank"
+     " is the flow", 0,
+     lambda k: [(k[0], s, k[2], k[3]) for s in _HPX_SRC if s != "nameplate"] if k[1] == "nameplate" else [],
+     lambda k, o: not (o[1].startswith("curve") and k[0][_hpx_ax["valve"]])),
+    ("a throttling valve moves the space COP", 0,
+     lambda k: [(tuple(1 if j == _hpx_ax["valve"] else b for j, b in enumerate(k[0])),) + k[1:]]
+     if not k[0][_hpx_ax["valve"]] else [],
+     lambda k, o: True),
+    ("humidity moves the hot-water COP iff a learned derate is read", 2,
+     lambda k: [(k[0], k[1], k[2], h) for h in ("ambient", "forecast")]
+     if k[3] == "absent" and k[0][_hpx_ax["dhw"]] else [],
+     lambda k, o: _hpx_reads_derate(k)),
+    ("a map or scale moves the hot-water COP; the curve lift does not, the tank is its flow", 2,
+     lambda k: [(k[0], s, k[2], k[3]) for s in _HPX_SRC if s != "nameplate"]
+     if k[1] == "nameplate" and k[0][_hpx_ax["dhw"]] else [],
+     lambda k, o: not o[1].startswith("curve")),
+    ("null control: a buffer tank, wood, two zones or a hot-water tank never moves the space COP", 0,
+     lambda k: [(tuple(1 if j == _hpx_ax[a] else b for j, b in enumerate(k[0])),) + k[1:]
+                for a in ("buffer", "wood", "two_zone", "dhw") if a in _hpx_ax and not k[0][_hpx_ax[a]]],
+     lambda k, o: False),
+):
+    _moved, _bad = _hpx_flip(_kind, _flips, _expect)
+    _hpx_rows.append((_name, _moved, _bad))
+    R.check(f"D12 row: {_name} (#4201)", not _bad, f"moved {_moved}; mismatches {_bad[:3]}")
+_hpx_bt = [(k, c[0] != c[1]) for k, c in _hpx_cells.items()]
+R.check(
+    "D12 row: the planned tank temperature moves the space COP iff a throttling valve makes it the flow (#4201)",
+    all(m == bool(k[0][_hpx_ax["valve"]]) for k, m in _hpx_bt),
+    f"moved {sum(m for _k, m in _hpx_bt)} of {len(_hpx_bt)}",
+)
+R.check(
+    "D12 row: a hot-water tank publishes a hot-water COP on every install with one, none without (#4201)",
+    all((len(c[2]) == _hpx_n) == bool(k[0][_hpx_ax["dhw"]]) for k, c in _hpx_cells.items()),
+    "",
+)
+
 sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
diff --git a/tests/features_surface.py b/tests/features_surface.py
index 0dcef7ebe9..f37561d8ca 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -2436,17 +2436,19 @@ R.check(
 )
 
 # ---------------------------------------------------------------------------
-# Carry 0 of R11-D12-apply-schedule-dhw: set_thermal_parameters stored
-# `dhw_windows` or `dhw_tank_volume` on an install with no hot water, and both
-# are presence keys, so the call switched hot water on. On such an entry the
-# service now drops them, as apply_schedule drops its hot-water keys; the call
-# is still validated as sent. Matrix: hot water absent (by presence, by the
-# switch) or present (a tank, a combi store) x each key, alone and beside a
-# physics field. Null control: `house_thermal_mass` persists everywhere, and a
-# hot-water entry stores both keys as before.
+# Carry 0 of R11-D12-apply-schedule-dhw (p2, orchestrator ruling under mandate
+# 6893738184): set_thermal_parameters stored `dhw_windows` or `dhw_tank_volume`
+# on an install with no hot water, and both are presence keys, so the call
+# switched hot water on. Such a call is now refused before anything is written,
+# by the one tank-less check set_boost's hot-water channel runs. Matrix: hot
+# water absent (by presence, by the switch) or present (a tank, a combi store)
+# x each key, alone and beside a physics field, plus one call over a tank entry
+# and a tank-less one. Null controls: a tank-less entry without either key
+# stores its fields, and a hot-water entry stores both keys as before.
 # ---------------------------------------------------------------------------
 R.section("set_thermal_parameters on an install with no hot water (carry 0)")
 from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _StpCoord  # noqa: E402
+from homeassistant.exceptions import ServiceValidationError as _StpRefused  # noqa: E402
 
 _STP_KEYS = {"dhw_windows": "05:00-06:00", "dhw_tank_volume": 150.0}
 
@@ -2455,53 +2457,145 @@ async def _stp_no_refresh():
     return None
 
 
-def _stp_call(data, payload):
-    """Run the real handler over one loaded coordinator; (options, coordinator)."""
+def _stp_call(entries, payload):
+    """Run the real handler over loaded coordinators; (each options, entries, refusal).
+
+    The payload passes the service's own schema first, as Home Assistant
+    validates it before the handler runs.
+    """
     hass = FakeHass()
-    entry = FakeEntry(data={**_AS_BASE, **data}, entry_id="e0")
-    coord = _StpCoord(hass, entry)
-    coord.async_request_refresh = _stp_no_refresh  # the write is the subject, not the solve
-    entry.runtime_data = coord
-    entry.state = _AsState.LOADED
-    hass.config_entries.entries.append(entry)
-    _as_asyncio.run(_as_services.handle_set_thermal_params(
-        hass, _AsCall("heatpump_optimizer", "set_thermal_parameters", dict(payload))))
-    return dict(entry.options), entry
+    made = []
+    for i, data in enumerate(entries):
+        entry = FakeEntry(data={**_AS_BASE, **data}, entry_id=f"e{i}")
+        coord = _StpCoord(hass, entry)
+        coord.async_request_refresh = _stp_no_refresh  # the write is the subject, not the solve
+        entry.runtime_data = coord
+        entry.state = _AsState.LOADED
+        hass.config_entries.entries.append(entry)
+        made.append(entry)
+    refused = None
+    try:
+        _as_asyncio.run(_as_services.handle_set_thermal_params(
+            hass, _AsCall("heatpump_optimizer", "set_thermal_parameters",
+                          dict(_as_services.SERVICE_SCHEMA_SET_THERMAL_PARAMS(dict(payload))))))
+    except _StpRefused as err:
+        refused = err
+    return [dict(e.options) for e in made], made, refused
+
+
+def _stp_off(entry):
+    """Hot water off by the stored config and by the coordinator's own reading."""
+    return (not _as_services.dhw_enabled_from_config({**entry.data, **entry.options})
+            and not entry.runtime_data.thermal_params.dhw_enabled)
 
 
 for _stp_name, _stp_data in _AS_ABSENT.items():
-    _stp_opts, _ = _stp_call(_stp_data, {"house_thermal_mass": 12.0})
+    (_stp_opts,), _, _stp_err = _stp_call([_stp_data], {"house_thermal_mass": 12.0})
     R.check(
-        f"set_thermal_parameters, hot water {_stp_name}, house_thermal_mass alone: stored "
-        "(the null arm)",
-        _stp_opts.get("house_thermal_mass") == 12.0, f"stored {_stp_opts}",
+        f"set_thermal_parameters, hot water {_stp_name}, house_thermal_mass alone: accepted "
+        "and stored (the null arm)",
+        _stp_err is None and _stp_opts.get("house_thermal_mass") == 12.0,
+        f"stored {_stp_opts}, refused {_stp_err!r}",
     )
     for _stp_key, _stp_val in _STP_KEYS.items():
         for _stp_pname, _stp_payload in (
             ("alone", {_stp_key: _stp_val}),
             ("beside house_thermal_mass", {_stp_key: _stp_val, "house_thermal_mass": 12.0}),
         ):
-            _stp_opts, _stp_entry = _stp_call(_stp_data, _stp_payload)
-            _stp_kept = {k: v for k, v in _stp_payload.items() if k != _stp_key}
+            (_stp_opts,), (_stp_entry,), _stp_err = _stp_call([_stp_data], _stp_payload)
             R.check(
                 f"set_thermal_parameters, hot water {_stp_name}, {_stp_key} {_stp_pname}: "
-                f"{_stp_key} not stored, hot water still off",
-                _stp_key not in _stp_opts
-                and all(_stp_opts.get(k) == v for k, v in _stp_kept.items())
-                and not _as_services.dhw_enabled_from_config(
-                    {**_stp_entry.data, **_stp_entry.options}),
-                f"stored {_stp_opts}",
+                "refused, nothing stored, hot water still off",
+                _stp_err is not None
+                and _stp_err.translation_key == "set_thermal_params_no_hot_water"
+                and _stp_err.translation_placeholders == {"entry_ids": "e0", "keys": _stp_key}
+                and _stp_opts == {} and _stp_off(_stp_entry),
+                f"stored {_stp_opts}, refused {_stp_err!r}",
             )
 
+# The D12 routing matrix (fix-review block on aa303136): install (one tank entry,
+# one tank-less entry, both) x the call's entry_id (none, each entry) x the key
+# (each presence key, a key that is not hot water). Without entry_id the call
+# reaches every loaded entry. It is refused whole when a reached entry has no
+# hot water. With entry_id it reaches that entry alone, so a mixed install can
+# set its tank entry's keys. Each row: (install, its entries, entry_id, the ids
+# reached, the reached ids without hot water). The single-entry rows without
+# entry_id are the null control.
+_STP_TANK, _STP_BARE = _AS_PRESENT["tank"], {}
+_STP_ROUTES = (
+    ("one tank entry", [_STP_TANK], None, ("e0",), ""),
+    ("one tank entry", [_STP_TANK], "e0", ("e0",), ""),
+    ("one tank-less entry", [_STP_BARE], None, ("e0",), "e0"),
+    ("one tank-less entry", [_STP_BARE], "e0", ("e0",), "e0"),
+    ("a tank entry and a tank-less one", [_STP_TANK, _STP_BARE], None, ("e0", "e1"), "e1"),
+    ("a tank entry and a tank-less one", [_STP_TANK, _STP_BARE], "e0", ("e0",), ""),
+    ("a tank entry and a tank-less one", [_STP_TANK, _STP_BARE], "e1", ("e1",), "e1"),
+)
+for _stp_name, _stp_entries, _stp_target, _stp_reached, _stp_bare_ids in _STP_ROUTES:
+    _stp_route = f"entry_id {_stp_target}" if _stp_target else "no entry_id"
+    for _stp_key, _stp_val in (*_STP_KEYS.items(), ("house_thermal_mass", 12.0)):
+        _stp_payload = {_stp_key: _stp_val, **({"entry_id": _stp_target} if _stp_target else {})}
+        _stp_all, _stp_made, _stp_err = _stp_call(_stp_entries, _stp_payload)
+        _stp_refuse = _stp_key in _STP_KEYS and bool(_stp_bare_ids)
+        if _stp_refuse:
+            _stp_ok = (
+                _stp_err is not None
+                and _stp_err.translation_key == "set_thermal_params_no_hot_water"
+                and _stp_err.translation_placeholders == {"entry_ids": _stp_bare_ids,
+                                                          "keys": _stp_key}
+                and all(o == {} for o in _stp_all)
+                and all(_stp_off(e) for e, d in zip(_stp_made, _stp_entries) if d is _STP_BARE))
+        else:
+            _stp_ok = _stp_err is None and all(
+                (o.get(_stp_key) == _stp_val and "entry_id" not in o)
+                if e.entry_id in _stp_reached else o == {}
+                for o, e in zip(_stp_all, _stp_made))
+        R.check(
+            f"set_thermal_parameters over {_stp_name}, {_stp_route}, {_stp_key}: "
+            + (f"refused naming {_stp_bare_ids}, nothing stored on any entry" if _stp_refuse
+               else f"stored on {', '.join(_stp_reached)} only"),
+            _stp_ok,
+            f"stored {_stp_all}, refused {_stp_err!r}",
+        )
+
+# The zone refusals judge the entries the call reaches, as the hot-water one
+# does. A one-zone entry beside a two-zone one takes house_thermal_mass when the
+# call names it. The two-zone one takes a floor's mass when named. A call
+# reaching both is still refused, as before entry_id existed.
+_STP_ONE, _STP_TWO = {"two_zone_mode": "off"}, {"upper_floor_thermal_mass": 3.0,
+                                                 "lower_floor_thermal_mass": 4.5}
+for _stp_key, _stp_target, _stp_reached, _stp_why in (
+    ("house_thermal_mass", None, (), "set_thermal_params_house_field_two_zone"),
+    ("house_thermal_mass", "e0", ("e0",), None),
+    ("upper_floor_thermal_mass", None, (), "set_thermal_params_zone_field_one_zone"),
+    ("upper_floor_thermal_mass", "e1", ("e1",), None),
+):
+    _stp_payload = {_stp_key: 7.0, **({"entry_id": _stp_target} if _stp_target else {})}
+    _stp_all, _stp_made, _stp_err = _stp_call([_STP_ONE, _STP_TWO], _stp_payload)
+    R.check(
+        f"set_thermal_parameters over a one-zone entry and a two-zone one, "
+        f"{f'entry_id {_stp_target}' if _stp_target else 'no entry_id'}, {_stp_key}: "
+        + (f"refused ({_stp_why}), nothing stored" if _stp_why
+           else f"stored on {_stp_target} only"),
+        (_stp_err is not None and _stp_err.translation_key == _stp_why
+         and all(o == {} for o in _stp_all)) if _stp_why else
+        (_stp_err is None and all(
+            (o.get(_stp_key) == 7.0) if e.entry_id in _stp_reached else o == {}
+            for o, e in zip(_stp_all, _stp_made))),
+        f"stored {_stp_all}, refused {_stp_err!r}",
+    )
+
 for _stp_name, _stp_data in _AS_PRESENT.items():
     for _stp_key, _stp_val in _STP_KEYS.items():
-        _stp_opts, _stp_entry = _stp_call(_stp_data, {_stp_key: _stp_val, "house_thermal_mass": 12.0})
+        (_stp_opts,), (_stp_entry,), _stp_err = _stp_call(
+            [_stp_data], {_stp_key: _stp_val, "house_thermal_mass": 12.0})
         R.check(
-            f"set_thermal_parameters, hot water as a {_stp_name}, {_stp_key}: stored as sent "
-            "(the null control)",
-            _stp_opts.get(_stp_key) == _stp_val and _stp_opts.get("house_thermal_mass") == 12.0
+            f"set_thermal_parameters, hot water as a {_stp_name}, {_stp_key}: accepted and "
+            "stored as sent (the null control)",
+            _stp_err is None
+            and _stp_opts.get(_stp_key) == _stp_val and _stp_opts.get("house_thermal_mass") == 12.0
             and _as_services.dhw_enabled_from_config({**_stp_entry.data, **_stp_entry.options}),
-            f"stored {_stp_opts}",
+            f"stored {_stp_opts}, refused {_stp_err!r}",
         )
 
 
@@ -2770,6 +2864,53 @@ R.check(
     "key, filled with the slot's own times (#3798)",
     _tk_got == _tk_want, f"got {_tk_got!r} want {_tk_want!r}",
 )
+# The untranslated fallback of each of those refusals (#3798 remainder,
+# R11-SEAM-product-text): the message an install without the translation, or
+# a log, reads. It is the key's catalogue English filled from the key's own
+# fields, never the exception's English: every route the services take to a
+# window or manual-plan refusal is driven, and each message is compared whole. Null control: the exception's
+# own text, which the base spliced in, is named in each row's detail.
+def _tk_fallback(service, data):
+    try:
+        _fl_aio.run(_tk_hass.services.async_call(
+            "heatpump_optimizer", service, data, blocking=True, return_response=True))
+    except _AdHomeAssistantError as err:
+        return err.translation_key, err.args[0] if err.args else None, str(err.__cause__ or "")
+    return None, None, ""
+
+
+for _tk_service, _tk_data, _tk_want in (
+    ("apply_schedule", {"dhw_windows": "25-99"}, 'Invalid time window: "25" is later than 24:00'),
+    ("apply_schedule", {"quiet_off_windows": "25-99"}, 'Invalid time window: "25" is later than 24:00'),
+    ("set_thermal_parameters", {"dhw_windows": "25-99"}, 'Invalid time window: "25" is later than 24:00'),
+    ("set_thermal_parameters", {"quiet_off_windows": "25-99"}, 'Invalid time window: "25" is later than 24:00'),
+    ("simulate_plan", {"dhw_windows": "25-99"}, 'Invalid time window: "25" is later than 24:00'),
+    ("apply_manual_plan", {
+        "expires_at": "2031-01-01T00:00:00",
+        "space_slots": [{"start": "2030-06-01T10:00:00", "end": "2030-06-01T09:00:00"}]},
+     "A slot ends at 2030-06-01T09:00:00, which is not after its start at 2030-06-01T10:00:00"),
+):
+    _tk_key, _tk_msg, _tk_cause = _tk_fallback(_tk_service, _tk_data)
+    R.check(
+        f"{_tk_service} {sorted(_tk_data)[-1]}: the refusal's untranslated fallback is "
+        "built from its key's fields, not the exception's English (#3798)",
+        _tk_key is not None and _tk_msg == _tk_want
+        and not (_tk_cause and _tk_cause in _tk_msg),
+        f"key={_tk_key!r} message={_tk_msg!r} cause={_tk_cause!r}",
+    )
+# The catalogue fill's own edges: a key the catalogue lacks, or a placeholder
+# its message names and the caller does not fill, leaves the key, never a
+# raise inside a raise. Null control: a full fill reads the catalogue's text.
+from heatpump_optimizer import services as _tk_services  # noqa: E402
+
+R.check(
+    "a refusal's fallback for an unknown key or an unfilled placeholder is the key itself",
+    _tk_services._english("windows_no_such_rule", {"token": "x"}) == "windows_no_such_rule"
+    and _tk_services._english("windows_invalid_hour", {}) == "windows_invalid_hour"
+    and _tk_services._english("windows_invalid_hour", {"token": "25"})
+    == 'Invalid time window: "25" is later than 24:00',
+    _tk_services._english("windows_invalid_hour", {}),
+)
 # Every other manual-plan rule the service reaches, each read for its key and
 # for the values it fills, against the call's own input. The slot times carry
 # an explicit offset, so the parsed slot's isoformat() is the caller's string.
@@ -2945,4 +3086,129 @@ R.check(
 )
 
 
+# ---------------------------------------------------------------------------
+# R11-SEAM-product-text: the layout catalog's emitter names, and the buffer
+# named by its modelled role. Two layouts name a floor by an emitter (the
+# valve's floor "the radiators", the other "the slab"); an install whose
+# answer for that floor says otherwise reads the positional text, as the
+# card's zone boxes do. Null control: an answer that agrees, or none, keeps
+# the catalog byte-identical to the one an install with no answers gets.
+# ---------------------------------------------------------------------------
+R.section("R11-SEAM-product-text: layout and buffer text name what is configured")
+
+from heatpump_optimizer import const as _pt_const  # noqa: E402
+from heatpump_optimizer import topology as _pt_topo  # noqa: E402
+
+# Zones x upper answer x lower answer, each an emitter, not given, or invalid.
+_pt_answers = (*_pt_topo.EMITTERS, None, "steam")
+_pt_cases = [(two, up, lo) for two in (False, True) for up in _pt_answers for lo in _pt_answers]
+
+_pt_layout_want = {
+    "en": {
+        _pt_const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB: (
+            "Valve on the radiators, slab fed direct",
+            "Valve on the upper floor, lower floor fed direct"),
+        _pt_const.TOPOLOGY_SLAB_SHUNT: ("Separate slab shunt", "Separate lower floor shunt"),
+    },
+    "sv": {
+        _pt_const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB: (
+            "Ventil på elementen, plattan matas direkt",
+            "Ventil på övervåningen, nedervåningen matas direkt"),
+        _pt_const.TOPOLOGY_SLAB_SHUNT: ("Separat plattshunt", "Separat shunt för nedervåningen"),
+    },
+    "de": {
+        _pt_const.TOPOLOGY_VALVE_UPPER_DIRECT_SLAB: (
+            "Ventil am Heizkörperkreis, Estrich direkt versorgt",
+            "Ventil am Obergeschoss, Untergeschoss direkt versorgt"),
+        _pt_const.TOPOLOGY_SLAB_SHUNT: (
+            "Separate Estrich-Beimischung", "Separate Beimischung im Untergeschoss"),
+    },
+}
+
+
+def _pt_catalog(two, up, lo, language):
+    cfg = {"two_zone_mode": "on" if two else "off", "mixing_valve_mode": "manual"}
+    if up is not None:
+        cfg[_pt_const.CONF_UPPER_EMITTER] = up
+    if lo is not None:
+        cfg[_pt_const.CONF_LOWER_EMITTER] = lo
+    return _pt_topo.describe_setup(cfg, language)["catalog"]
+
+
+def _pt_contradicts(up, lo):
+    return up == "floor" or lo == "radiators"
+
+
+_pt_rows = {
+    (two, up, lo, lang): _pt_catalog(two, up, lo, lang)
+    for (two, up, lo) in _pt_cases for lang in _pt_layout_want
+}
+_pt_bad = [
+    (k, e["key"], e["label"])
+    for k, cat in _pt_rows.items() for e in cat
+    if e["key"] in _pt_layout_want[k[3]]
+    and e["label"] != _pt_layout_want[k[3]][e["key"]][_pt_contradicts(k[1], k[2])]
+]
+R.check(
+    f"layout catalog: each emitter-named layout is named by the answers ({len(_pt_rows)} rows)",
+    len(_pt_rows) == 96 and not _pt_bad, str(_pt_bad[:4]),
+)
+# The positional text replaces the whole entry's prose, description and
+# requirement included: no "slab" or "radiator" word is left in it.
+_pt_words = ("slab", "radiator", "platt", "element", "Estrich", "Heizkörper")
+_pt_left = [
+    (k, e["key"], f) for k, cat in _pt_rows.items() if _pt_contradicts(k[1], k[2])
+    for e in cat if e["key"] in _pt_layout_want[k[3]]
+    for f in ("label", "description", "requirement") if any(w in e[f] for w in _pt_words)
+]
+R.check("layout catalog: a contradicted layout's text names no emitter", not _pt_left, str(_pt_left[:4]))
+# Null control: rows whose answers agree (or are not given) carry the catalog
+# of an install with no answers at all, every field byte-identical.
+_pt_null = [k for k, cat in _pt_rows.items()
+            if not _pt_contradicts(k[1], k[2]) and cat != _pt_catalog(k[0], None, None, k[3])]
+R.check("layout catalog: agreeing or absent answers keep the catalog byte-identical",
+        not _pt_null, str(_pt_null[:4]))
+
+
+# The buffer: a buffer the model does not run as a store is the system's
+# water (the card's box, R11 D12 G6). Its probe's slot and the config flow's
+# summary heading say so. A store keeps "Buffer tank", or "Heat pump tank"
+# beside a modelled wood store. The matrix: store or not x valve or not x one
+# or two modelled tanks x language.
+_pt_buf_want = {
+    "en": ("System water temperature", "Buffer tank temperature", "System water",
+           "Buffer tank", "Heat pump tank"),
+    "sv": ("Systemvattnets temperatur", "Buffertankens temperatur", "Systemvatten",
+           "Buffertank", "Värmepumpstank"),
+    "de": ("Systemwassertemperatur", "Pufferspeichertemperatur", "Systemwasser",
+           "Pufferspeicher", "Wärmepumpenspeicher"),
+}
+_pt_buf_bad = []
+_pt_buf_n = 0
+_pt_stores = set()
+for _pt_vol in (20.0, 750.0):
+    for _pt_valve in ("none", "manual"):
+        for _pt_lang, _pt_w in _pt_buf_want.items():
+            _pt_d = _pt_topo.describe_setup(
+                {"buffer_tank_volume": _pt_vol, "mixing_valve_mode": _pt_valve}, _pt_lang)
+            _pt_store = _pt_d["buffer"]["is_store"]
+            _pt_stores.add((_pt_valve, _pt_store))
+            _pt_slot = [s["label"] for s in _pt_d["slots"]
+                        if s["key"] == _pt_const.CONF_BUFFER_TANK_TEMP_ENTITY]
+            if _pt_slot != [_pt_w[0] if not _pt_store else _pt_w[1]]:
+                _pt_buf_bad.append(("slot", _pt_vol, _pt_valve, _pt_lang, _pt_slot))
+            for _pt_two in (False, True):
+                _pt_buf_n += 1
+                _pt_text = _pt_topo.render_text_summary({**_pt_d, "two_tank_modelled": _pt_two})
+                _pt_head = _pt_w[2] if not _pt_store else _pt_w[4 if _pt_two else 3]
+                if f"\n{_pt_head}: {_pt_vol:.0f} L" not in _pt_text:
+                    _pt_buf_bad.append(("summary", _pt_vol, _pt_valve, _pt_lang, _pt_two))
+R.check(
+    f"buffer: the slot and the summary heading name the buffer by its modelled role "
+    f"({_pt_buf_n} rows, both store answers reached)",
+    _pt_buf_n == 24 and not _pt_buf_bad and {st for _, st in _pt_stores} == {False, True},
+    f"{_pt_buf_bad[:4]} stores={sorted(_pt_stores)}",
+)
+
+
 sys.exit(R.close("FEATURE CHECKS (surface)"))
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index a2bb36e5ea..cfdf2f2187 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -67,6 +67,17 @@
 # v10.2.5: Fixes for installs without indoor learners, DHW-path seeds and card charge slots. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
+# R11-SEAM-product-text: a buffer the model does not run as a store (each of
+# these five installs' default buffer) names its probe's setup slot "System
+# water temperature", not "Buffer tank temperature" -- the
+# setup_topology.slots[].label leaf of both plan sensors, text only; no plan
+# value moves.
+#
+coord_all_features  # buffer slot label, Buffer tank temperature -> System water temperature
+coord_dhw  # buffer slot label, Buffer tank temperature -> System water temperature
+coord_grid_fee  # buffer slot label, Buffer tank temperature -> System water temperature
+coord_minimal  # buffer slot label, Buffer tank temperature -> System water temperature
+coord_two_zone  # buffer slot label, Buffer tank temperature -> System water temperature
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
 # -1.2171e-03, deterministic on one box), so which runner sees it move is the
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index 61d3307eef..093b8d34e7 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -6384,6 +6384,97 @@ def _sidE_pins() -> dict[str, bool]:
     return {name: _sidD_safe(fn) for name, fn in table}
 
 
+def _summary_sections(text: str) -> dict[str, list[str]]:
+    """``render_text_summary``'s fenced body, one heading -> its slot labels."""
+    body = text.removeprefix("```\n").removesuffix("\n```")
+    out: dict[str, list[str]] = {}
+    for section in body.split("\n\n"):
+        head, *rows = section.split("\n")
+        out[head] = [row[4:].split(": ", 1)[0] for row in rows]
+    return out
+
+
+def _topology_pins() -> dict[str, bool]:
+    """R11-MUTPIN-topology: the topology.py sites no closure driver killed.
+
+    Each check reads what the guard puts on the page (or the number it
+    returns), so the mutant that switches the guard off reads differently.
+    """
+    full_cfg = {
+        "indoor_temp_entity": "sensor.indoor",
+        "outdoor_temp_entity": "sensor.outdoor",
+        "upper_floor_thermal_mass": 3.0,
+        "lower_floor_thermal_mass": 4.5,
+        "mixing_valve_mode": "manual",
+        "buffer_tank_volume": 750.0,
+        "mixing_valve_target": 21.0,
+    }
+    full = topology.describe_setup(full_cfg)
+    one = topology.describe_setup({"indoor_temp_entity": "sensor.indoor"})
+    full_sec = _summary_sections(topology.render_text_summary(full))
+    one_sec = _summary_sections(topology.render_text_summary(one))
+    full_text = topology.render_text_summary(full)
+
+    def labels(setup: dict, *places: str) -> list[str]:
+        return [s["label"] for s in setup["slots"] if s["place"] in places]
+
+    valve_row = next(s for s in full["slots"]
+                     if s["key"] == "mixing_valve_target_entity")
+    # A house-meter gap priced by the production ranking, not a literal: the
+    # setup page's own describe_setup prices every gap at zero (no probe
+    # history), so the panel shows only for a setup carrying measured gaps.
+    # The hourly house peak is 4 kW against a 2 kW heat-pump-only peak:
+    # (4 - 2) kW x 90 per kW over 3 counted peaks prices 60 a month.
+    priced = dict(full, sensor_gaps=topology.rank_sensor_gaps(
+        full_cfg, house_kw=[2.0, 2.0, 2.0, 10.0], hp_kw=[2.0] * 4,
+        peak_price=90.0, peak_window=60, peak_count=3))
+    priced_text = topology.render_text_summary(priced)
+
+    def cop_miss(cop_true: float, cop_guess: float) -> float | str:
+        try:
+            return topology.outdoor_cop_miss_sek(2.0, 120.0, 1.0, cop_true, cop_guess)
+        except ZeroDivisionError as exc:
+            return repr(exc)
+
+    pulse = {"name": "Tibber Pulse", "device_class": "power", "domain": "sensor"}
+    return {
+        # _slot_lines: `if slot["place"] != place` (766)
+        "each heading lists only the slots at its own place":
+            full_sec["Outside"] == labels(full, "outdoor")
+            and full_sec["Heat pump"] == labels(full, "heat_pump"),
+        # _slot_lines: the manual-setpoint arm (769)
+        "a valve target with no entity shows its manual setpoint":
+            f"  - {valve_row['label']}: 21 °C" in full_text.split("\n"),
+        # render_text_summary: `if setup["two_zone"]` (812)
+        "a two-zone house lists the lower zone and floor loop, one zone does not":
+            full_sec["House: two zones"]
+            == labels(full, "upper_zone") + labels(full, "lower_zone")
+            + labels(full, "floor_loop")
+            and one_sec["House: one zone"] == labels(one, "upper_zone"),
+        # render_text_summary: `if valve` (833)
+        "a throttling valve is named with its mode and its slots":
+            "  * Mixing valve: manual" in full_text.split("\n")
+            and "none (delivery is not throttled)" not in full_text
+            and "Mixing valve" in one_sec["Buffer tank: 35 L"],
+        # render_text_summary: `if gap_lines` (873)
+        "a priced sensor gap adds the gap panel; an unpriced one does not":
+            "Sensor-gap cost (empty slots, estimated extra / month)" in priced_text
+            and "  - Whole-house power: 60" in priced_text.split("\n")
+            and "Sensor-gap cost" not in full_text,
+        # outdoor_cop_miss_sek: `if cop_true <= 0.0 or cop_guess <= 0.0` (915)
+        "a zero or negative COP prices no miss instead of dividing by it":
+            cop_miss(0.0, 2.6) == 0.0 and cop_miss(3.2, 0.0) == 0.0
+            and cop_miss(-1.0, 2.6) == 0.0 and cop_miss(3.2, -1.0) == 0.0
+            and cop_miss(3.2, 2.6) > 0.0,
+        # suggest_house_power_entity: `if not entity_id` (1037)
+        "a Pulse-shaped candidate with no entity id is skipped, not proposed":
+            topology.suggest_house_power_entity(
+                None, ({**pulse, "entity_id": ""},
+                       {**pulse, "entity_id": "sensor.pulse_power"}))
+            == "sensor.pulse_power",
+    }
+
+
 # >>> R11-MUTPIN-optimizer
 # One check per unpinned optimizer.py site; each docstring names the site's
 # anchor digest, and the check asserts the behaviour the site's mutant breaks.
@@ -7444,6 +7535,8 @@ def main() -> int:
         R.check(f"R11-MUTPIN-sysid {name}", ok)
     for name, ok in _lgm_pins().items():
         R.check(f"R11-MUTPIN-legionella {name}", ok)
+    for name, ok in _topology_pins().items():
+        R.check(f"R11-MUTPIN-topology {name}", ok)
     for name, ok in _mpo_pins().items():
         R.check(f"R11-MUTPIN-optimizer {name}", ok)
     return R.close("GUARD PIN CHECKS")
diff --git a/tests/mutation_ledger/killed_by/services.py/_refuse_hot_water_without_tank.GUARD_OFF.cf437d3b.json b/tests/mutation_ledger/killed_by/services.py/_refuse_hot_water_without_tank.GUARD_OFF.cf437d3b.json
new file mode 100644
index 0000000000..c5117cd613
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/_refuse_hot_water_without_tank.GUARD_OFF.cf437d3b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:_refuse_hot_water_without_tank GUARD_OFF cf437d3b",
+  "killed_by": "tests/boost_duration.py",
+  "old": "    if not tankless:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/_refuse_presence_without_tank.GUARD_OFF.3031a655.json b/tests/mutation_ledger/killed_by/services.py/_refuse_presence_without_tank.GUARD_OFF.3031a655.json
new file mode 100644
index 0000000000..b42ffd6f5a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/_refuse_presence_without_tank.GUARD_OFF.3031a655.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:_refuse_presence_without_tank GUARD_OFF 3031a655",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if presence:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=10."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_set_boost.BOOLOP.51e0f577.json b/tests/mutation_ledger/killed_by/services.py/handle_set_boost.BOOLOP.51e0f577.json
new file mode 100644
index 0000000000..579d240d5c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_set_boost.BOOLOP.51e0f577.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_set_boost BOOLOP 51e0f577",
+  "killed_by": "tests/boost_duration.py",
+  "old": "    if active and channel == boost.CHANNEL_DHW:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if active or channel == boost.CHANNEL_DHW:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_set_boost.GUARD_OFF.45656435.json b/tests/mutation_ledger/killed_by/services.py/handle_set_boost.GUARD_OFF.51e0f577.json
similarity index 64%
rename from tests/mutation_ledger/killed_by/services.py/handle_set_boost.GUARD_OFF.45656435.json
rename to tests/mutation_ledger/killed_by/services.py/handle_set_boost.GUARD_OFF.51e0f577.json
index fcbc9ee707..3d16e48b98 100644
--- a/tests/mutation_ledger/killed_by/services.py/handle_set_boost.GUARD_OFF.45656435.json
+++ b/tests/mutation_ledger/killed_by/services.py/handle_set_boost.GUARD_OFF.51e0f577.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/services.py:handle_set_boost GUARD_OFF 45656435",
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_set_boost GUARD_OFF 51e0f577",
   "killed_by": "tests/boost_duration.py",
-  "old": "    if active and channel == boost.CHANNEL_DHW and tankless:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=1."
+  "old": "    if active and channel == boost.CHANNEL_DHW:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/topology.py/_advisor_replay.RETURN_DEL.fee1234a.json b/tests/mutation_ledger/killed_by/topology.py/_advisor_replay.RETURN_DEL.fee1234a.json
new file mode 100644
index 0000000000..3d1d5a7574
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_advisor_replay.RETURN_DEL.fee1234a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_advisor_replay RETURN_DEL fee1234a",
+  "killed_by": "tests/env_drift.py",
+  "old": "    return state",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=10."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_layouts_for.BOOLOP.640b3833.json b/tests/mutation_ledger/killed_by/topology.py/_layouts_for.BOOLOP.640b3833.json
new file mode 100644
index 0000000000..214c736e96
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_layouts_for.BOOLOP.640b3833.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_layouts_for BOOLOP 640b3833",
+  "killed_by": "tests/features_model.py",
+  "old": "        _positional(layout) if contradicted and layout.key in _LAYOUT_TEXT_POSITIONAL else layout",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`_positional(layout) if contradicted or layout.key in _LAYOUT_TEXT_POSITIONAL else layout`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_positional.RETURN_DEL.4ec84824.json b/tests/mutation_ledger/killed_by/topology.py/_positional.RETURN_DEL.4ec84824.json
new file mode 100644
index 0000000000..3862b712e8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_positional.RETURN_DEL.4ec84824.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_positional RETURN_DEL 4ec84824",
+  "killed_by": "tests/features_model.py",
+  "old": "    return dataclass_replace(layout, label=label, description=description, requirement=requirement)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_slot_labels.GUARD_OFF.693734d3.json b/tests/mutation_ledger/killed_by/topology.py/_slot_labels.GUARD_OFF.693734d3.json
new file mode 100644
index 0000000000..1b77348db2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_slot_labels.GUARD_OFF.693734d3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_slot_labels GUARD_OFF 693734d3",
+  "killed_by": "tests/features_model.py",
+  "old": "    if zone_emitters[\"lower_zone\"] == \"radiators\":",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_slot_labels.GUARD_OFF.fc3b397d.json b/tests/mutation_ledger/killed_by/topology.py/_slot_labels.GUARD_OFF.fc3b397d.json
new file mode 100644
index 0000000000..45d8a30115
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_slot_labels.GUARD_OFF.fc3b397d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_slot_labels GUARD_OFF fc3b397d",
+  "killed_by": "tests/env_drift.py",
+  "old": "    if not p.buffer_is_store:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_slot_labels.RETURN_DEL.526d50d4.json b/tests/mutation_ledger/killed_by/topology.py/_slot_labels.RETURN_DEL.526d50d4.json
new file mode 100644
index 0000000000..3ebfd70d69
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_slot_labels.RETURN_DEL.526d50d4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_slot_labels RETURN_DEL 526d50d4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return labels",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.19d00597.json b/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.19d00597.json
new file mode 100644
index 0000000000..323741dcf4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.19d00597.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_slot_lines GUARD_OFF 19d00597",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if slot[\"place\"] != place:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.e4322dcb.json b/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.e4322dcb.json
new file mode 100644
index 0000000000..c8da7b3dc0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_slot_lines.GUARD_OFF.e4322dcb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_slot_lines GUARD_OFF e4322dcb",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not slot[\"entity\"] and slot.get(\"manual_setpoint\") is not None:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/layout_edges.GUARD_OFF.ca80a601.json b/tests/mutation_ledger/killed_by/topology.py/layout_edges.GUARD_OFF.ca80a601.json
new file mode 100644
index 0000000000..bfb7a463c2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/layout_edges.GUARD_OFF.ca80a601.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:layout_edges GUARD_OFF ca80a601",
+  "killed_by": "tests/env_drift.py",
+  "old": "    if dhw:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.CMP_BOUND.d3739792.json b/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.CMP_BOUND.d3739792.json
new file mode 100644
index 0000000000..ba487e05e3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.CMP_BOUND.d3739792.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:outdoor_cop_miss_sek CMP_BOUND d3739792",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if cop_true <= 0.0 or cop_guess <= 0.0:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): CMP_BOUND (`if cop_true < 0.0 or cop_guess <= 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1; CMP_BOUND (`if cop_true <= 0.0 or cop_guess < 0.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.GUARD_OFF.d3739792.json b/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.GUARD_OFF.d3739792.json
new file mode 100644
index 0000000000..cc7c3f2d74
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/outdoor_cop_miss_sek.GUARD_OFF.d3739792.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:outdoor_cop_miss_sek GUARD_OFF d3739792",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if cop_true <= 0.0 or cop_guess <= 0.0:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/peak_miss_sek.RETURN_DEL.b2319fea.json b/tests/mutation_ledger/killed_by/topology.py/peak_miss_sek.RETURN_DEL.b2319fea.json
new file mode 100644
index 0000000000..9fb0d2e1f5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/peak_miss_sek.RETURN_DEL.b2319fea.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:peak_miss_sek RETURN_DEL b2319fea",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return max(0.0, (true_peak - blind_peak) * float(price_per_kw) / max(int(count), 1))",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/rank_sensor_advisor.GUARD_OFF.78863994.json b/tests/mutation_ledger/killed_by/topology.py/rank_sensor_advisor.GUARD_OFF.78863994.json
new file mode 100644
index 0000000000..e7808dde31
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/rank_sensor_advisor.GUARD_OFF.78863994.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:rank_sensor_advisor GUARD_OFF 78863994",
+  "killed_by": "tests/entities.py",
+  "old": "    if not candidates:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/rank_sensor_gaps.RETURN_DEL.d0d73124.json b/tests/mutation_ledger/killed_by/topology.py/rank_sensor_gaps.RETURN_DEL.d0d73124.json
new file mode 100644
index 0000000000..78b41ea995
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/rank_sensor_gaps.RETURN_DEL.d0d73124.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:rank_sensor_gaps RETURN_DEL d0d73124",
+  "killed_by": "tests/env_drift.py",
+  "old": "    return ranked",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.38068798.json b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.38068798.json
new file mode 100644
index 0000000000..c0a43e48d0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.38068798.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:render_text_summary GUARD_OFF 38068798",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if gap_lines:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.9415431e.json b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.9415431e.json
new file mode 100644
index 0000000000..645e4d6162
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.9415431e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:render_text_summary GUARD_OFF 9415431e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if valve:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.a97a8002.json b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.a97a8002.json
new file mode 100644
index 0000000000..b19ab4703e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/render_text_summary.GUARD_OFF.a97a8002.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:render_text_summary GUARD_OFF a97a8002",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if setup[\"two_zone\"]:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.GUARD_OFF.84888766.json b/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.GUARD_OFF.84888766.json
new file mode 100644
index 0000000000..ab0317a6ce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.GUARD_OFF.84888766.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:suggest_house_power_entity GUARD_OFF 84888766",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not entity_id:",
+  "reason": "Recorded by `mutant_run.py --spec` (R11-MUTPIN-topology): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.RETURN_DEL.da9e8e97.json b/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.RETURN_DEL.da9e8e97.json
new file mode 100644
index 0000000000..f9fbf87f76
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/suggest_house_power_entity.RETURN_DEL.da9e8e97.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:suggest_house_power_entity RETURN_DEL da9e8e97",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return None",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.39926352.json b/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.39926352.json
new file mode 100644
index 0000000000..e942d13603
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.39926352.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_window_peak GUARD_OFF 39926352",
+  "old": "    if not series:",
+  "reason": "Equivalent. With the guard off, an empty series reaches tariff.metering_windows as a size-0 array, which that function returns unchanged (its `house.size == 0` early return), and _window_peak's next guard `if windows.size == 0: return 0.0` returns the same 0.0; a non-empty series takes one path either way. The one input the two could tell apart is a numpy array, where `not series` raises: the only production caller, rank_sensor_gaps via peak_miss_sek, is fed lists (SensorGapAdvisorSensor._gaps passes sensor._numeric_samples' list, describe_setup the empty-tuple default). Driven by tools/audit/seat/mutant_run.py --spec with tests/guard_pins.py at the R11-MUTPIN-topology head: SURVIVED beside nine KILLED mutants of the module.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.e2ff8077.json b/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.e2ff8077.json
new file mode 100644
index 0000000000..97e6388fdc
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/topology.py/_window_peak.GUARD_OFF.e2ff8077.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_window_peak GUARD_OFF e2ff8077",
+  "old": "    if windows.size == 0:",
+  "reason": "Equivalent. The guard is reached only with a non-empty series (the `if not series` guard above returns first), and tariff.metering_windows never returns an empty array for a non-empty input: it returns the input itself when a window holds one step, and otherwise appends the head, the full windows and the tail, falling back to `np.array([house.mean()])` when no piece formed. So `windows.max()` never meets an empty array and the guard's arm is unreachable; it stays as the local guard against that cross-module contract changing. Driven by tools/audit/seat/mutant_run.py --spec with tests/guard_pins.py at the R11-MUTPIN-topology head: SURVIVED beside nine KILLED mutants of the module.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_survivors.json b/tests/mutation_survivors.json
index a90f642238..3596be297c 100644
--- a/tests/mutation_survivors.json
+++ b/tests/mutation_survivors.json
@@ -1219,31 +1219,6 @@
     "old": "        span = max(flow_set - floor_temp, 1e-6)",
     "run": "47725304194"
   },
-  "custom_components/heatpump_optimizer/topology.py:_slot_lines GUARD_OFF 19d00597": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "        if slot[\"place\"] != place:",
-    "run": "48199695425"
-  },
-  "custom_components/heatpump_optimizer/topology.py:_window_peak GUARD_OFF e2ff8077": {
-    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
-    "old": "    if windows.size == 0:",
-    "run": "48199695425"
-  },
-  "custom_components/heatpump_optimizer/topology.py:outdoor_cop_miss_sek CMP_BOUND d3739792": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "    if cop_true <= 0.0 or cop_guess <= 0.0:",
-    "run": "47457229117"
-  },
-  "custom_components/heatpump_optimizer/topology.py:render_text_summary GUARD_OFF a97a8002": {
-    "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
-    "old": "    if setup[\"two_zone\"]:",
-    "run": "47725304194"
-  },
-  "custom_components/heatpump_optimizer/topology.py:suggest_house_power_entity GUARD_OFF 84888766": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "        if not entity_id:",
-    "run": "47242562693"
-  },
   "custom_components/heatpump_optimizer/wear.py:wear_price_per_start CMP_BOUND cbef328b": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    if not np.isfinite(replacement_cost) or replacement_cost <= 0:",
diff --git a/tools/audit/seat/beat_jobs.py b/tools/audit/seat/beat_jobs.py
index 272b8d573e..ceb99b18a2 100644
--- a/tools/audit/seat/beat_jobs.py
+++ b/tools/audit/seat/beat_jobs.py
@@ -57,6 +57,13 @@ ROWS (the job table's `interval_s` in brackets):
                      orchestrator's to provision; the pass takes roster_lib's
                      writer lease once and starts no single op past
                      ROSTER_PASS_BUDGET_S.
+  postmerge-drain [120] one `postmerge.py drain --queue-state S` (the merges the
+                     train spooled under `S/postmerge.spool/`; a drain the train
+                     started holds the lock and this pass is a no-op): its
+                     `postmerge-drain: BACKLOG ...`, `OWED ...` and `UNREADABLE ...`
+                     lines to the digest, its other output appended to
+                     `S/postmerge.drain.log`; `postmerge-drain: UNREADABLE rc=<n>`
+                     when it fails. No spool directory: nothing runs.
   plan-beat [1800]   replan.py `--out`, then state_docs.py `--push --mirror
                      --plan`; `plan-beat: PLAN UNAVAILABLE` on a replan failure
                      or state_docs rc 1, `plan-beat: REFUSED` on its rc 2; on
@@ -200,7 +207,7 @@ from pathlib import Path
 
 sys.path.insert(0, str(Path(__file__).resolve().parent))
 
-ROWS = ("tick-digest", "owed-check", "roster-drain", "plan-beat", "gantt", "verdict-audit", "pulse",
+ROWS = ("tick-digest", "owed-check", "roster-drain", "postmerge-drain", "plan-beat", "gantt", "verdict-audit", "pulse",
         "cancel-sweep", "disk", "opener", "loop-cwd", "head-watch", "audit-dispatch", "outside-intake", "cp-owed", "churn", "bottleneck",
         "scorecard", "ci-attempt", "toolchain-promote", "darwin-selftest", "selftest-absorb")
 #: roster-drain starts no op past this many seconds into a pass; the rest wait for the next pass. At
@@ -428,6 +435,22 @@ def roster_drain(ctx: Ctx) -> None:
         write_job(ctx, "roster-drain", lines)  # an idle pass keeps the last drain's lines
 
 
+def postmerge_drain(ctx: Ctx) -> None:
+    """The backstop of the merges the train spooled: one postmerge.py drain pass
+    (that module owns the spool, the lock, the sync and the board lines)."""
+    if not (ctx.state / "postmerge.spool").is_dir():
+        return write_job(ctx, "postmerge-drain", [])
+    rc, out, err = ctx.py("tools/audit/seat/postmerge.py", "drain", "--queue-state", str(ctx.state))
+    lines = [ln for ln in out.splitlines() if ln.startswith("postmerge-drain: ")]  # mut:pmrelay
+    rest = [ln for ln in (out + err).splitlines() if ln and not ln.startswith("postmerge-drain: ")]
+    if rest:
+        with open(ctx.state / "postmerge.drain.log", "a") as fh:
+            fh.write("".join(f"{ln}\n" for ln in [f"beat {utc(ctx.now)}", *rest]))
+    if rc != 0:
+        lines.append(f"postmerge-drain: UNREADABLE rc={rc}: {(err.strip().splitlines() or [''])[-1][:300]}")
+    write_job(ctx, "postmerge-drain", lines)
+
+
 def plan_beat(ctx: Ctx) -> None:
     got = ctx.need("plan-beat", "plan_json", "plan_slots", "plan_seats", "state_mirror", "repo")
     if got is None:
@@ -882,6 +905,7 @@ def selftest_absorb(ctx: Ctx) -> None:
 
 
 RUN = {"tick-digest": tick_digest, "owed-check": owed_check, "roster-drain": roster_drain,
+       "postmerge-drain": postmerge_drain,
        "plan-beat": plan_beat, "gantt": gantt, "verdict-audit": verdict_audit, "pulse": pulse, "cancel-sweep": cancel_sweep, "disk": disk,
        "opener": opener, "loop-cwd": loop_cwd, "head-watch": head_watch, "audit-dispatch": audit_dispatch,
        "outside-intake": outside_intake, "cp-owed": cp_owed, "churn": churn, "bottleneck": bottleneck, "scorecard": scorecard,
diff --git a/tools/audit/seat/beat_jobs_selftest.py b/tools/audit/seat/beat_jobs_selftest.py
index ad7c349ac7..73f5804722 100644
--- a/tools/audit/seat/beat_jobs_selftest.py
+++ b/tools/audit/seat/beat_jobs_selftest.py
@@ -321,6 +321,33 @@ def cases(bj) -> dict[str, bool]:
     res["class_wait_s null control: a table at 60 beside a class row at 900 fails the pin"] = not (
         60 >= longest({"jobs": [{"class": "orch-checkout", "timeout_s": 900}]}))
 
+    # postmerge-drain: one postmerge.py drain pass, its board lines relayed
+    c, f = fresh(answers={"postmerge.py": (0, "drain x\n#7 done 1-7.json\n", "")})
+    bj.postmerge_drain(c)
+    res["postmerge-drain null: no spool directory runs nothing and writes nothing"] = not files(c) and not f.calls
+    (c.state / "postmerge.spool").mkdir()
+    bj.postmerge_drain(c)
+    a = f.calls[0] if f.calls else []
+    res["postmerge-drain null: a drain with no board line writes no digest line, its output to the drain log"] = (
+        f.ran("postmerge.py") == 1 and a[-3:] == ["drain", "--queue-state", str(c.state)] and digest(c) == ""
+        and "#7 done 1-7.json" in bj.read(c.state / "postmerge.drain.log"))
+    board_out = ("drain x\npostmerge-drain: BACKLOG 3 oldest 14m; last sync: roster_sync rc 3: ERROR [G-1]\n"
+                 "postmerge-drain: OWED #61 cccccccc carry: #61 R10-G2 text\n")
+    c, f = fresh(answers={"postmerge.py": (0, board_out, "")})
+    (c.state / "postmerge.spool").mkdir()
+    pre = "BACKLOG" not in digest(c)
+    bj.postmerge_drain(c)
+    res["postmerge-drain: the drain's BACKLOG and OWED lines reach the digest, nothing else"] = pre and digest(c) == (
+        "postmerge-drain: BACKLOG 3 oldest <age>; last sync: roster_sync rc 3: ERROR [G-1]\n"
+        "postmerge-drain: OWED #61 cccccccc carry: #61 R10-G2 text\n")
+    c, f = fresh(answers={"postmerge.py": (1, "", "Traceback\nboom\n")})
+    (c.state / "postmerge.spool").mkdir()
+    bj.postmerge_drain(c)
+    res["postmerge-drain: a drain that fails says so in the digest"] = digest(c) == "postmerge-drain: UNREADABLE rc=1: boom\n"
+    prow = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "postmerge-drain"]
+    res["postmerge-drain: the row is classless (its 1800 s timeout raises no class job's wait)"] = (
+        len(prow) == 1 and prow[0]["class"] is None and prow[0]["interval_s"] == 120)
+
     # plan-beat
     c, f = fresh()
     bj.plan_beat(c)
@@ -1484,6 +1511,9 @@ MUTANTS = {
                                   "darwin-selftest: a new cycle starts with an empty red list after a cycle that had REDs"),
     "no_per_run_remember": ('            ctx.remember("darwin-selftest.json", mem)  # after every run: a killed pass keeps what it ran\n', "",
                             "darwin-selftest: a pass killed partway keeps the runs it finished"),
+    "postmerge_relay_all": ('lines = [ln for ln in out.splitlines() if ln.startswith("postmerge-drain: ")]  # mut:pmrelay',
+                            'lines = [ln for ln in out.splitlines() if ln]  # mut:pmrelay',
+                            "postmerge-drain: the drain's BACKLOG and OWED lines reach the digest, nothing else"),
     "darwin_lease_not_released": ('        ctx.run([*gate, "slot-release"', '        (lambda *a: None)([*gate, "slot-release"',
                                   "darwin-selftest: the heavy slot is held around a detached worktree the row makes and removes"),
 }
diff --git a/tools/audit/seat/beatd.jobs.json b/tools/audit/seat/beatd.jobs.json
index c60e36c2d3..757ddecacc 100644
--- a/tools/audit/seat/beatd.jobs.json
+++ b/tools/audit/seat/beatd.jobs.json
@@ -62,6 +62,26 @@
       "class": "orch-checkout",
       "kind": "periodic"
     },
+    {
+      "name": "postmerge-drain",
+      "argv": [
+        "python3",
+        "-I",
+        "tools/audit/seat/beat_jobs.py",
+        "postmerge-drain",
+        "--state",
+        "$S"
+      ],
+      "cwd": "orch",
+      "interval_s": 120,
+      "timeout_s": 1800,
+      "heartbeat_s": null,
+      "env_pass": [
+        "GH_TOKEN"
+      ],
+      "class": null,
+      "kind": "periodic"
+    },
     {
       "name": "plan-beat",
       "argv": [
diff --git a/tools/audit/seat/instruments/beat_jobs.py.md b/tools/audit/seat/instruments/beat_jobs.py.md
index 66de93faba..108a5f9341 100644
--- a/tools/audit/seat/instruments/beat_jobs.py.md
+++ b/tools/audit/seat/instruments/beat_jobs.py.md
@@ -12,7 +12,7 @@
   into a pass, a refusal never retried, an op neither
   reported nor marked `UNRUN` and pending, a refusal by a worktree on no origin
   ref pending under one `CASCADE` line, `hold <tree-path> <op>` released once
-  main carries the path and `HOLD-STALE` after 24 h), `plan-beat` (`replan.py`
+  main carries the path and `HOLD-STALE` after 24 h), `postmerge-drain` (one `postmerge.py drain --queue-state S` pass over the merges the train spooled, a no-op while the train's own drain holds the lock: its `postmerge-drain: BACKLOG`, `OWED` and `UNREADABLE` lines, the rest of its output appended to `S/postmerge.drain.log`), `plan-beat` (`replan.py`
   then `state_docs.py --push --mirror --plan`, `PLAN MOVED` when the
   mirrored `PLAN.html` changed, and a `pages.yml` dispatch after a state push that
   landed, so `plan_public.py` republishes the public page), `gantt` (`sweep_gantt.py`'s `GANTT-SLIP` and
diff --git a/tools/audit/seat/instruments/beatd.py.md b/tools/audit/seat/instruments/beatd.py.md
index e9276bed8a..338bbf2359 100644
--- a/tools/audit/seat/instruments/beatd.py.md
+++ b/tools/audit/seat/instruments/beatd.py.md
@@ -6,7 +6,9 @@
   `timeout_s` and SIGKILL 10 s later unless the group has emptied, its leader
   gone or not, before the job lock drops; a `class: orch-checkout` job also holds
   `S/beatd/orch-checkout.lock`, waiting at most `class_wait_s` (default 60)
-  before `outcome=busy`. Every start, heartbeat and pass is a line of
+  before `outcome=busy`. A row with a long `timeout_s` is classless when it does not need
+  the checkout (`postmerge-drain`, 1800 s): a class row at that timeout would raise every
+  class job's `class_wait_s`, which `beat_jobs_selftest.py` pins at least the longest. Every start, heartbeat and pass is a line of
   `S/beatd/journal.log`. `status` prints one `JOB` line per job (`late` past
   `interval_s + timeout_s`, `idle` for a watch job with no instance) and the
   alarms `DOWN`, `ALERT lock-owner-dead`, `ALERT pulse-silent` (a `STOPPED`
diff --git a/tools/audit/seat/instruments/merge_train.py.md b/tools/audit/seat/instruments/merge_train.py.md
index 19126757bc..053d5cd69a 100644
--- a/tools/audit/seat/instruments/merge_train.py.md
+++ b/tools/audit/seat/instruments/merge_train.py.md
@@ -215,3 +215,12 @@
   `INFRA-RERUN <context> run <id> attempt 1`, never before the printed
   `reset_epoch` (else an hour after the last such job), and until then
   `INFRA-RED ... re-run due at <time>` with the red standing (V142).
+- After a merge the train spools the bookkeeping (`postmerge.py --defer --queue-state Q`,
+  Q = `$HPO_STATE_DIR`, never `--state-dir`), logs `#<pr> postmerge SPOOLED` and starts a
+  detached `postmerge.py drain` (stdin closed, output to `Q/postmerge.drain.log`, its own
+  session), so the next entry never waits on the roster write; a spool refusal runs the
+  synchronous form as before. A batch's serial pre-approvals (P628) run right after the
+  first proof push, beside the proof's jobs, once per batch (with no proof, before the
+  return to the merges). A proof wait's one-job pulse takes its p50/max from the check runs
+  of the last six completed proof runs, read once per wait; `TRAIN HOLD` is logged when the
+  hold is created or taken over, and a failed write is logged, never a silent refresh.
diff --git a/tools/audit/seat/instruments/postmerge.py.md b/tools/audit/seat/instruments/postmerge.py.md
index c3ff941bcd..42235830c1 100644
--- a/tools/audit/seat/instruments/postmerge.py.md
+++ b/tools/audit/seat/instruments/postmerge.py.md
@@ -10,3 +10,13 @@
   that fails is printed `OWED <step>: <why>`, opens `postmerge-owed` for the pull
   request and its full merge sha, never undoes the merge, and makes the exit
   non-zero after every step ran. `--dry-run` prints the exact comment and commands.
+  The train does not wait on it (R11-TRAIN-THROUGHPUT): `--defer` spools the merge under
+  the queue state Q (`--queue-state`, default `$HPO_STATE_DIR`, the beat's S) and `drain`
+  runs the spool under one lock: each record's steps once, then ONE `roster_sync.py
+  --apply` for the pass under the roster writer lease (no lease or a refused sync leaves
+  every record pending and queues no fallback), then the carry detector (`OWED carry
+  #<pr> <GROUP> <text>` for a body's `Carry: <GROUP>` item its destination lacks and the
+  sync did not refuse), each record to `done/` or `owed/`, and a re-list. Its last lines
+  are the `postmerge-drain` board lines `beat_jobs.py` relays (BACKLOG past 10 min,
+  OWED after three passes in a row with no sync, OWED per owed record whose ledger
+  event is open). `merge_pr.sh` keeps the synchronous form.
diff --git a/tools/audit/seat/merge_train.py b/tools/audit/seat/merge_train.py
index be5f255071..13ef089ccb 100644
--- a/tools/audit/seat/merge_train.py
+++ b/tools/audit/seat/merge_train.py
@@ -1902,6 +1902,20 @@ def launch_detached(argv: "list[str]", state: Path) -> "tuple[int, str]":
     return 0, f"rc {p.poll()}: {tail[:200]}"
 
 
+def detach(argv: "list[str]", log: Path) -> str:
+    """Start <argv> in its own session, stdin DEVNULL, stdout and stderr appended
+    to <log>, no other fd inherited: never a PIPE, on which `Train._run` would
+    wait for EOF. "" once started, else why."""
+    try:
+        log.parent.mkdir(parents=True, exist_ok=True)
+        with open(log, "a") as fh:
+            subprocess.Popen(argv, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT,
+                             start_new_session=True, close_fds=True)
+    except OSError as e:
+        return f"{e.__class__.__name__}: {e}"
+    return ""
+
+
 def is_draft(t: "Train", pr: int) -> bool:
     return t.out("gh", "pr", "view", str(pr), "--repo", t.repo, "--json", "isDraft", "--jq", ".isDraft") == "true"
 
@@ -2161,12 +2175,13 @@ def wire_quiet(a, opts: dict) -> None:
 BASELINE_JOBS = 6  # completed same-name runs the one-job pulse takes its p50 and max from
 
 
-def one_job_pulse(runs, now: float) -> "str | None":
+def one_job_pulse(runs, now: float, history=()) -> "str | None":
     """`CI waits on 1 job: <name> <e>m of p50 <p>m / max <m>m (normal)` when exactly
     one run of the listing is unfinished, else None. The baseline is the p50 and
     max duration of the last BASELINE_JOBS completed runs of the same name in the
-    SAME listing (no extra API call); a name with none completed prints
-    `no baseline`. Elapsed over the max reads `over max`, never a verdict to
+    listing and `history` (a proof wait passes the check runs of earlier proofs,
+    `Train.proof_history`: a proof's own listing never holds a completed run of
+    its one slow job); a name with none completed prints `no baseline`. Elapsed over the max reads `over max`, never a verdict to
     cancel (2026-11-11: two near-complete 2173-3623 s python jobs were cancelled
     as hung)."""
     runs = list(runs or ())
@@ -2186,8 +2201,8 @@ def one_job_pulse(runs, now: float) -> "str | None":
         a, b = ts(r.get("started_at")), ts(r.get("completed_at"))
         return None if a is None or b is None else b - a
 
-    done = sorted((r for r in runs if r.get("name") == name and r.get("status") == "completed"
-                   and secs(r) is not None), key=lambda r: r.get("completed_at") or "")
+    done = sorted((r for r in [*history, *runs] if r.get("name") == name and r.get("status") == "completed"
+                   and secs(r) is not None), key=lambda r: r.get("completed_at") or "")  # mut:history
     durs = sorted(secs(r) for r in done[-BASELINE_JOBS:])
     start = ts(job.get("started_at"))
     if start is None:
@@ -2208,7 +2223,8 @@ class Train:
                  approval_carry: bool = False, main_moved_tries: int = 0,
                  bot_prs: bool = False, pre_flight: bool = False,
                  free_holders: bool = False, critical=None, outside=None, hotfix=None,
-                 clock: "callable" = time.monotonic, wall: "callable" = time.time, stamp: bool = False) -> None:
+                 clock: "callable" = time.monotonic, wall: "callable" = time.time, stamp: bool = False,
+                 detach=None) -> None:
         self.repo, self.state, self.mandate, self.role = repo, state, mandate, role
         if base != "main" and not base.startswith("batch/"):
             raise ValueError(f"--base {base}: main, or a batch/ rehearsal base")
@@ -2224,6 +2240,12 @@ class Train:
         self.sleep, self.log, self.clock = sleep, log, clock
         self.wall = wall  # epoch seconds: the infra re-run's due time is a reset_epoch (V142)
         self.run = self._reads_retried(_jq_checked(self.run) if run and _JQ_CHECK else self.run)
+        # R11-TRAIN-THROUGHPUT: postmerge's queue state Q is the beat's S
+        # ($HPO_STATE_DIR, postmerge.queue_state's rule), never `state`; the
+        # drain is started detached (`detach`, read at the call: the self-test's
+        # `_self_test` replaces it with a recorder, so no fixture spawns a drain).
+        self.queue_state = Path(os.environ.get("HPO_STATE_DIR") or Path.home() / ".local/state/hpo")
+        self.detach = detach
         # `batch --skip-bad` only: a per-entry Stop is skipped and reported
         # rather than stopping the train. Default (False) stays fail-fast.
         self.skip_bad = skip_bad
@@ -2612,6 +2634,19 @@ class Train:
         code, par = self.run(["git", "rev-parse", f"{sha.group(1)}^1"])
         return (par.strip(), sha.group(1)) if code == 0 and is_sha(par.strip()) else None
 
+    def proof_history(self) -> "list[dict]":
+        """The check runs of the last BASELINE_JOBS completed proof runs (ci.yml on a
+        `batch/` branch): one runs listing and one check-run read per proof. []
+        on any failed read: the pulse then says `no baseline`, as before."""
+        code, o = self.run(["gh", "api", f"repos/{self.repo}/actions/workflows/ci.yml/runs?status=completed&per_page=50",
+                            "--jq", '.workflow_runs[] | select(.head_branch | startswith("batch/")) | .head_sha'])
+        if code:
+            return []
+        out: list = []
+        for h in list(dict.fromkeys(w for w in o.split() if is_sha(w)))[:BASELINE_JOBS]:
+            out += self._check_runs(h) or []
+        return out
+
     def _check_runs(self, h: str) -> "list[dict] | None":
         """One paged read of the check runs at <h>, parsed; None on a failed
         or unparseable read (wait_ci's fetch, shared with main_green's
@@ -2795,6 +2830,7 @@ class Train:
         held: list = []
         settle = 0
         k, deferring, last_def = 0, [], 0
+        hist = None  # a proof wait's baseline, read at its first beat (`proof_history`)
         while k < self.polls or (last_def and not deferring and k <= last_def + 2) or self._sibling_in_deadline(deferring):
             k += 1
             deferring = []
@@ -2868,7 +2904,9 @@ class Train:
                     done = sum(c.get("status") == "completed" for c in runs or ())
                 self.log(f"beat: waiting {what} (poll {k}, t+{int(now - start)}s, "
                          f"required: {req}, concluded: {done}/{req})")
-                pulse = one_job_pulse(runs, self.wall())
+                if hist is None:
+                    hist = self.proof_history() if (beat or "").startswith("proof ") else []
+                pulse = one_job_pulse(runs, self.wall(), hist)
                 if pulse:
                     self.log(pulse)
                 due = now + HEARTBEAT_SECONDS
@@ -3889,11 +3927,23 @@ class Train:
 
     def post_merge(self, pr: int) -> None:
         """The post-merge bookkeeping, by `postmerge.py` (the record-issue line, the
-        roster stage, the state docs, main's suite state). Its OWED lines are
-        logged and never undo or stop the merge; the tool itself opens the
-        ledger's `postmerge-owed` event for a step that failed."""
-        code, o = self.run([sys.executable, "-I", tool("postmerge"), str(pr), "--repo", self.repo,
-                            "--state-dir", str(self.state)])  # mut:postmerge
+        roster stage, main's suite state), off the merge path: the merge is
+        spooled (`--defer`) under the queue state and a detached `drain` runs
+        it, so the next entry never waits on the roster write
+        (R11-TRAIN-THROUGHPUT). A spool refusal runs the synchronous form, as
+        before: its OWED lines are logged and never undo or stop the merge; the
+        tool itself opens the ledger's `postmerge-owed` event for a step that
+        failed."""
+        pm, q = [sys.executable, "-I", tool("postmerge")], str(self.queue_state)
+        code, o = self.run([*pm, str(pr), "--repo", self.repo, "--queue-state", q, "--defer"])  # mut:postmerge
+        if code == 0:
+            self.log(f"#{pr} postmerge SPOOLED")
+            why = (self.detach or detach)([*pm, "drain", "--queue-state", q], self.queue_state / "postmerge.drain.log")
+            if why:
+                self.log(f"#{pr} postmerge drain not started ({why}); the beat's postmerge-drain row drains it")
+            return
+        self.log(f"#{pr} postmerge spool refused (rc={code}: {o.strip()[-160:]}); running it now")
+        code, o = self.run([*pm, str(pr), "--repo", self.repo, "--queue-state", q])
         for ln in o.splitlines()[-6:]:
             if ln.startswith(("OWED", "set-stage owed", "main ")):
                 self.log(f"#{pr} {ln}")
@@ -4119,8 +4169,9 @@ class Train:
             self.held = False
             self.log(f"NOT held: the hold ref was refused (rc={code}: {said.strip()[-160:]})")
             return
+        if method == "POST":  # a create, or a crashed train's take-over; a refresh is silent  # mut:holdlog
+            self.log(f"TRAIN HOLD {HOLD_REF} {sha[:8]}: the record beat waits")
         self.held = True
-        self.log(f"TRAIN HOLD {HOLD_REF} {sha[:8]}: the record beat waits")
 
     def hold_release(self) -> None:
         """Delete the hold ref at the closing line, so the record beat resumes.
@@ -4904,19 +4955,28 @@ class Train:
         item["grade_held"] = tree
         raise MainMoved("grade", why + "; recarry and wait CI")
 
-    def settle(self, tag: str, base: str, kept: list[dict], req: list[str]) -> tuple[list[dict], list[str], list[dict]]:
+    def settle(self, tag: str, base: str, kept: list[dict], req: list[str],
+               pushed=None) -> tuple[list[dict], list[str], list[dict]]:
         """The entries whose proof is green, their proofs, and the entries dropped
-        to go serial. B: two or more are proved; D: one merges unproved."""
+        to go serial. B: two or more are proved; D: one merges unproved.
+        `pushed` (batch: the serial entries' pre-approval, once) runs right after
+        the first proof's push, before its wait, so the approvals' `CI review`
+        runs start beside the proof's jobs; with no proof (D, or nothing to
+        prove) it runs before the return, ahead of any merge (R11-TRAIN-THROUGHPUT 3a)."""
         dropped: list[dict] = []
         n = 0
         while True:
             kept, proofs, conflicted = self.build(base, kept)
             dropped += conflicted
             if len(kept) < 2:
+                if pushed:
+                    pushed()
                 return kept, proofs, dropped
             n += 1
             branch = f"batch/{tag}-{n}"
             self.launch(branch, proofs[-1])
+            if pushed:
+                pushed()  # mut:pushfirst
             red = self.wait_ci(proofs[-1], only=req, beat=f"proof {branch}")
             self.log(f"proof batch/{tag}-{n} {proofs[-1][:8]} red={red}")
             if "TIMEOUT" in red:
@@ -5476,11 +5536,17 @@ class Train:
                         if s.step == "main" or not self.skip_bad:
                             raise
                         self.skip(a["pr"], s.step, s.why, s.cls, skipped_head(s, a))
-            if self.real and serial:
+            once: list = []
+
+            def pushed() -> None:
+                # P628's batch-start approvals, once per batch, after the proof push
+                if once or not (self.real and serial):
+                    return
+                once.append(1)
                 skipped = {s["pr"] for s in self.skipped[mine:]}
                 self.pre_approve([a for a in serial if a["pr"] not in skipped],
                                  len(entries) > len(serial), head_req)
-            kept, proofs, dropped = self.settle(tag, base, [a for a in entries if not a["route"]], req)
+            kept, proofs, dropped = self.settle(tag, base, [a for a in entries if not a["route"]], req, pushed)
             lone = kept[0]["pr"] if len(kept) == 1 else None  # the unproved merge, by number
             if lone:
                 self.log(f"#{kept[0]['pr']} D: a batch of one merges at its verdicted head, unproved; "
@@ -5670,7 +5736,12 @@ def sweep(t: Train, train_argv: "list[str]", add=train_add, ledger_log: "str | N
     return 0
 
 
+_DETACHED: list = []  # the self-test's record of each detached start: (argv, log)
+
+
 def _self_test() -> int:
+    global detach
+    detach = lambda argv, log: _DETACHED.append((list(argv), str(log))) and ""  # noqa: E731
     global _JQ_CHECK
     _JQ_CHECK = True
     sys.path.insert(0, str(ROOT / "tests"))
@@ -6047,6 +6118,17 @@ def _self_test() -> int:
     check("elapsed past the max reads over max, a name with no completed run reads no baseline",
           one_job_pulse(hist + [live], 50000 + 4000).endswith("(over max)")
           and one_job_pulse([live], 50000 + 600) == "CI waits on 1 job: codeql / Analyze (python) 10m, no baseline")
+    check("3b: a proof's own listing holds no completed run of its one slow job; the earlier proofs' "
+          "check runs (history) give the p50/max baseline",
+          one_job_pulse([live], 50000 + 2460, hist) == "CI waits on 1 job: codeql / Analyze (python) 41m of p50 47m / max 60m (normal)"
+          and one_job_pulse([live], 50000 + 2460, ()) == "CI waits on 1 job: codeql / Analyze (python) 41m, no baseline")
+    t_h = Train("o/r", Path("."), None, "", (), 1, sleep=lambda s: None, log=lambda ln: None, polls=1,
+                run=lambda argv, cwd=ROOT, stdin=None: (0, "\n".join(["a" * 40, "b" * 40, "a" * 40] + [c * 40 for c in "cdefg"])))
+    t_h._check_runs = lambda h: [{"name": "x", "sha": h}]
+    got = [r["sha"][0] for r in t_h.proof_history()]
+    t_h.run = lambda argv, cwd=ROOT, stdin=None: (1, "HTTP 502")
+    check("3b: proof_history reads the check runs of the last six distinct proof heads, [] on a failed listing",
+          got == list("abcdef") and t_h.proof_history() == [])
     check("null control: two unfinished jobs print no such line, and none unfinished neither",
           one_job_pulse(hist + [live, jr("tests", "queued", 50000)], 51000) is None
           and one_job_pulse(hist, 51000) is None)
@@ -7316,16 +7398,35 @@ def _self_test() -> int:
     check("after a merge the train runs postmerge.py once, for the merged pull request and its state dir",
           rc == 1 and not pm(calls) and (lambda r: r[0] == 0 and len(pm(r[2])) == 1
                                          and pm(r[2])[0][3:5] == ["7", "--repo"])(go({})))
+    _DETACHED.clear()
+    rc, lines, calls = go({})
+    q = os.environ.get("HPO_STATE_DIR") or str(Path.home() / ".local/state/hpo")
+    check("1 defer: the merge spools its bookkeeping under Q ($HPO_STATE_DIR, never the train's state dir), "
+          "logs SPOOLED and starts the drain detached -- no postmerge step runs on the merge path",
+          rc == 0 and [a[3:] for a in pm(calls)] == [["7", "--repo", "o/r", "--queue-state", q, "--defer"]]
+          and "#7 postmerge SPOOLED" in lines
+          and _DETACHED == [([sys.executable, "-I", tool("postmerge"), "drain", "--queue-state", q],
+                             str(Path(q) / "postmerge.drain.log"))])
+
+    pm_seen: list = []  # the wrapper answers postmerge itself, so the fake's call list never holds it
+
     def owed_pm(base_run):
         def run(argv, cwd=ROOT, stdin=None):
             if any("postmerge.py" in a for a in argv):
+                pm_seen.append(list(argv))
+                if "--defer" in argv:
+                    return 2, "postmerge #7 NOT SPOOLED: [Errno 28] No space left on device"
                 return 1, "OWED record: the #201 comment was refused\nset-stage owed R10-X " + "e" * 40
             return base_run(argv, cwd=cwd, stdin=stdin)
         return run
+    _DETACHED.clear()
     rc, lines, calls = go({}, wrap=owed_pm)
-    check("an owed post-merge step is logged and never undoes the merge: rc 0, the OWED line in the log, "
-          "the merge made", rc == 0 and merged(calls) and any(ln.startswith("#7 OWED record:") for ln in lines)
-          and any(ln.startswith("#7 set-stage owed R10-X ") for ln in lines))
+    check("1 defer null control: a spool refusal runs postmerge synchronously; an owed post-merge step is logged "
+          "and never undoes the merge: rc 0, the OWED line in the log, the merge made, no drain started",
+          rc == 0 and merged(calls) and any(ln.startswith("#7 OWED record:") for ln in lines)
+          and any(ln.startswith("#7 set-stage owed R10-X ") for ln in lines)
+          and any(ln.startswith("#7 postmerge spool refused (rc=2") for ln in lines)
+          and [a[-1] for a in pm_seen] == ["--defer", q] and not _DETACHED)
     # train-b5, #2290: eight silent refusals. Each is now logged in GitHub's
     # words, the stop names the last, and a base-moved refusal is recovered.
     REF = (1, "X Pull request tvofi/r#7 is not mergeable: the merge commit cannot be cleanly created.")
@@ -7509,6 +7610,8 @@ def _self_test() -> int:
           and commits[0] < creates[0] < merges[0] < deletes[0] < done[0]
           and "TRAIN HOLD refs/heads/train-hold" in " ".join(lines)
           and "TRAIN HOLD released" in lines)
+    check("3b: TRAIN HOLD is logged at the hold's creation only: every later refresh is silent",
+          len(commits) >= 2 and sum(ln.startswith("TRAIN HOLD refs/heads/train-hold ") for ln in lines) == 1)
     w = {"hold_sha": "f" * 40,
          "runs": [{"name": "fast", "status": "completed", "conclusion": "failure", "started_at": "1"}]}
     rc, lines, calls = go(w)
@@ -11704,6 +11807,13 @@ def _batch_self_test(check) -> None:
           "before the batch entry's merge, and its turn posts nothing (`already, at this head`)",
           w["rc"] == 0 and sorted(w["merged"]) == [1, 2] and pre is not None and m1 is not None and pre < m1
           and any(x.startswith("#2 approved (already, at this head") for x in ln))
+    w = go({1: {"a.txt": "A\n"}, 2: {"b.txt": "B\n"}, 3: {".github/workflows/t.yml": "x\n"}}, base="main",
+           setup=lambda w: w.update(strict="false", on_log=lambda ln: ln.startswith("#3 pre-approved at batch start")
+                                    and w.setdefault("pushed_at_pre", len(w["pushed"]))))
+    pre = [x for x in w["lines"] if x.startswith("#3 pre-approved at batch start")]
+    check("3a: the batch's serial pre-approval runs after the proof push (beside the proof's jobs), once, "
+          "and the batch still lands",
+          w["rc"] == 0 and sorted(w["merged"]) == [1, 2, 3] and w.get("pushed_at_pre") == 1 and len(pre) == 1)
     w = go(two, base="main", skip_bad=True, clock=ticking(),
            setup=lambda w: (gated(["red", "green"])(w), w.update(on_log=lambda ln: ln.startswith("SKIP #2")
                                                                   and w["heads"].update({2: "f" * 40}))))
diff --git a/tools/audit/seat/postmerge.py b/tools/audit/seat/postmerge.py
index 882fa42653..00cae6d9c8 100644
--- a/tools/audit/seat/postmerge.py
+++ b/tools/audit/seat/postmerge.py
@@ -1,11 +1,17 @@
 #!/usr/bin/env python3
 """After a merge: the bookkeeping no contract hands an agent (`standing-merge.md`).
 
-    python3 tools/audit/seat/postmerge.py [--repo O/R] [--state-dir D] [--dry-run] [--retry] <PR>
+    python3 tools/audit/seat/postmerge.py [--repo O/R] [--queue-state Q] [--dry-run] [--retry] <PR>
+    python3 tools/audit/seat/postmerge.py --defer [--repo O/R] [--queue-state Q] <PR>
+    python3 tools/audit/seat/postmerge.py drain [--queue-state Q]
     python3 tools/audit/seat/postmerge.py --self-test [--no-mutants]
 
-Both merge paths (`merge_pr.sh`, and `merge_train.py`'s landing) call it once
-the merge is confirmed. It runs, in order, and a failure in any is printed as
+Both merge paths call it once the merge is confirmed: `merge_pr.sh` runs it
+synchronously; `merge_train.py`'s landing spools it (`--defer`) and spawns a
+`drain`, so the next merge never waits on the roster write (DEFERRED below).
+Q, the QUEUE STATE, is `--queue-state` (`--state-dir` is the same option),
+default `$HPO_STATE_DIR`: the beat's S, never the train's own state dir. It
+runs, in order, and a failure in any is printed as
 `OWED <step>: <why>` and never undoes the merge or stops the next step:
 
   record   `record_beat.py`: one record-issue line from the fixed template, posted by
@@ -31,7 +37,7 @@ the merge is confirmed. It runs, in order, and a failure in any is printed as
            first, written `carries-open` over the pending marks, and the last
            mark closes it to `done` (roster_edit.close_discharged).
 
-THE QUEUE is `<state dir>/roster-drain.queue`, the file beat_jobs.py's
+THE QUEUE is `Q/roster-drain.queue`, the file beat_jobs.py's
 roster-drain row drains. Each line goes through roster_queue.py's `enqueue`:
 the editor's own refusal at the roster tip refuses it now (owed, with the
 reason), and its key is `postmerge_key(<merge sha>, <op>)`, so a line already
@@ -44,6 +50,33 @@ is not appended again. Each line is one newline-terminated `O_APPEND` write.
 The state docs are the plan-beat's alone (beat_jobs.py `plan-beat`): a second
 writer here raced it and its rejected push printed `OWED docs: rc 2: hi`.
 
+DEFERRED (R11-TRAIN-THROUGHPUT). `--defer` writes `Q/postmerge.spool/<ns>-<pr>.json`
+= `{v: 1, pr, repo, spooled_at}` with O_EXCL (a PR already pending appends
+nothing) and exits 0, or 2 when it cannot write, the caller's cue to run the
+synchronous form. `drain` takes `Q/postmerge.drain.lock` non-blocking (held:
+exit 0) and runs one pass over the spool, oldest first:
+  1. each record's steps but the sync (record, marks, main), once: their
+     outcome is kept in the record (`stepped`), so a pending record re-runs
+     none of them; a record of a version it does not know is left in place;
+  2. ONE `roster_sync.py --apply` for the whole pass (it reconciles every
+     merged pull request), under one roster_lib writer lease waited for at
+     most LEASE_WAIT_S. No lease, or a sync that exits non-zero: no fallback
+     op is queued (a stage the queue closes first is never a transition, so
+     the sync would append no `Carry: <GROUP>` item), every record stays
+     pending, and the pass is counted in `Q/postmerge.sync-refusals`;
+  3. after a clean sync, the CARRY DETECTOR: every `Carry: <GROUP>` item of a
+     merged body (carry_audit's parser, as roster_sync's carry_plan) must be in
+     its destination's carries, or named by that sync's `REFUSED Carry:` lines;
+     else `OWED carry #<pr> <GROUP> <text>`;
+  4. each record moves to `done/`, or to `owed/` with the ledger event open;
+     then unlock, re-list, and run again while a record not yet seen waits.
+SIGTERM finishes the current step and leaves the rest in the spool. Every
+drain run ends with the board lines beat_jobs.py's postmerge-drain row relays:
+`postmerge-drain: BACKLOG <n> oldest <m>m` past BACKLOG_AGE_S (naming the last
+sync refusal), `postmerge-drain: OWED sync refused <n> passes in a row: <why>`
+from REFUSED_PASSES_OWED on, and `postmerge-drain: OWED #<pr> <sha8> <why>` per
+`owed/` record whose ledger event is open.
+
 An owed step is opened in the ledger as the event `postmerge-owed`
 (`ledger.py open postmerge-owed <pr> <merge-sha40> <why>`); `--retry` after a
 fully clean run closes it (`ledger.py close postmerge-owed ... <how>`), the
@@ -53,10 +86,14 @@ lines. `--dry-run` prints the exact comment and every command and runs none.
 from __future__ import annotations
 
 import argparse
+import fcntl
+import json
 import os
 import re
 import shlex
+import signal
 import sys
+import time
 from pathlib import Path
 
 SEAT = Path(__file__).resolve().parent
@@ -71,6 +108,12 @@ DISPOSED = re.compile(r"^[ \t]*(?:[-*][ \t]+)?Carry (\d+): (built here|dismissed
 
 ROOT = rb.ROOT
 PY = [sys.executable, "-I"]
+SPOOL, DRAIN_LOCK, SYNC_REFUSALS = "postmerge.spool", "postmerge.drain.lock", "postmerge.sync-refusals"
+SPOOL_V = 1
+LEASE_WAIT_S = 600  # one pass's wait for the roster writer lease, then every record stays pending
+BACKLOG_AGE_S = 600  # a spool whose oldest record waited longer is a board line
+REFUSED_PASSES_OWED = 3  # passes in a row with no sync that make the board line OWED
+REFUSED_CARRY = re.compile(r"^roster_sync: REFUSED Carry: (\S+) from #(\d+):", re.M)
 
 
 def steps(pr: int, repo: str, state_dir: Path, sha: str, group: str) -> "list[tuple[str, list, bool]]":
@@ -147,16 +190,22 @@ def roster_check(checkout="."):
 
 
 def postmerge(pr: int, repo: str, state_dir: Path, dry: bool, retry: bool = False,
-              run=rb.sh, out=print, roster=None, check=None) -> int:
+              run=rb.sh, out=print, roster=None, check=None, sync: bool = True, kept=None) -> int:
+    """The steps for one merge. `sync=False` is the drain's: the roster sync is
+    left to its one pass, and `kept` receives sha, group, body and owed."""
     owed: "list[tuple[str, str]]" = []
+    kept = {} if kept is None else kept
+    kept["owed"] = owed
     try:
         f = rb.facts(pr, repo, run)
     except rb.Owed as e:
         out(f"OWED record: {e}")
+        owed.append(("record", str(e)))
         return 1  # no full sha: nothing below can name its subject
     sha = f["sha"]
     roster_now = roster if roster is not None else rb.load_roster(run)
     group = rb.resolve_group(roster_now, f["branch"], pr)
+    kept.update(sha=sha, group=group, body=f.get("body", ""))
     try:
         rb.record(pr, repo, state_dir, f, group, dry, run, out)
     except rb.Owed as e:
@@ -167,7 +216,7 @@ def postmerge(pr: int, repo: str, state_dir: Path, dry: bool, retry: bool = Fals
         if dry:
             out(f"DRY-RUN {name}: " + " ".join(argv))
             continue
-        code, o = run(argv)
+        code, o = (0, "the drain's one sync") if name == "stage" and not sync else run(argv)  # mut:defer-sync
         last = refusal_detail(o)
         if name == "main":
             out(f"main {last}")
@@ -212,12 +261,258 @@ def postmerge(pr: int, repo: str, state_dir: Path, dry: bool, retry: bool = Fals
     return 1 if owed else 0
 
 
+# ------------------------------------------------------------------ deferred
+
+def queue_state(value=None) -> Path:
+    """Q: the value given, else `$HPO_STATE_DIR`, else ~/.local/state/hpo."""
+    return Path(value or os.environ.get("HPO_STATE_DIR") or Path.home() / ".local/state/hpo")
+
+
+def utc(t: "float | None" = None) -> str:
+    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if t is None else t))
+
+
+def spool(q: Path, pr: int, repo: str, now_ns: "int | None" = None) -> "Path | None":
+    """Write one record for <pr>, O_EXCL; None when one is already pending."""
+    d = q / SPOOL
+    d.mkdir(parents=True, exist_ok=True)
+    if any(d.glob(f"*-{pr}.json")):
+        return None
+    path = d / f"{now_ns or time.time_ns()}-{pr}.json"
+    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
+    with os.fdopen(fd, "w") as fh:
+        json.dump({"v": SPOOL_V, "pr": pr, "repo": repo, "spooled_at": utc()}, fh)
+    return path
+
+
+def pending(q: Path) -> "list[Path]":
+    """The spool's records, oldest first (the name leads with the spool time in ns)."""
+    def key(p: Path):
+        head = p.name.split("-", 1)[0]
+        return (int(head) if head.isdigit() else 0, p.name)
+    return sorted((p for p in (q / SPOOL).glob("*.json") if p.is_file()), key=key)
+
+
+def read_record(path: Path) -> "tuple[dict | None, str]":
+    """(record, "") or (None, why): unreadable, or a version this drain does not know."""
+    try:
+        d = json.loads(path.read_text())
+    except (OSError, ValueError) as e:
+        return None, f"unreadable ({e.__class__.__name__})"
+    if not isinstance(d, dict) or d.get("v") != SPOOL_V or not isinstance(d.get("pr"), int):  # mut:version
+        return None, f"record version {d.get('v') if isinstance(d, dict) else None!r} unknown"
+    return d, ""
+
+
+def rewrite(path: Path, d: dict) -> None:
+    tmp = path.with_name(f".{path.name}.{os.getpid()}")
+    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
+    with os.fdopen(fd, "w") as fh:
+        json.dump(d, fh)
+    os.replace(tmp, path)
+
+
+def carry_owed(body: str, roster: "dict | None", pr: int, refused: "set[tuple[int, str]]") -> "list[tuple[str, str]]":
+    """(GROUP, text) of each `Carry: <GROUP>` item of <body> that its destination
+    does not hold and the sync's REFUSED lines do not name: roster_sync's own
+    parser, normalisation and same-finding rule (`carry_plan`, `already_carried`)."""
+    import roster_sync as rs
+    groups = roster_lib.groups_of(roster or {"groups": []})
+    owed = []
+    for row in rs.carry_audit.audit(body or "", [], rs.carry_audit.Dests(roster or {"groups": []}, set()))["rows"]:
+        for dest in row["dests"]:
+            if not rs.carry_audit.GROUP_TOK.match(dest) or (pr, dest) in refused:
+                continue
+            text = " ".join(rs.BULLET.sub("", row["text"], count=1).split())
+            carries = (groups.get(dest) or {}).get("carry") or []
+            if text in carries or rs.already_carried(carries, text, row["id"]) is not None:
+                continue
+            owed.append((dest, text))
+    return owed
+
+
+def fresh_roster(run=rb.sh) -> "dict | None":
+    """The round's roster after a fetch of its branch: the sync just pushed it."""
+    ref = roster_lib.round_ref(lambda argv: run(["git", *argv]))
+    if ref:
+        run(["git", "fetch", "-q", "origin", ref.split("/", 1)[1]])
+    return rb.load_roster(run)
+
+
+def refusals(q: Path) -> dict:
+    try:
+        d = json.loads((q / SYNC_REFUSALS).read_text())
+        return d if isinstance(d, dict) else {}
+    except (OSError, ValueError):
+        return {}
+
+
+def no_sync(q: Path, why: str, out) -> str:
+    """Count one pass with no clean sync; every record stays pending."""
+    n = int(refusals(q).get("n") or 0) + 1
+    rewrite(q / SYNC_REFUSALS, {"n": n, "why": why[:300], "at": utc()})
+    out(f"sync not done ({n} pass(es) in a row): {why[:300]}; every record stays pending")
+    return "pending"
+
+
+def drain_pass(q: Path, recs: "list[Path]", run=rb.sh, out=print, lease=None, roster_load=None,
+               check=None, stop=None) -> str:
+    """One pass over <recs> (see DEFERRED): 'done', 'pending', 'stopped' or 'none'."""
+    lease = lease or roster_lib.writer_lease
+    roster_load = roster_load or fresh_roster
+    stop = stop or [False]
+    roster, chk = None, check
+    stepped = []
+    for path in recs:
+        if stop[0]:
+            return "stopped"
+        d, why = read_record(path)
+        if d is None:
+            continue
+        if "stepped" not in d:
+            if roster is None:
+                roster, chk = roster_load(run), chk or roster_check()
+            kept: dict = {}
+            lines: list = []
+            postmerge(d["pr"], d.get("repo") or rb.DEFAULT_REPO, q, False, run=run, out=lines.append,
+                      roster=roster, check=chk, sync=False, kept=kept)
+            for ln in lines:
+                out(f"#{d['pr']} {ln}")
+            d["stepped"] = {k: kept.get(k) for k in ("sha", "group", "body")}
+            d["stepped"]["owed"] = [list(o) for o in kept.get("owed", [])]
+            rewrite(path, d)
+        stepped.append((path, d))
+    if not stepped:
+        return "none"
+    if stop[0]:
+        return "stopped"
+    fd = lease(q, LEASE_WAIT_S)
+    if fd is None:
+        return no_sync(q, f"the roster writer lease was not obtained in {LEASE_WAIT_S}s", out)
+    try:
+        said = []
+        for repo in dict.fromkeys(d.get("repo") or rb.DEFAULT_REPO for _, d in stepped):  # mut:one-sync
+            code, o = run([*PY, f"{SEAT}/roster_sync.py", "--repo", repo, "--apply"])
+            said.append(o)
+            if code != 0:
+                return no_sync(q, f"roster_sync rc {code}: {refusal_detail(o)}", out)
+    finally:
+        os.close(fd)
+    if (q / SYNC_REFUSALS).exists():
+        (q / SYNC_REFUSALS).unlink()
+    out("sync clean: one roster_sync for " + " ".join(f"#{d['pr']}" for _, d in stepped))
+    refused = {(int(n), dest) for t in said for dest, n in REFUSED_CARRY.findall(t)}
+    after = roster_load(run)
+    for path, d in stepped:
+        st, pr = d["stepped"], d["pr"]
+        owed = [tuple(o) for o in st.get("owed") or []]
+        for dest, text in carry_owed(st.get("body") or "", after, pr, refused):  # mut:detector
+            out(f"OWED carry #{pr} {dest} {text[:200]}")
+            owed.append(("carry", f"#{pr} {dest} {text[:120]}"))
+        if owed and st.get("sha") and any(n == "carry" for n, _ in owed):
+            run([*PY, f"{SEAT}/ledger.py", "open", "postmerge-owed", str(pr), st["sha"],
+                 "; ".join(f"{n}: {w}" for n, w in owed)[:300]])
+        d["stepped"]["owed"] = [list(o) for o in owed]
+        rewrite(path, d)
+        dest_dir = q / SPOOL / ("owed" if owed else "done")
+        dest_dir.mkdir(exist_ok=True)
+        path.rename(dest_dir / path.name)
+        out(f"#{pr} {'OWED' if owed else 'done'} {path.name}")
+    return "done"
+
+
+def drain(q: Path, run=rb.sh, out=print, lease=None, roster_load=None, check=None, stop=None,
+          hook=None, now=time.time) -> int:
+    """Lock, pass, unlock, re-list: again while a record this run has not seen waits."""
+    stop = stop or [False]
+    (q / SPOOL).mkdir(parents=True, exist_ok=True)
+    seen: set = set()
+    while not stop[0]:
+        fd = os.open(q / DRAIN_LOCK, os.O_RDWR | os.O_CREAT, 0o600)
+        try:
+            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
+        except BlockingIOError:
+            os.close(fd)
+            out("drain: another drainer holds the lock; it re-lists before it exits")
+            break
+        try:
+            recs = pending(q)
+            if any(p.name not in seen for p in recs):
+                seen |= {p.name for p in recs}
+                drain_pass(q, recs, run, out, lease, roster_load, check, stop)
+            if hook:
+                hook()  # the self-test's seam: a record spooled after the listing, before the unlock
+        finally:
+            fcntl.flock(fd, fcntl.LOCK_UN)
+            os.close(fd)
+        if not any(p.name not in seen for p in pending(q)):  # mut:relist
+            break
+    for ln in board(q, now()):
+        out(ln)
+    return 0
+
+
+def open_owed(q: Path) -> "set | None":
+    """{(pr, sha)} of the open postmerge-owed events in Q's ledger; None when unreadable."""
+    try:
+        import ledger
+        rows, _ = ledger.fold(ledger.events(q, str(q / "cloud-relay.log")))
+    except Exception:  # noqa: BLE001 - an unreadable ledger reports every owed record
+        return None
+    return {(subj, sha) for kind, subj, sha, *_ in rows if kind == "postmerge-owed"}
+
+
+def board(q: Path, now: float) -> "list[str]":
+    """The postmerge-drain row's lines: BACKLOG, a refusal streak, owed records."""
+    lines = []
+    recs, ref = pending(q), refusals(q)
+    for p in recs:
+        d, why = read_record(p)
+        if d is None:
+            lines.append(f"postmerge-drain: UNREADABLE {p.name} {why}; left in place")
+    if recs:
+        head = recs[0].name.split("-", 1)[0]
+        age = now - int(head) / 1e9 if head.isdigit() else float("inf")
+        if age > BACKLOG_AGE_S:  # mut:backlog
+            lines.append(f"postmerge-drain: BACKLOG {len(recs)} oldest {int(min(age, 1e9) // 60)}m"
+                         + (f"; last sync: {ref.get('why')}" if ref else ""))
+    if int(ref.get("n") or 0) >= REFUSED_PASSES_OWED:
+        lines.append(f"postmerge-drain: OWED sync refused {ref['n']} passes in a row: {ref.get('why')}")
+    owed_dir = q / SPOOL / "owed"
+    live = open_owed(q) if owed_dir.is_dir() else set()
+    for p in sorted(owed_dir.glob("*.json")) if owed_dir.is_dir() else ():
+        try:
+            d = json.loads(p.read_text())
+        except (OSError, ValueError):
+            continue
+        st = d.get("stepped") or {}
+        sha = st.get("sha") or ""
+        pr = str(d.get("pr"))
+        # sha known: its event; none and stepped: the merge was unreadable, so no event names
+        # it and it is always reported; not stepped: a record the overlay drainer moved.
+        if live is not None and not ((pr, sha) in live if sha else bool(st) or any(s == pr for s, _ in live)):
+            continue
+        why = "; ".join(f"{n}: {w}" for n, w in st.get("owed") or []) or "owed by the drain"
+        lines.append(f"postmerge-drain: OWED #{pr} {sha[:8] or '-'} {why[:200]}")
+    return lines
+
+
 def main(argv=None) -> int:
+    argv = sys.argv[1:] if argv is None else list(argv)
+    if argv[:1] == ["drain"]:
+        dp = argparse.ArgumentParser(prog="postmerge.py drain")
+        dp.add_argument("--queue-state", "--state-dir", dest="q")
+        q = queue_state(dp.parse_args(argv[1:]).q)
+        os.environ["HPO_STATE_DIR"] = str(q)  # the ledger and every step read the one Q
+        stop = [False]
+        signal.signal(signal.SIGTERM, lambda *_: stop.__setitem__(0, True))
+        print(f"drain {utc()} pid={os.getpid()} Q={q}", flush=True)
+        return drain(q, out=lambda ln: print(ln, flush=True), stop=stop)
     ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
     ap.add_argument("pr", nargs="?", type=int)
     ap.add_argument("--repo", default=rb.DEFAULT_REPO)
-    ap.add_argument("--state-dir", default=os.environ.get("HPO_STATE_DIR")
-                    or str(Path.home() / ".local/state/hpo"))
+    ap.add_argument("--queue-state", "--state-dir", dest="state_dir", default=None)
+    ap.add_argument("--defer", action="store_true", help="spool the merge for `drain`; exit 2 when it cannot")
     ap.add_argument("--dry-run", action="store_true")
     ap.add_argument("--retry", action="store_true", help="a rerun of an owed merge: a clean run closes the event")
     ap.add_argument("--self-test", action="store_true")
@@ -227,7 +522,16 @@ def main(argv=None) -> int:
         return self_test(mutants=not a.no_mutants)
     if a.pr is None:
         ap.error("give the merged <PR>")
-    return postmerge(a.pr, a.repo, Path(a.state_dir), a.dry_run, a.retry)
+    q = queue_state(a.state_dir)
+    if a.defer:
+        try:
+            path = spool(q, a.pr, a.repo)
+        except OSError as e:
+            print(f"postmerge #{a.pr} NOT SPOOLED: {e}")
+            return 2
+        print(f"postmerge #{a.pr} SPOOLED {path.name}" if path else f"postmerge #{a.pr} already spooled")
+        return 0
+    return postmerge(a.pr, a.repo, q, a.dry_run, a.retry)
 
 
 #: (site, replacement, the case it must turn red), each run on a temp copy.
@@ -249,6 +553,28 @@ MUTANTS = {
     "stage_not_queued": ('            queued = marks + ([f"set-stage {group} done --at-sha {sha}"] if code != 0 else [])',
                          '            queued = marks',
                          "(i) a refused or raced stage queues exactly one terminated line for the merge, owing nothing"),
+    "defer_syncs_per_record": ("if name == \"stage\" and not sync else run(argv)  # mut:defer-sync",
+                               "if False else run(argv)  # mut:defer-sync",
+                               "1 one sync: three records, exactly one roster_sync for the pass, none per record"),
+    "defer_fallback_queued": ("        code, o = (0, \"the drain's one sync\") if",
+                              "        code, o = (1, \"the drain's one sync\") if",
+                              "1 lease: no lease in its wait -> no sync, no set-stage queued, every record pending"),
+    "sync_per_record": ("        for repo in dict.fromkeys(d.get(\"repo\") or rb.DEFAULT_REPO for _, d in stepped):  # mut:one-sync",
+                        "        for repo in [d.get(\"repo\") or rb.DEFAULT_REPO for _, d in stepped]:  # mut:one-sync",
+                        "1 one sync: three records, exactly one roster_sync for the pass, none per record"),
+    "no_relist": ("        if not any(p.name not in seen for p in pending(q)):  # mut:relist",
+                  "        if True:  # mut:relist",
+                  "1 re-list: a record spooled between the listing and the unlock is drained in the same run"),
+    "no_detector": ("in carry_owed(st.get(\"body\") or \"\", after, pr, refused):  # mut:detector",
+                    "in []:  # mut:detector",
+                    "1 detector: a Carry: <GROUP> item its destination lacks after the sync is OWED carry, ledger opened"),
+    "no_version_check": ("d.get(\"v\") != SPOOL_V or not isinstance(d.get(\"pr\"), int):  # mut:version",
+                         "not isinstance(d.get(\"pr\"), int):  # mut:version",
+                         "1 version: a v2 record is left in place and reported; the v1 beside it drains"),
+    "backlog_inverted": ("        if age > BACKLOG_AGE_S:  # mut:backlog", "        if age <= BACKLOG_AGE_S:  # mut:backlog",
+                         "1 board null control: a fresh spool prints no BACKLOG line"),
+    "q_ignored": ("    return Path(value or os.environ.get(", "    return Path(os.environ.get(",
+                  "Q is the value given, else $HPO_STATE_DIR (null control: unset reads the env, never a train dir)"),
 }
 
 
@@ -466,6 +792,7 @@ def self_test(mutants: bool = True) -> int:
           handed(owner) == [], handed(owner))
     check("a contract handing an agent `roster_sync.py --apply` is caught (null control)",
           handed(owner + "\n- After each merge: run `roster_sync.py --apply`.") == ["roster_sync.py"])
+    _drain_self_test(check, fake, full)
     if mutants:
         src = Path(__file__).read_text()
         code_part, sep, table = src.partition("\n#: (site, replacement")  # sites are counted in the code, not this table
@@ -488,5 +815,193 @@ def self_test(mutants: bool = True) -> int:
     return 1 if fails else 0
 
 
+def _drain_self_test(check, fake, full) -> None:
+    """R11-TRAIN-THROUGHPUT item 1: --defer, the drain pass and its board lines."""
+    import tempfile
+    import ledger
+    ros = {"groups": [{"group": "R10-X", "resume": {"branch": "fix/r10-x"}, "carry": ["held one"]},
+                      {"group": "R10-G2", "resume": {"branch": "fix/r10-g2", "stage": "in-progress"},
+                       "carry": ["G2 already holds this finding text. Carry: R10-G2"]}]}
+    bodies = {}
+    real = rb.facts
+
+    def facts(pr, repo, run):
+        if pr == 99:
+            raise rb.Owed("#99 could not be read (HTTP 502)")
+        return {"sha": full, "branch": "fix/r10-x", "issues": [], "body": bodies.get(pr, "")}
+
+    def drained(st, rc=None, said=None, lease=lambda q, w: os.open(os.devnull, os.O_RDONLY), hook=None,
+                stop=None, now=None, roster=ros):
+        run, log = fake(rc, said)
+        lines: list = []
+        rb.facts = facts
+        try:
+            code = drain(Path(st), run, lines.append, lease, lambda r: roster, lambda argv: None, stop, hook,
+                         (lambda: now) if now else time.time)
+        finally:
+            rb.facts = real
+        return code, lines, [" ".join(map(str, a)) for a in log]
+
+    def spooled(st, *prs, ns=None):
+        return [spool(Path(st), pr, rb.DEFAULT_REPO, (ns or time.time_ns()) + i) for i, pr in enumerate(prs)]
+
+    def where(st):
+        d = Path(st) / SPOOL
+        return {k: sorted(int(x.name.split("-")[1][:-5]) for x in (d / k if k else d).glob("*.json"))
+                for k in ("", "done", "owed")}
+
+    old_env = os.environ.get("HPO_STATE_DIR")
+    os.environ["HPO_STATE_DIR"] = "/x/beat-s"
+    try:
+        check("Q is the value given, else $HPO_STATE_DIR (null control: unset reads the env, never a train dir)",
+              queue_state("/q") == Path("/q") and queue_state(None) == Path("/x/beat-s"))
+    finally:
+        if old_env is None:
+            os.environ.pop("HPO_STATE_DIR", None)
+        else:
+            os.environ["HPO_STATE_DIR"] = old_env
+    with tempfile.TemporaryDirectory() as st:
+        said: list = []
+        import contextlib
+        import io
+        for _ in range(2):
+            buf = io.StringIO()
+            with contextlib.redirect_stdout(buf):
+                rc = main(["7", "--repo", "o/r", "--queue-state", st, "--defer"])
+            said.append((rc, buf.getvalue().strip()))
+        recs = pending(Path(st))
+        d0, _ = read_record(recs[0]) if recs else (None, "")
+        check("--defer spools one v1 record {v, pr, repo, spooled_at}; a second defer for the PR appends nothing",
+              [r for r, _ in said] == [0, 0] and len(recs) == 1 and set(d0 or {}) == {"v", "pr", "repo", "spooled_at"}
+              and said[0][1].startswith("postmerge #7 SPOOLED ") and said[1][1] == "postmerge #7 already spooled",
+              (said, recs))
+        code, lines, log = drained(st)
+        check("1 one dir: a record the train path spooled under Q is drained by the drain the beat row runs",
+              code == 0 and where(st) == {"": [], "done": [7], "owed": []}
+              and sum("roster_sync.py" in c for c in log) == 1, (where(st), lines))
+    with tempfile.TemporaryDirectory() as st:
+        (Path(st) / "q").write_text("a file, not a directory")
+        buf = io.StringIO()
+        with contextlib.redirect_stdout(buf):
+            rc = main(["7", "--queue-state", str(Path(st) / "q"), "--defer"])
+        check("a spool that cannot be written exits 2, the caller's cue for the synchronous form",
+              rc == 2 and "NOT SPOOLED" in buf.getvalue(), buf.getvalue())
+    with tempfile.TemporaryDirectory() as st:
+        spooled(st, 11, 12, 13)
+        code, lines, log = drained(st)
+        syncs = sum("roster_sync.py" in c for c in log)
+        check("1 one sync: three records, exactly one roster_sync for the pass, none per record",
+              syncs == 1 and where(st)["done"] == [11, 12, 13] and not (Path(st) / QUEUE).exists(), (syncs, lines))
+    with tempfile.TemporaryDirectory() as st:
+        spooled(st, 11)
+        code, lines, log = drained(st)
+        check("1 one sync null control: one record, one roster_sync",
+              sum("roster_sync.py" in c for c in log) == 1, log)
+    with tempfile.TemporaryDirectory() as st:
+        spooled(st, 21)
+        late = []
+        code, lines, log = drained(st, hook=lambda: late or late.append(spooled(st, 22)))
+        check("1 re-list: a record spooled between the listing and the unlock is drained in the same run",
+              where(st)["done"] == [21, 22] and sum("roster_sync.py" in c for c in log) == 2, (where(st), lines))
+    with tempfile.TemporaryDirectory() as st:
+        code, lines, log = drained(st)
+        check("1 re-list null control: an empty spool exits 0, runs nothing and writes no record",
+              code == 0 and not log and where(st) == {"": [], "done": [], "owed": []} and lines == [], (lines, log))
+    with tempfile.TemporaryDirectory() as st:
+        spooled(st, 31, 32)
+        code, lines, log = drained(st, rc={"roster_sync.py": 1}, lease=lambda q, w: None)
+        check("1 lease: no lease in its wait -> no sync, no set-stage queued, every record pending",
+              not any("roster_sync.py" in c for c in log) and not (Path(st) / QUEUE).exists()
+              and where(st)[""] == [31, 32] and refusals(Path(st)).get("n") == 1, (lines, log))
+        code, lines, log = drained(st)
+        steps = sum("gh_comment.py" in c for c in log)
+        check("... the next pass with the lease free syncs at once, re-running no record step",
+              where(st)["done"] == [31, 32] and sum("roster_sync.py" in c for c in log) == 1 and steps == 0
+              and not (Path(st) / SYNC_REFUSALS).exists(), (lines, log))
+    gate = "roster_edit: LINT GATE REFUSED the push\n  ERROR   [G-1] cite: a.py:9 moved\nTOTAL: 1 error(s)\n"
+    with tempfile.TemporaryDirectory() as st:
+        t0 = time.time_ns()
+        spooled(st, 41, ns=t0)
+        for i in range(REFUSED_PASSES_OWED):
+            code, lines, log = drained(st, rc={"roster_sync.py": 3}, said={"roster_sync.py": gate},
+                                       now=t0 / 1e9 + 60)
+            if i == 0:
+                first = list(lines)
+        late = board(Path(st), t0 / 1e9 + BACKLOG_AGE_S + 120)
+        check("sync refused: records stay pending, nothing is queued, one refusal is no OWED line",
+              where(st)[""] == [41] and not (Path(st) / QUEUE).exists()
+              and not any("OWED sync" in l for l in first) and not any("BACKLOG" in l for l in first), first)
+        check(f"sync refused {REFUSED_PASSES_OWED} passes in a row: OWED; BACKLOG names the refusal's ERROR line",
+              any(l.startswith(f"postmerge-drain: OWED sync refused {REFUSED_PASSES_OWED} passes") for l in late)
+              and any(l.startswith("postmerge-drain: BACKLOG 1 oldest 12m") and "[G-1] cite" in l for l in late),
+              late)
+    with tempfile.TemporaryDirectory() as st:
+        spooled(st, 51)
+        check("1 board null control: a fresh spool prints no BACKLOG line",
+              board(Path(st), time.time()) == [], board(Path(st), time.time()))
+    with tempfile.TemporaryDirectory() as st:
+        bodies[61] = "## Forward-carry\n\n- the drain leaves a carry. Carry: R10-G2\n"
+        bodies[62] = "## Forward-carry\n\n- G2 already holds this finding text. Carry: R10-G2\n"
+        bodies[63] = "## Forward-carry\n\n- a carry the sync refused. Carry: R10-G2\n"
+        spooled(st, 61, 62, 63)
+        said = {"roster_sync.py": "roster_sync: REFUSED Carry: R10-G2 from #63: the destination is done\n"}
+        code, lines, log = drained(st, said=said)
+        check("1 detector: a Carry: <GROUP> item its destination lacks after the sync is OWED carry, ledger opened",
+              where(st)["owed"] == [61] and any(l.startswith("OWED carry #61 R10-G2 ") for l in lines)
+              and any("ledger.py open postmerge-owed 61 " in c and "carry: #61 R10-G2" in c for c in log), (lines, log))
+        check("1 detector null control: a carry its destination holds, or one the sync's REFUSED line names, owes nothing",
+              where(st)["done"] == [62, 63] and not any(l.startswith(("OWED carry #62", "OWED carry #63")) for l in lines),
+              lines)
+        home = Path(st)
+        ledger.record(home, str(home / "cloud-relay.log"), "open", "postmerge-owed", "61", full, "carry")
+        open_lines = board(home, time.time())
+        ledger.record(home, str(home / "cloud-relay.log"), "close", "postmerge-owed", "61", full, "fixed")
+        check("board: an owed record whose ledger event is open is OWED #<pr> <sha8>; closed, none",
+              any(l.startswith(f"postmerge-drain: OWED #61 {full[:8]} carry: #61 R10-G2") for l in open_lines)
+              and not any("OWED #61" in l for l in board(home, time.time())), open_lines)
+    with tempfile.TemporaryDirectory() as st:
+        spooled(st, 99)
+        code, lines, log = drained(st)
+        got = board(Path(st), time.time())
+        check("board: a merge the drain could not read is owed with no ledger event, and reported all the same",
+              where(st)["owed"] == [99] and not any("ledger.py open" in c for c in log)
+              and got == ["postmerge-drain: OWED #99 - record: #99 could not be read (HTTP 502)"], got)
+    with tempfile.TemporaryDirectory() as st:
+        (Path(st) / SPOOL).mkdir(parents=True)
+        (Path(st) / SPOOL / "1-71.json").write_text(json.dumps({"v": 2, "pr": 71, "repo": "o/r"}))
+        spooled(st, 72)
+        code, lines, log = drained(st)
+        check("1 version: a v2 record is left in place and reported; the v1 beside it drains",
+              where(st) == {"": [71], "done": [72], "owed": []}
+              and any(l.startswith("postmerge-drain: UNREADABLE 1-71.json record version 2") for l in lines), lines)
+    with tempfile.TemporaryDirectory() as st:
+        spooled(st, 81, 82)
+        stop = [False]
+        run0, _ = fake()
+
+        def stopping(argv, stdin=None, cwd=None):
+            stop[0] = True  # SIGTERM lands during the first record's steps
+            return run0(argv, stdin, cwd)
+        rb.facts = facts
+        try:
+            drain(Path(st), stopping, [].append, lambda q, w: os.open(os.devnull, os.O_RDONLY), lambda r: ros,
+                  lambda argv: None, stop)
+        finally:
+            rb.facts = real
+        check("SIGTERM: the current step finishes, the rest stay in the spool, no sync runs",
+              where(st)[""] == [81, 82] and "stepped" in json.loads(pending(Path(st))[0].read_text())
+              and "stepped" not in json.loads(pending(Path(st))[1].read_text()), where(st))
+    with tempfile.TemporaryDirectory() as st:
+        spooled(st, 91)
+        fd = os.open(Path(st) / DRAIN_LOCK, os.O_RDWR | os.O_CREAT, 0o600)
+        fcntl.flock(fd, fcntl.LOCK_EX)
+        try:
+            code, lines, log = drained(st)
+        finally:
+            os.close(fd)
+        check("a held drain lock: exit 0, nothing run, the record left for the holder's re-list",
+              code == 0 and not log and where(st)[""] == [91] and lines[0].startswith("drain: another drainer"), lines)
+
+
 if __name__ == "__main__":
     sys.exit(main())
diff --git a/tools/ci/codescan_wait.py b/tools/ci/codescan_wait.py
index 95d80cf675..d09e5c2741 100644
--- a/tools/ci/codescan_wait.py
+++ b/tools/ci/codescan_wait.py
@@ -32,6 +32,7 @@ import io
 import os
 import sys
 import time
+from datetime import datetime
 from pathlib import Path
 
 HERE = Path(__file__).resolve().parent
@@ -73,7 +74,7 @@ def source(get, repo, run_id, pr, base, stop, sleep=time.sleep, now=time.monoton
     if owns_codeql(me, pr):
         while True:                                # a listing under load lags: poll it settled, as the other path does
             jobs = _jobs(get, repo, me["id"])
-            if settled(jobs):
+            if settled(jobs, me.get("run_started_at")):
                 return me, jobs
             if now() + POLL_S > stop:
                 raise Fail(f"this run's codeql jobs were not listed finished after {WAIT_MAX_S} s")
@@ -95,23 +96,41 @@ def source(get, repo, run_id, pr, base, stop, sleep=time.sleep, now=time.monoton
         sleep(POLL_S)
 
 
-def carried_over(j):
-    """A job a partial re-run lists from the earlier attempt: completed `success` and no `steps` key at all.
-    Its analysis ran and uploaded then, and the listing no longer carries the step row; an empty or
-    lagging `steps` list is not this (the row is there, or the leg is mid-write)."""
-    return j.get("status") == "completed" and j.get("conclusion") == "success" and "steps" not in j
-
-
-def analysis(j):
+def _instant(stamp):
+    """An API timestamp as an aware datetime; None when absent, unreadable or without a zone."""
+    try:
+        t = datetime.fromisoformat(stamp) if isinstance(stamp, str) else None
+    except ValueError:
+        return None
+    return t if t is not None and t.tzinfo is not None else None
+
+
+def carried_over(j, run_started=None):
+    """A job a partial re-run lists from an earlier attempt, completed `success`: its analysis ran and uploaded
+    then. GitHub lists it under the run's current `run_attempt`, with `steps: []` and the earlier attempt's
+    `started_at` (runs 48272629671 attempts 3-4, 48023103397 attempts 3-4), so it is known by a `started_at`
+    before `run_started` (the run's `run_started_at`, which a re-run resets), or by no `steps` key at all.
+    A current-attempt job starts at or after `run_started`: with an empty or lagging `steps` list it is
+    mid-write. A stamp absent or unreadable on either side carries nothing over (fail closed)."""
+    if j.get("status") != "completed" or j.get("conclusion") != "success":
+        return False
+    if "steps" not in j:
+        return True
+    began, attempt_began = _instant(j.get("started_at")), _instant(run_started)
+    return began is not None and attempt_began is not None and began < attempt_began
+
+
+def analysis(j, run_started=None):
     """The conclusion of a job's analysis step: its row's, `success` for a carried-over job, else None."""
-    if carried_over(j):
+    if carried_over(j, run_started):
         return "success"
     return next((s.get("conclusion") for s in j.get("steps") or [] if s["name"] == STEP), None)
 
 
-def settled(jobs):
+def settled(jobs, run_started=None):
     """Every codeql job listed completed, and each either skipped outright or with its analysis step concluded:
-    a leg whose step row lags reads as stood down in `legs_uploaded`, and goes unread."""
+    a leg whose step row lags reads as stood down in `legs_uploaded`, and goes unread. `run_started` is the
+    listed run's `run_started_at` (`carried_over`)."""
     by = {j["name"]: j for j in jobs}
     for n in CODEQL:
         j = by.get(n)
@@ -119,17 +138,17 @@ def settled(jobs):
             return False
         if j.get("conclusion") in ("skipped", "cancelled"):
             continue
-        if not analysis(j):
+        if not analysis(j, run_started):
             return False
     return True
 
 
-def legs_uploaded(jobs):
+def legs_uploaded(jobs, run_started=None):
     """Step 2."""
     out = []
     for j in jobs:
         name = j["name"]
-        if name in CODEQL and analysis(j) == "success":
+        if name in CODEQL and analysis(j, run_started) == "success":
             out.append(name[name.index("(") + 1:-1])
     return sorted(out)
 
@@ -149,7 +168,7 @@ def run(get, repo, run_id, pr, base, base_repeats, sleep=time.sleep, now=time.mo
     kw = dict(sleep=sleep, now=now)
     stop = now() + WAIT_MAX_S                      # one bound over steps 1 and 4
     s, jobs = source(get, repo, run_id, pr, base, stop, **kw)
-    legs = legs_uploaded(jobs)
+    legs = legs_uploaded(jobs, s.get("run_started_at"))
     sha = title_sha(s.get("display_title") or "")
     if not sha:
         raise Fail(f"run {s['id']}: its title carries no sha=")
@@ -349,6 +368,50 @@ def self_test() -> int:
               for st in ([], [{"name": STEP, "conclusion": None}])))
     check("24 null: a step-less job still in progress is unsettled",
           not settled([dict(j, status="in_progress") for j in bare]))
+    # 25-27: the codeql rows of real partial re-run listings (jobs API, filter=latest), each beside its attempt's
+    # run_started_at (actions/runs/<id>/attempts/<n>); verdict/4199 b89e9769 evidence/ holds the three marked *
+    real = {  # (run, attempt): (run_started_at, [(job id, leg, job run_attempt, started_at, completed_at)])
+        (48272629671, 3): ("2026-12-09T11:06:14Z", [  # * run48272629671-attempt3-jobs.json
+            (148247557699, "python", 3, "2026-12-09T09:40:24Z", "2026-12-09T09:43:08Z"),
+            (148247558697, "javascript-typescript", 3, "2026-12-09T09:41:38Z", "2026-12-09T09:42:59Z"),
+            (148247631093, "actions", 3, "2026-12-09T09:41:38Z", "2026-12-09T09:42:27Z")]),
+        (48272629671, 4): ("2026-12-09T11:36:18Z", [  # * run48272629671-attempt4-jobs-latest.json
+            (148265301362, "actions", 4, "2026-12-09T09:41:38Z", "2026-12-09T09:42:27Z"),
+            (148265354774, "python", 4, "2026-12-09T09:40:24Z", "2026-12-09T09:43:08Z"),
+            (148265361404, "javascript-typescript", 4, "2026-12-09T09:41:38Z", "2026-12-09T09:42:59Z")]),
+        (48023103397, 3): ("2026-12-08T23:56:23Z", [  # * run48023103397-attempt3-jobs.json
+            (147919889717, "python", 3, "2026-12-08T08:50:05Z", "2026-12-08T08:52:07Z"),
+            (147919947329, "actions", 3, "2026-12-08T08:50:05Z", "2026-12-08T08:50:57Z"),
+            (147919974527, "javascript-typescript", 3, "2026-12-08T08:50:05Z", "2026-12-08T08:51:29Z")]),
+        (48023103397, 4): ("2026-12-09T02:37:46Z", [
+            (147999151505, "python", 4, "2026-12-08T08:50:05Z", "2026-12-08T08:52:07Z"),
+            (147999151658, "actions", 4, "2026-12-08T08:50:05Z", "2026-12-08T08:50:57Z"),
+            (147999206740, "javascript-typescript", 4, "2026-12-08T08:50:05Z", "2026-12-08T08:51:29Z")]),
+    }
+    # the attempt those legs really ran in: they start after its run_started_at, their step rows present
+    ran = ("2026-12-09T09:39:25Z", [
+        (148195888307, "python", 2, "2026-12-09T09:40:24Z", "2026-12-09T09:43:08Z"),
+        (148195888378, "actions", 2, "2026-12-09T09:41:38Z", "2026-12-09T09:42:27Z"),
+        (148195888384, "javascript-typescript", 2, "2026-12-09T09:41:38Z", "2026-12-09T09:42:59Z")])
+
+    def rows(listed, st=()):
+        return [{"id": i, "name": f"codeql / Analyze ({leg})", "run_attempt": a, "status": "completed",
+                 "conclusion": "success", "started_at": b, "completed_at": c, "steps": list(st)} for i, leg, a, b, c in listed]
+
+    def own(started, listed, attempt):
+        return go(world(A.THREE, plant, live, runs={100: dict(code, run_attempt=attempt, run_started_at=started)},
+                        run_jobs={100: listed}))
+    every = sorted(n[n.index("(") + 1:-1] for n in CODEQL)
+    got = {k: (settled(rows(v[1]), v[0]), legs_uploaded(rows(v[1]), v[0]), own(v[0], rows(v[1]), k[1])) for k, v in real.items()}
+    check("25 the real re-run listings: legs started before the attempt are carried over, settled, all read, pass",
+          all(g == (True, every, one) for g in got.values()), f" ({got!r})")
+    got = (own(ran[0], rows(ran[1]), 2), own(ran[0], rows(ran[1], steps(True)), 2))
+    check("26 null: the legs' own attempt, step rows emptied (mid-write), FAILs at the bound; with its rows, passes",
+          str(got[0]).startswith("FAIL this run's codeql") and got[1] == one, f" ({got!r})")
+    k = (48023103397, 4)                           # all three legs started 08:50:05Z: the equal case is exact
+    got = [own(rs, rows(real[k][1]), 4) for rs in (None, "", "02:37", "2026-12-09T02:37:46", min(r[3] for r in real[k][1]))]
+    check("27 null: a run_started_at absent, unreadable, zoneless or equal to the legs' start carries nothing over: FAILs",
+          all(str(g).startswith("FAIL this run's codeql") for g in got), f" ({got!r})")
     print(f"codescan_wait self-test: {n} checks, {bad} failed")
     return 1 if bad else 0
 

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
