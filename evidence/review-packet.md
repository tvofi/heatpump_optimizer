# Review packet #4254
head: 102597b3c4f8e4fae1b955f5817c344de6866c61
base: 884ac91c80b41cb9b7d40d73830bf97e43f94684

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=150872340558 success
arch-score / arch-score id=150872184043 success
budget-raise-gate / budget-raise-gate id=150872184014 success
cancel-superseded id=150871734689 success
codeql id=150872185384 skipped
codeql / Analyze (actions) id=150872077070 success
codeql / Analyze (javascript-typescript) id=150872077032 success
codeql / Analyze (python) id=150872077093 success
gate id=150872734007 failure
governance id=150872185714 skipped
governance / env-matrix id=150872077085 success
governance / instrument-self-tests id=150872077050 success
governance / policy-docs id=150872077039 success
governance / record id=150872077973 skipped
governance / wave-script id=150872077119 success
hassfest id=150872185389 skipped
hassfest / hassfest id=150872076968 success
kernel-points id=150872185425 skipped
pr-contract id=150872735342 skipped
prelude id=150871734429 success
sweep-self id=150873156583 skipped
tests id=150872186144 skipped
tests / arch-instrument id=150872476104 success
tests / briefs id=150872077114 success
tests / browser id=150872476000 success
tests / claims-autofix id=150880519992 skipped
tests / closure-scope id=150872077037 success
tests / closures id=150872476087 in_progress
tests / coverage id=150872475963 in_progress
tests / fast (3.14, 1/4) id=150872476132 success
tests / fast (3.14, 2/4) id=150872476169 success
tests / fast (3.14, 3/4) id=150872476048 success
tests / fast (3.14, 4/4) id=150872476059 success
tests / mutation id=150872077059 failure
tests / mutation-pins (1) id=150872639280 in_progress
tests / mutation-pins (2) id=150872639234 success
tests / nightly-ha id=150872477804 skipped
tests / nightly-status id=150872077132 success
tests / replay id=150872476154 success
tests / typing id=150872475986 success
validate id=150872185953 skipped
validate / validate-hacs id=150872077015 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4254's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).
red-unanswered: concluded red check `gate` is not named in ## Red checks
required-red: required context `gate` concluded failure at 102597b3c4f8e4fae1b955f5817c344de6866c61 (merge_train.py classify --pr reads RED classify unreadable (rc 2): REFUSE head: could not read #4254's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).)

## Advisories
none

## carry_audit at the head
NOTE body item 2b560ef4: R11-NIGHTLY-COLD-RANK: R11-NIGHTLY-COLD-RANK resolved on origin/handoff/audit-r11-roster
NOTE body item d2fe85e0: dismissed:resolved by measurement in this body.
NOTE body item 85293057: dismissed:the pins are mutation-autofix's lane (ci-autofix.md).
CARRY-AUDIT: 3 finding item(s): 3 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section
             `dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         GATE_SCOPE=auto ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  ok         tests/optimality.py
             `tests/optimality.py` is in the tree at this head
  ok         tests/env_drift.py origin/main
             `tests/env_drift.py` is in the tree at this head
  ok         tests/backtest.py
             `tests/backtest.py` is in the tree at this head
  ok         tests/edge.py
             `tests/edge.py` is in the tree at this head
  ok         tests/validate.py
             `tests/validate.py` is in the tree at this head
  ok         node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head

FIGURES: 24 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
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


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/dhw_planner.py b/custom_components/heatpump_optimizer/dhw_planner.py
index 26b3e81ca7..ee10751e18 100644
--- a/custom_components/heatpump_optimizer/dhw_planner.py
+++ b/custom_components/heatpump_optimizer/dhw_planner.py
@@ -145,6 +145,28 @@ def _within_ceiling(requirement: Any, max_temp: Any) -> tuple[np.ndarray, np.nda
     return np.minimum(np.asarray(requirement, dtype=float), ceiling), ceiling
 
 
+def shortfall_price(prices: np.ndarray) -> float:
+    """One kelvin of hot water short for one step, in ``prices``' currency: the cost LP's slack price."""
+    return 1000.0 * (float(np.max(np.abs(prices))) + 1.0)
+
+
+def hot_water_gaps(requirement: Any, temps: Any) -> np.ndarray:
+    """How far the tank sits under each step's requirement, K: ``temps`` one longer leads with the
+    initial tank temperature, which is not a planned one and is dropped."""
+    req, planned = np.asarray(requirement, dtype=float), np.asarray(temps, dtype=float)
+    planned = planned[1:] if planned.size > req.size else planned
+    steps = min(planned.size, req.size)
+    return req[:steps] - planned[:steps]
+
+
+def hot_water_breach_cost(requirement: Any, temps: Any, prices: np.ndarray) -> float:
+    """A walk's hot-water shortfall at ``shortfall_price``: each step short by more than
+    ``SHORTFALL_K`` pays its gap, K, as the cost LP's slack does; zero where every step holds."""
+    gaps = hot_water_gaps(requirement, temps)
+    short = gaps[gaps > SHORTFALL_K]
+    return shortfall_price(prices) * float(np.sum(short)) if short.size else 0.0
+
+
 def _forced_off_with(
     forced_off: np.ndarray | None, off_steps: Any, n_steps: int
 ) -> np.ndarray:
@@ -1445,12 +1467,9 @@ class DhwPlanner:
         for _ in range(2):
             energy_max = np.maximum(cop * heat_per_cop_kw(params, p_dhw_max) * dt, 1e-9)
             # Shortfall slack keeps the program feasible when the requirement
-            # simply cannot be met (cold start, undersized pump); it is priced
-            # far above any real electricity cost so it is only ever used as a
-            # last resort.
-            shortfall_price = 1000.0 * (float(np.max(np.abs(prices))) + 1.0)
+            # simply cannot be met (cold start, undersized pump).
             objective = np.concatenate(
-                [prices / cop, np.full(n_steps, shortfall_price)]
+                [prices / cop, np.full(n_steps, shortfall_price(prices))]
                 + ([premium * dt] if premium is not None else [])
             )
 
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index cf04002db3..01de7fccd8 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -64,7 +64,7 @@ from .const import (
 )
 from .batchmath import row_sums
 from .dhw_charges import ChargeRuns
-from .dhw_planner import DhwPlanner
+from .dhw_planner import DhwPlanner, hot_water_breach_cost, hot_water_gaps
 from .drift import utc_step_starts
 from .entry_config import EntryConfig
 from .manual_plan import _pin_is_free
@@ -2159,9 +2159,9 @@ def _lowest_arm(opt: HeatPumpOptimizer, through: Callable[[str, list[Any] | None
 
 
 def _better_objective(left: Any, right: Any) -> Any:
-    """The plan with the lower finite ``objective_value``; ties keep ``left``."""
-    lo = float(left.objective_value)
-    ro = float(right.objective_value)
+    """The plan with the lower finite ``objective_value`` plus ``dhw_breach_cost``; ties keep ``left``."""
+    lo = float(left.objective_value) + left.dhw_breach_cost
+    ro = float(right.objective_value) + right.dhw_breach_cost
     if np.isfinite(ro) and (not np.isfinite(lo) or ro < lo - 1e-9):
         return right
     return left
@@ -2673,6 +2673,9 @@ class OptimizationResult:
     # each descent arm's alone on a solve ``_first_solve_branches`` admits (the
     # hold candidate keeps it); elsewhere, each stage call's lower descent.
     objective_value: float = float("nan")
+    # The walk's hot-water shortfall, money (``hot_water_breach_cost``): ranked beside
+    # ``objective_value`` by ``_better_objective``, never in it; zero off a hot-water solve.
+    dhw_breach_cost: float = 0.0
     # Two-zone trajectories
     upper_temp_trajectory: list[float] = field(default_factory=list)
     lower_temp_trajectory: list[float] = field(default_factory=list)
@@ -4088,7 +4091,6 @@ class HeatPumpOptimizer:
         diverge; what is specific to hot water arrives through the optional
         arguments.
         """
-        import time
 
         room_temps, slab_temps, upper_temps, lower_temps = trajectories
         total_power = (
@@ -4122,7 +4124,7 @@ class HeatPumpOptimizer:
             fuel_cost=fuel_cost,
             optimal_setpoints=self._power_to_setpoints(space_power, room_temps[:-1]),
             status=status,
-            solve_time_ms=(time.monotonic() - h.t_start) * 1000,
+            solve_time_ms=(_time_mod.monotonic() - h.t_start) * 1000,
             displace_schedule=self._power_to_displace_schedule(
                 space_power, h.outdoor_temps, h.forecast
             ),
@@ -4567,9 +4569,8 @@ class HeatPumpOptimizer:
         declining to run. Both default to False, which is byte-for-byte the
         previous behaviour.
         """
-        import time
 
-        t_start = time.monotonic()
+        t_start = _time_mod.monotonic()
         initial_state, start_time = inputs.state, inputs.start_time
         series, limits = inputs.forecast, inputs.limits
         prices, outdoor_temps = series.prices, series.outdoor_temps
@@ -4845,10 +4846,7 @@ class HeatPumpOptimizer:
                 fixed_objective = result.objective_value
                 valve_targets = schedule
                 candidate = _solve()
-                if (
-                    np.isfinite(candidate.objective_value)
-                    and candidate.objective_value < fixed_objective - 1e-9
-                ):
+                if _better_objective(result, candidate) is candidate:
                     result = candidate
                     _LOGGER.debug(
                         "Valve hold schedule adopted: objective %.3f -> %.3f",
@@ -5115,20 +5113,9 @@ class HeatPumpOptimizer:
             # plan never said so" is the same failure the space figure exists
             # to prevent. Worst shortfall against the tank's own per-step
             # requirement, in °C; zero when the tank coasted through anyway.
-            requirement = self._dhw_requirement
-            dhw_trajectory = result.dhw_temp_trajectory
-            shortfall = 0.0
-            if requirement is not None and dhw_trajectory:
-                req = np.asarray(requirement, dtype=float)
-                planned = np.asarray(dhw_trajectory, dtype=float)
-                # Same convention as the space trajectory: index 0 is the
-                # initial tank temperature, not a planned one.
-                planned = planned[1:] if planned.size > req.size else planned
-                steps = min(planned.size, req.size)
-                if steps > 0:
-                    shortfall = float(
-                        np.max(np.clip(req[:steps] - planned[:steps], 0.0, None))
-                    )
+            requirement, dhw_trajectory = self._dhw_requirement, result.dhw_temp_trajectory
+            gaps = hot_water_gaps(requirement, dhw_trajectory) if requirement is not None and dhw_trajectory else np.zeros(0)
+            shortfall = float(np.max(np.clip(gaps, 0.0, None))) if gaps.size else 0.0
             result.predictive_info["dhw_floor_breach_c"] = round(shortfall, 3)
 
         _publish_quiet_actions(result, quiet_actions, n_steps)
@@ -5669,7 +5656,6 @@ class HeatPumpOptimizer:
 
     def _optimize_space_only(self, h: _Horizon) -> OptimizationResult:
         """Optimize space heating only (no DHW)."""
-        import time
 
         # Unpacked rather than accessed through ``h`` throughout: the body is
         # dense numpy, and ``h.prices * h.dt`` forty times over reads far worse
@@ -5695,13 +5681,9 @@ class HeatPumpOptimizer:
             self._solve_objectives(h)
         )
 
-        # Initial guess: smart initialization considering forecasts
-        initial_power = p_max * _price_guess_weights(prices)
-
-        # Apply predictive adjustments to initial guess
-        for i in range(n_steps):
-            # Reduce power before solar periods
-            initial_power[i] *= anticipatory_weights[i]
+        # Initial guess: price-weighted, with the anticipatory weights reducing
+        # power before solar periods.
+        initial_power = p_max * _price_guess_weights(prices) * anticipatory_weights
 
         initial_power = np.clip(initial_power, p_min, p_max)
         # A heat pump can be off. min_electrical_power is the lowest it can
@@ -5811,7 +5793,7 @@ class HeatPumpOptimizer:
         fuel_cost = _planned_fuel_sek(h)
         savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())
 
-        t_elapsed = (time.monotonic() - t_start) * 1000
+        t_elapsed = (_time_mod.monotonic() - t_start) * 1000
         _LOGGER.info(
             "Optimization completed in %.0fms: cost=%.2f, baseline=%.2f, "
             "savings=%.1f%%, solar_reduction=%.2f, wind_factor=%.2f",
@@ -5913,7 +5895,6 @@ class HeatPumpOptimizer:
         The heat pump can allocate power to space OR DHW, with total
         constrained by max capacity.
         """
-        import time
         # See ``_optimize_space_only`` for why the context is unpacked.
         initial_state, prices, dt, n_steps = (
             h.initial_state, h.prices, h.dt, h.n_steps
@@ -5978,9 +5959,7 @@ class HeatPumpOptimizer:
         )
 
         # Initial guess: space heating inversely proportional to price.
-        init_base = p_max * 0.6 * _price_guess_weights(prices)
-        for i in range(n_steps):
-            init_base[i] *= anticipatory_weights[i]
+        init_base = p_max * 0.6 * _price_guess_weights(prices) * anticipatory_weights
         init_base = np.clip(init_base, p_min * 0.5, p_max * 0.8)
 
         def solve_space(
@@ -6005,7 +5984,7 @@ class HeatPumpOptimizer:
         # stage below. Timing only: yield the GIL for a moment so the event
         # loop schedules pending work before the heaviest part of the solve
         # begins (see _multi_start_minimize). No effect on any result.
-        time.sleep(0.002)
+        _time_mod.sleep(0.002)
 
         def arm_through(arm: str, first: list[Any] | None) -> SimpleNamespace:
             """One descent arm through every stage call, the hot-water re-plans and the published walk."""
@@ -6027,8 +6006,8 @@ class HeatPumpOptimizer:
                 weather=WeatherSeries.from_horizon(h), step_hours=step_hours, dt_hours=dt,
                 dhw_draw_rates=dhw_draw_rates, valve_targets=h.valve_targets, end_state=end,
             )
-            # The achieved objective, for candidate comparison across valve
-            # schedules and descent arms; in combi, at the published walk's flux.
+            # The achieved objective, ranking valve schedules and descent arms (combi: at the published
+            # walk's flux); the walk's priced hot-water shortfall ranks beside it (_better_objective).
             return SimpleNamespace(
                 space=space, dhw=dhw, status=status, heat=heat, walk=walk, end=end,
                 kept=_arm_state(self), objective_value=float(objective(
@@ -6036,7 +6015,7 @@ class HeatPumpOptimizer:
                     combi_dhw_net_series(self.model, walk[5], dhw, dhw_draw_rates, outdoor_temps, h.humidity)
                     if self.model.params.dhw_store.combi else None,
                     self._space_avail,
-                )))
+                )), dhw_breach_cost=hot_water_breach_cost(self._dhw_requirement, walk[4], prices) * self.config.price_weight)
 
         shipped = _lowest_arm(self, arm_through, h.branch_descents)
         optimal_space, optimal_dhw, status, heat_space = shipped.space, shipped.dhw, shipped.status, shipped.heat
@@ -6076,7 +6055,7 @@ class HeatPumpOptimizer:
         fuel_cost = _planned_fuel_sek(h)
         savings = baseline_cost - predicted_cost - deferred_cost - sum(fuel_cost.values())
 
-        t_elapsed = (time.monotonic() - t_start) * 1000
+        t_elapsed = (_time_mod.monotonic() - t_start) * 1000
 
         dhw_active_steps = int(np.sum(optimal_dhw > 0.1))
         _LOGGER.info(
@@ -6150,6 +6129,7 @@ class HeatPumpOptimizer:
             },
         )
         result.dhw_cop = heat_price.dhw_cops(planner, h.outdoor_temps, h.humidity, dhw_temps, self._combi_dhw_fraction)
+        result.dhw_breach_cost = shipped.dhw_breach_cost
         return result
 
     def _settlement_caps(
diff --git a/dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py b/dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py
new file mode 100644
index 0000000000..b6cf198891
--- /dev/null
+++ b/dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py
@@ -0,0 +1,128 @@
+#!/usr/bin/env python3
+"""R11-D0-COMBI-DHW-BREACH-PRICE: which descent arm ships, and how far under its hot-water requirement.
+
+WHY IT EXISTS. #4183's combi house at 0 degC (tests/features_plan.py's ``_SA_ROWS`` combi store row,
+clamped levels, no approach) solves twice on main: at the fixed valve target and at the smart-write valve
+hold schedule (``optimize``'s hold candidate). Both rank on ``objective_value``, and the hold candidate,
+18.874 K under its hot-water requirement, shipped over the fixed one, 14.988 K under, on electricity
+alone. This harness drives that house and its D12 siblings, every descent arm forced
+(``h.branch_descents``), and prints per row each solve's arms (``_lowest_arm`` calls) with their ranking
+score (``objective_value`` plus ``dhw_breach_cost`` where the arm carries it, as ``_better_objective``
+adds them) and their published walk's worst hot-water shortfall, then the plan the result publishes.
+
+    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py [--unpriced]
+    PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py section
+
+``section`` runs tests/features_plan.py's header (everything before its first ``R.section``) and then its
+R11-D0-COMBI-DHW-BREACH-PRICE section alone, exiting with that section's ``R.close``: the killing check of
+the fix's mutation proof, a minute where the whole script takes many.
+
+Run from a tree's root: the modules come from that tree, so the same file run from a ``git worktree``
+at another commit measures that commit. ``--unpriced`` makes ``optimizer.hot_water_breach_cost`` return
+0.0 (the null control; a tree without it is unchanged): rows where no arm's walk falls more than 0.05 K
+under its requirement print the same ``shipped`` digest priced and unpriced, and at the merge base.
+
+Per row: ``solve <i> arm <score> short_k <K>`` per arm each ``_lowest_arm`` call ran, then ``shipped
+<sha256[:16] of the space and hot-water schedules' tobytes()> solve <i> short_k <K> predicted_cost
+<cost>``: ``solve`` the call whose returned walk the result publishes.
+"""
+from __future__ import annotations
+
+import dataclasses
+import hashlib
+import sys
+from datetime import datetime, timezone
+
+import numpy as np
+
+import heatpump_optimizer.optimizer as om
+from profiles import solve_inputs
+
+_MOD = {"min_electrical_power": 0.53, "max_electrical_power": 3.0}
+_COMBI = {"dhw_combi_tank_enabled": True, "combi_dhw_effectiveness": 0.85, "combi_potable_volume_l": 40.0,
+          "mixing_valve_mode": "smart_write", "dhw_enabled": True, "dhw_tank_volume": 200.0}
+#: name, plant, outdoor degC: the D12 rows the arm ranking reaches (a hot-water solve), and the space-only null.
+ROWS = (
+    ("combi store, 504 l buffer", {**_COMBI, "buffer_tank_volume": 504.0}, 0.0),
+    ("combi store, 504 l buffer, mild", {**_COMBI, "buffer_tank_volume": 504.0}, 9.0),
+    ("combi enabled, no buffer", {**_COMBI, "buffer_tank_volume": 0.0}, 0.0),
+    ("separate store, no buffer", {"dhw_enabled": True, "dhw_tank_volume": 200.0}, 0.0),
+    ("separate store, 750 l buffer behind a valve",
+     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}, 0.0),
+    ("separate store, two zones, buffer behind a valve",
+     {"dhw_enabled": True, "dhw_tank_volume": 200.0, "two_zone_enabled": True, "buffer_tank_volume": 750.0,
+      "mixing_valve_mode": "manual"}, 0.0),
+    ("space only, no hot water", {"dhw_enabled": False}, 0.0),
+)
+
+
+def _short(requirement, temps) -> float:
+    req = np.asarray(requirement, dtype=float)
+    return float(np.max(req - np.asarray(temps, dtype=float)[1 : req.size + 1]))
+
+
+def solve(plant: dict, out_c: float) -> tuple[list[list[tuple[float, float]]], object, list[tuple[np.ndarray, float]]]:
+    opt = om.HeatPumpOptimizer(om.ThermalModel(om.ThermalParameters(**{**_MOD, **plant})),
+                               om.OptimizationConfig(clamp_planned_levels=True))
+    n, real_lo, real_owd, arms, shipped = opt.config.n_steps, om._lowest_arm, opt._optimize_with_dhw, [], []
+
+    def lowest(o, through, branch):
+        arms.append([])
+
+        def seen(arm, first):
+            got = through(arm, first)
+            arms[-1].append((float(got.objective_value) + getattr(got, "dhw_breach_cost", 0.0), _short(got.kept[1], got.walk[4])))
+            return got
+        got = real_lo(o, seen, branch)
+        shipped.append((np.asarray(got.walk[4], dtype=float), _short(got.kept[1], got.walk[4])))
+        return got
+
+    opt._optimize_with_dhw = lambda h, planner: real_owd(dataclasses.replace(h, branch_descents=True), planner)
+    state = om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out_c)
+    inputs = solve_inputs(initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
+                          outdoor_temps=np.full(n, out_c), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc))
+    om._lowest_arm = lowest
+    try:
+        res = opt.optimize(inputs=inputs)
+    finally:
+        om._lowest_arm = real_lo
+    return arms, res, shipped
+
+
+_SECTION = 'R.section("R11-D0-COMBI-DHW-BREACH-PRICE'
+
+
+def section() -> None:
+    path = "tests/features_plan.py"
+    src = open(path, encoding="utf-8").read()
+    head = src[: src.index("\nR.section(") + 1]
+    body = src[src.index(_SECTION): src.rindex("sys.exit(R.close(")]
+    # The two module aliases the section borrows from earlier sections of the script.
+    pre = "from unittest import mock as _sa_mk\nimport dataclasses as _sa_dc\n"
+    sys.path[:0] = ["tests", "custom_components"]
+    code = head + pre + body + 'sys.exit(R.close("BREACH PRICE SECTION CHECKS"))\n'
+    exec(compile(code, path, "exec"), {"__name__": "__main__", "__file__": path})
+
+
+def main(argv: list[str]) -> None:
+    if argv[:1] == ["section"]:
+        section()
+        return
+    if "--unpriced" in argv and hasattr(om, "hot_water_breach_cost"):
+        om.hot_water_breach_cost = lambda *a: 0.0
+    for name, plant, out_c in ROWS:
+        arms, res, walks = solve(plant, out_c)
+        print(f"{name} at {out_c:g} degC")
+        for i, call in enumerate(arms):
+            for score, gap in call:
+                print(f"  solve {i} arm {score:.4f} short_k {gap:.3f}")
+        dhw = np.asarray(res.dhw_power_schedule if res.dhw_power_schedule is not None else [], dtype=float)
+        blob = np.asarray(res.power_schedule, dtype=float).tobytes() + dhw.tobytes()
+        tank = np.asarray(res.dhw_temp_trajectory if res.dhw_temp_trajectory is not None else [], dtype=float)
+        hit = [i for i, (w, _) in enumerate(walks) if w.shape == tank.shape and np.array_equal(w, tank)]
+        which = f"solve {hit[-1]} short_k {walks[hit[-1]][1]:.3f}" if hit else "solve n/a short_k n/a"
+        print(f"  shipped {hashlib.sha256(blob).hexdigest()[:16]} {which} predicted_cost {float(res.predicted_cost):.4f}")
+
+
+if __name__ == "__main__":
+    main(sys.argv[1:])
diff --git a/dev/programme/delivery/4254.md b/dev/programme/delivery/4254.md
new file mode 100644
index 0000000000..4017fdc99c
--- /dev/null
+++ b/dev/programme/delivery/4254.md
@@ -0,0 +1 @@
+- [#4254](https://github.com/tvofi/heatpump_optimizer/pull/4254) — **open**, Price the hot water a hot-water solve leaves short of its requirement (R11-D0-COMBI-DHW-BREACH-PRICE)
diff --git a/tests/closures.json b/tests/closures.json
index fd740b682b..096963fa54 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -6506,6 +6506,7 @@
    "dev/audit/harnesses/r11_comments_ratchet_reconcile.py",
    "dev/audit/harnesses/r11_cop_map.py",
    "dev/audit/harnesses/r11_cycle_p2_mutants.py",
+   "dev/audit/harnesses/r11_d0_combi_dhw_breach_price.py",
    "dev/audit/harnesses/r11_d0_solver_basins.py",
    "dev/audit/harnesses/r11_d12_idle_floor.py",
    "dev/audit/harnesses/r11_dead_state_mutants.sh",
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 4200f52cd0..ca2ec588c3 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -3525,6 +3525,13 @@ import heatpump_optimizer.optimizer as _sco_om  # noqa: E402
 
 _SCO_PAIR, _SCO_OFF, _SCO_STEPS = (1.0, 0.0), (501.0, 0.0), np.arange(96)
 _sco_real_plans, _sco_real_better = _sco_om._relaxed_plans, _sco_om._better_objective
+
+
+def _sco_rank(got):
+    """The score an arm ranks on (``_better_objective``): the objective plus the priced hot-water shortfall."""
+    return float(got.objective_value) + getattr(got, "dhw_breach_cost", 0.0)
+
+
 _sco_real_owd = _sco_om.HeatPumpOptimizer._optimize_with_dhw
 _sco_real_caps = _sco_om.HeatPumpOptimizer._build_space_power_caps
 
@@ -3561,7 +3568,7 @@ def _sco_arm(arm, caps=None):
         return res, {"operand": relaxed[:1], "unpriced": relaxed[-1:]}.get(arm, relaxed)
 
     def better(left, right):
-        scored.append(float(right.objective_value))
+        scored.append(_sco_rank(right))
         return _sco_real_better(left, right)
 
     _sco_om._relaxed_plans, _sco_om._better_objective = plans, better
@@ -3578,7 +3585,7 @@ def _sco_same(a, b):
 
 
 _sco = {arm: _sco_arm(arm) for arm in ("both", "operand", "unpriced")}
-_sco_of = {arm: float(got[0][1].objective_value) for arm, got in _sco.items()}
+_sco_of = {arm: _sco_rank(got[0][1]) for arm, got in _sco.items()}
 _sco_win = min(("operand", "unpriced"), key=_sco_of.get)
 R.check(
     "a first solve with a stop priced publishes at most each descent arm run alone "
@@ -3617,7 +3624,7 @@ def _sco_lo_through(arm, first):
     _sco_lo_opt._space_avail, _sco_lo_opt._dhw_requirement = f"avail {arm}", f"requirement {arm}"
     _sco_lo_opt._combi_dhw_fraction = f"fraction {arm}"
     kept = getattr(_sco_om, "_arm_state", lambda o: (o._space_avail, o._dhw_requirement))(_sco_lo_opt)
-    return SimpleNamespace(objective_value={"both": 3.0, "operand": 1.0, "unpriced": 2.0}[arm], arm=arm, kept=kept)
+    return SimpleNamespace(objective_value={"both": 3.0, "operand": 1.0, "unpriced": 2.0}[arm], dhw_breach_cost=0.0, arm=arm, kept=kept)
 
 
 _sco_lo = getattr(_sco_om, "_lowest_arm", None)
@@ -3746,7 +3753,7 @@ try:
     _sco_capped = {arm: _sco_arm(arm, _sco_caps(False))[0][1] for arm in ("both", "operand", "unpriced")}
 finally:
     _sco_om.HeatPumpOptimizer._optimize_with_dhw = _sco_real_owd
-_sco_capped_of = {arm: float(got.objective_value) for arm, got in _sco_capped.items()}
+_sco_capped_of = {arm: _sco_rank(got) for arm, got in _sco_capped.items()}
 R.check(
     "a first solve under a space-power cap that does not throttle still branches over the "
     "descent arms and publishes at most each arm run alone (R11-SEAM-solver-coopt; Bankaifan, "
@@ -5918,4 +5925,205 @@ R.check(
     f"{_smb_bound_out}",
 )
 
+R.section("R11-D0-COMBI-DHW-BREACH-PRICE: the score candidates rank on prices the walk's hot-water shortfall")
+
+from datetime import timezone as _bp_tz  # noqa: E402
+from heatpump_optimizer import dhw_planner as _bp_dp  # noqa: E402
+import logging as _bp_logging  # noqa: E402
+
+# The price is the cost LP's slack: each step more than SHORTFALL_K under the requirement pays its gap, K,
+# at 1000 x (max |price| + 1); a step exactly SHORTFALL_K short pays nothing. Index 0 is the initial tank.
+_bp_p = np.array([0.1, -0.4, 0.3, 0.2, 0.1])
+_bp_req = np.array([50.0, 50.0, 50.0, 50.0, 0.05])
+R.check(
+    "the hot-water breach price is the cost LP's slack price on each step's gap beyond SHORTFALL_K",
+    _bp_dp.shortfall_price(_bp_p) == 1400.0
+    and _bp_dp.hot_water_breach_cost(_bp_req, np.array([99.0, 50.0, 49.96, 49.0, 47.5, 0.0]), _bp_p) == 4900.0
+    and _bp_dp.hot_water_breach_cost(_bp_req, np.array([0.0, 51.0, 50.0, 49.96, 50.0, 0.0]), _bp_p) == 0.0
+    # A trajectory as long as the requirement has no initial entry to drop; a longer one is read on the overlap.
+    and _bp_dp.hot_water_gaps([45.0, 40.0], [40.0, 45.0]).tolist() == [5.0, -5.0]
+    and _bp_dp.hot_water_gaps([45.0, 40.0], [50.0, 44.0, 40.0, 30.0]).tolist() == [1.0, 0.0],
+    f"{_bp_dp.shortfall_price(_bp_p)} "
+    f"{_bp_dp.hot_water_breach_cost(_bp_req, np.array([99.0, 50.0, 49.96, 49.0, 47.5, 0.0]), _bp_p)}",
+)
+
+# The cost LP prices its own slack through the same function. With free slack (the price patched to 0) it
+# buys no hot water for a tank 15 K under a requirement it can reach. At the LP's price it heats the tank.
+from plants import _dhw_ctx as _bp_ctx  # noqa: E402
+
+_bp_opt = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(dhw_enabled=True)), _dsp_om.OptimizationConfig())
+
+
+def _bp_lp():
+    plan = _bp_dp.DhwPlanner(_bp_opt.model, _bp_opt.config, _bp_opt._pv_surplus, _bp_opt._price_known)._plan_dhw_min_cost(
+        _bp_ctx(prices=np.full(12, 1.0), outdoor=np.full(12, -5.0), n=12, dt=1.0, params=_bp_opt.model.params,
+                c_dhw=0.2, p_dhw_max=3.0), 45.0, np.full(12, 60.0), np.zeros(12), np.full(12, 60.0))
+    return None if plan is None else float(np.sum(plan))
+
+
+_bp_lp1 = _bp_lp()
+with _sa_mk.patch.object(_bp_dp, "shortfall_price", lambda prices: 0.0):
+    _bp_lp0 = _bp_lp()
+R.check(
+    "the cost LP's slack is priced by shortfall_price: free slack buys no hot water, the LP's price heats the tank",
+    _bp_lp1 is not None and _bp_lp1 > 0.0 and _bp_lp0 == 0.0,
+    f"priced {_bp_lp1} free {_bp_lp0}",
+)
+
+
+
+def _bp_report(requirement, trajectory):
+    """``dhw_floor_breach_c`` as ``_publish_breach_reports`` writes it for a blocked hot-water channel."""
+    o = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters()),
+                                  _dsp_om.OptimizationConfig(horizon_hours=6, time_step_minutes=60))
+    o._dhw_requirement = np.array(requirement, dtype=float)
+    res = SimpleNamespace(predictive_info={}, sensor_trajectory=lambda _two: [21.0, 21.0, 21.0],
+                          dhw_temp_trajectory=trajectory)
+    o._publish_breach_reports(res, None, True, True, 2, np.array([19.0, 19.0]), None, None)
+    return res.predictive_info.get("dhw_floor_breach_c")
+
+
+# The breach report reads the same gaps: its worst step under the requirement, and 0.0 where every step holds.
+R.check(
+    "dhw_floor_breach_c is the worst of hot_water_gaps, clipped at zero: 0.4 K under at worst, 0.0 when held",
+    _bp_report([45.0, 40.0], [50.0, 44.6, 40.0]) == 0.4 and _bp_report([45.0, 40.0], [50.0, 46.0, 41.0]) == 0.0,
+    f"{_bp_report([45.0, 40.0], [50.0, 44.6, 40.0])} {_bp_report([45.0, 40.0], [50.0, 46.0, 41.0])}",
+)
+
+def _bp_solve(plant, priced=True):
+    """``plant`` at 0 C, every descent arm forced: per ``_lowest_arm`` call the shipped arm's tank walk and
+    its worst hot-water shortfall, K, and the published tank trajectory; ``priced=False`` zeroes the price."""
+    opt = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(
+        min_electrical_power=0.53, max_electrical_power=3.0, dhw_enabled=True, dhw_tank_volume=200.0, **plant)),
+        _dsp_om.OptimizationConfig(clamp_planned_levels=True))
+    n, real_lo, real_owd, calls = opt.config.n_steps, _dsp_om._lowest_arm, opt._optimize_with_dhw, []
+
+    def lowest(o, through, branch):
+        got = real_lo(o, through, branch)
+        req = np.asarray(got.kept[1], dtype=float)
+        calls.append((np.asarray(got.walk[4], dtype=float), float(np.max(req - got.walk[4][1:req.size + 1]))))
+        return got
+    opt._optimize_with_dhw = lambda h, planner: real_owd(_sa_dc.replace(h, branch_descents=True), planner)
+    state = _dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0)
+    inputs = solve_inputs(initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
+                          outdoor_temps=np.full(n, 0.0), start_time=datetime(2026, 1, 10, tzinfo=_bp_tz.utc))
+    with _sa_mk.patch.object(_dsp_om, "_lowest_arm", lowest), \
+            _sa_mk.patch.object(_dsp_om, "hot_water_breach_cost", _dsp_om.hot_water_breach_cost if priced
+                                else (lambda *a: 0.0)):
+        res = opt.optimize(inputs=inputs)
+    tank = np.asarray(res.dhw_temp_trajectory, dtype=float)
+    return calls, [short for walk, short in calls if np.array_equal(walk, tank)], res
+
+
+# #4183's combi house: the fixed valve target's solve falls 14.988 K under its requirement, the smart-write
+# hold candidate's 18.874 K, and on electricity alone the hold candidate ranked lower and shipped. Priced,
+# the published plan is the one least under it. The fixture must separate the two (a precondition it
+# asserts); null: the price zeroed ships the hold candidate again.
+_bp_combi = {"dhw_combi_tank_enabled": True, "combi_dhw_effectiveness": 0.85, "combi_potable_volume_l": 40.0,
+             "buffer_tank_volume": 504.0, "mixing_valve_mode": "smart_write"}
+_bp_c1, _bp_s1, _bp_cr1 = _bp_solve(_bp_combi)
+_bp_c0, _bp_s0, _ = _bp_solve(_bp_combi, priced=False)
+_bp_least = min((short for _, short in _bp_c1), default=None)
+R.check(
+    "combi store at 0 C: the published plan is the candidate least under its hot-water requirement "
+    "(null: unpriced, the hold candidate further under it ships)",
+    len(_bp_c1) >= 2 and max(s for _, s in _bp_c1) - _bp_least > 0.05
+    and len(_bp_s1) == 1 and _bp_s1[0] <= _bp_least + 0.05
+    and len(_bp_s0) == 1 and _bp_s0[0] > _bp_least + 0.05,
+    f"calls {[round(s, 3) for _, s in _bp_c1]} published {_bp_s1} unpriced {_bp_s0}",
+)
+
+# The D12 rows where no candidate's walk falls more than SHORTFALL_K under its requirement. There the
+# price adds 0.0, and the plan is byte-identical priced and unpriced. The rows: a separate store with and
+# without a buffer behind a valve, and a combi flag with no store to carry it. Each row asserts its own
+# precondition, that every candidate holds.
+_bp_held = []
+for _bp_name, _bp_plant in (
+    ("separate store, no buffer", {}),
+    ("separate store, 750 l buffer behind a valve", {"buffer_tank_volume": 750.0, "mixing_valve_mode": "manual"}),
+    ("combi enabled, no buffer", {**_bp_combi, "buffer_tank_volume": 0.0}),
+):
+    _bp_rc1, _, _bp_r1 = _bp_solve(_bp_plant)
+    _bp_rc0, _, _bp_r0 = _bp_solve(_bp_plant, priced=False)
+    _bp_held.append(_bp_r1.dhw_breach_cost)
+    R.check(
+        f"no candidate under its hot-water requirement, the plan is byte-identical priced and unpriced ({_bp_name})",
+        bool(_bp_rc1) and all(s <= 0.05 for _, s in _bp_rc1)
+        and np.asarray(_bp_r1.power_schedule).tobytes() == np.asarray(_bp_r0.power_schedule).tobytes()
+        and np.asarray(_bp_r1.dhw_power_schedule).tobytes() == np.asarray(_bp_r0.dhw_power_schedule).tobytes()
+        and _bp_r1.objective_value == _bp_r0.objective_value,
+        f"shorts {[round(s, 3) for _, s in _bp_rc1]}",
+    )
+
+# The solve's clock is the module's one time import, ``_time_mod``. A fake clock reads 0 s at the start
+# and 1 s after: both paths publish and log 1000.0 ms. A hot-water solve's first yield is the 0.002 s at
+# the seam between its LP and gradient stages; a space-only solve has no such yield. The 0.002 s is a
+# design choice, timing only.
+class _BpClock:
+    def __init__(self):
+        self.reads, self.slept = 0, []
+
+    def monotonic(self):
+        self.reads += 1
+        return 0.0 if self.reads == 1 else 1.0
+
+    def sleep(self, seconds):
+        self.slept.append(seconds)
+
+
+class _BpLog(_bp_logging.Handler):
+    def __init__(self):
+        super().__init__()
+        self.ms = []
+
+    def emit(self, record):
+        if "completed in" in record.msg:
+            self.ms.append(record.args[0])
+
+
+_bp_clocked = []
+for _bp_hot in (False, True):
+    _bp_o = _dsp_om.HeatPumpOptimizer(_dsp_om.ThermalModel(_dsp_om.ThermalParameters(dhw_enabled=_bp_hot)),
+                                      _dsp_om.OptimizationConfig())
+    _bp_n, _bp_c, _bp_h = _bp_o.config.n_steps, _BpClock(), _BpLog()
+    _dsp_om._LOGGER.addHandler(_bp_h)
+    _bp_level, _ = _dsp_om._LOGGER.level, _dsp_om._LOGGER.setLevel(_bp_logging.INFO)
+    try:
+        with _sa_mk.patch.object(_dsp_om, "_time_mod", _bp_c):
+            _bp_r = _bp_o.optimize(inputs=solve_inputs(
+                initial_state=_dsp_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0),
+                prices=0.2 + 0.1 * np.sin(np.arange(_bp_n) * 4 * np.pi / _bp_n), outdoor_temps=np.full(_bp_n, 0.0),
+                start_time=datetime(2026, 1, 10, tzinfo=_bp_tz.utc)))
+    finally:
+        _dsp_om._LOGGER.removeHandler(_bp_h)
+        _dsp_om._LOGGER.setLevel(_bp_level)
+    _bp_clocked.append((_bp_r.solve_time_ms, _bp_h.ms, _bp_c.slept[:1]))
+    _bp_held += [] if _bp_hot else [_bp_r.dhw_breach_cost]
+R.check(
+    "the solve times itself on the module's clock: 1000.0 ms published and logged on both paths; a hot-water "
+    "solve yields 0.002 s first, at its LP-to-gradient seam, and a space-only solve does not",
+    _bp_clocked == [(1000.0, [1000.0], [0]), (1000.0, [1000.0], [0.002])],
+    f"{_bp_clocked}",
+)
+
+# Each side's breach cost counts in the ranking: an incumbent that breaches yields to a dearer plan that
+# holds, and a cheaper challenger that breaches does not displace one that holds.
+_bp_plan = lambda objective, breach: SimpleNamespace(objective_value=objective, dhw_breach_cost=breach)  # noqa: E731
+_bp_short, _bp_holds, _bp_cheap = _bp_plan(1.0, 5.0), _bp_plan(2.0, 0.0), _bp_plan(0.5, 5.0)
+R.check(
+    "_better_objective ranks objective plus breach cost on both sides: a breaching incumbent yields to a "
+    "dearer plan that holds, and a cheaper breaching challenger keeps the incumbent that holds",
+    _dsp_om._better_objective(_bp_short, _bp_holds) is _bp_holds
+    and _dsp_om._better_objective(_bp_holds, _bp_cheap) is _bp_holds,
+)
+
+# The result publishes the shipped walk's priced shortfall beside its objective: the combi plan's, which
+# falls 14.988 K under, and 0.0 on each row whose walk holds and on a space-only solve.
+R.check(
+    "the result carries its walk's priced hot-water shortfall: positive on the breaching combi plan, 0.0 where "
+    "every step holds and off a hot-water solve",
+    _bp_cr1.dhw_breach_cost > 0.0 and _bp_held == [0.0, 0.0, 0.0, 0.0],
+    f"combi {_bp_cr1.dhw_breach_cost} held {_bp_held}",
+)
+
 sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index f7aeb4f072..1101d7b6d8 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -3841,7 +3841,7 @@ def _pin_a4f4c88e():
 def _pin_0a40fc8d():
     """_better_objective: the right plan wins when it is finite and lower, or the left is not finite (0a40fc8d)."""
     from heatpump_optimizer.optimizer import _better_objective
-    lo, hi, bad = (SimpleNamespace(objective_value=v) for v in (1.0, 2.0, float("inf")))
+    lo, hi, bad = (SimpleNamespace(objective_value=v, dhw_breach_cost=0.0) for v in (1.0, 2.0, float("inf")))
     return (_better_objective(hi, lo) is lo and _better_objective(bad, hi) is hi
             and _better_objective(lo, hi) is lo and _better_objective(lo, bad) is lo)
 
@@ -7093,8 +7093,8 @@ def _mpo_5b2af4e0():
 def _mpo_26cd5e23():
     """_better_objective: a right plan exactly 1e-9 lower than the left does not displace it (26cd5e23)."""
     from heatpump_optimizer.optimizer import _better_objective
-    left, right = SimpleNamespace(objective_value=1.0), SimpleNamespace(objective_value=1.0 - 1e-9)
-    clear = SimpleNamespace(objective_value=0.5)
+    left, right = (SimpleNamespace(objective_value=v, dhw_breach_cost=0.0) for v in (1.0, 1.0 - 1e-9))
+    clear = SimpleNamespace(objective_value=0.5, dhw_breach_cost=0.0)
     return _better_objective(left, right) is left and _better_objective(left, clear) is clear
 
 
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
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 3ccd2f2c06..0f78a0d0f7 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16836,
+ "class_excess_loc": 16810,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -16,9 +16,9 @@
  "max_method_loc": 361,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21569,
+ "module_excess_loc": 21568,
  "name_kept_members": 38,
- "recorded_at": "edae518476f1ae787407ca818df01437cad956bb",
+ "recorded_at": "ec99a2d6cf23aa24a81d8753db11a57144be346f",
  "seam_cut_total": 415,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
