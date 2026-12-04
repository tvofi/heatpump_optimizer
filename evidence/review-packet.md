# Review packet #4087
head: b5e14439dc5c94554a4669368ea11f182a53967a
base: db1bf0b2f51f3321200f430551e20f8193f6d1df

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=144962824560 success
arch-score / arch-score id=144998242859 success
budget-raise-gate / budget-raise-gate id=144998244067 success
cancel-superseded id=144998242462 success
codeql id=144998242587 skipped
codeql / Analyze (actions) id=144998215655 success
codeql / Analyze (javascript-typescript) id=144998215879 success
codeql / Analyze (python) id=144998216601 success
gate id=144998242188 success
governance id=144998242984 skipped
governance / env-matrix id=144998216044 success
governance / instrument-self-tests id=144998215564 success
governance / policy-docs id=144998215864 success
governance / record id=144998215801 skipped
governance / wave-script id=144998215780 success
hassfest id=144998242396 skipped
hassfest / hassfest id=144998215937 success
kernel-points id=144998242699 skipped
pr-contract / pr-contract id=144998244122 success
prelude id=144998241326 success
sweep-self id=144998968179 skipped
tests id=144998242960 skipped
tests / arch-instrument id=144998218819 success
tests / briefs id=144998215830 success
tests / browser id=144998218059 success
tests / ci-ratchet id=144998220716 skipped
tests / claims-autofix id=144998220381 skipped
tests / closure-scope id=144998215711 success
tests / closures id=144998218601 success
tests / closures-autofix id=144998219680 skipped
tests / coverage id=144998217950 success
tests / coverage-ratchet id=144998220035 success
tests / fast (3.14, 1/4) id=144998217899 success
tests / fast (3.14, 2/4) id=144998217736 success
tests / fast (3.14, 3/4) id=144998219317 success
tests / fast (3.14, 4/4) id=144998219874 success
tests / graders-head-copy id=144998219057 success
tests / lane-proofs id=144998220636 success
tests / mutation id=144998215686 success
tests / mutation-autofix id=144998219558 skipped
tests / mutation-pins id=144998217877 skipped
tests / nightly-ha id=144998219059 skipped
tests / nightly-status id=144998216036 failure
tests / replay id=144998218314 success
tests / typing id=144998219029 success
validate id=144998242778 skipped
validate / validate-hacs id=144998215625 success

## Refusals
none

## Advisories
none

## carry_audit at the head
NOTE body item 7fe73eef: R11-OUTSIDE-DUTY-LEDGER-KEPT: R11-OUTSIDE-DUTY-LEDGER-KEPT resolved on origin/handoff/audit-r11-roster
NOTE body item 48ddd6f6: R11-OUTSIDE-DUTY-LEDGER-KEPT: R11-OUTSIDE-DUTY-LEDGER-KEPT resolved on origin/handoff/audit-r11-roster
NOTE body item 2b1802d5: R11-OUTSIDE-START-APPROACH
NOTE body item 24f147e1: dismissed:the design rules it out of shape (b), and no stage needs a change
CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/dhw_entry_from_stop.py --base $BASE
             `dev/audit/harnesses/dhw_entry_from_stop.py` is in the tree at this head
  ok         tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  unverified git grep -n "entry_rule(\|solve_before\|solve_stopped\|duty_leg_before\|duty_leg_stopped\|_mode_runs(\|_kept_minutes(\|rec\.leg\b\|_leg_rule(\|LegRule(" -- custom_components
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff d81251b243
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff d81251b243 --workdir $D
             `tests/closure.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         tests/env_drift.py
             `tests/env_drift.py` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py
             `tools/pr/ci_predict.py` is in the tree at this head
  unverified git merge-tree --write-tree <head> HEAD
             `git merge-tree` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals

FIGURES: 10 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.856ab9f7.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.856ab9f7.json
new file mode 100644
index 0000000000..932ba84357
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.856ab9f7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CLAMP_DROP 856ab9f7",
+  "killed_by": "tests/features_plan.py",
+  "old": "    cut = np.maximum(s_idx, np.maximum.accumulate(np.where(entry, idx, 0), axis=-1))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`cut = (s_idx)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.362cc6b6.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.362cc6b6.json
deleted file mode 100644
index 7cbbfbb8a0..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.362cc6b6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs RETURN_DEL 362cc6b6",
-  "killed_by": "tests/features_plan.py",
-  "old": "    return run, left, right",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.a9283535.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.a9283535.json
new file mode 100644
index 0000000000..9fcc4874e5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.a9283535.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs RETURN_DEL a9283535",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return run, cut_run, left, right",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_fields.BOOLOP.f086c4e6.json b/tests/mutation_ledger/killed_by/duty_switch.py/_fields.BOOLOP.f086c4e6.json
new file mode 100644
index 0000000000..1e2f3d1973
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_fields.BOOLOP.f086c4e6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_fields BOOLOP f086c4e6",
+  "killed_by": "tests/features_plan.py",
+  "old": "    stopped = rec is not None and running_signal.running_now(rec.signal) is False",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`stopped = rec is not None or running_signal.running_now(rec.signal) is False`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.99a5538e.json b/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.99a5538e.json
new file mode 100644
index 0000000000..c994f92111
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.99a5538e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:leg_rule RETURN_DEL 99a5538e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return duty_legs.entry_rule(split, cfg, rec.solve_before, rec.solve_stopped)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.b1af03d9.json b/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.b1af03d9.json
deleted file mode 100644
index 710e072654..0000000000
--- a/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.b1af03d9.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:leg_rule RETURN_DEL b1af03d9",
-  "killed_by": "tests/features_plan.py",
-  "old": "    return duty_legs.entry_rule(split, cfg, rec.solve_before)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
-}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/duty_legs.py b/custom_components/heatpump_optimizer/duty_legs.py
index 896b499d32..1883e7b6dd 100644
--- a/custom_components/heatpump_optimizer/duty_legs.py
+++ b/custom_components/heatpump_optimizer/duty_legs.py
@@ -51,7 +51,8 @@ class LegRule(NamedTuple):
     ``heat_min`` and ``dhw_min`` are the shortest heating leg between two
     hot-water legs and the shortest hot-water leg, in minutes, 0 off;
     ``before`` is the leg code the pump is in as the plan starts, step 0's
-    left neighbour.
+    left neighbour. ``stopped`` says the compressor is stopped then, so step
+    0's leg is entered from a stop (:func:`_mode_runs`).
     """
 
     first: str
@@ -59,6 +60,7 @@ class LegRule(NamedTuple):
     heat_min: float = 0.0
     dhw_min: float = 0.0
     before: int = IDLE
+    stopped: bool = False
 
 
 #: The legs of one step, in order, each with its minutes.
@@ -98,8 +100,8 @@ def leg_rule(
     return LegRule(first, off_seconds[into] / 60.0 if stops[into] else None)
 
 
-def entry_rule(split: LegRule, cfg: Any, before: int) -> LegRule:
-    """``split`` with the entry's minimum legs and ``before``, the leg the pump is in as the plan starts.
+def entry_rule(split: LegRule, cfg: Any, before: int, stopped: bool) -> LegRule:
+    """``split`` with the entry's minimum legs, ``before``, the leg the pump is in as the plan starts, and ``stopped``.
 
     The one reading of ``cfg.mode_leg_heat_min_minutes`` and
     ``cfg.mode_leg_dhw_min_minutes`` the arbiter (``duty_switch.leg_rule``)
@@ -107,7 +109,8 @@ def entry_rule(split: LegRule, cfg: Any, before: int) -> LegRule:
     prices are the legs the arbiter serves.
     """
     return split._replace(heat_min=leg_minimum(cfg.mode_leg_heat_min_minutes),
-                          dhw_min=leg_minimum(cfg.mode_leg_dhw_min_minutes), before=before)
+                          dhw_min=leg_minimum(cfg.mode_leg_dhw_min_minutes), before=before,
+                          stopped=bool(stopped))
 
 
 def _runs(kw: np.ndarray, floor: float | None) -> np.ndarray:
@@ -143,15 +146,24 @@ def _split(
 
 
 def _mode_runs(
-    first: np.ndarray, last: np.ndarray, two: np.ndarray, first_min: np.ndarray, before: int, step_minutes: float,
-) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
-    """Per leg slot (two per step): its run's minutes, the code left of the run, the code right of it.
+    first: np.ndarray, last: np.ndarray, two: np.ndarray, first_min: np.ndarray, before: int, stopped: bool,
+    step_minutes: float,
+) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
+    """Per leg slot (two per step): its run's minutes, that run cut at its entry, the codes left and right of the run.
 
     A run is mode time: an idle step writes no mode, so it continues the leg
     before it (``before`` ahead of step 0), and so does a single step's empty
     second slot. A first run continuing ``before`` is joined to the leg the
     pump is in, of unknown length (``inf``); nothing is known right of the
     plan's last run (``IDLE``).
+
+    The cut run counts heat a leg delivers, which starts over from a stopped
+    compressor (#3805, Bankaifan: a 10-min hot-water release from a stop left
+    the tank flat). An entry is a step's first leg after an idle step, or
+    step 0's when the plan starts ``stopped``. The cut run starts at the last
+    entry at or before the slot and is joined to ``before`` only from a
+    running start. It ends where the run does, so an idle step right of it
+    still continues it.
     """
     codes = np.stack([first, np.where(two, last, IDLE)], axis=-1).reshape(*first.shape[:-1], -1)
     minutes = np.stack([first_min, step_minutes - first_min], axis=-1).reshape(codes.shape)
@@ -165,9 +177,15 @@ def _mode_runs(
     cum = np.concatenate([np.zeros(codes.shape[:-1] + (1,)), np.cumsum(minutes, axis=-1)], axis=-1)
     run = np.take_along_axis(cum, e_idx + 1, axis=-1) - np.take_along_axis(cum, s_idx, axis=-1)
     run = np.where((s_idx == 0) & (codes == before), math.inf, run)
+    # Slot 0 cuts nothing (``cut`` is 0 there either way): step 0's stop is the join test below.
+    entry = np.zeros(codes.shape, dtype=bool)
+    entry[..., ::2] = (first != IDLE) & np.roll(first == IDLE, 1, axis=-1)
+    cut = np.maximum(s_idx, np.maximum.accumulate(np.where(entry, idx, 0), axis=-1))
+    cut_run = np.take_along_axis(cum, e_idx + 1, axis=-1) - np.take_along_axis(cum, cut, axis=-1)
+    cut_run = np.where((cut == 0) & (codes == before) & (not stopped), math.inf, cut_run)
     left = np.where(s_idx > 0, np.take_along_axis(codes, np.maximum(s_idx - 1, 0), axis=-1), before)
     right = np.where(e_idx < idx[-1], np.take_along_axis(codes, np.minimum(e_idx + 1, idx[-1]), axis=-1), IDLE)
-    return run, left, right
+    return run, cut_run, left, right
 
 
 def _with_minimums(
@@ -175,8 +193,9 @@ def _with_minimums(
 ) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
     """The legs after the minimum-leg rule, to a fixed point.
 
-    R1: a hot-water run shorter than ``dhw_min`` in a split step is lengthened
-    to it, the heating leg shrinking; a heating leg left under
+    R1: a hot-water run, cut at its entry from a stop, shorter than
+    ``dhw_min`` in a split step is lengthened to it, the heating leg
+    shrinking; a heating leg left under
     :data:`SPLIT_MIN_MINUTES` serves the step whole hot water. R2: a heating
     run with hot water on both sides and shorter than ``heat_min`` serves its
     step whole hot water. Both only turn legs into hot water or lengthen it,
@@ -190,8 +209,8 @@ def _with_minimums(
     d_slot = np.arange(first.shape[-1]) * 2 + (0 if lead_dhw else 1)
     s_slot = d_slot + (1 if lead_dhw else -1)
     for _ in range(2 * first.shape[-1] + 1):
-        run, left, right = _mode_runs(first, last, two, first_min, rule.before, step_minutes)
-        dhw_run, space_run = run[..., d_slot], run[..., s_slot]
+        run, cut_run, left, right = _mode_runs(first, last, two, first_min, rule.before, rule.stopped, step_minutes)
+        dhw_run, space_run = cut_run[..., d_slot], run[..., s_slot]
         dhw_leg = first_min if lead_dhw else step_minutes - first_min
         short = two & (dhw_run < dhw_min)
         longer = dhw_leg + (dhw_min - dhw_run)
diff --git a/custom_components/heatpump_optimizer/duty_switch.py b/custom_components/heatpump_optimizer/duty_switch.py
index fe1d3bc5e4..ee7c1ee406 100644
--- a/custom_components/heatpump_optimizer/duty_switch.py
+++ b/custom_components/heatpump_optimizer/duty_switch.py
@@ -479,6 +479,8 @@ class _Record:
     #: The leg code the last solve started in (:func:`planner_fields`): its
     #: plan's step 0 has that on its left, for the arbiter as for the planner.
     solve_before: int = duty_legs.IDLE
+    #: Whether the compressor read settled stopped as that solve started: its step 0 is entered from a stop.
+    solve_stopped: bool = False
 
     def feed(self, edge: tuple[datetime, bool | None] | None) -> None:
         """Hand a confirmed edge, if any, to the learner."""
@@ -566,7 +568,7 @@ def leg_rule(rec: _Record, cfg: Any) -> duty_legs.LegRule:
     learner existed), with the entry's minimum legs and the last solve's left
     neighbour, so arbiter and planner read one rule."""
     split = rec.learner.split() if rec.loaded else duty_legs.DEFAULT_RULE
-    return duty_legs.entry_rule(split, cfg, rec.solve_before)
+    return duty_legs.entry_rule(split, cfg, rec.solve_before, rec.solve_stopped)
 
 
 def _plan_legs(result: Any, rule: duty_legs.LegRule, step_min: float) -> tuple[duty_legs.Legs, ...]:
@@ -690,11 +692,15 @@ def _fields(rec: _Record | None, cfg: Any) -> dict[str, Any]:
     """The pump's pairs, unlatched mask and minimum legs; a pump never arbitrated reads zero pairs and starts idle.
 
     The leg the pump is in is kept as the solve's left neighbour
-    (``solve_before``), which the arbiter's :func:`leg_rule` reads back.
+    (``solve_before``), and whether the compressor reads settled stopped
+    (``solve_stopped``; an unknown or pending class is not), which the
+    arbiter's :func:`leg_rule` reads back.
     """
     fields: dict[str, Any] = (rec.learner if rec is not None else DutySwitchLearner()).config_fields()
     before = duty_legs.IDLE if rec is None or rec.leg is None else _LEG_CODE.get(rec.leg[0], duty_legs.IDLE)
+    stopped = rec is not None and running_signal.running_now(rec.signal) is False
     if rec is not None:
-        rec.solve_before = before
+        rec.solve_before, rec.solve_stopped = before, stopped
     return {**fields, "mode_leg_heat_min_minutes": cfg.mode_leg_heat_min_minutes,
-            "mode_leg_dhw_min_minutes": cfg.mode_leg_dhw_min_minutes, "duty_leg_before": before}
+            "mode_leg_dhw_min_minutes": cfg.mode_leg_dhw_min_minutes, "duty_leg_before": before,
+            "duty_leg_stopped": stopped}
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index f8b11338e1..35bd234c0f 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -276,7 +276,7 @@ def _leg_rule(opt: HeatPumpOptimizer) -> duty_legs.LegRule:
     """The leg rule the arbiter serves a both step by: the latched pairs and the minimum legs this solve prices."""
     return duty_legs.entry_rule(duty_legs.leg_rule(
         _priced_stops(opt) or (0.0, 0.0), duty_legs.priced_pair(opt.config.duty_switch_off_seconds),
-        opt.config.duty_switch_unlatched), opt.config, opt.config.duty_leg_before)
+        opt.config.duty_switch_unlatched), opt.config, opt.config.duty_leg_before, opt.config.duty_leg_stopped)
 
 
 def _stop_availability(
@@ -2794,8 +2794,7 @@ class OptimizationConfig:
     # --- Compressor cycling (item 10) ---------------------------------
     # Every compressor start has real costs: oil dilution and wear, the loss
     # while the system re-establishes steady state, and on some units a
-    # defrost penalty. Nothing in either optimizer path used to stop a plan
-    # from chattering between steps.
+    # defrost penalty.
     #
     # Priced as the plan's start count (``runs.start_count``) on candidates
     # committed to runs after a relaxed solve (``_commit_runs``), rather than
@@ -2816,11 +2815,12 @@ class OptimizationConfig:
     duty_switch_stop_probability: tuple[float, float] = (0.0, 0.0)
     duty_switch_off_seconds: tuple[float, float] = (0.0, 0.0)
     duty_switch_unlatched: tuple[bool, bool] = (False, False)
-    #: The minimum mode legs (``duty_legs.LegRule``), minutes, 0 off, and the
-    #: leg code the pump is in as the solve starts.
+    #: The minimum mode legs (``duty_legs.LegRule``), minutes, 0 off, the
+    #: leg code the pump is in as the solve starts, and whether it is stopped.
     mode_leg_heat_min_minutes: float = 0.0
     mode_leg_dhw_min_minutes: float = 0.0
     duty_leg_before: int = 0
+    duty_leg_stopped: bool = False
 
     # --- Capacity tariff (item 8) --------------------------------------
     #: Currency per kW of new monthly peak, already divided by the number of
diff --git a/dev/audit/harnesses/dhw_entry_from_stop.py b/dev/audit/harnesses/dhw_entry_from_stop.py
new file mode 100644
index 0000000000..2e10e36fcd
--- /dev/null
+++ b/dev/audit/harnesses/dhw_entry_from_stop.py
@@ -0,0 +1,127 @@
+#!/usr/bin/env python3
+"""A hot-water leg entered from a stopped compressor, swept over every 4-step plan (R11-OUTSIDE-DHW-SHORT-CHARGE).
+
+Outside report on #3805 by Bankaifan: a 10-min hot-water release from a
+stopped compressor left the tank's top sensor flat, and the minimum hot-water
+leg (``duty_legs._with_minimums``, R1) read the release as part of a run an
+idle step continued. Written by the fixer from the design's spike p2
+(design/R11-OUTSIDE-DHW-SHORT-CHARGE 4e70edba68, section 1); no finder
+harness exists for an outside report.
+
+The sweep: every plan of 4 steps with space draw in {0, 1, 2} kW and hot-water
+draw in {0, 0.2, 0.5, 1, 1.5, 2} kW at floor 0.5, through
+``duty_legs.plan_legs``'s arrays (``_legs``), under every arm of rule first
+{dhw, space} x extra {None, 2.0} x before {IDLE, SPACE, DHW} x stopped
+{false, true} x dhw_min {0, 10, 15} x heat_min {0, 10}. A tree whose
+``LegRule`` has no ``stopped`` field reads every arm as not stopped.
+
+Per tree, ``entry_short`` counts the split steps whose first leg is hot water
+entered from a stop (after an idle step, or step 0 of a stopped plan) and
+served for less than dhw_min (less ``TOL_MIN``): the closed hot-water compressor segments under
+the minimum. With ``--base DIR`` it also prints, per arm, the steps whose
+legs differ between the two trees (``moved``) and those of them that are not
+such an entry step (``moved_elsewhere``, the null: 0 in every arm), and the
+totals over the rule-"space" arms (the second null: 0 moved).
+
+Run it from a worktree root at the head, naming the base's worktree:
+
+    PYTHONPATH=tests/hastub:custom_components:tests \\
+        python3 dev/audit/harnesses/dhw_entry_from_stop.py --base <base worktree>
+
+Without ``--base`` it prints the head's per-arm ``entry_short`` alone.
+"""
+from __future__ import annotations
+
+import argparse
+import io
+import itertools
+import subprocess
+import sys
+from pathlib import Path
+
+import numpy as np
+
+SPACE_KW = (0.0, 1.0, 2.0)
+DHW_KW = (0.0, 0.2, 0.5, 1.0, 1.5, 2.0)
+FLOOR_KW = 0.5
+STEPS = 4
+#: Minutes: a leg R1 lengthened to the minimum reads it less a float's rounding (9.999999999999998).
+TOL_MIN = 1e-6
+ARMS = list(itertools.product(("dhw", "space"), (None, 2.0), (0, 1, 2), (False, True), (0.0, 10.0, 15.0),
+                              (0.0, 10.0)))
+
+
+def _plans() -> tuple[np.ndarray, np.ndarray]:
+    space = np.array(list(itertools.product(SPACE_KW, repeat=STEPS)))
+    dhw = np.array(list(itertools.product(DHW_KW, repeat=STEPS)))
+    return np.repeat(space, len(dhw), axis=0), np.tile(dhw, (len(space), 1))
+
+
+def _dump(tree: Path) -> bytes:
+    """Every arm's legs under ``tree``'s ``duty_legs``, as an npz."""
+    sys.path[:0] = [str(tree / "custom_components"), str(tree / "tests" / "hastub")]
+    from heatpump_optimizer import duty_legs as dl
+    from heatpump_optimizer.plan_step import PLAN_STEP_MINUTES
+
+    space, dhw = _plans()
+    out = {}
+    for n, (first, extra, before, stopped, dhw_min, heat_min) in enumerate(ARMS):
+        kw = {"heat_min": heat_min, "dhw_min": dhw_min, "before": before}
+        if "stopped" in dl.LegRule._fields:
+            kw["stopped"] = stopped
+        f, l, t, m = dl._legs(space, dhw, FLOOR_KW, PLAN_STEP_MINUTES, dl.LegRule(first, extra, **kw))
+        out[f"a{n}"] = np.stack([f, l, t.astype(float), m], axis=0)
+    buf = io.BytesIO()
+    np.savez_compressed(buf, **out)
+    return buf.getvalue()
+
+
+def _load(tree: Path) -> dict[str, np.ndarray]:
+    raw = subprocess.run([sys.executable, __file__, "--dump", str(tree)], check=True, capture_output=True).stdout
+    return dict(np.load(io.BytesIO(raw)))
+
+
+def _entry(legs: np.ndarray, stopped: bool) -> np.ndarray:
+    """Per step: a split step whose first leg is hot water, entered from a stop."""
+    first, two = legs[0], legs[2] > 0
+    after_idle = np.zeros(first.shape, dtype=bool)
+    after_idle[:, 1:] = first[:, :-1] == 0
+    after_idle[:, 0] = stopped
+    return two & (first == 2) & after_idle
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--dump")
+    ap.add_argument("--base")
+    a = ap.parse_args()
+    if a.dump:
+        sys.stdout.buffer.write(_dump(Path(a.dump)))
+        return 0
+    head = _load(Path(__file__).resolve().parents[3])
+    base = _load(Path(a.base)) if a.base else None
+    totals = {"space_moved": 0, "moved_elsewhere": 0}
+    print(f"plans per arm: {len(_plans()[0])}, arms: {len(ARMS)}")
+    for n, (first, extra, before, stopped, dhw_min, heat_min) in enumerate(ARMS):
+        legs = head[f"a{n}"]
+        entry = _entry(legs, stopped)
+        short = int((entry & (legs[3] < dhw_min - TOL_MIN)).sum())
+        row = f"rule={first} extra={extra} before={before} stopped={int(stopped)} dhw_min={dhw_min:g} " \
+              f"heat_min={heat_min:g}: entry_short head={short}"
+        if base is not None:
+            b = base[f"a{n}"]
+            b_short = int((_entry(b, stopped) & (b[3] < dhw_min - TOL_MIN)).sum())
+            moved = (b != legs).any(axis=0)
+            elsewhere = int((moved & ~(_entry(b, stopped) | entry)).sum())
+            row += f" base={b_short} moved={int(moved.sum())} moved_elsewhere={elsewhere}"
+            totals["moved_elsewhere"] += elsewhere
+            if first == "space":
+                totals["space_moved"] += int(moved.sum())
+        print(row)
+    if base is not None:
+        print(f"TOTAL space_moved={totals['space_moved']} moved_elsewhere={totals['moved_elsewhere']}")
+    return 0
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/dev/programme/delivery/4087.md b/dev/programme/delivery/4087.md
new file mode 100644
index 0000000000..24b2956119
--- /dev/null
+++ b/dev/programme/delivery/4087.md
@@ -0,0 +1 @@
+- [#4087](https://github.com/tvofi/heatpump_optimizer/pull/4087) — **open**, R11-OUTSIDE-DHW-SHORT-CHARGE: r11 outside dhw short charge (R11-OUTSIDE-DHW-SHORT-CHARGE)
diff --git a/tests/closures.json b/tests/closures.json
index c320828155..140f4a65f5 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -5502,6 +5502,7 @@
    "dev/audit/harnesses/d6_page_anchors.py",
    "dev/audit/harnesses/d907_kernel_band.py",
    "dev/audit/harnesses/dependabot_stale_hash.py",
+   "dev/audit/harnesses/dhw_entry_from_stop.py",
    "dev/audit/harnesses/drain_admission_probe.py",
    "dev/audit/harnesses/draw_map_linearity.py",
    "dev/audit/harnesses/draw_map_rows.py",
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 5a0fda79ea..11aed3f528 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -329,15 +329,20 @@ R.check(
                 ["dhw:15", "dhw:15", "dhw:15"]),
     str(_ml_t6b),
 )
-# T6c: idle steps continue the leg the pump is in. The pump in hot water, two idle steps, then a
-# DHW-first both step with a 6-min hot-water leg at M = 10. The leg joins the pump's, of unknown
-# length, so it is not lengthened. Null control: the pump in heating lengthens it.
+# T6c: an idle step stops the compressor, so a hot-water leg after it is entered from a stop
+# (#3805, Bankaifan; R11-OUTSIDE-DHW-SHORT-CHARGE). The pump in hot water or heating, two idle
+# steps, then a DHW-first both step with a 6-min hot-water leg at M = 10: lengthened either way,
+# where before this group the pump's hot-water leg joined it. Null control: hot water in step 1
+# continues into step 2's leg, which keeps 6.
 _ml_t6c = (_ml_legs([0.0, 0.0, 1.5], [0.0, 0.0, 1.0], dhw=10, before=_ds_legs.DHW),
-           _ml_legs([0.0, 0.0, 1.5], [0.0, 0.0, 1.0], dhw=10, before=_ds_legs.SPACE))
-R.check(
-    "T6c, idle steps between the pump's hot-water leg and step 2's 6-min hot-water leg join the two, so M = 10 "
-    "does not lengthen it; null control, the pump in heating lengthens it to 10",
-    _ml_t6c == (["idle:15", "idle:15", "dhw:6 space:9"], ["idle:15", "idle:15", "dhw:10 space:5"]),
+           _ml_legs([0.0, 0.0, 1.5], [0.0, 0.0, 1.0], dhw=10, before=_ds_legs.SPACE),
+           _ml_legs([0.0, 0.0, 1.5], [0.0, 1.0, 1.0], dhw=10, before=_ds_legs.DHW))
+R.check(
+    "T6c, idle steps between the pump's leg and step 2's 6-min hot-water leg are a stop, so M = 10 lengthens it "
+    "whether the pump is in hot water or heating; null control, hot water in step 1 continues into it and it "
+    "keeps 6",
+    _ml_t6c == (["idle:15", "idle:15", "dhw:10 space:5"], ["idle:15", "idle:15", "dhw:10 space:5"],
+                ["idle:15", "dhw:15", "dhw:6 space:9"]),
     str(_ml_t6c),
 )
 
@@ -544,6 +549,82 @@ R.check(
     _ml_solve_legs == {_ds_legs.DHW: "dhw:6 space:9", _ds_legs.SPACE: "dhw:10 space:5"},
     str(_ml_solve_legs),
 )
+
+
+# --- R11-OUTSIDE-DHW-SHORT-CHARGE: a hot-water leg entered from a stop -------
+# Outside report on #3805 by Bankaifan: a 10-min hot-water release from a
+# stopped compressor left the tank flat, and R1 read the release as part of a
+# run an idle step continued. Design: design/R11-OUTSIDE-DHW-SHORT-CHARGE
+# 4e70edba68. R1 cuts a hot-water run at its entry from a stop (after an idle
+# step, or step 0 of a stopped plan); its exit side and R2 read today's run.
+# Every number is invented.
+def _sc_leg(space_kw, dhw_kw, step, first="dhw", before=_ds_legs.IDLE, stopped=False):
+    rule = _ds_legs.LegRule(first, None, 0.0, 10.0, before, stopped)
+    return " ".join(f"{d}:{m:g}" for d, m in _ds_legs.plan_legs(space_kw, dhw_kw, 0.5, rule)[step])
+
+
+_sc_cases = {
+    "after an idle step": _sc_leg([0, 0, 0, 1], [0, 1.5, 0, 0.5], 3),
+    "control, no hot water before": _sc_leg([0, 0, 0, 1], [0, 0, 0, 0.5], 3),
+    "null, a continuing charge": _sc_leg([0, 0, 0, 1], [0, 1.5, 1.5, 0.5], 3),
+    "space first, idle after": _sc_leg([0, 1, 0, 0], [0, 0.5, 0, 0], 1, first="space"),
+}
+R.check(
+    "#3805 (Bankaifan): a split step's hot-water leg entered from an idle step is served dhw_min (10), not the "
+    "5 min an idle step's mode time made of it; null control, a leg continuing a charge keeps 5; control, no "
+    "earlier hot water lengthens it either way; a hot-water share after heating in its own step, an idle step "
+    "right of it, keeps today's 5 (the exit side is not cut)",
+    _sc_cases == {"after an idle step": "dhw:10 space:5", "control, no hot water before": "dhw:10 space:5",
+                  "null, a continuing charge": "dhw:5 space:10", "space first, idle after": "space:10 dhw:5"},
+    str(_sc_cases),
+)
+# R2 reads the whole heating run, not one cut at its entry: a space-first leg after an idle step
+# continues the heating run before it (15 + 15 + 9 min), so N = 10 keeps it between hot water.
+_sc_r2 = " | ".join(" ".join(f"{d}:{m:g}" for d, m in step) for step in _ds_legs.plan_legs(
+    [0, 1, 0, 1.5], [1, 0, 0, 1], 0.5, _ds_legs.LegRule("space", None, 10.0, 0.0, _ds_legs.IDLE, True)))
+R.check(
+    "#3805 (Bankaifan): R2 still reads a heating run an idle step continues: a 9-min space-first leg after "
+    "heating and an idle step, hot water on both sides, is kept at N = 10",
+    _sc_r2 == "dhw:15 | space:15 | idle:15 | space:9 dhw:6",
+    _sc_r2,
+)
+_sc_step0 = {stopped: _sc_leg([1, 0, 0, 0], [0.5, 0, 0, 0], 0, before=_ds_legs.DHW, stopped=stopped)
+             for stopped in (True, False)}
+R.check(
+    "#3805 (Bankaifan): step 0's hot-water leg of a plan starting stopped in hot water is lengthened to 10; "
+    "null control, a running hot-water leg joins it and keeps 5",
+    _sc_step0 == {True: "dhw:10 space:5", False: "dhw:5 space:10"},
+    str(_sc_step0),
+)
+
+
+def _sc_parity(settled, pending=None):
+    """The solve's rule and the arbiter's from one planner_fields call, and the duty served at 00:06."""
+    c = _DsArb(_ML_ON)
+    rec = _ds_mod.record_for(c)
+    rec.leg = (_ML_D, _DS_T0 - timedelta(hours=1), _ML_H)
+    rec.signal.tracker.settled = settled
+    rec.signal.tracker.pending = None if pending is None else (pending, _DS_T0)
+    cfg = _DsConfig.from_mapping(c._config)
+    solve = _ml_om._leg_rule(SimpleNamespace(config=_ml_om.OptimizationConfig(**_ds_mod.planner_fields(c, cfg))))
+    arbiter = _ds_mod.leg_rule(rec, cfg)
+    plan = _ds_plan((0, 1.0, 0.5), (900, 0.0, 0.0), (1800, 0.0, 0.0))
+    served = _ds_mod.served_leg(rec, plan, 0, "both", _DS_T0 + timedelta(minutes=6), cfg, 15.0)
+    planned = _ds_legs.plan_legs(plan.power_schedule, plan.dhw_power_schedule, rule=solve)[0][0]
+    return solve == arbiter, solve.stopped, served, planned
+
+
+_sc_par = {"stopped": _sc_parity(False), "running": _sc_parity(True), "unknown": _sc_parity(None),
+           "stop pending": _sc_parity(True, pending=False)}
+R.check(
+    "#3805 (Bankaifan): a pump in hot water whose compressor reads settled stopped as the solve starts prices and "
+    "serves one rule (optimizer._leg_rule == duty_switch.leg_rule, both from one planner_fields write), so the "
+    "arbiter serves step 0's lengthened 10-min hot-water leg at 00:06; null control, a running, unknown or "
+    "pending class reads not stopped and serves heating at 00:06 after today's 5-min leg",
+    _sc_par == {"stopped": (True, True, "dhw", ("dhw", 10.0)), "running": (True, False, "space", ("dhw", 5.0)),
+                "unknown": (True, False, "space", ("dhw", 5.0)), "stop pending": (True, False, "space", ("dhw", 5.0))},
+    str(_sc_par),
+)
 # The leg record: heard from every landed mode write, before the store is loaded.
 _ml_rc = _ds_mod._Record(None, None)
 _ds_mod.note_mode_write(_ml_rc, _DS_T0, None, _ML_H, _ds_mod.SwitchContext())
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.856ab9f7.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.856ab9f7.json
new file mode 100644
index 0000000000..932ba84357
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.CLAMP_DROP.856ab9f7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs CLAMP_DROP 856ab9f7",
+  "killed_by": "tests/features_plan.py",
+  "old": "    cut = np.maximum(s_idx, np.maximum.accumulate(np.where(entry, idx, 0), axis=-1))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`cut = (s_idx)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.362cc6b6.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.362cc6b6.json
deleted file mode 100644
index 7cbbfbb8a0..0000000000
--- a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.362cc6b6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs RETURN_DEL 362cc6b6",
-  "killed_by": "tests/features_plan.py",
-  "old": "    return run, left, right",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
-}
diff --git a/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.a9283535.json b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.a9283535.json
new file mode 100644
index 0000000000..9fcc4874e5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_legs.py/_mode_runs.RETURN_DEL.a9283535.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_legs.py:_mode_runs RETURN_DEL a9283535",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return run, cut_run, left, right",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/_fields.BOOLOP.f086c4e6.json b/tests/mutation_ledger/killed_by/duty_switch.py/_fields.BOOLOP.f086c4e6.json
new file mode 100644
index 0000000000..1e2f3d1973
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/_fields.BOOLOP.f086c4e6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:_fields BOOLOP f086c4e6",
+  "killed_by": "tests/features_plan.py",
+  "old": "    stopped = rec is not None and running_signal.running_now(rec.signal) is False",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`stopped = rec is not None or running_signal.running_now(rec.signal) is False`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.99a5538e.json b/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.99a5538e.json
new file mode 100644
index 0000000000..c994f92111
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.99a5538e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:leg_rule RETURN_DEL 99a5538e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return duty_legs.entry_rule(split, cfg, rec.solve_before, rec.solve_stopped)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.b1af03d9.json b/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.b1af03d9.json
deleted file mode 100644
index 710e072654..0000000000
--- a/tests/mutation_ledger/killed_by/duty_switch.py/leg_rule.RETURN_DEL.b1af03d9.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/duty_switch.py:leg_rule RETURN_DEL b1af03d9",
-  "killed_by": "tests/features_plan.py",
-  "old": "    return duty_legs.entry_rule(split, cfg, rec.solve_before)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against tests/features_plan.py and printed KILLED."
-}

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
