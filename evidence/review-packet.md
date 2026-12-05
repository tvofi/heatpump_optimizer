# Review packet #4014
head: 3d2f5634ec7b3d012502534c59b08d1776201c2c
base: 37086c73d85be71e3f64b801695be40ed9befa92

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=145548057622 success
arch-score / arch-score id=145547846292 success
budget-raise-gate / budget-raise-gate id=145547846257 failure
cancel-superseded id=145547631696 success
codeql / Analyze (actions) id=145547846269 success
codeql / Analyze (javascript-typescript) id=145547846287 success
codeql / Analyze (python) id=145547846252 success
gate id=145563491755 failure
governance / env-matrix id=145547846199 success
governance / instrument-self-tests id=145547846225 success
governance / policy-docs id=145547846230 success
governance / record id=145547846889 skipped
governance / wave-script id=145547846238 success
hassfest / hassfest id=145547846129 success
kernel-points id=145547847269 skipped
pr-contract / pr-contract id=145562774000 success
prelude id=145547631902 success
sweep-self id=145563818902 success
tests / arch-instrument id=145548162745 success
tests / briefs id=145547846220 success
tests / browser id=145548162721 success
tests / ci-ratchet id=145562483564 skipped
tests / claims-autofix id=145554740957 skipped
tests / closure-scope id=145547846214 success
tests / closures id=145548162699 success
tests / closures-autofix id=145559067914 skipped
tests / coverage id=145548162690 success
tests / coverage-ratchet id=145562482264 success
tests / fast (3.14, 1/4) id=145548162761 success
tests / fast (3.14, 2/4) id=145548162733 success
tests / fast (3.14, 3/4) id=145548162714 success
tests / fast (3.14, 4/4) id=145548162710 success
tests / graders-head-copy id=145562482255 success
tests / lane-proofs id=145562482277 success
tests / mutation id=145547846190 success
tests / mutation-autofix id=145553102871 skipped
tests / mutation-pins id=145553102589 skipped
tests / nightly-ha id=145548163715 skipped
tests / nightly-status id=145547846227 success
tests / replay id=145548162719 success
tests / typing id=145548162675 success
validate / validate-hacs id=145547846172 success

## Refusals
none

## Advisories
approval-owed: required context `gate` concluded failure at 3d2f5634ec7b3d012502534c59b08d1776201c2c only on a budget raise's owed approval (merge_train.approval_owed): 2 budget raise(s), first tests/ci_budgets.json: script_runs_full_case_pr: 78 -> 80 (a cap went up): a raise is the owner's (0013): tvofi's approval is on 6015337d7d93, not this head 3d2f5634ec7b: an approval covers only the commit it was given on

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 7a5da466f6
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 7a5da466f6
             `tests/closure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GATE_SCOPE_BASE=7a5da466f6 GOLDEN_MODE=drift GOLDEN_REF=b1dd81c958 ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/closure.py selftest
             `tests/closure.py` is in the tree at this head
  ok         PREPR_SKIP_CLOSURES=1 PREPR_SKIP_CODE=1 bash tools/pr/prepr.sh <body>
             `tools/pr/prepr.sh` is in the tree at this head
  ok         python3 tests/closure.py selftest
             `tests/closure.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r10_combi_tank.py exchange
             `dev/audit/harnesses/r10_combi_tank.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r10_combi_tank.py exchange split_attrs
             `dev/audit/harnesses/r10_combi_tank.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/env_drift.py 6aee1e5b9277ca4291223fa50a1e3fd9221d8072 --all
             `tests/env_drift.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff df3794d76d14ac077c919dcd0bea96efa5834307
             `tests/closure.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --seam tests/features_inputs.py
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 6aee1e5b9277ca4291223fa50a1e3fd9221d8072
             `tools/audit/archscore/score.py` is in the tree at this head
  unverified git grep -n "_planned_split(\|\.attribution(\|_baseline_dhw_economics(\|dhw_cost\b\|dhw_share" -- custom_components/
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

FIGURES: 15 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CLAMP_DROP.6816de8b.json b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CLAMP_DROP.6816de8b.json
new file mode 100644
index 0000000000..39053657ce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CLAMP_DROP.6816de8b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:combi_dhw_fraction CLAMP_DROP 6816de8b",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    outflow_kwh_th = tap_kwh_th + sum(max(-float(kw), 0.0) for kw in space_net_kw) * dt_h",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`outflow_kwh_th = tap_kwh_th + sum((-float(kw)) for kw in space_net_kw) * dt_h`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CMP_BOUND.2c3b5dcc.json b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CMP_BOUND.2c3b5dcc.json
new file mode 100644
index 0000000000..b79afedbc9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CMP_BOUND.2c3b5dcc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:combi_dhw_fraction CMP_BOUND 2c3b5dcc",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return tap_kwh_th / outflow_kwh_th if outflow_kwh_th > 0.0 else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return tap_kwh_th / outflow_kwh_th if outflow_kwh_th >= 0.0 else None`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.GUARD_OFF.06653c22.json b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.GUARD_OFF.06653c22.json
new file mode 100644
index 0000000000..b4e7cfbcd5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.GUARD_OFF.06653c22.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:combi_dhw_fraction GUARD_OFF 06653c22",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if space_net_kw is None or tap_kw_th is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.RETURN_DEL.2c3b5dcc.json b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.RETURN_DEL.2c3b5dcc.json
new file mode 100644
index 0000000000..f7ea6bb12d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.RETURN_DEL.2c3b5dcc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:combi_dhw_fraction RETURN_DEL 2c3b5dcc",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return tap_kwh_th / outflow_kwh_th if outflow_kwh_th > 0.0 else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/recount_dhw.RETURN_DEL.3f01f3a8.json b/tests/mutation_ledger/killed_by/heat_energy.py/recount_dhw.RETURN_DEL.3f01f3a8.json
new file mode 100644
index 0000000000..bf1cd78f89
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/recount_dhw.RETURN_DEL.3f01f3a8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:recount_dhw RETURN_DEL 3f01f3a8",
+  "killed_by": "tests/features.py",
+  "old": "    return dhw if fraction is None else dhw * fraction",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.dd84d80c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.dd84d80c.json
deleted file mode 100644
index 5bdb8de8b4..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.dd84d80c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CMP_BOUND dd84d80c",
-  "killed_by": "tests/guard_pins.py",
-  "old": "            if steps > 0:",
-  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if steps >= 0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.dd84d80c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.dd84d80c.json
deleted file mode 100644
index 22d1168c80..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.dd84d80c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports GUARD_OFF dd84d80c",
-  "killed_by": "tests/features.py",
-  "old": "            if steps > 0:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json
deleted file mode 100644
index 8737248f1e..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 119f45d8",
-  "killed_by": "tests/guard_pins.py",
-  "old": "        if result.predictive_info.get(\"dhw_target_temperature\") is not None:",
-  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.9d6d3cea.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.9d6d3cea.json
new file mode 100644
index 0000000000..6b2cf82867
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.9d6d3cea.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 9d6d3cea",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if result.combi_dhw_fraction is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.e48cff2b.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.e48cff2b.json
new file mode 100644
index 0000000000..096cc50be1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.e48cff2b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF e48cff2b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if (dhw_target := result.predictive_info.get(\"dhw_target_temperature\")) is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_arm_state.GUARD_OFF.16dd27e4.json b/tests/mutation_ledger/killed_by/optimizer.py/_arm_state.GUARD_OFF.16dd27e4.json
new file mode 100644
index 0000000000..c51512ff72
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_arm_state.GUARD_OFF.16dd27e4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_arm_state GUARD_OFF 16dd27e4",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if state is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_arm_state.RETURN_DEL.573e7189.json b/tests/mutation_ledger/killed_by/optimizer.py/_arm_state.RETURN_DEL.573e7189.json
new file mode 100644
index 0000000000..17bd94e5c3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_arm_state.RETURN_DEL.573e7189.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_arm_state RETURN_DEL 573e7189",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return opt._space_avail, opt._dhw_requirement, opt._combi_dhw_fraction",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/README.md b/README.md
index ab58ca8c3c..ab79e362a2 100644
--- a/README.md
+++ b/README.md
@@ -605,11 +605,11 @@ every sensor is created on every install regardless of which group it is in.
 | Plan Savings Percentage | % | The same saving as a percentage | |
 | Cost Predicted | CUR | Cost of the optimized 24 h plan | |
 | Cost Baseline | CUR | Cost of the baseline over the same 24 h | |
-| DHW Heating Cost (next 24 h) | CUR | Estimated cost of the planned hot water | On a combi tank, the `dhw_split` attribute says this is what the heat pump spends in hot-water mode, which includes space heat drawn from the tank |
+| DHW Heating Cost (next 24 h) | CUR | Estimated cost of the planned hot water | On a combi tank, the `dhw_split` attribute says this is counted by use: the tap's share of the heat the plan draws from the tank, with space heat drawn from the tank counted as space heating |
 | Plan Monthly Savings | CUR | Estimated savings for the open month, with the settled and in-progress months in attributes; `saving_includes_wood` is `true` where wood is configured, because the saving then includes wood's heat and not firewood's cost | Unavailable until at least one month row exists |
 | Cost Contract Comparison | CUR/kWh | How far below the month's flat-consumer average the shifting landed; the three settled totals — hourly spot, monthly-average spot, fixed price — ride in attributes | Diagnostic; disabled by default; needs a configured contract comparison |
 | Lifetime Space Heating Cost | CUR | Accumulating cost | |
-| DHW Cost (lifetime) | CUR | Accumulating cost | On a combi tank, the `dhw_split` attribute says this is what the heat pump spends in hot-water mode, which includes space heat drawn from the tank |
+| DHW Cost (lifetime) | CUR | Accumulating cost | On a combi tank, the `dhw_split` attribute says this is counted by use: the tap's share of the heat the plan draws from the tank, with space heat drawn from the tank counted as space heating |
 | Lifetime Total Heating Cost | CUR | Accumulating cost | |
 
 #### The temperatures the optimizer works in
@@ -635,7 +635,7 @@ every sensor is created on every install regardless of which group it is in.
 | Learning Observed COP | — | Efficiency from measurement rather than the nameplate curve | Needs measured power |
 | Measured Power | kW | Real electrical draw, with the commanded power alongside | Disabled by default; unavailable until a power or energy entity is configured |
 | Lifetime Space Heating Energy | kWh | Accumulating, for the Energy dashboard | |
-| DHW Energy (lifetime) | kWh | Accumulating, for the Energy dashboard | On a combi tank, the `dhw_split` attribute says this is what the heat pump spends in hot-water mode, which includes space heat drawn from the tank |
+| DHW Energy (lifetime) | kWh | Accumulating, for the Energy dashboard | On a combi tank, the `dhw_split` attribute says this is counted by use: the tap's share of the heat the plan draws from the tank, with space heat drawn from the tank counted as space heating |
 | Lifetime Total Energy | kWh | Accumulating, for the Energy dashboard | |
 | Cost Monthly Peak Power | kW | The peak the capacity tariff is billed on, and the headroom left | Disabled by default; unavailable unless the capacity tariff is enabled |
 | Cost Power Headroom | kW | What the house can draw right now without new cost — a number an EV charger's dynamic limit can follow | Disabled by default; unavailable until a main fuse or capacity tariff bounds the house |
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index d28ee123d6..10ecb9a8d9 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -1285,10 +1285,10 @@ def _accuracy_freeze_allows_sample(reason: str | None) -> bool:
 
 
 def _planned_split(pending: dict[str, Any]) -> tuple[float, float]:
-    """An interval's planned (space, dhw) kW; an absent channel planned 0.
+    """An interval's planned (space, dhw) kW, the duty split; an absent channel planned 0.
 
-    The one reading of the plan's split: the energy settlement books by it
-    and the diagnosis record apportions the meter by it, so the two agree.
+    The diagnosis record apportions the meter by it; the energy settlement's
+    hot-water line recounts it by use on a combi store (``heat_energy.recount_dhw``).
     """
     return (
         float(pending.get("space_power") or 0.0),
@@ -1306,8 +1306,8 @@ def _settle_interval_diag(
     captured when it began. The meter reads the whole pump; the model's
     power input is the space channel. Apportion the measured draw by the
     interval's attribution (``heat_energy``: the mode dwell where observed,
-    else the plan's own split), the same split the energy settlement uses, so
-    the power swap compares space against space.
+    else the plan's own split), the duty split, so the power swap compares
+    space against space.
     """
     diag = pending.get("diag")
     if diag is None or sample.actual_temp is None:
@@ -9855,6 +9855,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             "mode": self._current_action.get("mode"),  # routes draw_range.fold
             "space_power": float(self._current_action.get("power", 0.0)),
             "dhw_power": float(self._current_action.get("dhw_power", 0.0)),
+            "combi_dhw_fraction": self._current_action.get("combi_dhw_fraction"),
             # T6: why the plan wanted this interval's draw, captured at
             # prediction time — the plan that commanded the draw, not
             # whatever plan exists when the interval settles.
@@ -10019,14 +10020,13 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
     ) -> None:
         """Accumulate realised energy and cost, split DHW versus space.
 
-        Uses the *measured* draw when one exists so the totals reflect reality
-        rather than the commanded plan; that distinction is the whole reason
-        the Energy dashboard is worth feeding.
+        Uses the *measured* draw when one exists, else the commanded plan.
 
-        One meter, two circuits: the DHW/space split is the time the mode
-        entity shows in each duty where observed, else what the plan asked each
-        circuit to draw (``heat_energy.attribution``). That is stated in the
-        sensor attributes rather than presented as measured.
+        One meter, two circuits: the duty split is the time the mode entity
+        shows in each duty where observed, else what the plan asked each
+        circuit to draw (``heat_energy.attribution``). On a combi store the
+        hot-water line recounts it by use (``heat_energy.recount_dhw``). The
+        sensor attributes state it rather than present it as measured.
 
         The resistive carve-out stays METER-DRIVEN, deliberately: #1067's
         heater flags say an element is running, never how many kilowatts it
@@ -10079,7 +10079,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # The interval ``pending`` governed, read at this cycle's close: an
         # unplanned charge books as hot water (the whole-unit rule).
         dhw_share = heat_energy.meter_of(self).booked_dhw_share((planned_space, planned_dhw))
-        dhw_energy = energy * dhw_share
+        dhw_energy = energy * heat_energy.recount_dhw(dhw_share, pending.get("combi_dhw_fraction"))
         space_energy = energy - dhw_energy
 
         self._energy_totals["space_energy_kwh"] += space_energy
@@ -10121,8 +10121,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         metered = energy - resistive_kwh
         self._ledger.add(when, "spot", kwh=metered, sek=metered * spot)
         # T6: the same metered kWh again, partitioned by WHY the plan drew
-        # them — the space share under the space slot's reason, the DHW
-        # share under the DHW slot's. A partition, not a bonus column: the
+        # them — the duty split's space share under the space slot's reason,
+        # its DHW share under the DHW slot's, never the combi recount. A partition, not a bonus column: the
         # reason lines must sum to the spot line, or every receipt built
         # from them overstates. A reason names WHY the plan ran a channel, so
         # a channel the plan was drawing nothing on books outside the plan
diff --git a/custom_components/heatpump_optimizer/dhw_planner.py b/custom_components/heatpump_optimizer/dhw_planner.py
index de408e0a03..40d901f1e8 100644
--- a/custom_components/heatpump_optimizer/dhw_planner.py
+++ b/custom_components/heatpump_optimizer/dhw_planner.py
@@ -42,6 +42,7 @@ from .dhw_schedule import (
     windows_for_day,
 )
 from .dhw_start import dhw_start_temps, place_startable, startable_steps
+from .heat_energy import recount_dhw
 from .manual_plan import _pin_is_free
 from .thermal_model import (
     TANK_ROOM_AMBIENT_TEMP,
@@ -417,17 +418,15 @@ class DhwPlanner:
         optimal_space: np.ndarray,
         optimal_dhw: np.ndarray,
         humidity: np.ndarray | None = None,
+        combi_fraction: float | None = None,
     ) -> tuple[np.ndarray, float, float, float]:
         """Always-hot DHW baseline, then the space/DHW cost split.
 
-        The baseline house keeps the tank at setpoint around the clock.
-        That costs draw plus standby, converted through COP. The three
-        money figures are piecewise in the PV surplus, like the objective.
+        ``combi_fraction`` (``heat_energy.combi_dhw_fraction``) counts hot
+        water by use on a combi store; the totals never read it.
         """
-        # Baseline DHW: an always-hot tank held at the setpoint. That costs the
-        # energy drawn off as hot water plus the standby loss of keeping a tank
-        # at setpoint around the clock, which is exactly the behaviour the
-        # demand time frames exist to avoid.
+        # Baseline DHW: a tank held at setpoint around the clock, draw plus
+        # standby, the behaviour the demand time frames exist to avoid.
         p = self.model.params
         cop_dhw = max(
             self.model.compute_cop_dhw(
@@ -451,7 +450,9 @@ class DhwPlanner:
         predicted_cost = float(energy_cost_of(total_optimal_power))
         # Hot water's share is its marginal cost on top of space heating, so
         # the two attributions sum exactly to the total.
-        dhw_cost = predicted_cost - float(energy_cost_of(optimal_space))
+        space_side = optimal_space if combi_fraction is None else (
+            total_optimal_power - recount_dhw(optimal_dhw, combi_fraction))
+        dhw_cost = predicted_cost - float(energy_cost_of(space_side))
         return baseline_dhw, baseline_cost, predicted_cost, dhw_cost
 
     # ------------------------------------------------------------------
diff --git a/custom_components/heatpump_optimizer/entity.py b/custom_components/heatpump_optimizer/entity.py
index 1b72d256ca..037be1e8d1 100644
--- a/custom_components/heatpump_optimizer/entity.py
+++ b/custom_components/heatpump_optimizer/entity.py
@@ -411,10 +411,13 @@ def has_hot_water(coordinator: Any) -> bool:
 #: Which split the hot-water figures show on a combi store: the store is one
 #: node, so the pump's hot-water mode also buys the heat the space side draws
 #: from it (R10-COMBI-TANK's flux exchange), and nothing on the meter
-#: separates the two. A static documentation string, like ``split_method``.
+#: separates the two, so hot water is counted by the plan's use
+#: (``heat_energy.combi_dhw_fraction``). A static documentation string, like
+#: ``split_method``.
 COMBI_DHW_SPLIT = (
-    "what the heat pump spends in hot-water mode; with a combi store this "
-    "includes space heat drawn from the store"
+    "counted by use: the heat pump's hot-water energy times the tap's share of "
+    "the heat the plan draws from the store over its day; space heat drawn from "
+    "the store counts as space heating"
 )
 
 
diff --git a/custom_components/heatpump_optimizer/heat_energy.py b/custom_components/heatpump_optimizer/heat_energy.py
index 9482f91fbe..f31062021b 100644
--- a/custom_components/heatpump_optimizer/heat_energy.py
+++ b/custom_components/heatpump_optimizer/heat_energy.py
@@ -5,7 +5,8 @@ what a point reading cannot: the heat over a span, compressor cycling
 included. This module owns that span (:class:`HeatEnergyMeter`), the time the
 pump spent in each duty (:class:`ModeDwell`), and the one rule that splits an
 interval between space heating and hot water (:func:`attribution`) with its
-three consumers. Pure, with no Home Assistant import: the coordinator reads
+three consumers; on a combi store the hot-water figures count by use
+(:func:`combi_dhw_fraction`, :func:`recount_dhw`). Pure, with no Home Assistant import: the coordinator reads
 the entities and calls in, and holds one meter per coordinator in a weak map
 (:func:`meter_of`, ``boost.py``'s pattern), so its class grows no attribute.
 
@@ -29,6 +30,7 @@ it says what the pump delivered at one instant, not over the interval.
 from __future__ import annotations
 
 import logging
+from collections.abc import Iterable
 from dataclasses import dataclass, field
 from datetime import datetime
 from typing import Any, NamedTuple
@@ -284,6 +286,36 @@ def dhw_share(a: Attribution) -> float:
     return a.dhw / total if total > 1e-6 else 0.0
 
 
+def combi_dhw_fraction(
+    tap_kw_th: Iterable[float] | None, space_net_kw: Iterable[float] | None, dt_h: float,
+) -> float | None:
+    """Hot water's share of a combi store's outflow over a solve's horizon.
+
+    ``tap_kw_th``: the tap's draw per step. ``space_net_kw``: the space
+    side's net flux into the store per step, as the flux exchange settled
+    it; a negative step is space heat drawn from the store. The share is the
+    tap's kWh over the tap's plus that draw, over the horizon and not per
+    step, since the store time-shifts heat and a charging step has no draw to
+    apportion against. ``None`` with no series (a separate tank, or no
+    exchange round ran) and with no outflow at all.
+    """
+    if space_net_kw is None or tap_kw_th is None:
+        return None
+    tap_kwh_th = sum(float(kw) for kw in tap_kw_th) * dt_h
+    outflow_kwh_th = tap_kwh_th + sum(max(-float(kw), 0.0) for kw in space_net_kw) * dt_h
+    return tap_kwh_th / outflow_kwh_th if outflow_kwh_th > 0.0 else None
+
+
+def recount_dhw(dhw: Any, fraction: float | None) -> Any:
+    """Hot water's figure counted by use on a combi store: ``dhw`` times :func:`combi_dhw_fraction`.
+
+    ``dhw`` is what the pump spent in hot-water mode (a share, kW or kWh).
+    With no fraction it is returned as passed, the duty figure; the rest of
+    the total is space heat, so the two channels still sum to it.
+    """
+    return dhw if fraction is None else dhw * fraction
+
+
 def unplanned_charge(a: Attribution, tank_rise_k: float | None) -> bool:
     """Whether an interval was a hot-water charge its plan split never asked for.
 
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index 4a1b78c01a..9e0b2d240a 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -133,7 +133,7 @@ from .tariff import (
     window_factors,
 )
 from .dhw_schedule import format_resolved_day_spec, weekdays_before_steps
-from . import duty_legs, runs
+from . import duty_legs, heat_energy, runs
 
 _LOGGER = logging.getLogger(__name__)
 
@@ -2070,6 +2070,7 @@ def _combi_flux_exchange(
         return combi_space_net_kw(store, buffer_temps, dhw_exo, h.dt)
 
     def build(by: DhwPlanner, space_net: np.ndarray) -> np.ndarray:
+        opt._combi_dhw_fraction = heat_energy.combi_dhw_fraction(draw_rates, space_net, h.dt)
         plan, opt._dhw_requirement = _dhw_build(by, h, p_max, space_demand=space_power, tank_exo_kw=space_net)
         return np.asarray(plan.schedule)
 
@@ -2129,16 +2130,24 @@ def _cap_tighten_starts(
     return clipped, bang_bang
 
 
+def _arm_state(opt: HeatPumpOptimizer, state: tuple[Any, ...] | None = None) -> tuple[Any, ...]:
+    """What a descent arm leaves (``_lowest_arm``): the space availability, the hot-water
+    requirement and the combi hot-water fraction, set to ``state`` first where given."""
+    if state is not None:
+        opt._space_avail, opt._dhw_requirement, opt._combi_dhw_fraction = state
+    return opt._space_avail, opt._dhw_requirement, opt._combi_dhw_fraction
+
+
 def _lowest_arm(opt: HeatPumpOptimizer, through: Callable[[str, list[Any] | None], Any], branch: bool) -> Any:
     """The both arm ``through`` every stage call and, on a ``branch``, the lower of it
-    and each arm alone, ties to the both arm (today's solve), its state restored
-    (R11-SEAM-solver-coopt): published, at most each arm's alone."""
-    entry, first = (opt._space_avail, opt._dhw_requirement), list[Any]() if branch else None
+    and each arm alone, ties to the both arm (today's solve), its ``_arm_state``
+    restored (R11-SEAM-solver-coopt): published, at most each arm's alone."""
+    entry, first = _arm_state(opt), list[Any]() if branch else None
     shipped = through(_BOTH, first)
     for arm in (_OPERAND, _UNPRICED) if first else ():
-        opt._space_avail, opt._dhw_requirement = entry
+        _arm_state(opt, entry)
         shipped = _better_objective(shipped, through(arm, first))
-    opt._space_avail, opt._dhw_requirement = shipped.kept
+    _arm_state(opt, shipped.kept)
     return shipped
 
 
@@ -2672,6 +2681,8 @@ class OptimizationResult:
     settlement_schedule: list[CurrentAction] = field(default_factory=list)
     dhw_temp_trajectory: list[float] = field(default_factory=list)
     dhw_heating_cost: float = 0.0
+    #: ``heat_energy.combi_dhw_fraction`` of this solve; ``None`` off a combi store.
+    combi_dhw_fraction: float | None = None
 
     # Predictive insights
     predictive_info: dict[str, Any] = field(default_factory=dict)
@@ -3537,6 +3548,8 @@ class HeatPumpOptimizer:
         # loop: the tank temperature the plan must keep the DHW trajectory
         # above. Assigned at each build, so the last build of a solve wins.
         self._dhw_requirement: np.ndarray | None = None
+        #: ``heat_energy.combi_dhw_fraction`` on the combi flux exchange's settled space flux.
+        self._combi_dhw_fraction: float | None = None
         #: The ``duty_legs.availability`` vector the last space solve scored
         #: with, riding beside its plan; ``None`` when no stop is charged.
         self._space_avail: np.ndarray | None = None
@@ -3988,6 +4001,7 @@ class HeatPumpOptimizer:
         dhw_power: np.ndarray | None = None,
         dhw_temps: np.ndarray | None = None,
         dhw_cost: float = 0.0,
+        combi_dhw_fraction: float | None = None,
         baseline_power: np.ndarray | None = None,
         buffer_temps: np.ndarray | None = None,
         wood_temps: np.ndarray | None = None,
@@ -4070,6 +4084,7 @@ class HeatPumpOptimizer:
                 dhw_temps.tolist() if dhw_temps is not None else []
             ),
             dhw_heating_cost=dhw_cost,
+            combi_dhw_fraction=combi_dhw_fraction,
             space_reasons=_mark_blocked_reasons(
                 _mark_manual_reasons(
                     mark_room_floor(classify_space_steps(
@@ -4169,6 +4184,9 @@ class HeatPumpOptimizer:
             self._space_avail = kept_avail
         except Exception as err:  # pragma: no cover - defensive
             _LOGGER.debug("DHW/space co-optimization pass skipped: %s", err)
+            # The plan returned is the pre-exchange one, so no exchange round's
+            # fraction describes its flux.
+            self._combi_dhw_fraction = None
 
         return space_power, dhw_power, status
 
@@ -5022,17 +5040,7 @@ class HeatPumpOptimizer:
             # would miss a breach at the horizon's edge.
             planned = trajectory[1:] if trajectory.size > n_steps else trajectory
             steps = min(planned.size, temp_min_bounds.size)
-            breach = 0.0
-            if steps > 0:
-                breach = float(
-                    np.max(
-                        np.clip(
-                            temp_min_bounds[:steps] - planned[:steps],
-                            0.0,
-                            None,
-                        )
-                    )
-                )
+            breach = float(np.max(temp_min_bounds[:steps] - planned[:steps], initial=0.0))
             result.predictive_info["power_cap_breach_c"] = round(breach, 3)
 
         # v5.3.0: the mode block, published rather than merely recorded.
@@ -5875,6 +5883,7 @@ class HeatPumpOptimizer:
         # hot water must be available; outside it there is no requirement, so
         # the only reason to run the pump is to be ready for the *next* window
         # — and the energy-cost term then decides *when* that happens.
+        self._combi_dhw_fraction = None  # until this solve's flux exchange settles one
         dhw_plan, self._dhw_requirement = _dhw_build(
             planner, h, p_max, wood_temps=planner._dhw_coil_wood_forecast(h))
 
@@ -5964,7 +5973,7 @@ class HeatPumpOptimizer:
             # schedules and descent arms; in combi, at the published walk's flux.
             return SimpleNamespace(
                 space=space, dhw=dhw, status=status, heat=heat, walk=walk, end=end,
-                kept=(self._space_avail, self._dhw_requirement), objective_value=float(objective(
+                kept=_arm_state(self), objective_value=float(objective(
                     space, dhw,
                     combi_dhw_net_series(self.model, walk[5], dhw, dhw_draw_rates, outdoor_temps, h.humidity)
                     if self.model.params.dhw_store.combi else None,
@@ -5985,6 +5994,7 @@ class HeatPumpOptimizer:
             planner._baseline_dhw_economics(
                 outdoor_temps, n_steps, dhw_setpoint,
                 paid_cost_of, baseline_power, heat_space, optimal_dhw, h.humidity,
+                self._combi_dhw_fraction,
             )
         )
 
@@ -6034,6 +6044,7 @@ class HeatPumpOptimizer:
             dhw_power=optimal_dhw,
             dhw_temps=dhw_temps,
             dhw_cost=dhw_cost,
+            combi_dhw_fraction=self._combi_dhw_fraction,
             dhw_in_window=in_demand_window,
             dhw_ready=dhw_ready_temps,
             dhw_legionella_step=dhw_plan.legionella_step,
@@ -6676,7 +6687,6 @@ class HeatPumpOptimizer:
                 return self._idle_action()
             i = 0
         else:
-            # Find the current time step
             for i, start_s in enumerate(starts):
                 if i + 1 < len(starts):
                     if start_s <= now_s < starts[i + 1]:
@@ -6733,50 +6743,35 @@ class HeatPumpOptimizer:
         # the index at settle time would be a second chance to disagree.
         action.update(slot_drivers.step_reasons(result, i))
 
-        # The valve target for *this* step, when a hold schedule is in force.
-        # It rides with the rest of the current action rather than being
-        # re-derived by the actuator: this method already owns the one search
-        # for the step covering now, and a second copy of that search is a
-        # second chance to disagree about which step is current.
+        # The valve target for this step, under a hold schedule; it rides with
+        # the action for the same reason, never re-derived by the actuator.
         if result.valve_target_schedule and i < len(result.valve_target_schedule):
             action["valve_target"] = round(
                 float(result.valve_target_schedule[i]), 1
             )
-
-        # Add zone-specific setpoints if available
         if result.upper_setpoints and i < len(result.upper_setpoints):
             action["upper_setpoint"] = result.upper_setpoints[i]
         if result.lower_setpoints and i < len(result.lower_setpoints):
             action["lower_setpoint"] = result.lower_setpoints[i]
-
-        # Add solar gain info
         if result.solar_gain_trajectory and i < len(result.solar_gain_trajectory):
             action["solar_gain_kw"] = round(result.solar_gain_trajectory[i], 3)
-
-        # Add DHW info
         if result.dhw_power_schedule and i < len(result.dhw_power_schedule):
             dhw_power = result.dhw_power_schedule[i]
             action["dhw_power"] = round(dhw_power, 2)
             action["dhw_heating_active"] = dhw_power > 0.1
+        if result.combi_dhw_fraction is not None:
+            action["combi_dhw_fraction"] = result.combi_dhw_fraction
         action.update(_settlement_at(result, i))
         if result.dhw_temp_trajectory and i < len(result.dhw_temp_trajectory):
             action["dhw_temperature"] = round(result.dhw_temp_trajectory[i], 1)
-        if result.predictive_info.get("dhw_target_temperature") is not None:
-            action["dhw_target_temperature"] = result.predictive_info.get(
-                "dhw_target_temperature"
-            )
+        if (dhw_target := result.predictive_info.get("dhw_target_temperature")) is not None:
+            action["dhw_target_temperature"] = dhw_target
 
-        # Add predictive info
         if result.predictive_info:
-            action["solar_reduction_factor"] = round(
-                result.predictive_info.get("solar_reduction_factor", 1.0), 2
-            )
-            action["wind_anticipation_factor"] = round(
-                result.predictive_info.get("wind_anticipation_factor", 1.0), 2
-            )
-            action["pre_heat_urgency"] = round(
-                result.predictive_info.get("pre_heat_urgency", 0.0), 2
-            )
+            info = result.predictive_info
+            action["solar_reduction_factor"] = round(info.get("solar_reduction_factor", 1.0), 2)
+            action["wind_anticipation_factor"] = round(info.get("wind_anticipation_factor", 1.0), 2)
+            action["pre_heat_urgency"] = round(info.get("pre_heat_urgency", 0.0), 2)
 
         return action
 
diff --git a/custom_components/heatpump_optimizer/payload.py b/custom_components/heatpump_optimizer/payload.py
index 4d56506408..49c2919dee 100644
--- a/custom_components/heatpump_optimizer/payload.py
+++ b/custom_components/heatpump_optimizer/payload.py
@@ -188,6 +188,9 @@ class CurrentAction(TypedDict, total=False):
     steady_cop: float
     dhw_power: float
     dhw_heating_active: bool
+    # Hot water's share of a combi store's outflow (``heat_energy.combi_dhw_fraction``);
+    # absent off a combi store. The settlement recounts hot water by it.
+    combi_dhw_fraction: float
     dhw_temperature: float
     dhw_target_temperature: float | None
     solar_reduction_factor: float
diff --git a/custom_components/heatpump_optimizer/sensor.py b/custom_components/heatpump_optimizer/sensor.py
index fbd9ad4fcd..9ecd71410c 100644
--- a/custom_components/heatpump_optimizer/sensor.py
+++ b/custom_components/heatpump_optimizer/sensor.py
@@ -1851,12 +1851,11 @@ class _AccumulatingSensor(_PayloadNumberMixin, HeatPumpOptimizerSensorBase):
     @property
     def extra_state_attributes(self) -> dict[str, Any]:
         attrs = {
-            # Stated rather than implied: one meter cannot separate two
-            # circuits, so the split is apportioned by what the plan asked each
-            # circuit to draw.
+            # Stated rather than implied: one meter cannot separate two circuits (``heat_energy``).
             "split_method": (
-                "apportioned from the planned space/DHW power split; the "
-                "total is measured when a power entity is configured"
+                "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW "
+                "power split; on a combi store hot water is counted by use and space heat drawn from the store "
+                "books as space; the total is measured when a power entity is configured"
             ),
             "measured": bool(
                 (self._data()).get("measured_power_available")
diff --git a/dev/audit/harnesses/r10_combi_tank.py b/dev/audit/harnesses/r10_combi_tank.py
index 7030c815a7..0d0c19638f 100644
--- a/dev/audit/harnesses/r10_combi_tank.py
+++ b/dev/audit/harnesses/r10_combi_tank.py
@@ -32,7 +32,13 @@ exchange took, the worst shortfall below the hot-water requirement, and the
 same solve with zero exchange rounds (the null), plus the solve's seconds,
 the published ``dhw_heating_cost`` and the tap's draw on the same day. The
 rounds are the hot-water builds of any planner but the one handed in: the
-rounds build on a planner of their own, the handed one only commits.
+rounds build on a planner of their own, the handed one only commits. The
+same four figures again on the separate tank (``separate_*``), and per row
+the recount's (R11-SEAM-combi-split): the space heat the settled series
+draws from the store, the result's ``combi_dhw_fraction``, the fraction the
+shipped plan's own flux would give, the recounted hot-water kWh, and the
+bitwise ``repr`` of ``dhw_heating_cost``, ``predicted_savings`` and
+``predicted_cost`` the null controls compare across trees.
 
 ``refused`` (R11-DHW-CANDIDATE-STAGE carry 20, the settle of outside pull
 request 3529, Bankaifan's): on ``r11_honest_dhw_runs.py combi``'s three
@@ -75,7 +81,7 @@ from datetime import datetime
 
 import numpy as np
 
-from heatpump_optimizer import battery, mixing_valve
+from heatpump_optimizer import battery, heat_energy, mixing_valve
 from heatpump_optimizer import optimizer as optmod
 from heatpump_optimizer import thermal_model as tm
 from heatpump_optimizer.dhw_planner import DhwPlanner
@@ -196,12 +202,25 @@ def arm_lp_flux():
             print(f"RESULT lp_flux_{kind}_{label}_kwh={float(np.sum(plan.schedule)) * 0.25:.4f}")
 
 
+def _shipped_flux(opt, h, space, shipped, prior, draws):
+    """The space side's net flux under the shipped hot-water plan itself: the
+    exchange's ``net_under`` closure, rebuilt from its module-level parts."""
+    exo = optmod._combi_dhw_exo(opt.model, h, shipped, draws, prior)
+    temps = opt.model.simulate_trajectory(
+        initial_state=h.initial_state, power_schedule=space,
+        weather=optmod._with_buffer_exo(optmod.WeatherSeries.from_horizon(h), exo), dt_hours=h.dt,
+        valve_targets=h.valve_targets, step_hours=h.step_hours)[4]
+    return optmod.combi_space_net_kw(opt.model.params.dhw_store, temps, exo, h.dt)
+
+
 def arm_exchange():
     prices = np.full(96, 1.5)
     prices[:20] = 0.8
     prices[64:80] = 4.0
     rounds_taken = []
     real = optmod._combi_flux_exchange
+    fraction_of = getattr(heat_energy, "combi_dhw_fraction", None)
+    seen = {}
 
     def counted(opt, h, planner_, space, dhw, draws, p_max):
         # The rounds build on a planner of their own, not the one handed in
@@ -211,19 +230,28 @@ def arm_exchange():
 
         def wrapped(self, *a, **k):
             calls["n"] += self is not planner_
+            seen["settled"] = k.get("tank_exo_kw")
             return build(self, *a, **k)
 
         DhwPlanner._build_dhw_requirements = wrapped
         try:
-            return real(opt, h, planner_, space, dhw, draws, p_max)
+            shipped = real(opt, h, planner_, space, dhw, draws, p_max)
+            if seen.get("settled") is not None:
+                seen["shipped"] = _shipped_flux(opt, h, space, shipped, seen["settled"], draws)
+                seen["draws"], seen["dt"] = draws, h.dt
+            return shipped
         finally:
             DhwPlanner._build_dhw_requirements = build
             rounds_taken.append(calls["n"])
 
-    for label, rounds in (("exchange", None), ("null", 0)):
-        o = opt_for(params())
+    rows = (("exchange", True, None), ("null", True, 0),
+            ("separate_exchange", False, None), ("separate_null", False, 0))
+    for label, combi, rounds in rows:
+        o = opt_for(params(combi=combi))
         saved = optmod._COMBI_EXCHANGE_ROUNDS
         optmod._combi_flux_exchange = counted
+        seen.clear()
+        rounds_taken.clear()
         if rounds is not None:
             optmod._COMBI_EXCHANGE_ROUNDS = rounds
         try:
@@ -238,15 +266,32 @@ def arm_exchange():
             optmod._COMBI_EXCHANGE_ROUNDS = saved
         req = np.asarray(o._dhw_requirement)
         gap = float(np.max(req - np.asarray(r.dhw_temp_trajectory)[1:req.size + 1]))
+        dhw_kwh = float(np.sum(r.dhw_power_schedule)) * 0.25
         print(f"RESULT {label}_rounds={rounds_taken[-1] if rounds_taken else 0}")
         print(f"RESULT {label}_worst_shortfall_c={gap:.3f}")
-        print(f"RESULT {label}_dhw_kwh={float(np.sum(r.dhw_power_schedule)) * 0.25:.3f}")
+        print(f"RESULT {label}_dhw_kwh={dhw_kwh:.3f}")
         # What the user sees for the same day: the published DHW Heating Cost
         # (next 24 h), and the tap's own draw the store serves (kWh_th).
         print(f"RESULT {label}_published_dhw_heating_cost={r.dhw_heating_cost:.3f}")
         draws = o.model.dhw_draw_rates(np.arange(96) * 0.25 % 24.0)
         print(f"RESULT {label}_tap_draw_kwh_th={float(np.sum(draws)) * 0.25:.3f}")
         print(f"RESULT {label}_solve_s={secs:.2f}")
+        # The recount (R11-SEAM-combi-split): the space heat the settled
+        # series draws from the store, the fraction the result carries, the
+        # fraction the shipped plan's own flux would give, and the bitwise
+        # figures the null controls compare (repr, so a last-bit move shows).
+        settled = seen.get("settled")
+        drawn = None if settled is None else float(np.sum(np.maximum(-np.asarray(settled), 0.0))) * 0.25
+        fraction = getattr(r, "combi_dhw_fraction", None)
+        shipped = (None if fraction_of is None or "shipped" not in seen
+                   else fraction_of(seen["draws"], seen["shipped"], seen["dt"]))
+        print(f"RESULT {label}_space_drawn_kwh_th={'none' if drawn is None else f'{drawn:.3f}'}")
+        print(f"RESULT {label}_fraction={fraction!r}")
+        print(f"RESULT {label}_fraction_shipped_flux={shipped!r}")
+        print(f"RESULT {label}_dhw_kwh_recounted={dhw_kwh * (1.0 if fraction is None else fraction):.3f}")
+        print(f"RESULT {label}_dhw_heating_cost_repr={r.dhw_heating_cost!r}")
+        print(f"RESULT {label}_predicted_savings={r.predicted_savings!r}")
+        print(f"RESULT {label}_predicted_cost={r.predicted_cost!r}")
 
 
 def _refused_kwh(model, kw: dict, dhw=None) -> float:
diff --git a/dev/programme/delivery/4014.md b/dev/programme/delivery/4014.md
new file mode 100644
index 0000000000..d8fa691847
--- /dev/null
+++ b/dev/programme/delivery/4014.md
@@ -0,0 +1 @@
+- [#4014](https://github.com/tvofi/heatpump_optimizer/pull/4014) — **open**, R11-SEAM-combi-split: split the combi tank seam (R11-SEAM-combi-split)
diff --git a/docs/configuration.md b/docs/configuration.md
index 9b016600c5..b2b876bbee 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -1095,7 +1095,7 @@ catalog below keys off.
 | Price the supply temperature lift (no mixing valve) | off | on/off | For a plant with **no** mixing valve, where the pump feeds the emitters directly. When on, every plan and cost accounts for the pump working harder to make hotter water: the supply temperature is the model's own weather curve plus the offset learned from the *Supply (flow) water temperature* sensor, if you set one. With that sensor the efficiency health watch also judges the pump at a common water temperature, so a hotter supply is not reported as a failing compressor, and it skips any interval where the sensor has no fresh reading — **so while that sensor is dead the watch does not judge space heating at all**. Readings judged this way keep their own baseline, so switching the option or the sensor on or off starts that baseline afresh rather than comparing unlike numbers. **The learned offset lowers the supply at most 15 K below the modelled curve and raises it at most to a 75 °C supply**; a reading above 75 °C is not learned from. The lift is only charged above a 35 °C supply. Refused together with a throttling valve, whose tank temperature already sets the price. |
 | Buffer tank size | 35 L | 10–1500, 5 steps | The tank between pump and circuits. It is only planned around as a store when a throttling valve exists and the volume is at least 100 L; below that it holds less than one optimizer step of heat. |
 | Maximum buffer tank temperature | 70 °C | 40–90 | A hard ceiling. The tank is never charged above this, however cheap electricity is. |
-| Hot water is made from the buffer tank (combi tank) | off | on/off | For one tank of heating water that serves both heating and hot water with no separate hot water tank: a multifunction or hygiene store with an internal coil, a tank-in-tank, or a fresh-water station on the buffer. The buffer and the hot water are then planned as **one** store, so its heat is counted once. Refused unless the buffer is a store (a throttling valve and at least 100 L), hot water is on and no wood coil heats the hot water. Enter the tank's heating-water volume as the buffer size. For the buffer cooling rate, prefer the datasheet's ErP standing loss S in watts at 65 °C: the loss per kelvin is S / 45 K, assuming a 20 °C room. Example: 111 W over 504 L is 2.47 W/K, about 0.106 °C/h at the 25 K reference. One probe is read as the whole tank's mean, so point the buffer sensor at the middle well (with a hot water sensor only, that one is used). A tall, stratified store without a middle well has no single probe that reads its mean, and a top probe alone reads high, so the plan believes the tank holds more heat than it does. Make the buffer temperature entity a template sensor averaging a top and a bottom probe instead. That average is an estimate of the mean, not the mean itself: the temperature between the two probes does not change in a straight line. As an example, not a guarantee: on one user's 600 L store the top and bottom probes differed by a median 24.8 K, and the top probe alone overstated the stored heat by about 9 kWh. Two tanks in one shell, a buffer section under a hot water section, are not a combi tank: set them up as two tanks. While it is on, DHW Heating Cost (next 24 h), DHW Energy (lifetime) and DHW Cost (lifetime) count what the heat pump spends in hot-water mode, which includes space heat drawn from the tank: it is one store, so no meter can split it by use. Each says so in its `dhw_split` attribute, and so does the climate entity. |
+| Hot water is made from the buffer tank (combi tank) | off | on/off | For one tank of heating water that serves both heating and hot water with no separate hot water tank: a multifunction or hygiene store with an internal coil, a tank-in-tank, or a fresh-water station on the buffer. The buffer and the hot water are then planned as **one** store, so its heat is counted once. Refused unless the buffer is a store (a throttling valve and at least 100 L), hot water is on and no wood coil heats the hot water. Enter the tank's heating-water volume as the buffer size. For the buffer cooling rate, prefer the datasheet's ErP standing loss S in watts at 65 °C: the loss per kelvin is S / 45 K, assuming a 20 °C room. Example: 111 W over 504 L is 2.47 W/K, about 0.106 °C/h at the 25 K reference. One probe is read as the whole tank's mean, so point the buffer sensor at the middle well (with a hot water sensor only, that one is used). A tall, stratified store without a middle well has no single probe that reads its mean, and a top probe alone reads high, so the plan believes the tank holds more heat than it does. Make the buffer temperature entity a template sensor averaging a top and a bottom probe instead. That average is an estimate of the mean, not the mean itself: the temperature between the two probes does not change in a straight line. As an example, not a guarantee: on one user's 600 L store the top and bottom probes differed by a median 24.8 K, and the top probe alone overstated the stored heat by about 9 kWh. Two tanks in one shell, a buffer section under a hot water section, are not a combi tank: set them up as two tanks. While it is on, DHW Heating Cost (next 24 h), DHW Energy (lifetime) and DHW Cost (lifetime) are counted by use. The heat pump's hot-water mode also buys the space heat drawn from the tank, and no meter can split one store by use, so each counts the tap's share of the heat the plan draws from the tank over its day, and the space heat drawn from the tank counts as space heating. Each says so in its `dhw_split` attribute, and so does the climate entity. |
 | How the tank makes hot water | Internal coil | Internal coil / Tank-in-tank / Fresh-water station / Custom | Changing it fills in the two numbers below (coil 0.85 and 30 L, tank-in-tank 0.95 and 150 L, station 0.75 and 0 L); edit them afterwards, or choose Custom. A multifunction store with a 40 L coil is Internal coil with 40 L. |
 | Exchanger effectiveness | 0.85 | 0.1–1 | (tap − cold inlet) / (tank − cold inlet) at your usual draw flow. It moves the tank temperature a tap minimum needs (45 °C at the tap from a 10 °C inlet needs 51.2 °C in the tank at 0.85); the legionella target stays a tank temperature. A station's effectiveness falls with flow (one table: 0.88 at 16 L/min, 0.58 at 38 L/min), so read it at your typical flow; manufacturers recommend at most 60 °C on the primary side. **To measure yours:** charge the tank, then let hot water run at full flow for a few minutes with a thermometer in the stream, until the tap temperature stops changing; read the tank sensor the optimizer uses at the same moment (the ratio belongs to that sensor, wherever it sits in the tank); then let the cold tap run until it settles and enter that reading as *Cold water inlet temperature* (Hot water tank and inlet), or fit a sensor on the cold pipe and set *Cold water inlet sensor*. Divide as above. Do this with a fully charged tank: when the tank is warmer at the top than at the sensor, as after a few showers, the same install read 1.10–1.15 against 0.96 when full. Read the tap value in the stream, not on the pipe, and a hot tank (50 °C and up) gives a larger difference to divide by and so a steadier result than a cool one. |
 | Drinking water held inside the tank | 30 L | 0–500 | The coil's content or the inner tank (about 100–250 L); 0 for a station. It adds to the store's heat capacity. |
diff --git a/tests/case_closures.json b/tests/case_closures.json
index 8ded284867..f9a17e3a18 100644
--- a/tests/case_closures.json
+++ b/tests/case_closures.json
@@ -1,5 +1,5 @@
 {"version": 1,
- "recorded_at": "6edea636015cddf390e42346dfdff2897e9f4efa",
+ "recorded_at": "ba903a70540ff2f1c97612689e79e82f6aa0a3fc",
  "files": [
   "blueprints/automation/notifications.yaml",
   "custom_components/heatpump_optimizer/__init__.py",
@@ -616,6 +616,7 @@
   "custom_components/heatpump_optimizer/dhw_charges.py",
   "custom_components/heatpump_optimizer/fabric_learning.py",
   "custom_components/heatpump_optimizer/fault_hold.py",
+  "tests/features_inputs.py",
   "tests/plants.py"
  ],
  "scripts": {
@@ -948,6 +949,14 @@
     "#3616 R11-OUTSIDE-ROOMS-3B: the room lift on the solve's record, the why-now row and the narrative": {"files": [1, 2, 3, 4, 5, 7, 9, 11, 12, 14, 15, 16, 17, 20, 22, 23, 24, 25, 26, 28, 29, 30, 31, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 56, 59, 60, 61, 62, 63, 64, 65, 67, 68, 69, 71, 72, 73, 74, 75, 77, 80, 81, 82, 83, 84, 88, 90, 91, 92, 93, 94, 96, 98, 99, 100, 101, 105, 106, 107, 112, 114, 121, 128, 134, 135, 138, 149, 151, 152, 155, 156, 599, 602, 606], "hash": "d2ff1007165a1209a9a1fa2e58a90fd12aa90a98", "needs": ["#1067 W1067-G3 \u2014 a direct plant prices its flow-curve lift", "#1067 W1067-G5 \u2014 the disinfection switch, observe first", "#1067 W1067-G7b-1 \u2014 pre-filling options from a heat-pump device", "#1067 W1067-G7b-3 \u2014 the fuzzy fallback and its labelled corpus", "#1755 \u2014 the worker-fallback streak and cause are per entry, not per hass", "#1913 SW-4 \u2014 GCHV Modbus silent transport via night-mode 518/519", "#224 stage 2 \u2014 optimize's comfort envelope and power ceiling answer for themselves", "#2255 \u2014 one cost source and a coverage-scaled open month", "#236/#237/#240 \u2014 the coordinator's lifecycle seam", "#3616 R11-OUTSIDE-ROOMS-P1: a room list read, summarised, kept out of input health", "#3616 R11-OUTSIDE-ROOMS-P2: a room short of its target lifts the solve's comfort floor", "#3616: a floor-return reading far above the room does not seed the slab", "#369/#370/#1738 \u2014 the duplication window can fire, and --record refuses a laundered regression", "#511 \u2014 the solve worker under Home Assistant's module naming", "#524 \u2014 an unpicklable solve RESULT must raise, never become the plan", "#525 \u2014 nothing blocking runs on Home Assistant's event loop", "#783 \u2014 in-process fallback is capped, not permanent", "3L-G5 \u2014 DHW set-point consistency (#408)", "A factory reset returns settings, learners or both to their defaults", "A zone-sensor swap and the reset action void the heat-loss learners", "Active system identification (item 18)", "Actuation routing: every accepted domain reaches its consumer (#1526)", "Capacity tariff (item 8)", "Closed-loop accuracy (item 11)", "DHW refill coil in the wood tank (v3.15.1)", "Economy mode (audit item 4)", "N-service-clamp/P1 \u2014 the manual plan's expiry clamps to its window and a store sample count loads bounded (D1-s2-54, D1-s2-03)", "One bounded Newton step behind both heat-loss learners (#193 S7)", "P1/P2 \u2014 a stored instant loads aware, or not at all (D1-s1-01, D1-s3-01, D1-s1-02, D1-s3-05)", "P1/P2 \u2014 the pump-duty arbiter's record, unload and mode route, and the frequency map (D1-s3-02, D1-s3-03, D12-s2-02, D1-s3-06)", "P5 \u2014 sysid stands down on the learner freeze, and names every refusal (#1523, #1525)", "R10 N-staleness: the age limit keyed on how a source reports (D14-s3-02)", "R10-CEILING-PROBE: the experiment's step reaches the pump; the ceiling store", "R10-DEMAND-OVERBOOK: the unsensed slab advances by metered heat (#2499)", "R10-DRAW-MAP-EVIDENCE part A: map rows and the learner exclusion", "R10-GENERIC-HEAT-CURVE \u2014 the displace through a number entity, kind offset", "R10-GENERIC-HEAT-CURVE-PERSISTENT \u2014 kind persistent: a stored curve parameter", "R10-HEAT-METER: a delivered-heat counter, split by the mode dwell (#2261)", "R10-HOTFIX-COP-UNMEASURED: a COP sample is measured only from metered heat over metered power", "R10-PROD-RESIDUE-PINS: one plan step width in the arbiter; shutdown re-arms the hass latches", "R10-PUMP-MODEL -- DHW lift, the duty floor channel, the step-start fold", "R11-OUTSIDE-HONEST-STARTS-RUNS: the start count and committed runs", "R11-SEAM-actuation-release: one restore owner for every written entity (ADR-004, D16 ruling 2026-11-15)", "R11-SEAM-learners: the one freeze predicate", "R11-SEAM-learners: the unplanned-charge evidence", "R8-P3 \u2014 one COP law, one humidity, at every planning seam (#1520, #1530)", "R8-P8 round 3: mutation survivors on lines this diff's files carry", "R9 F1.5 \u2014 the worker's spawn and its stop (D1-s2-55, D1-s2-05)", "R9 N-future-instant: a persisted instant ahead of the clock (FI-sw1, FI-sw2, FI-sw3, FI-sw4, FI-rca1)", "R9 P11: the stub clock is aware by default and the stub Store honours version (D1-s1-52, #1740)", "R9 P2: presence answers, not key presence (D12-s3-01, D14-s2-01)", "R9 P2: the cycle's own outcome -- covering quarter, fenced steps, failed solves, an honest press (D2-s3-01, D1-s2-51, D1-s2-91, D1-s4-02, D10-s1-02)", "R9 P6: the unprobed plant state advances from the plan (D12-s1-01)", "R9 P8: money units follow the price feed; bounds scale (D14-s2-02, D12-s3-81)", "Regressions", "Revealed-preference comfort tuning (item 19)", "Room history and the identifiability report", "Store loaders discard corrupt payloads (#238)", "T2 \u2014 peak & power (#7 #5 #3 #22)", "T3 \u2014 hot water (#32 #18 #20 #24 #47 #9 #28 #6)", "T4a \u2014 insurance and detectors (#42 #26 #11 #12)", "T4b \u2014 weather inputs and learners (#21 #30 #17 #36 #53 #2)", "T5 \u2014 comfort floors (#16 #54)", "T7 \u2014 inverter frequency (#61)", "Two-hour boost overlays", "Two-zone loss split learning (item 31)", "Unit-correct write target for flow set-point entities (#398)", "Unknown price horizon (item 7)", "Unload lifecycle and Tibber failure semantics (D10-06/07/09)", "W5-G7 t1: the coordinator's core lifecycle and error paths (#195)", "W5-G7 t2: the learning seam's guards and store arms (#195)", "W5-G7 t5: the lifecycle methods (#195)", "W5-G8 b: advisories and the worker bootstrap (#195)", "apply_topology accepts every place the setup page draws (#546)", "duty-switch restart learning, part A (design duty-switch-restart-learning)", "early cut-off \u2014 a warm room stops a space-heating pump inside the interval", "exception translations (D10-17, #217)", "pump-duty arbiter \u2014 mode and set-points per plan step, held while the optimizer is active", "service operational failures raise (D10-04, #294)", "smart_write: the optimizer commands the valve (item 29)", "stuck prices skip the service solve (#239)", "supply switch at step boundaries (#2492, R10-SAV-ACTUATION)", "supply switch: minimum run and pause, restart", "supply switch: the cycle writes the step it lands in", "sysid two-state fit survives a drifting room sensor (R6 D7-03)", "the jointly-raised branch ships when the coil is not monotone (R7 D0-01)", "v4.0.2 \u2014 entry lifecycle, the solve boundary, store writes", "v5.1.1 \u2014 reloads that change nothing, and setups that do not solve", "v5.1.10 \u2014 a commanded cycle is credited only when something saw it", "v5.1.10 \u2014 free disinfection cannot latch the timer either", "v5.1.10 \u2014 the charge limit is the charge limit, every ordinary day", "v5.1.10 \u2014 the disinfection timer cannot latch", "v5.1.3 \u2014 an unusable sensor freezes the learners, not just a quiet one", "v5.3.0 review 2 \u2014 the block never actuates", "v5.3.0 review 2 \u2014 the health watch judges like against like", "v5.3.0 review 2 \u2014 the smaller repairs", "v5.3.0 \u2014 a blocked channel is suppressed, and visibly so", "v5.3.0 \u2014 offline, fault and cooling freeze the real learners", "\u00b0F set-points: one unit rule for every set-point write (D12-s3-01, L1, L2)"], "seconds": 0.01}
    }
   },
+  "tests/features_inputs.py": {
+   "blob": "c21711c7f77ce6fc91ea711227cb7beb41a44069", "header_hash": "c5897066f4ee4c7c59bb9db60ed577086822006d", "at": "ba903a70540ff2f1c97612689e79e82f6aa0a3fc",
+   "header": [1, 2, 3, 4, 5, 7, 9, 11, 12, 14, 15, 16, 17, 20, 22, 23, 24, 25, 26, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 56, 58, 59, 60, 61, 62, 63, 64, 65, 67, 68, 69, 71, 72, 73, 74, 75, 77, 80, 81, 82, 83, 84, 88, 90, 91, 92, 93, 94, 96, 98, 99, 100, 101, 105, 106, 107, 112, 121, 122, 123, 128, 134, 135, 136, 138, 139, 140, 141, 142, 143, 145, 146, 147, 149, 151, 152, 153, 154, 155, 156, 599, 600, 601, 602, 604, 605, 606, 613, 614, 615, 616, 617],
+   "spans": {
+    "R11-SEAM-combi-split: hot water counted by use on a combi store, the fraction and the forecast": {"files": [2, 4, 14, 15, 22, 24, 25, 29, 30, 33, 37, 39, 43, 45, 52, 53, 59, 61, 62, 64, 71, 72, 74, 75, 84, 91, 98, 99, 100, 107, 112, 121, 134, 151, 155, 156, 599, 600, 613, 616, 617], "hash": "e12abfe63ff05d04c938df4d6c466f946cf8389b", "needs": [], "seconds": 17.45},
+    "R11-SEAM-combi-split: the settlement counts hot water by use, the reasons by duty": {"files": [2, 3, 4, 5, 7, 9, 11, 12, 14, 15, 16, 17, 20, 22, 23, 24, 25, 26, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 56, 58, 59, 60, 61, 62, 63, 64, 65, 67, 68, 69, 71, 72, 73, 74, 75, 77, 81, 82, 83, 84, 88, 90, 91, 92, 93, 94, 96, 98, 99, 100, 101, 105, 106, 107, 112, 121, 128, 134, 135, 136, 138, 140, 142, 143, 146, 147, 149, 151, 152, 155, 156, 599, 601, 602, 604, 605, 606, 613, 614, 615, 616, 617], "hash": "bea66d5649c796a1581cb5428bbeb32cd0e2dc22", "needs": [], "seconds": 0.01}
+   }
+  },
   "tests/features_plan.py": {
    "blob": "fe17a47108d612b7cd9918b10617753c39055664", "header_hash": "ba32fd9c3ace573fbfa0621b1b475d7f99ff30c3", "at": "",
    "header": [1, 2, 3, 4, 5, 7, 9, 11, 12, 14, 15, 16, 17, 20, 22, 23, 24, 25, 26, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 56, 58, 59, 60, 61, 62, 63, 64, 65, 67, 68, 69, 71, 72, 73, 74, 75, 77, 80, 81, 82, 83, 84, 88, 90, 91, 92, 93, 94, 96, 98, 99, 100, 101, 105, 106, 107, 112, 121, 122, 123, 128, 134, 135, 136, 138, 139, 140, 141, 142, 143, 145, 146, 147, 149, 151, 152, 153, 154, 155, 599, 600, 601, 602, 603, 604, 605, 606],
@@ -963,7 +972,7 @@
     "The pump's fault record (R11-OWNER-FAULT-TEXT)": {"files": [1, 2, 3, 4, 5, 7, 9, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 71, 72, 73, 74, 75, 76, 77, 79, 80, 81, 82, 83, 84, 86, 88, 90, 91, 92, 93, 94, 96, 98, 99, 100, 101, 105, 106, 107, 112, 121, 127, 128, 129, 130, 134, 135, 136, 137, 138, 140, 141, 142, 143, 145, 146, 147, 148, 149, 150, 151, 152, 153, 155, 162, 599, 601, 602, 604, 605, 606, 607, 608, 613, 614, 615], "hash": "395a06d46d1eac2bf22e57f3a941ff41ccb058b0", "needs": [], "seconds": 0.07},
     "R11-SEAM-cycle-reporting: how a failure is reported (D1-s3-05, D1-s3-06, D1-s3-07, D10-s1-01, D7-s2-03)": {"files": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 88, 89, 90, 91, 92, 93, 94, 96, 97, 98, 99, 100, 101, 105, 106, 107, 112, 121, 127, 128, 134, 135, 136, 138, 140, 141, 142, 143, 145, 146, 147, 149, 151, 152, 153, 155, 162, 599, 600, 601, 602, 604, 605, 606, 607, 608, 613, 614, 615], "hash": "c4ce57e630930412645d796f3d2b3e122c403f6e", "needs": ["The pump's fault record (R11-OWNER-FAULT-TEXT)"], "seconds": 1.85},
     "fabric_learning: the fabric folds as functions of interval values": {"files": [1, 2, 3, 5, 7, 9, 11, 12, 14, 15, 16, 17, 20, 21, 22, 23, 25, 26, 28, 29, 30, 31, 34, 35, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 56, 58, 59, 60, 61, 62, 63, 64, 65, 67, 68, 69, 71, 72, 73, 74, 75, 77, 81, 82, 83, 88, 90, 92, 93, 94, 96, 98, 99, 100, 101, 105, 106, 107, 112, 121, 128, 134, 135, 136, 138, 140, 142, 143, 146, 147, 149, 151, 152, 155, 162, 601, 605, 606, 608, 614, 615], "hash": "f7dc101556d316ec8dc853da554217b8aea5291d", "needs": ["The pump's fault record (R11-OWNER-FAULT-TEXT)"], "seconds": 0.0},
-    "R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on": {"files": [1, 2, 3, 4, 5, 7, 9, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 56, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 71, 72, 73, 74, 75, 76, 77, 79, 81, 82, 83, 84, 88, 90, 91, 92, 93, 94, 95, 96, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 112, 121, 127, 128, 134, 135, 136, 137, 138, 140, 141, 142, 143, 145, 146, 147, 148, 149, 150, 151, 152, 153, 155, 162, 599, 601, 602, 604, 605, 606, 607, 608, 613, 614, 615, 616], "hash": "9ee6a42f2f12646414eaea757229b38e5f7fcc05", "needs": ["The pump's fault record (R11-OWNER-FAULT-TEXT)", "fabric_learning: the fabric folds as functions of interval values"], "seconds": 0.46}
+    "R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on": {"files": [1, 2, 3, 4, 5, 7, 9, 11, 12, 13, 14, 15, 16, 17, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 43, 44, 45, 46, 47, 48, 49, 50, 51, 52, 53, 54, 56, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 71, 72, 73, 74, 75, 76, 77, 79, 81, 82, 83, 84, 88, 90, 91, 92, 93, 94, 95, 96, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 112, 121, 127, 128, 134, 135, 136, 137, 138, 140, 141, 142, 143, 145, 146, 147, 148, 149, 150, 151, 152, 153, 155, 162, 599, 601, 602, 604, 605, 606, 607, 608, 613, 614, 615, 617], "hash": "9ee6a42f2f12646414eaea757229b38e5f7fcc05", "needs": ["The pump's fault record (R11-OWNER-FAULT-TEXT)", "fabric_learning: the fabric folds as functions of interval values"], "seconds": 0.46}
    }
   }
  }
diff --git a/tests/case_select.py b/tests/case_select.py
index 226d267f96..2d2858e3c3 100644
--- a/tests/case_select.py
+++ b/tests/case_select.py
@@ -64,7 +64,8 @@ ROOT = Path(__file__).resolve().parent.parent
 TABLE = ROOT / "tests" / "case_closures.json"
 VERSION = 1
 SCRIPTS = ("tests/features.py", "tests/entities.py", "tests/features_plan.py",
-           "tests/features_surface.py", "tests/features_model.py",
+           "tests/features_surface.py", "tests/features_inputs.py",
+           "tests/features_model.py",
            "tests/features_actuation.py")
 _TOOL_ID = 4  # a sys.monitoring tool slot no debugger, profiler or coverage tool claims
 
diff --git a/tests/ci_budgets.json b/tests/ci_budgets.json
index c9c6f72420..5bc868b91c 100644
--- a/tests/ci_budgets.json
+++ b/tests/ci_budgets.json
@@ -25,8 +25,8 @@
  "archscore.untyped_payload_keys": 0,
  "archscore.unused_boundary_imports": 0,
  "critical_path_minutes": 23.574,
- "reason": "script_runs_per_push 64 -> 66 and script_runs_full_case_pr 76 -> 78 (R11-OUTSIDE-COP-SOURCE, #4002 by Markus8510, merge of origin/main 7c9ffb609d after R11-OWNER-COOLING-AUTORETURN): main recorded 62 -> 64 and 74 -> 76 for tests/features_actuation.py; the branch adds tests/features_model.py, the model seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 62 -> 64 and script_runs_full_case_pr 74 -> 76 (R11-OWNER-COOLING-AUTORETURN, merged over origin/main 6aee1e5b92, which recorded 60 -> 62 and 72 -> 74 for tests/boost_duration.py): tests/features_actuation.py, the actuation seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names actuation for the cooling-return span, which the freeze refuses in features.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: script_runs_per_push 60 -> 62 and script_runs_full_case_pr 72 -> 74 (R11-OWNER-BOOST-DURATION, under the owner's scope-all mandate 6893738184): tests/boost_duration.py, the script the approved design note names beside tests/block_duty.py, is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: archscore.layer_violations 22 -> 2 (R11-SEAM-inputs-freshness p2, issue 3789, D7-s1-06): the value tools/audit/archscore's vector.measure derives at 42d4b33cf3, where ADR-002 part 2 (#3930) left inputs.py with no Home Assistant import and dev/audit/rounds/round11/D7/s1/m7_layer_edges.py prints only the two carriers ADR-002 keeps, setpoint_check and snapshots. At 22 a function-scope homeassistant import planted in inputs.py (6 violations, the pre-#3930 count) graded ok; at 2 it grows. No other row re-recorded. Previous reason: script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
+ "reason": "script_runs_per_push 66 -> 68 and script_runs_full_case_pr 78 -> 80 (R11-SEAM-combi-split, merge of origin/main 37086c73d8 under the owner's scope-all mandate 6893738184): main recorded 64 -> 66 and 76 -> 78 for tests/features_model.py (R11-OUTSIDE-COP-SOURCE); the branch recorded the same +2 for tests/features_inputs.py, the inputs seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives, and once more each on a full-case pull-request run; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 64 -> 66 and script_runs_full_case_pr 76 -> 78 (R11-OUTSIDE-COP-SOURCE, #4002 by Markus8510, merge of origin/main 7c9ffb609d after R11-OWNER-COOLING-AUTORETURN): main recorded 62 -> 64 and 74 -> 76 for tests/features_actuation.py; the branch adds tests/features_model.py, the model seam script of the tests/features.py freeze, one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; the merged tree carries both. No other row re-recorded. Previous reason: script_runs_per_push 62 -> 64 and script_runs_full_case_pr 74 -> 76 (R11-OWNER-COOLING-AUTORETURN, merged over origin/main 6aee1e5b92, which recorded 60 -> 62 and 72 -> 74 for tests/boost_duration.py): tests/features_actuation.py, the actuation seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py --seam names actuation for the cooling-return span, which the freeze refuses in features.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: script_runs_per_push 60 -> 62 and script_runs_full_case_pr 72 -> 74 (R11-OWNER-BOOST-DURATION, under the owner's scope-all mandate 6893738184): tests/boost_duration.py, the script the approved design note names beside tests/block_duty.py, is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives; no other row re-recorded. Previous reason: archscore.layer_violations 22 -> 2 (R11-SEAM-inputs-freshness p2, issue 3789, D7-s1-06): the value tools/audit/archscore's vector.measure derives at 42d4b33cf3, where ADR-002 part 2 (#3930) left inputs.py with no Home Assistant import and dev/audit/rounds/round11/D7/s1/m7_layer_edges.py prints only the two carriers ADR-002 keeps, setpoint_check and snapshots. At 22 a function-scope homeassistant import planted in inputs.py (6 violations, the pre-#3930 count) graded ok; at 2 it grows. No other row re-recorded. Previous reason: script_runs_per_push 58 -> 60 and script_runs_full_case_pr 70 -> 72 (R11-OWNER-FAULT-TEXT, merged over origin/main 46626b09, which recorded 56 -> 58 and 68 -> 70 for tests/features_plan.py): tests/features_surface.py, a seam script of the tests/features.py freeze (dev/audit/harnesses/features_freeze.py), is one more script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (36+22 -> 37+23); no other row re-recorded. Previous reason: script_runs_per_push 56 -> 58 and script_runs_full_case_pr 68 -> 70 (R11-OWNER-MODE-LEGS): tests/features_plan.py, the plan seam's feature script (tests/features.py is frozen, dev/audit/harnesses/features_freeze.py), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (35+21 -> 36+22); no other row re-recorded. Previous reason: Merge of origin/main 3210fcd7 into R11-SEAM-entity-service: each row takes the lower side, script_runs_per_push takes main's 56, and every archscore row re-measured on the merged tree by ci_ratchet.archscore_metrics is at or under it (dead_members 0, public_unused 0). The two rows' reasons: Two rows lowered (R11-SEAM-entity-service), each at the value tools/audit/archscore's vector.measure derives at 96d8a05b2159 (score.py --diff a8efe1d1c2a8 reads dead_members 1 -> 0 and public_unused 1 -> 0): the D7-s1-05 avail arm and the window-in-force owner leave no dead member and no unused public symbol, so a planted one is refused (field_coverage's census rows). No other row moves. Previous reason: script_runs_per_push 54 -> 56 (R11-SEAM-tests): tests/cycle_lane.py, the coordinator-cycle lane (D9-s3-02), is a new script measured once by the closures instrument and once by the coverage fast stage, the every-script-once count tests/entities.py derives (34+20 -> 35+21); no other row re-recorded. Previous reason: critical_path_minutes made report-only and critical_path_minutes_band deleted (R10-CI-SLIM card C2, owner ruling 2026-11-05): the ratchet prints it against this reference and never grades it; no value re-recorded. Previous reason: critical_path_minutes re-recorded 21.983 -> 23.574, the value CI printed at 8bf45e5dc (run 42038071453; also 23.351 at 788e8ceed, 23.43 at 7af0c2a79, 23.574 at b707d8932). No job's work grew in the diff: the 0ae75bf31 window already read at the band edge (23.287 against 21.983+1.3=23.283 when replayed from its job timings), and the chain prelude -> tests / closures -> tests / ci-ratchet is priced on `closures` at a 1318 s probed median (1191..1455 over the window) with ci-ratchet at 77 s. The same change runs the ratchet job's two independent fetches concurrently (a real cut of the chain's tail). Band 1.3 unchanged. Previous reason: critical_path_minutes re-recorded at 21.983 under a new statistic (R10-HOTFIX-CI-CRITPATH-3): main went red from 8f286293b, a diff of seven delivery-row .md files, at GREW 40.817 on 34.267+1.3. No job's work grew and no runner queue moved it: each heavy tests lane draws hosted runners of different speed on the same work (per-script ratios 1.6-2.9, one reference solve 45.0 ms against 18.8 ms), so the median of per-run critical paths read the host draw. The metric is now window_work_minutes over the newest 16 push runs: every job priced at its fastest success run in the window (a run under a third of the job's window median did other work and never prices it), summed along each run's own critical chain, the longest kept. 21.983 is critical_path_minutes(stat=record) over the 40 completed ci.yml push runs 41363452534..41577822624 (dev/audit/harnesses/r10_hotfix_ci_critpath_3/runs.json), the largest of its 25 sixteen-run windows (19.967..21.983). critical_path_minutes_band stays 1.3: the most any window read past the record of every window before it is 0.55 (replay.py beside that runs.json); every other row is unchanged and at zero tolerance (previous reason: band added at 1.3, R10-HOTFIX-CI-CRITPATH-2, owner ruling 2026-10-31 under mandate 6329234399).",
  "recorded_at": "42d4b33cf33334bf79fdf5f6e1486221d948430e",
- "script_runs_full_case_pr": 78,
- "script_runs_per_push": 66
+ "script_runs_full_case_pr": 80,
+ "script_runs_per_push": 68
 }
diff --git a/tests/closures.json b/tests/closures.json
index 435a694bc1..0c9d3a6baf 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -347,6 +347,7 @@
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/freq_control.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
+   "custom_components/heatpump_optimizer/heat_energy.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/log_latch.py",
    "custom_components/heatpump_optimizer/manual_plan.py",
@@ -354,6 +355,7 @@
    "custom_components/heatpump_optimizer/optimizer.py",
    "custom_components/heatpump_optimizer/payload.py",
    "custom_components/heatpump_optimizer/plan_step.py",
+   "custom_components/heatpump_optimizer/pump_mode.py",
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/rooms.py",
    "custom_components/heatpump_optimizer/runs.py",
@@ -1855,6 +1857,7 @@
    "tests/env_drift.py",
    "tests/features.py",
    "tests/features_actuation.py",
+   "tests/features_inputs.py",
    "tests/features_model.py",
    "tests/features_plan.py",
    "tests/features_surface.py",
@@ -1984,6 +1987,7 @@
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/freq_control.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
+   "custom_components/heatpump_optimizer/heat_energy.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/log_latch.py",
    "custom_components/heatpump_optimizer/manual_plan.py",
@@ -1991,6 +1995,7 @@
    "custom_components/heatpump_optimizer/optimizer.py",
    "custom_components/heatpump_optimizer/payload.py",
    "custom_components/heatpump_optimizer/plan_step.py",
+   "custom_components/heatpump_optimizer/pump_mode.py",
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/rooms.py",
    "custom_components/heatpump_optimizer/runs.py",
@@ -2305,6 +2310,7 @@
    "tests/features.py",
    "tests/features_actuation.py",
    "tests/features_frozen_budgets.json",
+   "tests/features_inputs.py",
    "tests/features_model.py",
    "tests/features_plan.py",
    "tests/features_surface.py",
@@ -3180,6 +3186,127 @@
    "tests/plants.py",
    "tests/profiles.py"
   ],
+  "tests/features_inputs.py": [
+   "custom_components/heatpump_optimizer/__init__.py",
+   "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/arbiter_record.py",
+   "custom_components/heatpump_optimizer/away.py",
+   "custom_components/heatpump_optimizer/batchmath.py",
+   "custom_components/heatpump_optimizer/battery.py",
+   "custom_components/heatpump_optimizer/boost.py",
+   "custom_components/heatpump_optimizer/circulation.py",
+   "custom_components/heatpump_optimizer/comfort_band.py",
+   "custom_components/heatpump_optimizer/comfort_floor.py",
+   "custom_components/heatpump_optimizer/comfort_learning.py",
+   "custom_components/heatpump_optimizer/const.py",
+   "custom_components/heatpump_optimizer/coordinator.py",
+   "custom_components/heatpump_optimizer/cop_law.py",
+   "custom_components/heatpump_optimizer/currency.py",
+   "custom_components/heatpump_optimizer/curve_learning.py",
+   "custom_components/heatpump_optimizer/defrost.py",
+   "custom_components/heatpump_optimizer/dhw_charges.py",
+   "custom_components/heatpump_optimizer/dhw_draws.py",
+   "custom_components/heatpump_optimizer/dhw_learning.py",
+   "custom_components/heatpump_optimizer/dhw_planner.py",
+   "custom_components/heatpump_optimizer/dhw_schedule.py",
+   "custom_components/heatpump_optimizer/dhw_start.py",
+   "custom_components/heatpump_optimizer/diagnosis.py",
+   "custom_components/heatpump_optimizer/disinfection.py",
+   "custom_components/heatpump_optimizer/draw_range.py",
+   "custom_components/heatpump_optimizer/drift.py",
+   "custom_components/heatpump_optimizer/driving_grade.py",
+   "custom_components/heatpump_optimizer/duty_ledger.py",
+   "custom_components/heatpump_optimizer/duty_legs.py",
+   "custom_components/heatpump_optimizer/duty_switch.py",
+   "custom_components/heatpump_optimizer/early_cutoff.py",
+   "custom_components/heatpump_optimizer/entity.py",
+   "custom_components/heatpump_optimizer/entry_config.py",
+   "custom_components/heatpump_optimizer/external_heat.py",
+   "custom_components/heatpump_optimizer/fabric_learning.py",
+   "custom_components/heatpump_optimizer/fault_hold.py",
+   "custom_components/heatpump_optimizer/flow_anchor.py",
+   "custom_components/heatpump_optimizer/flow_lift.py",
+   "custom_components/heatpump_optimizer/flow_limit.py",
+   "custom_components/heatpump_optimizer/flow_meter.py",
+   "custom_components/heatpump_optimizer/freq_control.py",
+   "custom_components/heatpump_optimizer/frost_hold.py",
+   "custom_components/heatpump_optimizer/grid_fee.py",
+   "custom_components/heatpump_optimizer/heat_curve.py",
+   "custom_components/heatpump_optimizer/heat_energy.py",
+   "custom_components/heatpump_optimizer/inputs.py",
+   "custom_components/heatpump_optimizer/issues.py",
+   "custom_components/heatpump_optimizer/learner_progress.py",
+   "custom_components/heatpump_optimizer/learning_freeze.py",
+   "custom_components/heatpump_optimizer/ledger.py",
+   "custom_components/heatpump_optimizer/legionella.py",
+   "custom_components/heatpump_optimizer/log_latch.py",
+   "custom_components/heatpump_optimizer/manual_plan.py",
+   "custom_components/heatpump_optimizer/mixing_valve.py",
+   "custom_components/heatpump_optimizer/modbus_prefill.py",
+   "custom_components/heatpump_optimizer/narrative.py",
+   "custom_components/heatpump_optimizer/number_restore.py",
+   "custom_components/heatpump_optimizer/off_restore.py",
+   "custom_components/heatpump_optimizer/open_meteo.py",
+   "custom_components/heatpump_optimizer/optimizer.py",
+   "custom_components/heatpump_optimizer/payload.py",
+   "custom_components/heatpump_optimizer/plan_slots.py",
+   "custom_components/heatpump_optimizer/plan_step.py",
+   "custom_components/heatpump_optimizer/power_guard.py",
+   "custom_components/heatpump_optimizer/presets.py",
+   "custom_components/heatpump_optimizer/price_model.py",
+   "custom_components/heatpump_optimizer/price_tiles.py",
+   "custom_components/heatpump_optimizer/pump_arbiter.py",
+   "custom_components/heatpump_optimizer/pump_mode.py",
+   "custom_components/heatpump_optimizer/pump_schedule.py",
+   "custom_components/heatpump_optimizer/pump_signals.py",
+   "custom_components/heatpump_optimizer/pv.py",
+   "custom_components/heatpump_optimizer/quiet_windows.py",
+   "custom_components/heatpump_optimizer/room_history.py",
+   "custom_components/heatpump_optimizer/room_record.py",
+   "custom_components/heatpump_optimizer/rooms.py",
+   "custom_components/heatpump_optimizer/running_signal.py",
+   "custom_components/heatpump_optimizer/runs.py",
+   "custom_components/heatpump_optimizer/setpoint_check.py",
+   "custom_components/heatpump_optimizer/slab_seed.py",
+   "custom_components/heatpump_optimizer/slot_drivers.py",
+   "custom_components/heatpump_optimizer/snapshots.py",
+   "custom_components/heatpump_optimizer/solve_gate.py",
+   "custom_components/heatpump_optimizer/store.py",
+   "custom_components/heatpump_optimizer/supply_hold.py",
+   "custom_components/heatpump_optimizer/sysid.py",
+   "custom_components/heatpump_optimizer/tariff.py",
+   "custom_components/heatpump_optimizer/thermal_model.py",
+   "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/wear.py",
+   "custom_components/heatpump_optimizer/whatif.py",
+   "custom_components/heatpump_optimizer/wood_fuel.py",
+   "tests/features_inputs.py",
+   "tests/golden.py",
+   "tests/harness.py",
+   "tests/hastub/homeassistant/__init__.py",
+   "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/mqtt.py",
+   "tests/hastub/homeassistant/config_entries.py",
+   "tests/hastub/homeassistant/const.py",
+   "tests/hastub/homeassistant/core.py",
+   "tests/hastub/homeassistant/exceptions.py",
+   "tests/hastub/homeassistant/helpers/__init__.py",
+   "tests/hastub/homeassistant/helpers/aiohttp_client.py",
+   "tests/hastub/homeassistant/helpers/config_validation.py",
+   "tests/hastub/homeassistant/helpers/device_registry.py",
+   "tests/hastub/homeassistant/helpers/dispatcher.py",
+   "tests/hastub/homeassistant/helpers/entity.py",
+   "tests/hastub/homeassistant/helpers/entity_registry.py",
+   "tests/hastub/homeassistant/helpers/event.py",
+   "tests/hastub/homeassistant/helpers/issue_registry.py",
+   "tests/hastub/homeassistant/helpers/storage.py",
+   "tests/hastub/homeassistant/helpers/update_coordinator.py",
+   "tests/hastub/homeassistant/loader.py",
+   "tests/hastub/homeassistant/util/__init__.py",
+   "tests/hastub/homeassistant/util/dt.py",
+   "tests/plants.py",
+   "tests/profiles.py"
+  ],
   "tests/features_model.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
@@ -4780,6 +4907,7 @@
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/freq_control.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
+   "custom_components/heatpump_optimizer/heat_energy.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/log_latch.py",
    "custom_components/heatpump_optimizer/manual_plan.py",
@@ -4787,6 +4915,7 @@
    "custom_components/heatpump_optimizer/optimizer.py",
    "custom_components/heatpump_optimizer/payload.py",
    "custom_components/heatpump_optimizer/plan_step.py",
+   "custom_components/heatpump_optimizer/pump_mode.py",
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/rooms.py",
    "custom_components/heatpump_optimizer/runs.py",
@@ -5078,6 +5207,7 @@
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/freq_control.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
+   "custom_components/heatpump_optimizer/heat_energy.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/log_latch.py",
    "custom_components/heatpump_optimizer/manual_plan.py",
@@ -5086,6 +5216,7 @@
    "custom_components/heatpump_optimizer/payload.py",
    "custom_components/heatpump_optimizer/plan_step.py",
    "custom_components/heatpump_optimizer/presets.py",
+   "custom_components/heatpump_optimizer/pump_mode.py",
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/room_history.py",
    "custom_components/heatpump_optimizer/rooms.py",
@@ -5369,6 +5500,7 @@
    "custom_components/heatpump_optimizer/flow_lift.py",
    "custom_components/heatpump_optimizer/freq_control.py",
    "custom_components/heatpump_optimizer/grid_fee.py",
+   "custom_components/heatpump_optimizer/heat_energy.py",
    "custom_components/heatpump_optimizer/inputs.py",
    "custom_components/heatpump_optimizer/log_latch.py",
    "custom_components/heatpump_optimizer/manual_plan.py",
@@ -5376,6 +5508,7 @@
    "custom_components/heatpump_optimizer/optimizer.py",
    "custom_components/heatpump_optimizer/payload.py",
    "custom_components/heatpump_optimizer/plan_step.py",
+   "custom_components/heatpump_optimizer/pump_mode.py",
    "custom_components/heatpump_optimizer/pv.py",
    "custom_components/heatpump_optimizer/rooms.py",
    "custom_components/heatpump_optimizer/runs.py",
@@ -7325,7 +7458,7 @@
   },
   "tests/block_duty.py": {
    "rc": 0,
-   "seconds": 12.8
+   "seconds": 36.7
   },
   "tests/boost_drift_replay.py": {
    "rc": 0,
@@ -7349,7 +7482,7 @@
   },
   "tests/cycle_lane.py": {
    "rc": 0,
-   "seconds": 45.3
+   "seconds": 129.5
   },
   "tests/debug_collect.py": {
    "rc": 0,
@@ -7361,7 +7494,7 @@
   },
   "tests/doc_claims.py": {
    "rc": 0,
-   "seconds": 26.0
+   "seconds": 56.1
   },
   "tests/dst_checks.py": {
    "rc": 0,
@@ -7387,6 +7520,10 @@
    "rc": 0,
    "seconds": 5.1
   },
+  "tests/features_inputs.py": {
+   "rc": 0,
+   "seconds": 41.7
+  },
   "tests/features_model.py": {
    "rc": 0,
    "seconds": 1.7
@@ -7401,7 +7538,7 @@
   },
   "tests/finite_boundary.py": {
    "rc": 0,
-   "seconds": 84.6
+   "seconds": 190.4
   },
   "tests/frontend.py": {
    "rc": 0,
@@ -7413,19 +7550,19 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 12.3
+   "seconds": 25.3
   },
   "tests/ha_contract.py": {
    "rc": 0,
-   "seconds": 0.2
+   "seconds": 0.5
   },
   "tests/harness_headers.py": {
    "rc": 0,
-   "seconds": 443.6
+   "seconds": 221.2
   },
   "tests/layout.py": {
    "rc": 0,
-   "seconds": 18.6
+   "seconds": 19.7
   },
   "tests/manual_plan.py": {
    "rc": 0,
@@ -7445,7 +7582,7 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 0.8
+   "seconds": 1.8
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -7453,7 +7590,7 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 764.4
+   "seconds": 1763.7
   },
   "tests/structure.py": {
    "rc": 0,
@@ -7461,7 +7598,7 @@
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 0.3
+   "seconds": 0.8
   },
   "tests/validate.py": {
    "rc": 0,
diff --git a/tests/doc_claims.py b/tests/doc_claims.py
index d572ce992a..492926bdfb 100644
--- a/tests/doc_claims.py
+++ b/tests/doc_claims.py
@@ -5193,7 +5193,7 @@ def check_stateless() -> None:
 def check_combi_dhw_split() -> None:
     from heatpump_optimizer import entity
 
-    claim = "what the heat pump spends in hot-water mode"
+    claim = "counted by use"
     rows = {
         name: next((ln for ln in README.splitlines() if ln.startswith(f"| {name} |")), "")
         for name in ("DHW Heating Cost (next 24 h)", "DHW Energy (lifetime)",
diff --git a/tests/entities.py b/tests/entities.py
index 76b06e030d..8d63b461af 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -2204,8 +2204,8 @@ for name in (
     )
 R.check(
     "the DHW/space split is described rather than implied",
-    "apportioned"
-    in by_name["Lifetime Space Heating Energy"].extra_state_attributes["split_method"],
+    "apportioned" in (_split_m := by_name["Lifetime Space Heating Energy"].extra_state_attributes["split_method"])
+    and "mode entity" in _split_m and "combi store hot water is counted by use" in _split_m,
     "one meter cannot separate two circuits, and pretending otherwise is worse",
 )
 R.check(
@@ -6487,7 +6487,7 @@ R.check(
 # R10-SAV-VALUATION-RESIDUE Carry 10: on a combi store the pump's hot-water
 # mode also buys the space heat drawn from the store (the flux exchange), so
 # the three hot-water figures and the climate attribute carrying the first
-# say which split they show, through ``entity.dhw_split_attributes`` reading
+# say they count by use (R11-SEAM-combi-split), through ``entity.dhw_split_attributes`` reading
 # the model's own ``combi_tank_active``. Static documentation, unrecorded like
 # ``split_method``. The null: the same store with combi off states nothing,
 # and a space figure on the combi store states nothing either.
@@ -6521,12 +6521,12 @@ _c10_split = getattr(_entity_base, "COMBI_DHW_SPLIT", None)
 _c10_dhw = ("DHWHeatingCostSensor", "DHWEnergySensor", "DHWCostSensor",
             "HeatPumpOptimizerClimate")
 R.check(
-    "on a combi store each hot-water figure says it is the pump's hot-water "
-    "mode, space heat drawn from the store included (Carry 10)",
+    "on a combi store each hot-water figure says it is counted by use, space heat "
+    "drawn from the store booked as space (Carry 10, R11-SEAM-combi-split)",
     _c10_on["precondition"]
     and isinstance(_c10_split, str)
     and all((_c10_on[n] or {}).get("dhw_split") == _c10_split for n in _c10_dhw)
-    and "space heat drawn from the store" in _c10_split
+    and "counted by use" in _c10_split and "space heat drawn from the store" in _c10_split
     and "dhw_split" not in _c10_on["SpaceEnergySensor"],
     repr({n: (_c10_on[n] or {}).get("dhw_split") for n in _c10_dhw}),
 )
diff --git a/tests/features_inputs.py b/tests/features_inputs.py
new file mode 100644
index 0000000000..0186c3cbb4
--- /dev/null
+++ b/tests/features_inputs.py
@@ -0,0 +1,287 @@
+"""The inputs seam's feature checks, beside the frozen feature suite.
+
+    PYTHONPATH=tests/hastub python3 tests/features_inputs.py
+
+A seam script of the R11-OWNER-FEATURES-SPLIT freeze
+(dev/audit/harnesses/features_freeze.py): each span here is one whose home,
+by that harness's module table, is the `inputs` seam.
+"""
+from __future__ import annotations
+
+import sys
+from dataclasses import replace
+from datetime import datetime, timedelta
+
+import numpy as np
+from harness import Results, UTC
+from plants import _ct_params, _t2_coord
+from profiles import solve_inputs
+
+from heatpump_optimizer import heat_energy
+from heatpump_optimizer import optimizer as _cr_om
+from heatpump_optimizer.accuracy import AccuracySample
+from heatpump_optimizer.dhw_planner import DhwPlanner
+from heatpump_optimizer.heat_energy import Segment
+from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
+from heatpump_optimizer.thermal_model import ThermalModel, ThermalState
+
+R = Results("Feature modules: the inputs seam")
+
+
+R.section("R11-SEAM-combi-split: hot water counted by use on a combi store, the fraction and the forecast")
+# The owner is heat_energy (combi_dhw_fraction, recount_dhw); the forecast
+# reads it in DhwPlanner._baseline_dhw_economics, the solve carries it on
+# OptimizationResult and the current action. The install is the issue's MFS
+# 600 S (tests/plants.py's _ct_params) on the flux exchange's two-tier day.
+R.check(
+    "combi recount: the fraction is the tap's kWh over the tap's plus the space heat "
+    "drawn from the store (draw 1, space drawn 3, a charging step 2: 0.25; a half kWh "
+    "tap alone: 1.0)",
+    heat_energy.combi_dhw_fraction([1.0, 0.0, 0.0], [0.0, -3.0, 2.0], 1.0) == 0.25
+    and heat_energy.combi_dhw_fraction([2.0, 2.0], [-6.0, -6.0], 0.5) == 0.25
+    and heat_energy.combi_dhw_fraction([0.5], [0.0], 1.0) == 1.0,
+    "heat_energy.combi_dhw_fraction",
+)
+R.check(
+    "and no series, or no outflow at all, is no fraction (never 0 or 1)",
+    heat_energy.combi_dhw_fraction([1.0], None, 1.0) is None
+    and heat_energy.combi_dhw_fraction(None, [-1.0], 1.0) is None
+    and heat_energy.combi_dhw_fraction([0.0, 0.0], [0.0, 3.0], 1.0) is None,
+    "a separate tank and a zero-round solve carry no series",
+)
+
+_CR_P = _ct_params()
+_CR_CFG = dict(horizon_hours=24, time_step_minutes=15, target_temp=21.0, min_temp=19.0, max_temp=23.0)
+#: A space plan where (space + dhw) - dhw is not space in floats, priced so
+#: the 3e-17 residue survives the sum: the no-fraction branch is told apart
+#: from a recount by 1.0 bitwise.
+_CR_SPACE, _CR_DHW, _CR_PRICE = np.array([0.1, 2.0]), np.array([0.2, 0.5]), np.array([1.0, 0.0])
+
+
+def _cr_economics(fraction):
+    """The forecast's split on a fixed two-step plan, priced linearly."""
+    o = HeatPumpOptimizer(ThermalModel(_CR_P), OptimizationConfig(**_CR_CFG))
+    planner = DhwPlanner(o.model, o.config, o._pv_surplus, o._price_known)
+    return planner._baseline_dhw_economics(
+        np.zeros(2), 2, 55.0, lambda kw: float(np.sum(kw * _CR_PRICE)), np.ones(2),
+        _CR_SPACE, _CR_DHW, None, combi_fraction=fraction)
+
+
+_cr_off, _cr_on = _cr_economics(None), _cr_economics(0.25)
+R.check(
+    "combi recount (forecast): with a fraction the hot-water cost is the fraction of the "
+    "duty's, and the baseline and predicted costs, which savings reads, do not move",
+    abs(_cr_off[3] - 0.2) < 1e-12 and abs(_cr_on[3] - 0.25 * 0.2) < 1e-12
+    and _cr_on[1] == _cr_off[1] and _cr_on[2] == _cr_off[2] and list(_cr_on[0]) == list(_cr_off[0]),
+    f"{_cr_off} {_cr_on}",
+)
+R.check(
+    "combi recount null control (forecast): with no fraction the hot-water cost is bitwise "
+    "the marginal-cost rule's, predicted minus the space plan priced alone",
+    _cr_off[3] == _cr_off[2] - float(np.sum(_CR_SPACE * _CR_PRICE))
+    and float(np.sum((_CR_SPACE + _CR_DHW - _CR_DHW) * _CR_PRICE)) != float(np.sum(_CR_SPACE * _CR_PRICE)),
+    f"{_cr_off}",
+)
+
+_CR_PRICES = np.full(96, 1.5)
+_CR_PRICES[:20] = 0.8
+_CR_PRICES[64:80] = 4.0
+
+
+def _cr_solve(rounds=None, combi=True, opt=None):
+    """The flux exchange's day, solved with ``rounds`` exchange rounds (None: the shipped cap)."""
+    opt = opt or HeatPumpOptimizer(ThermalModel(_ct_params(combi=combi)), OptimizationConfig(**_CR_CFG))
+    saved = _cr_om._COMBI_EXCHANGE_ROUNDS
+    if rounds is not None:
+        _cr_om._COMBI_EXCHANGE_ROUNDS = rounds
+    try:
+        return opt, opt.optimize(inputs=solve_inputs(
+            initial_state=ThermalState(room_temperature=21.0, slab_temperature=23.0,
+                                       buffer_tank_temperature=50.0, dhw_temperature=50.0,
+                                       outdoor_temperature=0.0),
+            prices=_CR_PRICES, outdoor_temps=np.full(96, 0.0), wind_speeds=np.zeros(96),
+            precipitation=np.zeros(96), solar_radiation=np.zeros(96),
+            start_time=datetime(2026, 1, 15)))
+    finally:
+        _cr_om._COMBI_EXCHANGE_ROUNDS = saved
+
+
+_cr_opt, _cr_x = _cr_solve()
+_, _cr_0 = _cr_solve(rounds=0)
+R.check(
+    "combi recount (forecast, solve): the exchange's solve carries a fraction in (0, 1) and "
+    "its hot-water cost is under the share of the predicted cost twice that fraction allows; "
+    "the zero-round solve carries none",
+    isinstance(_cr_x.combi_dhw_fraction, float) and 0.0 < _cr_x.combi_dhw_fraction < 1.0
+    and _cr_0.combi_dhw_fraction is None
+    and _cr_x.dhw_heating_cost < _cr_x.predicted_cost * _cr_x.combi_dhw_fraction * 2.0,
+    f"{_cr_x.combi_dhw_fraction} {_cr_x.dhw_heating_cost} {_cr_x.predicted_cost}",
+)
+_cr_act = _cr_opt.get_current_action(_cr_x, _cr_x.timestamps[0])
+_cr_act_0 = _cr_opt.get_current_action(_cr_0, _cr_0.timestamps[0])
+R.check(
+    "combi recount: the current action carries the solve's fraction to the settlement; "
+    "with none (zero rounds, a separate tank) the key is absent",
+    _cr_act.get("combi_dhw_fraction") == _cr_x.combi_dhw_fraction
+    and "combi_dhw_fraction" not in _cr_act_0 and "dhw_power" in _cr_act_0,
+    f"{_cr_act.get('combi_dhw_fraction')} {sorted(_cr_act_0)[:4]}",
+)
+_cr_bare = _cr_opt.get_current_action(
+    replace(_cr_x, predictive_info={"dhw_target_temperature": 55.0}), _cr_x.timestamps[0])
+R.check(
+    "the current action's predictive factors: absent from the solve's insight they read "
+    "1.0, 1.0 and 0.0, and the exchange day's action carries all three",
+    (_cr_bare.get("solar_reduction_factor"), _cr_bare.get("wind_anticipation_factor"),
+     _cr_bare.get("pre_heat_urgency")) == (1.0, 1.0, 0.0)
+    and {"solar_reduction_factor", "wind_anticipation_factor", "pre_heat_urgency"} <= set(_cr_act),
+    f"{[_cr_bare.get(k) for k in ('solar_reduction_factor', 'wind_anticipation_factor', 'pre_heat_urgency')]}",
+)
+_, _cr_after = _cr_solve(rounds=0, opt=_cr_opt)
+R.check(
+    "combi recount: an optimizer's next solve with no exchange round carries no fraction from "
+    "its last one (the fraction is reset at each solve's first hot-water build)",
+    _cr_after.combi_dhw_fraction is None,
+    f"{_cr_after.combi_dhw_fraction}",
+)
+def _cr_traced(fail_at=None):
+    """The exchange's day with every hot-water build's settled space flux captured;
+    ``fail_at``: the build count at which ``_dhw_build`` raises, after ``build``
+    has recorded that round's fraction."""
+    seen = {"nets": [], "draws": None, "dt": None}
+    build, exchange = _cr_om._dhw_build, _cr_om._combi_flux_exchange
+
+    def traced_build(by, h, p_max, **kw):
+        if kw.get("tank_exo_kw") is not None:
+            seen["nets"].append(np.array(kw["tank_exo_kw"], dtype=float))
+            seen["dt"] = h.dt
+            if fail_at is not None and len(seen["nets"]) >= fail_at:
+                raise RuntimeError("injected build failure")
+        return build(by, h, p_max, **kw)
+
+    def traced_exchange(opt, h, planner, space_power, dhw_power, draw_rates, p_max):
+        seen["draws"] = np.array(draw_rates, dtype=float)
+        return exchange(opt, h, planner, space_power, dhw_power, draw_rates, p_max)
+
+    _cr_om._dhw_build, _cr_om._combi_flux_exchange = traced_build, traced_exchange
+    try:
+        return _cr_solve()[1], seen
+    finally:
+        _cr_om._dhw_build, _cr_om._combi_flux_exchange = build, exchange
+
+
+_cr_tr, _cr_seen = _cr_traced()
+_cr_settled = heat_energy.combi_dhw_fraction(_cr_seen["draws"], _cr_seen["nets"][-1], _cr_seen["dt"])
+_cr_first = heat_energy.combi_dhw_fraction(_cr_seen["draws"], _cr_seen["nets"][0], _cr_seen["dt"])
+_cr_flipped = heat_energy.combi_dhw_fraction(_cr_seen["draws"], -_cr_seen["nets"][-1], _cr_seen["dt"])
+R.check(
+    "combi recount (solve): the published fraction is heat_energy's rule over the space flux "
+    "the last hot-water build was handed, the settled one, bitwise -- and that day's first "
+    "round and its sign-flipped flux each give another fraction, so the pin tells them apart",
+    len(_cr_seen["nets"]) >= 2
+    and _cr_tr.combi_dhw_fraction == _cr_settled
+    and _cr_first != _cr_settled and _cr_flipped != _cr_settled,
+    f"builds={len(_cr_seen['nets'])} published={_cr_tr.combi_dhw_fraction} "
+    f"settled={_cr_settled} first={_cr_first} flipped={_cr_flipped}",
+)
+_cr_fail, _cr_fail_seen = _cr_traced(fail_at=2)
+R.check(
+    "combi recount: a co-optimization pass that raises after a build publishes no fraction, "
+    "since the plan it returns is the pre-exchange one",
+    len(_cr_fail_seen["nets"]) >= 2 and _cr_fail.combi_dhw_fraction is None,
+    f"builds={len(_cr_fail_seen['nets'])} fraction={_cr_fail.combi_dhw_fraction}",
+)
+_, _cr_sep_0 = _cr_solve(rounds=0, combi=False)
+_, _cr_sep_x = _cr_solve(combi=False)
+R.check(
+    "combi recount null control: a separate tank carries no fraction and its published "
+    "figures are bitwise one with exchange rounds and without",
+    _cr_sep_0.combi_dhw_fraction is None and _cr_sep_x.combi_dhw_fraction is None
+    and _cr_sep_0.dhw_heating_cost == _cr_sep_x.dhw_heating_cost
+    and _cr_sep_0.predicted_savings == _cr_sep_x.predicted_savings
+    and _cr_sep_0.predicted_cost == _cr_sep_x.predicted_cost,
+    f"{_cr_sep_0.dhw_heating_cost} {_cr_sep_x.dhw_heating_cost}",
+)
+
+
+R.section("R11-SEAM-combi-split: the settlement counts hot water by use, the reasons by duty")
+# The settlement's hot-water line is the duty share recounted by use
+# (heat_energy.recount_dhw), on the planned, the observed-dwell and the
+# unplanned-charge share alike. The T6 reason lines keep the duty share,
+# which is why the plan ran the channel. The pending snapshot carries the
+# action's fraction there.
+_CR_T = datetime(2026, 3, 28, 12, 0, tzinfo=UTC)
+_CR_PENDING = {"price": 2.5, "spot_price": 2.0, "grid_fee": 0.5, "when": _CR_T,
+               "space_reason": "cheap_price", "dhw_reason": "dhw_preheat"}
+
+
+def _cr_book(fraction, *, space=1.5, dhw=0.5, dwell=False, rise=False):
+    """One 2 kWh interval booked on a fresh coordinator: totals, the month's lines, the duty share."""
+    c = _t2_coord()
+    m = heat_energy.meter_of(c)
+    if dwell:
+        m.cycle = (_CR_T - timedelta(hours=1), _CR_T)
+        m.dwell.segments = [Segment(_CR_T - timedelta(hours=2), "space"),
+                            Segment(_CR_T - timedelta(minutes=30), "dhw")]
+    if rise:
+        m.tank_c = (45.0, 50.0)
+    pending = dict(_CR_PENDING, space_power=space, dhw_power=dhw)
+    if fraction is not None:
+        pending["combi_dhw_fraction"] = fraction
+    c._accumulate_energy(AccuracySample(when=_CR_T, actual_power_kw=2.0), 1.0, pending)
+    return dict(c._energy_totals), c._ledger.month_summary("2026-03"), m.booked_dhw_share((space, dhw))
+
+
+_CR_CASES = {"planned": ({}, 0.25), "dwell": ({"dwell": True}, 0.5),
+             "unplanned": ({"space": 2.0, "dhw": 0.0, "rise": True}, 1.0)}
+_cr_b_on = {k: _cr_book(0.25, **kw) for k, (kw, _) in _CR_CASES.items()}
+_cr_b_off = {k: _cr_book(None, **kw) for k, (kw, _) in _CR_CASES.items()}
+R.check(
+    "combi recount (settled): hot water books the duty share times the fraction -- planned "
+    "0.25, observed dwell 0.5, unplanned charge 1.0 -- and the duty share itself is unchanged",
+    all(abs(_cr_b_on[k][0]["dhw_energy_kwh"] - 2.0 * share * 0.25) < 1e-12
+        and abs(_cr_b_on[k][0]["space_energy_kwh"] - 2.0 * (1.0 - share * 0.25)) < 1e-12
+        and abs(_cr_b_on[k][1]["dhw"]["kwh"] - 2.0 * share * 0.25) < 1e-12
+        and _cr_b_on[k][2] == share
+        for k, (_, share) in _CR_CASES.items()),
+    repr({k: (v[0]["dhw_energy_kwh"], v[2]) for k, v in _cr_b_on.items()}),
+)
+R.check(
+    "and the totals and the spot line do not move, and the reason lines keep the duty share",
+    all(_cr_b_on[k][0]["total_energy_kwh"] == _cr_b_off[k][0]["total_energy_kwh"]
+        and _cr_b_on[k][0]["total_cost"] == _cr_b_off[k][0]["total_cost"]
+        and _cr_b_on[k][1]["spot"] == _cr_b_off[k][1]["spot"]
+        and {n: v for n, v in _cr_b_on[k][1].items() if n.startswith("reason:")}
+        == {n: v for n, v in _cr_b_off[k][1].items() if n.startswith("reason:")}
+        for k in _CR_CASES),
+    repr({k: sorted(v[1]) for k, v in _cr_b_on.items()}),
+)
+R.check(
+    "combi recount null control (settled): with no fraction every total and ledger line is "
+    "bitwise the duty split's (a separate tank, a zero-round solve)",
+    all(_cr_b_off[k][0]["dhw_energy_kwh"] == 2.0 * share
+        and _cr_b_off[k][0]["space_energy_kwh"] == 2.0 - 2.0 * share
+        and _cr_b_off[k][1]["dhw"]["kwh"] == 2.0 * share
+        and _cr_b_off[k][1]["space"]["kwh"] == 2.0 - 2.0 * share
+        for k, (_, share) in _CR_CASES.items()),
+    repr({k: (v[0]["dhw_energy_kwh"], v[1]["space"]) for k, v in _cr_b_off.items()}),
+)
+
+
+def _cr_pending(action):
+    """The pending snapshot a cycle takes from ``action``."""
+    c = _t2_coord()
+    c._current_action = action
+    c._record_accuracy()
+    return c._pending_prediction
+
+
+_cr_p_on = _cr_pending({"power": 1.0, "dhw_power": 0.5, "combi_dhw_fraction": 0.25})
+_cr_p_off = _cr_pending({"power": 1.0, "dhw_power": 0.5})
+R.check(
+    "combi recount: the pending snapshot carries the action's fraction, and none off a combi store",
+    _cr_p_on.get("combi_dhw_fraction") == 0.25 and _cr_p_off.get("combi_dhw_fraction", 0.0) is None,
+    f"{_cr_p_on.get('combi_dhw_fraction', 'absent')} {_cr_p_off.get('combi_dhw_fraction', 'absent')}",
+)
+
+
+sys.exit(R.close("FEATURE CHECKS (inputs)"))
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 9da7da0f7c..2d71b9b68c 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -2636,37 +2636,100 @@ R.check(
 )
 
 # ``_lowest_arm`` alone, with a ``through`` that records the state each arm
-# starts from and leaves its own.
-_sco_lo_opt = SimpleNamespace(_space_avail="entry avail", _dhw_requirement="entry requirement")
+# starts from and leaves its own, the combi store's hot-water fraction among it,
+# and keeps what the production arm keeps (``_arm_state``; before it, the
+# availability and the requirement alone).
+_sco_lo_opt = SimpleNamespace(_space_avail="entry avail", _dhw_requirement="entry requirement",
+                              _combi_dhw_fraction="entry fraction")
 _sco_lo_seen = []
 
 
 def _sco_lo_through(arm, first):
-    _sco_lo_seen.append((arm, _sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement))
+    _sco_lo_seen.append((arm, _sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement,
+                         _sco_lo_opt._combi_dhw_fraction))
     if first is not None and not first:
         first.append("the both arm's first stage call")
     _sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement = f"avail {arm}", f"requirement {arm}"
-    return SimpleNamespace(objective_value={"both": 3.0, "operand": 1.0, "unpriced": 2.0}[arm], arm=arm,
-                           kept=(f"avail {arm}", f"requirement {arm}"))
+    _sco_lo_opt._combi_dhw_fraction = f"fraction {arm}"
+    kept = getattr(_sco_om, "_arm_state", lambda o: (o._space_avail, o._dhw_requirement))(_sco_lo_opt)
+    return SimpleNamespace(objective_value={"both": 3.0, "operand": 1.0, "unpriced": 2.0}[arm], arm=arm, kept=kept)
 
 
 _sco_lo = getattr(_sco_om, "_lowest_arm", None)
 _sco_lo_branched = _sco_lo and _sco_lo(_sco_lo_opt, _sco_lo_through, True)
-_sco_lo_state = (_sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement)
+_sco_lo_state = (_sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement, _sco_lo_opt._combi_dhw_fraction)
 _sco_lo_entries = list(_sco_lo_seen)
 _sco_lo_seen.clear()
 _sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement = "entry avail", "entry requirement"
+_sco_lo_opt._combi_dhw_fraction = "entry fraction"
 _sco_lo_plain = _sco_lo and _sco_lo(_sco_lo_opt, _sco_lo_through, False)
 R.check(
-    "each descent arm starts from the solve's entry availability and requirement, the lowest "
-    "ships with its own, and an unbranched solve runs the both arm alone (R11-SEAM-solver-coopt)",
+    "each descent arm starts from the solve's entry availability, requirement and combi hot-water "
+    "fraction, the lowest ships with its own, and an unbranched solve runs the both arm alone "
+    "(R11-SEAM-solver-coopt, R11-SEAM-combi-split)",
     _sco_lo is not None
     and [a for a, *_ in _sco_lo_entries] == ["both", "operand", "unpriced"]
-    and all(entry[1:] == ("entry avail", "entry requirement") for entry in _sco_lo_entries)
-    and _sco_lo_branched.arm == "operand" and _sco_lo_state == ("avail operand", "requirement operand")
+    and all(entry[1:] == ("entry avail", "entry requirement", "entry fraction") for entry in _sco_lo_entries)
+    and _sco_lo_branched.arm == "operand"
+    and _sco_lo_state == ("avail operand", "requirement operand", "fraction operand")
     and [a for a, *_ in _sco_lo_seen] == ["both"] and _sco_lo_plain.arm == "both",
     f"{_sco_lo_entries} {_sco_lo_state} {_sco_lo_seen}",
 )
+# The same on a combi store's solve. The flux exchange inside ``_co_optimize``
+# sets the fraction, so each arm leaves its own; the published fraction and the
+# baseline it prices must be the shipped arm's. No combi store branches in
+# production (its store needs a throttling valve, whose cap repair keeps the first
+# solve unbranched), so the branch is forced at ``_optimize_with_dhw``. On the
+# scan's house at price phase 30 the both arm ships on a tie with the operand
+# and the unpriced arm runs last, with another fraction.
+_sco_cb_real_lo, _sco_cb_seen = _sco_om._lowest_arm, []
+
+
+def _sco_cb_lo(opt, through, branch):
+    arms = []
+
+    def spy(arm, first):
+        got = through(arm, first)
+        arms.append((got, opt._combi_dhw_fraction))
+        return got
+
+    shipped = _sco_cb_real_lo(opt, spy, branch)
+    _sco_cb_seen.append((branch, [f for got, f in arms if got is shipped], opt._combi_dhw_fraction,
+                         [f for _, f in arms]))
+    return shipped
+
+
+def _sco_cb_branched(self, h, planner):
+    return _sco_real_owd(self, _hdr_with(h, branch_descents=True), planner)
+
+
+_sco_cb_params = _sco_om.ThermalParameters(
+    dhw_combi_tank_enabled=True, combi_dhw_effectiveness=0.85, combi_potable_volume_l=40.0,
+    buffer_tank_volume=504.0, mixing_valve_mode="smart_write", dhw_enabled=True, dhw_tank_volume=200.0,
+    min_electrical_power=1.5, max_electrical_power=5.5)
+_sco_cb_cfg = _sco_om.OptimizationConfig(cycling_cost=0.3)
+_sco_cb_cfg.duty_switch_stop_probability, _sco_cb_cfg.duty_switch_off_seconds = _SCO_PAIR, _SCO_OFF
+_sco_cb_out = -2.0 + 3.0 * np.sin(2 * np.pi * (_SCO_STEPS - 50) / 96.0)
+_sco_om._lowest_arm, _sco_om.HeatPumpOptimizer._optimize_with_dhw = _sco_cb_lo, _sco_cb_branched
+try:
+    _sco_cb = _sco_om.HeatPumpOptimizer(_sco_om.ThermalModel(_sco_cb_params), _sco_cb_cfg).optimize(
+        inputs=solve_inputs(
+            initial_state=_sco_om.ThermalState(
+                room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
+                slab_temperature=21.0, outdoor_temperature=float(_sco_cb_out[0]), buffer_tank_temperature=45.0,
+                dhw_temperature=45.0, dhw_hours_since_legionella=20.0),
+            prices=1.3 + 0.9 * np.sin(2 * np.pi * (_SCO_STEPS - 30) / 96.0), outdoor_temps=_sco_cb_out,
+            start_time=datetime(2026, 1, 10, tzinfo=timezone.utc)))
+finally:
+    _sco_om._lowest_arm, _sco_om.HeatPumpOptimizer._optimize_with_dhw = _sco_cb_real_lo, _sco_real_owd
+R.check(
+    "a branched combi solve keeps the shipped arm's hot-water fraction, not the last arm's, "
+    "and publishes the last solve's (R11-SEAM-combi-split)",
+    bool(_sco_cb_seen) and all(branch and kept[:1] == [left] for branch, kept, left, _ in _sco_cb_seen)
+    and any(len(set(fractions)) > 1 and fractions[-1] != kept[0] for _, kept, _, fractions in _sco_cb_seen)
+    and _sco_cb.combi_dhw_fraction == _sco_cb_seen[-1][2],
+    f"{_sco_cb_seen} published {_sco_cb.combi_dhw_fraction}",
+)
 _sco_flags = []
 
 
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index f43dcef9c6..3b6ffadc4b 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -67,7 +67,11 @@
 # v10.2.0: Pump Duty Step sensor and a duty ledger kept across restarts. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
-config_flow # R11-OUTSIDE-COP-SOURCE P1 (#4002, Markus8510): the thermal_model options page gains the performance map (a multiline TextSelector, default empty) and its includes-defrost switch (a BooleanSelector, default on); every moved leaf is "present on one side only", ADDED at this head. Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow).
+coord_all_features  # split_method text, R11-SEAM-combi-split
+coord_dhw  # split_method text, R11-SEAM-combi-split
+coord_grid_fee  # split_method text, R11-SEAM-combi-split
+coord_minimal  # split_method text, R11-SEAM-combi-split
+coord_two_zone  # split_method text, R11-SEAM-combi-split
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
 # -1.2171e-03, deterministic on one box), so which runner sees it move is the
diff --git a/tests/golden/coord_all_features.json b/tests/golden/coord_all_features.json
index bee27f14a9..91111ed8e0 100644
--- a/tests/golden/coord_all_features.json
+++ b/tests/golden/coord_all_features.json
@@ -1364,7 +1364,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -1375,7 +1375,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2450,7 +2450,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2461,7 +2461,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -3061,7 +3061,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured"
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured"
    },
    "native_value": 0.0
   },
@@ -3070,7 +3070,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured"
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured"
    },
    "native_value": 0.0
   },
diff --git a/tests/golden/coord_dhw.json b/tests/golden/coord_dhw.json
index 124e97402e..00990e8652 100644
--- a/tests/golden/coord_dhw.json
+++ b/tests/golden/coord_dhw.json
@@ -1350,7 +1350,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -1361,7 +1361,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2361,7 +2361,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2372,7 +2372,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2907,7 +2907,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured"
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured"
    },
    "native_value": 0.0
   },
@@ -2916,7 +2916,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured"
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured"
    },
    "native_value": 0.0
   },
diff --git a/tests/golden/coord_grid_fee.json b/tests/golden/coord_grid_fee.json
index d30627de78..fe543bcc49 100644
--- a/tests/golden/coord_grid_fee.json
+++ b/tests/golden/coord_grid_fee.json
@@ -1285,7 +1285,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -1296,7 +1296,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2200,7 +2200,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2211,7 +2211,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2698,7 +2698,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured"
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured"
    },
    "native_value": 0.0
   },
@@ -2707,7 +2707,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured"
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured"
    },
    "native_value": 0.0
   },
diff --git a/tests/golden/coord_minimal.json b/tests/golden/coord_minimal.json
index b42ab6d7ac..5378b30327 100644
--- a/tests/golden/coord_minimal.json
+++ b/tests/golden/coord_minimal.json
@@ -1285,7 +1285,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -1296,7 +1296,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2200,7 +2200,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2211,7 +2211,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2698,7 +2698,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured"
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured"
    },
    "native_value": 0.0
   },
@@ -2707,7 +2707,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured"
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured"
    },
    "native_value": 0.0
   },
diff --git a/tests/golden/coord_two_zone.json b/tests/golden/coord_two_zone.json
index b3607b58e1..76d4aa5ae5 100644
--- a/tests/golden/coord_two_zone.json
+++ b/tests/golden/coord_two_zone.json
@@ -1295,7 +1295,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -1306,7 +1306,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2246,7 +2246,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2257,7 +2257,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured",
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured",
     "this_month_cost": 0.0,
     "this_month_kwh": 0.0
    },
@@ -2791,7 +2791,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured"
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured"
    },
    "native_value": 0.0
   },
@@ -2800,7 +2800,7 @@
     "counting_since": "2026-01-15",
     "measured": false,
     "period": "lifetime accumulator; never reset. The state is the whole history, not today's or this month's figure; this_month_kwh / this_month_cost carry the current month.",
-    "split_method": "apportioned from the planned space/DHW power split; the total is measured when a power entity is configured"
+    "split_method": "apportioned by the time the mode entity shows in each duty, else from the planned space/DHW power split; on a combi store hot water is counted by use and space heat drawn from the store books as space; the total is measured when a power entity is configured"
    },
    "native_value": 0.0
   },
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CLAMP_DROP.6816de8b.json b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CLAMP_DROP.6816de8b.json
new file mode 100644
index 0000000000..39053657ce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CLAMP_DROP.6816de8b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:combi_dhw_fraction CLAMP_DROP 6816de8b",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    outflow_kwh_th = tap_kwh_th + sum(max(-float(kw), 0.0) for kw in space_net_kw) * dt_h",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`outflow_kwh_th = tap_kwh_th + sum((-float(kw)) for kw in space_net_kw) * dt_h`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CMP_BOUND.2c3b5dcc.json b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CMP_BOUND.2c3b5dcc.json
new file mode 100644
index 0000000000..b79afedbc9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.CMP_BOUND.2c3b5dcc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:combi_dhw_fraction CMP_BOUND 2c3b5dcc",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return tap_kwh_th / outflow_kwh_th if outflow_kwh_th > 0.0 else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return tap_kwh_th / outflow_kwh_th if outflow_kwh_th >= 0.0 else None`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.GUARD_OFF.06653c22.json b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.GUARD_OFF.06653c22.json
new file mode 100644
index 0000000000..b4e7cfbcd5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.GUARD_OFF.06653c22.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:combi_dhw_fraction GUARD_OFF 06653c22",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if space_net_kw is None or tap_kw_th is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.RETURN_DEL.2c3b5dcc.json b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.RETURN_DEL.2c3b5dcc.json
new file mode 100644
index 0000000000..f7ea6bb12d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/combi_dhw_fraction.RETURN_DEL.2c3b5dcc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:combi_dhw_fraction RETURN_DEL 2c3b5dcc",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return tap_kwh_th / outflow_kwh_th if outflow_kwh_th > 0.0 else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/heat_energy.py/recount_dhw.RETURN_DEL.3f01f3a8.json b/tests/mutation_ledger/killed_by/heat_energy.py/recount_dhw.RETURN_DEL.3f01f3a8.json
new file mode 100644
index 0000000000..bf1cd78f89
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/heat_energy.py/recount_dhw.RETURN_DEL.3f01f3a8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/heat_energy.py:recount_dhw RETURN_DEL 3f01f3a8",
+  "killed_by": "tests/features.py",
+  "old": "    return dhw if fraction is None else dhw * fraction",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.dd84d80c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.dd84d80c.json
deleted file mode 100644
index 5bdb8de8b4..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.dd84d80c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CMP_BOUND dd84d80c",
-  "killed_by": "tests/guard_pins.py",
-  "old": "            if steps > 0:",
-  "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`if steps >= 0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.dd84d80c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.dd84d80c.json
deleted file mode 100644
index 22d1168c80..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.GUARD_OFF.dd84d80c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports GUARD_OFF dd84d80c",
-  "killed_by": "tests/features.py",
-  "old": "            if steps > 0:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json
deleted file mode 100644
index 8737248f1e..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.119f45d8.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 119f45d8",
-  "killed_by": "tests/guard_pins.py",
-  "old": "        if result.predictive_info.get(\"dhw_target_temperature\") is not None:",
-  "reason": "Recorded by `mutation_table.py --anchor`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.9d6d3cea.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.9d6d3cea.json
new file mode 100644
index 0000000000..6b2cf82867
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.9d6d3cea.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 9d6d3cea",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if result.combi_dhw_fraction is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.e48cff2b.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.e48cff2b.json
new file mode 100644
index 0000000000..096cc50be1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.e48cff2b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF e48cff2b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if (dhw_target := result.predictive_info.get(\"dhw_target_temperature\")) is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_arm_state.GUARD_OFF.16dd27e4.json b/tests/mutation_ledger/killed_by/optimizer.py/_arm_state.GUARD_OFF.16dd27e4.json
new file mode 100644
index 0000000000..c51512ff72
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_arm_state.GUARD_OFF.16dd27e4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_arm_state GUARD_OFF 16dd27e4",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if state is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_arm_state.RETURN_DEL.573e7189.json b/tests/mutation_ledger/killed_by/optimizer.py/_arm_state.RETURN_DEL.573e7189.json
new file mode 100644
index 0000000000..17bd94e5c3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_arm_state.RETURN_DEL.573e7189.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_arm_state RETURN_DEL 573e7189",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return opt._space_avail, opt._dhw_requirement, opt._combi_dhw_fraction",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/run.sh b/tests/run.sh
index 04294e9f01..de1c5ba94b 100755
--- a/tests/run.sh
+++ b/tests/run.sh
@@ -604,9 +604,12 @@ lane_units() {
   # frozen, so a new surface-seam test lands here, the seam
   # dev/audit/harnesses/features_freeze.py names for it.
   run "$PYTHON" tests/features_surface.py
-# The model seam script (R11-OUTSIDE-COP-SOURCE, #4002): the span whose
-# production modules are mostly the model seam's, by features_freeze.py.
-run "$PYTHON" tests/features_model.py
+  # The inputs seam script (R11-SEAM-combi-split, the freeze's third): a
+  # test whose home the freeze's module table names `inputs` lands here.
+  run "$PYTHON" tests/features_inputs.py
+  # The model seam script (R11-OUTSIDE-COP-SOURCE, #4002): the span whose
+  # production modules are mostly the model seam's, by features_freeze.py.
+  run "$PYTHON" tests/features_model.py
   # The actuation seam script (R11-OWNER-FEATURES-SPLIT), the seam
   # dev/audit/harnesses/features_freeze.py names for a span over the arbiter
   # and the supply gate.
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index f86de4ff5a..2ac4640a3b 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 17011,
+ "class_excess_loc": 16995,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -16,9 +16,9 @@
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21676,
+ "module_excess_loc": 21671,
  "name_kept_members": 38,
- "recorded_at": "ea62d58ade0259c90b420747cc65525d81eb3564",
+ "recorded_at": "3a02542a1216f3bc8165fd8ad08515d420938d0a",
  "seam_cut_total": 414,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
