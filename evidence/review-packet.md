# Review packet #4179
head: 375437988cf50ea400542364115b889f09f33880
base: cd983524fb22e34b93f3c1b56491194a10caefcb

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
arch-score / arch-score id=150803433208 queued
budget-raise-gate / budget-raise-gate id=150803433183 queued
cancel-superseded id=150799541463 queued
codeql / Analyze (actions) id=150803433194 queued
codeql / Analyze (javascript-typescript) id=150803433157 queued
codeql / Analyze (python) id=150803433162 queued
governance / env-matrix id=150803433253 queued
governance / instrument-self-tests id=150803433154 queued
governance / policy-docs id=150803433251 queued
governance / record id=150803434813 skipped
governance / wave-script id=150803433264 queued
hassfest / hassfest id=150803433287 queued
kernel-points id=150803434409 skipped
prelude id=150799541288 queued
tests / briefs id=150803433278 queued
tests / closure-scope id=150803433153 queued
tests / mutation id=150803433129 queued
tests / nightly-status id=150803433140 success
validate / validate-hacs id=150803433455 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4179's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 150803433154: queued has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE body item f47fab27: dismissed:routing note answered by the orchestrator's ruling under mandate 6893738184
NOTE body item b6a62853: R11-D12-clamped-floor: R11-D12-clamped-floor resolved on origin/handoff/audit-r11-roster
NOTE body item a37a98bb: R11-D12-clamped-floor: R11-D12-clamped-floor resolved on origin/handoff/audit-r11-roster
NOTE body item b3fe9096: R11-D12-clamped-floor: R11-D12-clamped-floor resolved on origin/handoff/audit-r11-roster
NOTE body item 2706f41c: dismissed:a box-class limit, CI's replay lane grades the head
NOTE body item d5a8cfe1: dismissed:the refusal names the seam script and its home rule, and this PR moved the span; the design note is a one-off record, not a brief a later stage reads
CARRY-AUDIT: 6 finding item(s): 6 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
unverified python3 -c 'derive_cost_classes(cost_draws(), "owner-2026-10-30-away.json")'
             python3 runs an inline script rather than a file
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tests/mutation_table.py --pin-killed --base origin/main
             `tests/mutation_table.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/replay.py
             `tests/replay.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/silent_cap_onoff.py
             `dev/audit/rounds/round11/D12-survey-p3/silent_cap_onoff.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/axes_probe.py
             `dev/audit/rounds/round11/D12-survey-p3/axes_probe.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  ok         python3 tests/structure.py --record
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 66f542ec14fd31f3c96a57652d766bf8e838ee66
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 66f542ec14fd31f3c96a57652d766bf8e838ee66
             `tests/closure.py` is in the tree at this head
  ok         tests/stress.py
             `tests/stress.py` is in the tree at this head
  ok         tests/optimality.py
             `tests/optimality.py` is in the tree at this head
  ok         tests/manual_plan.py
             `tests/manual_plan.py` is in the tree at this head
  ok         tests/block_duty.py
             `tests/block_duty.py` is in the tree at this head
  ok         tests/edge.py
             `tests/edge.py` is in the tree at this head
  ok         tests/plan_view.py
             `tests/plan_view.py` is in the tree at this head
  ok         tests/finite_boundary.py
             `tests/finite_boundary.py` is in the tree at this head
  ok         tests/guard_pins.py
             `tests/guard_pins.py` is in the tree at this head
  ok         tests/backtest.py
             `tests/backtest.py` is in the tree at this head
  ok         tests/validate.py
             `tests/validate.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/arch_score_head.py
             `tests/arch_score_head.py` is in the tree at this head
  ok         tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         tests/features_surface.py
             `tests/features_surface.py` is in the tree at this head
  ok         tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  ok         tests/features_actuation.py
             `tests/features_actuation.py` is in the tree at this head
  ok         tests/config_flow_steps.py
             `tests/config_flow_steps.py` is in the tree at this head
  ok         tests/cycle_lane.py
             `tests/cycle_lane.py` is in the tree at this head
  ok         tests/debug_collect.py
             `tests/debug_collect.py` is in the tree at this head
  ok         tests/deployment_shape.py
             `tests/deployment_shape.py` is in the tree at this head
  ok         tests/boost_drift_replay.py
             `tests/boost_drift_replay.py` is in the tree at this head
  ok         tests/boost_duration.py
             `tests/boost_duration.py` is in the tree at this head
  ok         tests/solar_alignment.py
             `tests/solar_alignment.py` is in the tree at this head
  ok         tests/wood_advisor.py
             `tests/wood_advisor.py` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         node tests/card_drift.mjs
             `tests/card_drift.mjs` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         node tests/md_tables.mjs
             `tests/md_tables.mjs` is in the tree at this head
  ok         tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         tests/env_drift.py
             `tests/env_drift.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/pr/ci_predict.py
             `tools/pr/ci_predict.py` is in the tree at this head
  ok         bash tests/derive_closures.sh --single tests/harness_headers.py
             `tests/derive_closures.sh` is in the tree at this head
  ok         PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh <this body>
             `tools/pr/prepr.sh` is in the tree at this head

FIGURES: 48 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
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


## Review scope: full (no verdict on verdict/<pr> or a probe/rev-<pr>-* ref names the reviewed head 68cdfe15f52d6bcbe191ea4a000871c368b300a2, so there is no finding to confirm resolved)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index cf04002db3..3986fd741d 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -2366,6 +2366,13 @@ def idle_codes(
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
@@ -2570,6 +2577,7 @@ def _dhw_reason_list(
     legionella_step: int | None,
     floors: np.ndarray | None,
     surplus: np.ndarray | None,
+    caps: np.ndarray | None,
 ) -> list[str]:
     """Hot-water reasons for a result, including when the caller has no windows.
 
@@ -2589,7 +2597,7 @@ def _dhw_reason_list(
                 dhw_power, window, ready_arr, legionella_step, n,
                 idle=IdleContext(
                     prices=h.prices, level=dhw_temps, floor=floors,
-                    surplus=surplus, other=space_power, caps=h.power_caps_extra,
+                    surplus=surplus, other=space_power, caps=caps,
                 ),
             ),
             h.dhw_pins,
@@ -4100,6 +4108,7 @@ class HeatPumpOptimizer:
         grid = self._grid_report(total_power, baseline_load, h.dt, h.start_time, h.compressor_running)
         upper_setpoints, lower_setpoints = self._zone_setpoints(space_power)
         room = upper_temps if self.model.params.two_zone_enabled else room_temps
+        idle_caps = _idle_caps(h.power_caps_extra, _duty_floor(self))
         source_report = fuel_report(h.source_cost, source_kw, h.dt)
 
         return OptimizationResult(
@@ -4156,7 +4165,7 @@ class HeatPumpOptimizer:
                         self._pv_surplus,
                         h.n_steps,
                         other=dhw_power,
-                        caps=h.power_caps_extra,
+                        caps=idle_caps,
                     ), room, h.temp_min_bounds, h.room_lifts),
                     h.space_pins,
                 ),
@@ -4165,7 +4174,7 @@ class HeatPumpOptimizer:
             space_drivers=slot_drivers.space_drivers(h, room, self.model.params.max_electrical_power),
             dhw_reasons=_dhw_reason_list(
                 h, space_power, dhw_power, dhw_temps, dhw_in_window, dhw_ready,
-                dhw_legionella_step, dhw_floors, self._pv_surplus,
+                dhw_legionella_step, dhw_floors, self._pv_surplus, idle_caps,
             ),
             price_known=self._price_known_list(h.n_steps),
             projected_peak_kw=grid["peak_kw"],
@@ -4581,7 +4590,9 @@ class HeatPumpOptimizer:
         power_caps_extra = limits.power_caps_extra
         min_temp_margins, min_temp_floors = limits.min_temp_margins, limits.min_temp_floors
         space_blocked, dhw_blocked = limits.space_blocked, limits.dhw_blocked
-        off_steps, quiet_actions = limits.off_steps, limits.quiet_actions
+        # A cap under a clamped pump's floor is an Off step (the ceiling wins).
+        off_steps = runs.off_under_floor(limits.off_steps, power_caps_extra, _duty_floor(self))
+        quiet_actions = limits.quiet_actions
 
         n_steps = min(len(prices), len(outdoor_temps), self.config.n_steps)
         dt = self.config.dt_hours
@@ -5016,12 +5027,12 @@ class HeatPumpOptimizer:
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
@@ -5029,36 +5040,20 @@ class HeatPumpOptimizer:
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
 
@@ -5342,7 +5337,7 @@ class HeatPumpOptimizer:
         )
         if refused is None:
             return False
-        changed = False
+        changed, floor = False, _duty_floor(self)
         for i in np.nonzero(refused > 1e-9)[0]:
             # The shared marginal-COP helper (v4.0.5): this loop was the one
             # optimizer site already converting at the dynamics' flow-derated
@@ -5359,6 +5354,8 @@ class HeatPumpOptimizer:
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
diff --git a/docs/configuration.md b/docs/configuration.md
index d62e611bdc..43e0e9606f 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -1357,7 +1357,7 @@ opt-in learners are on **Advanced learning features**.
 | Plan around immersion heater use | off | on/off | Repeated immersion use raises the hot-water planning margin so the heat pump gets there first. It also declares the immersion element: when the power meter reads more than the compressor's nameplate can draw, the excess books as its own ledger line. With this off and neither pump heater flag on, nothing books as resistive heat, because the meter alone cannot tell an element from a compressor over its configured nameplate. |
 | Tell snow from rain in the forecast | off | on/off | Rain soaks the envelope and raises heat loss; snow does not. Needs the Open-Meteo connection. |
 | Assume less sun after heavy snowfall | off | on/off | Halves modelled solar gain for two days after heavy snowfall. Deliberately crude. |
-| Plan within measured heat pump capacity | off | on/off | Learns how much heat the pump has actually delivered at each outdoor temperature. It can only trim optimism — at least 60 % of nameplate always stays available. |
+| Plan within measured heat pump capacity | off | on/off | Learns how much heat the pump has actually delivered at each outdoor temperature. It can only trim optimism — at least 60 % of nameplate always stays available. On an on/off compressor whose minimum power is above that ceiling the pump cannot run under it, so the plan keeps the pump off at those steps and reports the shortfall. |
 | Learn how much sun the windows really admit | off | on/off | Scales solar gain against sunny-hour prediction errors, clamped between 0.3× and 2× the configured value. |
 | Learn the household's daily heat rhythm | off | on/off | Learns a per-hour internal-gains profile from dark-hour prediction errors, tethered to the configured value. |
 | Learn a correction to the heat curve | off | on/off | Shown when *Heat curve control* stores an *Offset command topic*, a *Legacy JSON command topic* or a *Heat-curve offset entity*: without one, nothing would apply the correction. Learns a standing correction from days that held comfort with room to spare — clamped, and snapping back to the installer's curve on any comfort miss. It can only cool an over-hot curve, never heat. |
@@ -1368,11 +1368,11 @@ opt-in learners are on **Advanced learning features**.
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
index b3aaebc753..170d28235d 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -4778,9 +4778,12 @@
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
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 4200f52cd0..f231f431f6 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -3905,6 +3905,244 @@ R.check(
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
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index e68f78708b..5df4fee737 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16845,
+ "class_excess_loc": 16834,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -16,7 +16,7 @@
  "max_method_loc": 361,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21577,
+ "module_excess_loc": 21574,
  "name_kept_members": 38,
  "recorded_at": "187d6b2cd1452ae5ebdc946817aab4b64d195fdd",
  "seam_cut_total": 415,

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
