# Review packet #4154
head: db756d99bb68c55724f557cbf85311c7f995b816
base: 1d75d73a3111e09ce6f26472792a65855aeb3028

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=148697137736 success
arch-score / arch-score id=148695788964 success
budget-raise-gate / budget-raise-gate id=148695788655 failure
cancel-superseded id=148695203963 success
codeql / Analyze (actions) id=148695788998 success
codeql / Analyze (javascript-typescript) id=148695789177 success
codeql / Analyze (python) id=148695789007 success
governance / env-matrix id=148695789047 success
governance / instrument-self-tests id=148695789381 in_progress
governance / policy-docs id=148695788995 success
governance / record id=148695792844 skipped
governance / wave-script id=148695789282 success
hassfest / hassfest id=148695788788 success
kernel-points id=148695791878 skipped
prelude id=148695203299 success
tests / arch-instrument id=148696696055 success
tests / briefs id=148695789017 success
tests / browser id=148696695980 success
tests / closure-scope id=148695788997 success
tests / closures id=148696696168 in_progress
tests / coverage id=148696696093 in_progress
tests / fast (3.14, 1/4) id=148696696124 success
tests / fast (3.14, 2/4) id=148696696366 in_progress
tests / fast (3.14, 3/4) id=148696695982 in_progress
tests / fast (3.14, 4/4) id=148696696146 in_progress
tests / mutation id=148695788880 success
tests / mutation-autofix id=148708856705 skipped
tests / mutation-pins id=148708855979 skipped
tests / nightly-ha (floor) id=148696695921 success
tests / nightly-ha (stable) id=148696696069 success
tests / nightly-status id=148695789107 failure
tests / replay id=148696695877 in_progress
tests / typing id=148696695977 success
validate / validate-hacs id=148695788611 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4154's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
introduced-red: pending: head governance / instrument-self-tests job 148695789381: in_progress has not concluded: the reviewer's bounded CI wait reads it before a merge verdict, and classify --pr reads WAIT until it concludes

## carry_audit at the head
NOTE body item 1af37daf: R11-DOCS-SCREENSHOTS: R11-DOCS-SCREENSHOTS resolved on origin/handoff/audit-r11-roster
NOTE body item 296550d7: R11-DOCS-SCREENSHOTS: R11-DOCS-SCREENSHOTS resolved on origin/handoff/audit-r11-roster
NOTE body item b9616ad9: R11-D12-tank-ambient-entity: R11-D12-tank-ambient-entity resolved on origin/handoff/audit-r11-roster
NOTE body item 536b58e1: dismissed:earlier rounds' evidence records stay as written
CARRY-AUDIT: 4 finding item(s): 4 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub python3 tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  ok         bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff f6ac703681eb68fc7d03ea01a0b4e97d13dccf40
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff f6ac703681eb68fc7d03ea01a0b4e97d13dccf40
             `tests/closure.py` is in the tree at this head
  ok         GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=f6ac703681eb68fc7d03ea01a0b4e97d13dccf40 ./tests/run.sh
             `tests/run.sh` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features.py
             `tests/features.py` is in the tree at this head
  ok         python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         HPO_TYPING_PYTHON=/opt/hpo/venv-ha/bin/python python3 tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         tests/validate.py
             `tests/validate.py` is in the tree at this head
  ok         python3 dev/audit/harnesses/features_freeze.py --check
             `dev/audit/harnesses/features_freeze.py` is in the tree at this head

FIGURES: 14 resolved, 0 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._model_corrections.GUARD_OFF.6028069f.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._model_corrections.GUARD_OFF.6028069f.json
deleted file mode 100644
index a2adff6e64..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._model_corrections.GUARD_OFF.6028069f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._model_corrections GUARD_OFF 6028069f",
-  "killed_by": "tests/features.py",
-  "old": "        if inlet is None:",
-  "reason": "Recorded by hand for R9-EG-B1 (#1736) on the branch worktree, 2026-10-04, because `mutation_table.py --pin-killed` refuses on this machine (tests/features.py's baseline is red for the environment: R9-F2.1 P3, BLAS; green on CI). The drive is mutation_table's own pool, mutant application, driver invocation and kill rule, run with the red baseline kept: a kill is a failing-check count the unmutated baseline does not already have, here against 1913f0dd736cb66b800b5eabfa6973a917459d83: GUARD_OFF (`if False:`) took tests/features.py from rc=1 failed=2 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.caacc57e.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.caacc57e.json
new file mode 100644
index 0000000000..9fbd147202
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.caacc57e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net CLAMP_DROP caacc57e",
+  "killed_by": "tests/features_model.py",
+  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.buffer_room_temp)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return heat - q_house - ua_tank * (0.0)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.caacc57e.json
similarity index 76%
rename from tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json
rename to tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.caacc57e.json
index 2a79c7c170..29e7475981 100644
--- a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.c52b53d0.json
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.RETURN_DEL.caacc57e.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net RETURN_DEL c52b53d0",
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net RETURN_DEL caacc57e",
   "killed_by": "tests/guard_pins.py",
-  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.tank_room_temp)",
+  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.buffer_room_temp)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=5."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_room_temp.RETURN_DEL.75572884.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_room_temp.RETURN_DEL.75572884.json
new file mode 100644
index 0000000000..b68bf08627
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalParameters.buffer_room_temp.RETURN_DEL.75572884.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.buffer_room_temp RETURN_DEL 75572884",
+  "killed_by": "tests/features_model.py",
+  "old": "        return self.tank_room_temp if self.buffer_room_current is None else self.buffer_room_current",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json
deleted file mode 100644
index 2e41077496..0000000000
--- a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.net.CLAMP_DROP.c52b53d0.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling.net CLAMP_DROP c52b53d0",
-  "old": "            return heat - q_house - ua_tank * max(0.0, temp - p.tank_room_temp)",
-  "reason": "Equivalent on every input production can reach, re-anchored at R11-D12-tank-ambient, which replaced the fixed 20 \u00b0C room with ThermalParameters.tank_room_temp. `net` is only evaluated at `hi`, `lo` and bisection midpoints between them, and `lo = max(20.0, cop_flow_reference_temp)`; cop_flow_reference_temp is a dataclass default of 35.0 that no option, service or loader sets (`git grep -n cop_flow_reference_temp custom_components` names only its declaration and two readers), and the options flow bounds tank_room_temperature to -10..35 \u00b0C (a NumberSelector, max 35). So `temp >= 35 >= tank_room_temp` at every call and `max(0.0, x)` is `x`. The clamp binds only on a tank below its room, which needs cop_flow_reference_temp below the room, a value no install can set. The F1.10 measurement this record carried before (#1808: 20736 inputs, 0 ceilings differing) was taken against the fixed 20 \u00b0C room and is superseded by the bound above.",
-  "verdict": "equivalent"
-}


## Review scope: delta (later round over the reviewed head 663a180552e826f74aea890509740daf68cbb223)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at 663a180552e826f74aea890509740daf68cbb223
Fix review: merge 663a180552e826f74aea890509740daf68cbb223

bus-nonce: e348a2d8ea887506f0cac251f1bd6469

Round: later round over the reviewed head d1863a2ec070049bba6296de68ff8fb05e2ee890 (scope: delta).

## Evidence

- RESULT head: reviewed 663a180552e826f74aea890509740daf68cbb223, which REST `pulls/4154 .head.sha` still reported at verdict time. Merge base with origin/main is 0f62c9d2cc (it was 004cfc9296 at the previous head).
- RESULT delta: the PR's own three-dot diff at both heads differs only by the merge resolution in 6c1a490ba0. Main (#4001) moved `_single_valve_rates` and `valve_charge_demand` into the new valve_store.py. The PR's two `tank_room_temp -> buffer_room_temp` edits now sit at valve_store.py:120 and :281, and features_model.py's `_TR_FOLLOWS` is re-keyed to `("valve_store", ...)`. The rest is budget numbers rebased onto the new base and a RELEASE_NOTES context line that comes from main. No other production line of the PR changed.
- RESULT widened check (production delta, path custom_components/heatpump_optimizer/valve_store.py and the main merge). Risk checked: main adds a buffer-loss reader that the merge leaves on `tank_room_temp`, so a live buffer-room probe would silently not reach it. CI cannot see this, because the follow-set check passes for any reader it does not know about. I grepped `tank_room_temp` in custom_components at the head. The only readers left are the DHW tank and its learner (dhw_learning.py:486, 557; thermal_model.py:2144), which the previous verdict closed as separate-tank-only, and the wood tank (thermal_model.py:2363, 2430), which is correctly on the shared number. Main's diff 004cfc92..0f62c9d2 adds only wood-tank `tank_room_temp` reads and the two moved valve-store lines. No reader was missed.
- RESULT mutation proof (delta): valve_store.py:120 and :281 each reverted by hand to `tank_room_temp`, one at a time, then `PYTHONPATH=tests/hastub python3 tests/features_model.py`. Each gives `2 of 93 FEATURE CHECKS (MODEL SEAM) FAILED`, on the value check "a live buffer-room probe moves exactly the buffer's readers the number's way" (the moved function goes unchanged under the probe) and on the AST follow-set check. That is the fix's own reason (ev/mutants_valve_store.txt). The tree was restored and `git status` is clean.
- RESULT vacuous probe (round note): `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (12 line revert(s), 0 hand-owed)` against base 0f62c9d2cc (ev/vacuous_probe.txt).
- RESULT checks at head: features_model.py `ALL 93 FEATURE CHECKS (MODEL SEAM) PASSED`; features_inputs.py `ALL 46 FEATURE CHECKS (inputs) PASSED`; structure.py `STRUCTURE RATCHET PASSED`. `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` gives `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- RESULT goldens: `GOLDEN_MODE=drift python3 tests/env_drift.py --all 0f62c9d2cc` gives `NO UNCLAIMED DRIFT: 56 scenario(s)` and `NO STALE FIXTURE: 56 committed fixture(s)`, rc 0 (ev/env_drift.txt).
- RESULT merge: `git merge-tree --write-tree origin/main 663a1805...` against origin/main 11409a606b exits 0, no conflict (ev/merge_tree.txt).
- RESULT CI: `merge_train.py classify 663a1805... --pr 4154` exit 4: `APPROVAL-OWED ... 2 budget raise(s), first tests/structure_budgets.json: class_excess_loc: 16930 -> 16931 (a cap went up): ... tvofi's approval is on b440c4114597, not this head`. Per the brief, judged as GREEN (ev/classify.txt). The digest's other reds are `gate` (whose one failure is budget-raise-gate) and `tests / nightly-status`. `tests / nightly-status` is not in `merge_train.py owed-reds` (ev/owed_reds.txt), so it is neither answered nor a block.
- RESULT body figures at this head (ev/figures.txt): class_excess_loc 16930 -> 16931, module_excess_loc 21483 -> 21498, max_class_loc 7589 -> 7584 against base 0f62c9d2cc (unchanged from 2d1d24a48c). `tank_room_temp` count in thermal_model.py is 7 at b440c411 and 7 at head. `buffer_room_temp` count across thermal_model.py + valve_store.py is 8 at head, against 8 in thermal_model.py at b440c411. All match `## Head`.
- RESULT D12 (owner order): the delta reaches no new axis. The two moved functions are the same buffer + mixing-valve readers that the 144-row `_TR_MX_ROWS` matrix and the 22-reader census already drove at the previous head; the census now keys them under valve_store and kills both reverts (above). Main's priced second-source branch inside `single_valve_rates` leaves the loss line untouched.
- RESULT previous verdict's findings: one Residual (the age row's value unpinned) carried as dismissed, plus one paperwork note. Neither is touched by the delta.
- Not re-derived: the archscore dS +0.0012, and the `## Figures` lines measured at f2c0f0466c and earlier heads (cited from CI's arch-score success and the green scoped lanes at this head).

## Notes

- Note: body-stale: `## Red checks` quotes budget figures against older bases (16985 -> 16986 against 0f8d28a7c2). `## Head` gives the current figures, and they reproduce. Carry: dismissed: paperwork; the head's own figures are stated and re-derived

## Delta diff: git diff 663a180552e826f74aea890509740daf68cbb223 db756d99bb68c55724f557cbf85311c7f995b816
diff --git a/RELEASE_NOTES.md b/RELEASE_NOTES.md
index 9783a1d4c5..4b5b8f9124 100644
--- a/RELEASE_NOTES.md
+++ b/RELEASE_NOTES.md
@@ -1,3 +1,28 @@
+## v10.2.5
+
+**Patch stamp: 13 merges since v10.2.4: fixes for installs without indoor learners, the DHW-path space solve and the card's charge slots, and a store seam move; the rest is CI and tooling.**
+
+No action is needed to update.
+
+### Integration changes
+
+- #4136 Installs without indoor learners (R11 D12 no-indoor learners).
+- #4174 The DHW-path space solve seeds are anchored on thermostat demand.
+- #4169 The card's charge slots are floored on the re-intake seeds.
+- #4170 The store's cell loaders move into their own seam.
+
+### Evidence, tests and tooling
+
+No change to the integration's behaviour.
+
+- #4161, #4162, #4189 mutation pins for the narrative, manual_plan and optimizer survivors.
+- #4180 a cheaper runs commit stage and the carries it leaves.
+- #4187 prompt-cache ordering for cloud fires.
+- #4188 CI ratchet hotfix (D09).
+- #4190 toolchain freshness, part 2.
+- #4191 CI rate budget, part 2.
+- #4171 record: delivery rows (autofix).
+
 ## v10.2.4
 
 **Patch stamp: 15 merges since v10.2.3 (`git log --first-parent --format=%s v10.2.3..HEAD | grep -c '#'`): a hybrid heat-source feature, hot-water and card-chart fixes for installs without those parts, and corrected user-facing text; the rest is CI and tooling.**
diff --git a/VERSION b/VERSION
index 06bcad3c61..9b36ab7e7d 100644
--- a/VERSION
+++ b/VERSION
@@ -1 +1 @@
-10.2.4
+10.2.5
diff --git a/custom_components/heatpump_optimizer/arbiter_record.py b/custom_components/heatpump_optimizer/arbiter_record.py
index cee9550bb7..545961d1c1 100644
--- a/custom_components/heatpump_optimizer/arbiter_record.py
+++ b/custom_components/heatpump_optimizer/arbiter_record.py
@@ -219,12 +219,14 @@ def writable(slot: str, value: Any) -> bool:
     """Whether ``value`` is one the arbiter could have written to ``slot``.
 
     A restored record is compared and rewritten on every pass, so one of any
-    other shape raised there on every cycle (D1-s3-03).
+    other shape raised there on every cycle (D1-s3-03). A night register
+    holds a clock field: an hour past 23 or a minute past 59 was never written.
     """
     if slot == "mode":
         return isinstance(value, str) and value in OWN_MODES
     if slot == "silent":
         return value is True or value is False
     if slot in NIGHT_KEYS:
-        return isinstance(value, int) and not isinstance(value, bool)
+        top = 23 if slot.endswith("_hour") else 59
+        return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= top
     return slot in SLOTS and isinstance(value, (int, float)) and not isinstance(value, bool)
diff --git a/custom_components/heatpump_optimizer/boost.py b/custom_components/heatpump_optimizer/boost.py
index c4f2fad64b..54f573d406 100644
--- a/custom_components/heatpump_optimizer/boost.py
+++ b/custom_components/heatpump_optimizer/boost.py
@@ -1034,7 +1034,7 @@ def _dhw_floor(coord: Any, snap: Any, now: datetime, resume: bool = False) -> st
 
 
 def _space_floor(snap: Any, now: datetime, resume: bool = False) -> str | None:
-    room = getattr(snap.state, "room_temperature", None)
+    room = snap.room_c()
     room_k = RESUME_ROOM_K if resume else 0.0
     if (
         room is not None
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index 867142d195..ce16befaf2 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -362,6 +362,7 @@ from .thermal_model import (
     is_sunlit_interval,
     heat_loss_entity_voids,
     learner_newton_step,
+    ROOMS_PARTIAL_FREEZE,
     learner_room_unread,
     mold_safe_room_floor,
     learner_unmetered,
@@ -1539,9 +1540,9 @@ async def _async_undo_factory_reset(coord: Any, snap: dict[str, Any]) -> bool:
 #: Which configured entity backs each published temperature -- the table
 #: `_thermal_view` builds its ``reading_ok`` map from. ``ThermalState`` has
 #: constructor defaults (55.0 tank, 40.0 buffer, 22.0 slab, 21.0 either
-#: floor, 5.0 outdoor) and a field is overwritten only when its entity read
-#: OK, so without this map nothing downstream can tell a measurement from a
-#: default that has never moved (#282).
+#: floor, 5.0 outdoor), and a field an entity did not read keeps one or takes
+#: a stand-in (``house_level``, ``tank_levels``): without this map nothing
+#: downstream can tell a measurement from either (#282).
 READING_SOURCES: dict[str, str] = {
     # The indoor thermometer is the upper zone, by the two-zone convention
     # `_update_current_state` states and applies.
@@ -2541,13 +2542,7 @@ def _seed_store(
     trajectory_attr: str,
     now: datetime,
 ) -> float | None:
-    """A tank's level for this cycle: the probe, else the plan's own estimate.
-
-    One seed path for every store (R10-BUFFER-OPENLOOP, D12-s1-01): an ok
-    reading wins; without one the previous plan's ``trajectory_attr`` at the
-    step covering ``now``; ``None`` when neither exists, and the caller then
-    leaves its field as it is rather than fabricate a level.
-    """
+    """A store's level, one seed path for each (R10-BUFFER-OPENLOOP): the probe, else the plan's own."""
     return reading.value if reading.ok else _open_loop_plan_value(result, trajectory_attr, now)
 
 
@@ -2561,8 +2556,7 @@ def combi_tank_seed(
 
     One node, so one seed for both fields: the buffer probe, else the hot water
     probe (the same water), else the previous plan's buffer trajectory, which
-    equals its DHW trajectory in combi. ``_seed_store`` over the DHW reading is
-    that last pair, so the seed path stays the one primitive.
+    equals its DHW trajectory in combi.
     """
     return buffer.value if buffer.ok else _seed_store(dhw, result, "buffer_temp_trajectory", now)
 
@@ -2576,8 +2570,6 @@ def tank_levels(
 ) -> tuple[float | None, float | None]:
     """This cycle's (hot water, buffer) levels; ``None`` leaves a field as it is.
 
-    Without an ok reading a tank is seeded from the previous plan's own
-    trajectory (open-loop propagation); no reading and no plan gives ``None``.
     A combi store is one node, so both carry its one level (carry 6: a measured
     tank wherever either probe reads it); otherwise each tank seeds alone.
     """
@@ -2590,6 +2582,15 @@ def tank_levels(
     )
 
 
+def house_level(indoor: InputReading, readings: Sequence[rooms.RoomReading], result: OptimizationResult | None,
+                two_zone: bool, now: datetime, held_c: float) -> float:
+    """The indoor reading, else ``rooms.house_c`` over the plan's trajectory of the sensor, else ``held_c``."""
+    if indoor.ok and indoor.value is not None:
+        return indoor.value
+    planned_c = _open_loop_plan_value(result, "upper_temp_trajectory" if two_zone else "room_temp_trajectory", now)
+    return rooms.house_c(readings, two_zone, held_c if planned_c is None else planned_c)
+
+
 def _diagnose_payload(coord: "HeatPumpOptimizerCoordinator") -> tuple[Any, ...]:
     """Picklable diagnose args; the coordinator itself is not picklable."""
     record = coord._last_interval_record
@@ -4155,11 +4156,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             defrosting=self._pump_signals.defrosting,
             opt_config=ctx._opt_config,
             draw=self._accuracy.draw,
-            disinfecting=getattr(
-                getattr(self._legionella, "disinfect", None), "memo", None
-            )
-            is True,
+            disinfecting=self._legionella.disinfect.memo is True,
             outdoor_c=frost_hold.outdoor_reading(self._input_health, lambda: forecast_outdoor_now(self._weather_forecast, dt_util.now()), ctx._config),
+            house_measured=self._reading_ok(CONF_INDOOR_TEMP_ENTITY)
+            or rooms.measured_c(rooms.readings_of(self), ctx._thermal_params.two_zone_enabled) is not None,
         )
 
     def diagnostics_state(self) -> CoordinatorDiagnostics:
@@ -5616,6 +5616,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # sample does not poison the following one with a stale baseline.
         self._last_house_sample = replace(_ctx_of(self)._current_state)
         self._last_house_sample_time = now
+        rooms.advance(self, _ctx_of(self)._thermal_params.two_zone_enabled)  # with the baseline, F1
         if previous_state is None or previous_time is None or power is None:
             return None
         dt_h = utc_elapsed_seconds(now, previous_time) / 3600.0
@@ -5650,7 +5651,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         observed = ctx._current_state.room_temperature
         # #2508: no room entity is the raw freeze, so it ranks before the
         # ventilation pass-through below and leaves no counter span clean.
-        raw = learner_room_unread(ctx._config) or self._learning_frozen(
+        raw = learner_room_unread(ctx._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled)) or self._learning_frozen(
             CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_THERMAL_POWER_ENTITY,
             sample=learning_freeze.Sample.SPACE_HEAT, evidence=_space_evidence(self, self._commanded_split()))
         heat_kw, clean, frozen, fold = _replay_gate(self, interval, span_heat_kw, raw)
@@ -6499,10 +6500,11 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         prior = ctx._current_state
         state = replace(prior)
         indoor = reader.read(CONF_INDOOR_TEMP_ENTITY)
-        if indoor.ok:
-            state.room_temperature = indoor.value
-            # For two-zone: indoor sensor is typically upper floor
-            state.upper_floor_temperature = indoor.value
+        rooms.record(self, read_rooms(reader, ctx._config.room_temperature_entities))
+        # For two-zone: indoor sensor is typically upper floor
+        state.room_temperature = state.upper_floor_temperature = house_level(
+            indoor, rooms.readings_of(self), self._optimization_result,
+            _ctx_of(self)._thermal_params.two_zone_enabled, dt_util.now(), state.room_temperature)
 
         outdoor = reader.read(CONF_OUTDOOR_TEMP_ENTITY)
         if outdoor.ok:
@@ -6605,7 +6607,6 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             state.wood_tank_temperature = None
         _ctx_of(self).publish(self, state)
 
-        rooms.record(self, read_rooms(reader, ctx._config.room_temperature_entities))
 
         # The four heat-pump signals (v5.3.0), read through the same reader
         # as everything else, so all four appear in this cycle's health with
@@ -9000,12 +9001,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # An away setback sits deliberately below the normal floor this
         # tracker reads (the lowered floor lives only inside the solve's
         # snapshot/unwind envelope), so every vacation, and its recovery,
-        # would read as a comfort miss and wipe the learned bias: the
-        # comfort kind's own reasons. Same for a tripped window detector, a
-        # stale sensor or none (#2508: room and upper zone are 21.0 C
-        # defaults): not the curve's doing. No evidence on such days.
+        # would read as a comfort miss and wipe the learned bias: the comfort kind's own reasons. Same for
+        # a tripped window detector, a stale indoor sensor or none bar a whole room list (#2508): no evidence.
         if (self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.COMFORT)
-                or learner_room_unread(ctx._config)) is not None:
+                or learner_room_unread(ctx._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled))) is not None:
             return
         hour = now.hour + now.minute / 60.0
         try:
@@ -9395,8 +9394,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # exists. Old snapshots still carrying the key are simply ignored.
 
     def _inputs_unhealthy(self) -> str | None:
-        """Why the snapshot inputs are unhealthy this tick, or ``None``."""
-        return self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_POWER_ENTITY)
+        """Why the snapshot inputs are unhealthy this tick, or ``None``; a room list standing in for the indoor sensor is that sensor."""
+        room = learner_room_unread((ctx := _ctx_of(self))._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled))
+        return self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_POWER_ENTITY) or (room if room == ROOMS_PARTIAL_FREEZE else None)
 
     async def _async_watch_learning_drift(self) -> None:
         """The #42 heartbeat: weekly snapshot, daily bias check, rollback."""
@@ -9783,11 +9783,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # measured temperature the one-step sample below uses. The window
         # is the sampling cadence itself — score only on the default
         # half-hour and every bucket whose lead is not a multiple of a
-        # coarser configured interval starves forever. A stale, frozen or
-        # unconfigured (#2508: the 21.0 C default) indoor sensor scores no
-        # room: none is a measurement, and an EWMA poisoned persists weeks.
+        # coarser configured interval starves forever. A stale, frozen or unconfigured indoor sensor bar a
+        # whole room list (#2508) scores no room: none is its measurement; an EWMA poisoned persists weeks.
         interval_h = ctx._config.optimization_interval / 60.0
-        actual_now = None if learner_room_unread(ctx._config) else ctx._current_state.room_temperature
+        actual_now = None if learner_room_unread(ctx._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled)) else ctx._current_state.room_temperature
         indoor_frozen = self._learning_frozen(CONF_INDOOR_TEMP_ENTITY)
         if actual_now is not None and indoor_frozen is None:
             self._accuracy.score_lead_predictions(
@@ -9988,7 +9987,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         self._accuracy.note_promise(  # R9-UX-6: the day-ahead replay's promise, on the draw the pump takes
             solve_time, dt_h, trajectory, space, result.dhw_power_schedule, result.prices,
         )
-        for lead in LEAD_BUCKETS:
+        partial = learner_room_unread(ctx._config, rooms.whole_since(self, ctx._thermal_params.two_zone_enabled)) == ROOMS_PARTIAL_FREEZE
+        for lead in () if partial else LEAD_BUCKETS:  # no lead promise from a house a partial room list set
             idx = int(round(lead / dt_h))
             if 0 < idx < len(trajectory):
                 self._accuracy.note_lead_prediction(
diff --git a/custom_components/heatpump_optimizer/manifest.json b/custom_components/heatpump_optimizer/manifest.json
index 9795233990..3f052c938c 100644
--- a/custom_components/heatpump_optimizer/manifest.json
+++ b/custom_components/heatpump_optimizer/manifest.json
@@ -25,5 +25,5 @@
     "scipy>=1.10.0",
     "threadpoolctl>=3.5.0"
   ],
-  "version": "10.2.4"
+  "version": "10.2.5"
 }
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index d888bc3d48..7838398205 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -651,19 +651,24 @@ def _stage_box(
 def _resolved_runs(
     opt: HeatPumpOptimizer, dhw: np.ndarray | None, maxiter: int,
     scoped: list[tuple[np.ndarray, _Scope]],
-) -> tuple[float, np.ndarray, _Scope]:
+) -> tuple[float, np.ndarray, _Scope] | None:
     """The best of one L-BFGS-B run per plan, each inside its own runs
     (:func:`_run_bounds`) and scope, polished once: its score, the plan and
-    the scope it was scored in."""
+    the scope it was scored in; a run's memo serves its polish. A plan whose
+    runs fix every level is scored already: ``None`` when no plan has another."""
     floor, args = runs.floor_kw(opt.model.params.min_electrical_power), () if dhw is None else (dhw,)
     found = []
     for plan, scope in scoped:
         lo, hi, _, _ = _stage_box(opt, scope[0], dhw)
-        box = _run_bounds(plan, lo, hi, floor)
-        run = _lbfgsb_run(scope[1], scope[2], plan, box, args, maxiter)
-        found.append((float(scope[1](np.asarray(run.x, dtype=float), *args)), run, box, scope))
-    _, run, box, scope = min(found, key=lambda c: c[0])
-    x = np.asarray(_lbfgsb_restart(run, scope[1], box, args, maxiter, scope[2]).x, dtype=float)
+        box, memo = _run_bounds(plan, lo, hi, floor), dict[bytes, Any]()
+        if not any(b[0] < b[1] for b in box):
+            continue
+        run = _lbfgsb_run(scope[1], scope[2], plan, box, args, maxiter, memo)
+        found.append((float(scope[1](np.asarray(run.x, dtype=float), *args)), run, box, scope, memo))
+    if not found:
+        return None
+    _, run, box, scope, memo = min(found, key=lambda c: c[0])
+    x = np.asarray(_lbfgsb_restart(run, scope[1], box, args, maxiter, scope[2], memo).x, dtype=float)
     return float(scope[1](x, *args)), x, scope
 
 
@@ -695,7 +700,7 @@ def _best_runs(
         scores = np.array([float(sc[1](x, *args)) for x, sc in scoped])
     order = np.argsort(scores, kind="stable")
     resolved = _resolved_runs(opt, dhw, maxiter, [scoped[i] for i in order[:_RESOLVED_CANDIDATES]])
-    return min((float(scores[order[0]]), *scoped[order[0]]), resolved, key=lambda c: c[0])
+    return min([(float(scores[order[0]]), *scoped[order[0]]), *([resolved] if resolved else [])], key=lambda c: c[0])
 
 
 def _commit_runs(
@@ -1657,26 +1662,18 @@ def _lbfgsb_run(
     polishes, and the two runs that move a start (the relaxed duty-cycle
     candidate and the two-zone continuation) -- so every one takes its value
     and gradient from the same batch, with the same stop and the same
-    finite-difference step. ``memo`` is a ``_multi_start_minimize`` call's
-    shared evaluation memo (``_memoized_value_and_gradient``); ``None`` for
-    a run that moves a start, whose objective is not the call's.
-
-    The batched jac (#97, widened by D9-01) serves NON-UNIFORM bounds, which
-    is where the cost actually is: DHW is on by default, and any DHW block or
-    per-step power cap pins the space bounds unevenly, so the old
-    uniform-bounds-only gate left 38 of 39 DHW-enabled golden scenarios on
-    the scalar scipy-FD path (winter_two_zone_dhw: 941,472 simulate_step per
-    solve, x40). ``_batch_fd_gradient`` replicates scipy's own 2-point
-    ``approx_derivative`` (abs_step=eps, the exact settings L-BFGS-B passes)
-    PER VARIABLE, including the one-sided bounds rule and the zero-step
-    fallback, so where it serves a solve the iterate path does not move:
-    asserted per-variable by tests/features.py::_grad_parity (uniform, capped
-    and DHW-pinned-headroom bounds) and raced end-to-end by
-    tests/optimality.py on DHW-enabled solves. A FIXED variable (lb == ub)
-    is served too, since D9-01: it gets an exact 0.0 rather than scipy's 0/0
-    NaN, which is the only entry that ever differs and the only one whose
-    value the bounds already decide. The CI drift gate on Linux is the final
-    arbiter.
+    finite-difference step. ``memo`` (``_memoized_value_and_gradient``) is one
+    ``_multi_start_minimize`` call's, or one re-solve's shared with its polish;
+    ``None`` for a run that moves a start, whose objective is not the call's.
+
+    The batched jac (#97, widened by D9-01) serves non-uniform bounds
+    (``_bounds_supported_by_batch``): ``_batch_fd_gradient`` replicates
+    scipy's own 2-point ``approx_derivative`` (abs_step=eps, the settings
+    L-BFGS-B passes) per variable, the one-sided bounds rule and the
+    zero-step fallback included, so the iterate path does not move (pinned
+    per variable by tests/features.py::_grad_parity). A fixed variable
+    (lb == ub) gets an exact 0.0 rather than scipy's 0/0 NaN, the only entry
+    that ever differs and one whose value the bounds already decide.
 
     scipy calls the gradient at every trial point, so a supplied jac removes
     96/97 of ALL evaluations, not just of the gradient's own, and the value
@@ -1717,8 +1714,9 @@ def _memoized_value_and_gradient(
 ) -> Callable[..., Any]:
     """The fused L-BFGS-B ``fun``, its answers remembered in ``memo`` if given.
 
-    Serves one ``_multi_start_minimize`` call, where the batched objective,
-    the bounds and ``fd_eps`` are fixed and the objective is pure in ``x``:
+    Serves one ``_multi_start_minimize`` call or ``_resolved_runs`` re-solve
+    and its polish, where the batched objective, the bounds and ``fd_eps``
+    are fixed and the objective is pure in ``x``:
     candidates that share a basin walk L-BFGS-B to points an earlier
     start or polish already evaluated bit-for-bit -- measured on the #1935
     replay's solver, ~4 % of a solve's fused evaluations are exact repeats
diff --git a/custom_components/heatpump_optimizer/pump_arbiter.py b/custom_components/heatpump_optimizer/pump_arbiter.py
index 75d2c5c105..671aaa67e4 100644
--- a/custom_components/heatpump_optimizer/pump_arbiter.py
+++ b/custom_components/heatpump_optimizer/pump_arbiter.py
@@ -367,6 +367,12 @@ class ArbiterInputs:
     draw: Any = None
     #: The outdoor reading the frost hold judges, °C (``frost_hold.outdoor_reading``); ``None`` is none.
     outdoor_c: float | None = None
+    #: ``state.room_temperature`` is measured, not ``coordinator.house_level``'s stand-in.
+    house_measured: bool = True
+
+    def room_c(self) -> float | None:
+        """The room the rails judge, °C; ``None`` is unknown, as a stand-in is (R11-D12-no-indoor-house)."""
+        return getattr(self.state, "room_temperature", None) if self.house_measured else None
 
 
 _NIGHT_SLOTS = tuple(_NIGHT_KEYS)
@@ -1449,22 +1455,19 @@ def _without_block(coord: Any, duty: str | None, now: datetime) -> str | None:
 
 
 def block_cold_lease(inp: ArbiterInputs, now: datetime, room_k: float = 0.0, outdoor_k: float = 0.0) -> bool:
-    """Whether the cold rail would hand space heat back.
-
-    Outdoor below :data:`COLD_RAIL_C` and the room below the plan's
-    temperature for this step — the pair :func:`_leased` consults, without
-    the lease timer. An unknown room or plan while it is that cold counts,
-    so a block cannot keep space heat off on a missing reading. The ``_k``
-    margins raise both: the resume test of ``boost.hold_off``.
-    """
+    """Whether the cold rail would hand space heat back: outdoor below :data:`COLD_RAIL_C`
+    and :func:`_below_plan`, without :func:`_leased`'s timer, so a block cannot keep space heat off on a missing reading.
+    The ``_k`` margins raise both: the resume test of ``boost.hold_off``."""
     outdoor = getattr(inp.state, "outdoor_temperature", None)
     if outdoor is None or float(outdoor) >= COLD_RAIL_C + outdoor_k:
         return False
-    room = getattr(inp.state, "room_temperature", None)
-    planned = _planned_room(None if inp.plan_stale else inp.plan, now)
-    if room is None or planned is None:
-        return True
-    return float(room) < float(planned) + room_k
+    return _below_plan(inp, None if inp.plan_stale else inp.plan, now, room_k)
+
+
+def _below_plan(inp: ArbiterInputs, plan: Any, now: datetime, room_k: float = 0.0) -> bool:
+    """The room under ``plan``'s set-point plus ``room_k`` for this step; an unknown room or plan counts as under."""
+    room, planned = inp.room_c(), _planned_room(plan, now)
+    return room is None or planned is None or float(room) < float(planned) + room_k
 
 
 def ran_kw(inp: ArbiterInputs) -> float:
@@ -1493,10 +1496,7 @@ def _leased(inp: ArbiterInputs, held: ArbiterState, duty: str | None, now: datet
     cap = COLD_LEASE_MINUTES if cold else LEASE_MINUTES
     if now - held.dhw_since <= timedelta(minutes=cap):
         return duty
-    room = getattr(inp.state, "room_temperature", None)
-    planned = _planned_room(inp.plan, now)
-    warm = room is not None and planned is not None and float(room) >= float(planned)
-    return duty if warm else None
+    return None if _below_plan(inp, inp.plan, now) else duty
 
 
 def _differs(slot: str, observed: Any, value: Any) -> bool:
@@ -1695,7 +1695,7 @@ def _report_write(
     duty_ledger.note_write(held, now, slot, str(_slot_entity(inp.config, slot)), mode, reason)
     target = pump_mode.SINGLE_DUTY.get(mode)
     if command is not None and target is not None and inp.plan is not None:
-        room, tank = getattr(inp.state, "room_temperature", None), getattr(inp.state, "dhw_temperature", None)
+        room, tank = inp.room_c(), getattr(inp.state, "dhw_temperature", None)  # a stand-in house is no demand
         planned = _planned_room(inp.plan, now)
         context = replace(
             context,
diff --git a/custom_components/heatpump_optimizer/rooms.py b/custom_components/heatpump_optimizer/rooms.py
index 1720a019e7..2e30341f1d 100644
--- a/custom_components/heatpump_optimizer/rooms.py
+++ b/custom_components/heatpump_optimizer/rooms.py
@@ -10,8 +10,8 @@ Phase 2 adds the floor lift: a room short of its own target raises the
 solve's comfort floor, through the margin array the solver already takes, by
 no more than the house's own band (:func:`resolve`, :func:`floor_limits`).
 
-Module state: two per-coordinator side tables, the last cycle's readings and
-the lift the last solve was given, ``boost.py``'s ``WeakKeyDictionary``
+Module state: three per-coordinator side tables, the last cycle's readings,
+whether the list was whole at the fabric baseline, and the lift the last solve was given, ``boost.py``'s ``WeakKeyDictionary``
 pattern, so the coordinator gains no attribute. A room reading never enters ``InputHealth``: one dead thermostat
 among twenty is this list's to report, as a dropped room, and never an input
 problem or a stale input.
@@ -91,6 +91,26 @@ def summarize(readings: Sequence[RoomReading]) -> RoomSummary | None:
     )
 
 
+def house_c(readings: Sequence[RoomReading], two_zone: bool, fallback_c: float) -> float:
+    """The house's temperature where no indoor thermometer reads, degC
+    (R11-D12-no-indoor-house).
+
+    The summary's mean. Under the quorum, with no list, or on a two-zone
+    model, ``fallback_c``: the previous plan's own value for now (as a tank
+    without a probe is seeded), else the value held. A two-zone house is its
+    upper floor, and the list does not say which floor a room is on
+    (:func:`gate`'s ``two_zone``).
+    """
+    measured = measured_c(readings, two_zone)
+    return fallback_c if measured is None else measured
+
+
+def measured_c(readings: Sequence[RoomReading], two_zone: bool) -> float | None:
+    """The summary's mean, degC; None under the quorum, with no list, or on a two-zone model."""
+    summary = None if two_zone else summarize(readings)
+    return None if summary is None else summary.mean_c
+
+
 _READINGS: WeakKeyDictionary[Any, tuple[RoomReading, ...]] = WeakKeyDictionary()
 
 
@@ -104,6 +124,39 @@ def readings_of(owner: Any) -> tuple[RoomReading, ...]:
     return _READINGS.get(owner, ())
 
 
+def whole_c(readings: Sequence[RoomReading], two_zone: bool) -> float | None:
+    """The whole list's mean, degC: the learners' evidence where no indoor
+    thermometer reads (R11-D12-no-indoor-learners). None with no list, on a
+    two-zone model (:func:`house_c`), or while any room is unusable: a mean
+    over the rooms that read moves when one drops out, with no heat behind it."""
+    temps = [usable_c(r) for r in readings]
+    if two_zone or not temps or None in temps:
+        return None
+    return sum(t for t in temps if t is not None) / len(temps)
+
+
+#: Per owner, whether the list was whole at the open interval's baseline and
+#: at the one after it, which :func:`advance` moves beside the fabric baseline.
+_WHOLE: WeakKeyDictionary[Any, tuple[bool, bool]] = WeakKeyDictionary()
+
+
+def advance(owner: Any, two_zone: bool) -> None:
+    """Move ``owner``'s baseline bit with its fabric baseline: the interval
+    now closing opened at the previous bit. The first, with no baseline before
+    it, opens at this one: nothing replays from no baseline."""
+    now = whole_c(readings_of(owner), two_zone) is not None
+    _WHOLE[owner] = (_WHOLE.get(owner, (now, now))[1], now)
+
+
+def whole_since(owner: Any, two_zone: bool) -> bool | None:
+    """Whether ``owner``'s list is whole now and was at the closing
+    interval's opening; None where it cannot be (no list, two-zone)."""
+    readings = readings_of(owner)
+    if two_zone or not readings:
+        return None
+    return whole_c(readings, two_zone) is not None and _WHOLE.get(owner, (True, True))[0]
+
+
 def published(readings: Sequence[RoomReading], lift: HeldLift | None = None) -> RoomsView:
     """The payload's ``rooms`` block; no key at all with no list, so an
     install that configures none publishes exactly what it did before.
diff --git a/custom_components/heatpump_optimizer/sensor.py b/custom_components/heatpump_optimizer/sensor.py
index cd334fe61f..9e0e75a467 100644
--- a/custom_components/heatpump_optimizer/sensor.py
+++ b/custom_components/heatpump_optimizer/sensor.py
@@ -711,10 +711,10 @@ class CurrentCOPSensor(HeatPumpOptimizerSensorBase):
 class IndoorTempSensor(_PayloadNumberMixin, _MeasuredTemperatureMixin, HeatPumpOptimizerSensorBase):
     """Indoor temperature — unavailable while the thermometer does not read.
 
-    The coordinator still writes ``ThermalState.room_temperature``'s 21.0 °C
-    constructor default into the payload when no indoor entity is configured
-    (A3(e)). Publishing that number as an available temperature sensor is
-    indistinguishable from a room that really is at 21.0 °C. Availability
+    Without the reading the coordinator writes ``coordinator.house_level``'s
+    stand-in into the payload -- the room list's mean, the plan's own
+    trajectory or ``ThermalState``'s 21.0 °C default (A3(e)) -- which is not
+    this thermometer's reading, so it is not published as one. Availability
     follows the same ``reading_ok`` key as the upper-floor sensor: both are
     the indoor thermometer.
     """
@@ -1073,8 +1073,8 @@ class UpperFloorTempSensor(_PayloadNumberMixin, _MeasuredTemperatureMixin, HeatP
     """The upper zone's temperature — which is the indoor thermometer.
 
     There is no separate upper-floor input. The coordinator sets
-    ``upper_floor_temperature = indoor.value`` in the same branch that sets
-    ``room_temperature``, on the integration's stated two-zone convention
+    ``upper_floor_temperature`` to the value it sets ``room_temperature`` to
+    (``coordinator.house_level``), on the integration's stated two-zone convention
     that the indoor sensor is the upper floor, and no ``UPPER_FLOOR_TEMP``
     configuration key exists anywhere in the package. So this entity has
     always published, to the last decimal, the value Indoor Temperature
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
diff --git a/custom_components/heatpump_optimizer/store.py b/custom_components/heatpump_optimizer/store.py
index 7a19d00c1e..cd204c1bc5 100644
--- a/custom_components/heatpump_optimizer/store.py
+++ b/custom_components/heatpump_optimizer/store.py
@@ -68,14 +68,14 @@ _LOGGER = logging.getLogger(__name__)
 _StorePayload = TypeVar("_StorePayload", bound=Mapping[str, Any] | Sequence[Any])
 
 #: Home Assistant's refusal of a downgrade, raised before the migration hook,
-#: exists from 2026.3 only; the 2025.2.0 floor has no such class and hands a
+#: exists from 2026.3 only; the floor hacs.json declares has no such class and hands a
 #: newer document to the hook instead, which surfaces it there. Imported only
 #: where it exists: an unguarded import fails every store, and the
 #: integration, on the floor (#1869). Empty, ``except`` catches nothing.
 _DOWNGRADE: tuple[type[Exception], ...] = ()
 try:
     from homeassistant.helpers.storage import UnsupportedStorageVersionError
-except ImportError:  # the 2025.2.0 floor
+except ImportError:  # the declared floor
     pass
 else:
     _DOWNGRADE = (UnsupportedStorageVersionError,)
@@ -306,6 +306,7 @@ _RESTATED = "ledger.restate_total re-derives them from the receipt's own lines o
 #: module, so the ceiling is a literal, held equal to its own by Arm 6.
 _DHW_INTENSITY = Domain("real", 0.0, 3.5, whole=_PROFILE)
 
+_WRITTEN = "an unreadable value or time drops the slot's (value, at) pair"
 _DRAW_KEY = "the configuration keys the record: unreadable, the samples and the latch are dropped with it"
 #: ``DrawRange.from_dict`` keeps a record and drops an unreadable row: one
 #: sample (drawn, asked) or one ceiling reading (drawn, when) is read whole,
@@ -549,7 +550,10 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
         "open_date": _DAY0, "open_kwh": _Z,
     },
     "dhw_legionella": {
-        "last_cycle": _AT0, "last_attempt": _AT0, "last_attempt_peak": _R,
+        # The attempt and its peak are one record: the peak is read only
+        # beside a readable attempt (``DhwLegionella.async_load``).
+        "last_cycle": _AT0, "last_attempt_peak": _R,
+        "last_attempt": _AT0._replace(whole="an unreadable attempt drops its peak with it"),
         "disinfection_owned/#": _TEXT, "disinfection_latched": _FLAG,
     },
     "boost": {
@@ -575,15 +579,19 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
     },
     "away": {"active": _FLAG, "return_time": _AT0, "migrated_helpers": _FLAG},
     "pump_duty": {
-        "written/mode/0": _TEXT, "written/dhw_setpoint/0": _R, "written/space_setpoint/0": _R,
+        # Each written slot is one (value, at) record: ``load_record`` keeps
+        # the pair whole or drops it, a value without its time being no write.
+        "written/mode/0": _TEXT._replace(whole=_WRITTEN),
+        "written/dhw_setpoint/0": _R._replace(whole=_WRITTEN),
+        "written/space_setpoint/0": _R._replace(whole=_WRITTEN),
         # The silent switch (#1911) and the GCHV night-mode registers (#1913)
         # are held slots on the same record (``arbiter_record.writable``).
-        "written/silent/0": _FLAG,
+        "written/silent/0": _FLAG._replace(whole=_WRITTEN),
         # A loop move's dropped space write (``pump_arbiter._note_sent``).
         "dropped/space_setpoint": _R,
-        **{f"written/night_{e}_hour/0": Domain("int", 0, 23) for e in ("start", "end")},
-        **{f"written/night_{e}_minute/0": Domain("int", 0, 59) for e in ("start", "end")},
-        **{f"written/{k}/1": _AT for k in (
+        **{f"written/night_{e}_hour/0": Domain("int", 0, 23, whole=_WRITTEN) for e in ("start", "end")},
+        **{f"written/night_{e}_minute/0": Domain("int", 0, 59, whole=_WRITTEN) for e in ("start", "end")},
+        **{f"written/{k}/1": _AT._replace(whole=_WRITTEN) for k in (
             "mode", "dhw_setpoint", "space_setpoint", "silent",
             "night_start_hour", "night_start_minute", "night_end_hour", "night_end_minute",
         )},
@@ -961,7 +969,7 @@ class QuarantiningStore(Store[_StorePayload]):
         the base hook's own answer, so the document is not re-saved unmigrated
         and a minor-only mismatch is read as stored, as Home Assistant does.
         """
-        # The 2025.2.0 floor hands a downgrade here rather than refusing it.
+        # The declared floor hands a downgrade here rather than refusing it.
         if old_major_version > self._major:
             _NEWER_ON_DISK.add(self._store_key)
         if old_major_version != self._major:
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index af16138ad0..198b235f66 100644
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
@@ -940,7 +943,7 @@
               "external_heat_detection_enabled": "Spots the tanks warming up when the heat pump is not running. While that is happening, planned electric hot water is held back — paying to heat water that is already being heated for free is the most expensive mistake available.",
               "external_heat_entity": "If you have a flue thermostat or a stove switch, use it. It is trusted over the automatic detection in both directions — it can say a fire is lit, and it can say one is not. A switch or a helper toggle stays trusted until you change it. A flue probe reporting a temperature is trusted for an hour after it last reported: a probe stuck reading hot on a flat battery would otherwise hold heating back indefinitely.",
               "external_heat_min_rise": "Raise this if normal operation triggers it. Missing a fire costs one unnecessary heating cycle; wrongly assuming one can leave you without hot water.",
-              "valve_outlet_temp_entity": "Temperature of the blended flow leaving the valve that mixes wood and heat-pump water. With the tank sensors it tells the plan how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing.",
+              "valve_outlet_temp_entity": "Temperature of the blended flow leaving the valve that mixes wood and heat-pump water. With the tank sensors it tells the plan how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing. Without the two-tank model the heat-pump side of that mix comes from the buffer tank temperature sensor: if it is not set, a fire earns no credit unless a combi tank's hot water probe reads.",
               "wood_furnace_efficiency": "Share of the wood's energy that reaches the tank, percent.",
               "wood_lighting_lead_minutes": "How long before a window where wood beats the heat pump to light the furnace, so it is past its warm-up and charging the tank as the window opens. Sets the lighting window on the Wood Cheaper Than Heat Pump sensor.",
               "wood_furnace_enabled": "Off hides the wood probes, detection and fuel price; stored values are kept. A lone 500 L tank volume does not turn this on.",
@@ -2617,6 +2620,10 @@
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
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index 3b785bbcef..e1fb9cb029 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -1607,12 +1607,13 @@ def levels_clamped(config: Any) -> bool:
 UNMETERED_POWER_FREEZE = "unmetered_power"
 
 #: Freeze reason when the house-heat-loss learner has no observed room
-#: (#2508): the indoor temperature entity is not configured, so
-#: ``ThermalState.room_temperature`` is still its 21.0 C constructor default.
+#: (#2508): the indoor temperature entity is not configured.
 INDOOR_UNCONFIGURED_FREEZE = f"not_configured:{const.CONF_INDOOR_TEMP_ENTITY}"
+#: ... and, with a room list, while a room is unusable at either end of the interval.
+ROOMS_PARTIAL_FREEZE = "rooms_partial"
 
 
-def learner_room_unread(config: Any) -> str | None:
+def learner_room_unread(config: Any, rooms_whole: bool | None = None) -> str | None:
     """The house-learner freeze when no indoor temperature entity is configured.
 
     ``_learning_frozen`` passes an unconfigured slot on purpose, and must: an
@@ -1620,25 +1621,22 @@ def learner_room_unread(config: Any) -> str | None:
     and the slots it protects there (power, outdoor, thermal power) are
     regressors the replay can do without. The house heat-loss learner's
     observed variable IS the room, so its absence removes the measurement
-    rather than one term of it -- ``_update_current_state`` writes
-    ``room_temperature`` only under ``if indoor.ok``, leaving the constructor
-    default to be replayed and compared as if it had been read. A configured
-    slot is left to ``_learning_frozen``, which freezes on any unusable
-    reading of it.
+    rather than one term of it, bar ``rooms_whole`` (``rooms.whole_since``:
+    the list's whole mean, ``room_temperature``, at both ends of the interval;
+    None with no list, two-zone, or a caller not reading it, ``sysid``). A
+    configured slot is left to ``_learning_frozen``, which freezes on any
+    unusable reading of it.
 
     ``None`` is "no configuration to inspect", not "empty configuration": a
     caller that cannot see the entry answers ``None`` rather than inventing a
     freeze, so a host modelling only the fields a seam reads (the sysid
     harness) is not silently frozen.
     """
-    if config is None:
+    if config is None or (config or {}).get(const.CONF_INDOOR_TEMP_ENTITY):
         return None
-    cfg = config or {}
-    return (
-        INDOOR_UNCONFIGURED_FREEZE
-        if not cfg.get(const.CONF_INDOOR_TEMP_ENTITY)
-        else None
-    )
+    if rooms_whole is None:
+        return INDOOR_UNCONFIGURED_FREEZE
+    return None if rooms_whole else ROOMS_PARTIAL_FREEZE
 
 
 def learner_unmetered(config: Any) -> str | None:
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
index ef99d4649f..232557e5f0 100644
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
@@ -940,7 +943,7 @@
               "external_heat_detection_enabled": "Erkennt, wenn sich die Speicher erwärmen, während die Wärmepumpe nicht läuft. Solange das geschieht, wird geplantes elektrisches Warmwasser zurückgehalten – dafür zu bezahlen, Wasser zu erhitzen, das schon kostenlos erhitzt wird, wäre der teuerste mögliche Fehler.",
               "external_heat_entity": "Wenn du einen Abgasthermostat oder einen Ofenschalter hast, verwende ihn. Ihm wird mehr vertraut als der automatischen Erkennung, in beide Richtungen – er kann sagen, dass ein Feuer brennt, und auch, dass keines brennt. Einem Schalter oder Helfer-Umschalter wird vertraut, bis du ihn änderst. Einem Abgasfühler, der eine Temperatur meldet, wird eine Stunde nach seiner letzten Meldung vertraut: Ein Fühler, der mit leerer Batterie heiß anzeigt, würde die Heizung sonst unbegrenzt zurückhalten.",
               "external_heat_min_rise": "Erhöhe den Wert, wenn der Normalbetrieb ihn auslöst. Ein verpasstes Feuer kostet einen unnötigen Heizzyklus; fälschlich eines anzunehmen kann dich ohne Warmwasser lassen.",
-              "valve_outlet_temp_entity": "Temperatur des gemischten Vorlaufs, der das Ventil verlässt, das Holz- und Wärmepumpenwasser mischt. Zusammen mit den Speichersensoren sagt sie dem Plan, wie viel der Heizung ein Feuer gerade abdeckt, sodass die elektrische Heizung um genau diesen Anteil zurückfahren kann, statt ganz oder gar nicht.",
+              "valve_outlet_temp_entity": "Temperatur des gemischten Vorlaufs, der das Ventil verlässt, das Holz- und Wärmepumpenwasser mischt. Zusammen mit den Speichersensoren sagt sie dem Plan, wie viel der Heizung ein Feuer gerade abdeckt, sodass die elektrische Heizung um genau diesen Anteil zurückfahren kann, statt ganz oder gar nicht. Ohne Zwei-Speicher-Modell kommt die Wärmepumpenseite dieser Mischung vom Temperaturfühler des Pufferspeichers: fehlt er, rechnet der Plan einem Feuer nichts an, außer der Warmwasserfühler eines Kombispeichers liefert einen Wert.",
               "wood_furnace_efficiency": "Anteil der Holzenergie, der den Speicher erreicht, in Prozent.",
               "wood_lighting_lead_minutes": "Wie lange vor einem Zeitfenster, in dem Holz günstiger als die Wärmepumpe ist, der Kessel angefeuert wird, damit er die Anlaufphase hinter sich hat und den Speicher lädt, wenn das Fenster beginnt. Legt das Anfeuerfenster am Sensor „Holz günstiger als Wärmepumpe“ fest.",
               "wood_furnace_enabled": "Aus blendet die Holzfühler, die Erkennung und den Brennstoffpreis aus; gespeicherte Werte bleiben erhalten. Ein einzelnes Speichervolumen von 500 l schaltet dies nicht ein.",
@@ -2617,6 +2620,10 @@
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
index af16138ad0..198b235f66 100644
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
@@ -940,7 +943,7 @@
               "external_heat_detection_enabled": "Spots the tanks warming up when the heat pump is not running. While that is happening, planned electric hot water is held back — paying to heat water that is already being heated for free is the most expensive mistake available.",
               "external_heat_entity": "If you have a flue thermostat or a stove switch, use it. It is trusted over the automatic detection in both directions — it can say a fire is lit, and it can say one is not. A switch or a helper toggle stays trusted until you change it. A flue probe reporting a temperature is trusted for an hour after it last reported: a probe stuck reading hot on a flat battery would otherwise hold heating back indefinitely.",
               "external_heat_min_rise": "Raise this if normal operation triggers it. Missing a fire costs one unnecessary heating cycle; wrongly assuming one can leave you without hot water.",
-              "valve_outlet_temp_entity": "Temperature of the blended flow leaving the valve that mixes wood and heat-pump water. With the tank sensors it tells the plan how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing.",
+              "valve_outlet_temp_entity": "Temperature of the blended flow leaving the valve that mixes wood and heat-pump water. With the tank sensors it tells the plan how much of the heating a fire is covering right now, so electric heat can stand down by that much instead of all-or-nothing. Without the two-tank model the heat-pump side of that mix comes from the buffer tank temperature sensor: if it is not set, a fire earns no credit unless a combi tank's hot water probe reads.",
               "wood_furnace_efficiency": "Share of the wood's energy that reaches the tank, percent.",
               "wood_lighting_lead_minutes": "How long before a window where wood beats the heat pump to light the furnace, so it is past its warm-up and charging the tank as the window opens. Sets the lighting window on the Wood Cheaper Than Heat Pump sensor.",
               "wood_furnace_enabled": "Off hides the wood probes, detection and fuel price; stored values are kept. A lone 500 L tank volume does not turn this on.",
@@ -2617,6 +2620,10 @@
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
index 1a38ee2db4..a6505795c1 100644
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
@@ -940,7 +943,7 @@
               "external_heat_detection_enabled": "Upptäcker att tankarna blir varmare utan att värmepumpen går. Under tiden hålls planerad eldriven varmvattenberedning tillbaka — att betala för att värma vatten som redan värms gratis är det dyraste misstag som finns.",
               "external_heat_entity": "Har du en rökgastermostat eller en brytare på pannan, använd den. Den litas på framför den automatiska upptäckten åt båda hållen — den kan säga att en eld brinner, och den kan säga att den inte gör det. En brytare eller ett hjälpobjekt litas på tills du ändrar det. En rökgasgivare som rapporterar en temperatur litas på i en timme efter sin senaste rapport: en givare som fastnat på ett högt värde med tomt batteri skulle annars hålla tillbaka värmen i all evighet.",
               "external_heat_min_rise": "Höj om normal drift utlöser den. Att missa en brasa kostar en onödig uppvärmningscykel; att felaktigt anta en kan lämna dig utan varmvatten.",
-              "valve_outlet_temp_entity": "Temperaturen på det blandade flödet som lämnar ventilen som blandar ved- och värmepumpsvatten. Tillsammans med tankgivarna talar den om hur stor del av uppvärmningen en brasa täcker just nu, så att elvärmen kan stå tillbaka lika mycket i stället för allt eller inget.",
+              "valve_outlet_temp_entity": "Temperaturen på det blandade flödet som lämnar ventilen som blandar ved- och värmepumpsvatten. Tillsammans med tankgivarna talar den om hur stor del av uppvärmningen en brasa täcker just nu, så att elvärmen kan stå tillbaka lika mycket i stället för allt eller inget. Utan tvåtanksmodellen läses blandningens värmepumpssida från buffertankens temperaturgivare: saknas den ger en brasa ingen avräkning, om inte en kombitanks varmvattengivare ger ett värde.",
               "wood_furnace_efficiency": "Andel av vedens energi som når tanken, i procent.",
               "wood_lighting_lead_minutes": "Hur långt innan ett fönster där ved är billigare än värmepumpen pannan ska tändas, så att den är förbi uppeldningen och laddar tanken när fönstret börjar. Styr tändfönstret på sensorn Ved billigare än värmepump.",
               "wood_furnace_enabled": "Av döljer vedgivare, detektering och bränslepris; sparade värden ligger kvar. En ensam volym på 500 L slår inte på detta.",
@@ -2617,6 +2620,10 @@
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
index 89573fa393..3d466519dc 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -11,7 +11,7 @@
 
 const CARD_TAG = "heatpump-optimizer-card";
 const EDITOR_TAG = "heatpump-optimizer-card-editor";
-const CARD_VERSION = "10.2.4";
+const CARD_VERSION = "10.2.5";
 
 // Home Assistant's default --primary-color (#03a9f4) is 2.63:1 on a white
 // card — too light for text or for white label text on a filled button.
@@ -86,13 +86,16 @@ const STRINGS = {
     "health.input_away_presence_entity": "Away indicator",
     "health.input_buffer_room_temp_entity": "Buffer room temperature sensor",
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
@@ -507,6 +510,8 @@ const STRINGS = {
     "menu.remove_slot_space": "Remove this heating slot",
     "menu.add_slot_dhw": "Add a hot water slot here",
     "menu.add_slot_space": "Add a heating slot here",
+    "menu.remove_slot_at_dhw": "Remove the hot water slot {start}–{end}",
+    "menu.remove_slot_at_space": "Remove the heating slot {start}–{end}",
     "slots.no_plan_to_pin": "No plan to pin yet.",
     "slots.applying": "Applying…",
     "slots.until_suffix": " until {expiry}",
@@ -972,6 +977,8 @@ const STRINGS = {
     "slots.slot_aria":
       "{lane} {start}–{end}. Press Enter for actions, Delete to remove.",
     "slots.lane_aria": "{lane} lane. Press Enter to add a slot.",
+    "slots.group_aria":
+      "{lane} {times}. Press Enter or Delete to choose a slot.",
 
     // visual config editor
     "editor.title": "Title",
@@ -1024,13 +1031,16 @@ const STRINGS = {
     "health.input_away_presence_entity": "Indikator för bortavaro",
     "health.input_buffer_room_temp_entity": "Temperaturgivare vid ackumulatortanken",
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
@@ -1412,6 +1422,8 @@ const STRINGS = {
     "menu.remove_slot_space": "Ta bort det här värmepasset",
     "menu.add_slot_dhw": "Lägg till ett varmvattenpass här",
     "menu.add_slot_space": "Lägg till ett värmepass här",
+    "menu.remove_slot_at_dhw": "Ta bort varmvattenpasset {start}–{end}",
+    "menu.remove_slot_at_space": "Ta bort värmepasset {start}–{end}",
     "slots.no_plan_to_pin": "Ingen plan att låsa ännu.",
     "slots.applying": "Tillämpar…",
     "slots.until_suffix": " till {expiry}",
@@ -1859,6 +1871,8 @@ const STRINGS = {
       "{lane} {start}–{end}. Tryck Enter för åtgärder, Delete för att " +
       "ta bort.",
     "slots.lane_aria": "Raden {lane}. Tryck Enter för att lägga till ett pass.",
+    "slots.group_aria":
+      "{lane} {times}. Tryck Enter eller Delete för att välja ett pass.",
 
     "editor.title": "Rubrik",
     "editor.space_entity": "Sensor för uppvärmningsplan",
@@ -1910,13 +1924,16 @@ const STRINGS = {
     "health.input_away_presence_entity": "Abwesenheitsanzeige",
     "health.input_buffer_room_temp_entity": "Temperatursensor am Pufferstandort",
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
@@ -2253,6 +2270,8 @@ const STRINGS = {
     "menu.remove_slot_space": "Diesen Heiz-Slot entfernen",
     "menu.add_slot_dhw": "Hier einen Warmwasser-Slot hinzufügen",
     "menu.add_slot_space": "Hier einen Heiz-Slot hinzufügen",
+    "menu.remove_slot_at_dhw": "Warmwasser-Slot {start}–{end} entfernen",
+    "menu.remove_slot_at_space": "Heiz-Slot {start}–{end} entfernen",
     "slots.no_plan_to_pin": "Noch kein Plan zum Fixieren.",
     "slots.applying": "Wird angewendet …",
     "slots.until_suffix": " bis {expiry}",
@@ -2561,6 +2580,7 @@ const STRINGS = {
     "status.manual_open": "Manueller Plan",
     "slots.slot_aria": "{lane} {start}–{end}. Eingabe für Aktionen, Entf zum Entfernen.",
     "slots.lane_aria": "Spur {lane}. Eingabe drücken, um einen Slot hinzuzufügen.",
+    "slots.group_aria": "{lane} {times}. Eingabe oder Entf, um einen Slot zu wählen.",
     "editor.title": "Titel",
     "editor.space_entity": "Plan-Sensor Raumheizung",
     "editor.dhw_entity": "Plan-Sensor Warmwasser",
@@ -3041,8 +3061,7 @@ const LANE_EDGE_GRAB_COARSE = 16;
  * index. */
 function slotHitExtents(drawn, plotL, plotR, minTarget, grows) {
   const out = drawn.map((d) => ({ left: d.x1, right: d.x2 }));
-  const order = drawn.map((d, i) => i).filter((i) => drawn[i].shown)
-    .sort((a, b) => drawn[a].x1 - drawn[b].x1);
+  const order = shownByX(drawn);
   const free = order.map((i) => grows(drawn[i]));
   const t = order.map((i, p) => {
     const d = drawn[i];
@@ -3087,6 +3106,57 @@ function slotHitExtents(drawn, plotL, plotR, minTarget, grows) {
   order.forEach((i, p) => { out[i] = { left: t[p].l, right: t[p].r }; });
   return out;
 }
+
+/** The indexes of a lane's shown runs, left to right. */
+function shownByX(drawn) {
+  return drawn.map((d, i) => i).filter((i) => drawn[i].shown)
+    .sort((a, b) => drawn[a].x1 - drawn[b].x1);
+}
+
+/** The lane's targets, where a slot boxed in under the floor shares one.
+ *
+ * `slotHitExtents` keeps every target off every other slot's ink, so a run
+ * whose space between its neighbours' inks is under `minTarget` cannot reach
+ * it alone (41 px at 375 px, shared_steps). Rather than let a target cover a
+ * foreign ink -- a press on that ink would then act on the wrong slot -- the
+ * run shares one target with a free neighbour, and a press on it asks which.
+ *
+ * One merge per layout: the free target furthest under the floor that has a
+ * free neighbour joins it across the smaller ink gap (ties left), then all
+ * are laid out again, since the merge frees room the others may need. A
+ * locked run never joins. Returns `{left, right, members}` per target, in x
+ * order, `members` the runs' indexes in `drawn`. */
+function slotHitGroups(drawn, plotL, plotR, minTarget, grows) {
+  const items = shownByX(drawn).map((i) =>
+    ({ x1: drawn[i].x1, x2: drawn[i].x2, shown: true, free: !!grows(drawn[i]), members: [i] }));
+  for (;;) {
+    const hits = slotHitExtents(items, plotL, plotR, minTarget, (it) => it.free);
+    const width = (p) => hits[p].right - hits[p].left;
+    const joins = (p) => p >= 0 && p < items.length && items[p].free;
+    let worst = -1;
+    items.forEach((it, p) => {
+      if (!it.free || width(p) >= minTarget - 1e-6) return;
+      if (!joins(p - 1) && !joins(p + 1)) return;
+      if (worst < 0 || width(p) < width(worst)) worst = p;
+    });
+    if (worst < 0) {
+      return items.map((it, p) => ({ left: hits[p].left, right: hits[p].right, members: it.members }));
+    }
+    const gapL = joins(worst - 1) ? items[worst].x1 - items[worst - 1].x2 : Infinity;
+    const gapR = joins(worst + 1) ? items[worst + 1].x1 - items[worst].x2 : Infinity;
+    const q = gapL <= gapR ? worst - 1 : worst;
+    const a = items[q], b = items[q + 1];
+    items.splice(q, 2, { x1: a.x1, x2: b.x2, shown: true, free: true, members: a.members.concat(b.members) });
+  }
+}
+
+/** The runs a pressed lane element routes to: a shared target's members, a
+ * slot's (or its handle's) own index, else `null` -- a press on the lane. */
+function targetMembers(data) {
+  if (data && data.members) return String(data.members).split(" ").map(Number);
+  if (data && data.index !== undefined) return [Number(data.index)];
+  return null;
+}
 const _coarsePointer = () => {
   try {
     return !!(
@@ -3605,15 +3675,20 @@ const PLACE_LABELS = {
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
@@ -4626,7 +4701,7 @@ function setupSvgHtml(topo, ctx) {
     // button that cannot say which step it opens says what it is for,
     // rather than "undefined".
     const page = SETUP_CONFIGURE_PAGE[b.place];
-    b.cfgPage = page ? L(page) : placeLabel(b.place);
+    b.cfgPage = page ? L(page) : placeLabel(b.place, topo);
     const cfgW = inner - 2 * SETUP_CHIP_PAD;
     b.cfgLines = wrapText(b.cfgPage, cfgW, cfgW, 3, 11);
     b.cfgH = SETUP_CHIP_H + SETUP_CHIP_LINE * (b.cfgLines.length - 1);
@@ -4757,7 +4832,7 @@ function setupSvgHtml(topo, ctx) {
   const pipeKb = editing
     ? (edge) =>
         ` tabindex="0" role="button" aria-label="${esc(
-          L("setup.pipe_remove_aria", { label: edgeLabel(edge) })
+          L("setup.pipe_remove_aria", { label: edgeLabel(edge, topo) })
         )}"`
     : () => "";
   // The coil's pipe carries mains water, not heating water, so it is the one
@@ -11083,11 +11158,26 @@ function healthPillHtml(plan) {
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
@@ -11113,7 +11203,7 @@ function healthInputsHtml(plan) {
   const pill = (tone, text) => `<span class="status-pill tone-${tone}">${esc(text)}</span>`;
   // A key the table does not name says "Input" and leads with its entity id.
   const row = (key, entityId, tone, parts, word) => {
-    const label = healthInputLabel(key);
+    const label = healthInputLabel(key, topo);
     return healthRow(` data-health-input="${esc(key)}" data-tone="${tone}"`, label || L("health.input_other"),
       [label ? "" : entityId, ...parts].filter(Boolean).join(" · "), pill(tone, word));
   };
@@ -11121,7 +11211,7 @@ function healthInputsHtml(plan) {
     const word = p.problem === "stale" ? L("health.stale")
       : L(`health.p_${p.problem}`) === `health.p_${p.problem}` ? String(p.problem) : L(`health.p_${p.problem}`);
     const age = Number(p.age_minutes), limit = Number(p.max_age_minutes);
-    return row(p.input, p.entity_id, "warn", [healthInputLabel(p.input) ? p.entity_id : "",
+    return row(p.input, p.entity_id, "warn", [healthInputLabel(p.input, topo) ? p.entity_id : "",
       Number.isFinite(age) && p.age_minutes !== null ? L("health.ago", { age: fmtMinutes(age) }) : L("health.no_age"),
       Number.isFinite(limit) && p.max_age_minutes !== null ? L("health.limit", { limit: fmtMinutes(limit) }) : ""], word);
   });
@@ -12636,8 +12726,9 @@ class LaneEditor {
         shown: !(run.end <= windowStart || run.start >= windowEnd),
       }));
 
-      const hits = slotHitExtents(drawn, plotL, plotR, minTargetX, (d) =>
+      const targets = slotHitGroups(drawn, plotL, plotR, minTargetX, (d) =>
         interactive && !(d.run.end <= lo || d.run.start >= hi));
+      const targetOf = new Map(targets.map((t) => [t.members[0], t]));
 
       drawn.forEach((d, index) => {
         // Zooming can put a run wholly outside the window. Clamping alone would
@@ -12660,23 +12751,33 @@ class LaneEditor {
         // D4-02 (#257): a 15-minute slot on a 24-hour axis is 2.7 px of ink
         // and was its own hit target -- below every target-size minimum
         // there is. The target is therefore grown to `minTargetX` around the
-        // ink, within the lane's partition of empty space (`slotHitExtents`).
-        const { left, right } = hits[index];
-        const hitW = Math.max(1, right - left);
-        const fmtT = (t) =>
-          new Date(t).toLocaleTimeString(ACTIVE_LANG, {
-            hour: "2-digit",
-            minute: "2-digit",
-          });
-        out.push(
-          `<rect class="slot-hit" data-channel="${spec.channel}" data-index="${index}" tabindex="0" role="button" aria-label="${esc(
-            L("slots.slot_aria", {
-              lane: spec.label,
-              start: fmtT(run.start),
-              end: fmtT(run.end),
-            })
-          )}" x="${left}" y="${y}" width="${hitW}" height="${laneH}" rx="2" fill="#fff" fill-opacity="0.001"/>`
-        );
+        // ink, within the lane's partition of empty space, and shared where
+        // that space is under the floor (`slotHitGroups`). A shared target is
+        // emitted at its first member, so every member's handles lie above it.
+        const target = targetOf.get(index);
+        if (target) {
+          const { left, right, members } = target;
+          const hitW = Math.max(1, right - left);
+          const label = members.length > 1
+            ? L("slots.group_aria", {
+                lane: spec.label,
+                times: members.map((m) => {
+                  const r = drawn[m].run;
+                  return `${whyClock(r.start)}–${whyClock(r.end)}`;
+                }).join(", "),
+              })
+            : L("slots.slot_aria", {
+                lane: spec.label,
+                start: whyClock(run.start),
+                end: whyClock(run.end),
+              });
+          const shared = members.length > 1 ? ` data-members="${members.join(" ")}"` : "";
+          out.push(
+            `<rect class="slot-hit" data-channel="${spec.channel}" data-index="${index}"${shared} tabindex="0" role="button" aria-label="${esc(
+              label
+            )}" x="${left}" y="${y}" width="${hitW}" height="${laneH}" rx="2" fill="#fff" fill-opacity="0.001"/>`
+          );
+        }
         // Explicit edge handles: without them a narrow slot is impossible to
         // resize, because the whole rect reads as "move". They stay on the
         // INK's edges, so the margin a widened target adds around a narrow
@@ -12811,15 +12912,20 @@ class LaneEditor {
    *
    * Rendered as plain HTML positioned over the card rather than as SVG, so it
    * is not clipped by the chart and inherits the dialog's font.
+   *
+   * `members` are the runs the pressed target routes to (`targetMembers`):
+   * a press in a grown target's margin is off its ink, so the time alone
+   * would offer Add. A shared target lists one remove row per member;
+   * `null` (the lane) asks what is at `at`.
    */
-  openMenu(channel, at, clientX, clientY, svg, focusMenu) {
+  openMenu(channel, at, clientX, clientY, svg, focusMenu, members = null) {
     const root = this.host.shadowRoot;
     if (!root) return;
     this.closeMenu();
     const runs = this.host.manual.draft()[channel] || [];
-    const index = SlotModel.indexAt(runs, at);
+    const index = members ? members[0] : SlotModel.indexAt(runs, at);
     const [lo] = this.host.manual.bounds();
-    const editable = index >= 0 && runs[index].end > lo;
+    const editable = index >= 0 && !!runs[index] && runs[index].end > lo;
 
     // Anchored to the chart it was opened from: when the card is expanded
     // there are two, and the menu must not land on the wrong one.
@@ -12833,7 +12939,17 @@ class LaneEditor {
     // Whole sentences per channel rather than an interpolated noun: gendered
     // articles and compound nouns make "Remove this {channel} slot" untranslatable.
     const dhw = channel === "dhw";
-    menu.innerHTML = editable
+    const rows = members && members.length > 1
+      ? members.filter((m) => runs[m] && runs[m].end > lo)
+      : [];
+    menu.innerHTML = rows.length
+      ? rows.map((m) => `<button type="button" data-act="remove" data-index="${m}">${esc(
+          L(dhw ? "menu.remove_slot_at_dhw" : "menu.remove_slot_at_space", {
+            start: whyClock(runs[m].start),
+            end: whyClock(runs[m].end),
+          })
+        )}</button>`).join("")
+      : editable
       ? `<button type="button" data-act="remove">${esc(
           L(dhw ? "menu.remove_slot_dhw" : "menu.remove_slot_space")
         )}</button>`
@@ -12843,7 +12959,8 @@ class LaneEditor {
 
     const svgIndex = chartSvgs(this.host.shadowRoot).indexOf(svg);
     menu.addEventListener("click", (ev) => {
-      const act = ((ev.target || {}).dataset || {}).act;
+      const picked = (ev.target || {}).dataset || {};
+      const act = picked.act;
       stop(ev);
       if (act === "add") {
         this.commitRuns(
@@ -12851,7 +12968,8 @@ class LaneEditor {
           SlotModel.add(runs, at, PLAN_STEP_MS, this.host.manual.bounds())
         );
       } else if (act === "remove") {
-        this.commitRuns(channel, SlotModel.remove(runs, index));
+        const which = picked.index === undefined ? index : Number(picked.index);
+        this.commitRuns(channel, SlotModel.remove(runs, which));
       }
       this.closeMenu();
       this.host.render();
@@ -12950,7 +13068,7 @@ class LaneEditor {
       // takes focus is the one sized to be operable (D4-02).
       for (const slot of svg.querySelectorAll(".slot-hit")) {
         const d = slot.dataset || {};
-        if (d.channel === channel && Number(d.index) === Number(index)) {
+        if (d.channel === channel && targetMembers(d).includes(Number(index))) {
           if (focus(slot)) return;
         }
       }
@@ -12981,7 +13099,10 @@ class LaneEditor {
       if (at === null) return;
       const channel = data.channel;
       const runs = this.host.manual.draft()[channel] || [];
-      let index = data.index === undefined ? -1 : Number(data.index);
+      const members = targetMembers(data);
+      // A drag on a shared target takes the member whose ink is nearest.
+      const off = (m) => (runs[m] ? Math.max(0, runs[m].start - at, at - runs[m].end) : Infinity);
+      let index = members ? members.reduce((a, m) => (off(m) < off(a) ? m : a)) : -1;
       if (index < 0) index = SlotModel.indexAt(runs, at);
       // No slot under the press: not draggable, but a press RELEASED here
       // without movement must still open the add-slot menu — on touch it
@@ -12998,6 +13119,7 @@ class LaneEditor {
       this.drag = {
         channel,
         index,
+        members,
         menuOnly,
         edge: data.edge || null,
         from: at,
@@ -13156,7 +13278,8 @@ class LaneEditor {
           const at = timeAtClientX(fresh, drag.lastClientX, geomOfChart(this.host, fresh));
           if (at !== null) {
             this.openMenu(
-              drag.channel, at, drag.lastClientX, drag.lastClientY, fresh
+              drag.channel, at, drag.lastClientX, drag.lastClientY, fresh,
+              false, drag.members
             );
           }
         }
@@ -13170,15 +13293,18 @@ class LaneEditor {
       if (at === null) return;
       if (ev.preventDefault) ev.preventDefault();
       stop(ev);
-      this.openMenu(data.channel, at, ev.clientX, ev.clientY, svg);
+      this.openMenu(
+        data.channel, at, ev.clientX, ev.clientY, svg, false, targetMembers(data)
+      );
     };
 
     // The keyboard equivalent of the pointer gestures, delegated on the svg
     // like everything else here (the rects are rebuilt on every refresh).
     // Enter/Space on a focused slot or lane opens the same menu a
-    // right-click does; Delete removes the focused slot outright. Dragging
-    // has no keyboard form — the menu's add/remove covers the same edits,
-    // just in more steps.
+    // right-click does; Delete removes the focused slot outright, or on a
+    // shared target, where which slot is meant is not known, opens that
+    // menu. Dragging has no keyboard form — the menu's add/remove covers the
+    // same edits, just in more steps.
     const onKeydown = (svg, ev) => {
       const data = (ev.target || {}).dataset || {};
       if (!data.channel) return;
@@ -13197,8 +13323,9 @@ class LaneEditor {
       const index = data.index === undefined ? -1 : Number(data.index);
       const run = index >= 0 ? runs[index] : null;
       const [lo, hi] = this.host.manual.bounds();
+      const members = targetMembers(data);
 
-      if (wantsRemove) {
+      if (wantsRemove && !(members && members.length > 1)) {
         if (run && run.end > lo && run.start < hi) {
           this.commitRuns(channel, SlotModel.remove(runs, index));
           this.host.render();
@@ -13247,7 +13374,7 @@ class LaneEditor {
         clientY =
           rect.top + (laneY / (geom.viewH || VIEW_H)) * (rect.height || 0);
       }
-      this.openMenu(channel, at, clientX, clientY, svg, true);
+      this.openMenu(channel, at, clientX, clientY, svg, true, members);
     };
 
     for (const svg of svgs) {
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
diff --git a/dev/audit/harnesses/r10_seat_selftests_mutants.py b/dev/audit/harnesses/r10_seat_selftests_mutants.py
index 746df5646f..5df40c08da 100644
--- a/dev/audit/harnesses/r10_seat_selftests_mutants.py
+++ b/dev/audit/harnesses/r10_seat_selftests_mutants.py
@@ -71,8 +71,8 @@ MUTANTS = [
     # re-dispatches without moving, and refuses a stub with no pin.
     ("cloud_dispatch-1", "cloud_dispatch.py", "pin=_snapshot(repo_dir, ref, prompt))",
      'pin=_tip(repo_dir, ref) or "0" * 40)'),
-    ("cloud_dispatch-2", "cloud_dispatch.py", 'nonce) + " " + FOOTER_BAN + "\\n"\n            f"Your full brief',
-     'nonce) + "\\n"\n            f"Your full brief'),
+    ("cloud_dispatch-2", "cloud_dispatch.py", "return (_role_block(role) + _seat_line(role, repo, pr, head, topic, nonce)",
+     "return (_seat_line(role, repo, pr, head, topic, nonce)"),
     ("cloud_dispatch-3", "cloud_dispatch.py", "            return parent[0]\n", "            pass\n"),
     ("cloud_dispatch-4", "cloud_dispatch.py", "if publish_ref and not is_head(pin):", "if False:"),
     # r10-flow-design-stages-p2 B: a group's carries reach its PROMPT.md.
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
diff --git a/dev/audit/harnesses/r11_dhw_seeds_sweep.py b/dev/audit/harnesses/r11_dhw_seeds_sweep.py
new file mode 100644
index 0000000000..64d192820d
--- /dev/null
+++ b/dev/audit/harnesses/r11_dhw_seeds_sweep.py
@@ -0,0 +1,143 @@
+#!/usr/bin/env python3
+"""R11-REINTAKE-dhw-seeds (D0-s1-01): the DHW path's space seed set, swept over every DHW cell of round 11's D0-s1.
+
+WHY IT EXISTS. ``HeatPumpOptimizer._solve_space`` anchors the DHW path's
+first space multi-start on the smooth price guess, where the space-only path
+anchors on the reference thermostat's demand. Every candidate seed set of
+PR #4174 (variants B, A, C, D, m-q) was measured with this sweep and none
+both closed the finder's cells and stayed inside main's five-start work, so
+main's set stands. A later change to that seed set runs it at its checkout
+and at its merge base and diffs the two.
+
+  cells    every cell of dev/audit/rounds/round11/D0/s1/cells.py whose arm
+           solves with hot water (dhw-6h, dhw-24h, dhw-48h, twozone-dhw-24h,
+           pinned-dhw-24h, wood-coil, coord_dhw, coord_all_features: 64 cells).
+           Per cell, one ROW line: ncand0, the candidates of the first
+           ``optimizer:_multi_start_minimize`` call; f0, that call's objective
+           at the x it returns; gap0, f0 less race.py's recorded best feasible
+           challenger for that call (out/<cell>.json, baseline 92d38ecb, equal
+           at main 0718b3c629 to every printed digit for the finder's cells);
+           obj, the shipped OptimizationResult.objective_value; cpu, the
+           process seconds of the cell's solve (provisional: shared box).
+  fixtures the golden fixtures env_drift.py names as moved, each solved by
+           tests/golden.py's capture: one OBJ line, the objective_value of
+           every optimize() call the capture makes.
+
+Count key: the shipped objective_value and the first call's objective at the
+x production returns, never an input attribute. Compare two runs with
+``cmp`` (prints per-cell deltas and the up/down/same counts; a delta under
+1e-6 counts as same).
+
+Run:   PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py cells [substring] > head.txt
+       PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py fixtures away_setback,horizon_48h
+       python3 dev/audit/harnesses/r11_dhw_seeds_sweep.py cmp base.txt head.txt
+Null control: the same command at the merge base (git worktree), whose rows
+the head's are diffed against; a DHW-off cell is not in the sweep because
+the DHW-off path's starts are byte-identical (env_drift.py --all).
+Writes nothing.
+"""
+import os
+
+for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
+    os.environ.setdefault(_v, "1")
+
+import json
+import sys
+import time
+from pathlib import Path
+
+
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
+
+ROOT = repo_root(__file__)
+D0S1 = ROOT / "dev/audit/rounds/round11/D0/s1"
+DHW_ARMS = ("dhw-6h", "dhw-24h", "dhw-48h", "twozone-dhw-24h", "pinned-dhw-24h", "wood-coil",
+            "coord_dhw", "coord_all_features")
+
+
+def cells(flt: str) -> None:
+    sys.path[:0] = [str(D0S1)]
+    import cells as cellmod
+    import race
+
+    for cell in cellmod.cells():
+        if cell.split("/")[2] not in DHW_ARMS or flt not in cell:
+            continue
+        rec = json.loads((D0S1 / "out" / (cell.replace("/", "__") + ".json")).read_text())["calls"][0]
+        t = time.process_time()
+        cap, _, res = race.capture_cell(cell)
+        cpu = time.process_time() - t
+        call = cap.calls[0]
+        f0 = race.fval(call, call["x"])
+        gap = f0 - rec["f_best"] if "f_best" in rec else float("nan")
+        print(f"ROW {cell} ncand0={len(call['candidates'])} f0={f0:.6f} gap0={gap:.6f} "
+              f"obj={res.objective_value:.6f} cpu={cpu:.1f}", flush=True)
+
+
+def fixtures(names: str) -> None:
+    sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "custom_components")]
+    import golden
+    from heatpump_optimizer import optimizer as om
+
+    seen = []
+    orig = om.HeatPumpOptimizer.optimize
+
+    def rec(self, *a, **k):
+        r = orig(self, *a, **k)
+        seen.append(r)
+        return r
+
+    om.HeatPumpOptimizer.optimize = rec
+    for name in names.split(","):
+        seen.clear()
+        golden.capture(name, golden.SCENARIOS[name])
+        print(f"OBJ {name} " + " ".join(f"{r.objective_value:.6f}" for r in seen), flush=True)
+
+
+def load(path: str) -> dict[str, dict[str, str]]:
+    out = {}
+    for line in Path(path).read_text().splitlines():
+        if line.startswith("ROW "):
+            parts = line.split()
+            out[parts[1]] = dict(x.split("=", 1) for x in parts[2:])
+    return out
+
+
+def cmp(base: str, head: str) -> None:
+    a, b = load(base), load(head)
+    rows = [(k, float(a[k]["obj"]), float(b[k]["obj"]), float(a[k]["cpu"]), float(b[k]["cpu"]))
+            for k in a if k in b]
+    for k, o0, o1, _, _ in rows:
+        print(f"{k:55s} n {a[k]['ncand0']}->{b[k]['ncand0']} gap0 {float(a[k]['gap0']):+.4f}->"
+              f"{float(b[k]['gap0']):+.4f} obj {o0:.4f}->{o1:.4f} d={o1 - o0:+.4f}")
+    d = [o1 - o0 for _, o0, o1, _, _ in rows]
+    print(f"RESULT cells={len(d)} count")
+    print(f"RESULT obj_down={sum(x < -1e-6 for x in d)} count")
+    print(f"RESULT obj_up={sum(x > 1e-6 for x in d)} count")
+    print(f"RESULT obj_same={sum(abs(x) <= 1e-6 for x in d)} count")
+    print(f"RESULT sum_dobj={sum(d):+.4f} objective")
+    print(f"RESULT cpu_base={sum(r[3] for r in rows):.1f} s provisional")
+    print(f"RESULT cpu_head={sum(r[4] for r in rows):.1f} s provisional")
+
+
+if __name__ == "__main__":
+    mode = sys.argv[1] if len(sys.argv) > 1 else "cells"
+    if mode == "cells":
+        cells(sys.argv[2] if len(sys.argv) > 2 else "")
+    elif mode == "fixtures":
+        fixtures(sys.argv[2])
+    elif mode == "cmp":
+        cmp(sys.argv[2], sys.argv[3])
+    else:
+        sys.exit(f"unknown mode {mode}")
diff --git a/dev/audit/harnesses/r11_no_indoor_learners.py b/dev/audit/harnesses/r11_no_indoor_learners.py
new file mode 100644
index 0000000000..bac52b56f3
--- /dev/null
+++ b/dev/audit/harnesses/r11_no_indoor_learners.py
@@ -0,0 +1,157 @@
+"""R11-D12-no-indoor-learners: what the learners take as evidence with no indoor sensor.
+
+    PYTHONPATH=tests/hastub:tests:. python3 dev/audit/harnesses/r11_no_indoor_learners.py
+
+Part 1 is the designer's probe (design/r11-d12-no-indoor-learners ec9e6994aa,
+design.md Appendix, revisions 1 and 2), over the real ``rooms``, the house
+learner's fold and residual guard, ``AccuracyTracker`` and ``SnapshotRing``.
+It measures candidate rules, not the tree, so it reads alike at both ends:
+H = ``rooms.house_c`` (half quorum), F = the whole list usable, else no
+evidence, P = the plan stand-in.
+
+Part 2 is the companion applying the tree's own rule to the probe's list
+cases: a live coordinator with no indoor entity, one 0.5 h dark interval whose
+list read the case's opening set at its baseline and its closing set now, the
+rooms 21 C about the probe's offsets, 0.1 K cooler at the close, the house the
+list's ``house_c`` mean at each end (17 C at the stand-in's fallback). Per
+case: house heat-loss folds, the freeze recorded, a curve day recorded, the
+one-step sample's measured temperature, a lead promise scored. The indoor
+install is the null control. At the merge base every no-indoor case learns
+nothing (not_configured); at the head a whole list learns and every other
+case reads rooms_partial.
+"""
+from __future__ import annotations
+
+import asyncio
+from dataclasses import replace
+from datetime import datetime, timedelta, timezone
+
+from harness import FakeEntry, FakeHass
+from homeassistant.util import dt as dt_util
+
+from custom_components.heatpump_optimizer import coordinator as cm
+from custom_components.heatpump_optimizer import rooms
+from custom_components.heatpump_optimizer.accuracy import AccuracySample, AccuracyTracker
+from custom_components.heatpump_optimizer.coordinator import HOUSE_LOSS_MAX_RESIDUAL, _loss_residual_rejected
+from custom_components.heatpump_optimizer.curve_learning import worst_zone_margin_k
+from custom_components.heatpump_optimizer.fabric_learning import HOUSE_LOSS_MAX_STEP, fold_house_heat_loss
+from custom_components.heatpump_optimizer.snapshots import SnapshotRing
+from custom_components.heatpump_optimizer.thermal_model import ThermalParameters, ThermalState
+
+
+def room_list(n, read, offsets, shift=0.0):
+    return [rooms.RoomReading(f"sensor.r{i}", 20.0 + shift + offsets[i],
+                              problem=None if i in read else "unavailable") for i in range(n)]
+
+
+def full(readings):
+    s = rooms.summarize(readings)
+    return None if s is None or s.valid_count != len(readings) else s.mean_c
+
+
+def rule(name, readings, plan_c):
+    if name == "H":
+        return rooms.house_c(readings, False, plan_c)
+    if name == "F":
+        return full(readings)
+    return plan_c
+
+
+p = ThermalParameters()
+DT, DTH = 15.0, 0.5
+offs20 = [-1.5 + 3.0 * i / 19 for i in range(20)]
+CASES = {  # name: (n, read at interval start, read at end, offsets)
+    "one room, read": (1, {0}, {0}, [0.0]),
+    "one room, unread (no quorum)": (1, set(), set(), [0.0]),
+    "20 rooms, all read": (20, set(range(20)), set(range(20)), offs20),
+    "20 rooms, 11 read, same set": (20, set(range(9, 20)), set(range(9, 20)), offs20),
+    "20 rooms, all read then 19 (coldest drops)": (20, set(range(0, 20)), set(range(1, 20)), offs20),
+    "20 rooms, 9 read (no quorum)": (20, set(range(11, 20)), set(range(11, 20)), offs20),
+    "2 rooms, 1 read (quorum, flips)": (2, {0}, {1}, [-1.0, 1.0]),
+}
+print("== part 1: the designer's probe (candidate rules)")
+print(f"HOUSE_LOSS_MAX_RESIDUAL={HOUSE_LOSS_MAX_RESIDUAL} HOUSE_LOSS_MAX_STEP={HOUSE_LOSS_MAX_STEP}")
+print("case | rule | residual K | rejected | scale after one fold from 1.0")
+for truth in (0.0, -0.3):
+    print(f"-- the house ends {truth:+.1f} K off the plan's prediction (the learning signal)")
+    for case, (n, r0, r1, offs) in CASES.items():
+        a, b = room_list(n, r0, offs), room_list(n, r1, offs, truth)
+        for name in "HFP":
+            e0, e1 = rule(name, a, 20.0), rule(name, b, 20.0)
+            if e0 is None or e1 is None:
+                print(f"{case} | {name} | none | - | 1.0 (no evidence)")
+                continue
+            res = e1 - e0  # the house exactly as predicted: any residual is the evidence's
+            rej = _loss_residual_rejected(res, "probe")
+            fold = None if rej else fold_house_heat_loss(1.0, p, res, DT, DTH)
+            print(f"{case} | {name} | {res:+.3f} | {rej} | {('%.4f' % fold[1]) if fold else '-'}")
+
+t0 = datetime(2026, 1, 1, tzinfo=timezone.utc)
+print("lead | rule | sigma after 48 scores (true |err| 0.6)")
+for name in "HFP":
+    acc = AccuracyTracker()
+    for k in range(48):
+        when = t0 + timedelta(hours=k)
+        acc.note_lead_prediction(when, 3.0, 21.0)
+        acc.score_lead_predictions(when, {"H": 20.4, "F": 20.4, "P": 21.0}[name], window_hours=0.5)
+    print(f"lead | {name} | {acc.sigma(3.0):.3f}")
+print("curve | rule | margin K (floor 20.0)")
+for name, v in (("indoor (null control)", 20.2), ("H/F rooms mean", 20.2), ("P plan stand-in", 20.5)):
+    print(f"curve | {name} | {worst_zone_margin_k((v, v, v), 20.0):+.2f}")
+print("drift | rule | bias | alarm day | rollback justified | trust")
+for name, actual in (("today (None)", None), ("F rooms mean", 20.4), ("P plan stand-in", 21.0)):
+    acc, ring, day_alarm = AccuracyTracker(), SnapshotRing(), None
+    for d in range(6):
+        for k in range(48):
+            acc.record(AccuracySample(when=t0 + timedelta(days=d, minutes=30 * k), predicted_power_kw=None,
+                                      actual_power_kw=None, predicted_temp=21.0, actual_temp=actual))
+        if ring.observe_bias(t0 + timedelta(days=d, hours=23), acc.temperature_bias(), True) and ring.alarmed:
+            day_alarm = d + 1
+    print(f"drift | {name} | {acc.temperature_bias()} | {day_alarm} | {ring.auto_rollback_justified} | {acc.trust():.2f}")
+
+# -- part 2: the tree's own rule on the same cases ----------------------------
+T1 = datetime(2026, 2, 1, 3, 0, 0, tzinfo=timezone.utc)  # dark: the house learner replays dark intervals only
+STATE = ThermalState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=20.0,
+                     slab_temperature=27.0, outdoor_temperature=-5.0)
+DATA = {"tibber_token": "x", "weather_entity": "weather.home", "outdoor_temp_entity": "sensor.outdoor",
+        "curve_learning_enabled": True}
+
+
+def at(when, call):
+    dt_util.freeze(when)
+    try:
+        return call()
+    finally:
+        dt_util.freeze(None)
+
+
+def drive(opening, closing, indoor):
+    """One interval of a live coordinator; what each learner took from it."""
+    cfg = dict(DATA, **({"indoor_temp_entity": "sensor.indoor"} if indoor else {}))
+    if closing:
+        cfg["room_temperature_entities"] = [r.entity_id for r in closing]
+    c = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
+    c._current_state = replace(STATE, room_temperature=21.0 if indoor else rooms.house_c(opening, False, 17.0))
+    rooms.record(c, opening)
+    at(T1 - timedelta(hours=0.5), c._close_fabric_interval)
+    rooms.record(c, closing)
+    house = 20.9 if indoor else rooms.house_c(closing, False, 17.0)
+    c._current_state = replace(STATE, room_temperature=house, upper_floor_temperature=house)
+    c._current_action, c._mode = {"power": 2.0}, cm.MODE_AUTO
+    at(T1, lambda: c._track_curve_comfort(T1))
+    c._accuracy.note_lead_prediction(T1, 3.0, house + 0.6)
+    c._pending_prediction = {"when": T1 - timedelta(minutes=30), "predicted_temp": 21.0, "power": 2.0}
+    at(T1, c._record_accuracy)
+    interval = at(T1, c._close_fabric_interval)
+    at(T1, lambda: asyncio.run(c._async_learn_house_heat_loss(interval)))
+    sample = c._accuracy.samples[-1].actual_temp if c._accuracy.samples else None
+    return (c._house_heat_loss_samples, c._learner_freezes.last, c._curve_day_worst is not None,
+            None if sample is None else round(sample, 3), not c._accuracy.lead_pending)
+
+
+print("== part 2: the tree's rule on the same list cases (no indoor entity, house = house_c)")
+print("case | folds | freeze | curve day | sample actual | lead scored")
+print(f"indoor (null control) | {' | '.join(map(str, drive([], [], True)))}")
+for case, (n, r0, r1, offs) in CASES.items():
+    opening, closing = room_list(n, r0, offs, 1.0), room_list(n, r1, offs, 0.9)
+    print(f"{case} | {' | '.join(map(str, drive(opening, closing, False)))}")
diff --git a/dev/audit/harnesses/r11_outside_runs_residue.py b/dev/audit/harnesses/r11_outside_runs_residue.py
new file mode 100644
index 0000000000..61cf0f7940
--- /dev/null
+++ b/dev/audit/harnesses/r11_outside_runs_residue.py
@@ -0,0 +1,215 @@
+"""R11-OUTSIDE-RUNS-RESIDUE: the commit stage's re-solves, and the off-time headroom cut.
+
+    OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub:custom_components:tests:dev/audit/harnesses \\
+        python3 dev/audit/harnesses/r11_outside_runs_residue.py matrix|parts|headroom
+
+Synthetic throughout; no private data. The houses are
+``r11_honest_starts_runs.py``'s (``_switch_solve`` with hot water,
+``_grid_solve`` without), so the cells are the ones that harness's ``stage``
+mode already reads.
+
+``matrix``: the D12 combination matrix the commit stage reaches, one solve
+per cell. Axes: the compressor (duty-cycle unclamped at a 1.5 kW floor,
+modulating clamped at 1.5 kW, fixed-speed clamped at 5.5 kW), hot water
+(on with the contributor's duty-switch pair, a certain stop from hot water to
+heating with 501 s off; on with no pair; off, buffered space only), the start
+price (0.3, and 0: the null, where the duty-cycle install never enters the
+stage), two price phases. Per cell: the sha1 of the shipped space and
+hot-water arrays and the objective's repr, the process CPU of
+``optimizer._resolved_runs``, the L-BFGS-B runs it starts, and the batch
+evaluations it makes at a point the same box already valued. Runs on any tree
+with ``_resolved_runs``; read the sha1 column against the merge base's.
+Exits 1 when an unpriced duty-cycle cell enters the stage.
+
+``parts``: inside ``_resolved_runs`` on the ``matrix`` cells, every
+candidate re-solved and the winner polished with no memo (the merge base's
+form, 578ebe43c3), step by step beside the tree's own call: CPU of the first
+and second candidate's runs and of the polish, which candidate wins and by
+how much, and how often the polish gains. What each cut that changes the
+shipped plan (one candidate, no polish) would save and lose.
+
+``headroom``: the ``median_off_s`` headroom cut after a duty change, end to
+end from the learner. A ``DutySwitchLearner`` whose hot-water-to-heating
+direction is latched with off times 480, 501 and 520 s publishes its pairs
+into ``OptimizationConfig``; ``optimizer._stop_availability`` and
+``duty_legs.space_headroom`` then bound a duty-cycle install's heating in the
+step after a hot-water block. Null control: the same learner with no off time
+recorded charges nothing (``None``), and the bound is ``p_max - dhw``. Exits 1
+when the charged step's bound is not ``avail * p_max - dhw`` or the null cuts.
+"""
+from __future__ import annotations
+
+import hashlib
+import sys
+import time
+
+import numpy as np
+
+import heatpump_optimizer.optimizer as om
+from heatpump_optimizer import duty_legs, duty_switch, runs
+from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters
+
+import r11_honest_starts_runs as H
+
+COMPRESSORS = (("duty-cycle", False, 1.5), ("modulating clamped", True, 1.5), ("fixed-speed", True, 5.5))
+HOT_WATER = ("pair", "no pair", "off")
+PRICES = (0.3, 0.0)
+PHASES = (30, 60)
+
+
+def _cells():
+    for name, clamp, p_min in COMPRESSORS:
+        for water in HOT_WATER:
+            for price in PRICES:
+                for phase in PHASES:
+                    if water == "off":
+                        solve = (lambda c=clamp, p=p_min, pr=price:
+                                 H._grid_solve(pr, c, p, 1.0, 2.0))
+                    else:
+                        pair = H.PAIR if water == "pair" else (0.0, 0.0)
+                        solve = (lambda c=clamp, p=p_min, pr=price, ph=phase, pp=pair:
+                                 H._switch_solve(c, p, pp, "both", ph, 2.0, cost=pr))
+                    yield f"{name:18s} water {water:7s} price {price} phase {phase}", solve
+                    if water == "off":
+                        break
+
+
+def _shipped(result) -> str:
+    if isinstance(result, tuple):
+        space, dhw, value = result[3], result[4], result[0]
+    else:
+        space, dhw, value = result.power_schedule, result.dhw_power_schedule, result.objective_value
+    digest = hashlib.sha1()
+    for arr in (space, dhw):
+        digest.update(np.asarray(arr if arr is not None else [], dtype=float).tobytes())
+    digest.update(repr(float(value)).encode())
+    return digest.hexdigest()[:12]
+
+
+def matrix() -> int:
+    kept_rr, kept_run = om._resolved_runs, om._lbfgsb_run
+    acc = {"s": 0.0, "runs": 0, "calls": 0, "repeats": 0}
+    inside = [False]
+
+    def run(objective, batch, x0, bounds, args, maxiter, memo=None):
+        if not inside[0] or batch is None:
+            return kept_run(objective, batch, x0, bounds, args, maxiter, memo)
+        acc["runs"] += 1
+        key = tuple(bounds)
+        seen = acc.setdefault(key, set())
+
+        def counted(rows, *a):
+            point = np.asarray(rows, dtype=float)[0].tobytes()
+            acc["repeats"] += point in seen
+            seen.add(point)
+            return batch(rows, *a)
+
+        return kept_run(objective, counted, x0, bounds, args, maxiter, memo)
+
+    def rr(*args):
+        inside[0] = True
+        t = time.process_time()
+        try:
+            return kept_rr(*args)
+        finally:
+            acc["s"] += time.process_time() - t
+            acc["calls"] += 1
+            inside[0] = False
+
+    om._resolved_runs, om._lbfgsb_run = rr, run
+    bad, total = 0, 0.0
+    try:
+        for label, solve in _cells():
+            acc.clear()
+            acc.update({"s": 0.0, "runs": 0, "calls": 0, "repeats": 0})
+            t = time.process_time()
+            result = solve()
+            seconds = time.process_time() - t
+            total += acc["s"]
+            print(f"{label}: shipped {_shipped(result)} stage_calls {acc['calls']} runs {acc['runs']}"
+                  f" repeated_points {acc['repeats']} resolved_s {acc['s']:.2f} solve_s {seconds:.2f}")
+            bad += "duty-cycle" in label and "price 0.0" in label and acc["calls"] > 0
+    finally:
+        om._resolved_runs, om._lbfgsb_run = kept_rr, kept_run
+    print(f"resolved_s total {total:.2f}; unpriced duty-cycle cells that entered the stage {bad}")
+    return 1 if bad else 0
+
+
+def parts() -> int:
+    kept_rr = om._resolved_runs
+    st = {"cand_s": [0.0, 0.0], "pol_s": 0.0, "win": [0, 0], "gains": [], "pol": []}
+
+    def rr(opt, dhw, maxiter, scoped):
+        floor, args = runs.floor_kw(opt.model.params.min_electrical_power), () if dhw is None else (dhw,)
+        found = []
+        for i, (plan, scope) in enumerate(scoped):
+            lo, hi, _, _ = om._stage_box(opt, scope[0], dhw)
+            box = om._run_bounds(plan, lo, hi, floor)
+            t = time.process_time()
+            run = om._lbfgsb_run(scope[1], scope[2], plan, box, args, maxiter)
+            st["cand_s"][i] += time.process_time() - t
+            found.append((float(scope[1](np.asarray(run.x, dtype=float), *args)), run, box, scope))
+        if len(found) == 2:
+            st["win"][int(found[1][0] < found[0][0])] += 1
+            if found[1][0] < found[0][0]:
+                st["gains"].append(found[0][0] - found[1][0])
+        s0, run, box, scope = min(found, key=lambda c: c[0])
+        t = time.process_time()
+        x = np.asarray(om._lbfgsb_restart(run, scope[1], box, args, maxiter, scope[2]).x, dtype=float)
+        st["pol_s"] += time.process_time() - t
+        st["pol"].append(s0 - float(scope[1](x, *args)))
+        return kept_rr(opt, dhw, maxiter, scoped)
+
+    om._resolved_runs = rr
+    try:
+        for _, solve in _cells():
+            solve()
+    finally:
+        om._resolved_runs = kept_rr
+    pol = np.array(st["pol"])
+    print(f"first candidate run_s {st['cand_s'][0]:.2f}, second {st['cand_s'][1]:.2f}, polish_s {st['pol_s']:.2f}")
+    print(f"second candidate wins {st['win'][1]} of {sum(st['win'])} two-candidate calls,"
+          f" by {sorted(round(g, 4) for g in st['gains'])}")
+    print(f"polish gains in {(pol > 0).sum()} of {pol.size} calls, max {pol.max() if pol.size else 0:.4g}")
+    return 0
+
+
+def _learner(off_s: list[float]) -> duty_switch.DutySwitchLearner:
+    learner = duty_switch.DutySwitchLearner()
+    d = learner.directions[duty_switch.DIRECTIONS[0]]
+    d.k, d.kept_w, d.usable, d.off_s = 6.0, 0.0, True, list(off_s)
+    return learner
+
+
+def headroom() -> int:
+    params = ThermalParameters()
+    params.min_electrical_power, params.max_electrical_power, params.dhw_enabled = 1.5, 5.5, True
+    space = np.array([2.0, 2.0, 0.0, 3.0, 3.0, 3.0, 2.0, 2.0])
+    dhw = np.array([0.0, 0.0, 0.0, 4.0, 0.0, 0.0, 0.0, 0.0])
+    bad = 0
+    for label, offs in (("off times 480/501/520 s", [480.0, 501.0, 520.0]), ("null: no off time", [])):
+        learner = _learner(offs)
+        cfg = om.OptimizationConfig(clamp_planned_levels=False, cycling_cost=0.3)
+        for key, value in learner.config_fields().items():
+            setattr(cfg, key, value)
+        opt = om.HeatPumpOptimizer(ThermalModel(params), cfg)
+        avail = om._stop_availability(opt, space, dhw, 5.5)
+        bound = duty_legs.space_headroom(5.5, dhw, avail, None)
+        pairs = learner.planner_pairs()
+        print(f"{label}: planner pairs {pairs}, availability"
+              f" {None if avail is None else np.round(avail, 4).tolist()}, bound {np.round(bound, 4).tolist()}")
+        if offs:
+            lost = duty_legs.lost_share(pairs[0], pairs[1])
+            charged = avail is not None and np.flatnonzero(avail < 1.0).tolist() == [4]
+            bad += not (charged and np.isclose(bound[4], (1.0 - lost) * 5.5 - dhw[4]))
+            print(f"  lost share p x median off / 900 s = {lost:.4f}; charged steps"
+                  f" {[] if avail is None else np.flatnonzero(avail < 1.0).tolist()}")
+        else:
+            bad += not (avail is None and np.array_equal(bound, np.maximum(0.0, 5.5 - dhw)))
+    print(f"cells off their rule {bad}")
+    return 1 if bad else 0
+
+
+if __name__ == "__main__":
+    mode = sys.argv[1] if len(sys.argv) > 1 else ""
+    sys.exit({"matrix": matrix, "parts": parts, "headroom": headroom}.get(mode, lambda: print(__doc__) or 2)())
diff --git a/dev/audit/harnesses/r11_prompt_cache_prefix.py b/dev/audit/harnesses/r11_prompt_cache_prefix.py
new file mode 100644
index 0000000000..1b93c94d12
--- /dev/null
+++ b/dev/audit/harnesses/r11_prompt_cache_prefix.py
@@ -0,0 +1,67 @@
+#!/usr/bin/env python3
+"""R11-PROMPT-CACHE: the shared-prefix length, in bytes, of two rendered seats of one role.
+
+    python3 -I dev/audit/harnesses/r11_prompt_cache_prefix.py --tree <checkout>
+
+Loads <checkout>/tools/audit/seat/cloud_dispatch.py (any revision: it calls `render`
+alone) and renders two reviewers and two fixers whose every seat input differs (repo,
+PR, head, nonce, topic, brief, model, environment), each as the whole prompt (the flag
+path's event) and as the published stub (the event a fired seat opens with). A prompt
+cache prefix is shared only while the request text is byte-identical from its start,
+so the figure is the count of leading UTF-8 bytes the two events share.
+
+The null control is printed beside every pair: the same seat rendered twice shares its
+whole length, so a measurement that could not tell two seats apart would print a
+`shared` equal to `whole`.
+"""
+from __future__ import annotations
+
+import argparse
+import importlib.util
+import sys
+from pathlib import Path
+
+HEADS = ("0123456789abcdef" * 2 + "01234567", "fedcba9876543210" * 2 + "fedcba98")
+SEATS = (dict(env_id="env_x", model="opus", repo="owner/name", pr="7", topic="t-1", nonce="abc123" * 4,
+              brief="One.\n"),
+         dict(env_id="env_y", model="sonnet", repo="other/repo", pr="81", topic="u-2", nonce="def456" * 4,
+              brief="Two, longer.\n"))
+
+
+def load(tree: Path):
+    path = tree / "tools/audit/seat/cloud_dispatch.py"
+    spec = importlib.util.spec_from_file_location("cloud_dispatch_measured", path)
+    mod = importlib.util.module_from_spec(spec)
+    sys.modules[spec.name] = mod
+    spec.loader.exec_module(mod)
+    return mod
+
+
+def shared(x: bytes, y: bytes) -> int:
+    return next((i for i, (c, d) in enumerate(zip(x, y)) if c != d), min(len(x), len(y)))
+
+
+def event(cd, role: str, head: str, seat: dict, stub: bool) -> bytes:
+    kw = dict(seat)
+    if role == "fixer":
+        kw["pr"], kw["nonce"] = "", ""
+    if stub:
+        kw.update(publish_ref=f"dispatch/{role}-{kw['topic']}", pin=head)
+    return cd.render(role, head, **kw)["job_config"]["ccr"]["events"][0]["data"]["message"]["content"].encode()
+
+
+def main(argv: list[str]) -> int:
+    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
+    ap.add_argument("--tree", required=True, type=Path)
+    cd = load(ap.parse_args(argv).tree.resolve())
+    for role in ("reviewer", "fixer"):
+        for stub in (False, True):
+            a, b = (event(cd, role, h, s, stub) for h, s in zip(HEADS, SEATS))
+            same = event(cd, role, HEADS[0], SEATS[0], stub)
+            print(f"{role:8} {'stub ' if stub else 'whole'} shared={shared(a, b):5d} "
+                  f"lens={len(a)},{len(b)} null(same seat twice): shared={shared(a, same)} whole={len(a)}")
+    return 0
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/dev/audit/harnesses/r11_slot_floor_null.mjs b/dev/audit/harnesses/r11_slot_floor_null.mjs
new file mode 100644
index 0000000000..a781a0a9ca
--- /dev/null
+++ b/dev/audit/harnesses/r11_slot_floor_null.mjs
@@ -0,0 +1,153 @@
+// R11-REINTAKE-card-slot-floor: the null control over the plan editor's slot
+// targets, one probe in four arms (design/r11-reintake-card-slot-floor
+// 1d44d8e6, "Null control"). Per `.slot-hit` in every render m1_browser.mjs
+// draws, it counts
+//   (a) under_floor: a border box under 23.95 px, or 43.95 px under a coarse
+//       pointer (pointer=coarse or the coarse_pointer state), D4-criteria F1
+//       as m1_slots.mjs counts it;
+//   (b) foreign_cover: an ink rect in the target's lane that the target
+//       overlaps and that is not one of its runs (`data-members`, else
+//       `data-index`; a run's ink is found by its start handle's x);
+//   (c) route_mismatch: a tap (pointerdown + pointerup), a right-click or a
+//       Delete dispatched on the target at its centre whose remove rows are
+//       not its runs, or that removes without a menu on a shared target, or
+//       that does not remove a single slot on Delete;
+//   handles_outside: a `.slot-handle` (no tabindex, no role: the resize grip
+//       on a run's ink edge) not lying wholly inside the target of its run,
+//       so a press on it could not be read as a sub-region of that target.
+// The draft is restored after every press.
+//
+//   HPO_PLANDATA=<plan_view.py payload> node dev/audit/harnesses/r11_slot_floor_null.mjs \
+//     <git ref | WORKTREE> [perturb | option2]
+//
+// Arms: the base ref (under_floor red); `perturb`, m1_slots.mjs's PERTURB=1
+// (overlap kept, foreign_cover red); `option2`, every free target under the
+// floor grown to it centred over its neighbours' inks (foreign_cover red);
+// the head (all three zero). The tree is the ref's own (git archive), so the
+// card and m1_browser.mjs are measured at the same commit. VPS, POINTER,
+// LANGS, STATES, THEMES, MOTION and WORKERS pass through to m1_browser.mjs.
+// Needs Playwright's Chromium; no network.
+
+import { execFileSync } from "node:child_process";
+import { mkdtempSync, readFileSync } from "node:fs";
+import os from "node:os";
+import path from "node:path";
+
+const [ref = "WORKTREE", arm = ""] = process.argv.slice(2);
+const tmp = mkdtempSync(path.join(process.env.TMPDIR || os.tmpdir(), "slotnull-"));
+let tree = process.cwd();
+if (ref !== "WORKTREE") {
+  tree = path.join(tmp, "tree");
+  execFileSync("mkdir", ["-p", tree]);
+  // argv arrays, no shell: the ref resolves to a commit id before it reaches
+  // `git archive`, so neither a shell nor git's option parser reads it.
+  const sha = execFileSync("git", ["rev-parse", "--verify", "--quiet", "--end-of-options", `${ref}^{commit}`],
+    { encoding: "utf8" }).trim();
+  if (!/^[0-9a-f]{40,64}$/.test(sha)) { console.error(`not a commit: ${ref}`); process.exit(2); }
+  const tar = path.join(tmp, "tree.tar");
+  execFileSync("git", ["archive", "--format=tar", "-o", tar, sha]);
+  execFileSync("tar", ["-x", "-f", tar, "-C", tree]);
+}
+const PERTURB = {
+  "": [],
+  perturb: [["    if (t[p].r <= t[p + 1].l) continue;", "    continue;"]],
+  option2: [[
+    "  order.forEach((i, p) => { out[i] = { left: t[p].l, right: t[p].r }; });",
+    "  t.forEach((q, p) => { if (free[p] && q.r - q.l < minTarget - 1e-6) { const m = (q.l + q.r) / 2; q.l = m - minTarget / 2; q.r = m + minTarget / 2; } });\n" +
+    "  order.forEach((i, p) => { out[i] = { left: t[p].l, right: t[p].r }; });",
+  ]],
+}[arm];
+if (!PERTURB) { console.error(`unknown arm ${arm}`); process.exit(2); }
+
+const PROBE = `(async () => {
+  const root = c.shadowRoot;
+  const svgs = () => [...root.querySelectorAll(".chartwrap svg")];
+  const num = (e, a) => Number(e.getAttribute(a));
+  const out = { dims: [], foreign: 0, route: 0, routed: 0, by: { tap: 0, context: 0, delete: 0 }, handles: 0, handlesOut: 0 };
+  const list = [];
+  svgs().forEach((svg, k) => {
+    const inks = [...svg.querySelectorAll("rect.slot")].map((e) => ({ x1: num(e, "x"), x2: num(e, "x") + num(e, "width"), y: num(e, "y") }));
+    const starts = [...svg.querySelectorAll("rect.slot-handle")].filter((h) => h.dataset.edge === "start");
+    for (const hit of svg.querySelectorAll("rect.slot-hit")) {
+      const b = hit.getBoundingClientRect();
+      out.dims.push(Math.min(b.width, b.height));
+      const ch = hit.dataset.channel;
+      const members = (hit.dataset.members || hit.dataset.index).split(" ");
+      const own = starts.filter((h) => h.dataset.channel === ch && members.includes(h.dataset.index)).map((h) => num(h, "x"));
+      const hx1 = num(hit, "x"), hx2 = hx1 + num(hit, "width"), hy = num(hit, "y");
+      for (const ink of inks) {
+        if (ink.y !== hy || own.some((x) => Math.abs(x - ink.x1) < 0.01)) continue;
+        if (hx1 < ink.x2 - 0.01 && hx2 > ink.x1 + 0.01) out.foreign++;
+      }
+      list.push({ k, ch, index: hit.dataset.index, members });
+    }
+    const hits = [...svg.querySelectorAll("rect.slot-hit")];
+    for (const h of svg.querySelectorAll("rect.slot-handle")) {
+      out.handles++;
+      const t = hits.find((e) => e.dataset.channel === h.dataset.channel &&
+        (e.dataset.members || e.dataset.index).split(" ").includes(h.dataset.index));
+      const x1 = num(h, "x"), x2 = x1 + num(h, "width");
+      if (!t || h.hasAttribute("tabindex") || h.hasAttribute("role") ||
+        x1 < num(t, "x") - 0.01 || x2 > num(t, "x") + num(t, "width") + 0.01) out.handlesOut++;
+    }
+  });
+  const saved = JSON.stringify(c.manual.draft());
+  const restore = () => {
+    c.lanes.closeMenu();
+    const d = JSON.parse(saved);
+    for (const ch of Object.keys(d)) c.lanes.commitRuns(ch, d[ch]);
+    c.render();
+  };
+  for (const t of list) for (const act of ["tap", "context", "delete"]) {
+    restore();
+    const svg = svgs()[t.k];
+    const el = svg && [...svg.querySelectorAll("rect.slot-hit")].find((e) => e.dataset.channel === t.ch && e.dataset.index === t.index);
+    out.routed++;
+    if (!el) { out.route++; out.by[act]++; continue; }
+    const b = el.getBoundingClientRect();
+    const o = { clientX: (b.left + b.right) / 2, clientY: (b.top + b.bottom) / 2, bubbles: true, composed: true, cancelable: true, pointerId: 1, isPrimary: true, button: act === "context" ? 2 : 0 };
+    const before = (c.manual.draft()[t.ch] || []).length;
+    if (act === "tap") { el.dispatchEvent(new PointerEvent("pointerdown", o)); el.dispatchEvent(new PointerEvent("pointerup", o)); }
+    else if (act === "context") el.dispatchEvent(new MouseEvent("contextmenu", o));
+    else el.dispatchEvent(new KeyboardEvent("keydown", { key: "Delete", bubbles: true, composed: true, cancelable: true }));
+    const menu = root.querySelector(".slot-menu");
+    const rows = menu ? [...menu.querySelectorAll("button")].map((x) => x.dataset.act === "remove" ? (x.dataset.index === undefined ? t.index : x.dataset.index) : "add") : [];
+    const after = (c.manual.draft()[t.ch] || []).length;
+    const ok = act === "delete" && t.members.length === 1
+      ? after === before - 1 && !menu
+      : after === before && JSON.stringify(rows) === JSON.stringify(t.members);
+    if (!ok) { out.route++; out.by[act]++; }
+  }
+  restore();
+  return out;
+})()`;
+
+const OUT = path.join(tmp, "out");
+execFileSync("mkdir", ["-p", OUT]);
+const env = { ...process.env, OUT, LIGHT: "1", PROBE, HPO_PERTURB: JSON.stringify(PERTURB), WORKERS: process.env.WORKERS || "4" };
+execFileSync("node", [path.join(tree, "dev/audit/rounds/round11/D4/s1/m1_browser.mjs")],
+  { env, cwd: tree, stdio: ["ignore", "ignore", "inherit"] });
+const recs = readFileSync(path.join(OUT, "renders.jsonl"), "utf8").split("\n").filter(Boolean).map((l) => JSON.parse(l));
+let targets = 0, under = 0, foreign = 0, route = 0, routed = 0, threw = 0, handles = 0, handlesOut = 0;
+const by = { tap: 0, context: 0, delete: 0 };
+for (const r of recs) {
+  const p = r.probe;
+  if (!p || typeof p !== "object") { if (p) threw++; continue; }
+  const floor = r.pointer === "coarse" || r.state === "coarse_pointer" ? 43.95 : 23.95;
+  targets += p.dims.length;
+  under += p.dims.filter((d) => d < floor).length;
+  foreign += p.foreign; route += p.route; routed += p.routed;
+  handles += p.handles; handlesOut += p.handlesOut;
+  for (const k of Object.keys(by)) by[k] += p.by[k];
+}
+console.log(`RESULT arm=${ref}${arm ? "+" + arm : ""}`);
+console.log(`RESULT renders=${recs.length}`);
+console.log(`RESULT probe_threw=${threw}`);
+console.log(`RESULT targets=${targets}`);
+console.log(`RESULT under_floor=${under}`);
+console.log(`RESULT foreign_cover=${foreign}`);
+console.log(`RESULT presses=${routed}`);
+console.log(`RESULT route_mismatch=${route}`);
+for (const k of Object.keys(by)) console.log(`RESULT route_mismatch_${k}=${by[k]}`);
+console.log(`RESULT handles=${handles}`);
+console.log(`RESULT handles_outside=${handlesOut}`);
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index f7473265be..f58792097b 100644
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
@@ -373,7 +373,7 @@
   "source": "manifest.json",
   "claim": "manifest version equals VERSION",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented='10.2.4' measured='10.2.4'",
+  "result": "documented='10.2.5' measured='10.2.5'",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index db5a591d31..59b099a993 100644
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
@@ -45,7 +45,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C39 | `docs/architecture.md:module map` | sensor.py -- 62 sensors | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=62 measured=62 | **true** |  |
 | C40 | `docs/architecture.md:module map` | switch.py -- the comment names every switch the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'], the platform constructs ['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
 | C41 | `docs/architecture.md:module map` | binary_sensor.py -- the comment names every binary sensor the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'], the platform constructs ['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
-| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.2.4' measured='10.2.4' | **true** |  |
+| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.2.5' measured='10.2.5' | **true** |  |
 | C43 | `hacs.json` | hacs.json requires Home Assistant 2025.6.0 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C44 | `README.md badge` | Home Assistant 2025.6.0+ badge matches hacs.json | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C45 | `README.md Requirements` | Home Assistant 2025.6.0 or newer | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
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
diff --git a/dev/programme/delivery/4119.md b/dev/programme/delivery/4119.md
index 33d8fb315b..5b37f80419 100644
--- a/dev/programme/delivery/4119.md
+++ b/dev/programme/delivery/4119.md
@@ -1 +1 @@
-- [#4119](https://github.com/tvofi/heatpump_optimizer/pull/4119) — **open**, R11-HOTFIX-CASE-CLOSURES: r11 hotfix case closures (R11-HOTFIX-CASE-CLOSURES)
+- [#4119](https://github.com/tvofi/heatpump_optimizer/pull/4119) — **merged `3deb75e`**, R11-HOTFIX-CASE-CLOSURES: r11 hotfix case closures.
diff --git a/dev/programme/delivery/4129.md b/dev/programme/delivery/4129.md
index 287f47625f..b705978173 100644
--- a/dev/programme/delivery/4129.md
+++ b/dev/programme/delivery/4129.md
@@ -1 +1 @@
-- [#4129](https://github.com/tvofi/heatpump_optimizer/pull/4129) — **open**, R11-MUTPIN-name-match: pin the three unpinned mutation sites in name_match.py (R11-MUTPIN-name-match)
+- [#4129](https://github.com/tvofi/heatpump_optimizer/pull/4129) — **merged `61f28ec`**, R11-MUTPIN-name-match: pin the three unpinned mutation sites in name_match.py.
diff --git a/dev/programme/delivery/4133.md b/dev/programme/delivery/4133.md
index 5ff87d076a..8684361a70 100644
--- a/dev/programme/delivery/4133.md
+++ b/dev/programme/delivery/4133.md
@@ -1 +1 @@
-- [#4133](https://github.com/tvofi/heatpump_optimizer/pull/4133) — **open**, R11-MUTPIN-battery: pin the unpinned mutation sites in battery.py (R11-MUTPIN-battery)
+- [#4133](https://github.com/tvofi/heatpump_optimizer/pull/4133) — **merged `5aac6fd`**, R11-MUTPIN-battery: pin the unpinned mutation sites in battery.py.
diff --git a/dev/programme/delivery/4136.md b/dev/programme/delivery/4136.md
new file mode 100644
index 0000000000..64cc220363
--- /dev/null
+++ b/dev/programme/delivery/4136.md
@@ -0,0 +1 @@
+- [#4136](https://github.com/tvofi/heatpump_optimizer/pull/4136) — **merged `02e8a1e`**, R11 D12 no-indoor learners.
diff --git a/dev/programme/delivery/4145.md b/dev/programme/delivery/4145.md
index 898dbf7fb5..51cf318f77 100644
--- a/dev/programme/delivery/4145.md
+++ b/dev/programme/delivery/4145.md
@@ -1 +1 @@
-- [#4145](https://github.com/tvofi/heatpump_optimizer/pull/4145) — **open**, R11-MUTPIN-diagnosis: pin the diagnosis.py survivors (R11-MUTPIN-diagnosis)
+- [#4145](https://github.com/tvofi/heatpump_optimizer/pull/4145) — **merged `fda74e0`**, R11-MUTPIN-diagnosis: pin the diagnosis.py survivors.
diff --git a/dev/programme/delivery/4146.md b/dev/programme/delivery/4146.md
new file mode 100644
index 0000000000..854f49ca2f
--- /dev/null
+++ b/dev/programme/delivery/4146.md
@@ -0,0 +1 @@
+- [#4146](https://github.com/tvofi/heatpump_optimizer/pull/4146) — **open**, R11-MUTPIN-topology: pin the topology.py survivors (R11-MUTPIN-topology)
diff --git a/dev/programme/delivery/4150.md b/dev/programme/delivery/4150.md
index 834bbcdddc..70984e1515 100644
--- a/dev/programme/delivery/4150.md
+++ b/dev/programme/delivery/4150.md
@@ -1 +1 @@
-- [#4150](https://github.com/tvofi/heatpump_optimizer/pull/4150) — **open**, R11-MUTPIN-ledger: pin the ledger mutation survivors (R11-MUTPIN-ledger)
+- [#4150](https://github.com/tvofi/heatpump_optimizer/pull/4150) — **merged `0f8d28a`**, R11-MUTPIN-ledger: pin the ledger mutation survivors.
diff --git a/dev/programme/delivery/4151.md b/dev/programme/delivery/4151.md
index c22ba79009..0d58d9d9ca 100644
--- a/dev/programme/delivery/4151.md
+++ b/dev/programme/delivery/4151.md
@@ -1 +1 @@
-- [#4151](https://github.com/tvofi/heatpump_optimizer/pull/4151) — **open**, R11-MUTPIN-store: pin the store mutation survivors (R11-MUTPIN-store)
+- [#4151](https://github.com/tvofi/heatpump_optimizer/pull/4151) — **merged `9ef3ab9`**, R11-MUTPIN-store: pin the store mutation survivors.
diff --git a/dev/programme/delivery/4161.md b/dev/programme/delivery/4161.md
new file mode 100644
index 0000000000..fcc6d3f258
--- /dev/null
+++ b/dev/programme/delivery/4161.md
@@ -0,0 +1 @@
+- [#4161](https://github.com/tvofi/heatpump_optimizer/pull/4161) — **merged `8b023e8`**, R11-MUTPIN-narrative: pin the narrative mutation survivors.
diff --git a/dev/programme/delivery/4162.md b/dev/programme/delivery/4162.md
new file mode 100644
index 0000000000..c6493a7cd6
--- /dev/null
+++ b/dev/programme/delivery/4162.md
@@ -0,0 +1 @@
+- [#4162](https://github.com/tvofi/heatpump_optimizer/pull/4162) — **merged `1f49ccb`**, R11-MUTPIN-manual-plan: pin the manual_plan mutation survivors.
diff --git a/dev/programme/delivery/4165.md b/dev/programme/delivery/4165.md
new file mode 100644
index 0000000000..cf1cfabd39
--- /dev/null
+++ b/dev/programme/delivery/4165.md
@@ -0,0 +1 @@
+- [#4165](https://github.com/tvofi/heatpump_optimizer/pull/4165) — **merged `a470a20`**, ci: absorb main's measured self-test reads.
diff --git a/dev/programme/delivery/4169.md b/dev/programme/delivery/4169.md
new file mode 100644
index 0000000000..102773f8b2
--- /dev/null
+++ b/dev/programme/delivery/4169.md
@@ -0,0 +1 @@
+- [#4169](https://github.com/tvofi/heatpump_optimizer/pull/4169) — **merged `14c9247`**, Floor the card's charge slots on the re-intake seeds.
diff --git a/dev/programme/delivery/4170.md b/dev/programme/delivery/4170.md
new file mode 100644
index 0000000000..0cb1aefae1
--- /dev/null
+++ b/dev/programme/delivery/4170.md
@@ -0,0 +1 @@
+- [#4170](https://github.com/tvofi/heatpump_optimizer/pull/4170) — **merged `f2a3169`**, Move the store's cell loaders into their own seam.
diff --git a/dev/programme/delivery/4171.md b/dev/programme/delivery/4171.md
new file mode 100644
index 0000000000..9eb0f26f06
--- /dev/null
+++ b/dev/programme/delivery/4171.md
@@ -0,0 +1 @@
+- [#4171](https://github.com/tvofi/heatpump_optimizer/pull/4171) — **open**, record: delivery rows (autofix)
diff --git a/dev/programme/delivery/4174.md b/dev/programme/delivery/4174.md
new file mode 100644
index 0000000000..d8bf4baf87
--- /dev/null
+++ b/dev/programme/delivery/4174.md
@@ -0,0 +1 @@
+- [#4174](https://github.com/tvofi/heatpump_optimizer/pull/4174) — **merged `b1c63d0`**, Anchor DHW-path space solve seeds on thermostat demand.
diff --git a/dev/programme/delivery/4178.md b/dev/programme/delivery/4178.md
new file mode 100644
index 0000000000..de875cbb81
--- /dev/null
+++ b/dev/programme/delivery/4178.md
@@ -0,0 +1 @@
+- [#4178](https://github.com/tvofi/heatpump_optimizer/pull/4178) — **open**, R11-TRAIN-THROUGHPUT p1: post-merge bookkeeping off the merge path (spool and drain), proof push before pre-approval (R11-TRAIN-THROUGHPUT)
diff --git a/dev/programme/delivery/4180.md b/dev/programme/delivery/4180.md
new file mode 100644
index 0000000000..1c7d1bd10b
--- /dev/null
+++ b/dev/programme/delivery/4180.md
@@ -0,0 +1 @@
+- [#4180](https://github.com/tvofi/heatpump_optimizer/pull/4180) — **merged `436c55a`**, R11-OUTSIDE-RUNS-RESIDUE: a cheaper runs commit stage, and the carries it leaves.
diff --git a/dev/programme/delivery/4187.md b/dev/programme/delivery/4187.md
new file mode 100644
index 0000000000..fe9328fa1a
--- /dev/null
+++ b/dev/programme/delivery/4187.md
@@ -0,0 +1 @@
+- [#4187](https://github.com/tvofi/heatpump_optimizer/pull/4187) — **merged `da79d96`**, R11-PROMPT-CACHE: r11 prompt cache.
diff --git a/dev/programme/delivery/4188.md b/dev/programme/delivery/4188.md
new file mode 100644
index 0000000000..78ffdab1c2
--- /dev/null
+++ b/dev/programme/delivery/4188.md
@@ -0,0 +1 @@
+- [#4188](https://github.com/tvofi/heatpump_optimizer/pull/4188) — **merged `8ce7dae`**, R11-HOTFIX-CI-RATCHET-D09: r11 hotfix ci ratchet d09.
diff --git a/dev/programme/delivery/4189.md b/dev/programme/delivery/4189.md
new file mode 100644
index 0000000000..134cd8c294
--- /dev/null
+++ b/dev/programme/delivery/4189.md
@@ -0,0 +1 @@
+- [#4189](https://github.com/tvofi/heatpump_optimizer/pull/4189) — **merged `d6da72a`**, R11-MUTPIN-optimizer: r11 mutpin optimizer.
diff --git a/dev/programme/delivery/4190.md b/dev/programme/delivery/4190.md
new file mode 100644
index 0000000000..90b0976094
--- /dev/null
+++ b/dev/programme/delivery/4190.md
@@ -0,0 +1 @@
+- [#4190](https://github.com/tvofi/heatpump_optimizer/pull/4190) — **merged `584a1f9`**, R11-TOOLCHAIN-FRESHNESS (part 2): r11 toolchain freshness p2.
diff --git a/dev/programme/delivery/4191.md b/dev/programme/delivery/4191.md
new file mode 100644
index 0000000000..139ac8c8cb
--- /dev/null
+++ b/dev/programme/delivery/4191.md
@@ -0,0 +1 @@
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
index 99e9342f6a..8c798240b0 100644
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
@@ -1485,16 +1485,15 @@ feeding the buffer tank — its heat is folded in rather than stored separately.
 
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
@@ -1514,7 +1513,7 @@ or is not loaded — fails with a validation error rather than doing nothing.
 | `run_optimization` | none | — |
 | `set_away` | `active`, `return_time` (at least one required) | — |
 | `set_mode` | `mode` (required) | — |
-| `set_thermal_parameters` | 31 optional model fields | — |
+| `set_thermal_parameters` | 31 optional model fields + `entry_id` | — |
 | `simulate_plan` | 19 optional comfort, wood and quiet-window fields | always |
 | `apply_schedule` | 10 optional schedule fields + `entry_id` | optional |
 | `assign_entity` | `key`, `entity_id` (both required) + `manual_setpoint`, `entry_id` | optional |
@@ -1559,8 +1558,9 @@ heating, cooling and hot water for `duration` minutes, `extend` adds to it and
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
diff --git a/tests/block_duty.py b/tests/block_duty.py
index 960b54ba85..215f27a42b 100644
--- a/tests/block_duty.py
+++ b/tests/block_duty.py
@@ -671,20 +671,20 @@ def main() -> int:
         lambda: boost_mod.block_release_reason(_Coord(cold), "space", NOW, cold)
         == boost_mod.RELEASE_COLD,
     )
-    rail = SimpleNamespace(state=SimpleNamespace(
+    rail = _snap(state=SimpleNamespace(
         outdoor_temperature=arb.COLD_RAIL_C, room_temperature=18.0,
-    ), plan_stale=False, plan=plan)
-    below = SimpleNamespace(state=SimpleNamespace(
+    ), plan=plan)
+    below = _snap(state=SimpleNamespace(
         outdoor_temperature=arb.COLD_RAIL_C - 0.1, room_temperature=18.0,
-    ), plan_stale=False, plan=plan)
+    ), plan=plan)
     check(
         "the cold rail is strict below its threshold",
         lambda: arb.block_cold_lease(rail, NOW) is False
         and arb.block_cold_lease(below, NOW) is True,
     )
-    missing = SimpleNamespace(state=SimpleNamespace(
+    missing = _snap(state=SimpleNamespace(
         outdoor_temperature=-11.0, room_temperature=None,
-    ), plan_stale=False, plan=plan)
+    ), plan=plan)
     check(
         "a missing room below the rail counts",
         lambda: arb.block_cold_lease(missing, NOW) is True,
@@ -898,9 +898,8 @@ def main() -> int:
         "a DHW block turns both into space",
         lambda: arb._without_block(dhw_only_block, "both", NOW) == "space",
     )
-    equal = SimpleNamespace(
+    equal = _snap(
         state=SimpleNamespace(outdoor_temperature=-11.0, room_temperature=21.0),
-        plan_stale=False,
         plan=SimpleNamespace(timestamps=[NOW], optimal_setpoints=[21.0]),
     )
     check(
diff --git a/tests/card.mjs b/tests/card.mjs
index a0bcf85e0e..096153e10f 100644
--- a/tests/card.mjs
+++ b/tests/card.mjs
@@ -8,7 +8,7 @@ import { makeCardContext, CLAIM_FILE, parseClaims, claimVersionError, frozenDate
          justifiesSolverClaim, justifiesCardClaim, movesClaimable,
          threeDotFiles, claimsAreThisBranchs, sameClaimMap, judgeCardClaims,
          historyApi, historyFixture, HISTORY_IDS, flushHistory, AD_PRONE_NAME, cardNames,
-         withActuals, realisticHistory, haStamp, HA_HISTORY_ROW_KEYS } from "./card_rig.mjs";
+         withActuals, realisticHistory, haStamp, HA_HISTORY_ROW_KEYS, namesSlotTarget } from "./card_rig.mjs";
 
 // Plan payload written by tests/plan_view.py earlier in the run. The path is
 // argv[2], or HPO_PLANDATA, or a default derived from this checkout's tests/
@@ -2098,6 +2098,237 @@ const editable = () => {
   }
 }
 
+// R11-REINTAKE-card-slot-floor: every press on a target routes to the runs it
+// stands for, never to whatever lies under the pointer's time. A grown
+// target's margin is off its ink, so the time alone used to offer Add.
+{
+  drag.manual.reset();
+  drag._render();
+  const runs = drag.manual.draft().dhw;
+  const [lo] = drag.manual.bounds();
+  const free = runs.map((r, i) => i).filter((i) => runs[i].end > lo && runs[i].start >= lo);
+  check("there are two editable hot water slots to share a target", free.length >= 2, String(free.length));
+  const indexAt = (t) => runs.findIndex((r) => t >= r.start && t < r.end);
+  const i = free[0], j = free[1];
+  const offInk = [runs[i].start - 60000, runs[i].end + 60000].find((t) => t >= lo && indexAt(t) < 0);
+  check("a time in the target's margin is off every ink", offInk !== undefined);
+  const menuText = () => {
+    const m = drag.shadowRoot.querySelector(".slot-menu");
+    return m ? collect(m).join("") : "";
+  };
+  if (offInk !== undefined) {
+    const one = { dataset: { channel: "dhw", index: String(i) } };
+    fire(svgOf(drag), "pointerdown", evAt(offInk, one));
+    fire(svgOf(drag), "pointerup", {});
+    check("a tap in a slot target's margin offers to remove that slot",
+      /Remove this hot water slot/.test(menuText()), menuText());
+    drag.lanes.closeMenu();
+    fire(svgOf(drag), "contextmenu", evAt(offInk, one));
+    check("a right-click in a slot target's margin offers to remove that slot",
+      /Remove this hot water slot/.test(menuText()), menuText());
+    drag.lanes.closeMenu();
+  }
+  const pair = { dataset: { channel: "dhw", index: String(i), members: `${i} ${j}` } };
+  const rowsOf = () => {
+    const m = drag.shadowRoot.querySelector(".slot-menu");
+    return m ? [...m.querySelectorAll("button")].map((b) => `${b.dataset.act}:${b.dataset.index}`) : [];
+  };
+  fire(svgOf(drag), "contextmenu", evAt(runs[i].start + 60000, pair));
+  check("a right-click on a shared target lists one remove row per member",
+    JSON.stringify(rowsOf()) === JSON.stringify([`remove:${i}`, `remove:${j}`]), JSON.stringify(rowsOf()));
+  check("and labels each row by its time",
+    /Remove the hot water slot \d\d:\d\d[^–<]*–\d\d:\d\d/.test(menuText()), menuText());
+  const before = drag.manual.draft().dhw.map((r) => `${r.start}-${r.end}`);
+  const menu = drag.shadowRoot.querySelector(".slot-menu");
+  if (menu) {
+    fire(menu, "click", { target: { dataset: { act: "remove", index: String(j) } }, stopPropagation() {} });
+    const after = drag.manual.draft().dhw.map((r) => `${r.start}-${r.end}`);
+    check("choosing a member's row removes that member and no other",
+      after.length === before.length - 1 && !after.includes(before[j]) && after.includes(before[i]),
+      JSON.stringify(after));
+  }
+  // A drag on a shared target moves the member whose ink is nearest the press.
+  drag.manual.reset();
+  drag._render();
+  const was = drag.manual.draft().dhw.map((r) => ({ ...r }));
+  fire(svgOf(drag), "pointerdown", evAt(was[j].start + 60000, pair));
+  fire(svgOf(drag), "pointermove", evAt(was[j].start + 60000 + HOUR, pair));
+  const moved = drag.manual.draft().dhw;
+  check("dragging a shared target moves the member under the press, not its first",
+    moved.some((r) => r.start === was[j].start + HOUR && r.end === was[j].end + HOUR) &&
+      moved.some((r) => r.start === was[i].start && r.end === was[i].end),
+    JSON.stringify(moved.map((r) => [r.start, r.end])));
+  fire(svgOf(drag), "pointerup", {});
+  drag.lanes.closeMenu();
+  drag.manual.reset();
+  drag._render();
+  fire(svgOf(drag), "pointerdown", evAt(runs[i].start + 60000, pair));
+  fire(svgOf(drag), "pointerup", {});
+  check("a tap on a shared target lists one remove row per member",
+    JSON.stringify(rowsOf()) === JSON.stringify([`remove:${i}`, `remove:${j}`]), JSON.stringify(rowsOf()));
+  drag.lanes.closeMenu();
+
+  // Delete on a shared target cannot know which slot is meant: it opens the
+  // chooser with focus and removes nothing.
+  const svg = svgOf(drag);
+  const n = drag.manual.draft().dhw.length;
+  svg._listeners.keydown.forEach((f) => f({ key: "Delete", target: pair, preventDefault() {}, stopPropagation() {} }));
+  check("Delete on a shared target removes nothing",
+    drag.manual.draft().dhw.length === n, `${n} -> ${drag.manual.draft().dhw.length}`);
+  check("and opens the member chooser",
+    JSON.stringify(rowsOf()) === JSON.stringify([`remove:${i}`, `remove:${j}`]), JSON.stringify(rowsOf()));
+  check("with focus on its first row",
+    !!document.activeElement && document.activeElement.tagName === "BUTTON" &&
+      (document.activeElement.dataset || {}).index === String(i));
+  drag.lanes.closeMenu();
+  svg._listeners.keydown.forEach((f) => f({ key: "Enter", target: pair, preventDefault() {}, stopPropagation() {} }));
+  check("Enter on a shared target opens the same member chooser",
+    JSON.stringify(rowsOf()) === JSON.stringify([`remove:${i}`, `remove:${j}`]), JSON.stringify(rowsOf()));
+  drag.lanes.closeMenu();
+
+  // The renderer: under a floor wider than the free slots' space, they share
+  // one target, emitted at its first member, and focus comes back to it for
+  // any member (restoreFocus).
+  // The dialog's chart is the editor; the inline tile's lanes take no press.
+  const editorSvg = () => { const all = chartSvgs(drag.shadowRoot); return all[all.length - 1]; };
+  const svgIndex = chartSvgs(drag.shadowRoot).indexOf(editorSvg());
+  // A second editable heating slot, so the space lane has a crowd too.
+  {
+    const sp = drag.manual.draft().space;
+    const [, hiB] = drag.manual.bounds();
+    const clear = (t) => !sp.some((r) => r.start < t + 2 * HOUR && r.end > t - HOUR);
+    let t = lo + HOUR;
+    while (t < hiB - 2 * HOUR && !clear(t)) t += 15 * 60000;
+    drag.lanes.commitRuns("space", fn("SlotModel").add(sp, t, 15 * 60000, drag.manual.bounds()));
+  }
+  const geomAt = drag.geomAt;
+  drag.geomAt = (k) => ({ ...geomAt.call(drag, k), minTargetX: 900 });
+  drag.lanes.refreshLanes();
+  drag.geomAt = geomAt;
+  const shared = [...editorSvg().querySelectorAll(".slot-hit")]
+    .filter((e) => e.dataset.channel === "dhw" && e.dataset.members);
+  check("a crowded lane draws one shared target carrying its members",
+    shared.length === 1 && shared[0].dataset.members.split(" ").length === free.length &&
+      shared[0].dataset.index === String(i),
+    JSON.stringify(shared.map((e) => e.dataset.members)));
+  check("whose spoken label offers the choice",
+    shared.length === 1 && /Press Enter or Delete to choose a slot/.test(shared[0].getAttribute("aria-label")));
+  if (shared.length === 1) {
+    drag.lanes.restoreFocus("dhw", j, svgIndex);
+    check("restoring focus to a non-first member lands on its shared target",
+      document.activeElement === shared[0],
+      document.activeElement && `${document.activeElement.tagName} ${document.activeElement.className}`);
+  }
+  // D12 row "space lane dense": the same pass on the heating channel, and its
+  // own remove-row sentence.
+  const spaceShared = [...editorSvg().querySelectorAll(".slot-hit")]
+    .filter((e) => e.dataset.channel === "space" && e.dataset.members);
+  const spaceFree = drag.manual.draft().space.filter((r) => r.end > lo && r.start >= lo).length;
+  check("the heating lane shares a target the same way when crowded",
+    spaceFree >= 2 && spaceShared.length === 1 && spaceShared[0].dataset.members.split(" ").length === spaceFree,
+    `${spaceFree} free; ${JSON.stringify(spaceShared.map((e) => e.dataset.members))}`);
+  if (spaceShared.length === 1) {
+    fire(svgOf(drag), "contextmenu", evAt(drag.manual.draft().space[Number(spaceShared[0].dataset.index)].start,
+      { dataset: { ...spaceShared[0].dataset } }));
+    check("and its chooser reads the heating-slot sentence per member",
+      /Remove the heating slot \d\d:\d\d[^–<]*–\d\d:\d\d/.test(menuText()) &&
+        rowsOf().length === spaceFree, menuText());
+    drag.lanes.closeMenu();
+  }
+  const noShare = drag.lanes.laneGroupInner(drag.geomAt(svgIndex));
+  check("at the recorded floor no target carries data-members (singleton markup)",
+    /class="slot-hit"/.test(noShare) && !/data-members/.test(noShare));
+  const readOnly = drag.lanes.laneGroupInner({ ...drag.geomAt(svgIndex), minTargetX: 900, interactive: false });
+  check("a read-only chart (what_if off) draws no target, shared or not",
+    !namesSlotTarget(readOnly));
+  drag.manual.reset();
+  drag._render();
+}
+
+// openMenu reads the draft and the clock at the press, not at the render
+// that drew the target. A member whose end has since passed the edit floor
+// is left out; a member index the draft no longer holds is left out and
+// does not throw. Both are the difference between the line and the mutant
+// that drops that conjunct (M9 the floor, M11 and M12 the existence guard).
+{
+  drag.manual.reset();
+  drag._render();
+  const step = 15 * 60000;
+  const snap = (ms) => Math.round(ms / step) * step;
+  const [lo] = drag.manual.bounds();
+  const grid = snap(lo);
+  const dyingEnd = grid + 2 * step;
+  const dying = { start: dyingEnd - step, end: dyingEnd };
+  const live = { start: dyingEnd, end: dyingEnd + 4 * step };
+  drag.manual.set("dhw", [dying, live]);
+  const pair = { dataset: { channel: "dhw", index: "0", members: "0 1" } };
+  const rowsOf = () => {
+    const m = drag.shadowRoot.querySelector(".slot-menu");
+    return m ? [...m.querySelectorAll("button")].map((b) => `${b.dataset.act}:${b.dataset.index}`) : [];
+  };
+  const press = (at) => {
+    let threw = null;
+    try {
+      fire(svgOf(drag), "contextmenu", evAt(at, pair));
+    } catch (e) {
+      threw = e;
+    }
+    return { threw, rows: rowsOf() };
+  };
+  const at = live.start + 60000;
+  const before = press(at);
+  check("before the floor moves, a shared target lists both of its members",
+    !before.threw && JSON.stringify(before.rows) === JSON.stringify(["remove:0", "remove:1"]),
+    `${before.threw || ""} ${JSON.stringify(before.rows)}`);
+  drag.lanes.closeMenu();
+  const prevDate = ctx.Date;
+  ctx.Date = frozenDateClass(RealDate, dyingEnd);
+  let after = { threw: "date not restored", rows: [] };
+  try {
+    const [lo1] = drag.manual.bounds();
+    check("the edit floor now sits on the earlier member's end",
+      lo1 === dyingEnd, `${lo} -> ${lo1}, dying ends ${dyingEnd}`);
+    after = press(at);
+  } finally {
+    ctx.Date = prevDate;
+  }
+  check("a member whose end passed between render and the press is left out of the chooser",
+    !after.threw && JSON.stringify(after.rows) === JSON.stringify(["remove:1"]),
+    `${after.threw || ""} ${JSON.stringify(after.rows)}`);
+  drag.lanes.closeMenu();
+
+  // The same target, then the draft loses index 1 with no redraw. Index 1 is
+  // members[0], so both the editable-guard and the row filter see a hole.
+  const kept = { start: grid + step, end: grid + 3 * step };
+  const extra = { start: grid + 4 * step, end: grid + 6 * step };
+  drag.manual.set("dhw", [kept, extra]);
+  const stale = { dataset: { channel: "dhw", index: "1", members: "1 0" } };
+  const pressStale = () => {
+    let threw = null;
+    try {
+      fire(svgOf(drag), "contextmenu", evAt(kept.start + 60000, stale));
+    } catch (e) {
+      threw = e;
+    }
+    const m = drag.shadowRoot.querySelector(".slot-menu");
+    const rows = m ? [...m.querySelectorAll("button")].map((b) => `${b.dataset.act}:${b.dataset.index}`) : [];
+    return { threw, rows };
+  };
+  const both = pressStale();
+  check("a target naming two runs the draft holds lists both",
+    !both.threw && JSON.stringify(both.rows) === JSON.stringify(["remove:1", "remove:0"]),
+    `${both.threw || ""} ${JSON.stringify(both.rows)}`);
+  drag.lanes.closeMenu();
+  drag.manual.set("dhw", [kept]);
+  const gone = pressStale();
+  check("a member index the draft no longer holds is left out of the chooser",
+    !gone.threw && JSON.stringify(gone.rows) === JSON.stringify(["remove:0"]),
+    `${gone.threw || ""} ${JSON.stringify(gone.rows)}`);
+  drag.lanes.closeMenu();
+  drag.manual.reset();
+  drag._render();
+}
+
 // D4-s1-02: the slot-menu used to be placed at the raw tap point, unclamped
 // -- opened near the right edge or the bottom of a short chart it spilled
 // past its own chart and past the viewport. `offsetWidth`/`offsetHeight` are
@@ -5833,6 +6064,57 @@ const restartStates = (patch = {}) => {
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
@@ -12665,6 +12947,67 @@ check("without an indoor reading the corner now label is absent",
   }
 }
 
+{
+  // R11-REINTAKE-card-slot-floor (D4-criteria F1): a slot whose space between
+  // its neighbours' inks is under the floor shares one target with a free
+  // neighbour instead of covering foreign ink. Membership is pinned, not only
+  // bounds: which slots share is what a press then offers.
+  const slotHitGroups = fn("slotHitGroups");
+  const ids = (gs) => JSON.stringify(gs.map((g) => g.members));
+  const audit = (name, spans, plotL, plotR, minTarget, locked, want) => {
+    const drawn = spans.map(([x1, x2]) => ({ x1, x2, shown: true }));
+    const free = (d) => !locked.includes(drawn.indexOf(d));
+    const gs = slotHitGroups(drawn, plotL, plotR, minTarget, free);
+    check(`slotHitGroups ${name}: members ${want}`, ids(gs) === want, ids(gs));
+    const seen = gs.flatMap((g) => g.members).sort((a, b) => a - b);
+    check(`slotHitGroups ${name}: every shown run is in exactly one target`,
+      JSON.stringify(seen) === JSON.stringify(drawn.map((d, i) => i)), JSON.stringify(seen));
+    const foreign = gs.filter((g) => drawn.some((d, i) => !g.members.includes(i) &&
+      g.left < d.x2 - 1e-9 && g.right > d.x1 + 1e-9));
+    check(`slotHitGroups ${name}: no target covers a non-member's ink`, foreign.length === 0, ids(foreign));
+    const own = gs.every((g) => g.members.every((i) => g.left <= drawn[i].x1 + 1e-9 && g.right >= drawn[i].x2 - 1e-9));
+    check(`slotHitGroups ${name}: every target covers each member's ink`, own);
+    return gs;
+  };
+  // BLOCKED.md's shared_steps dhw lane at 375 px under a coarse pointer
+  // (handoff-wip ff2ba28d): 321 px across 900 units, a 44.5 px floor, inks
+  // A-E; C sat at 41.04 px between B's and D's inks.
+  const px = 321 / 900, floor = 44.5 / px;
+  const geo375 = [[102.52, 110.77], [374.88, 399.64], [440.91, 449.16], [515.19, 589.47], [639.0, 672.01]];
+  const atFloor = (gs, lockedIdx = []) => gs.filter((g) => !g.members.some((m) => lockedIdx.includes(m)))
+    .every((g) => g.right - g.left >= floor - 1e-6);
+  const g375 = audit("375 coarse", geo375, 77.76, 870.1, floor, [], "[[0],[1,2],[3],[4]]");
+  check("slotHitGroups 375 coarse: every target reaches the 44.5 px floor", atFloor(g375),
+    g375.map((g) => ((g.right - g.left) * px).toFixed(2)).join(" "));
+  // The mirror (x -> 900 - x): the pair is C,D in its own left-to-right
+  // order, and float residue after a merge must not merge B into it.
+  const mirror = geo375.map(([a, b]) => [900 - b, 900 - a]).reverse();
+  const gm = audit("375 coarse mirrored", mirror, 900 - 870.1, 900 - 77.76, floor, [], "[[0],[1],[2,3],[4]]");
+  check("slotHitGroups 375 coarse mirrored: every target reaches the floor", atFloor(gm),
+    gm.map((g) => ((g.right - g.left) * px).toFixed(2)).join(" "));
+  // The P9 crowds above, at the fine floor (24 px + slack in units of 1 px).
+  const boxed = [[100, 103], [113, 116], [126, 129]];
+  audit("boxed_in", boxed, 0, 400, 24.5, [], "[[0,1],[2]]");
+  audit("pair_close", [[100, 103], [108, 111]], 0, 400, 24.5, [], "[[0],[1]]");
+  audit("shared_steps_like", [[50, 54], [60, 64], [70, 74], [80, 84], [90, 94]], 0, 400, 24.5, [], "[[0,1,2,3],[4]]");
+  // A locked run never joins: its free neighbour merges to the free side.
+  audit("boxed_in, run 0 locked", boxed, 0, 400, 24.5, [0], "[[0],[1,2]]");
+  // Between two locked runs no merge is possible: the residual is reported
+  // at its real width, not grown over locked ink.
+  const res = audit("boxed_in, runs 0 and 2 locked", boxed, 0, 400, 24.5, [0, 2], "[[0],[1],[2]]");
+  check("slotHitGroups boxed in by locked runs: the residual target stays at 23 units",
+    Math.abs(res[1].right - res[1].left - 23) < 1e-9, String(res[1].right - res[1].left));
+  // D12 rows: an empty lane (DHW absent) has no targets; a read-only chart
+  // (what_if off) grows nothing and shares nothing.
+  check("slotHitGroups: an empty lane has no targets", slotHitGroups([], 0, 400, 24.5, () => true).length === 0);
+  check("slotHitGroups: a lane with nothing editable shares no target",
+    ids(slotHitGroups(boxed.map(([x1, x2]) => ({ x1, x2, shown: true })), 0, 400, 24.5, () => false)) === "[[0],[1],[2]]");
+  const targetMembers = fn("targetMembers");
+  check("targetMembers: a shared target's members, a slot's own index, a lane's null",
+    JSON.stringify([targetMembers({ index: "3", members: "3 4" }), targetMembers({ index: "2" }),
+      targetMembers({ channel: "dhw" })]) === "[[3,4],[2],null]");
+}
+
 {
   // R9-UI-3 (#1791 D1, D2b): the header's status pill, the four stat tiles,
   // and the --hpo- token layer the card's colours now resolve through.
diff --git a/tests/card_browser.mjs b/tests/card_browser.mjs
index 0ee9f114b4..a062329a41 100644
--- a/tests/card_browser.mjs
+++ b/tests/card_browser.mjs
@@ -49,6 +49,7 @@ const require = createRequire(import.meta.url);
 const { chromium } = require("playwright");
 import {
   DEFAULT_SPACE, DEFAULT_DHW, HOUR, planStates, setupSensorStates, qaTopologies, withActuals, layoutCatalogTopo,
+  namesSlotTarget,
 } from "./card_rig.mjs";
 
 
@@ -2341,7 +2342,7 @@ try {
     targets.tile.length === 0,
     targets.tile.slice(0, 4).map((t) => `${t.cls} ${t.w.toFixed(1)}x${t.h.toFixed(1)}`).join(", "));
   const tooSmall = targets.dialog.filter((t) => Math.min(t.w, t.h) < 24 - 0.05);
-  const dialogSlots = targets.dialog.filter((t) => /slot-hit/.test(t.cls || ""));
+  const dialogSlots = targets.dialog.filter((t) => namesSlotTarget(t.cls));
   check("the dialog really offers editable slot targets to measure",
     dialogSlots.length > 0,
     `${targets.dialog.length} target(s), ${dialogSlots.length} of them slots`);
@@ -2785,16 +2786,27 @@ try {
     const inks = [...svg.querySelectorAll("rect.slot")].map((e) => ({
       x1: num(e, "x"), x2: num(e, "x") + num(e, "width"), y: num(e, "y"),
     }));
+    // A target's own runs (R11-REINTAKE-card-slot-floor: a boxed-in slot
+    // shares one): `data-members`, else `data-index`, each run's ink found by
+    // its start handle, which sits on the ink's left edge.
+    const starts = [...svg.querySelectorAll("rect.slot-handle")].filter((h) => h.dataset.edge === "start");
     const out = [];
     for (const hit of svg.querySelectorAll("rect.slot-hit")) {
       const b = hit.getBoundingClientRect();
       const hx1 = num(hit, "x"), hx2 = hx1 + num(hit, "width"), hy = num(hit, "y");
-      const mine = inks.find((i) => i.y === hy && i.x1 >= hx1 - 0.01 && i.x2 <= hx2 + 0.01);
+      const runs = (hit.dataset.members || hit.dataset.index).split(" ");
+      const ownX = starts.filter((h) => h.dataset.channel === hit.dataset.channel && runs.includes(h.dataset.index))
+        .map((h) => num(h, "x"));
+      const isOwn = (i) => i.y === hy && ownX.some((x) => Math.abs(x - i.x1) < 0.01);
+      const own = inks.filter(isOwn);
+      const mine = own.length
+        ? { x1: Math.min(...own.map((i) => i.x1)), x2: Math.max(...own.map((i) => i.x2)) }
+        : null;
       let limitL = -Infinity, limitR = Infinity;
       let covers = 0;
       for (const ink of inks) {
         if (ink.y !== hy) continue;
-        if (mine && ink.x1 === mine.x1 && ink.x2 === mine.x2) continue;
+        if (isOwn(ink)) continue;
         // The invariant: a target may never cover another slot's ink.
         if (hx1 < ink.x2 - 0.01 && hx2 > ink.x1 + 0.01) covers += 1;
         if (mine && ink.x2 <= mine.x1) limitL = Math.max(limitL, ink.x2);
diff --git a/tests/card_rig.mjs b/tests/card_rig.mjs
index 0fb14cf751..88c5b51bb3 100644
--- a/tests/card_rig.mjs
+++ b/tests/card_rig.mjs
@@ -896,3 +896,10 @@ export function cardNames(src) {
   for (const m of src.matchAll(/[.#](-?[A-Za-z_][\w-]*)/g)) out.push(["token", m[1]]);
   return out;
 }
+
+// The card's editable-slot target is the rect classed `slot-hit` (the drawn
+// `.slot` is ink). One reader for both suites: card.mjs tests lane markup for
+// it, card_browser.mjs a measured element's class attribute.
+export function namesSlotTarget(text) {
+  return /slot-hit/.test(text || "");
+}
diff --git a/tests/ci_ratchet.py b/tests/ci_ratchet.py
index 93e7a8e6d8..cfdd6190a4 100644
--- a/tests/ci_ratchet.py
+++ b/tests/ci_ratchet.py
@@ -558,6 +558,8 @@ def _walk(r: dict) -> "list[dict] | None":
     if not isinstance(jobs, list):
         raise _refusal(f"{kind} push run {r.get('id')} carries no jobs list; "
                        "--gather-runs embeds them (fail closed)")
+    if not jobs and r.get("conclusion") == "startup_failure":
+        return None  # the workflow never started: no job ran, no tests work
     counted = ((lambda n: n.startswith(TESTS_JOB_PREFIX)) if kind == "CI"
                else (lambda n: True))
     ran = [j for j in jobs if j.get("completed_at")]
@@ -664,6 +666,25 @@ def run_chain(r: dict) -> "list[str] | None":
     return chain[::-1]
 
 
+def _jobs_pages(text: str, url: str) -> list:
+    """The jobs of every page `gh api --paginate` printed back to back, each
+    page a whole `{"jobs": [...]}` document. Read the pages, never `--jq
+    '.jobs[]'`: that printed nothing for a run with no jobs (a startup_failure
+    run, 47899994413), the same bytes as a failed read, and main's ci-ratchet
+    went red on that run at 924ae2c5 and 2d1d24a48c. A page that does not
+    parse or carries no jobs list refuses (fail closed)."""
+    jobs, dec, i = [], json.JSONDecoder(), 0
+    while (i := len(text) - len(text[i:].lstrip())) < len(text):  # i: the next page's first byte
+        try:
+            page, i = dec.raw_decode(text, i)
+        except json.JSONDecodeError as e:
+            raise _refusal(f"gh api {url} printed an unparseable jobs page ({e}) (fail closed)")
+        if not isinstance(page, dict) or not isinstance(page.get("jobs"), list):
+            raise _refusal(f"gh api {url} printed a page with no jobs list (fail closed)")
+        jobs += page["jobs"]
+    return jobs
+
+
 def gather_runs(out_file, *, repo=None, runner=None, window: int = PUSH_WINDOW, sleep=None) -> int:
     """The ci-ratchet job's runs.json: the newest `window` (PUSH_WINDOW when
     grading) push runs of ci.yml and the pre-umbrella tests.yml together, each
@@ -694,8 +715,7 @@ def gather_runs(out_file, *, repo=None, runner=None, window: int = PUSH_WINDOW,
     runs = sorted(runs, key=lambda r: r.get("created_at") or "", reverse=True)[:window]
     for r in runs:
         if run_kind(r) is not None:
-            r["jobs"] = [json.loads(x) for x in api(
-                "--paginate", "--jq", ".jobs[]", JOBS_URL.format(repo=repo, run=r["id"])).splitlines() if x.strip()]
+            r["jobs"] = _jobs_pages(api("--paginate", url := JOBS_URL.format(repo=repo, run=r["id"])), url)
     Path(out_file).write_text(json.dumps({"workflow_runs": runs}))
     print(f"push runs: {len(runs)} ({sum(run_kind(r) == 'CI' for r in runs)} CI)")
     return len(runs)
@@ -1263,8 +1283,8 @@ def self_test() -> int:
             reads.append(argv)
             url = argv[-1]
             if "/jobs?" in url:
-                return subprocess.CompletedProcess(argv, 0, json.dumps(
-                    {"name": "tests / fast (3.14)", "completed_at": "2026-10-22T09:00:00Z"}) + "\n", "")
+                return subprocess.CompletedProcess(argv, 0, json.dumps({"total_count": 1, "jobs": [
+                    {"name": "tests / fast (3.14)", "completed_at": "2026-10-22T09:00:00Z"}]}), "")
             wf = url.split("/workflows/")[1].split("/")[0]
             return subprocess.CompletedProcess(argv, 0, json.dumps({"workflow_runs": listings[wf]}), "")
         n, msg = safe(lambda: gather_runs(f, repo="o/r", runner=gh))
@@ -1306,6 +1326,46 @@ def self_test() -> int:
         msg = refused(lambda: gather_runs(f, repo="o/r", runner=gh_404, sleep=naps.append))
         ck("null control: a 404 refuses after one read, no sleep",
            len(gone) == 1 and not naps and "HTTP 404" in msg, msg or "no refusal")
+        # Main red at 924ae2c5 and 2d1d24a48c (jobs 147614999783, 147714004842): run
+        # 47899994413 concluded startup_failure, its jobs read answered this page,
+        # and `--jq '.jobs[]'` turned it into no output, read as a failed read.
+        none_page = json.dumps({"total_count": 0, "jobs": []})
+
+        def gh_pages(body, rc=0, err=""):
+            def fake(argv, **kw):
+                if "/jobs?" in argv[-1] and argv[-1].endswith("/runs/1/jobs?per_page=100"):
+                    out = body
+                    if "--jq" in argv and rc == 0:  # gh's own `.jobs[]`: one line per job, none for none
+                        out = "".join(json.dumps(j) + "\n" for j in json.loads(body)["jobs"])
+                    return subprocess.CompletedProcess(argv, rc, out, err)
+                return gh(argv, **kw)
+            return fake
+        n, msg = safe(lambda: gather_runs(f, repo="o/r", runner=gh_pages(none_page), sleep=lambda _s: None))
+        got = {r["id"]: r["jobs"] for r in json.loads(f.read_text())["workflow_runs"] if "jobs" in r} if n else {}
+        ck("a run whose jobs read answers an empty jobs list gathers with no jobs (not a failed read)",
+           n == 16 and got.get(1) == [] and len(got) == 16, msg or f"n={n}")
+        two = json.dumps({"jobs": [{"name": "a"}]}) + json.dumps({"jobs": [{"name": "b"}]}) + "\n"
+        n, msg = safe(lambda: gather_runs(f, repo="o/r", runner=gh_pages(two), sleep=lambda _s: None))
+        got = {r["id"]: r["jobs"] for r in json.loads(f.read_text())["workflow_runs"] if "jobs" in r} if n else {}
+        ck("every page --paginate prints back to back is read, in order",
+           [j["name"] for j in got.get(1, [])] == ["a", "b"], msg or f"got {got.get(1)}")
+        for label, body, rc, err, want in (
+                ("an empty body", "", 0, "", "gh printed nothing"),
+                ("a whitespace-only body", " \n", 0, "", "gh printed nothing"),
+                ("a truncated page", none_page[:-3], 0, "", "unparseable jobs page"),
+                ("a page with no jobs list", json.dumps({"message": "x"}), 0, "", "no jobs list"),
+                ("a 404", "", 1, "gh: Not Found (HTTP 404)", "HTTP 404")):
+            msg = refused(lambda: gather_runs(f, repo="o/r", runner=gh_pages(body, rc, err), sleep=lambda _s: None))
+            ck(f"null: {label} on a jobs read still refuses by name", want in msg and "runs/1/jobs" in msg,
+               msg or "no refusal")
+        sf = {"id": 7, "path": ".github/workflows/ci.yml", "status": "completed", "jobs": []}
+        walked, msg = safe(lambda: _walk({**sf, "conclusion": "startup_failure"}))
+        ck("a startup_failure CI run with no jobs is out of the window (it did no tests work)",
+           walked is None and not msg, msg or f"walked {walked}")
+        for c in ("failure", "success", None):
+            msg = refused(lambda: _walk({**sf, "conclusion": c}))
+            ck(f"null: a {c} CI run with no jobs still refuses", "fail closed" in msg and "push run 7" in msg,
+               msg or "no refusal")
 
     # --- runner queue is not work (main red, CI job 121295715608) ----------
     # Run 40225415246, its timeline as the jobs API gave it (minutes from the
diff --git a/tests/closures.json b/tests/closures.json
index c90b588512..f13c973570 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -757,6 +757,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
@@ -3198,6 +3199,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
@@ -3311,6 +3313,7 @@
    "custom_components/heatpump_optimizer/presets.py",
    "custom_components/heatpump_optimizer/price_model.py",
    "custom_components/heatpump_optimizer/price_tiles.py",
+   "custom_components/heatpump_optimizer/process_worker.py",
    "custom_components/heatpump_optimizer/pump_arbiter.py",
    "custom_components/heatpump_optimizer/pump_mode.py",
    "custom_components/heatpump_optimizer/pump_schedule.py",
@@ -3324,6 +3327,7 @@
    "custom_components/heatpump_optimizer/running_signal.py",
    "custom_components/heatpump_optimizer/runs.py",
    "custom_components/heatpump_optimizer/setpoint_check.py",
+   "custom_components/heatpump_optimizer/silent_mode.py",
    "custom_components/heatpump_optimizer/slab_seed.py",
    "custom_components/heatpump_optimizer/slot_drivers.py",
    "custom_components/heatpump_optimizer/snapshots.py",
@@ -3486,6 +3490,7 @@
    "custom_components/heatpump_optimizer/whatif.py",
    "custom_components/heatpump_optimizer/wood_fuel.py",
    "tests/features_model.py",
+   "tests/golden.py",
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
@@ -3512,7 +3517,9 @@
    "tests/hastub/homeassistant/helpers/update_coordinator.py",
    "tests/hastub/homeassistant/loader.py",
    "tests/hastub/homeassistant/util/__init__.py",
-   "tests/hastub/homeassistant/util/dt.py"
+   "tests/hastub/homeassistant/util/dt.py",
+   "tests/plants.py",
+   "tests/profiles.py"
   ],
   "tests/features_plan.py": [
    "custom_components/heatpump_optimizer/__init__.py",
@@ -4929,6 +4936,7 @@
    "custom_components/heatpump_optimizer/tariff.py",
    "custom_components/heatpump_optimizer/thermal_model.py",
    "custom_components/heatpump_optimizer/topology.py",
+   "custom_components/heatpump_optimizer/translations/en.json",
    "custom_components/heatpump_optimizer/valve_store.py",
    "custom_components/heatpump_optimizer/wear.py",
    "custom_components/heatpump_optimizer/whatif.py",
@@ -6207,8 +6215,10 @@
    "dev/audit/harnesses/r11_comments_ratchet_reconcile.py",
    "dev/audit/harnesses/r11_cop_map.py",
    "dev/audit/harnesses/r11_cycle_p2_mutants.py",
+   "dev/audit/harnesses/r11_d0_solver_basins.py",
    "dev/audit/harnesses/r11_dead_state_mutants.sh",
    "dev/audit/harnesses/r11_denominator_planted.py",
+   "dev/audit/harnesses/r11_dhw_seeds_sweep.py",
    "dev/audit/harnesses/r11_fabric_alpha_tie.py",
    "dev/audit/harnesses/r11_fast_shards_balance.py",
    "dev/audit/harnesses/r11_fast_shards_mutants.py",
@@ -6226,8 +6236,10 @@
    "dev/audit/harnesses/r11_kernel_step_agree.py",
    "dev/audit/harnesses/r11_main_cancel_mutants.py",
    "dev/audit/harnesses/r11_money_currency_precedence.py",
+   "dev/audit/harnesses/r11_no_indoor_learners.py",
    "dev/audit/harnesses/r11_outside_3849_unlatched_price.py",
    "dev/audit/harnesses/r11_outside_hybrid_source.py",
+   "dev/audit/harnesses/r11_outside_runs_residue.py",
    "dev/audit/harnesses/r11_owner_cooling_autoreturn_mutants.py",
    "dev/audit/harnesses/r11_owner_criteria.py",
    "dev/audit/harnesses/r11_owner_fault_hold_mutants.py",
@@ -6235,11 +6247,13 @@
    "dev/audit/harnesses/r11_owner_fault_text.py",
    "dev/audit/harnesses/r11_owner_step_kick.py",
    "dev/audit/harnesses/r11_plan_page_inventory.py",
+   "dev/audit/harnesses/r11_prompt_cache_prefix.py",
    "dev/audit/harnesses/r11_recut_dhw_step0_residual.py",
    "dev/audit/harnesses/r11_relay_3358_skip.py",
    "dev/audit/harnesses/r11_seam_config_silent_prefill.py",
    "dev/audit/harnesses/r11_selftest_static_edge.py",
    "dev/audit/harnesses/r11_shared_files_p2_mutants.sh",
+   "dev/audit/harnesses/r11_slot_floor_null.mjs",
    "dev/audit/harnesses/r11_solve_cost_sweep.py",
    "dev/audit/harnesses/r11_toolchain_mutants.py",
    "dev/audit/harnesses/r11_two_zone_slab.py",
@@ -7593,7 +7607,7 @@
   },
   "tests/boost_duration.py": {
    "rc": 0,
-   "seconds": 7.1
+   "seconds": 1.4
   },
   "tests/card.mjs": {
    "rc": 0,
@@ -7621,7 +7635,7 @@
   },
   "tests/doc_claims.py": {
    "rc": 0,
-   "seconds": 26.0
+   "seconds": 212.3
   },
   "tests/dst_checks.py": {
    "rc": 0,
@@ -7645,7 +7659,7 @@
   },
   "tests/features_actuation.py": {
    "rc": 0,
-   "seconds": 2.3
+   "seconds": 5.6
   },
   "tests/features_inputs.py": {
    "rc": 0,
@@ -7677,7 +7691,7 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 10.1
+   "seconds": 24.0
   },
   "tests/ha_contract.py": {
    "rc": 0,
@@ -7709,7 +7723,7 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 0.8
+   "seconds": 2.1
   },
   "tests/solar_alignment.py": {
    "rc": 0,
@@ -7717,7 +7731,7 @@
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 765.3
+   "seconds": 1540.0
   },
   "tests/structure.py": {
    "rc": 0,
@@ -7725,7 +7739,7 @@
   },
   "tests/typing_ruler.py": {
    "rc": 0,
-   "seconds": 0.3
+   "seconds": 0.7
   },
   "tests/validate.py": {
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
diff --git a/tests/entities.py b/tests/entities.py
index b4aa16d6d3..30cfe57c3b 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -5363,9 +5363,6 @@ P6_CONSUMER_MODULES = {
 #: Seed fields the flow's own install legitimately leaves at the constructor
 #: default across solves, each with the reason. Not a place to park a finding.
 P6_SEED_DEFAULTS_DECLARED = {
-    "room_temperature": "no indoor thermometer: tvofi's A3(e) ruling (D8-s2-01, F7.3)",
-    "upper_floor_temperature": "no indoor thermometer: tvofi's A3(e) ruling (D8-s2-01, F7.3)",
-    "lower_floor_temperature": "no indoor thermometer: tvofi's A3(e) ruling (D8-s2-01, F7.3)",
     "buffer_tank_temperature": "the flow's install configures no buffer tank",
     "solar_radiation": "the run's clock is 00:00 UTC in January, where 0 W/m2 is the truth",
 }
diff --git a/tests/features.py b/tests/features.py
index 4389d4e025..b206ff5a24 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -42767,6 +42767,7 @@ _ET_KEYS = {
     "manual_plan_slots_overlap": {"start", "end", "next_start"}, "manual_plan_expiry_not_future": {"expires_at"},
     "manual_plan_slot_beyond_window": {"start", "hours"},
     "away_invalid_return_time": {"return_time"}, "boost_no_hot_water": {"entry_ids"},
+    "set_thermal_params_no_hot_water": {"entry_ids", "keys"},
     "boost_invalid_duration": {"field", "value", "min", "max"},
     "run_optimization_no_prices": {"entry_ids"},
     # D10-s1-02: the system-identification press's two refusals.
@@ -52702,7 +52703,7 @@ _f14_tp = {
     f: _asyncio.run(_f14_param_field(f, v))
     for f, v in _F14_PARAM_VALUES.items()
 }
-_f14_schema_keys = set(_f14_services.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema)
+_f14_schema_keys = set(_f14_services.SERVICE_SCHEMA_SET_THERMAL_PARAMS.schema) - {"entry_id"}  # routing, popped before any write
 _f14_tp_lost = [
     f for f, (foot, ok) in _f14_tp.items() if foot and not ok
 ]
diff --git a/tests/features_actuation.py b/tests/features_actuation.py
index afaacd9166..27f05d24aa 100644
--- a/tests/features_actuation.py
+++ b/tests/features_actuation.py
@@ -1977,6 +1977,164 @@ R.check(
 )
 
 
+# --- R11-D12-no-indoor-house: the cold rails with no indoor reading ---------
+R.section("R11-D12-no-indoor-house: the cold rails with no indoor reading")
+from plants import _NH_NOW, _NH_ROOMS_COLD, _NH_ROOMS_WARM, _nh_cycle, _nh_plan  # noqa: E402
+
+# The pump arbiter's cold rails (Carry 0): below COLD_RAIL_C an unknown room
+# counts as cold. With neither an indoor reading nor a room quorum the house is
+# house_level's stand-in -- here the plan's own 21.0, equal to its set-point, so
+# a rail reading it as a room sees no deficit. ``ArbiterInputs.house_measured``
+# is that unknown. Matrix: indoor present/absent x room quorum yes/no, at
+# -15 degC outside with a plan at 21.0. On two zones no room quorum measures
+# the house, since the rooms are no floor's. Each cell drives block_cold_lease,
+# boost's space floor and the hot-water lease past its cap from one real cycle.
+from heatpump_optimizer import pump_arbiter as _nh_pa  # noqa: E402
+from heatpump_optimizer import boost as _nh_boost  # noqa: E402
+_NH_ROOMS_NOQUORUM = {"climate.a": 17.0, "climate.b": None, "climate.c": None}
+
+
+def _nh_rails(indoor, rooms, two_zone=False, outdoor=-15.0, plan_c=21.0):
+    c = _nh_cycle(indoor, rooms, two_zone=two_zone, outdoor=outdoor,
+                  plan=_nh_plan([plan_c] * 8, start=_NH_NOW - timedelta(minutes=15)))
+    inp = c.arbiter_inputs()
+    held = _nh_pa.ArbiterState()
+    held.dhw_since = _NH_NOW - timedelta(hours=2)
+    return (inp.house_measured, _nh_pa.block_cold_lease(inp, _NH_NOW),
+            _nh_boost.block_release_reason(c, "space", _NH_NOW, inp), _nh_pa._leased(inp, held, "dhw", _NH_NOW))
+
+
+_nh_rail_cells = {
+    "indoor 22, quorum": _nh_rails(22.0, _NH_ROOMS_COLD),
+    "indoor 22, no quorum": _nh_rails(22.0, _NH_ROOMS_NOQUORUM),
+    "indoor 20, quorum": _nh_rails(20.0, _NH_ROOMS_WARM),
+    "absent, quorum warm": _nh_rails(None, _NH_ROOMS_WARM),
+    "absent, quorum cold": _nh_rails(None, _NH_ROOMS_COLD),
+    "absent, no quorum": _nh_rails(None, _NH_ROOMS_NOQUORUM),
+    "absent, no rooms": _nh_rails(None, None),
+    "two-zone, absent, quorum warm": _nh_rails(None, _NH_ROOMS_WARM, two_zone=True),
+    "two-zone, indoor 22": _nh_rails(22.0, _NH_ROOMS_WARM, two_zone=True),
+}
+R.check(
+    "R11-D12-no-indoor-house: the cold rails read a stand-in house as unknown -- below -10 degC "
+    "the lease hands space heat back, the space block releases cold and the hot-water lease ends; "
+    "an indoor reading (either quorum) and a room quorum stay the room they measure",
+    _nh_rail_cells == {
+        "indoor 22, quorum": (True, False, None, "dhw"),
+        "indoor 22, no quorum": (True, False, None, "dhw"),
+        "indoor 20, quorum": (True, True, _nh_boost.RELEASE_COLD, None),
+        "absent, quorum warm": (True, False, None, "dhw"),
+        "absent, quorum cold": (True, True, _nh_boost.RELEASE_COLD, None),
+        "absent, no quorum": (False, True, _nh_boost.RELEASE_COLD, None),
+        "absent, no rooms": (False, True, _nh_boost.RELEASE_COLD, None),
+        "two-zone, absent, quorum warm": (False, True, _nh_boost.RELEASE_COLD, None),
+        "two-zone, indoor 22": (True, False, None, "dhw"),
+    },
+    str(_nh_rail_cells),
+)
+
+
+# Carry 978065f9 (R11-D12-no-indoor-learners): the duty-switch learner opens
+# an episode only on a space write with target_demand, the room under the plan.
+# A stand-in house is no room: with no indoor reading and no quorum the cycle
+# holds 21.0, and a plan at 22.0 would read that as demand. The room is
+# ``ArbiterInputs.room_c``, as the rails read it.
+def _nh_demand(indoor, rooms, two_zone=False):
+    c = _nh_cycle(indoor, rooms, two_zone=two_zone)
+    c._optimization_result = _nh_plan([22.0] * 8, start=_NH_NOW - timedelta(minutes=15))
+    held = _nh_pa.ArbiterState()
+    held.written["mode"] = (_nh_pa.pump_mode.MODE_HEAT, _NH_NOW)
+    seen, real = [], _nh_pa.duty_switch.note_mode_write
+    _nh_pa.duty_switch.note_mode_write = lambda learner, now, old, mode, ctx: seen.append(ctx.target_demand)
+    try:
+        _nh_pa._report_write(None, _nh_boost.held_for(c), held, c.arbiter_inputs(), "mode", None, _NH_NOW,
+                             _nh_pa.PumpCommand(mode=_nh_pa.pump_mode.MODE_HEAT, dhw_setpoint=None, space_setpoint=30.0))
+    finally:
+        _nh_pa.duty_switch.note_mode_write = real
+    return seen
+
+
+_nh_demands = {
+    "indoor 21": _nh_demand(21.0, None), "indoor 23": _nh_demand(23.0, None),
+    "absent, quorum cold": _nh_demand(None, _NH_ROOMS_COLD), "absent, quorum warm": _nh_demand(None, _NH_ROOMS_WARM),
+    "absent, no quorum": _nh_demand(None, _NH_ROOMS_NOQUORUM), "absent, no rooms": _nh_demand(None, None),
+    "two-zone, absent, quorum cold": _nh_demand(None, _NH_ROOMS_COLD, two_zone=True),
+}
+R.check(
+    "R11-D12-no-indoor-learners: the duty-switch learner's space demand reads a measured room under the "
+    "plan's 22.0 (indoor 21, a cold quorum) and none from a warm one or from the 21.0 stand-in (no "
+    "quorum, no rooms, two zones)",
+    _nh_demands == {
+        "indoor 21": [True], "indoor 23": [False], "absent, quorum cold": [True], "absent, quorum warm": [False],
+        "absent, no quorum": [False], "absent, no rooms": [False], "two-zone, absent, quorum cold": [False],
+    },
+    str(_nh_demands),
+)
+
+
+# arbiter_inputs reads the disinfection memo by attribute (the payment for the
+# house_measured line): True only on a True memo, never on None.
+_nh_dis = _nh_cycle(None, None)
+_nh_memo = {}
+for _nh_m in (None, False, True):
+    _nh_dis._legionella.disinfect.memo = _nh_m
+    _nh_memo[_nh_m] = _nh_dis.arbiter_inputs().disinfecting
+R.check(
+    "R11-D12-no-indoor-house: the arbiter's disinfecting flag is the legionella guard's memo, True only on True",
+    _nh_memo == {None: False, False: False, True: True},
+    str(_nh_memo),
+)
+
+# Boost's room floor (the space block releases at 15.0 + 0.3 degC) at 5 degC
+# outside: a plan at 15.0 is the stand-in with no quorum, not a room at the floor.
+_NH_ROOMS_FLOOR = {"climate.a": 15.0, "climate.b": 15.2}
+_nh_floor = {k: _nh_rails(i, r, outdoor=5.0, plan_c=15.0)[2] for k, i, r in (
+    ("indoor 15", 15.0, _NH_ROOMS_NOQUORUM), ("absent, quorum at the floor", None, _NH_ROOMS_FLOOR),
+    ("absent, no quorum", None, _NH_ROOMS_NOQUORUM))}
+R.check(
+    "R11-D12-no-indoor-house: boost's room floor releases the space block on a measured house at "
+    "the floor (indoor or room quorum), never on the plan's stand-in",
+    _nh_floor == {"indoor 15": _nh_boost.RELEASE_ROOM, "absent, quorum at the floor": _nh_boost.RELEASE_ROOM,
+                  "absent, no quorum": None},
+    str(_nh_floor),
+)
+
+# The merge with main's resume margins (boost.RESUME_ROOM_K, RESUME_OUTDOOR_K):
+# a held-off space block resumes only past each threshold plus its margin, and
+# the stand-in house stays unknown there too. Cells (resume, plain): the room
+# floor 0.2 K above its line (plan 15.5 at 5 degC); the cold lease 0.3 K over a
+# 21.0 plan at -15 degC; and 0.5 K above the cold rail with a warm room.
+def _nh_resume(indoor, rooms, outdoor, plan_c):
+    c = _nh_cycle(indoor, rooms, outdoor=outdoor, plan=_nh_plan([plan_c] * 8, start=_NH_NOW - timedelta(minutes=15)))
+    inp = c.arbiter_inputs()
+    return tuple(_nh_boost.block_release_reason(c, "space", _NH_NOW, inp, resume=r) for r in (True, False))
+
+
+_NH_RAIL_NEAR = _nh_pa.COLD_RAIL_C + 0.5
+_nh_resumes = {
+    "floor, indoor 15.5": _nh_resume(15.5, None, 5.0, 15.5),
+    "floor, absent, no quorum": _nh_resume(None, _NH_ROOMS_NOQUORUM, 5.0, 15.5),
+    "cold, indoor 21.3": _nh_resume(21.3, None, -15.0, 21.0),
+    "cold, absent, no quorum": _nh_resume(None, _NH_ROOMS_NOQUORUM, -15.0, 21.0),
+    "near rail, indoor 23": _nh_resume(23.0, None, _NH_RAIL_NEAR, 21.0),
+    "near rail, absent, no quorum": _nh_resume(None, _NH_ROOMS_NOQUORUM, _NH_RAIL_NEAR, 21.0),
+}
+R.check(
+    "R11-D12-no-indoor-learners x resume margins: a held-off space block's resume test widens a measured "
+    "room's floor and cold lease by their margins, never reads the stand-in as a room at the floor, and "
+    "below the widened rail reads it as unknown (cold)",
+    _nh_resumes == {
+        "floor, indoor 15.5": (_nh_boost.RELEASE_ROOM, None),
+        "floor, absent, no quorum": (None, None),
+        "cold, indoor 21.3": (_nh_boost.RELEASE_COLD, None),
+        "cold, absent, no quorum": (_nh_boost.RELEASE_COLD, _nh_boost.RELEASE_COLD),
+        "near rail, indoor 23": (None, None),
+        "near rail, absent, no quorum": (_nh_boost.RELEASE_COLD, None),
+    },
+    str(_nh_resumes),
+)
+
+
 
 R.section("R11-SEAM-product-text: the diagnose button's refusal carries no worker text (#3798)")
 # The button's twin of the diagnose_interval action's check in
diff --git a/tests/features_inputs.py b/tests/features_inputs.py
index 85ed44a0b6..51db513ca1 100644
--- a/tests/features_inputs.py
+++ b/tests/features_inputs.py
@@ -329,6 +329,200 @@ R.check("the options flow offers the sensor once, beside the tank-room number on
         _br_rfield == [("building", "plant_room", _br_cf._STORED)], f"{_br_rfield}")
 
 
+# --- R11-D12-no-indoor-house: with no indoor reading, what the house is ------
+# P2-G1 (D12 survey pass 2): with no indoor reading ``state.room_temperature``
+# kept ThermalState's 21.0 default, and the solve's start, the room lift's
+# house, the space-pump rail and away's recovery read it as the house.
+# ``coordinator.house_level`` is now the one seed. It takes the indoor reading.
+# Without one it takes the room list's mean under its quorum (``rooms.house_c``,
+# single zone only). Without that it takes the previous plan's trajectory of
+# the indoor sensor, as a tank is seeded, and with none of them the value held.
+R.section("R11-D12-no-indoor-house: the house with no indoor reading")
+from heatpump_optimizer import coordinator as _nh_cm  # noqa: E402
+from heatpump_optimizer import rooms as _nh_rooms  # noqa: E402
+from heatpump_optimizer import away as _nh_away  # noqa: E402
+from heatpump_optimizer.inputs import InputReading as _NhReading  # noqa: E402
+from plants import _NH_NOW, _NH_ROOMS_COLD, _NH_ROOMS_WARM, _nh_await, _nh_cycle, _nh_plan  # noqa: E402
+
+
+def _nh_room(entity, temp, target, problem=None):
+    """One room thermostat's reading, in heat mode."""
+    return _nh_rooms.RoomReading(entity_id=entity, temperature_c=temp, target_c=target,
+                                 hvac_mode="heat", problem=problem)
+
+
+_NH_OK = _NhReading(key="indoor", entity_id="sensor.indoor", value=19.0)
+_NH_ABSENT = _NhReading(key="indoor", entity_id=None, problem="not_configured")
+_NH_STALE = _NhReading(key="indoor", entity_id="sensor.indoor", value=19.0, problem="stale")
+_NH_COLD = (_nh_room("climate.a", 17.0, 22.0), _nh_room("climate.b", 17.5, 22.0))
+_NH_WARM = (_nh_room("climate.a", 22.5, 22.0), _nh_room("climate.b", 23.0, 22.0))
+_NH_NOQUORUM = (_nh_room("climate.a", 17.0, 22.0), _nh_room("climate.b", None, 22.0, problem="stale"),
+                _nh_room("climate.c", None, 22.0, problem="unavailable"))
+
+
+_NH_PLAN = _nh_plan([20.0, 20.4, 20.8])
+_NH_PLAN_2Z = _nh_plan([20.0, 20.4, 20.8], upper=[19.5, 19.7, 19.9])
+_NH_AT = _NH_NOW + timedelta(minutes=20)
+_nh_rows = {
+    "indoor ok, rooms cold": _nh_cm.house_level(_NH_OK, _NH_COLD, _NH_PLAN, False, _NH_AT, 21.5),
+    "absent, rooms cold": _nh_cm.house_level(_NH_ABSENT, _NH_COLD, _NH_PLAN, False, _NH_AT, 21.5),
+    "absent, rooms warm": _nh_cm.house_level(_NH_ABSENT, _NH_WARM, _NH_PLAN, False, _NH_AT, 21.5),
+    "absent, one room": _nh_cm.house_level(_NH_ABSENT, _NH_COLD[:1], None, False, _NH_AT, 21.5),
+    "stale, rooms cold": _nh_cm.house_level(_NH_STALE, _NH_COLD, None, False, _NH_AT, 21.5),
+    "absent, no quorum, plan": _nh_cm.house_level(_NH_ABSENT, _NH_NOQUORUM, _NH_PLAN, False, _NH_AT, 21.5),
+    "absent, no quorum, no plan": _nh_cm.house_level(_NH_ABSENT, _NH_NOQUORUM, None, False, _NH_AT, 21.5),
+    "absent, no rooms, plan": _nh_cm.house_level(_NH_ABSENT, (), _NH_PLAN, False, _NH_AT, 21.5),
+    "stale, no rooms, no plan": _nh_cm.house_level(_NH_STALE, (), None, False, _NH_AT, 21.5),
+    "two-zone, rooms cold, plan": _nh_cm.house_level(_NH_ABSENT, _NH_COLD, _NH_PLAN_2Z, True, _NH_AT, 21.5),
+    "two-zone, plan without floors": _nh_cm.house_level(_NH_ABSENT, _NH_COLD, _NH_PLAN, True, _NH_AT, 21.5),
+    "two-zone, rooms cold, no plan": _nh_cm.house_level(_NH_ABSENT, _NH_COLD, None, True, _NH_AT, 21.5),
+    "two-zone, indoor ok": _nh_cm.house_level(_NH_OK, _NH_COLD, _NH_PLAN_2Z, True, _NH_AT, 21.5),
+}
+R.check(
+    "R11-D12-no-indoor-house: the house is the indoor reading; without one the rooms' mean "
+    "under quorum on one zone; without that the previous plan's sensor trajectory at the "
+    "covering step (the upper floor's on a two-zone model); else the value held, never a default",
+    _nh_rows == {
+        "indoor ok, rooms cold": 19.0, "absent, rooms cold": 17.25, "absent, rooms warm": 22.75,
+        "absent, one room": 17.0, "stale, rooms cold": 17.25, "absent, no quorum, plan": 20.4,
+        "absent, no quorum, no plan": 21.5, "absent, no rooms, plan": 20.4,
+        "stale, no rooms, no plan": 21.5, "two-zone, rooms cold, plan": 19.7,
+        "two-zone, plan without floors": 21.5, "two-zone, rooms cold, no plan": 21.5,
+        "two-zone, indoor ok": 19.0,
+    },
+    str(_nh_rows),
+)
+
+
+_nh_cyc = {
+    "indoor 21, rooms cold": _nh_cycle(21.0, _NH_ROOMS_COLD),
+    "absent, rooms cold": _nh_cycle(None, _NH_ROOMS_COLD),
+    "absent, rooms warm": _nh_cycle(None, _NH_ROOMS_WARM),
+    "stale indoor, rooms cold": _nh_cycle(21.0, _NH_ROOMS_COLD, stale=True),
+    "absent, no rooms, plan": _nh_cycle(None, None, plan=_nh_plan([20.0, 20.6])),
+    "absent, no rooms, no plan": _nh_cycle(None, None),
+    "two-zone, rooms cold, no plan": _nh_cycle(None, _NH_ROOMS_COLD, two_zone=True),
+}
+R.check(
+    "R11-D12-no-indoor-house: one real input read writes the house to the room and the upper "
+    "floor; the climate entity's flag stays the indoor thermometer's (False with no fresh "
+    "reading); indoor 21 is the null control, 21.0 with no source the unchanged default",
+    {k: c._nh_err is None and c._nh for k, c in _nh_cyc.items()} == {
+        "indoor 21, rooms cold": (21.0, 21.0, True),
+        "absent, rooms cold": (17.25, 17.25, False),
+        "absent, rooms warm": (22.75, 22.75, False),
+        "stale indoor, rooms cold": (17.25, 17.25, False),
+        "absent, no rooms, plan": (20.0, 20.0, False),
+        "absent, no rooms, no plan": (21.0, 21.0, False),
+        "two-zone, rooms cold, no plan": (21.0, 21.0, False),
+    },
+    str({k: (c._nh_err, c._nh) for k, c in _nh_cyc.items()}),
+)
+
+# Readers. The solve's start state and the room lift's house (lift on and off):
+# rooms 17/17.5 against 22.5/23 with no indoor sensor must move both.
+
+
+def _nh_solve(c):
+    midnight = _NH_NOW.replace(hour=0)
+    c._prices = [{"total": 0.6 + 0.5 * (h % 12) / 12.0, "level": "NORMAL",
+                  "starts_at": (midnight + timedelta(hours=h)).isoformat()} for h in range(48)]
+    _nh_await(c, "async_run_optimization")
+    r = c._optimization_result
+    held = _nh_rooms.lift_of(c)
+    return (None if r is None else round(r.room_temp_trajectory[0], 2),
+            None if held is None else (round(held.anchor_c, 2), held.gate))
+
+
+_nh_solves = {
+    name: _nh_solve(_nh_cycle(indoor, rooms, room_lift_enabled=lift))
+    for name, indoor, rooms, lift in (
+        ("absent, cold, lift on", None, _NH_ROOMS_COLD, True),
+        ("absent, warm, lift on", None, _NH_ROOMS_WARM, True),
+        ("absent, cold, lift off", None, _NH_ROOMS_COLD, False),
+        ("indoor 21, cold, lift on", 21.0, _NH_ROOMS_COLD, True),
+    )
+}
+R.check(
+    "R11-D12-no-indoor-house: the solve starts from the rooms' mean with no indoor sensor, "
+    "and the lift anchors on it (house less the 19.0 floor); lift off gates 'disabled'; the "
+    "indoor reading wins with rooms cold",
+    _nh_solves == {
+        "absent, cold, lift on": (17.25, (-1.75, None)),
+        "absent, warm, lift on": (22.75, (3.75, None)),
+        "absent, cold, lift off": (17.25, (0.0, "disabled")),
+        "indoor 21, cold, lift on": (21.0, (2.0, None)),
+    },
+    str(_nh_solves),
+)
+
+# Away's recovery estimate reads the published state: a cold house needs hours,
+# a warm one none.
+_nh_rec = {
+    k: _nh_away.estimate_recovery_hours(
+        _nh_cyc[k]._thermal_model, getattr(_nh_cyc[k], "_ctx", _nh_cyc[k])._current_state, 21.0, 5.0)
+    for k in ("absent, rooms cold", "absent, rooms warm")
+}
+R.check(
+    "R11-D12-no-indoor-house: away's recovery estimate reads the rooms' house: hours from "
+    "17.25 degC, none from 22.75 degC",
+    _nh_rec["absent, rooms cold"] > 0.0 and _nh_rec["absent, rooms warm"] == 0.0,
+    str(_nh_rec),
+)
+
+# The space-pump rail: no heat planned, 5 degC outside; a house near the 19.0
+# floor keeps the pump on, a warm one lets it trim; no pump mapped, no write.
+
+
+def _nh_rail(rooms, pump=True):
+    # An idle plan covering now (rooms present, so it seeds nothing).
+    c = _nh_cycle(None, rooms, plan=_nh_plan([20.0] * 8, start=_NH_NOW - timedelta(minutes=15)),
+                  **({"space_circulation_pump_entity": "switch.space"} if pump else {}))
+    calls = []
+
+    async def _spy(hass, entry, config, which, on, reason):
+        calls.append((which, on, reason))
+
+    real = _nh_cm.circulation.command
+    _nh_cm.circulation.command = _spy
+    try:
+        _nh_await(c, "_async_drive_pumps")
+    finally:
+        _nh_cm.circulation.command = real
+    return [(on, reason.split(" within")[0].split(";")[0]) for which, on, reason in calls if which == _nh_cm.circulation.SPACE]
+
+
+_nh_rail_rows = {
+    "cold": _nh_rail(_NH_ROOMS_COLD), "warm": _nh_rail(_NH_ROOMS_WARM),
+    "no pump": _nh_rail(_NH_ROOMS_COLD, pump=False),
+}
+R.check(
+    "R11-D12-no-indoor-house: the space-pump rail reads the rooms' house: on near the floor, "
+    "trimmed when warm, nothing written with no pump mapped",
+    _nh_rail_rows == {
+        "cold": [(True, "a zone is")],
+        "warm": [(False, "provably idle and warm")],
+        "no pump": [],
+    },
+    str(_nh_rail_rows),
+)
+
+# The curve learner's comfort evidence: a whole room list stands in for the
+# indoor sensor (R11-D12-no-indoor-learners), one unusable room does not.
+_nh_curve = {}
+for _nh_k, _nh_ind, _nh_rl in (("absent", None, _NH_ROOMS_COLD), ("indoor 21", 21.0, _NH_ROOMS_COLD),
+                               ("absent, a room unread", None, {**_NH_ROOMS_COLD, "climate.c": None})):
+    _nh_c = _nh_cycle(_nh_ind, _nh_rl, curve_learning_enabled=True)
+    _nh_curve[_nh_k] = _nh_c._curve_day_worst
+R.check(
+    "R11-D12-no-indoor-house: the curve learner records the day's margin from the whole room "
+    "list with no indoor sensor (17.25 less the 19.0 floor), from the indoor reading with one, "
+    "and nothing while a room of the list is unread",
+    _nh_curve == {"absent": -1.75, "indoor 21": 2.0, "absent, a room unread": None},
+    str(_nh_curve),
+)
+
+
 R.section("R11-D12-wood-plant Part A: the mix law's no-mix guard and the rises the pump's own heat explains")
 # Design 3047aee6 (approved at 7a6cec5d) W1a and W6b-d. The owner is external_heat (the guard in
 # ExternalHeatDetector._update_displacement, the flags through refused_rises); the coordinator only
diff --git a/tests/features_model.py b/tests/features_model.py
index 43bb327f2d..6d489bbfa2 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -399,6 +399,317 @@ R.check("a baseline key reads as its bucket and curve, writes back as itself, an
         and (_cm_law.lift_curve(None), _cm_law.lift_curve(_cm_model().params.cop_map)) == ("lift", "maplift"),
         f"{[_cm_law.baseline_bucket(k) for k in _CM_KEYS]} {_cm_unknown}")
 
+
+# --- R11-D12-no-indoor-learners: the learners' evidence with no indoor sensor --
+# Design ec9e6994aa: with no indoor entity, a single-zone model and a room list,
+# the house learner, curve comfort, the one-step and lead-time accuracy, and the
+# drift watch's input health read the whole list's mean. They do so only while
+# every room reads usably at both ends of the interval (``rooms.whole_since``).
+# Else the rooms-partial freeze; no list or two-zone keeps not_configured.
+R.section("R11-D12-no-indoor-learners: the learners' evidence with no indoor sensor")
+import asyncio as _nl_aio  # noqa: E402
+from datetime import datetime as _NlDatetime, timedelta  # noqa: E402
+
+from harness import UTC as _NL_UTC  # noqa: E402
+from plants import _t2_coord  # noqa: E402
+from homeassistant.util import dt as _nl_dt  # noqa: E402
+from heatpump_optimizer import coordinator as _nl_cm  # noqa: E402
+from heatpump_optimizer import rooms as _nl_rooms  # noqa: E402
+from heatpump_optimizer.const import CONF_ROOM_TEMPERATURE_ENTITIES as _NL_KEY  # noqa: E402
+from heatpump_optimizer.optimizer import OptimizationResult as _NlResult  # noqa: E402
+from heatpump_optimizer.thermal_model import ThermalState as _NlState  # noqa: E402
+from heatpump_optimizer import sysid as _nl_sysid  # noqa: E402
+from heatpump_optimizer import thermal_model as _nl_tm  # noqa: E402
+from heatpump_optimizer.snapshots import BIAS_TRIP_DAYS as _NL_TRIP  # noqa: E402
+
+
+def _nl_plan(room, start):
+    """A plan whose room trajectory is ``room`` from ``start``, 15 min steps."""
+    n = len(room)
+    return _NlResult(
+        power_schedule=[0.0] * n, room_temp_trajectory=list(room), slab_temp_trajectory=list(room),
+        timestamps=[start + timedelta(minutes=15 * i) for i in range(n)], prices=[0.0] * n,
+        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
+        optimal_setpoints=list(room), status="optimal",
+    )
+
+
+_NL_PARTIAL, _NL_UNCONF = _nl_tm.ROOMS_PARTIAL_FREEZE, _nl_tm.INDOOR_UNCONFIGURED_FREEZE
+
+
+def _nl_list(temps):
+    """A room list: a float reads, None is a stale room."""
+    return tuple(_nl_rooms.RoomReading(entity_id=f"climate.r{i}", temperature_c=t, target_c=22.0, hvac_mode="heat",
+                                 problem=None if t is not None else "stale")
+                 for i, t in enumerate(temps))
+
+
+# The list cases, at the design's two ends: one room and twenty.
+_NL_ONE, _NL_ONE_OFF = _nl_list([20.9]), _nl_list([None])
+_NL_20 = _nl_list([20.4, 21.4] * 10)
+_NL_20_11 = _nl_list([20.4, 21.4] * 5 + [20.9] + [None] * 9)
+_NL_20_9 = _nl_list([20.4, 21.4] * 4 + [20.9] + [None] * 11)
+_nl_whole = {
+    "one read": _nl_rooms.whole_c(_NL_ONE, False), "one unread": _nl_rooms.whole_c(_NL_ONE_OFF, False),
+    "20 whole": _nl_rooms.whole_c(_NL_20, False), "11 of 20 (quorum)": _nl_rooms.whole_c(_NL_20_11, False),
+    "9 of 20": _nl_rooms.whole_c(_NL_20_9, False), "20 whole, two-zone": _nl_rooms.whole_c(_NL_20, True),
+    "no list": _nl_rooms.whole_c((), False),
+}
+R.check(
+    "R11-D12-no-indoor-learners: rooms.whole_c is the whole list's mean, and rooms.house_c's "
+    "when whole; None with one room unusable, quorum met or not, on a two-zone model, or no list",
+    {k: None if v is None else round(v, 9) for k, v in _nl_whole.items()} == {
+        "one read": 20.9, "one unread": None, "20 whole": 20.9, "11 of 20 (quorum)": None,
+        "9 of 20": None, "20 whole, two-zone": None, "no list": None,
+    } and _nl_whole["20 whole"] == _nl_rooms.house_c(_NL_20, False, 0.0)
+    and _nl_rooms.house_c(_NL_20_11, False, 0.0) is not None,
+    str(_nl_whole),
+)
+_nl_pred = {
+    (indoor, whole): _nl_tm.learner_room_unread({"indoor_temp_entity": "sensor.indoor"} if indoor else {}, whole)
+    for indoor in (True, False) for whole in (None, True, False)
+}
+R.check(
+    "R11-D12-no-indoor-learners: learner_room_unread: an indoor entity answers None whatever the "
+    "list; without one, no list evidence (None) is not_configured, whole None, partial rooms_partial; "
+    "config None invents nothing",
+    _nl_pred == {(True, None): None, (True, True): None, (True, False): None,
+                 (False, None): _NL_UNCONF, (False, True): None, (False, False): _NL_PARTIAL}
+    and _nl_tm.learner_room_unread(None, False) is None,
+    str(_nl_pred),
+)
+
+_NL_T1 = _NlDatetime(2026, 2, 1, 3, 0, 0, tzinfo=_NL_UTC)  # dark: the house learner replays only dark intervals
+_NL_STATE = _NlState(room_temperature=21.0, upper_floor_temperature=21.0, lower_floor_temperature=20.0,
+                         slab_temperature=27.0, outdoor_temperature=-5.0)
+_NL_TWO_ZONE = {"upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0,
+                "lower_floor_temp_entity": "sensor.lower"}
+
+
+def _nl_coord(opening, now, *, indoor=False, two_zone=False, **config):
+    """A coordinator one interval (0.5 h to _NL_T1) after a baseline at which the list
+    read ``opening``; it reads ``now`` at _NL_T1. The house is the whole mean, as
+    ``house_level`` writes it, else 20.9 (the indoor reading, or a stand-in)."""
+    cfg = {"outdoor_temp_entity": "sensor.outdoor", "curve_learning_enabled": True, **(_NL_TWO_ZONE if two_zone else {}), **config}
+    if indoor:
+        cfg["indoor_temp_entity"] = "sensor.indoor"
+    if now:
+        cfg[_NL_KEY] = [r.entity_id for r in now]
+    c = _t2_coord(**cfg)
+    c._current_state = replace(_NL_STATE)
+    _nl_rooms.record(c, opening or ())
+    _nl_dt.freeze(_NL_T1 - timedelta(hours=0.5))
+    try:
+        c._close_fabric_interval()  # the baseline, and the list's bit beside it (F1)
+    finally:
+        _nl_dt.freeze(None)
+    _nl_rooms.record(c, now or ())
+    house = _nl_rooms.whole_c(now or (), two_zone)
+    observed = 20.9 if house is None else house
+    c._current_state = replace(_NL_STATE, room_temperature=observed, upper_floor_temperature=observed)
+    c._current_action = {"power": 2.0}
+    c._mode = _nl_cm.MODE_AUTO
+    return c
+
+
+def _nl_at(c, call):
+    _nl_dt.freeze(_NL_T1)
+    try:
+        return call()
+    finally:
+        _nl_dt.freeze(None)
+
+
+def _nl_outputs(c):
+    """Every output the design names, for one coordinator, at _NL_T1."""
+    ctx = getattr(c, "_ctx", c)
+    out = {"health": c._inputs_unhealthy()}
+    # Curve comfort: a day's margin recorded or not (before the close, as the cycle runs it).
+    _nl_at(c, lambda: c._track_curve_comfort(_NL_T1))
+    out["curve"] = c._curve_day_worst is not None
+    # One-step sample and lead score: a promise 0.6 K warm settles now.
+    c._accuracy.note_lead_prediction(_NL_T1, 3.0, ctx._current_state.room_temperature + 0.6)
+    c._pending_prediction = {"when": _NL_T1 - timedelta(minutes=30), "predicted_temp": 21.0, "power": 2.0}
+    _nl_at(c, c._record_accuracy)
+    sample = c._accuracy.samples[-1] if c._accuracy.samples else None
+    out["sample"] = None if sample is None or sample.actual_temp is None else round(sample.actual_temp, 6)
+    out["lead scored"] = not c._accuracy.lead_pending
+    # The house learner, last: its interval is the one the rig closed.
+    interval = _nl_at(c, c._close_fabric_interval)
+    clean = _nl_at(c, lambda: _nl_aio.run(c._async_learn_house_heat_loss(interval)))
+    out["house"] = (c._house_heat_loss_samples, c._learner_freezes.last, clean)
+    out["sysid"] = _nl_sysid.hold_reason(getattr(c, "_pump_signals", None), None, ctx._config, _NL_T1)
+    return out
+
+
+_NL_ROWS = {  # the design's D12 matrix rows 1-10
+    "1 indoor, no list": dict(opening=None, now=None, indoor=True),
+    "2 indoor, list whole": dict(opening=_NL_20, now=_NL_20, indoor=True),
+    "2 indoor, list partial": dict(opening=_NL_20_11, now=_NL_20_11, indoor=True),
+    "3 no indoor, no list": dict(opening=None, now=None),
+    "4 one room read": dict(opening=_NL_ONE, now=_NL_ONE),
+    "5 one room unread": dict(opening=_NL_ONE, now=_NL_ONE_OFF),
+    "6 20 rooms whole": dict(opening=_NL_20, now=_NL_20),
+    "7 11 of 20 (quorum)": dict(opening=_NL_20_11, now=_NL_20_11),
+    "8 9 of 20": dict(opening=_NL_20_9, now=_NL_20_9),
+    "9 whole now, partial at baseline": dict(opening=_NL_20_11, now=_NL_20),
+    "10 two-zone, list whole": dict(opening=_NL_20, now=_NL_20, two_zone=True),
+}
+_nl_rows = {k: _nl_outputs(_nl_coord(**v)) for k, v in _NL_ROWS.items()}
+_NL_LEARNS = {"health": None, "curve": True, "sample": 20.9, "lead scored": True, "house": (1, None, True)}
+_NL_HELD = {"health": _NL_PARTIAL, "curve": False, "sample": None, "lead scored": False,
+            "house": (0, _NL_PARTIAL, False), "sysid": _NL_UNCONF}
+_NL_UNSET = {"health": None, "curve": False, "sample": None, "lead scored": False,
+             "house": (0, _NL_UNCONF, False), "sysid": _NL_UNCONF}
+R.check(
+    "R11-D12-no-indoor-learners: the D12 matrix (indoor x list x quorum x zones), each output: "
+    "an indoor install learns from its sensor whatever the list (rows 1-2); no indoor and no "
+    "list, or two-zone, stays not_configured with healthy inputs (3, 10); one room or twenty "
+    "whole at both ends learn from the mean -- house fold, curve day, one-step sample 20.9, lead "
+    "scored, span clean (4, 6); one room unusable, quorum met or not, or partial at the baseline "
+    "learn nothing and the day is unhealthy (5, 7-9; 9 leaves the counter span unclean, F2); the "
+    "experiment holds as not_configured on every no-indoor row (R2)",
+    _nl_rows == {
+        "1 indoor, no list": {**_NL_LEARNS, "sysid": None},
+        "2 indoor, list whole": {**_NL_LEARNS, "sysid": None},
+        "2 indoor, list partial": {**_NL_LEARNS, "sysid": None},
+        "3 no indoor, no list": _NL_UNSET,
+        "4 one room read": {**_NL_LEARNS, "sysid": _NL_UNCONF},
+        "5 one room unread": _NL_HELD,
+        "6 20 rooms whole": {**_NL_LEARNS, "sysid": _NL_UNCONF},
+        "7 11 of 20 (quorum)": _NL_HELD,
+        "8 9 of 20": _NL_HELD,
+        "9 whole now, partial at baseline": _NL_HELD,
+        "10 two-zone, list whole": _NL_UNSET,
+    },
+    "\n".join(f"{k}: {v}" for k, v in _nl_rows.items()),
+)
+
+
+# F1: the list's bit advances with the fabric baseline, in ``_close_fabric_interval``,
+# and nowhere else: a refresh that reads the list between two closes moves neither.
+def _nl_f1():
+    c = _nl_coord(_NL_20, _NL_20)  # a whole baseline
+    seen = {"baseline whole": (_nl_rooms.whole_since(c, False), c._last_house_sample_time)}
+    _nl_rooms.record(c, _NL_20_11)  # a refresh reads a room unusable, no close
+    seen["refresh, partial"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
+    _nl_rooms.record(c, _NL_20)  # the next refresh, whole again: the baseline was not moved
+    seen["refresh, whole"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
+    _nl_rooms.record(c, _NL_20_11)
+    _nl_at(c, c._close_fabric_interval)  # a close on a partial list
+    _nl_rooms.record(c, _NL_20)
+    seen["closed partial, now whole"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
+    _nl_at(c, c._close_fabric_interval)  # the interval closing now opened partial
+    seen["one more close"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
+    _nl_dt.freeze(_NL_T1 + timedelta(hours=0.5))
+    try:
+        c._close_fabric_interval()
+    finally:
+        _nl_dt.freeze(None)
+    seen["two closes whole"] = (_nl_rooms.whole_since(c, False), c._last_house_sample_time)
+    return seen
+
+
+_nl_f1_seen = _nl_f1()
+_NL_T0 = _NL_T1 - timedelta(hours=0.5)
+R.check(
+    "R11-D12-no-indoor-learners F1: the list's baseline bit and the house sample advance "
+    "together, at a close only: a refresh reading a room unusable and then whole again leaves "
+    "the baseline whole; a close on a partial list makes the next interval partial until a "
+    "close on a whole one opens the interval after it",
+    _nl_f1_seen == {
+        "baseline whole": (True, _NL_T0), "refresh, partial": (False, _NL_T0),
+        "refresh, whole": (True, _NL_T0), "closed partial, now whole": (True, _NL_T1),
+        "one more close": (False, _NL_T1),
+        "two closes whole": (True, _NL_T1 + timedelta(hours=0.5)),
+    },
+    str(_nl_f1_seen),
+)
+
+
+# Row 11: lead filing (design-verdict 326001f137, fixer note 1). At rooms partial the
+# solve files no room lead promise; the tank's lead record and the day-ahead
+# replay's promise are filed as on every other install (the replay's measured
+# line is the one-step sample, which the gate above already withholds).
+def _nl_file(opening, now, **kw):
+    c = _nl_coord(opening, now, **kw)
+    c._dhw_probe_temperature = lambda: 50.0
+    mid = _NL_T1.replace(hour=0)  # PROMISE_HOUR: the solve that files the day's promise
+    plan = replace(_nl_plan([20.9] * 100, mid), dhw_temp_trajectory=[50.0 + 0.01 * i for i in range(100)])
+    _nl_at(c, lambda: c._file_lead_predictions(plan, mid))
+    return (len(c._accuracy.lead_pending), list(c._dhw_accuracy.lead_pending), sorted(c._accuracy.promises))
+
+
+_nl_files = {k: _nl_file(**_NL_ROWS[k]) for k in (
+    "1 indoor, no list", "3 no indoor, no list", "6 20 rooms whole", "7 11 of 20 (quorum)",
+    "9 whole now, partial at baseline")}
+_nl_tank, _nl_promise = _nl_files["1 indoor, no list"][1], _nl_files["1 indoor, no list"][2]
+R.check(
+    "R11-D12-no-indoor-learners row 11: at rooms partial no room lead promise is filed; an "
+    "indoor install, a no-list install and a whole list file every bucket; the tank's lead "
+    "record and the replay's promise are identical on every row",
+    {k: v[0] for k, v in _nl_files.items()} == {
+        "1 indoor, no list": 5, "3 no indoor, no list": 5, "6 20 rooms whole": 5,
+        "7 11 of 20 (quorum)": 0, "9 whole now, partial at baseline": 0}
+    and len(_nl_tank) == 5 and len(_nl_promise) == 1
+    and all(v[1] == _nl_tank and v[2] == _nl_promise for v in _nl_files.values()),
+    str({k: (v[0], len(v[1]), v[2]) for k, v in _nl_files.items()}),
+)
+
+
+# Row 12 (R1): the drift watch. A model 0.6 K warm against a whole list for six
+# days alarms and justifies the rollback. One partial heartbeat (the first,
+# before any sample, which takes the weekly snapshot) still alarms. The snapshot
+# is then tagged unhealthy, which best_restore skips, and no rollback is
+# justified (fixer note 2: indoor parity). The indoor install is
+# the null control; no list and no indoor is today's: no sample, no alarm.
+def _nl_drift(opening, now, partial_first=False, **kw):
+    c = _nl_coord(opening, now, **kw)
+    c._snapshots_loaded = True
+    alarm_day = None
+    for d in range(6):
+        for k in range(12):
+            at = _NL_T1 + timedelta(days=d, hours=2 * k)
+            c._pending_prediction = {"when": at - timedelta(minutes=30), "predicted_temp": 21.5, "power": 2.0}
+            _nl_dt.freeze(at)
+            try:
+                if partial_first and d == 0 and k == 0:
+                    _nl_rooms.record(c, _NL_20_11)
+                if k in (0, 11):  # two heartbeats a day: the day's health is worst-of-day
+                    _nl_aio.run(c._async_watch_learning_drift())
+                    _nl_rooms.record(c, now or ())
+                c._record_accuracy()
+            finally:
+                _nl_dt.freeze(None)
+        if alarm_day is None and c._snapshot_ring.alarmed:
+            alarm_day = d + 1
+    ring = c._snapshot_ring
+    bias = c._accuracy.temperature_bias()
+    return (None if bias is None else round(bias, 6), alarm_day, ring.auto_rollback_justified,
+            [(snap["healthy"], snap["unhealthy_input"]) for snap in ring.snapshots])
+
+
+_nl_drifts = {
+    "indoor (null control)": _nl_drift(None, None, indoor=True),
+    "no indoor, no list (today)": _nl_drift(None, None),
+    "20 rooms whole": _nl_drift(_NL_20, _NL_20),
+    "20 rooms, one partial heartbeat": _nl_drift(_NL_20, _NL_20, partial_first=True),
+}
+R.check(
+    "R11-D12-no-indoor-learners row 12: the drift watch alarms on day "
+    f"{_NL_TRIP} on a whole list as on an indoor sensor, rollback justified, snapshot healthy; "
+    "a partial heartbeat alarms with the snapshot tagged rooms_partial and no rollback; no "
+    "list and no indoor never alarms",
+    _nl_drifts == {
+        "indoor (null control)": (0.6, _NL_TRIP, True, [(True, None)]),
+        "no indoor, no list (today)": (None, None, False, [(True, None)]),
+        "20 rooms whole": (0.6, _NL_TRIP, True, [(True, None)]),
+        "20 rooms, one partial heartbeat": (0.6, _NL_TRIP, False, [(False, _NL_PARTIAL)]),
+    },
+    str(_nl_drifts),
+)
+
+
 from heatpump_optimizer import mixing_valve as _mv  # noqa: E402
 from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402
 
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 4f6d0b89b5..bf8d5d1738 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -3904,4 +3904,112 @@ R.check(
     f"{_mb_ceil}",
 )
 
+
+R.section("R11-OUTSIDE-RUNS-RESIDUE: the commit stage re-solves only what can move, and revalues nothing")
+# ``_resolved_runs`` driven directly on a three-step box with a quadratic
+# objective, the batch twin counting the points it values (row 0 of each
+# batch is the point itself, ``_fd_rows``). A candidate whose runs box fixes
+# every level (a fixed-speed install: floor and ceiling one level) has nothing
+# to re-solve; the winner's polish starts where its run stopped, a point that
+# run already valued.
+_orr_target = np.array([2.5, 0.0, 4.0])
+
+
+def _orr_scope(valued):
+    def objective(x, *_a):
+        return float(np.sum((np.asarray(x, float) - _orr_target) ** 2))
+
+    def batch(rows, *_a):
+        rows = np.asarray(rows, float)
+        valued.append(rows[0].tobytes())
+        return np.sum((rows - _orr_target) ** 2, axis=1)
+
+    return [(0.0, 5.0)] * 3, objective, batch, None
+
+
+def _orr_resolve(p_min, p_max, plans):
+    params = _dsp_om.ThermalParameters()
+    params.min_electrical_power, params.max_electrical_power = p_min, p_max
+    opt = _DspOpt(_dsp_om.ThermalModel(params), _DspCfg(clamp_planned_levels=True, cycling_cost=0.3))
+    valued, runs_on = [], []
+    real_run = _dsp_om._lbfgsb_run
+
+    def run(*args, **kwargs):
+        runs_on.append([tuple(b) for b in args[3]])
+        return real_run(*args, **kwargs)
+
+    _dsp_om._lbfgsb_run = run
+    try:
+        out = _dsp_om._resolved_runs(opt, None, 300, [(np.array(x, float), _orr_scope(valued)) for x in plans])
+    finally:
+        _dsp_om._lbfgsb_run = real_run
+    return out, valued, runs_on
+
+
+_orr_fixed, _orr_fixed_valued, _orr_fixed_runs = _orr_resolve(5.0, 5.0, [[5.0, 0.0, 5.0], [0.0, 0.0, 5.0]])
+R.check(
+    "a candidate whose runs box fixes every level is not re-solved: on a fixed-speed "
+    "install's two candidates no L-BFGS-B run starts and the stage has nothing to add (None)",
+    _orr_fixed is None and not _orr_fixed_runs and not _orr_fixed_valued,
+    f"result {_orr_fixed}, runs {_orr_fixed_runs}, points valued {len(_orr_fixed_valued)}",
+)
+_orr_mixed, _orr_mixed_valued, _orr_mixed_runs = _orr_resolve(1.0, 5.0, [[2.0, 0.0, 3.0], [1.0, 0.0, 0.0]])
+_orr_repeats = len(_orr_mixed_valued) - len(set(_orr_mixed_valued))
+R.check(
+    "a modulating install's candidates are each re-solved once, inside their own runs box, "
+    "and the winner's polish values no point its run already valued",
+    len(_orr_mixed_runs) == 3 and _orr_mixed_runs[0] == _orr_mixed_runs[2] and _orr_repeats == 0
+    and _orr_mixed is not None and np.allclose(_orr_mixed[1], [2.5, 0.0, 4.0], atol=1e-4),
+    f"runs {len(_orr_mixed_runs)} boxes {_orr_mixed_runs}, repeated points {_orr_repeats}, "
+    f"result {None if _orr_mixed is None else _orr_mixed[1].round(6).tolist()}",
+)
+
+# The stage that reads it: an engaged fixed-speed solve, 5.5 kW floor and
+# ceiling, start price 0.3, no hot water. Each relaxed plan is committed
+# through ``_best_runs``. It ships its lowest-scoring candidate when the
+# re-solve has nothing to add, and never falls back to the projection on that None.
+_orr_real_best, _orr_real_rr = _dsp_om._best_runs, _dsp_om._resolved_runs
+_orr_best_calls, _orr_rr_none = [], []
+
+
+def _orr_best(*args):
+    try:
+        out = _orr_real_best(*args)
+    except Exception as err:  # noqa: BLE001 - recorded: the check reads it
+        _orr_best_calls.append(repr(err))
+        raise
+    _orr_best_calls.append("ok")
+    return out
+
+
+def _orr_rr(*args):
+    out = _orr_real_rr(*args)
+    _orr_rr_none.append(out is None)
+    return out
+
+
+_orr_params = _dsp_om.ThermalParameters()
+_orr_params.min_electrical_power = _orr_params.max_electrical_power = 5.5
+_orr_params.dhw_enabled, _orr_params.buffer_tank_volume, _orr_params.mixing_valve_mode = False, 750.0, "none"
+_orr_steps = np.arange(96)
+_orr_out = 2.0 + 3.0 * np.sin(2 * np.pi * (_orr_steps - 50) / 96.0)
+_dsp_om._best_runs, _dsp_om._resolved_runs = _orr_best, _orr_rr
+try:
+    _DspOpt(_dsp_om.ThermalModel(_orr_params), _DspCfg(clamp_planned_levels=True, cycling_cost=0.3)).optimize(inputs=solve_inputs(
+        initial_state=_dsp_om.ThermalState(
+            room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
+            slab_temperature=21.0, outdoor_temperature=float(_orr_out[0]), buffer_tank_temperature=30.0,
+            dhw_temperature=50.0),
+        prices=1.3 + 0.9 * np.sin(2 * np.pi * (_orr_steps - 30) / 96.0), outdoor_temps=_orr_out,
+        start_time=datetime(2026, 1, 10, tzinfo=UTC)))
+finally:
+    _dsp_om._best_runs, _dsp_om._resolved_runs = _orr_real_best, _orr_real_rr
+R.check(
+    "an engaged fixed-speed solve commits through the stage with nothing to re-solve: every "
+    "_best_runs call returns, and on each the re-solve had no level to move (None)",
+    bool(_orr_best_calls) and set(_orr_best_calls) == {"ok"}
+    and all(_orr_rr_none) and len(_orr_rr_none) == len(_orr_best_calls),
+    f"_best_runs {_orr_best_calls}, re-solve None {_orr_rr_none}",
+)
+
 sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))
diff --git a/tests/features_surface.py b/tests/features_surface.py
index 56fb949815..f37561d8ca 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -2176,6 +2176,61 @@ for _ad_label, _ad_shape in _ad_shapes.items():
             f"{_ad_label}, {'with' if _ad_with_sensors else 'without'} optional sensors", _ad_data))
 
 
+# ---------------------------------------------------------------------------
+# R11-MUTPIN-narrative: the narrative's two bounds, the noise floor of a
+# zero-energy line and a price list shorter than the schedule
+# ---------------------------------------------------------------------------
+R.section("R11-MUTPIN-narrative: the narrative's noise floor and its unpriced steps")
+from heatpump_optimizer import narrative as _nr_mod  # noqa: E402
+
+# The floor is strict: a reason that drew exactly 0.05 kWh is a line, one that
+# drew less is noise, and a zero-energy reason stays at zero kWh. Rows on the
+# space channel alone, the hot-water channel alone, and both.
+_NR_FLOOR_ROWS = [
+    # (row, space channel, hot-water channel, want {reason: kwh})
+    ("space only", {"powers": [0.05, 0.04, 0.0], "prices": [1.0, 1.0, 1.0],
+                    "reasons": ["cheap_price", "comfort_floor", "idle"]},
+     {}, {"cheap_price": 0.05, "idle": 0.0}),
+    ("hot water only", {}, {"powers": [0.05, 0.04, 0.0], "prices": [1.0, 1.0, 1.0],
+                            "reasons": ["dhw_preheat", "comfort_floor", "pump_mode"]},
+     {"dhw_preheat": 0.05, "pump_mode": 0.0}),
+    ("both, the floor reached only by the sum", {"powers": [0.03], "prices": [1.0], "reasons": ["cheap_price"]},
+     {"powers": [0.02], "prices": [1.0], "reasons": ["cheap_price"]}, {"cheap_price": 0.05}),
+]
+_nr_floor_got = {
+    _nr_row: {i["reason"]: i["kwh"] for i in _nr_mod.build(_nr_space, _nr_dhw, 1.0)}
+    for _nr_row, _nr_space, _nr_dhw, _ in _NR_FLOOR_ROWS
+}
+R.check(
+    "the narrative keeps a reason that drew exactly 0.05 kWh and drops one below it, "
+    "on either channel and on their sum; a zero-energy reason stays at 0 kWh",
+    all(_nr_floor_got[_nr_row] == _nr_want for _nr_row, _, _, _nr_want in _NR_FLOOR_ROWS),
+    f"{_nr_floor_got}",
+)
+
+# A step past the end of the price list is priced at zero, never read out of
+# range: its energy and hours still count, so the narrative's totals cover the
+# whole schedule.
+_NR_PRICE_ROWS = [
+    # (row, prices, want (kwh, sek, hours))
+    ("as many prices as steps (null control)", [2.0, 3.0], (2.0, 5.0, 2.0)),
+    ("one price short", [2.0], (2.0, 2.0, 2.0)),
+    ("no prices", [], (2.0, 0.0, 2.0)),
+]
+_nr_price_got = {}
+for _nr_row, _nr_prices, _ in _NR_PRICE_ROWS:
+    try:
+        _nr_items = _nr_mod.build(
+            {"powers": [1.0, 1.0], "prices": _nr_prices, "reasons": ["cheap_price"] * 2}, {}, 1.0)
+        _nr_price_got[_nr_row] = tuple(_nr_items[0][k] for k in ("kwh", "sek", "hours"))
+    except Exception as _nr_err:  # noqa: BLE001 -- the failure is the reading
+        _nr_price_got[_nr_row] = f"{type(_nr_err).__name__}: {_nr_err}"
+R.check(
+    "a step past the end of the price list counts its energy and hours at a zero price",
+    all(_nr_price_got[_nr_row] == _nr_want for _nr_row, _, _nr_want in _NR_PRICE_ROWS),
+    f"{_nr_price_got}",
+)
+
 
 # ---------------------------------------------------------------------------
 # R11-MUTPIN-snapshots: the snapshot ring's edges
@@ -2381,17 +2436,19 @@ R.check(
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
 
@@ -2400,53 +2457,145 @@ async def _stp_no_refresh():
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
 
 
@@ -2715,6 +2864,53 @@ R.check(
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
@@ -2890,4 +3086,129 @@ R.check(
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
diff --git a/tests/finite_boundary.py b/tests/finite_boundary.py
index b9e6d9a097..8b62e14e1c 100644
--- a/tests/finite_boundary.py
+++ b/tests/finite_boundary.py
@@ -860,7 +860,7 @@ def _native_alias_check() -> None:
 
     Home Assistant 2026.11 moved the climate temperature API to the native
     names and made the old ones deprecated wrappers, which log for every
-    class still defining them; the supported floor (2025.2.0) has no native
+    class still defining them; the floor hacs.json declares has no native
     names and reads only the old ones. One stub entity, defining only the
     native members, is built against a base class of each shape: without
     the native names the three old names must be the scrubbed native
@@ -1309,7 +1309,12 @@ def _a4_seed(enrich=None) -> dict[str, dict]:
     coord._away_state.override_return_iso = (_A4_NOW + _dt.timedelta(hours=20)).isoformat()
     run(away.persist_override(coord, coord._away_state))
     arbiter = importlib.import_module("heatpump_optimizer.pump_arbiter")
-    arbiter.state_for(coord).written["dhw_setpoint"] = (55.0, t0)
+    # Every slot the record holds, so each (value, at) declaration is swept.
+    record = importlib.import_module("heatpump_optimizer.arbiter_record")
+    arbiter.state_for(coord).written.update({
+        "mode": (sorted(record.OWN_MODES)[0], t0), "dhw_setpoint": (55.0, t0),
+        "space_setpoint": (21.0, t0), "silent": (True, t0),
+        **{key: (1, t0) for key in sorted(record.NIGHT_KEYS)}})
     run(arbiter._persist(coord))
     duty = importlib.import_module("heatpump_optimizer.duty_switch")
     duty.record_for(coord).learner.directions["dhw_space"].book(t0, True, 480.0)
@@ -2162,7 +2167,6 @@ _A6_CELL_SPENT = {
     "debug:snapshots/#/t": 2,
     "dhw_draws:reservoirs/evening/#": 2,
     "dhw_draws:reservoirs/morning/#": 1,
-    "dhw_legionella:last_attempt": 1,
     "ledger:fuse_advisor/candidate_fuse_a": 8,
     "ledger:fuse_advisor/candidate_kw": 8,
     "ledger:fuse_advisor/comfort_shortfall_c": 8,
@@ -2200,7 +2204,6 @@ _A6_CELL_SPENT = {
     "ledger:score_day/spot_h": 5,
     "ledger:score_day/spot_sum": 5,
     "price_model:days_seen/#": 1,
-    "pump_duty:written/dhw_setpoint/#": 1,
     "thermal_learning:capacity_envelope/-1/#": 1,
     "thermal_learning:capacity_envelope/3/#": 1,
     "thermal_learning:cop_baseline_measured/4/#": 1,
@@ -2395,6 +2398,71 @@ def _a6_store(store, seed, savers, out):
                     out["unreached"].add(f"{label} in-domain {sub!r} came back {held!r}")
 
 
+def _duty_night_bounds_check() -> None:
+    """The duty record's loader admits a night register exactly where its
+    declaration does, at each edge of the clock field and one past it: the
+    domain sweep's probes land far outside (R11-SEAM-store-cells part 5)."""
+    from heatpump_optimizer import arbiter_record
+    rows = []
+    for slot in sorted(arbiter_record.NIGHT_KEYS):
+        for key in (f"written/{slot}/0", f"night_before/{slot}"):
+            domain = _store.DOMAINS["pump_duty"][key]
+            for value in (int(domain.lo) - 1, int(domain.lo), int(domain.hi), int(domain.hi) + 1):
+                rows.append((key, value, arbiter_record.writable(slot, value), _store.in_domain(domain, value)))
+    split = [r for r in rows if r[2] != r[3]]
+    R.check(
+        "the duty record's loader admits a night register exactly where store.py declares it, "
+        "at each clock edge and one past it",
+        not split and {r[2] for r in rows} == {True, False} and len(rows) == 8 * len(arbiter_record.NIGHT_KEYS),
+        f"rows={len(rows)} split={split[:4]}",
+    )
+
+
+#: The pair reason and the clock edges, as literals. Reading either off the
+#: declaration stays green when that declaration is reverted to its base line.
+_DUTY_PAIR = "an unreadable value or time drops the slot's (value, at) pair"
+_DUTY_EDGES = {
+    "night_start_hour": (0, 23), "night_end_hour": (0, 23),
+    "night_start_minute": (0, 59), "night_end_minute": (0, 59),
+}
+
+
+def _duty_written_pair_check() -> None:
+    """Each value field the three line-reverts touch is declared to drop its
+    pair, and the loader does drop it, against literals rather than the table."""
+    from heatpump_optimizer import arbiter_record
+    table = _store.DOMAINS["pump_duty"]
+    keys = ("written/silent/0", *(f"written/{slot}/0" for slot in _DUTY_EDGES))
+    bare = [k for k in keys if table[k].whole != _DUTY_PAIR]
+    split = []
+    for slot, (lo, hi) in _DUTY_EDGES.items():
+        domain = table[f"written/{slot}/0"]
+        for value in (lo - 1, lo, hi, hi + 1):
+            inside = lo <= value <= hi
+            if arbiter_record.writable(slot, value) is not inside or _store.in_domain(domain, value) is not inside:
+                split.append((slot, value))
+    at = "2026-01-10T06:00:00+00:00"
+    doc = {"written": {
+        "mode": ["heat", at], "silent": ["on", at],
+        "night_start_hour": [24, at], "night_start_minute": [0, at],
+        "night_end_hour": [6, at], "night_end_minute": [60, at],
+    }}
+    _storage._DISK.clear()
+    _storage._VERSIONS.clear()
+    saved = arbiter_record.store_of(FakeHass({}), "pair")
+    asyncio.run(saved.async_save(doc))
+    held = arbiter_record.ArbiterState()
+    asyncio.run(arbiter_record.load_record(
+        held, lambda: arbiter_record.store_of(FakeHass({}), "pair"), FakeHass({})))
+    loaded = {slot: value for slot, (value, _at) in held.written.items()}
+    R.check(
+        "a bad silent value or an out-of-clock night register drops that slot's (value, at) pair, "
+        "and those value fields are declared whole for that reason",
+        not bare and not split and loaded == {"mode": "heat", "night_start_minute": 0, "night_end_hour": 6},
+        f"bare={bare} split={split[:4]} loaded={loaded}",
+    )
+
+
 #: The peak list's planted marker: the loader pairs it with its labels by index.
 _A6_PEAKS_ZIPPED = "the billed-peak mean ranks the peaks, zipped with `peak_days`"
 
@@ -3071,7 +3139,7 @@ def _version_arm(by_name) -> None:
     # The default hook's branches, directly: a major mismatch surfaces, older
     # or newer, and a minor-only one (same major) does not -- Home Assistant
     # then reads the document as stored on the NotImplementedError the hook
-    # raises either way. Newer matters at the 2025.2.0 floor, which has no
+    # raises either way. Newer matters at the floor hacs.json declares, which has no
     # UnsupportedStorageVersionError and hands a downgrade to this hook; the
     # stub models only the later releases' refusal, so this drives it here.
     verdicts = []
@@ -3117,14 +3185,14 @@ def _version_arm(by_name) -> None:
     _storage._DISK.pop(fkey, None)
     _storage._VERSIONS.pop(fkey, None)
     R.check(
-        "a store whose hook was handed a newer document (the 2025.2.0 floor's "
+        "a store whose hook was handed a newer document (the declared floor's "
         "downgrade) does not save over it (#1869)",
         floor_saves == 0 and minor_saves == 1,
         f"saves after the hook saw a newer major={floor_saves}; after a "
         f"minor-only mismatch={minor_saves} (want 1)",
     )
     # The ledger's own hook migrates a v1 document alone: any other major --
-    # a newer one the 2025.2.0 floor hands it on a downgrade -- or a v1
+    # a newer one the declared floor hands it on a downgrade -- or a v1
     # document that is not a mapping falls through to the default's refusal,
     # never into migrate_ledger_v1 and never to a silent None.
     ledger_verdicts = []
@@ -3235,14 +3303,14 @@ def _version_arm(by_name) -> None:
 
 
 def _version_floor_import() -> None:
-    """``store.py`` imports at the 2025.2.0 floor, where Home Assistant has no
+    """``store.py`` imports at the floor hacs.json declares, where Home Assistant has no
     ``UnsupportedStorageVersionError`` (it arrives in 2026.3).
 
     The stub defines the class, so every other check here imports a tree the
     floor cannot: the module is executed afresh, beside the live one, with
     the class taken out of the stub -- the floor's shape. An import that
     fails fails every module that persists anything, and the integration
-    with them (#1869's nightly-ha 2025.2.0 arm).
+    with them (#1869's nightly-ha floor arm).
     """
     import importlib.util
 
@@ -3259,7 +3327,7 @@ def _version_floor_import() -> None:
         _storage.UnsupportedStorageVersionError = held
         sys.modules.pop(name, None)
     R.check(
-        "store.py imports at the 2025.2.0 floor, which has no "
+        "store.py imports at the declared floor, which has no "
         "UnsupportedStorageVersionError (#1869)",
         got == "ok:QuarantiningStore",
         f"got={got}",
@@ -3270,7 +3338,7 @@ def _version_concurrent_reads() -> None:
     """Two reads in flight, and a reader whose read has landed.
 
     Home Assistant's ``Store.async_load`` parks a second concurrent load on
-    the first's future (``_load_future``, 2025.2.0 and since); the stub has no
+    the first's future (``_load_future``, at the declared floor and since); the stub has no
     such dedupe, so it is wrapped in one here. A migration's write-back from
     the first read must not wait on the second, which waits on the first. And
     once a task's read has landed, that task is a writer like any other: its
@@ -3548,6 +3616,8 @@ def _main() -> int:
     _store_rules_arm(by_name)
     _class_arm()
     _domain_arm()
+    _duty_night_bounds_check()
+    _duty_written_pair_check()
     _kinds_arm()
     _publish_arm()
     _no_rewrap_check()
diff --git a/tests/golden/card_claimed_drift.txt b/tests/golden/card_claimed_drift.txt
index 824370906b..ed674f8c1e 100644
--- a/tests/golden/card_claimed_drift.txt
+++ b/tests/golden/card_claimed_drift.txt
@@ -19,9 +19,9 @@
 #
 # The state names are the ones `node tests/card_drift.mjs --list` prints.
 #
-# claims-for: 10.2.4
+# claims-for: 10.2.5
 #
-# v10.2.4: hybrid heat source, hot-water and card-chart fixes for installs without those parts, user-facing text fixes. The stamp empties the list; the
+# v10.2.5: Fixes for installs without indoor learners, DHW-path seeds and card charge slots. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index 00a52676da..2204e3352d 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -62,11 +62,22 @@
 # about one release's diff, it does not expire with the stamp and is not part
 # of the inherited-claims comparison.
 #
-# claims-for: 10.2.4
+# claims-for: 10.2.5
 #
-# v10.2.4: hybrid heat source, hot-water and card-chart fixes for installs without those parts, user-facing text fixes. The stamp empties the list; the
+# v10.2.5: Fixes for installs without indoor learners, DHW-path seeds and card charge slots. The stamp empties the list; the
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
 config_flow # R11-D12-tank-ambient-entity: the heat-storage page's plant_room section gains buffer_room_temp_entity (an optional temperature-sensor EntitySelector, no default), so the seed and the seeded and plain renders each gain one field; every moved leaf (3) is "present on one side only", ADDED at this head. Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow). No solve fixture configures the sensor, so every other fixture is byte-identical to the merge base (env_drift.py --all), which is the null.
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index e8474127e4..093b8d34e7 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -3638,7 +3638,7 @@ def _lrn_curve(margin, bias):
     lr.bias, lr.comfortable_days, lr.resets = bias, 5, 0
     with mock.patch.object(coordinator_mod, "worst_zone_margin_k", lambda temps, floor: margin), \
          mock.patch.object(c, "_learning_frozen", lambda *a, **k: None), \
-         mock.patch.object(coordinator_mod, "learner_room_unread", lambda cfg: None):
+         mock.patch.object(coordinator_mod, "learner_room_unread", lambda cfg, whole=None: None):
         c._curve_day = _LRN_T0.date().isoformat()
         c._track_curve_comfort(_LRN_T0)
     return round(lr.bias, 6), lr.comfortable_days, lr.resets
@@ -6384,6 +6384,740 @@ def _sidE_pins() -> dict[str, bool]:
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
+# >>> R11-MUTPIN-optimizer
+# One check per unpinned optimizer.py site; each docstring names the site's
+# anchor digest, and the check asserts the behaviour the site's mutant breaks.
+
+
+def _mpo_fd(x0, eps, lb, ub):
+    """(step, x0 + step) of _fd_steps for one variable."""
+    from heatpump_optimizer.optimizer import _fd_steps
+    h = float(_fd_steps(np.array([x0]), eps, [(lb, ub)])[0][0])
+    return h, x0 + h
+
+
+def _mpo_opt(**params):
+    """A 6-step, 60-minute optimizer whose model takes ``params``."""
+    return _svd_opt(6, **params)
+
+
+def _mpo_space_result(room_after, power=None):
+    """A solved-result stub: ``room_after[i]`` is the room after step i, and
+    ``power`` (default one entry per room reading) is the space schedule."""
+    n = len(room_after) if power is None else len(power)
+    return SimpleNamespace(
+        power_schedule=[0.0] * n, sensor_trajectory=lambda _two: [21.0, *room_after],
+        dhw_power_schedule=[], dhw_temp_trajectory=[])
+
+
+def _mpo_release(room_after, pins, *, floors=None, power=None, room=None):
+    """_safety_release_steps' space releases over a 20 C floor."""
+    res = _mpo_space_result(room_after, power)
+    if room is not None:
+        res.sensor_trajectory = lambda _two: list(room)
+    n = len(res.power_schedule)
+    floors = np.full(n, 20.0) if floors is None else np.array(floors, dtype=float)
+    return _svb_opt()._safety_release_steps(res, floors, np.array(pins, dtype=float), None)[0]
+
+
+def _mpo_optimize(release, *, space_pins=None, dhw_pins=None, **params):
+    """optimize() on a 6-step plan whose pin-release check is ``release``;
+    returns (release calls, result)."""
+    from heatpump_optimizer.optimizer import ForecastSeries, SolveInputs, SolveLimits
+    calls = []
+
+    def check(self, result, tmin, sp, dp):
+        calls.append(1)
+        return release(len(calls))
+
+    with mock.patch.object(HeatPumpOptimizer, "_safety_release_steps", check):
+        res = _mpo_opt(**params).optimize(inputs=SolveInputs(
+            state=ThermalState(room_temperature=20.0, slab_temperature=22.0, outdoor_temperature=-10.0),
+            start_time=datetime(2026, 1, 15, 12, 0),
+            forecast=ForecastSeries(prices=np.full(6, 2.0), outdoor_temps=np.full(6, -10.0)),
+            limits=SolveLimits(space_pins=space_pins, dhw_pins=dhw_pins)))
+    return len(calls), res
+
+
+def _mpo_breach(n_steps, floors, trajectory, *, requirement=None, dhw_trajectory=None):
+    """_publish_breach_reports' predictive_info for a blocked space and hot-water channel."""
+    o = _svb_opt()
+    o._dhw_requirement = None if requirement is None else np.array(requirement, dtype=float)
+    res = SimpleNamespace(predictive_info={}, sensor_trajectory=lambda _two: list(trajectory),
+                          dhw_temp_trajectory=dhw_trajectory)
+    o._publish_breach_reports(res, None, True, True, n_steps, np.array(floors, dtype=float),
+                              None, None)
+    return res.predictive_info
+
+
+def _mpo_forecast(solar, precip=None, outdoor=None, n=None):
+    """_analyze_forecast_trajectory over 1-hour steps, calm unless ``precip`` is given."""
+    n = len(solar) if n is None else n
+    o = _mpo_opt()
+    return o._analyze_forecast_trajectory(
+        np.array(solar, dtype=float), np.zeros(n),
+        np.zeros(n) if precip is None else np.array(precip, dtype=float),
+        np.full(n, 0.0) if outdoor is None else np.array(outdoor, dtype=float), 1.0)
+
+
+def _mpo_dhw_plan(cap=None, hour=6):
+    """A 6-step hot-water + space solve from a 40 C tank starting at ``hour``:00 (the
+    default windows are 06-10 and 17-22), under a total-power cap of ``cap`` kW on
+    every step (None: uncapped)."""
+    from heatpump_optimizer.optimizer import ForecastSeries, SolveInputs, SolveLimits
+    lim = SolveLimits() if cap is None else SolveLimits(power_caps_extra=np.full(6, cap))
+    res = _mpo_opt(dhw_enabled=True).optimize(inputs=SolveInputs(
+        state=ThermalState(room_temperature=20.0, slab_temperature=22.0, outdoor_temperature=-5.0,
+                           dhw_temperature=40.0),
+        start_time=datetime(2026, 1, 15, hour, 0),
+        forecast=ForecastSeries(prices=np.array([1.0, 2.0, 3.0, 1.0, 2.0, 3.0]),
+                                outdoor_temps=np.full(6, -5.0)),
+        limits=lim))
+    return res
+
+
+def _mpo_dacd4cc6():
+    """_holiday_flags_for: no holiday calendar gives no flags, one gives a flag per step (dacd4cc6)."""
+    from datetime import date
+    from heatpump_optimizer.optimizer import _holiday_flags_for
+    steps = [datetime(2026, 12, 24, h) for h in range(3)]
+    on = _holiday_flags_for(steps, frozenset({date(2026, 12, 24)}))
+    return _holiday_flags_for(steps, frozenset()) is None and on.tolist() == [False, True, True, True]
+
+
+def _mpo_78426205():
+    """_fd_steps: at |x0| = 1e10 an eps step is lost to rounding, and the fallback step still moves x0 (78426205)."""
+    h, x = _mpo_fd(1e10, 1e-8, 0.0, 2e10)
+    return h > 0.0 and x != 1e10
+
+
+def _mpo_5b2af4e0():
+    """_fd_steps: a step landing exactly on either bound is kept, not flipped (5b2af4e0)."""
+    x0 = -(2.0 ** 60)
+    back, x = _mpo_fd(x0, 1e-4, x0 - 2.0 ** 34, 0.0)
+    fwd, _ = _mpo_fd(0.5, 0.25, 0.0, 0.75)
+    return back < 0.0 and x == x0 - 2.0 ** 34 and fwd == 0.25
+
+
+def _mpo_26cd5e23():
+    """_better_objective: a right plan exactly 1e-9 lower than the left does not displace it (26cd5e23)."""
+    from heatpump_optimizer.optimizer import _better_objective
+    left, right = SimpleNamespace(objective_value=1.0), SimpleNamespace(objective_value=1.0 - 1e-9)
+    clear = SimpleNamespace(objective_value=0.5)
+    return _better_objective(left, right) is left and _better_objective(left, clear) is clear
+
+
+def _mpo_6db9f7d9():
+    """classify_space_steps: an empty horizon has no reasons (6db9f7d9)."""
+    from heatpump_optimizer.optimizer import classify_space_steps
+    e = np.array([])
+    return classify_space_steps(e, e, np.array([21.0]), e, e, None, 0) == []
+
+
+def _mpo_space_reasons(power, rooms, threshold):
+    from heatpump_optimizer.optimizer import classify_space_steps
+    n = len(power)
+    return classify_space_steps(np.array(power, dtype=float), np.full(n, 2.0), np.array(rooms, dtype=float),
+                                np.full(n, 19.0), np.ones(n), None, n, threshold)
+
+
+def _mpo_43242c56_space():
+    """classify_space_steps: a step drawing exactly the threshold is idle (43242c56)."""
+    from heatpump_optimizer.optimizer import REASON_IDLE_FUSE
+    idle = _mpo_space_reasons([1.0, 3.0], [22.0] * 3, 1.0)
+    return idle[0] not in (REASON_IDLE_FUSE,) and idle[0].startswith("idle") and not idle[1].startswith("idle")
+
+
+def _mpo_ac6d90d7():
+    """classify_space_steps: a room series one short of n+1 reads its last value, not past the end (ac6d90d7)."""
+    from heatpump_optimizer.optimizer import REASON_COMFORT_FLOOR
+    out = _mpo_space_reasons([3.0, 3.0], [22.0, 19.0], 1.0)
+    return out[1] == REASON_COMFORT_FLOOR
+
+
+def _mpo_43242c56_dhw():
+    """classify_dhw_steps: a hot-water step drawing exactly the threshold is idle (43242c56)."""
+    from heatpump_optimizer.optimizer import REASON_DHW_PREHEAT, classify_dhw_steps
+    out = classify_dhw_steps(np.array([1.0, 3.0]), np.zeros(2, dtype=bool), np.zeros(2), None, 2, 1.0)
+    return out[0] != REASON_DHW_PREHEAT and out[1] == REASON_DHW_PREHEAT
+
+
+def _mpo_c87a208a_bounds():
+    """_apply_pins_to_bounds: pins shorter than the bounds leave the tail free (c87a208a)."""
+    from heatpump_optimizer.optimizer import _apply_pins_to_bounds
+    out = _apply_pins_to_bounds([(0.0, 5.0)] * 3, np.array([1.0, 0.0]), 1.0)
+    return out == [(1.0, 5.0), (0.0, 0.0), (0.0, 5.0)]
+
+
+def _mpo_b5267853():
+    """_apply_pins_to_bounds: a pin of exactly 0.5 forces the step on (b5267853)."""
+    from heatpump_optimizer.optimizer import _apply_pins_to_bounds
+    return _apply_pins_to_bounds([(0.0, 5.0)] * 2, np.array([0.5, 0.4]), 1.0) == [(1.0, 5.0), (0.0, 0.0)]
+
+
+def _mpo_c87a208a_reasons():
+    """_mark_manual_reasons: pins shorter than the reasons leave the tail as solved (c87a208a)."""
+    from heatpump_optimizer.optimizer import REASON_MANUAL, REASON_SCHEDULED, _mark_manual_reasons
+    out = _mark_manual_reasons([REASON_SCHEDULED] * 3, np.array([1.0, float("nan")]))
+    return out == [REASON_MANUAL, REASON_SCHEDULED, REASON_SCHEDULED]
+
+
+def _mpo_69bbbda7():
+    """_mark_manual_reasons: a pin of exactly 0.5 is forced on and reads as the manual plan (69bbbda7)."""
+    from heatpump_optimizer.optimizer import REASON_MANUAL, REASON_SCHEDULED, _mark_manual_reasons
+    out = _mark_manual_reasons([REASON_SCHEDULED] * 2, np.array([0.5, 0.4]))
+    return out == [REASON_MANUAL, REASON_SCHEDULED]
+
+
+def _mpo_baseline(load, n):
+    return OptimizationConfig(baseline_load_kw=load).baseline_load_array(n).tolist()
+
+
+def _mpo_43e0c376():
+    """baseline_load_array: an empty baseline list is no load (43e0c376)."""
+    return _mpo_baseline([], 3) == [0.0, 0.0, 0.0]
+
+
+def _mpo_19e7fefe():
+    """baseline_load_array: a longer baseline is truncated to the horizon (19e7fefe)."""
+    return _mpo_baseline([1.0, 2.0, 3.0, 4.0], 2) == [1.0, 2.0] and _mpo_baseline([1.0], 2) == [1.0, 1.0]
+
+
+def _mpo_54840de4():
+    """_solver_status: a result SciPy calls a success is optimal, whatever its score against the guess (54840de4)."""
+    from heatpump_optimizer.optimizer import _solver_status
+    res = SimpleNamespace(success=True, x=np.array([2.0]), message="CONVERGENCE")
+    return _solver_status(res, lambda x: float(x[0]), np.array([1.0])) == "optimal"
+
+
+def _mpo_ddd90b1f_cmp():
+    """stored_heat_survival: a tank at ambient with no demand loses nothing usable (ddd90b1f)."""
+    from heatpump_optimizer.optimizer import stored_heat_survival
+    return stored_heat_survival(0.1, 20.0, 0.0, ambient=20.0) == 1.0
+
+
+def _mpo_ddd90b1f_guard():
+    """stored_heat_survival: a cap below ambient never survives more than it holds (ddd90b1f)."""
+    from heatpump_optimizer.optimizer import stored_heat_survival
+    return stored_heat_survival(0.1, 15.0, 1.0, ambient=20.0) == 1.0
+
+
+def _mpo_row_cost(cop_end, cop_buffer, refill=None):
+    """One plan's terminal cost: a 1 kWh slab and a 1 kWh buffer deficit at 2 SEK/kWh."""
+    from heatpump_optimizer.optimizer import _terminal_row_cost
+    row_cost, _ = _terminal_row_cost(
+        2.0, cop_end, cop_buffer, ((1.0, "slab", 30.0, 1.0), (1.0, "buffer", 50.0, 1.0)), refill)
+    return row_cost([1.0, 1.0])
+
+
+def _mpo_1a5e5be6():
+    """_terminal_row_cost: under a part-load refill, a zero house COP beside a working buffer COP prices finitely (1a5e5be6)."""
+    refill = lambda kwh: 1.25 * kwh  # noqa: E731
+    return (math.isfinite(_mpo_row_cost(0.0, 2.0, refill))
+            and _mpo_row_cost(0.0, 2.0, refill) > _mpo_row_cost(1.0, 2.0, refill))
+
+
+def _mpo_a8295e2d():
+    """_terminal_row_cost: under a part-load refill, a zero buffer COP beside a working house COP prices finitely (a8295e2d)."""
+    refill = lambda kwh: 1.25 * kwh  # noqa: E731
+    return (math.isfinite(_mpo_row_cost(2.0, 0.0, refill))
+            and _mpo_row_cost(2.0, 0.0, refill) > _mpo_row_cost(2.0, 1.0, refill))
+
+
+def _mpo_9bb715a6():
+    """_terminal_row_cost: a zero COP on the single-sum arm prices finitely (9bb715a6)."""
+    return math.isfinite(_mpo_row_cost(0.0, 0.0)) and _mpo_row_cost(0.0, 0.0) > _mpo_row_cost(1.0, 1.0)
+
+
+def _mpo_055feb1c():
+    """_anticipatory_weights: a step longer than the 8 h lookahead averages no empty slice (055feb1c)."""
+    with warnings.catch_warnings():
+        warnings.simplefilter("error")
+        w = _mpo_opt()._anticipatory_weights(3, 9.0, np.full(3, 2.0), np.full(3, 2.0))
+    return w.tolist() == [1.0, 1.0, 1.0]
+
+
+def _mpo_window(hour, minute, dt):
+    return _mpo_opt()._window_offset_steps(datetime(2026, 1, 15, hour, minute), dt)
+
+
+def _mpo_2295f470():
+    """_window_offset_steps: a plan starting on a window boundary is already aligned (2295f470)."""
+    return _mpo_window(12, 0, 1.0) == 0 and _mpo_window(12, 0, 0.25) == 0
+
+
+def _mpo_490abb71():
+    """_window_offset_steps: mid-window counts the steps to the boundary, a zero step length included (490abb71)."""
+    return _mpo_window(12, 15, 0.25) == 3 and _mpo_window(12, 15, 0.0) > 0
+
+
+def _mpo_2641a2a6():
+    """_analyze_forecast_trajectory: an empty forecast returns the documented neutral summary (2641a2a6)."""
+    out = _mpo_forecast([], n=0)
+    return out == {
+        "future_solar_energy_kwh": 0.0, "solar_peak_indices": [], "pre_heat_urgency": 0.5,
+        "solar_reduction_factor": 1.0, "wind_anticipation_factor": 1.0, "rain_anticipation_factor": 1.0,
+    }
+
+
+def _mpo_ed2d6ba6():
+    """_analyze_forecast_trajectory: exactly 200 W/m2 is not a solar peak, more is (ed2d6ba6)."""
+    return _mpo_forecast([200.0, 201.0])["solar_peak_indices"] == [1]
+
+
+def _mpo_22184b9a():
+    """_analyze_forecast_trajectory: heavy sun cuts heating by at most 40 %; a near-zero heat
+    loss with faint sun does not read as a full solar day (22184b9a)."""
+    sunny = _mpo_forecast([0.0] * 6 + [1e6] * 6)["solar_reduction_factor"]
+    faint = _mpo_forecast([0.0] * 6 + [0.1] * 6, outdoor=[21.0 - 1e-9] * 12)["solar_reduction_factor"]
+    return sunny == 0.6 and faint > 0.9
+
+
+def _mpo_253672a0():
+    """_analyze_forecast_trajectory: exactly 0.1 mm/h of rain is not rain, more is (253672a0)."""
+    return (_mpo_forecast([0.0], precip=[0.1])["rain_anticipation_factor"] == 1.0
+            and _mpo_forecast([0.0], precip=[0.2])["rain_anticipation_factor"] > 1.0)
+
+
+def _mpo_86078a63():
+    """_analyze_forecast_trajectory: a downpour raises heat loss by the configured multiplier, no more (86078a63)."""
+    mult = _mpo_opt().model.params.rain_heat_loss_multiplier
+    return mult > 1.0 and _mpo_forecast([0.0], precip=[10.0])["rain_anticipation_factor"] == mult
+
+
+def _mpo_9d25ee00():
+    """optimize: a manual plan needing no release is solved and checked once (9d25ee00)."""
+    calls, _ = _mpo_optimize(lambda k: ([], []), space_pins=np.zeros(6))
+    return calls == 1
+
+
+def _mpo_7add1271():
+    """optimize: a space step the check releases is freed and reported (7add1271)."""
+    calls, res = _mpo_optimize(lambda k: ([2], []) if k == 1 else ([], []), space_pins=np.zeros(6))
+    return calls == 2 and res.manual_released_space == [2]
+
+
+def _mpo_5fc3725f():
+    """optimize: a hot-water step the check releases is freed and reported (5fc3725f)."""
+    calls, res = _mpo_optimize(lambda k: ([], [3]) if k == 1 else ([], []), dhw_pins=np.zeros(6))
+    return calls == 2 and res.manual_released_dhw == [3]
+
+
+def _mpo_de6d4fb9():
+    """optimize: out of rounds, only forced-off space pins are abandoned; free and forced-on (1.0, 0.5) stay (de6d4fb9)."""
+    pins = np.array([float("nan"), 0.0, 1.0, 0.5, 0.0, 0.0])
+    _, res = _mpo_optimize(lambda k: ([1], []), space_pins=pins)
+    return res.manual_released_space == [1, 4, 5]
+
+
+def _mpo_d9b2b8a5():
+    """optimize: a valve-hold candidate scoring exactly 1e-9 better than the fixed target is not adopted (d9b2b8a5)."""
+    import dataclasses as dc
+    from heatpump_optimizer.optimizer import ForecastSeries, SolveInputs
+    real = HeatPumpOptimizer._optimize_space_only
+    made = []
+
+    def solve(self, h):
+        out = real(self, h)
+        if made:
+            out = dc.replace(out, objective_value=made[0].objective_value - 1e-9)
+            out.power_schedule = np.full(len(out.power_schedule), -1.0)
+        made.append(out)
+        return out
+
+    o = _mpo_opt(mixing_valve_mode="smart_write", buffer_tank_volume=750.0)
+    with mock.patch.object(HeatPumpOptimizer, "_optimize_space_only", solve), \
+            mock.patch.object(HeatPumpOptimizer, "_derive_hold_schedule", lambda *a: np.full(6, 19.0)):
+        res = o.optimize(inputs=SolveInputs(
+            state=ThermalState(room_temperature=20.0, slab_temperature=22.0, outdoor_temperature=-10.0),
+            start_time=datetime(2026, 1, 15, 12, 0),
+            forecast=ForecastSeries(prices=np.array([1.0, 1.0, 3.0, 3.0, 5.0, 5.0]),
+                                    outdoor_temps=np.full(6, -10.0))))
+    return len(made) == 2 and min(res.power_schedule) >= 0.0
+
+
+def _mpo_d7face80():
+    """_publish_breach_reports: an n-entry trajectory is judged from its first entry (d7face80)."""
+    return _mpo_breach(3, [20.0, 19.0, 19.0], [18.0, 20.0, 20.0])["power_cap_breach_c"] == 2.0
+
+
+def _mpo_02bb0a69():
+    """_publish_breach_reports: no tank requirement means no hot-water shortfall (02bb0a69)."""
+    return _mpo_breach(2, [19.0, 19.0], [21.0, 21.0, 21.0], dhw_trajectory=[50.0, 40.0])["dhw_floor_breach_c"] == 0.0
+
+
+def _mpo_b373b301():
+    """_publish_breach_reports: a tank trajectory as long as the requirement is judged from its first entry (b373b301)."""
+    out = _mpo_breach(2, [19.0, 19.0], [21.0, 21.0, 21.0], requirement=[45.0, 40.0], dhw_trajectory=[40.0, 45.0])
+    return out["dhw_floor_breach_c"] == 5.0
+
+
+def _mpo_499eb4d6():
+    """_publish_breach_reports: a tank trajectory longer than the requirement is judged on the overlap (499eb4d6)."""
+    out = _mpo_breach(2, [19.0, 19.0], [21.0, 21.0, 21.0], requirement=[45.0, 40.0],
+                      dhw_trajectory=[50.0, 44.0, 40.0, 30.0, 30.0])
+    return out["dhw_floor_breach_c"] == 1.0
+
+
+def _mpo_979263b5():
+    """_publish_breach_reports: an empty tank requirement is no shortfall (979263b5)."""
+    out = _mpo_breach(2, [19.0, 19.0], [21.0, 21.0, 21.0], requirement=[], dhw_trajectory=[50.0, 40.0])
+    return out["dhw_floor_breach_c"] == 0.0
+
+
+def _mpo_cf033f9b():
+    """_derive_hold_schedule: an empty plan, or prices of another length, proposes no hold (cf033f9b)."""
+    o = _svb_opt()
+    return (o._derive_hold_schedule(np.array([]), np.array([]), np.array([])) is None
+            and o._derive_hold_schedule(np.ones(4), np.array([1.0, 5.0, 1.0]), np.full(4, 19.0)) is None)
+
+
+def _mpo_d4fe0ab5():
+    """_derive_hold_schedule: a peak exactly 5 % over the p25 price is flat, a wider one is not (d4fe0ab5)."""
+    return (_svb_hold([1.0] * 5 + [1.05] * 3) is None
+            and _svb_hold([1.0] * 5 + [1.5] * 3) is not None)
+
+
+def _mpo_b467baf0():
+    """_tighten_buffer_caps: a simulation that reports no refusal changes no cap (b467baf0)."""
+    o, caps = _svc_opt(), np.full(4, 3.0)
+    with mock.patch.object(o.model, "simulate_trajectory", lambda **kw: (None,) * 8):
+        changed = o._tighten_buffer_caps(
+            SimpleNamespace(outdoor_temps=np.full(4, -5.0), humidity=None), _SVC_STATE,
+            SimpleNamespace(power_schedule=np.full(4, 2.0)), caps, 0.25)
+    return changed is False and caps.tolist() == [3.0] * 4
+
+
+def _mpo_92c9617c():
+    """_safety_release_steps: a breach past the pins' end walks back into them (92c9617c)."""
+    return _mpo_release([21.0, 21.0, 19.0], [0.0, 0.0]) == [0, 1]
+
+
+def _mpo_796b2800():
+    """_safety_release_steps: a forced-on pin of 0.5 is walked past to the off pin before it (796b2800)."""
+    return _mpo_release([21.0, 19.0], [0.0, 0.5]) == [0]
+
+
+def _mpo_1a159a14():
+    """_safety_release_steps: a room series with no entry after the last step reads its last value (1a159a14)."""
+    return _mpo_release([], [0.0, 0.0], power=[0.0, 0.0], room=[21.0, 19.0]) == [0, 1]
+
+
+def _mpo_60d71c27():
+    """_safety_release_steps: floors shorter than the plan hold their last value (60d71c27)."""
+    return _mpo_release([21.0, 21.0, 19.0], [0.0, 0.0, 0.0], floors=[20.0, 20.0]) == [0, 1, 2]
+
+
+def _mpo_100f498e():
+    """_safety_release_steps: a step past the pins' end is free (100f498e)."""
+    return _mpo_release([21.0, 21.0, 20.0], [float("nan"), 0.0]) == []
+
+
+def _mpo_9384ba6e():
+    """_safety_release_steps: a room at the floor under a forced-on 0.5 pin is no breach (9384ba6e)."""
+    return _mpo_release([21.0, 20.0], [0.0, 0.5]) == []
+
+
+def _mpo_17730fd3():
+    """_safety_release_steps: a hot-water requirement shorter than the schedule is read on the overlap (17730fd3)."""
+    res = SimpleNamespace(power_schedule=[], sensor_trajectory=lambda _two: [21.0],
+                          dhw_power_schedule=[0.0] * 3, dhw_temp_trajectory=[55.0, 40.0, 40.0, 40.0])
+    out = _svb_opt(dhw_req=[50.0, 50.0])._safety_release_steps(
+        res, np.full(3, 20.0), None, np.array([0.0, 0.0, 0.0]))
+    return out == ([], [0, 1])
+
+
+def _mpo_32915bf0():
+    """_expand_off_blocks: an off-block from step 0 is released whole; a 0.5 pin bounds the block (32915bf0)."""
+    expand = HeatPumpOptimizer._expand_off_blocks
+    return (expand(np.array([0.0, 0.0, float("nan")]), [1]) == [0, 1]
+            and expand(np.array([0.5, 0.0, float("nan")]), [1]) == [1])
+
+
+def _mpo_37394cac():
+    """_seed_pinned_guess: bounds shorter than the guess leave its tail as given (37394cac)."""
+    out = HeatPumpOptimizer._seed_pinned_guess(np.array([5.0, 5.0, 5.0]), [(0.0, 1.0), (2.0, 3.0)])
+    return out.tolist() == [1.0, 3.0, 5.0]
+
+
+def _mpo_e50408a5():
+    """_optimize_space_only: the price-shaped start sits inside the pump's band, never below its minimum (e50408a5)."""
+    import heatpump_optimizer.optimizer as om
+    from heatpump_optimizer.optimizer import ForecastSeries, SolveInputs
+    seen = []
+
+    class _Stop(Exception):
+        pass
+
+    def starts(*args, **kw):
+        seen.append(np.array(args[3], dtype=float))
+        raise _Stop
+
+    o = _mpo_opt(min_electrical_power=2.0, max_electrical_power=6.0)
+    try:
+        with mock.patch.object(om, "_space_only_starts", starts):
+            o.optimize(inputs=SolveInputs(
+                state=ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=0.0),
+                start_time=datetime(2026, 1, 15, 12, 0),
+                forecast=ForecastSeries(prices=np.array([1.0, 9.0, 9.0, 9.0, 9.0, 9.0]),
+                                        outdoor_temps=np.full(6, 0.0))))
+    except _Stop:
+        pass
+    return len(seen) == 1 and float(seen[0].min()) >= 2.0 and float(seen[0].max()) <= 6.0
+
+
+def _mpo_45535842():
+    """_pv_surplus_list: a surplus of exactly 1e-6 kW publishes no series (45535842)."""
+    o = _mpo_opt()
+    o._pv_surplus = np.array([1e-6, 0.0])
+    off = o._pv_surplus_list(2)
+    o._pv_surplus = np.array([2e-6, 0.0])
+    return off == [] and o._pv_surplus_list(2) == [0.0, 0.0]
+
+
+def _mpo_df43b236():
+    """_pv_self_consumed: a surplus of exactly 1e-6 kW consumes nothing, over 1000 hours (df43b236)."""
+    o = _mpo_opt()
+    o._pv_surplus = np.full(1000, 1e-6)
+    off = o._pv_self_consumed(np.ones(1000), 1.0)
+    o._pv_surplus = np.full(1000, 2e-6)
+    return off == 0.0 and o._pv_self_consumed(np.ones(1000), 1.0) == 0.002
+
+
+def _mpo_cb686f74():
+    """_pv_self_consumed: a plan longer than the surplus is read on the overlap (cb686f74)."""
+    o = _mpo_opt()
+    o._pv_surplus = np.array([1.0, 2.0])
+    return o._pv_self_consumed(np.array([3.0, 3.0, 3.0]), 1.0) == 3.0
+
+
+def _mpo_8d062eb9():
+    """_optimize_with_dhw: inside a demand window the temperature required now is the ready target (8d062eb9)."""
+    pi = _mpo_dhw_plan().predictive_info
+    return (pi["dhw_in_demand_window"] is True
+            and pi["dhw_required_temperature_now"] == pi["dhw_target_temperature"]
+            and pi["dhw_target_temperature"] > pi["dhw_min_temperature"])
+
+
+def _mpo_dhw_floor_level():
+    """Two plans from 02:00, ahead of the 06:00 window. One is capped at 0.1 kW total, so its
+    blocks sit at the planner's 0.1 kW floor, which dhw_planner.py calls an infeasibility, not a
+    plan. The other is uncapped, and its block is real heating."""
+    return _mpo_dhw_plan(0.1, hour=2), _mpo_dhw_plan(hour=2)
+
+
+def _mpo_ac159d7b():
+    """_optimize_with_dhw: blocks at the 0.1 kW planning floor are not planned heating hours (ac159d7b)."""
+    capped, free = _mpo_dhw_floor_level()
+    return (max(capped.dhw_power_schedule) == 0.1
+            and capped.predictive_info["dhw_planned_heating_hours"] == []
+            and free.predictive_info["dhw_planned_heating_hours"] != [])
+
+
+def _mpo_24899d07():
+    """_optimize_with_dhw: blocks at the 0.1 kW planning floor are not pre-heat hours (24899d07)."""
+    capped, free = _mpo_dhw_floor_level()
+    return (capped.dhw_power_schedule[0] == 0.1 and capped.predictive_info["dhw_in_demand_window"] is False
+            and capped.predictive_info["dhw_preheat_hours"] == 0.0
+            and free.predictive_info["dhw_preheat_hours"] > 0.0)
+
+
+def _mpo_495d6b24():
+    """_settlement_caps: a modelled wood tank settles against its own maximum temperature (495d6b24)."""
+    from heatpump_optimizer.optimizer import WOOD_TANK_MAX_TEMP
+    with mock.patch.object(ThermalParameters, "two_tank_modelled",
+                           new_callable=mock.PropertyMock, return_value=True):
+        two = _svc_opt()._settlement_caps(np.full(4, -5.0))
+    one = _svc_opt()._settlement_caps(np.full(4, -5.0))
+    return two.get("wood") == WOOD_TANK_MAX_TEMP and "wood" not in one
+
+
+def _mpo_384d6fb8():
+    """_buffer_charge_ceiling: a tank rated below the flow reference keeps its rating, in the cold too (384d6fb8)."""
+    o = _svc_opt(buffer_max_temp=30.0)
+    return o._buffer_charge_ceiling(-40.0) == 30.0 and o._buffer_charge_ceiling(15.0) == 30.0
+
+
+def _mpo_36d40b7b():
+    """_power_to_displace_schedule: an outdoor series shorter than the plan holds its last value (36d40b7b)."""
+    o = _svc_opt()
+    p = o.model.params.max_electrical_power
+    return len(o._power_to_displace_schedule(np.full(3, p), np.full(2, -5.0))) == 3
+
+
+def _mpo_40f9510e():
+    """_power_to_displace_schedule: the smoothed command never leaves [displace_min, displace_max] (40f9510e)."""
+    o = _svc_opt(ecl110_displace_min=2.0, ecl110_displace_max=10.0, ecl110_pid_time_constant_hours=4.0)
+    out = o._power_to_displace_schedule(np.full(4, o.model.params.max_electrical_power), np.full(4, -5.0))
+    return min(out) >= 2.0 and max(out) <= 10.0
+
+
+def _mpo_3b62d281():
+    """get_current_action: a plan with no steps is the idle action (3b62d281)."""
+    o = _mpo_opt()
+    return o.get_current_action(SimpleNamespace(timestamps=[]), datetime(2026, 1, 15, 12, 0)) == o._idle_action()
+
+
+def _mpo_pins() -> dict[str, bool]:
+    table = {
+        "dacd4cc6 no holiday calendar gives no flags": _mpo_dacd4cc6,
+        "78426205 fallback finite-difference step moves a large x0": _mpo_78426205,
+        "5b2af4e0 a step landing on a bound is kept": _mpo_5b2af4e0,
+        "26cd5e23 a plan 1e-9 lower does not win": _mpo_26cd5e23,
+        "6db9f7d9 empty horizon has no space reasons": _mpo_6db9f7d9,
+        "43242c56 space step at the threshold is idle": _mpo_43242c56_space,
+        "ac6d90d7 short room series read at its end": _mpo_ac6d90d7,
+        "43242c56 hot-water step at the threshold is idle": _mpo_43242c56_dhw,
+        "c87a208a short pins leave the bounds' tail free": _mpo_c87a208a_bounds,
+        "b5267853 bound pin 0.5 forces on": _mpo_b5267853,
+        "c87a208a short pins leave the reasons' tail": _mpo_c87a208a_reasons,
+        "69bbbda7 reason pin 0.5 reads manual": _mpo_69bbbda7,
+        "43e0c376 empty baseline is no load": _mpo_43e0c376,
+        "19e7fefe long baseline truncated": _mpo_19e7fefe,
+        "54840de4 SciPy success is optimal": _mpo_54840de4,
+        "ddd90b1f tank at ambient without demand survives": _mpo_ddd90b1f_cmp,
+        "ddd90b1f tank below ambient never over 1": _mpo_ddd90b1f_guard,
+        "1a5e5be6 zero house COP priced finitely": _mpo_1a5e5be6,
+        "a8295e2d zero buffer COP priced finitely": _mpo_a8295e2d,
+        "9bb715a6 zero single-sum COP priced finitely": _mpo_9bb715a6,
+        "055feb1c long step averages no empty slice": _mpo_055feb1c,
+        "2295f470 boundary start is aligned": _mpo_2295f470,
+        "490abb71 steps to the window boundary": _mpo_490abb71,
+        "2641a2a6 empty forecast summary": _mpo_2641a2a6,
+        "ed2d6ba6 200 W/m2 is not a peak": _mpo_ed2d6ba6,
+        "22184b9a solar fraction bounded both ways": _mpo_22184b9a,
+        "253672a0 0.1 mm/h is not rain": _mpo_253672a0,
+        "86078a63 downpour capped at the multiplier": _mpo_86078a63,
+        "9d25ee00 no release, one solve and one check": _mpo_9d25ee00,
+        "7add1271 released space step reported": _mpo_7add1271,
+        "5fc3725f released hot-water step reported": _mpo_5fc3725f,
+        "de6d4fb9 wholesale release spares free and forced-on pins": _mpo_de6d4fb9,
+        "d9b2b8a5 hold candidate 1e-9 better is not adopted": _mpo_d9b2b8a5,
+        "d7face80 n-entry trajectory judged from its first": _mpo_d7face80,
+        "02bb0a69 no requirement, no tank shortfall": _mpo_02bb0a69,
+        "b373b301 equal-length tank trajectory from its first": _mpo_b373b301,
+        "499eb4d6 long tank trajectory on the overlap": _mpo_499eb4d6,
+        "979263b5 empty requirement, no shortfall": _mpo_979263b5,
+        "cf033f9b empty or mismatched plan proposes no hold": _mpo_cf033f9b,
+        "d4fe0ab5 5 % spread is flat": _mpo_d4fe0ab5,
+        "b467baf0 no refusal, no cap change": _mpo_b467baf0,
+        "92c9617c breach past the pins walks back": _mpo_92c9617c,
+        "796b2800 0.5 pin walked past": _mpo_796b2800,
+        "1a159a14 short room series read at its end": _mpo_1a159a14,
+        "60d71c27 short floors hold their last": _mpo_60d71c27,
+        "100f498e step past the pins is free": _mpo_100f498e,
+        "9384ba6e floor under a 0.5 pin is no breach": _mpo_9384ba6e,
+        "17730fd3 short tank requirement read on the overlap": _mpo_17730fd3,
+        "32915bf0 off-block from step 0 released whole": _mpo_32915bf0,
+        "37394cac short bounds leave the guess's tail": _mpo_37394cac,
+        "e50408a5 price-shaped start inside the pump band": _mpo_e50408a5,
+        "45535842 1e-6 kW surplus publishes no series": _mpo_45535842,
+        "df43b236 1e-6 kW surplus consumes nothing": _mpo_df43b236,
+        "cb686f74 long plan read on the surplus overlap": _mpo_cb686f74,
+        "8d062eb9 demand window requires the ready target": _mpo_8d062eb9,
+        "ac159d7b 0.1 kW floor blocks are not planned hours": _mpo_ac159d7b,
+        "24899d07 0.1 kW floor blocks are not pre-heat hours": _mpo_24899d07,
+        "495d6b24 wood tank settles at its maximum": _mpo_495d6b24,
+        "384d6fb8 tank rated under the flow reference keeps its rating": _mpo_384d6fb8,
+        "36d40b7b short outdoor series holds its last": _mpo_36d40b7b,
+        "40f9510e smoothed displace stays in its band": _mpo_40f9510e,
+        "3b62d281 empty plan is the idle action": _mpo_3b62d281,
+    }
+    return {name: _solver_safe(fn) for name, fn in table.items()}
+# <<< R11-MUTPIN-optimizer
+
+
 # --- R11-MUTPIN-sysid
 # The sysid.py mutation sites no closure driver killed at 004f30d3f5 (mutpin drain,
 # design a15b43a7). Each check drives the production symbol at the input that separates
@@ -6801,6 +7535,10 @@ def main() -> int:
         R.check(f"R11-MUTPIN-sysid {name}", ok)
     for name, ok in _lgm_pins().items():
         R.check(f"R11-MUTPIN-legionella {name}", ok)
+    for name, ok in _topology_pins().items():
+        R.check(f"R11-MUTPIN-topology {name}", ok)
+    for name, ok in _mpo_pins().items():
+        R.check(f"R11-MUTPIN-optimizer {name}", ok)
     return R.close("GUARD PIN CHECKS")
 
 
diff --git a/tests/manual_plan.py b/tests/manual_plan.py
index e8e6837c68..d81b0f17e9 100644
--- a/tests/manual_plan.py
+++ b/tests/manual_plan.py
@@ -336,6 +336,91 @@ def test_channel_semantics(R: Results) -> None:
     # 02:00-03:00 slot's [8, 9, 10, 11]).
 
 
+def _raises_plan_error(call) -> str:
+    """'ManualPlanError', 'none', or the other exception's type name."""
+    try:
+        call()
+    except ManualPlanError:
+        return "ManualPlanError"
+    except Exception as err:  # noqa: BLE001 - named in the check's detail
+        return type(err).__name__
+    return "none"
+
+
+def test_boundaries(R: Results) -> None:
+    """Each edge the parser, expiry and window clamp decide on, from both sides."""
+    R.section("Boundaries: slot shape, adjacency, expiry instant, window edge")
+    ref = START
+    two, three, four = (START + timedelta(hours=h) for h in (2, 3, 4))
+
+    # Slots given as datetime objects (a coordinator restore, a test caller)
+    # are taken as-is, not refused for not being ISO strings.
+    try:
+        objs = parse_channel([{"start": two, "end": three}], ref)
+    except ManualPlanError as err:
+        objs = f"refused: {err}"
+    R.check("datetime slot bounds are accepted unchanged", objs == [(two, three)], f"got {objs!r}")
+
+    # A non-sequence is refused, never iterated: an empty mapping or string
+    # iterates to nothing and would read as "off for the whole period".
+    for label, raw in (("an empty mapping", {}), ("an empty string", ""), ("a number", 5)):
+        got = _raises_plan_error(lambda raw=raw: parse_channel(raw, ref))
+        R.check(f"{label} as a channel is a ManualPlanError", got == "ManualPlanError", f"got {got}")
+
+    # Back-to-back slots share an instant without overlapping.
+    try:
+        adjacent = parse_channel([_slot(3, 4), _slot(2, 3)], ref)
+    except ManualPlanError as err:
+        adjacent = f"refused: {err}"
+    R.check(
+        "back-to-back slots (one ends where the next starts) are accepted",
+        adjacent == [(two, three), (three, four)],
+        f"got {adjacent!r}",
+    )
+
+    # Expiry is inclusive: at the expiry instant the override no longer applies.
+    ov = ManualOverride(space_slots=None, dhw_slots=[], expires_at=four)
+    R.check("is_expired at the expiry instant", ov.is_expired(four) is True)
+    R.check("not expired one second before it", ov.is_expired(four - timedelta(seconds=1)) is False)
+
+    # A single step with no step_length falls back to a 15-minute step.
+    try:
+        one = ov.channel_pins(CHANNEL_DHW, [two])
+    except Exception as err:  # noqa: BLE001 - the regression is a crash
+        one = f"{type(err).__name__}: {err}"
+    R.check("a one-step horizon gets one pin, forced off", one == [0.0], f"got {one!r}")
+
+    # build_override refuses an expiry equal to now; one second later is kept.
+    got = _raises_plan_error(
+        lambda: build_override(dhw_slots=None, space_slots=None, expires_at=ref, now=ref)
+    )
+    R.check("expires_at == now is refused as not in the future", got == "ManualPlanError", f"got {got}")
+    later = build_override(
+        dhw_slots=None, space_slots=None, expires_at=ref + timedelta(seconds=1), now=ref
+    )
+    R.check("expires_at one second after now is kept", later.expires_at == ref + timedelta(seconds=1))
+
+    # An expiry exactly on the window edge is kept as the caller wrote it (its
+    # own offset, which to_dict persists); only one past the edge is clamped.
+    utc_now = datetime(2026, 1, 15, 0, 0, tzinfo=timezone.utc)
+    plus1 = timezone(timedelta(hours=1))
+    edge = (utc_now + timedelta(hours=MANUAL_PLAN_WINDOW_HOURS)).astimezone(plus1)
+    on_edge = build_override(dhw_slots=None, space_slots=None, expires_at=edge, now=utc_now)
+    R.check(
+        "an expiry on the window edge keeps the caller's offset",
+        on_edge.to_dict()["expires_at"] == edge.isoformat(),
+        f"stored {on_edge.to_dict()['expires_at']} for {edge.isoformat()}",
+    )
+    past = build_override(
+        dhw_slots=None, space_slots=None, expires_at=edge + timedelta(seconds=1), now=utc_now
+    )
+    R.check(
+        "an expiry one second past the edge is clamped to the edge",
+        past.expires_at == edge and past.expires_at.utcoffset() == timedelta(0),
+        f"stored {past.expires_at.isoformat()}",
+    )
+
+
 def test_serialization(R: Results) -> None:
     R.section("Serialisation round-trip")
     now = START
@@ -1693,6 +1778,7 @@ def _run() -> int:
     R = Results("Manual plan override")
     test_parsing(R)
     test_channel_semantics(R)
+    test_boundaries(R)
     test_serialization(R)
     test_pins_change_schedule(R)
     test_off_window_over_pins(R)
diff --git a/tests/mutation_ledger/killed_by/__init__.py/_lazy.RETURN_DEL.2594f5a5.json b/tests/mutation_ledger/killed_by/__init__.py/_lazy.RETURN_DEL.2594f5a5.json
new file mode 100644
index 0000000000..bae5e339c3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/__init__.py/_lazy.RETURN_DEL.2594f5a5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/__init__.py:_lazy RETURN_DEL 2594f5a5",
+  "killed_by": "tests/features.py",
+  "old": "    return importlib.import_module(f\".{module}\", __package__)",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.aa88c6c9.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.aa88c6c9.json
deleted file mode 100644
index 066fd0efe7..0000000000
--- a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.BOOLOP.aa88c6c9.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable BOOLOP aa88c6c9",
-  "killed_by": "tests/guard_pins.py",
-  "old": "        return isinstance(value, int) and not isinstance(value, bool)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return isinstance(value, int) or not isinstance(value, bool)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.CMP_BOUND.fb207657.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.CMP_BOUND.fb207657.json
new file mode 100644
index 0000000000..b561172ec4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.CMP_BOUND.fb207657.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable CMP_BOUND fb207657",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "        return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= top",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return isinstance(value, int) and not isinstance(value, bool) and 0 < value <= top`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/arbiter_record.py/writable.RETURN_DEL.fb207657.json b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.RETURN_DEL.fb207657.json
new file mode 100644
index 0000000000..1aaea3c367
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/arbiter_record.py/writable.RETURN_DEL.fb207657.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/arbiter_record.py:writable RETURN_DEL fb207657",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= top",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_reauth.RETURN_DEL.e84a5d44.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_reauth.RETURN_DEL.e84a5d44.json
new file mode 100644
index 0000000000..850ae19caa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_reauth.RETURN_DEL.e84a5d44.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_reauth RETURN_DEL e84a5d44",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        return await self.async_step_reauth_confirm()",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_quick_setup.GUARD_OFF.a59555d9.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_quick_setup.GUARD_OFF.a59555d9.json
new file mode 100644
index 0000000000..6924f0edf7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow.async_step_quick_setup.GUARD_OFF.a59555d9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow.async_step_quick_setup GUARD_OFF a59555d9",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            if untouched:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._inputs_unhealthy.RETURN_DEL.b2c499b3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._inputs_unhealthy.RETURN_DEL.6d1fcf75.json
similarity index 63%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._inputs_unhealthy.RETURN_DEL.b2c499b3.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._inputs_unhealthy.RETURN_DEL.6d1fcf75.json
index 55b577cd7f..b26ec768ea 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._inputs_unhealthy.RETURN_DEL.b2c499b3.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._inputs_unhealthy.RETURN_DEL.6d1fcf75.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._inputs_unhealthy RETURN_DEL b2c499b3",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._inputs_unhealthy RETURN_DEL 6d1fcf75",
   "killed_by": "tests/features.py",
-  "old": "        return self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_POWER_ENTITY)",
+  "old": "        return self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, CONF_OUTDOOR_TEMP_ENTITY, CONF_POWER_ENTITY) or (room if room == ROOMS_PARTIAL_FREEZE else None)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.2151c6b7.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.2151c6b7.json
deleted file mode 100644
index d31f7a4ed3..0000000000
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._update_current_state.GUARD_OFF.2151c6b7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._update_current_state GUARD_OFF 2151c6b7",
-  "killed_by": "tests/features.py",
-  "old": "        if indoor.ok:",
-  "reason": "Recorded by `mutation_table.py --drain` against 994695e06c4c2b78d6420f82c322188317817f91: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/house_level.BOOLOP.cdd50aa0.json b/tests/mutation_ledger/killed_by/coordinator.py/house_level.BOOLOP.cdd50aa0.json
new file mode 100644
index 0000000000..9331a42251
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/house_level.BOOLOP.cdd50aa0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:house_level BOOLOP cdd50aa0",
+  "killed_by": "tests/entities.py",
+  "old": "    if indoor.ok and indoor.value is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if indoor.ok or indoor.value is not None:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/house_level.GUARD_OFF.cdd50aa0.json b/tests/mutation_ledger/killed_by/coordinator.py/house_level.GUARD_OFF.cdd50aa0.json
new file mode 100644
index 0000000000..7fc5de2bfc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/house_level.GUARD_OFF.cdd50aa0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:house_level GUARD_OFF cdd50aa0",
+  "killed_by": "tests/features.py",
+  "old": "    if indoor.ok and indoor.value is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/house_level.RETURN_DEL.e1eafedf.json b/tests/mutation_ledger/killed_by/coordinator.py/house_level.RETURN_DEL.e1eafedf.json
new file mode 100644
index 0000000000..2e3a19dc0d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/coordinator.py/house_level.RETURN_DEL.e1eafedf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:house_level RETURN_DEL e1eafedf",
+  "killed_by": "tests/solar_alignment.py",
+  "old": "    return rooms.house_c(readings, two_zone, held_c if planned_c is None else planned_c)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/solar_alignment.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_draws.py/DrawStats.quantile.GUARD_OFF.a61e2336.json b/tests/mutation_ledger/killed_by/dhw_draws.py/DrawStats.quantile.GUARD_OFF.a61e2336.json
new file mode 100644
index 0000000000..45c73ea808
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_draws.py/DrawStats.quantile.GUARD_OFF.a61e2336.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_draws.py:DrawStats.quantile GUARD_OFF a61e2336",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "        if not events:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.RETURN_DEL.90660fdb~2.json b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.RETURN_DEL.90660fdb~2.json
new file mode 100644
index 0000000000..02e0efc119
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_planner.py/DhwPlanner._plan_dhw_min_cost.RETURN_DEL.90660fdb~2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost RETURN_DEL 90660fdb#2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                return best",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_schedule.py/parse_day_overrides.GUARD_OFF.d061db3d.json b/tests/mutation_ledger/killed_by/dhw_schedule.py/parse_day_overrides.GUARD_OFF.d061db3d.json
new file mode 100644
index 0000000000..8011226717
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_schedule.py/parse_day_overrides.GUARD_OFF.d061db3d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_schedule.py:parse_day_overrides GUARD_OFF d061db3d",
+  "killed_by": "tests/features.py",
+  "old": "        if not spec:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/disinfection.py/DisinfectionSwitch.turn_on.GUARD_OFF.a2a07e97.json b/tests/mutation_ledger/killed_by/disinfection.py/DisinfectionSwitch.turn_on.GUARD_OFF.a2a07e97.json
new file mode 100644
index 0000000000..8b23aecd45
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/disinfection.py/DisinfectionSwitch.turn_on.GUARD_OFF.a2a07e97.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/disinfection.py:DisinfectionSwitch.turn_on GUARD_OFF a2a07e97",
+  "killed_by": "tests/features.py",
+  "old": "        if self.memo is True:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/entity.py/_finite.GUARD_OFF.710abac2.json b/tests/mutation_ledger/killed_by/entity.py/_finite.GUARD_OFF.710abac2.json
new file mode 100644
index 0000000000..8f2adec569
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entity.py/_finite.GUARD_OFF.710abac2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entity.py:_finite GUARD_OFF 710abac2",
+  "killed_by": "tests/entities.py",
+  "old": "    if isinstance(value, dict):",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatDetector._update_activation.BOOLOP.5b7a2afe.json b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatDetector._update_activation.BOOLOP.5b7a2afe.json
new file mode 100644
index 0000000000..5e024a027c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatDetector._update_activation.BOOLOP.5b7a2afe.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_activation BOOLOP 5b7a2afe",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if state.active and self._releases >= cfg.release_samples:",
+  "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`if state.active or self._releases >= cfg.release_samples:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatDetector._update_activation.RETURN_DEL.a774c5c5~2.json b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatDetector._update_activation.RETURN_DEL.a774c5c5~2.json
new file mode 100644
index 0000000000..dc19fcc400
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/external_heat.py/ExternalHeatDetector._update_activation.RETURN_DEL.a774c5c5~2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_activation RETURN_DEL a774c5c5#2",
+  "killed_by": "tests/features_inputs.py",
+  "old": "            return self.state",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.17af2c12.json b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.17af2c12.json
new file mode 100644
index 0000000000..b68837fcba
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_lift.py/@module.CONST.17af2c12.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_lift.py:<module> CONST 17af2c12",
+  "killed_by": "tests/features.py",
+  "old": "FLOW_BIAS_ALPHA = 0.1",
+  "reason": "Recorded by `mutation_table.py --drain`: CONST (`FLOW_BIAS_ALPHA = 0.2`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/parse_bool.GUARD_OFF.72512a99.json b/tests/mutation_ledger/killed_by/inputs.py/parse_bool.GUARD_OFF.72512a99.json
new file mode 100644
index 0000000000..00f9bfb40c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/parse_bool.GUARD_OFF.72512a99.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:parse_bool GUARD_OFF 72512a99",
+  "killed_by": "tests/features.py",
+  "old": "    if token in BOOL_FALSE:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=72."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.CMP_BOUND.6eb51406.json b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.CMP_BOUND.6eb51406.json
new file mode 100644
index 0000000000..78b730b864
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.CMP_BOUND.6eb51406.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:ManualOverride.channel_pins CMP_BOUND 6eb51406",
+  "killed_by": "tests/manual_plan.py",
+  "old": "                if len(step_starts) > 1",
+  "reason": "R11-MUTPIN-manual-plan: CMP_BOUND (`>` to `>=`) is killed by tests/manual_plan.py test_boundaries, check \"a one-step horizon gets one pin, forced off\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.CMP_BOUND.a62fd3c7.json b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.CMP_BOUND.a62fd3c7.json
new file mode 100644
index 0000000000..1e7425c6f2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.CMP_BOUND.a62fd3c7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:ManualOverride.channel_pins CMP_BOUND a62fd3c7",
+  "killed_by": "tests/manual_plan.py",
+  "old": "            in_slot = any(start < step_end and end > ref_at for start, end in spans)",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`in_slot = any(start <= step_end and end > ref_at for start, end in spans)`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=6. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.RETURN_DEL.5a8ea1a0.json b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.RETURN_DEL.5a8ea1a0.json
new file mode 100644
index 0000000000..d07dd20ddf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.channel_pins.RETURN_DEL.5a8ea1a0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:ManualOverride.channel_pins RETURN_DEL 5a8ea1a0",
+  "killed_by": "tests/manual_plan.py",
+  "old": "        return pins",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.is_expired.CMP_BOUND.3514ea5b.json b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.is_expired.CMP_BOUND.3514ea5b.json
new file mode 100644
index 0000000000..8419c6e8b7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/ManualOverride.is_expired.CMP_BOUND.3514ea5b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:ManualOverride.is_expired CMP_BOUND 3514ea5b",
+  "killed_by": "tests/manual_plan.py",
+  "old": "        return _instant(_coerce_awareness(now, self.expires_at)) >= _instant(self.expires_at)",
+  "reason": "R11-MUTPIN-manual-plan: CMP_BOUND (`>=` to `>`) is killed by tests/manual_plan.py test_boundaries, check \"is_expired at the expiry instant\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/_parse_dt.GUARD_OFF.91757f64.json b/tests/mutation_ledger/killed_by/manual_plan.py/_parse_dt.GUARD_OFF.91757f64.json
new file mode 100644
index 0000000000..9273a73a76
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/_parse_dt.GUARD_OFF.91757f64.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:_parse_dt GUARD_OFF 91757f64",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    if isinstance(value, datetime):",
+  "reason": "R11-MUTPIN-manual-plan: GUARD_OFF (`if False:`) is killed by tests/manual_plan.py test_boundaries, check \"datetime slot bounds are accepted unchanged\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/build_override.CMP_BOUND.72f713eb.json b/tests/mutation_ledger/killed_by/manual_plan.py/build_override.CMP_BOUND.72f713eb.json
new file mode 100644
index 0000000000..53abf158b5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/build_override.CMP_BOUND.72f713eb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:build_override CMP_BOUND 72f713eb",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    if _instant(expires_ref) > _instant(cap):",
+  "reason": "R11-MUTPIN-manual-plan: CMP_BOUND (`>` to `>=`) is killed by tests/manual_plan.py test_boundaries, check \"an expiry on the window edge keeps the caller's offset\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/build_override.CMP_BOUND.bc7e64fc.json b/tests/mutation_ledger/killed_by/manual_plan.py/build_override.CMP_BOUND.bc7e64fc.json
new file mode 100644
index 0000000000..272e9003da
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/build_override.CMP_BOUND.bc7e64fc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:build_override CMP_BOUND bc7e64fc",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    if _instant(expires_ref) <= _instant(now):",
+  "reason": "R11-MUTPIN-manual-plan: CMP_BOUND (`<=` to `<`) is killed by tests/manual_plan.py test_boundaries, check \"expires_at == now is refused as not in the future\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.CMP_BOUND.ddcba4cb.json b/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.CMP_BOUND.ddcba4cb.json
new file mode 100644
index 0000000000..ca3306c04d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.CMP_BOUND.ddcba4cb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:parse_channel CMP_BOUND ddcba4cb",
+  "killed_by": "tests/manual_plan.py",
+  "old": "        if next_start < prev_end:",
+  "reason": "R11-MUTPIN-manual-plan: CMP_BOUND (`<` to `<=`) is killed by tests/manual_plan.py test_boundaries, check \"back-to-back slots (one ends where the next starts) are accepted\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.GUARD_OFF.1375fd1e.json b/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.GUARD_OFF.1375fd1e.json
new file mode 100644
index 0000000000..cff8f852c2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.GUARD_OFF.1375fd1e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:parse_channel GUARD_OFF 1375fd1e",
+  "killed_by": "tests/manual_plan.py",
+  "old": "    if not isinstance(raw, (list, tuple)):",
+  "reason": "R11-MUTPIN-manual-plan: GUARD_OFF (`if False:`) is killed by tests/manual_plan.py test_boundaries, check \"an empty mapping as a channel is a ManualPlanError\"; proven by tools/audit/seat/mutant_run.py --spec (NULL survived; SURVIVED at 5e31b97e31 before the check, KILLED after)."
+}
diff --git a/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.GUARD_OFF.6aa15d4b.json b/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.GUARD_OFF.6aa15d4b.json
new file mode 100644
index 0000000000..b33b2c2467
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/manual_plan.py/parse_channel.GUARD_OFF.6aa15d4b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:parse_channel GUARD_OFF 6aa15d4b",
+  "killed_by": "tests/manual_plan.py",
+  "old": "        if not isinstance(item, dict) or \"start\" not in item or \"end\" not in item:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/manual_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/narrative.py/build.CMP_BOUND.3cefd0cc.json b/tests/mutation_ledger/killed_by/narrative.py/build.CMP_BOUND.3cefd0cc.json
new file mode 100644
index 0000000000..17d5f7488f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/narrative.py/build.CMP_BOUND.3cefd0cc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/narrative.py:build CMP_BOUND 3cefd0cc",
+  "killed_by": "tests/features_surface.py",
+  "old": "        if reason not in ZERO_ENERGY_REASONS and entry[\"kwh\"] < 0.05:",
+  "reason": "Recorded by hand for R11-MUTPIN-narrative, 2026-12-06: CMP_BOUND (`entry[\"kwh\"] <= 0.05`) fails tests/features_surface.py's check \"the narrative keeps a reason that drew exactly 0.05 kWh and drops one below it, on either channel and on their sum; a zero-energy reason stays at 0 kWh\" (KILLED), measured by tools/audit/seat/mutant_run.py --spec against 3f0c3c8393 plus this group's checks; the unedited tree passes it (NULL SURVIVED), and at 3f0c3c8393 without the checks the same mutant SURVIVED."
+}
diff --git a/tests/mutation_ledger/killed_by/narrative.py/group_by_reason.CMP_BOUND.52c605d5.json b/tests/mutation_ledger/killed_by/narrative.py/group_by_reason.CMP_BOUND.52c605d5.json
new file mode 100644
index 0000000000..cdf6feaa5f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/narrative.py/group_by_reason.CMP_BOUND.52c605d5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/narrative.py:group_by_reason CMP_BOUND 52c605d5",
+  "killed_by": "tests/features_surface.py",
+  "old": "        price = float(prices[i]) if i < len(prices) else 0.0",
+  "reason": "Recorded by hand for R11-MUTPIN-narrative, 2026-12-06: CMP_BOUND (`i <= len(prices)`) fails tests/features_surface.py's check \"a step past the end of the price list counts its energy and hours at a zero price\" (KILLED), measured by tools/audit/seat/mutant_run.py --spec against 3f0c3c8393 plus this group's checks; the unedited tree passes it (NULL SURVIVED), and at 3f0c3c8393 without the checks the same mutant SURVIVED."
+}
diff --git a/tests/mutation_ledger/killed_by/open_meteo.py/OpenMeteoSolar._fetch_forecast.GUARD_OFF.a67164f4.json b/tests/mutation_ledger/killed_by/open_meteo.py/OpenMeteoSolar._fetch_forecast.GUARD_OFF.a67164f4.json
new file mode 100644
index 0000000000..4d09f9bcd7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/open_meteo.py/OpenMeteoSolar._fetch_forecast.GUARD_OFF.a67164f4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar._fetch_forecast GUARD_OFF a67164f4",
+  "killed_by": "tests/open_meteo.py",
+  "old": "        if humidity:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/open_meteo.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.51d622d2.json b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.51d622d2.json
new file mode 100644
index 0000000000..19450c9f55
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.51d622d2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:<module> CONST 51d622d2",
+  "killed_by": "tests/guard_pins.py",
+  "old": "_LBFGSB_RESTART_KEEP_REL = 2e-5",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CONST (`_LBFGSB_RESTART_KEEP_REL = 4e-05e-5`) took tests/guard_pins.py red at 56c9b14ae9 and at the merge base 578ebe43c3 alike. The inventory's own mutant text `_LBFGSB_RESTART_KEEP_REL = 4e-05e-5` does not compile (the CONST operator's number pattern doubles the mantissa `2` of `2e-5` and keeps the exponent), so it is red under any driver that imports the module; the value it means, `= 4e-05`, was driven as its own spec mutant and is killed by the existing check named, at the head and at the merge base alike. The drain box recorded this anchor alive; this PR's merge-base run reads it killed, and why the box did not was not measured."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.055feb1c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.055feb1c.json
new file mode 100644
index 0000000000..178d0c4209
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.CMP_BOUND.055feb1c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._anticipatory_weights CMP_BOUND 055feb1c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if end <= i:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if end < i:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 055feb1c long step averages no empty slice'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.GUARD_OFF.055feb1c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.GUARD_OFF.055feb1c.json
new file mode 100644
index 0000000000..cb8ca08496
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._anticipatory_weights.GUARD_OFF.055feb1c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._anticipatory_weights GUARD_OFF 055feb1c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if end <= i:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): GUARD_OFF (`if False:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 055feb1c long step averages no empty slice'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.GUARD_OFF.384d6fb8.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.GUARD_OFF.384d6fb8.json
new file mode 100644
index 0000000000..edced4871f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.GUARD_OFF.384d6fb8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling GUARD_OFF 384d6fb8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if hi <= lo:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): GUARD_OFF (`if False:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 384d6fb8 tank rated under the flow reference keeps its rating'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.CMP_BOUND.d4fe0ab5.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.CMP_BOUND.d4fe0ab5.json
new file mode 100644
index 0000000000..94f5950d34
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.CMP_BOUND.d4fe0ab5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._derive_hold_schedule CMP_BOUND d4fe0ab5",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if p85 <= p25 * 1.05:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if p85 < p25 * 1.05:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer d4fe0ab5 5 % spread is flat'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.cf033f9b.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.cf033f9b.json
new file mode 100644
index 0000000000..6a334e4066
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.cf033f9b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._derive_hold_schedule GUARD_OFF cf033f9b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if n == 0 or len(prices) != n:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): GUARD_OFF (`if False:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer cf033f9b empty or mismatched plan proposes no hold'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._expand_off_blocks.CMP_BOUND.32915bf0.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._expand_off_blocks.CMP_BOUND.32915bf0.json
new file mode 100644
index 0000000000..f42d903f90
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._expand_off_blocks.CMP_BOUND.32915bf0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._expand_off_blocks CMP_BOUND 32915bf0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            while j >= 0 and not _pin_is_free(float(pins[j])) and float(pins[j]) < 0.5:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`while j > 0 and not _pin_is_free(float(pins[j])) and float(pins[j]) < 0.5:` and `while j >= 0 and not _pin_is_free(float(pins[j])) and float(pins[j]) <= 0.5:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 32915bf0 off-block from step 0 released whole'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 2 were alive. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_space_only.CLAMP_DROP.e50408a5.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_space_only.CLAMP_DROP.e50408a5.json
new file mode 100644
index 0000000000..d89b8e08f6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._optimize_space_only.CLAMP_DROP.e50408a5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_space_only CLAMP_DROP e50408a5",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        initial_power = np.clip(initial_power, p_min, p_max)",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`initial_power = (initial_power)`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer e50408a5 price-shaped start inside the pump band'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CLAMP_DROP.40f9510e.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CLAMP_DROP.40f9510e.json
new file mode 100644
index 0000000000..27fcf99236
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CLAMP_DROP.40f9510e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CLAMP_DROP 40f9510e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            filtered.append(round(float(np.clip(effective, d_min, d_max)), 1))",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`filtered.append(round(float((effective)), 1))`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 40f9510e smoothed displace stays in its band'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CMP_BOUND.36d40b7b.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CMP_BOUND.36d40b7b.json
new file mode 100644
index 0000000000..afa71e3ee8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CMP_BOUND.36d40b7b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CMP_BOUND 36d40b7b",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            out_t = outdoor_temps[i] if i < len(outdoor_temps) else outdoor_temps[-1]",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`out_t = outdoor_temps[i] if i <= len(outdoor_temps) else outdoor_temps[-1]`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 36d40b7b short outdoor series holds its last'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.BOOLOP.02bb0a69.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.BOOLOP.02bb0a69.json
new file mode 100644
index 0000000000..2e2cd23356
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.BOOLOP.02bb0a69.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports BOOLOP 02bb0a69",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            if requirement is not None and dhw_trajectory:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): BOOLOP (`if requirement is not None or dhw_trajectory:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 02bb0a69 no requirement, no tank shortfall'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.499eb4d6.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.499eb4d6.json
new file mode 100644
index 0000000000..3515b726b1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CLAMP_DROP.499eb4d6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CLAMP_DROP 499eb4d6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                steps = min(planned.size, req.size)",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`steps = (planned.size)`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 499eb4d6 long tank trajectory on the overlap'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.979263b5.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.979263b5.json
new file mode 100644
index 0000000000..42d2351126
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.979263b5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CMP_BOUND 979263b5",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if steps > 0:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if steps >= 0:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 979263b5 empty requirement, no shortfall'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.b373b301.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.b373b301.json
new file mode 100644
index 0000000000..9c2503bfca
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.b373b301.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CMP_BOUND b373b301",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                planned = planned[1:] if planned.size > req.size else planned",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`planned = planned[1:] if planned.size >= req.size else planned`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer b373b301 equal-length tank trajectory from its first'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.d7face80.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.d7face80.json
new file mode 100644
index 0000000000..dc3232c4e4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._publish_breach_reports.CMP_BOUND.d7face80.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._publish_breach_reports CMP_BOUND d7face80",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            planned = trajectory[1:] if trajectory.size > n_steps else trajectory",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`planned = trajectory[1:] if trajectory.size >= n_steps else trajectory`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer d7face80 n-entry trajectory judged from its first'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pv_self_consumed.CLAMP_DROP.cb686f74.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pv_self_consumed.CLAMP_DROP.cb686f74.json
new file mode 100644
index 0000000000..4796fd31d7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pv_self_consumed.CLAMP_DROP.cb686f74.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._pv_self_consumed CLAMP_DROP cb686f74",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        n = min(len(power), len(self._pv_surplus))",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`n = (len(power))`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer cb686f74 long plan read on the surplus overlap'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pv_self_consumed.CMP_BOUND.df43b236.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pv_self_consumed.CMP_BOUND.df43b236.json
new file mode 100644
index 0000000000..53842acf83
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pv_self_consumed.CMP_BOUND.df43b236.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._pv_self_consumed CMP_BOUND df43b236",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if self._pv_surplus is None or not np.any(self._pv_surplus > 1e-6):",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if self._pv_surplus is None or not np.any(self._pv_surplus >= 1e-6):`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer df43b236 1e-6 kW surplus consumes nothing'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pv_surplus_list.CMP_BOUND.45535842.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pv_surplus_list.CMP_BOUND.45535842.json
new file mode 100644
index 0000000000..ec49228e45
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._pv_surplus_list.CMP_BOUND.45535842.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._pv_surplus_list CMP_BOUND 45535842",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not np.any(self._pv_surplus > 1e-6):",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if not np.any(self._pv_surplus >= 1e-6):`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 45535842 1e-6 kW surplus publishes no series'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CLAMP_DROP.17730fd3.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CLAMP_DROP.17730fd3.json
new file mode 100644
index 0000000000..45464be92d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CLAMP_DROP.17730fd3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CLAMP_DROP 17730fd3",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            for i in range(min(len(result.dhw_power_schedule), len(req))):",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`for i in range((len(result.dhw_power_schedule))):`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 17730fd3 short tank requirement read on the overlap'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.100f498e.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.100f498e.json
new file mode 100644
index 0000000000..bc4326e071
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.100f498e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 100f498e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                pin = float(space_pins[i]) if i < len(space_pins) else float(\"nan\")",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`pin = float(space_pins[i]) if i <= len(space_pins) else float(\"nan\")`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 100f498e step past the pins is free'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.1a159a14.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.1a159a14.json
new file mode 100644
index 0000000000..8071e6f3a1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.1a159a14.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 1a159a14",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                temp = room[i + 1] if i + 1 < len(room) else room[-1]",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`temp = room[i + 1] if i + 1 <= len(room) else room[-1]`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 1a159a14 short room series read at its end'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.60d71c27.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.60d71c27.json
new file mode 100644
index 0000000000..749715972c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.60d71c27.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 60d71c27",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    if i < len(temp_min_bounds)",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if i <= len(temp_min_bounds)`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 60d71c27 short floors hold their last'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.9384ba6e.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.9384ba6e.json
new file mode 100644
index 0000000000..01a6177897
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps.CMP_BOUND.9384ba6e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps CMP_BOUND 9384ba6e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                pinned_off = not _pin_is_free(pin) and pin < 0.5",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`pinned_off = not _pin_is_free(pin) and pin <= 0.5`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 9384ba6e floor under a 0.5 pin is no breach'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.CMP_BOUND.796b2800.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.CMP_BOUND.796b2800.json
new file mode 100644
index 0000000000..f01a2b1281
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.CMP_BOUND.796b2800.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps._preceding_off CMP_BOUND 796b2800",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if not _pin_is_free(pin) and pin < 0.5:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if not _pin_is_free(pin) and pin <= 0.5:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 796b2800 0.5 pin walked past'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.CMP_BOUND.92c9617c.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.CMP_BOUND.92c9617c.json
new file mode 100644
index 0000000000..c58f326d38
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._safety_release_steps._preceding_off.CMP_BOUND.92c9617c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._safety_release_steps._preceding_off CMP_BOUND 92c9617c",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                pin = float(pins[j]) if j < len(pins) else float(\"nan\")",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`pin = float(pins[j]) if j <= len(pins) else float(\"nan\")`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 92c9617c breach past the pins walks back'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._seed_pinned_guess.CLAMP_DROP.37394cac.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._seed_pinned_guess.CLAMP_DROP.37394cac.json
new file mode 100644
index 0000000000..e6fcd0370b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._seed_pinned_guess.CLAMP_DROP.37394cac.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._seed_pinned_guess CLAMP_DROP 37394cac",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        for i in range(min(len(out), len(bounds))):",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`for i in range((len(out))):`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 37394cac short bounds leave the guess's tail'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.GUARD_OFF.495d6b24.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.GUARD_OFF.495d6b24.json
new file mode 100644
index 0000000000..eb34451e01
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._settlement_caps.GUARD_OFF.495d6b24.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._settlement_caps GUARD_OFF 495d6b24",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if p.two_tank_modelled:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): GUARD_OFF (`if False:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 495d6b24 wood tank settles at its maximum'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.GUARD_OFF.b467baf0.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.GUARD_OFF.b467baf0.json
new file mode 100644
index 0000000000..76d847235a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._tighten_buffer_caps.GUARD_OFF.b467baf0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._tighten_buffer_caps GUARD_OFF b467baf0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if refused is None:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): GUARD_OFF (`if False:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer b467baf0 no refusal, no cap change'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._window_offset_steps.CLAMP_DROP.490abb71.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._window_offset_steps.CLAMP_DROP.490abb71.json
new file mode 100644
index 0000000000..f72546abd5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._window_offset_steps.CLAMP_DROP.490abb71.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._window_offset_steps CLAMP_DROP 490abb71",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return max(0, int(round((window - phase) / max(dt * 60.0, 1e-6))))",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`return (0)` and `return max(0, int(round((window - phase) / (dt * 60.0))))`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 490abb71 steps to the window boundary'; against the merge base 578ebe43c3's tests/guard_pins.py 2 of 2 were alive. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._window_offset_steps.GUARD_OFF.2295f470.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._window_offset_steps.GUARD_OFF.2295f470.json
new file mode 100644
index 0000000000..c4b68b720f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer._window_offset_steps.GUARD_OFF.2295f470.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._window_offset_steps GUARD_OFF 2295f470",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if phase == 0:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): GUARD_OFF (`if False:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 2295f470 boundary start is aligned'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.3b62d281.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.3b62d281.json
new file mode 100644
index 0000000000..89546aadec
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.get_current_action.GUARD_OFF.3b62d281.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action GUARD_OFF 3b62d281",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if not result.timestamps:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): GUARD_OFF (`if False:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 3b62d281 empty plan is the idle action'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.CMP_BOUND.d9b2b8a5.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.CMP_BOUND.d9b2b8a5.json
new file mode 100644
index 0000000000..5c088ae8b4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.CMP_BOUND.d9b2b8a5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize CMP_BOUND d9b2b8a5",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    and candidate.objective_value < fixed_objective - 1e-9",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`and candidate.objective_value <= fixed_objective - 1e-9`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer d9b2b8a5 hold candidate 1e-9 better is not adopted'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.CMP_BOUND.de6d4fb9.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.CMP_BOUND.de6d4fb9.json
new file mode 100644
index 0000000000..20e72a7719
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.CMP_BOUND.de6d4fb9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize CMP_BOUND de6d4fb9",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                            if not _pin_is_free(value) and value < 0.5:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if not _pin_is_free(value) and value <= 0.5:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer de6d4fb9 wholesale release spares free and forced-on pins'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.9d25ee00.json b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.9d25ee00.json
new file mode 100644
index 0000000000..9becb3c932
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/HeatPumpOptimizer.optimize.GUARD_OFF.9d25ee00.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.optimize GUARD_OFF 9d25ee00",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if not rel_s and not rel_d:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): GUARD_OFF (`if False:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 9d25ee00 no release, one solve and one check'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig.baseline_load_array.GUARD_OFF.19e7fefe.json b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig.baseline_load_array.GUARD_OFF.19e7fefe.json
new file mode 100644
index 0000000000..7337ffcea0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig.baseline_load_array.GUARD_OFF.19e7fefe.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig.baseline_load_array GUARD_OFF 19e7fefe",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if values.size >= n_steps:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): GUARD_OFF (`if False:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 19e7fefe long baseline truncated'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig.baseline_load_array.GUARD_OFF.43e0c376.json b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig.baseline_load_array.GUARD_OFF.43e0c376.json
new file mode 100644
index 0000000000..8a6342f797
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/OptimizationConfig.baseline_load_array.GUARD_OFF.43e0c376.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig.baseline_load_array GUARD_OFF 43e0c376",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if values.size == 0:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): GUARD_OFF (`if False:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 43e0c376 empty baseline is no load'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_apply_pins_to_bounds.CLAMP_DROP.c87a208a.json b/tests/mutation_ledger/killed_by/optimizer.py/_apply_pins_to_bounds.CLAMP_DROP.c87a208a.json
new file mode 100644
index 0000000000..aeec4f8e63
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_apply_pins_to_bounds.CLAMP_DROP.c87a208a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_apply_pins_to_bounds CLAMP_DROP c87a208a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    for i in range(min(len(out), len(pins))):",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`for i in range((len(out))):`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer c87a208a short pins leave the bounds' tail free'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_apply_pins_to_bounds.CMP_BOUND.b5267853.json b/tests/mutation_ledger/killed_by/optimizer.py/_apply_pins_to_bounds.CMP_BOUND.b5267853.json
new file mode 100644
index 0000000000..615561ae59
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_apply_pins_to_bounds.CMP_BOUND.b5267853.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_apply_pins_to_bounds CMP_BOUND b5267853",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if pin >= 0.5:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if pin > 0.5:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer b5267853 bound pin 0.5 forces on'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.CLAMP_DROP.bef3bfe7.json b/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.CLAMP_DROP.bef3bfe7.json
deleted file mode 100644
index 714224c3d1..0000000000
--- a/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.CLAMP_DROP.bef3bfe7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_best_runs CLAMP_DROP bef3bfe7",
-  "killed_by": "tests/features.py",
-  "old": "    return min((float(scores[order[0]]), *scoped[order[0]]), resolved, key=lambda c: c[0])",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return ((float(scores[order[0]]), *scoped[order[0]]))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.bef3bfe7.json b/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.f2fbea89.json
similarity index 57%
rename from tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.bef3bfe7.json
rename to tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.f2fbea89.json
index 7b6b14d63e..24387559c7 100644
--- a/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.bef3bfe7.json
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_best_runs.RETURN_DEL.f2fbea89.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_best_runs RETURN_DEL bef3bfe7",
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_best_runs RETURN_DEL f2fbea89",
   "killed_by": "tests/features.py",
-  "old": "    return min((float(scores[order[0]]), *scoped[order[0]]), resolved, key=lambda c: c[0])",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=13."
+  "old": "    return min([(float(scores[order[0]]), *scoped[order[0]]), *([resolved] if resolved else [])], key=lambda c: c[0])",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=20."
 }
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_better_objective.CMP_BOUND.26cd5e23.json b/tests/mutation_ledger/killed_by/optimizer.py/_better_objective.CMP_BOUND.26cd5e23.json
new file mode 100644
index 0000000000..fcc2c8a677
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_better_objective.CMP_BOUND.26cd5e23.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_better_objective CMP_BOUND 26cd5e23",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if np.isfinite(ro) and (not np.isfinite(lo) or ro < lo - 1e-9):",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if np.isfinite(ro) and (not np.isfinite(lo) or ro <= lo - 1e-9):`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 26cd5e23 a plan 1e-9 lower does not win'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CLAMP_DROP.78426205.json b/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CLAMP_DROP.78426205.json
new file mode 100644
index 0000000000..699431af5b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CLAMP_DROP.78426205.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_fd_steps CLAMP_DROP 78426205",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        np.finfo(np.float64).eps ** 0.5 * sign_x0 * np.maximum(1.0, np.abs(x0)),",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`np.finfo(np.float64).eps ** 0.5 * sign_x0 * (1.0),`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 78426205 fallback finite-difference step moves a large x0'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.5b2af4e0.json b/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.5b2af4e0.json
new file mode 100644
index 0000000000..5fc69d24be
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_fd_steps.CMP_BOUND.5b2af4e0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_fd_steps CMP_BOUND 5b2af4e0",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    violated = (x < lb) | (x > ub)",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`violated = (x < lb) | (x >= ub)` and `violated = (x <= lb) | (x > ub)`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 5b2af4e0 a step landing on a bound is kept' and 'R11-D3-PINS-solver f077d8a9 step onto the upper bound kept'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 2 were alive. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_holiday_flags_for.GUARD_OFF.dacd4cc6.json b/tests/mutation_ledger/killed_by/optimizer.py/_holiday_flags_for.GUARD_OFF.dacd4cc6.json
new file mode 100644
index 0000000000..d6a0423c1d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_holiday_flags_for.GUARD_OFF.dacd4cc6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_holiday_flags_for GUARD_OFF dacd4cc6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if not holiday_dates:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): GUARD_OFF (`if False:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer dacd4cc6 no holiday calendar gives no flags'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_mark_manual_reasons.CLAMP_DROP.c87a208a.json b/tests/mutation_ledger/killed_by/optimizer.py/_mark_manual_reasons.CLAMP_DROP.c87a208a.json
new file mode 100644
index 0000000000..bd83be6bf1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_mark_manual_reasons.CLAMP_DROP.c87a208a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_mark_manual_reasons CLAMP_DROP c87a208a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    for i in range(min(len(out), len(pins))):",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`for i in range((len(out))):`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer c87a208a short pins leave the reasons' tail'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_mark_manual_reasons.CMP_BOUND.69bbbda7.json b/tests/mutation_ledger/killed_by/optimizer.py/_mark_manual_reasons.CMP_BOUND.69bbbda7.json
new file mode 100644
index 0000000000..4102550693
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_mark_manual_reasons.CMP_BOUND.69bbbda7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_mark_manual_reasons CMP_BOUND 69bbbda7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if _pin_is_free(pin) or pin < 0.5:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if _pin_is_free(pin) or pin <= 0.5:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 69bbbda7 reason pin 0.5 reads manual'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.CMP_BOUND.5e488e2b.json b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.CMP_BOUND.5e488e2b.json
new file mode 100644
index 0000000000..dc0974f0ed
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.CMP_BOUND.5e488e2b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_resolved_runs CMP_BOUND 5e488e2b",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if not any(b[0] < b[1] for b in box):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not any(b[0] <= b[1] for b in box):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.5e488e2b.json b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.5e488e2b.json
new file mode 100644
index 0000000000..31fa6cce85
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.5e488e2b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_resolved_runs GUARD_OFF 5e488e2b",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if not any(b[0] < b[1] for b in box):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.abdf31c6.json b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.abdf31c6.json
new file mode 100644
index 0000000000..f573f56e99
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_resolved_runs.GUARD_OFF.abdf31c6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_resolved_runs GUARD_OFF abdf31c6",
+  "killed_by": "tests/features.py",
+  "old": "    if not found:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_solver_status.GUARD_OFF.54840de4.json b/tests/mutation_ledger/killed_by/optimizer.py/_solver_status.GUARD_OFF.54840de4.json
new file mode 100644
index 0000000000..da98ac0e94
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_solver_status.GUARD_OFF.54840de4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_solver_status GUARD_OFF 54840de4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if result.success:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): GUARD_OFF (`if False:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 54840de4 SciPy success is optimal'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_terminal_row_cost.row_cost.CLAMP_DROP.1a5e5be6.json b/tests/mutation_ledger/killed_by/optimizer.py/_terminal_row_cost.row_cost.CLAMP_DROP.1a5e5be6.json
new file mode 100644
index 0000000000..a1473cac8d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_terminal_row_cost.row_cost.CLAMP_DROP.1a5e5be6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_terminal_row_cost.row_cost CLAMP_DROP 1a5e5be6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    deficit / max(cop_end, 1e-6)",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`deficit / (cop_end)`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 1a5e5be6 zero house COP priced finitely'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_terminal_row_cost.row_cost.CLAMP_DROP.9bb715a6.json b/tests/mutation_ledger/killed_by/optimizer.py/_terminal_row_cost.row_cost.CLAMP_DROP.9bb715a6.json
new file mode 100644
index 0000000000..bb6690e8dd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_terminal_row_cost.row_cost.CLAMP_DROP.9bb715a6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_terminal_row_cost.row_cost CLAMP_DROP 9bb715a6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        return refill_price * deficit / max(cop_end, 1e-6)",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`return refill_price * deficit / (cop_end)`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 9bb715a6 zero single-sum COP priced finitely'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_terminal_row_cost.row_cost.CLAMP_DROP.a8295e2d.json b/tests/mutation_ledger/killed_by/optimizer.py/_terminal_row_cost.row_cost.CLAMP_DROP.a8295e2d.json
new file mode 100644
index 0000000000..7605ef10af
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_terminal_row_cost.row_cost.CLAMP_DROP.a8295e2d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_terminal_row_cost.row_cost CLAMP_DROP a8295e2d",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    + buffer_deficit / max(cop_buffer, 1e-6)",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CLAMP_DROP (`+ buffer_deficit / (cop_buffer)`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer a8295e2d zero buffer COP priced finitely'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.CMP_BOUND.43242c56.json b/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.CMP_BOUND.43242c56.json
new file mode 100644
index 0000000000..5c2617422f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/classify_dhw_steps.CMP_BOUND.43242c56.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:classify_dhw_steps CMP_BOUND 43242c56",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if power[i] <= threshold:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if power[i] < threshold:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 43242c56 hot-water step at the threshold is idle'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/classify_space_steps.CMP_BOUND.43242c56.json b/tests/mutation_ledger/killed_by/optimizer.py/classify_space_steps.CMP_BOUND.43242c56.json
new file mode 100644
index 0000000000..b4e2a75ede
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/classify_space_steps.CMP_BOUND.43242c56.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:classify_space_steps CMP_BOUND 43242c56",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if power[i] <= threshold:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if power[i] < threshold:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer 43242c56 space step at the threshold is idle'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/classify_space_steps.CMP_BOUND.ac6d90d7.json b/tests/mutation_ledger/killed_by/optimizer.py/classify_space_steps.CMP_BOUND.ac6d90d7.json
new file mode 100644
index 0000000000..44a87892da
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/classify_space_steps.CMP_BOUND.ac6d90d7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:classify_space_steps CMP_BOUND ac6d90d7",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        room = room_temps[i + 1] if i + 1 < len(room_temps) else room_temps[-1]",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`room = room_temps[i + 1] if i + 1 <= len(room_temps) else room_temps[-1]`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer ac6d90d7 short room series read at its end'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/stored_heat_survival.CMP_BOUND.ddd90b1f.json b/tests/mutation_ledger/killed_by/optimizer.py/stored_heat_survival.CMP_BOUND.ddd90b1f.json
new file mode 100644
index 0000000000..745c5fada1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/stored_heat_survival.CMP_BOUND.ddd90b1f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:stored_heat_survival CMP_BOUND ddd90b1f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if span <= 0.0:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): CMP_BOUND (`if span < 0.0:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer ddd90b1f tank at ambient without demand survives'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/stored_heat_survival.GUARD_OFF.ddd90b1f.json b/tests/mutation_ledger/killed_by/optimizer.py/stored_heat_survival.GUARD_OFF.ddd90b1f.json
new file mode 100644
index 0000000000..1f9a841171
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/optimizer.py/stored_heat_survival.GUARD_OFF.ddd90b1f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:stored_heat_survival GUARD_OFF ddd90b1f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    if span <= 0.0:",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py (NULL survived): GUARD_OFF (`if False:`) took tests/guard_pins.py red at 56c9b14ae9 on 'R11-MUTPIN-optimizer ddd90b1f tank below ambient never over 1'; against the merge base 578ebe43c3's tests/guard_pins.py 1 of 1 was alive."
+}
diff --git a/tests/mutation_ledger/killed_by/presets.py/BuildingPreset.validate.CLAMP_DROP.52e17ccb.json b/tests/mutation_ledger/killed_by/presets.py/BuildingPreset.validate.CLAMP_DROP.52e17ccb.json
new file mode 100644
index 0000000000..7ac8dc1ab1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/presets.py/BuildingPreset.validate.CLAMP_DROP.52e17ccb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/presets.py:BuildingPreset.validate CLAMP_DROP 52e17ccb",
+  "killed_by": "tests/features.py",
+  "old": "        self.upper_area_ratio = max(0.0, min(1.0, float(self.upper_area_ratio)))",
+  "reason": "Recorded by `mutation_table.py --drain`: CLAMP_DROP (`self.upper_area_ratio = (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=13. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/ArbiterInputs.room_c.RETURN_DEL.0012e396.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/ArbiterInputs.room_c.RETURN_DEL.0012e396.json
new file mode 100644
index 0000000000..a42e59cd52
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/ArbiterInputs.room_c.RETURN_DEL.0012e396.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:ArbiterInputs.room_c RETURN_DEL 0012e396",
+  "killed_by": "tests/features_actuation.py",
+  "old": "        return getattr(self.state, \"room_temperature\", None) if self.house_measured else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_below_plan.CMP_BOUND.6d079d7c.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_below_plan.CMP_BOUND.6d079d7c.json
new file mode 100644
index 0000000000..4333d29ed5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_below_plan.CMP_BOUND.6d079d7c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_below_plan CMP_BOUND 6d079d7c",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    return room is None or planned is None or float(room) < float(planned) + room_k",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return room is None or planned is None or float(room) <= float(planned) + room_k`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_below_plan.RETURN_DEL.6d079d7c.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_below_plan.RETURN_DEL.6d079d7c.json
new file mode 100644
index 0000000000..9ced7731d0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_below_plan.RETURN_DEL.6d079d7c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_below_plan RETURN_DEL 6d079d7c",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    return room is None or planned is None or float(room) < float(planned) + room_k",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.CMP_BOUND.32ebc689.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.CMP_BOUND.32ebc689.json
deleted file mode 100644
index 8a43c15c08..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.CMP_BOUND.32ebc689.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_leased CMP_BOUND 32ebc689",
-  "killed_by": "tests/features_actuation.py",
-  "old": "    warm = room is not None and planned is not None and float(room) >= float(planned)",
-  "reason": "Pinned by R11-MUTPIN-pump-arbiter: CMP_BOUND (`warm = room is not None and planned is not None and float(room) > float(planned)`) fails tests/features_actuation.py's check \"a room exactly at the plan's temperature keeps the DHW-only lease past it; one 0.1 K below is handed Heating + DHW\" (mutant_run.py --spec: KILLED at the head, SURVIVED at the merge base, NULL survived both)."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.RETURN_DEL.8ff2fa8e.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.RETURN_DEL.8ff2fa8e.json
new file mode 100644
index 0000000000..922c876b03
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.RETURN_DEL.8ff2fa8e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_leased RETURN_DEL 8ff2fa8e",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    return None if _below_plan(inp, inp.plan, now) else duty",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.RETURN_DEL.984eaf99.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.RETURN_DEL.984eaf99.json
deleted file mode 100644
index 952e87e692..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.RETURN_DEL.984eaf99.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_leased RETURN_DEL 984eaf99",
-  "killed_by": "tests/features.py",
-  "old": "    return duty if warm else None",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 67a0cb9816565113447bb54415989090706435b4: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.fadaa6f5.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.fadaa6f5.json
deleted file mode 100644
index b15bbb3d26..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.fadaa6f5.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease CMP_BOUND fadaa6f5",
-  "killed_by": "tests/block_duty.py",
-  "old": "    return float(room) < float(planned) + room_k",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return float(room) <= float(planned) + room_k`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.GUARD_OFF.49b19d1c.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.GUARD_OFF.49b19d1c.json
deleted file mode 100644
index 82f3940d41..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.GUARD_OFF.49b19d1c.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease GUARD_OFF 49b19d1c",
-  "killed_by": "tests/block_duty.py",
-  "old": "    if room is None or planned is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.ab195197.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.ab195197.json
new file mode 100644
index 0000000000..54c70ca26e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.ab195197.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease RETURN_DEL ab195197",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    return _below_plan(inp, None if inp.plan_stale else inp.plan, now, room_k)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.fadaa6f5.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.fadaa6f5.json
deleted file mode 100644
index c079a7d993..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.fadaa6f5.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease RETURN_DEL fadaa6f5",
-  "killed_by": "tests/block_duty.py",
-  "old": "    return float(room) < float(planned) + room_k",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_mode.py/declares_current_option.GUARD_OFF.53c33ac4.json b/tests/mutation_ledger/killed_by/pump_mode.py/declares_current_option.GUARD_OFF.53c33ac4.json
new file mode 100644
index 0000000000..7db1500f66
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_mode.py/declares_current_option.GUARD_OFF.53c33ac4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_mode.py:declares_current_option GUARD_OFF 53c33ac4",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    if not isinstance(attributes, dict):",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_mode.py/is_known.RETURN_DEL.7bd48fa5.json b/tests/mutation_ledger/killed_by/pump_mode.py/is_known.RETURN_DEL.7bd48fa5.json
new file mode 100644
index 0000000000..f0b675704c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_mode.py/is_known.RETURN_DEL.7bd48fa5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_mode.py:is_known RETURN_DEL 7bd48fa5",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    return resolve(raw, strict=strict) is not None",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/rooms.py/house_c.RETURN_DEL.eb645a30.json b/tests/mutation_ledger/killed_by/rooms.py/house_c.RETURN_DEL.eb645a30.json
new file mode 100644
index 0000000000..a353496457
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/rooms.py/house_c.RETURN_DEL.eb645a30.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:house_c RETURN_DEL eb645a30",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return fallback_c if measured is None else measured",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/rooms.py/measured_c.RETURN_DEL.d53db1e2.json b/tests/mutation_ledger/killed_by/rooms.py/measured_c.RETURN_DEL.d53db1e2.json
new file mode 100644
index 0000000000..672e1c8b93
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/rooms.py/measured_c.RETURN_DEL.d53db1e2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:measured_c RETURN_DEL d53db1e2",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    return None if summary is None else summary.mean_c",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/rooms.py/whole_c.GUARD_OFF.1366f7a1.json b/tests/mutation_ledger/killed_by/rooms.py/whole_c.GUARD_OFF.1366f7a1.json
new file mode 100644
index 0000000000..0ced834a40
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/rooms.py/whole_c.GUARD_OFF.1366f7a1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:whole_c GUARD_OFF 1366f7a1",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if two_zone or not temps or None in temps:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/rooms.py/whole_c.RETURN_DEL.4dd3dc3c.json b/tests/mutation_ledger/killed_by/rooms.py/whole_c.RETURN_DEL.4dd3dc3c.json
new file mode 100644
index 0000000000..636d160ace
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/rooms.py/whole_c.RETURN_DEL.4dd3dc3c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:whole_c RETURN_DEL 4dd3dc3c",
+  "killed_by": "tests/features_model.py",
+  "old": "    return sum(t for t in temps if t is not None) / len(temps)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/rooms.py/whole_since.BOOLOP.525c1328.json b/tests/mutation_ledger/killed_by/rooms.py/whole_since.BOOLOP.525c1328.json
new file mode 100644
index 0000000000..1e91490458
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/rooms.py/whole_since.BOOLOP.525c1328.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:whole_since BOOLOP 525c1328",
+  "killed_by": "tests/features_model.py",
+  "old": "    return whole_c(readings, two_zone) is not None and _WHOLE.get(owner, (True, True))[0]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return whole_c(readings, two_zone) is not None or _WHOLE.get(owner, (True, True))[0]`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.48542026.json b/tests/mutation_ledger/killed_by/rooms.py/whole_since.GUARD_OFF.729eab53.json
similarity index 56%
rename from tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.48542026.json
rename to tests/mutation_ledger/killed_by/rooms.py/whole_since.GUARD_OFF.729eab53.json
index 61fb50145d..05208873fe 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.48542026.json
+++ b/tests/mutation_ledger/killed_by/rooms.py/whole_since.GUARD_OFF.729eab53.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:learner_room_unread GUARD_OFF 48542026",
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:whole_since GUARD_OFF 729eab53",
   "killed_by": "tests/features.py",
-  "old": "    if config is None:",
+  "old": "    if two_zone or not readings:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
 }
diff --git a/tests/mutation_ledger/killed_by/rooms.py/whole_since.RETURN_DEL.525c1328.json b/tests/mutation_ledger/killed_by/rooms.py/whole_since.RETURN_DEL.525c1328.json
new file mode 100644
index 0000000000..c44b97f091
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/rooms.py/whole_since.RETURN_DEL.525c1328.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/rooms.py:whole_since RETURN_DEL 525c1328",
+  "killed_by": "tests/features_model.py",
+  "old": "    return whole_c(readings, two_zone) is not None and _WHOLE.get(owner, (True, True))[0]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=4."
+}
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
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.1fc518c3.json b/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.1fc518c3.json
new file mode 100644
index 0000000000..e645830a05
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.1fc518c3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:learner_room_unread GUARD_OFF 1fc518c3",
+  "killed_by": "tests/features_model.py",
+  "old": "    if rooms_whole is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.32a3fe8f.json b/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.32a3fe8f.json
new file mode 100644
index 0000000000..dd8958d681
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.GUARD_OFF.32a3fe8f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:learner_room_unread GUARD_OFF 32a3fe8f",
+  "killed_by": "tests/features_model.py",
+  "old": "    if config is None or (config or {}).get(const.CONF_INDOOR_TEMP_ENTITY):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.RETURN_DEL.bc58b88f.json b/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.RETURN_DEL.bc58b88f.json
new file mode 100644
index 0000000000..0bc9386f14
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/learner_room_unread.RETURN_DEL.bc58b88f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:learner_room_unread RETURN_DEL bc58b88f",
+  "killed_by": "tests/features_model.py",
+  "old": "    return None if rooms_whole else ROOMS_PARTIAL_FREEZE",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=4."
+}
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
diff --git a/tests/mutation_ledger/killed_by/topology.py/_sensor_gap_lines.GUARD_OFF.e757547d.json b/tests/mutation_ledger/killed_by/topology.py/_sensor_gap_lines.GUARD_OFF.e757547d.json
new file mode 100644
index 0000000000..159fdaf863
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_sensor_gap_lines.GUARD_OFF.e757547d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_sensor_gap_lines GUARD_OFF e757547d",
+  "killed_by": "tests/features.py",
+  "old": "    if not ranked:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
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
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/_attach_night_advice.GUARD_OFF.69b1ff62.json b/tests/mutation_ledger/killed_by/wood_fuel.py/_attach_night_advice.GUARD_OFF.69b1ff62.json
new file mode 100644
index 0000000000..48e36a6528
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/_attach_night_advice.GUARD_OFF.69b1ff62.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:_attach_night_advice GUARD_OFF 69b1ff62",
+  "killed_by": "tests/doc_claims.py",
+  "old": "    if not wood_furnace_on(config) or sek is None or not prices or not timestamps:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/doc_claims.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/wood_fuel.py/detected_wood_slots.GUARD_OFF.061f01dd.json b/tests/mutation_ledger/killed_by/wood_fuel.py/detected_wood_slots.GUARD_OFF.061f01dd.json
new file mode 100644
index 0000000000..aeabcace2c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/wood_fuel.py/detected_wood_slots.GUARD_OFF.061f01dd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/wood_fuel.py:detected_wood_slots GUARD_OFF 061f01dd",
+  "killed_by": "tests/features.py",
+  "old": "    if run_start is not None:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/survivor_triage/manual_plan.py/build_override.CMP_BOUND.bc7e64fc.json b/tests/mutation_ledger/survivor_triage/manual_plan.py/build_override.CMP_BOUND.bc7e64fc.json
deleted file mode 100644
index 73c90bc6e1..0000000000
--- a/tests/mutation_ledger/survivor_triage/manual_plan.py/build_override.CMP_BOUND.bc7e64fc.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/manual_plan.py:build_override CMP_BOUND bc7e64fc",
-  "old": "    if _instant(expires_ref) <= _instant(now):",
-  "reason": "R10 mutation-anchor: the `killed_by: tests/entities.py` pin was vacuous. Re-driven at 0be5e2de5 by dev/audit/harnesses/r10_anchor_vacuous.py with the 2 ledger row(s) the mutant itself makes stale hidden from its tree, 0 of 1 site(s) were killed by tests/entities.py: the recorded kill was a check refusing a ledger row the mutant made stale (the --anchor self-test, or the survivor_triage staleness check), not one that saw the mutation. Was: Recorded by `mutation_table.py --drain` against e30b24bbc45afd1174f64f7051d05021e31b6a89: CMP_BOUND (`if _instant(expires_ref) < _instant(now):`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1. Not re-driven here against the other drivers in its closure, so a gap until one is shown to kill it.",
-  "verdict": "gap"
-}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._analyze_forecast_trajectory.CLAMP_DROP.85664bbe.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._analyze_forecast_trajectory.CLAMP_DROP.85664bbe.json
new file mode 100644
index 0000000000..afe2e98c4e
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._analyze_forecast_trajectory.CLAMP_DROP.85664bbe.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._analyze_forecast_trajectory CLAMP_DROP 85664bbe",
+  "old": "        n_6h = min(int(6 / dt_hours), n)",
+  "reason": "`n_6h = int(6 / dt_hours)` without `min(..., n)` is read only as the slice start `solar_gains_kw[n_6h:n_12h]`, and numpy clamps a slice bound to the array length, so a start past n is n and the slice is the same (empty) one. n_6h is read nowhere else (grep). Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._analyze_forecast_trajectory.CLAMP_DROP.d283bb4f.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._analyze_forecast_trajectory.CLAMP_DROP.d283bb4f.json
new file mode 100644
index 0000000000..0e50ee2896
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._analyze_forecast_trajectory.CLAMP_DROP.d283bb4f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._analyze_forecast_trajectory CLAMP_DROP d283bb4f",
+  "old": "        n_12h = min(int(12 / dt_hours), n)",
+  "reason": "`n_12h = int(12 / dt_hours)` without `min(..., n)` is read only as the slice end `solar_gains_kw[n_6h:n_12h]`, and numpy clamps a slice end to the array length, so the slice holds the same elements. n_12h is read nowhere else (grep). Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.384d6fb8.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.384d6fb8.json
new file mode 100644
index 0000000000..a258363110
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.384d6fb8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling CMP_BOUND 384d6fb8",
+  "old": "        if hi <= lo:",
+  "reason": "`hi < lo` differs from `hi <= lo` only at hi == lo. There the mutant evaluates `net(hi)`: if positive it returns hi; otherwise `net(lo) <= 0` (lo is hi) returns lo == hi; the bisection is never reached. Every path returns the same float. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.cf0ef9fc.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.cf0ef9fc.json
new file mode 100644
index 0000000000..51e6220d8e
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.CMP_BOUND.cf0ef9fc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling CMP_BOUND cf0ef9fc",
+  "old": "        if net(lo) <= 0.0:",
+  "reason": "`net(lo) < 0.0` differs from `<= 0.0` only at net(lo) == 0, where the mutant bisects. net is monotone non-increasing in tank temperature (the flow-derated COP falls as the tank warms and the standby term `ua * max(0, temp - room)` rises; the docstring states the monotonicity the bisection already relies on), so every midpoint above lo has net(mid) <= 0, `hi = mid` each time, lo never moves, and the function returns lo, as the original does. Only 32 extra `net()` calls separate them. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.GUARD_OFF.cf0ef9fc.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.GUARD_OFF.cf0ef9fc.json
new file mode 100644
index 0000000000..a9b5d16ef4
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._buffer_charge_ceiling.GUARD_OFF.cf0ef9fc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._buffer_charge_ceiling GUARD_OFF cf0ef9fc",
+  "old": "        if net(lo) <= 0.0:",
+  "reason": "With the `net(lo) <= 0.0: return lo` guard off, the bisection runs from (lo, hi) with net(lo) <= 0 and net(hi) <= 0 (the earlier `net(hi) > 0` return did not fire). net is monotone non-increasing, so net(mid) <= 0 at every midpoint, `hi = mid` each time, and lo is returned unchanged: the original's value. Only 32 extra `net()` calls separate them. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CMP_BOUND.934404a3.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CMP_BOUND.934404a3.json
new file mode 100644
index 0000000000..77ff5adf79
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._build_space_power_caps.CMP_BOUND.934404a3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._build_space_power_caps CMP_BOUND 934404a3",
+  "old": "            if extra.size < n_steps:",
+  "reason": "`extra.size <= n_steps` differs only at size == n_steps, where the mutant concatenates a zero-length `np.full`: the same float64 values. `extra` is already a fresh array (`np.clip(np.asarray(...), 0.0, None)` allocates), so not even the copy-versus-view difference exists; the result is value-identical. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.720b1445.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.720b1445.json
new file mode 100644
index 0000000000..c6a03d5de3
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._derive_hold_schedule.GUARD_OFF.720b1445.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._derive_hold_schedule GUARD_OFF 720b1445",
+  "old": "        if not bool(expensive.any()) or not bool(charging.any()):",
+  "reason": "The guard returns None when no step is expensive or none is charging. With it off: no charging step leaves `after_charge` all False, so `hold` is empty and the `if not hold.any(): return None` below returns None. No expensive step cannot occur on finite prices, since max(prices) >= p85; on NaN prices `expensive` is all False, `before_peak` is all False, and hold is empty again. Every path returns the same None. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CMP_BOUND.391508c8.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CMP_BOUND.391508c8.json
new file mode 100644
index 0000000000..7d719c4e72
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._power_to_displace_schedule.CMP_BOUND.391508c8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CMP_BOUND 391508c8",
+  "old": "            if out_t < 0:",
+  "reason": "`out_t <= 0` differs from `< 0` only at out_t == 0, where the mutant adds `min(2.0, abs(0) * 0.08) = 0.0` (or -0.0 from a -0.0 reading; x + 0.0 == x for every float displace, and the result is clipped and rounded). The displace value is identical. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._solve_space.CLAMP_DROP.e843c472.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._solve_space.CLAMP_DROP.e843c472.json
new file mode 100644
index 0000000000..7446a8490d
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._solve_space.CLAMP_DROP.e843c472.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._solve_space CLAMP_DROP e843c472",
+  "old": "        guess = np.minimum(np.clip(guess, 0.0, p_max), headroom)",
+  "reason": "Two mutants under one anchor (probe, design step P): dropping `np.clip(guess, 0, p_max)` or dropping `np.minimum(..., headroom)`. The line's result feeds only `_seed_pinned_guess(guess, bounds)` on the next line, which clamps every step into `bounds[i]`; `guess` is not read again. `bounds` come from `_space_scope`: `(0.0, headroom_i)` with pins applied (forced-off `(0, 0)`, forced-on `(min(min_on, headroom_i), headroom_i)`), one per step, the same length as the guess. headroom_i is `max(0, p_max - dhw)` or `max(0, avail * p_max - dhw)` with avail in [0, 1] (`duty_legs.availability` clips it) and dhw >= 0, then only lowered by `power_caps` / the non-negative `power_caps_extra` term, so every bound lies inside [0, min(p_max, headroom_i)] (or is (0, h) with h < 0, where both forms seed h). Clamping into a sub-interval of the interval a pre-clamp used gives the same value with or without the pre-clamp, NaN included (it propagates through both). The seeded start is identical, so the solve is. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.77fcf2f4.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.77fcf2f4.json
new file mode 100644
index 0000000000..088506f3d1
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.77fcf2f4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._stash_price_horizon CMP_BOUND 77fcf2f4",
+  "old": "        if price_known.size < n_steps:",
+  "reason": "The sibling of the recorded bafde796. `price_known.size <= n_steps` differs only at size == n_steps, where the mutant concatenates `np.zeros(0, dtype=bool)`: the same booleans in the same dtype (`np.asarray(..., dtype=bool)` two lines up). The difference is that `self._price_known` becomes a copy instead of a slice of the caller's array, separable only by the caller writing its own array during the solve; no caller does. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.99240c85.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.99240c85.json
new file mode 100644
index 0000000000..8cb7b94b6d
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._stash_price_horizon.CMP_BOUND.99240c85.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._stash_price_horizon CMP_BOUND 99240c85",
+  "old": "        if price_sigma is not None and self.config.price_risk_lambda > 0.0:",
+  "reason": "`price_risk_lambda >= 0.0` differs from `> 0.0` only at lambda == 0, where the mutant computes `risk = 0.0 * _padded_nonneg(sigma)`: all zeros (the padding is non-negative and finite), so `np.any(risk > 0.0)` is False and `prices` is returned untouched, as the original returns it. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._terminal_cost_batch.cost_batch.CMP_BOUND.a1e0230e.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._terminal_cost_batch.cost_batch.CMP_BOUND.a1e0230e.json
new file mode 100644
index 0000000000..d2472633ac
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer._terminal_cost_batch.cost_batch.CMP_BOUND.a1e0230e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._terminal_cost_batch.cost_batch CMP_BOUND a1e0230e",
+  "old": "                    (d := cap - traj[name][:, -1]) > 0.0, d, 0.0",
+  "reason": "`np.where(d >= 0.0, d, 0.0)` differs from `d > 0.0` only at d == 0.0, where both arms yield 0.0 (d is `cap - end`, +0.0 at equality), and at NaN, where both comparisons are False and 0.0 wins on both. The stacked terms are bit-identical. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.42c879d9.json b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.42c879d9.json
new file mode 100644
index 0000000000..3a0e16f351
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/HeatPumpOptimizer.get_current_action.CMP_BOUND.42c879d9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer.get_current_action CMP_BOUND 42c879d9",
+  "old": "        if now_s < starts[0]:",
+  "reason": "`now_s <= starts[0]` differs from `<` only at now == the first step's start. The mutant takes the pre-horizon branch: `starts[0] - now_s` is 0, not above one step, so i = 0. The original takes the loop, whose first test `starts[0] <= now_s < starts[1]` (or the last step, with one step) also selects i = 0. The same step's action is returned. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/OptimizationConfig.baseline_load_array.CMP_BOUND.19e7fefe.json b/tests/mutation_ledger/survivor_triage/optimizer.py/OptimizationConfig.baseline_load_array.CMP_BOUND.19e7fefe.json
new file mode 100644
index 0000000000..0efd489fa8
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/OptimizationConfig.baseline_load_array.CMP_BOUND.19e7fefe.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:OptimizationConfig.baseline_load_array CMP_BOUND 19e7fefe",
+  "old": "        if values.size >= n_steps:",
+  "reason": "`values.size > n_steps` differs from `>=` only at values.size == n_steps, where the mutant concatenates `np.full(0, ...)` onto `values`: the same float64 values in the same order. The one difference is that the result is a new array rather than a view of the configured list's array, separable only by a caller writing into the returned array and reading the config back; no caller writes into it (the same argument as the recorded _stash_price_horizon bafde796). Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_fd_steps.CMP_BOUND.5e969940.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_fd_steps.CMP_BOUND.5e969940.json
new file mode 100644
index 0000000000..b23fa193e7
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_fd_steps.CMP_BOUND.5e969940.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_fd_steps CMP_BOUND 5e969940",
+  "old": "    fitting = np.abs(h) <= np.maximum(lower_dist, upper_dist)",
+  "reason": "`fitting = |h| < max(lower_dist, upper_dist)` differs from `<=` only at |h| == max(...). Violated upward (x0 + h > ub, so h > upper_dist and max == lower_dist == h): the original flips to -h; the mutant takes the backward branch (upper_dist < lower_dist), h = -lower_dist = -h. Violated downward (h < 0, |h| > lower_dist, so max == upper_dist == |h|): the original flips to |h|; the mutant takes the forward branch, h = upper_dist = |h|. Not violated with h > 0: h <= upper_dist, so h == upper_dist >= lower_dist and the forward branch writes h = upper_dist, the same value. The one separating case is h < 0, not violated, with lower_dist == upper_dist == |h| (the forward branch writes +|h|): h < 0 exists only on the zero-step fallback with x0 < 0 and |x0| over ~9e11 (where x0 + 1e-4 == x0), and every bound the solver hands `_fd_steps` is a power box with lb >= 0, which L-BFGS-B keeps x0 inside. No reachable input separates them. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_fd_steps.CMP_BOUND.7702a21b.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_fd_steps.CMP_BOUND.7702a21b.json
new file mode 100644
index 0000000000..5838f32ad8
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_fd_steps.CMP_BOUND.7702a21b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_fd_steps CMP_BOUND 7702a21b",
+  "old": "    sign_x0 = (x0 >= 0).astype(float) * 2 - 1",
+  "reason": "`sign_x0 = (x0 > 0)` differs from `(x0 >= 0)` only at x0 == 0, and sign_x0 is read only where `(x0 + h) - x0 == 0`. At x0 == 0 that is `h == 0`, and h is `eps` there: `_fd_steps`'s one caller (`_batch_fd_gradient`) passes `_LBFGSB_FD_EPS` = 1e-4 (or 2e-4 under that constant's own CONST mutant), never 0. So at x0 == 0 the probe is 1e-4, the fallback branch of `np.where` is discarded, and the returned steps are bit-identical. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_price_ranked_start.CMP_BOUND.26c7dead.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_price_ranked_start.CMP_BOUND.26c7dead.json
new file mode 100644
index 0000000000..4bdcbd81c4
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_price_ranked_start.CMP_BOUND.26c7dead.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_price_ranked_start CMP_BOUND 26c7dead",
+  "old": "        if remaining <= 0:",
+  "reason": "`remaining < 0` differs from `<= 0` only at remaining == 0: the mutant then runs the rest of the argsort loop with `take = min(p_max, 0 / dt) = 0.0`, writing 0.0 over steps that `np.zeros_like` already set to 0.0 (each index is visited once), and `remaining -= 0`. The returned schedule is identical; only the loop's iteration count differs. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/_price_ranked_start.CMP_BOUND.fc7a9935.json b/tests/mutation_ledger/survivor_triage/optimizer.py/_price_ranked_start.CMP_BOUND.fc7a9935.json
new file mode 100644
index 0000000000..a85e78888a
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/_price_ranked_start.CMP_BOUND.fc7a9935.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_price_ranked_start CMP_BOUND fc7a9935",
+  "old": "    if energy_kwh <= 0 or p_max <= 0 or dt <= 0:",
+  "reason": "Three mutants under one anchor. `dt < 0` is killed by tests/guard_pins.py's existing check 01e740ed (`_price_ranked_start(..., dt=0.0)` is the all-off schedule; the mutant divides by zero). The other two are equivalent: `energy_kwh < 0` lets energy 0 through, where the loop's first test `remaining <= 0` breaks at once and returns the same zeros; `p_max < 0` lets p_max 0 through, where every step writes `take = min(0, ...) = 0` (or -0.0, equal as a float) and `remaining` never moves, so the schedule is the same zeros. A disposition covers the whole anchor, so the anchor is triaged and the killed twin is recorded here. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/classify_space_steps.GUARD_OFF.6db9f7d9.json b/tests/mutation_ledger/survivor_triage/optimizer.py/classify_space_steps.GUARD_OFF.6db9f7d9.json
new file mode 100644
index 0000000000..c2cb6a4c8d
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/classify_space_steps.GUARD_OFF.6db9f7d9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:classify_space_steps GUARD_OFF 6db9f7d9",
+  "old": "    if n_steps == 0:",
+  "reason": "Probe result (design step P): with the `n_steps == 0` return disabled, the classifier computes the cut and `idle_codes(0, ...)` and loops `range(0)`, returning the same empty list. Measured: the check `classify_space_steps(empty arrays, n_steps=0) == []` (tests/guard_pins.py, 6db9f7d9) passes on the mutant, so no input separates them; the guard only skips work. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/optimizer.py/stored_heat_survival.CLAMP_DROP.b145889a.json b/tests/mutation_ledger/survivor_triage/optimizer.py/stored_heat_survival.CLAMP_DROP.b145889a.json
new file mode 100644
index 0000000000..8f107b2982
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/optimizer.py/stored_heat_survival.CLAMP_DROP.b145889a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:stored_heat_survival CLAMP_DROP b145889a",
+  "old": "    return float(math.exp(-min(0.5 * ua * span / demand, 700.0)))",
+  "reason": "The clamp `min(0.5 * ua * span / demand, 700.0)` bites only when the exponent's argument exceeds 700, where the original returns exp(-700) = 9.86e-305 and the mutant exp(-x) <= that (0.0 past ~745). `math.exp` of a large negative argument underflows to 0.0 without raising, so neither form raises. The value multiplies a store's mass in the terminal-credit terms (`_terminal_row_cost`), where 9.86e-305 x mass is below every other term's float resolution; no consumer separates a survival of 9.86e-305 from a smaller one. Alive in `tools/audit/seat/mutant_run.py --spec` against tests/guard_pins.py at 56c9b14ae9 and at the merge base 578ebe43c3, the NULL mutant surviving both (R11-MUTPIN-optimizer).",
+  "verdict": "equivalent"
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
index 87b1a108fe..3596be297c 100644
--- a/tests/mutation_survivors.json
+++ b/tests/mutation_survivors.json
@@ -1,4 +1,9 @@
 {
+  "custom_components/heatpump_optimizer/__init__.py:_take_fresh_handover CMP_BOUND 0f14c523": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    if age_min > interval_minutes:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/accuracy.py:<module> CONST 0f08d8c3": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "LEAD_SIGMA_ALPHA = 0.05",
@@ -9,6 +14,11 @@
     "old": "        if not raw:",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/accuracy.py:AccuracyTracker.cost_accuracy CMP_BOUND a52926e2": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        if abs(total_act) < 1e-6:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/accuracy.py:AccuracyTracker.note_lead_prediction GUARD_OFF b9cf98bb": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if not np.isfinite(predicted_temp):",
@@ -24,6 +34,11 @@
     "old": "    if sample.predicted_power_kw <= 0.05 or sample.actual_power_kw <= 0.05:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/away.py:_apply_return BOOLOP 11cbb614": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    if return_time.tzinfo is None and now.tzinfo is not None:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/away.py:_apply_return CMP_BOUND a4138d66": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "    if hours_left <= recovery_hours + RECOVERY_MARGIN_HOURS:",
@@ -39,6 +54,11 @@
     "old": "    if mig[\"drop_presence\"] and CONF_AWAY_PRESENCE_ENTITY in options:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/away.py:expire_override CMP_BOUND 1144eb54": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    if active and return_time is not None and now >= return_time:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/away.py:interpret_presence GUARD_OFF 0411bb29": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    if value == \"home\":",
@@ -89,6 +109,11 @@
     "old": "        if stored_configured is None or abs(stored_configured - configured_weight) > 1e-6:",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner.record_quiet_period CLAMP_DROP 3f6de51a": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        self.evidence -= 0.35 * min(days, 7.0)",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner.record_quiet_period CMP_BOUND ce78ab5f": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        if comfort_band <= 0 or days <= 0:",
@@ -119,11 +144,26 @@
     "old": "        if wood_furnace_on(merged):",
     "run": "47590023953"
   },
+  "custom_components/heatpump_optimizer/config_flow.py:_prefill_fits CMP_BOUND 4f9bb701": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    return bool(widget.config[\"min\"] <= value <= widget.config[\"max\"])",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/config_flow.py:_same_setting BOOLOP 8bcd0660": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if isinstance(stored, str) and isinstance(posted, (int, float)):",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/config_flow.py:_same_setting RETURN_DEL 4b4b35b0": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    return False",
+    "run": "48199695425"
+  },
+  "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit BOOLOP 26d4c6be": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    if low is None and high is None:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit CMP_BOUND 23bef3e8": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if fitted_high is not None and number_value > fitted_high:",
@@ -154,6 +194,16 @@
     "old": "    if area <= 0.0 or capacity <= 0.0:",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/const.py:topology_layout_valid RETURN_DEL 4b4b35b0": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    return False",
+    "run": "48199695425"
+  },
+  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._async_learn_house_heat_loss GUARD_OFF 16fff8db": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        if not np.isfinite(residual):",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._confidence_margins CLAMP_DROP 38072755": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        dt_h = max(ctx._opt_config.time_step_minutes, 1.0) / 60.0",
@@ -164,6 +214,11 @@
     "old": "        if damp <= 1e-9:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._contract_comparison CMP_BOUND 8635e542": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        if kwh > 0 and len(costs) > 1:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._current_humidity GUARD_OFF cdf855f8": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        if not self._weather_forecast:",
@@ -214,6 +269,21 @@
     "old": "        if not entity_id:",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._maybe_run_fuse_advisor GUARD_OFF a184b139": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        if fuse is None:",
+    "run": "48199695425"
+  },
+  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._on_power_event CMP_BOUND ff55e496": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "            if 0.0 < spacing <= 0.25:",
+    "run": "48199695425"
+  },
+  "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._outage_dhw_hold CMP_BOUND 936e7a6e": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        if self._outage_dhw_until is None or utc_elapsed_seconds(self._outage_dhw_until, now) <= 0:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._predicted_next_room_temp CLAMP_DROP 30397d3b": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        idx = min(steps, len(trajectory) - 1)",
@@ -229,6 +299,11 @@
     "old": "            np.clip(displace_value, self._ecl110_displace_min, self._ecl110_displace_max)",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/coordinator.py:_open_loop_plan_value CMP_BOUND 78b040fc": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    if now_s < starts[0]:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/curve_learning.py:<module> CONST 07c4986a": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "COMFORT_MARGIN_C = 0.3",
@@ -259,6 +334,11 @@
     "old": "            if delta is not None and delta > 0:",
     "run": "47803733511"
   },
+  "custom_components/heatpump_optimizer/defrost.py:DefrostWindow._elapsed BOOLOP ee9860cc": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        if isinstance(raw, (int, float)) and not isinstance(raw, bool):",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/defrost.py:_interp_position CMP_BOUND 21c73b80": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        if value < centers[i + 1]:",
@@ -299,6 +379,11 @@
     "old": "        if abs(float(np.mean(out)) - 1.0) > 1e-12:",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_min_run CLAMP_DROP 44e7fc37": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        run_power = min(min_run_power, p_dhw_max)",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._apply_dhw_min_run CLAMP_DROP 540189d3": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "            unchanged: np.ndarray = np.clip(plan, 0.0, p_dhw_max)",
@@ -309,6 +394,11 @@
     "old": "        weak = np.where((plan > 1e-6) & (plan < min_run_power))[0]",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._build_dhw_requirements CLAMP_DROP 051a1593": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "            horizon = min(n_steps, max(1, int(round(2.0 / max(dt, 1e-6)))))",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._build_dhw_requirements CLAMP_DROP 1bac3001": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        p_dhw_run = max(0.1, min(p_max * 0.8, p_max))",
@@ -354,6 +444,11 @@
     "old": "                if 0.0 < plan[j] < min_run_power:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first GUARD_OFF 4d962260#2": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "            if not candidates:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_min_cost CLAMP_DROP 16576d0c": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "            headroom = np.clip(p_total_max - demand, 0.0, None)",
@@ -414,11 +509,21 @@
     "old": "    if spec is None:",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/dhw_schedule.py:_segments BOOLOP 850fa61a": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        if not re.search(r\"\\d\", chunk) and _parse_day_selector(chunk):",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_spec_text BOOLOP 3f6166c6": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            if isinstance(item, (list, tuple)) and len(item) == 2:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/dhw_schedule.py:_split_wrapping CLAMP_DROP 206b0319": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "            flat.append((start, min(end, 24.0)))",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/dhw_schedule.py:format_weekly_windows GUARD_OFF 4a89119b": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "        if not wins:",
@@ -429,6 +534,11 @@
     "old": "    if not windows:",
     "run": "47957158879"
   },
+  "custom_components/heatpump_optimizer/dhw_schedule.py:overlap_fraction CMP_BOUND c08f7ac4": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    while remaining > 1e-9:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/dhw_schedule.py:overlap_fraction GUARD_OFF 2d0b59e7": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "    if not windows:",
@@ -439,6 +549,11 @@
     "old": "    if spec is None:",
     "run": "47590023953"
   },
+  "custom_components/heatpump_optimizer/dhw_schedule.py:spec_problem RETURN_DEL da9e8e97": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    return None",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/dhw_schedule.py:windows_for_day CMP_BOUND 423a8bc5": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        override = day_overrides[index] if index < len(day_overrides) else None",
@@ -474,6 +589,11 @@
     "old": "            return obs.measured_power_kw <= self.config.idle_power_kw",
     "run": "47957158879"
   },
+  "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_activation RETURN_DEL 24bebf96": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "                return self.state",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector._update_displacement GUARD_OFF 66b67c4f": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if state.wood_energy_kwh is not None and state.wood_energy_kwh <= 0.0:",
@@ -484,6 +604,11 @@
     "old": "        if denom < WOOD_TANK_MIN_MARGIN:",
     "run": "47803733511"
   },
+  "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector.forecast_free_heat BOOLOP 24a64647": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "            if self.state.wood_energy_kwh is not None and not tank_modelled",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/external_heat.py:ExternalHeatDetector.forecast_free_heat CLAMP_DROP 5a8220c3": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            fade = 1.0 - i / max(horizon_steps, 1)",
@@ -509,6 +634,11 @@
     "old": "FREQ_DIVERGENCE_HZ = 5.0",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap._evidenced CMP_BOUND b109dcc7": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "            if int(entry[1]) < FREQ_MIN_SAMPLES:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap._evidenced GUARD_OFF b109dcc7": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "            if int(entry[1]) < FREQ_MIN_SAMPLES:",
@@ -524,6 +654,16 @@
     "old": "        if hz < max(1.0, float(hz_min)) or hz > float(hz_max) * 1.05:",
     "run": "47590023953"
   },
+  "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe CMP_BOUND 329be8f0": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        if ratio > FREQ_MAX_KW_PER_HZ:",
+    "run": "48199695425"
+  },
+  "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe CMP_BOUND 823ec0b5": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        if kw <= 0.05:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe GUARD_OFF 092728a1": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if span <= 0 or not np.isfinite(hz) or not np.isfinite(kw):",
@@ -539,6 +679,11 @@
     "old": "        if reported is None or not np.isfinite(reported):",
     "run": "47803733511"
   },
+  "custom_components/heatpump_optimizer/freq_control.py:FrequencyWatchdog.note_report GUARD_OFF de614da0": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        if self.tripped or self.commanded is None:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/grid_fee.py:_parse_rule GUARD_OFF f8c4994a": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    if not sep:",
@@ -554,11 +699,21 @@
     "old": "        if self.enabled and limit is not None and age is not None and age > limit:",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/inputs.py:InputReader.read_bool GUARD_OFF 2997b054": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        if reading.text is None:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/inputs.py:InputReader.read_power_kw RETURN_DEL 69557675#2": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "            return reading",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/inputs.py:_value_in_model_units BOOLOP 7f8163c5": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    if unit is not None and str(unit).strip() not in POWER_UNIT_TO_KW:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/inputs.py:_value_in_model_units GUARD_OFF 7f8163c5": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "    if unit is not None and str(unit).strip() not in POWER_UNIT_TO_KW:",
@@ -579,16 +734,16 @@
     "old": "        return _instant(_coerce_awareness(now, self.expires_at)) >= _instant(self.expires_at)",
     "run": "47803733511"
   },
-  "custom_components/heatpump_optimizer/manual_plan.py:parse_channel GUARD_OFF 1375fd1e": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "    if not isinstance(raw, (list, tuple)):",
-    "run": "47457229117"
-  },
   "custom_components/heatpump_optimizer/mixing_valve.py:recommend_target CMP_BOUND ceef2c96": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if price_ratio is not None and price_ratio > 0.9:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/open_meteo.py:<module> CONST bc617fb2": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "_MAX_PLAUSIBLE_GHI = 1400.0",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over CMP_BOUND 845bf38d": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        if total_weight < 0.5 * requested:",
@@ -604,6 +759,11 @@
     "old": "        if not self.times:",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/open_meteo.py:IrradianceSeries.mean_over GUARD_OFF e9d28106": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        if end <= start:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/open_meteo.py:OpenMeteoSolar._fetch_forecast CMP_BOUND 3a77091d": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "            if fine.end >= coarse.end - timedelta(hours=6):",
@@ -734,6 +894,11 @@
     "old": "    for i in range(min(len(out), len(pins))):",
     "run": "47803733511"
   },
+  "custom_components/heatpump_optimizer/optimizer.py:_solver_status GUARD_OFF 54840de4": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    if result.success:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/optimizer.py:_terminal_row_cost.row_cost CLAMP_DROP a8295e2d": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                    + buffer_deficit / max(cop_buffer, 1e-6)",
@@ -749,6 +914,11 @@
     "old": "        room = room_temps[i + 1] if i + 1 < len(room_temps) else room_temps[-1]",
     "run": "47725304194"
   },
+  "custom_components/heatpump_optimizer/optimizer.py:classify_space_steps GUARD_OFF 6db9f7d9": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    if n_steps == 0:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/optimizer.py:stored_heat_survival CLAMP_DROP b145889a": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    return float(math.exp(-min(0.5 * ua * span / demand, 700.0)))",
@@ -759,6 +929,11 @@
     "old": "    if span <= 0.0:",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/power_guard.py:<module> CONST ea16c6a8": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "MIN_EVENT_SPACING_S = 10.0",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/power_guard.py:GuardState.update CMP_BOUND c8507d7d": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "            and projection_kw > threshold_kw - margin_kw",
@@ -789,11 +964,26 @@
     "old": "    if preset.two_zone:",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/presets.py:response_hours GUARD_OFF 76974fc8": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    if not preset.two_zone:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/price_model.py:PriceShapeModel.observe_day_quarters CLAMP_DROP 7fa4b874": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        updated = updated / np.maximum(updated.mean(axis=1, keepdims=True), 1e-6)",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/price_model.py:extend_price_series CLAMP_DROP 2eb5c32b": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "            for i in range(min(known_count, len(step_start_times)))",
+    "run": "48199695425"
+  },
+  "custom_components/heatpump_optimizer/price_model.py:extend_price_series CMP_BOUND b4032e2b": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    if known_count >= n_steps:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/price_model.py:extend_price_series GUARD_OFF b4032e2b": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "    if known_count >= n_steps:",
@@ -824,6 +1014,11 @@
     "old": "        if entity_id and value is not None:",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/sensor.py:<module> GUARD_OFF e1433e05": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "if TYPE_CHECKING:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/sensor.py:ContractComparisonSensor._waiting_for GUARD_OFF 5642b8d2": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "        if not data:",
@@ -839,6 +1034,11 @@
     "old": "        return None",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/sensor.py:CurrentPowerSensor.native_value RETURN_DEL d7923b87": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "        return None",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/sensor.py:CurrentSetpointSensor.native_value RETURN_DEL d7923b87": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "        return None",
@@ -904,70 +1104,10 @@
     "old": "        sum(1 for value in hp_vals if value > 0.0) / len(hp_vals)",
     "run": "47803733511"
   },
-  "custom_components/heatpump_optimizer/snapshots.py:<module> CONST ad6e2476": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "RING_SIZE = 8",
-    "run": "47242562693"
-  },
-  "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.best_restore RETURN_DEL d7923b87": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "        return None",
-    "run": "47803733511"
-  },
-  "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.observe_bias CMP_BOUND c96c879e": {
-    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
-    "old": "            and abs(float(bias)) > BIAS_BAND_C",
-    "run": "47957158879"
-  },
-  "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.observe_bias RETURN_DEL 96c9f042": {
-    "head": "3f27f27d600a4427b574d282377658979ecb700f",
-    "old": "        return False",
-    "run": "47590023953"
-  },
-  "custom_components/heatpump_optimizer/sysid.py:SystemIdentification._size_step_power.fits CMP_BOUND 3896349a": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "            return peak <= bound and final <= bound",
-    "run": "47803733511"
-  },
-  "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP 79ab3a2f": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "        x1_spread2 = float(np.var(a[:, 0])) * n_rows / max(n_rows - 1.0, 1.0)",
-    "run": "47242562693"
-  },
-  "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 036bc6d8": {
-    "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
-    "old": "        if one_over_c <= 1e-6 or ua_over_c <= 1e-6:",
-    "run": "47957158879"
-  },
-  "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND 8ea824b2": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "                if h_prev <= 1e-6:",
-    "run": "47457229117"
-  },
-  "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CMP_BOUND b175344d": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "        if solution.shape[0] >= 3:",
-    "run": "47242562693"
-  },
-  "custom_components/heatpump_optimizer/sysid.py:_lm_solve CMP_BOUND 5bc864cc": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "        if not accepted or float(np.max(np.abs(delta))) < 1e-10:",
-    "run": "47454846151"
-  },
-  "custom_components/heatpump_optimizer/sysid.py:_predict_step_excursion CLAMP_DROP f55b7c97": {
-    "head": "3f27f27d600a4427b574d282377658979ecb700f",
-    "old": "    peak = max(abs(after_step - baseline), abs(after_relax - baseline))",
-    "run": "47590023953"
-  },
-  "custom_components/heatpump_optimizer/sysid.py:_slab_refusal CMP_BOUND ebe7af8b": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "    if not (-0.5 <= gains_kw <= 2.0):",
-    "run": "47803733511"
-  },
-  "custom_components/heatpump_optimizer/sysid.py:_slab_refusal CMP_BOUND f262c256": {
-    "head": "2747609a02559596d4f494996e26a029c49b7190",
-    "old": "    if ua <= 1e-6 or room_cap <= 1e-6:",
-    "run": "47242562693"
+  "custom_components/heatpump_optimizer/silent_mode.py:caps GUARD_OFF c6a6886c": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    if fraction >= 1.0 or p_max <= 0.0 or n_steps <= 0:",
+    "run": "48199695425"
   },
   "custom_components/heatpump_optimizer/tariff.py:_one_per_day CMP_BOUND b77e0794": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
@@ -1004,21 +1144,6 @@
     "old": "        if solar_radiation <= 0:",
     "run": "47454846151"
   },
-  "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 90b95b5b": {
-    "head": "3f27f27d600a4427b574d282377658979ecb700f",
-    "old": "                            ) / max(dt, 1e-6)",
-    "run": "47590023953"
-  },
-  "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CMP_BOUND 5bd31264": {
-    "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
-    "old": "                        cond_scale = (drawn > delivered) & (delivered > 0.0)",
-    "run": "47725304194"
-  },
-  "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CMP_BOUND 8e515e12": {
-    "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
-    "old": "                        zero = np.where(delivered <= 0.0, 0.0, 1.0)",
-    "run": "47803733511"
-  },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.clamp CMP_BOUND 55e7d0fb": {
     "head": "86974a4c673bfc89c69f19b8ea3255309448ddfa",
     "old": "            if not np.isfinite(value) or value < THERMAL_MASS_FLOOR:",
@@ -1049,6 +1174,11 @@
     "old": "        if drawn > available > 0.0:",
     "run": "47803733511"
   },
+  "custom_components/heatpump_optimizer/thermal_model.py:_wood_share_vec CLAMP_DROP 351c0e21": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    span = np.maximum(flow_set - floor_temp, 1e-6)",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/thermal_model.py:_wood_share_vec CMP_BOUND 5ab630c7": {
     "head": "a470a20d6e0c089c218e64158ead83295ee5750f",
     "old": "    r2 = (~r1) & (hp_temp > flow_set)",
@@ -1059,6 +1189,11 @@
     "old": "    span = max(dhw_setpoint - inlet_temp, 1e-6)",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/thermal_model.py:dhw_coil_draw_reduction CLAMP_DROP 774fbd01": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    t_in = min(t_in, dhw_setpoint)",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/thermal_model.py:dhw_coil_draw_reduction CMP_BOUND 356d41c6": {
     "head": "bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5",
     "old": "    if draw_kw <= 0.0:",
@@ -1084,26 +1219,16 @@
     "old": "        span = max(flow_set - floor_temp, 1e-6)",
     "run": "47725304194"
   },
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
     "run": "47957158879"
   },
+  "custom_components/heatpump_optimizer/wear.py:wear_price_per_start GUARD_OFF cbef328b": {
+    "head": "2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe",
+    "old": "    if not np.isfinite(replacement_cost) or replacement_cost <= 0:",
+    "run": "48199695425"
+  },
   "custom_components/heatpump_optimizer/wood_fuel.py:_scan_wood_night CMP_BOUND 2e10144a": {
     "head": "3f27f27d600a4427b574d282377658979ecb700f",
     "old": "        if (hour >= 18.0 or hour < 6.0) and margin > best_margin:",
diff --git a/tests/plants.py b/tests/plants.py
index e4cf0d8457..3e7a3c50d9 100644
--- a/tests/plants.py
+++ b/tests/plants.py
@@ -1,6 +1,6 @@
 """Shared fixture plants of tests/features.py and the seam scripts (R11-ARBITER-PLANT).
 
-Every statement below moved here byte-identical from tests/features.py; each extraction appends its statements in their order there.
+Every statement below moved here byte-identical from tests/features.py or a seam script; each extraction appends its statements in their order there.
 Nothing here runs a check, reads `R`, or patches a production module at import.
 """
 from __future__ import annotations
@@ -845,3 +845,70 @@ def _hsr_opt(cost, clamp, p_min, loss=0.4):
     params.dhw_enabled, params.house_heat_loss_scale = False, loss
     return _hsr_om.HeatPumpOptimizer(
         _HsrTM(params), _hsr_om.OptimizationConfig(clamp_planned_levels=clamp, cycling_cost=cost))
+
+
+# R11-D12-no-indoor-house: the no-indoor coordinator rig, read by the inputs and actuation seams.
+import asyncio as _nh_aio  # noqa: E402
+from harness import FakeEntry as _NhEntry, FakeHass as _NhHass, FakeState as _NhState  # noqa: E402
+from homeassistant.util import dt as _nh_dt  # noqa: E402
+from heatpump_optimizer import coordinator as _nh_cm  # noqa: E402
+from heatpump_optimizer.optimizer import OptimizationResult as _NhResult  # noqa: E402
+from heatpump_optimizer.const import CONF_ROOM_TEMPERATURE_ENTITIES as _NH_KEY  # noqa: E402
+
+#: The rig's instant and solve: floor 19.0, day target 21.0 at noon.
+_NH_NOW = datetime(2026, 2, 1, 12, 0, 0, tzinfo=UTC)
+
+
+def _nh_await(c, method):
+    """Run one coordinator coroutine at _NH_NOW; keep what escaped it on ``c._nh_err``."""
+    _nh_dt.freeze(_NH_NOW)
+    c._nh_err = None
+    try:
+        _nh_aio.run(getattr(c, method)())
+    except Exception as err:  # noqa: BLE001
+        c._nh_err = err
+    finally:
+        _nh_dt.freeze(None)
+    return c
+
+
+def _nh_plan(room, upper=(), start=_NH_NOW):
+    """A previous plan carrying room (and floor) trajectories from ``start``."""
+    n = len(room)
+    return _NhResult(
+        power_schedule=[0.0] * n, room_temp_trajectory=list(room), slab_temp_trajectory=list(room),
+        timestamps=[start + timedelta(minutes=15 * i) for i in range(n)], prices=[0.0] * n,
+        predicted_cost=0.0, baseline_cost=0.0, predicted_savings=0.0, savings_percentage=0.0,
+        optimal_setpoints=list(room), status="optimal",
+        upper_temp_trajectory=list(upper), lower_temp_trajectory=list(upper),
+    )
+
+
+
+def _nh_cycle(indoor=None, rooms=None, *, stale=False, two_zone=False, plan=None, outdoor=5.0, **config):
+    """One ``_update_current_state`` at _NH_NOW; ``indoor`` None leaves the slot unmapped."""
+    states = {"sensor.outdoor": _NhState(f"{outdoor}", unit="°C", last_updated=_NH_NOW)}
+    cfg = {"outdoor_temp_entity": "sensor.outdoor", **config}
+    if indoor is not None:
+        cfg["indoor_temp_entity"] = "sensor.indoor"
+        states["sensor.indoor"] = _NhState(
+            f"{indoor}", unit="°C", last_updated=_NH_NOW - timedelta(days=30 if stale else 0))
+    if rooms is not None:
+        cfg[_NH_KEY] = list(rooms)
+        for entity, temp in rooms.items():
+            states[entity] = _NhState("heat", last_updated=_NH_NOW, attributes={
+                "current_temperature": temp, "temperature": 22.0, "hvac_action": "heating"})
+    c = _nh_cm.HeatPumpOptimizerCoordinator(
+        _NhHass(states), _NhEntry(data={"tibber_token": "x", "weather_entity": "weather.home", **cfg}))
+    c._snapshots_loaded = True
+    if two_zone:
+        getattr(c, "_ctx", c)._thermal_params.two_zone_enabled = True
+    c._optimization_result = plan
+    _nh_await(c, "_update_current_state")
+    s = getattr(c, "_ctx", c)._current_state
+    c._nh = (s.room_temperature, s.upper_floor_temperature, c._reading_ok(_nh_cm.CONF_INDOOR_TEMP_ENTITY))
+    return c
+
+
+_NH_ROOMS_COLD = {"climate.a": 17.0, "climate.b": 17.5}
+_NH_ROOMS_WARM = {"climate.a": 22.5, "climate.b": 23.0}
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 4de423f528..9016db31ca 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16931,
+ "class_excess_loc": 16930,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -12,13 +12,13 @@
  "import_cycle_modules": 0,
  "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7584,
+ "max_class_loc": 7583,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21498,
+ "module_excess_loc": 21494,
  "name_kept_members": 38,
- "recorded_at": "0dca3ae40a2b4215429fef610fdf3c5f73770c04",
+ "recorded_at": "d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4",
  "seam_cut_total": 414,
  "unloaded_package_imports": 0
 }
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
diff --git a/tools/audit/seat/churn_guard.py b/tools/audit/seat/churn_guard.py
index 15784593a6..1bd540cd37 100644
--- a/tools/audit/seat/churn_guard.py
+++ b/tools/audit/seat/churn_guard.py
@@ -47,7 +47,11 @@ THE LINES, highest score first, then by number:
 is new or changed, again when remind = (now - first) // REMIND_S grows, and `ep` grows on each
 unflagged -> flagged transition, so every printed line is unique (beat_jobs.event dedupes on
 the whole history). An unreadable read prints exactly one `churn: UNREADABLE <what>` line,
-exit 2, and writes no memory: never partial lines.
+exit 2, and writes no memory: never partial lines. A gh read refused for its rate limit (a
+429, or a 403 naming a rate limit: gh_read.refusal_wait, which reads the reset) is the same
+one line, `<what>: rate limited, no read before <UTC>`, and writes only `not_before` into the
+memory; a pass before it prints `churn: UNREADABLE held: rate limited, no read before <UTC>`,
+exit 2, with no read at all, and the first pass at or past it reads and drops the key.
 
 THE ACTION (design section 3). A CHURN-CP line whose newest verdict is `merge <live head40>`,
 with no open `train-stop` (merge_train.open_train_stops, the sweep's own read) and a live
@@ -73,6 +77,7 @@ from pathlib import Path
 SEAT = Path(__file__).resolve().parent
 if str(SEAT) not in sys.path:
     sys.path.insert(0, str(SEAT))
+import gh_read  # noqa: E402  the rate rule's one owner: refusal_wait
 import roster_lib  # noqa: E402
 
 WINDOW_S, DAY_S = 72 * 3600, 24 * 3600
@@ -87,16 +92,36 @@ VERDICT = re.compile(r"Fix review: (merge|blocked) ([0-9a-f]{40})(?: ([A-Za-z][\
 TMP_REF = "refs/churn"
 TAIL = 120             # the characters of a failed read's output an UNREADABLE line quotes
 NO_DRIVER = ("unspecified", "unset", "set", "text", "binary", "")  # `merge` values that resolve nothing
+NOT_BEFORE = "not_before"  # the memory key a rate-limit refusal writes: the epoch before which a pass reads nothing
 
 
 class Unreadable(Exception):
     pass
 
 
+class RateLimited(Unreadable):
+    """A read GitHub refused for its rate limit (gh_read.refusal_wait): no read before `wait_s` passes."""
+    def __init__(self, what: str, wait_s: float):
+        super().__init__(f"{what}: rate limited")
+        self.wait_s = wait_s
+
+
+def refused(what: str, out: str, run) -> None:
+    """Raise RateLimited when a gh read's output is a rate-limit refusal; else return. A status
+    line is matched at a line's start (gh_read.GH_STATUS), which a page's compact JSON never holds."""
+    wait = gh_read.refusal_wait(out, run)
+    if wait is not None:
+        raise RateLimited(what, wait)
+
+
 def _t(iso: str) -> float:
     return datetime.datetime.fromisoformat(iso.replace("Z", "+00:00")).timestamp()
 
 
+def _utc(epoch: float) -> str:
+    return datetime.datetime.fromtimestamp(epoch, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
+
+
 # ------------------------------------------------------------------ the pure core
 def parse_verdict(subject: str):
     """(kind, head40, class) of a verdict commit subject, or None."""
@@ -274,6 +299,7 @@ def gh_pages(run, path: str, what: str, pick=lambda got: got) -> list:
     items, page = [], 1
     while True:
         rc, out = run(["gh", "api", f"{path}per_page=100&page={page}"])
+        refused(what, out, run)
         try:
             got = pick(json.loads(out)) if rc == 0 else None
             if not isinstance(got, list):
@@ -397,9 +423,18 @@ def scan(repo: str, checkout: str, memory: str, roster_ref, now: float, run=sh,
     except (OSError, ValueError) as e:
         out(f"churn: UNREADABLE memory {memory}: {e}")
         return 2
+    held = mem.pop(NOT_BEFORE, now)
+    if now < held:  # a rate-limit refusal's reset not yet passed: no read at all
+        out(f"churn: UNREADABLE held: rate limited, no read before {_utc(held)}")
+        return 2
     try:
         cache = dict(mem.get("checks", {}))
         world = read_world(repo, checkout, roster_ref, cache, now, run)
+    except RateLimited as e:
+        until = now + e.wait_s
+        out(f"churn: UNREADABLE {e}, no read before {_utc(until)}")
+        save(memory, dict(mem, **{NOT_BEFORE: until}))
+        return 2
     except Unreadable as e:
         out(f"churn: UNREADABLE {e}")
         return 2
@@ -410,13 +445,18 @@ def scan(repo: str, checkout: str, memory: str, roster_ref, now: float, run=sh,
         out(f"LEVEL {ln}")
     for ln in emitted + events:
         out(ln)
+    save(memory, mem)
+    return 0
+
+
+def save(memory: str, mem: dict) -> None:
+    """Write the memory atomically, under a directory it creates."""
     d = os.path.dirname(os.path.abspath(memory))
     os.makedirs(d, exist_ok=True)
     fd, tmp = tempfile.mkstemp(dir=d, prefix=".churn.")
     with os.fdopen(fd, "w") as fh:
         json.dump(mem, fh, sort_keys=True)
     os.replace(tmp, memory)
-    return 0
 
 
 def replay(fixture: str, now: float, out=print) -> int:
diff --git a/tools/audit/seat/churn_guard_selftest.py b/tools/audit/seat/churn_guard_selftest.py
index bcf625f012..7241b22df9 100644
--- a/tools/audit/seat/churn_guard_selftest.py
+++ b/tools/audit/seat/churn_guard_selftest.py
@@ -291,6 +291,92 @@ def cases(cg) -> "dict[str, bool]":
     res.update(self_test_reader(cg))
     res.update(self_test_ci_priority())
     res.update(self_test_replay(cg))
+    res.update(self_test_backoff(cg))
+    return res
+
+
+def self_test_backoff(cg) -> "dict[str, bool]":
+    """A rate-limit refusal (R11-CI-RATE-BUDGET-P2): the reset read once, no read before it, the next
+    pass held with zero calls; any other failure is today's UNREADABLE line; a pass at the reset reads."""
+    res = {}
+    NOT_BEFORE = "not_before"  # the memory's key, literal: the persisted format a renamed constant must not move
+    utc = lambda t: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))  # noqa: E731
+    primary = "{\"message\":\"API rate limit exceeded for user ID 1.\"}\ngh: API rate limit exceeded for user ID 1. (HTTP 403)\n"
+    refusals = {"a primary-limit 403": (primary, 900), "a 429": ("gh: HTTP 429\n", 900),
+                "a secondary-limit 403": ("gh: You have exceeded a secondary rate limit. (HTTP 403)\n", 60)}
+    others = {"a permission 403": "gh: Resource not accessible by integration (HTTP 403)\n",
+              "a 404": "gh: Not Found (HTTP 404)\n", "a 502": "gh: HTTP 502\n",
+              "a transport error": 'Get "https://api.github.com/x": net/http: timeout\n', "no output": ""}
+
+    def fake(answer, rc=1):
+        calls, reset = [], int(time.time()) + 900
+
+        def run(argv, cwd=None):
+            calls.append(argv)
+            if argv == ["gh", "api", "rate_limit"]:
+                return 0, json.dumps({"resources": {"core": {"limit": 5000, "remaining": 0, "reset": reset}}})
+            return rc, answer
+        return run, calls
+
+    def scan(run, mem_path, now=NOW):
+        lines = []
+        rc = cg.scan("o/r", "/no/checkout", str(mem_path), "origin/main", now, run,
+                     lambda: (lambda: [], lambda r: None), lines.append)
+        return rc, lines
+    with tempfile.TemporaryDirectory() as d:
+        for name, (text, wait) in refusals.items():
+            mem = Path(d) / f"m-{len(res)}.json"
+            mem.write_text(json.dumps({"checks": {"x": []}, "prs": {"7": {"ep": 1, "flagged": False}}}))
+            run, calls = fake(text)
+            rc, lines = scan(run, mem)
+            kept = json.loads(mem.read_text())
+            until = kept.get(NOT_BEFORE, 0)
+            res[f"backoff: {name} on the open pull requests is one UNREADABLE line naming the reset, rc 2"] = (
+                rc == 2 and len(lines) == 1
+                and lines[0] == f"churn: UNREADABLE open pull requests: rate limited, no read before {utc(until)}")
+            res[f"backoff: {name} reads rate_limit at most once and nothing after it"] = (
+                calls[:1] != [] and calls[0][:2] == ["gh", "api"] and "/pulls?" in calls[0][2]
+                and calls[1:] in ([], [["gh", "api", "rate_limit"]]))
+            res[f"backoff: {name} persists not-before = now + {wait} s, the memory otherwise kept"] = (
+                wait - 2 <= until - NOW <= wait + 1 and {k: v for k, v in kept.items() if k != NOT_BEFORE}
+                == {"checks": {"x": []}, "prs": {"7": {"ep": 1, "flagged": False}}})
+            run2, calls2 = fake(text)
+            rc2, lines2 = scan(run2, mem, NOW + wait - 5)
+            res[f"backoff: after {name}, a pass before the reset is one held line and zero calls"] = (
+                rc2 == 2 and calls2 == [] and lines2 == [f"churn: UNREADABLE held: rate limited, no read before {utc(until)}"]
+                and json.loads(mem.read_text()) == kept)
+        for name, text in others.items():
+            mem = Path(d) / f"o-{len(res)}.json"
+            run, calls = fake(text)
+            rc, lines = scan(run, mem)
+            res[f"backoff null: {name} is today's UNREADABLE line, no rate_limit read, no memory"] = (
+                rc == 2 and len(lines) == 1 and lines[0].startswith("churn: UNREADABLE open pull requests: rc=1 ")
+                and "rate limited" not in lines[0] and len(calls) == 1 and not mem.exists())
+        body = json.dumps([{"title": "gh: API rate limit exceeded for user ID 1. (HTTP 403)"}])
+        run, calls = fake(body, rc=0)
+        res["backoff null: a page read with rc 0 whose body quotes a rate-limit status line is read, not refused"] = (
+            cg.gh_pages(run, "p?", "w") == json.loads(body) and len(calls) == 1)
+        run, calls = fake(primary)
+        try:
+            cg.check_reds("o/r", sha(1), {}, run)
+            got = None
+        except cg.Unreadable as e:  # an Unreadable that is no RateLimited fails the case, never crashes it
+            got = (str(e), 899 <= getattr(e, "wait_s", -1) <= 900)
+        res["backoff: a refused check-runs read raises RateLimited naming it, rate_limit read once"] = (
+            got == (f"check-runs {sha(1)[:12]}: rate limited", True) and len(calls) == 2)
+        real, seen = cg.read_world, []
+        cg.read_world = lambda *a: (seen.append(a), {"reds": REDS, "prs": [mk(n=7, verdicts=blocks(3))]})[1]
+        try:
+            for when, name in ((NOW + 100, "exactly at the reset"), (NOW + 101, "past the reset")):
+                mem = Path(d) / f"r-{len(res)}.json"
+                mem.write_text(json.dumps({NOT_BEFORE: NOW + 100}))
+                rc, lines = scan(lambda *a, **k: (1, ""), mem, when)
+                res[f"backoff: a pass {name} reads, levels and clears not-before"] = (
+                    rc == 0 and len(seen) == 1 and (lines or [""])[0].startswith("LEVEL CHURN #7 ")
+                    and NOT_BEFORE not in json.loads(mem.read_text()))
+                seen.clear()
+        finally:
+            cg.read_world = real
     return res
 
 
@@ -681,6 +767,18 @@ MUTANTS = {
                "action: an add that fails owes front-owed add-rc<k> and is tried again next pass (n8)"),
     "tried_pair": ("        if pair in tried:\n            return tails\n", "",
                    "action: a second pass at the same (n, head40) adds nothing"),
+    "rate_classify": ("        raise RateLimited(what, wait)\n", "        pass\n",
+                      "backoff: a primary-limit 403 on the open pull requests is one UNREADABLE line naming the reset, rc 2"),
+    "rate_reset_arith": ("until = now + e.wait_s", "until = now",
+                         "backoff: after a primary-limit 403, a pass before the reset is one held line and zero calls"),
+    "rate_held": ("    if now < held:", "    if False:",
+                  "backoff: after a 429, a pass before the reset is one held line and zero calls"),
+    "rate_held_boundary": ("    if now < held:", "    if now <= held:",
+                           "backoff: a pass exactly at the reset reads, levels and clears not-before"),
+    "rate_cleared": ("held = mem.pop(NOT_BEFORE, now)", "held = mem.get(NOT_BEFORE, now)",
+                     "backoff: a pass past the reset reads, levels and clears not-before"),
+    "rate_persisted": ("        save(memory, dict(mem, **{NOT_BEFORE: until}))\n", "",
+                       "backoff: after a secondary-limit 403, a pass before the reset is one held line and zero calls"),
 }
 
 
diff --git a/tools/audit/seat/cloud_dispatch.py b/tools/audit/seat/cloud_dispatch.py
index e45ade0e92..832a1fdc9f 100644
--- a/tools/audit/seat/cloud_dispatch.py
+++ b/tools/audit/seat/cloud_dispatch.py
@@ -21,8 +21,11 @@ payload is rendered by the same `publish_seat` as the flag path's --publish, so
 is that path's byte for byte, and is published, with its prompt, on origin as
 `dispatch/<role>-<topic>` (PAYLOAD.json, PROMPT.md); the one line printed is that
 ref name. A published payload's event is a stub, never the prompt itself (the
-runner echoes the event; R10-FLY-CACHE-PROMPTS): the seat line, the footer ban,
-and the commit holding PROMPT.md, pinned by SHA, never by the moving ref. The
+runner echoes the event; R10-FLY-CACHE-PROMPTS): the role's block (`_role_block`:
+the footer ban, setup, identity, role file and pack, byte-identical for every seat of
+the role, R11-PROMPT-CACHE), SEAT_MARKER, the seat line, and the commit holding
+PROMPT.md, pinned by SHA, never by the moving ref; PROMPT.md is the seat's own text
+below the marker (`seat_text`), so stub block and PROMPT.md are the whole prompt. The
 prompt is committed first, alone, and PAYLOAD.json on top of it, since a commit
 cannot name its own SHA. --publish
 does the same on the flag path, to `dispatch/<role>-<topic>`, else
@@ -222,11 +225,64 @@ def resolve_model(role: str, group: dict, *, carry_only: bool = False, record_pr
     raise Refusal(f"{group.get('group')} rules no model for its {role} (roster model.{key}): pass --model")
 
 
+SEAT_WHO = {"reviewer": "CLOUD REVIEWER", "fixer": "CLOUD FIXER", "probe": "CLOUD PROBE",
+            "designer": "CLOUD DESIGNER", "design-reviewer": "CLOUD DESIGN REVIEWER"}
+
+#: The line ending a role's constant block (R11-PROMPT-CACHE, tvofi 2026-12-09). A prompt
+#: cache prefix is shared only while the request is byte-identical from its start, so every
+#: event opens with the block `_role_block` builds from the role alone (the footer ban, the
+#: setup and identity, the role file and the policy pack it reads first, the role's standing
+#: lines) and only after this line names the seat: its PR, head, nonce, topic, key and brief.
+SEAT_MARKER = "----- Above: the same for every seat of this role. Below: this seat's own text. -----"
+
+#: The role file each role reads, the second thing after its pack (the setup line's).
+ROLE_READ = {
+    "reviewer": "Role: read dev/governance/roles/fix-review.md and its rules from main, and follow them exactly.",
+    "fixer": ("Role: read dev/governance/roles/fixer.md from main, and follow it exactly, in a worktree of your "
+              "own cut from origin/main."),
+    "designer": "Role: read dev/governance/roles/designer.md from main, and follow it exactly. Write no production code.",
+    "design-reviewer": ("Role: read dev/governance/roles/design-review.md from main, and follow it exactly. Rerun "
+                        "nothing; there is no code."),
+    "probe": "Role: a read-only probe; change no tracked file and send no code to any ref.",
+}
+
+
+def _role_block(role: str) -> str:
+    """The text every seat of `role` opens with, byte for byte, ending in SEAT_MARKER: it
+    reads no seat input (no repo, PR, head, nonce, topic or brief), so two seats of one
+    role fired within the cache lifetime share it as a cached prefix, and the pack the
+    setup line renders at one main sha extends it."""
+    pin = (f"Before any commit, pin the seat identity: `git config user.name {SEAT_NAME} && git config "
+           f"user.email {SEAT_EMAIL}`. ") if role in COMMITTING_ROLES else ""
+    setup = ("Setup: `git fetch --unshallow --tags origin`. " + pin + "The session-start `toolchain:` line "
+             "says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with "
+             "`eval \"$(bash .claude/hooks/session-start.sh --env-lines)\"`. Then run "
+             f"`{SETUP_CHECK}`, and on REFUSE {STOP_CHANNEL}, stated below, holding its line, and start no work. "
+             "Heavy work may still run in the background, with Monitor and no timeout. " + WAIT_LINE)
+    if role in PACK_ROLE:
+        setup += (f" Read your policy once, verbatim, before anything below: `python3 -I tools/policy/role_pack.py "
+                  f"render {PACK_ROLE[role]} --out $HOME/role-pack.md`, then that file in place of your role "
+                  "contract and INSTRUMENTS.md; on REFUSE read those files as before.")
+    lines = [f"{SEAT_WHO[role]} seat. Never send push notifications. " + FOOTER_BAN, setup, ROLE_READ[role]]
+    if role in ("fixer", "reviewer"):
+        lines += [KERNELS_LINE, FOREGROUND_LINE]
+    if role in OWED_REDS_ROLES:
+        lines.append(OWED_REDS_LINE)
+    lines += [f"Never work around a hook or a refusal; {STOP_CHANNEL}.", FRUGAL_LINE, SEAT_MARKER]
+    return "\n".join(lines) + "\n"
+
+
+def seat_text(text: str) -> str:
+    """The per-seat text of a rendered event or prompt: what follows SEAT_MARKER's line,
+    which is what a published PROMPT.md holds (the stub carries the block); a text with no
+    marker is returned whole."""
+    head, sep, tail = text.partition("\n" + SEAT_MARKER + "\n")
+    return tail if sep else text
+
+
 def _seat_line(role: str, repo: str, pr: str, head: str, topic: str, nonce: str) -> str:
-    who = {"reviewer": "CLOUD REVIEWER", "fixer": "CLOUD FIXER", "probe": "CLOUD PROBE",
-           "designer": "CLOUD DESIGNER", "design-reviewer": "CLOUD DESIGN REVIEWER"}[role]
     subject = f"PR #{pr} of {repo}, at head {head}" if pr else f"{repo}, topic {topic}, at head {head}"
-    first = f"{who} seat for {subject}."
+    first = f"{SEAT_WHO[role]} seat for {subject}."
     if nonce:
         first += f" Bus nonce: {nonce}."
     return first + " Never send push notifications."
@@ -238,25 +294,15 @@ def _pointer(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, r
     trigger, so the whole prompt there was paid for several times over; PROMPT.md is
     paid once. `pin` is a SHA, never `ref`: a re-dispatch moves the ref, and a
     running seat's brief may not move with it."""
-    return (_seat_line(role, repo, pr, head, topic, nonce) + " " + FOOTER_BAN + "\n"
+    return (_role_block(role) + _seat_line(role, repo, pr, head, topic, nonce) + "\n"
             f"Your full brief is PROMPT.md at commit {pin} of {ref} (`git fetch origin {pin} && "
-            f"git show {pin}:PROMPT.md`); read it first and follow it exactly.\n")
+            f"git show {pin}:PROMPT.md`); read it once the setup line above is done, and follow it exactly: "
+            "it states your stop channel.\n")
 
 
 def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, brief: str,
             design: str = "", reviewed_head: str = "", verdict: tuple = ()) -> str:
-    first = _seat_line(role, repo, pr, head, topic, nonce) + " " + FOOTER_BAN
-    pin = (f"Before any commit, pin the seat identity: `git config user.name {SEAT_NAME} && git config "
-           f"user.email {SEAT_EMAIL}`. ") if role in COMMITTING_ROLES else ""
-    setup = ("Setup: `git fetch --unshallow --tags origin`. " + pin + "The session-start `toolchain:` line "
-             "says whether venv-ci's python3 is on PATH: on REFUSE, start each Bash call with "
-             "`eval \"$(bash .claude/hooks/session-start.sh --env-lines)\"`. Then run "
-             f"`{SETUP_CHECK}`, and on REFUSE {STOP_CHANNEL}, stated below, holding its line, and start no work. "
-             "Heavy work may still run in the background, with Monitor and no timeout. " + WAIT_LINE)
-    if role in PACK_ROLE:
-        setup += (f" Read your policy once, verbatim: `python3 -I tools/policy/role_pack.py render "
-                  f"{PACK_ROLE[role]} --out $HOME/role-pack.md`, then that file in place of your role "
-                  "contract and INSTRUMENTS.md; on REFUSE read those files as before.")
+    first = _seat_line(role, repo, pr, head, topic, nonce)
     if role == "reviewer":
         # DISPATCH AT THE HANDOFF (Carry 0): no pull request exists yet, so the reviewer reads the
         # body at handoff-body/<topic>, renders no packet and waits on no CI, and returns its
@@ -289,15 +335,14 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
                    f"If the review is not complete then, push `Fix review: blocked {head} ci-wait: <the last "
                    "classify line>` as below.\n")
         body = (
-            "Role: read dev/governance/roles/fix-review.md and its rules from main, and follow them "
-            f"exactly. Fetch the {'handoff' if at_handoff else 'PR'} head with `git fetch origin {head}`; " + where +
+            f"Fetch the {'handoff' if at_handoff else 'PR'} head with `git fetch origin {head}`; " + where +
             (f"This is a later round over the reviewed head {reviewed_head}: its scope is the packet's "
              "`## Review scope` line, the delta and the previous verdict's findings when it reads `delta`, "
              "widened only to the exact already-reviewed code a production (custom_components/) delta puts "
              "at non-obvious risk that CI would not detect, the verdict naming path and risk; an "
              "instrument, test, policy or body delta never widens it (fix-review.md step 12). " if reviewed_head else "") +
             "Verify each claim adversarially: mutate the fix and check the tests fail, and check "
-            "every figure in the body at this head. " + KERNELS_LINE + " Check that it merges with origin/main "
+            "every figure in the body at this head. Check that it merges with origin/main "
             "(`git merge-tree --write-tree origin/main <head>`); block on main only when that reports a "
             "conflict, never on a head that is behind main but merges cleanly (the train re-proves it on "
             "the current main). " + wait_ci +
@@ -332,11 +377,10 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
             f"pushes `Fix review: blocked {head} seat-refused: <the refusing line>`; never end your turn while "
             "a background poll runs. After the push, read the ref back with "
             f"`git ls-remote origin refs/heads/probe/{ref_key}-{nonce.strip()[:8]}`, and push again if it does "
-            "not print your commit. " + FOREGROUND_LINE)
+            "not print your commit.")
     elif role == "fixer":
         body = (
-            "Role: read dev/governance/roles/fixer.md from main, and follow it exactly, "
-            f"in a worktree of your own cut from origin/main. Fetch {head} for the base you were given.\n"
+            f"Fetch {head} for the base you were given.\n"
             f"Output: push each verified step, fast-forward only, to refs/heads/{WIP_NS}/{topic} before "
             f"any wait on a background run, so an idle container loses nothing; never step-push to "
             f"handoff/{topic}, whose move updates the pull request. Hand off at your first clean "
@@ -363,11 +407,10 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
             "the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body "
             "stops the same way. Push nothing "
             "else, open no pull request and write no delivery row. A return push carries only your own "
-            "result: no system-file dumps, no environment output. " + KERNELS_LINE + " " + FOREGROUND_LINE)
+            "result: no system-file dumps, no environment output.")
     elif role == "designer":
         body = (
-            "Role: read dev/governance/roles/designer.md from main, and follow it exactly. The base "
-            f"is {head} (`git fetch origin {head}`); name it in the note. Write no production code.\n"
+            f"The base is {head} (`git fetch origin {head}`); name it in the note.\n"
             f"Output: write the note as design.md in a directory of your own and run `bash "
             f"tools/audit/seat/bus.sh push-design {topic} <design.md>`, which pushes "
             f"refs/heads/design/{topic}; that push is the return signal, and the design/{topic} tip "
@@ -381,10 +424,9 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
                f"on top of design/{topic}, and do not restart." if verdict else ""))
     elif role == "design-reviewer":
         body = (
-            "Role: read dev/governance/roles/design-review.md from main, and follow it exactly. "
             f"Review the design at refs/heads/design/{topic}, SHA {design}: "
             f"`git fetch origin {design}` and open a detached worktree there. The base the note names "
-            f"is judged against {head}. Rerun nothing; there is no code.\n"
+            f"is judged against {head}.\n"
             f"Output: write verdict.md, whose first line is exactly `Design review: approve {design}` or "
             f"`Design review: revise {design} <class>` (the class is lower-case letters and dashes), "
             f"and run `bash tools/audit/seat/bus.sh push-design-verdict {topic} <verdict.md>`, which "
@@ -397,19 +439,15 @@ def _prompt(role: str, repo: str, pr: str, head: str, topic: str, nonce: str, br
             + (round_context(topic, design, verdict) if verdict else ""))
     else:
         body = (
-            "Role: a read-only probe. Measure what the brief below asks against the tree at "
-            f"{head} (`git fetch origin {head}`); change no tracked file and send no code to any ref.\n"
+            "Measure what the brief below asks against the tree at "
+            f"{head} (`git fetch origin {head}`).\n"
             f"Output: write your result as a body file and run `bash tools/audit/seat/body_push.sh "
             f"{topic} <result.md>`, which pushes refs/heads/handoff-body/{topic}; that push is the "
             "return signal. A return push carries only your own result tokens. Your stop channel: a stop (a "
             "refusal, a hook, a setup REFUSE, an environment failure, a question) writes that body holding the "
             "refusing command and its last lines, and pushes it the same way.")
-    if role in OWED_REDS_ROLES:
-        body += "\n" + OWED_REDS_LINE
     refs = f"your return refs and refs/heads/{WIP_NS}/{topic} and refs/heads/{WIP_NS}/{topic}-body" if role == "fixer" else "your return refs"
-    tail = (f"Never write to any branch except {refs}. Never work around a hook or a refusal; "
-            f"{STOP_CHANNEL}.")
-    text = "\n".join([first, setup, body, tail, FRUGAL_LINE]) + "\n"
+    text = _role_block(role) + "\n".join([first, body, f"Never write to any branch except {refs}."]) + "\n"
     if brief:
         text += "\nBrief (snapshotted when this payload was rendered):\n" + brief.rstrip("\n") + "\n"
     return text
@@ -420,8 +458,8 @@ def render(role: str, head: str, *, env_id: str, model: str, repo: str, pr: str
            design: str = "", pin: str = "", reviewed_head: str = "", verdict: tuple = (),
            group: str = "") -> dict:
     """The payload; with `publish_ref`, its event is the stub naming PROMPT.md at commit
-    `pin` of that ref (`publish_seat`). The event's first line, the stub's or the whole
-    prompt's, ends with the seat key (`token_ledger.header`: `group`, the role, the model,
+    `pin` of that ref (`publish_seat`). Either opens with the role's block (`_role_block`), and
+    the seat line after SEAT_MARKER, the stub's or the whole prompt's, ends with the seat key (`token_ledger.header`: `group`, the role, the model,
     the seat's dispatch name), which the token ledger keys the seat's usage by: every cloud
     seat is fired with a `render` event, so no cloud dispatch path writes an unkeyed one."""
     if role not in ROLES:
@@ -450,14 +488,15 @@ def render(role: str, head: str, *, env_id: str, model: str, repo: str, pr: str
         raise Refusal("a published seat's stub needs the 40-hex commit holding its PROMPT.md")
     text = (_pointer(role, repo, pr, head, topic, nonce, publish_ref, pin) if publish_ref
             else _prompt(role, repo, pr, head, topic, nonce, brief, design, reviewed_head, verdict))
-    # The key ends the first line of the event, stub or whole prompt alike: the event is the
+    # The key ends the seat line, the first after SEAT_MARKER, of the event, stub or whole prompt alike: the event is the
     # seat's first user message, the one line token_ledger.read_transcript reads it from.
     try:
         key = token_ledger.header(group=group, role=role, model=model, seat=f"{role}-{topic or 'rev-' + pr}")
     except token_ledger.Refusal as e:
         raise Refusal(str(e))
-    first, _, rest = text.partition("\n")  # the first line's end: line 2 stays the setup line
-    text = f"{first} {key}\n{rest}"
+    block, rest = text[:len(text) - len(seat_text(text))], seat_text(text)
+    first, _, rest = rest.partition("\n")  # the seat line's end: the block above it stays byte-identical
+    text = f"{block}{first} {key}\n{rest}"
     payload = {"job_config": {"ccr": {
         "environment_id": env_id,
         "session_context": {
@@ -689,12 +728,14 @@ def dispatch_ref(role: str, topic: str, pr: str) -> str:
 
 
 def publish_seat(repo_dir: str, ref: str, role: str, head: str, **args) -> dict:
-    """Publish the seat's whole prompt as PROMPT.md on `ref`, then the payload firing it
-    on top; return that payload, whose event is the stub pinning the prompt's commit.
+    """Publish the seat's own text (`seat_text`: the prompt below SEAT_MARKER, its first
+    line the keyed seat line `cloud_relay.sh` reads) as PROMPT.md on `ref`, then the payload
+    firing it on top; return that payload, whose event is the stub pinning the prompt's
+    commit and carrying the role's block, so the stub and PROMPT.md are the whole prompt.
     The prompt renders first, so every `render` refusal, the host-path one on the
     published PROMPT.md included, pushes nothing; the stub adds only a ref, which
     `_tip` judges before its first read."""
-    prompt = render(role, head, **args)["job_config"]["ccr"]["events"][0]["data"]["message"]["content"]
+    prompt = seat_text(render(role, head, **args)["job_config"]["ccr"]["events"][0]["data"]["message"]["content"])
     payload = render(role, head, **args, publish_ref=ref, pin=_snapshot(repo_dir, ref, prompt))
     _publish(repo_dir, ref, {"PAYLOAD.json": json.dumps(payload), "PROMPT.md": prompt})
     return payload
@@ -1232,6 +1273,10 @@ def _group_checks(check) -> None:
             git(work, "fetch", "-q", str(origin), "refs/heads/" + line)
             return git(work, "show", "FETCH_HEAD:" + name)
 
+        def whole(line):  # the prompt a published seat reads: its stub's block, then PROMPT.md
+            stub = json.loads(fetched(line, "PAYLOAD.json"))["job_config"]["ccr"]["events"][0]["data"]["message"]["content"]
+            return stub[:len(stub) - len(seat_text(stub))] + fetched(line, "PROMPT.md")
+
         line = dispatch()
         check("a group dispatch prints one short line, the ref name",
               line == "dispatch/fixer-r10-x" and "\n" not in line and " " not in line)
@@ -1262,7 +1307,7 @@ def _group_checks(check) -> None:
         check("a design reviewer with no design/<group> to review is refused, for that reason",
               reason("R10-BIG", "design-reviewer") == "no design/r10-big on origin to review")
         ref = dispatch("R10-BIG", "designer")
-        dtext = fetched(ref, "PROMPT.md")
+        dtext = whole(ref)
         check("a designer's ref is dispatch/designer-<group>, pins the base SHA and names its contract",
               ref == "dispatch/designer-r10-big" and tip in dtext
               and "dev/governance/roles/designer.md" in dtext)
@@ -1274,7 +1319,7 @@ def _group_checks(check) -> None:
               "design-verdict/" not in dtext)
         git(work, "push", "-q", "origin", f"{tip}:refs/heads/design/r10-big")
         rref = dispatch("R10-BIG", "design-reviewer")
-        rtext = fetched(rref, "PROMPT.md")
+        rtext = whole(rref)
         check("a design reviewer pins the design tip and the base, names its contract and its one ref",
               rref == "dispatch/design-reviewer-r10-big" and f"Design review: approve {tip}" in rtext
               and tip in rtext and "dev/governance/roles/design-review.md" in rtext
@@ -1370,15 +1415,18 @@ def _group_checks(check) -> None:
               pin and f"of {line} (`git fetch origin {pin} && git show {pin}:PROMPT.md`)" in ptr
               and "FETCH_HEAD" not in ptr and git(work, "show", f"{pin}:PROMPT.md") == msg
               and git(work, "rev-parse", "FETCH_HEAD^").strip() == pin)
-        check("the stub keeps the seat line and the footer ban inline; PROMPT.md is the whole prompt",
-              ptr.startswith("CLOUD FIXER seat for owner/name, topic r10-x, at head " + tip + ".")
-              and FOOTER_BAN in ptr and msg.startswith("CLOUD FIXER") and msg not in ptr)
-        check("the stub payload is far smaller than the prompt: under 1 KB whole less its seat key, the brief absent, "
+        check("the stub opens with the fixer's block (the footer ban in it) and then the seat line; PROMPT.md is the "
+              "seat's own text, opening with the same seat line (cloud_relay.sh reads its first line)",
+              ptr.startswith(_role_block("fixer")) and FOOTER_BAN in ptr
+              and seat_text(ptr).startswith("CLOUD FIXER seat for owner/name, topic r10-x, at head " + tip + ".")
+              and msg.startswith("CLOUD FIXER seat for owner/name, topic r10-x") and msg not in ptr)
+        check("the stub's own text is far smaller than the prompt: under 1 KB less its seat key, the brief absent, "
               "the SHA present",
-              len(fetched(line, "PAYLOAD.json")) - len(" " + (token_ledger.HEADER.search(ptr) or re.search("$", ptr)).group(0))
+              len(seat_text(ptr)) - len(" " + (token_ledger.HEADER.search(ptr) or re.search("$", ptr)).group(0))
               < 1024 < len(msg) and "Fix the thing" not in ptr and pin in ptr)
-        check("without --publish the flag path is unchanged: the whole prompt in its event, nothing published",
-              rc0 == 0 and content(plain.getvalue()) == msg)
+        check("without --publish the flag path is unchanged: the whole prompt in its event, nothing published; it is "
+              "the stub's block and PROMPT.md, byte for byte (R11-PROMPT-CACHE)",
+              rc0 == 0 and content(plain.getvalue()) == _role_block("fixer") + msg)
         check("the roster brief is inlined and the roster tip is the head",
               "Fix the thing in tools/x.py." in msg and tip in msg)
         check("a group with no carry, consumer or enumeration renders its brief and `After:` alone (the null control)",
@@ -1386,13 +1434,13 @@ def _group_checks(check) -> None:
                                                               "Legacy.\n\nAfter: none\n"))
         # CARRY 4 (tvofi 2026-11-01 card 2): the live consumers and the class enumeration, generated.
         ptext = fetched(dispatch("R10-PROD"), "PROMPT.md")
-        pkey = token_ledger.parse_header(ptext.splitlines()[0])
+        pkey = token_ledger.parse_header(ptext.splitlines()[0])  # PROMPT.md is the seat text: line 1 is the seat line
         pstub = content(fetched("dispatch/fixer-r10-prod", "PAYLOAD.json"))
         check("a group seat's prompt keys it, on its first line, by group, role, model and dispatch name, and its "
               "stub, the seat's first user message, ends its first line with the same key (R11-PRE-TOKEN-LEDGER; "
               "review/3898: the stub carried none)",
               pkey is not None and (pkey["group"], pkey["role"], pkey["seat"]) == ("R10-PROD", "fixer", "fixer-r10-prod")
-              and token_ledger.parse_header(pstub.splitlines()[0]) == pkey)
+              and token_ledger.parse_header(seat_text(pstub).splitlines()[0]) == pkey)
         check("a fixer's brief lists the live consumers (after-edged and file-sharing) as the only valid Carry targets, not the done one",
               "Valid `Carry:` targets (live consumers of R10-PROD: groups after it or sharing its files): R10-CONS, R10-SHARE\n" in ptext
               and "R10-DONEC" not in ptext.split("Valid `Carry:` targets")[1])
@@ -2063,9 +2111,49 @@ def self_test() -> int:
           and "role_pack.py" not in prompts["probe"])
     check("the fixer reads its role file, not CLAUDE.md, which the harness already loaded",
           "dev/governance/roles/fixer.md" in prompts["fixer"] and "CLAUDE.md" not in prompts["fixer"])
-    check("every role's prompt ends its first line with its seat key: the role, the model, the dispatch name",
-          all(token_ledger.parse_header(t.splitlines()[0]) == {"group": "-", "role": r, "dimension": "-", "model": "m-1",
+    check("every role's prompt ends its seat line, the first after the marker, with its seat key: the role, the "
+          "model, the dispatch name",
+          all(token_ledger.parse_header(seat_text(t).splitlines()[0]) == {"group": "-", "role": r, "dimension": "-", "model": "m-1",
                                                                  "seat": f"{r}-t-1"} for r, t in prompts.items()))
+    # R11-PROMPT-CACHE: two seats of one role share the event's bytes up to and including the
+    # marker line and differ only after it, whatever the seat inputs; a role-constant edit
+    # moves that prefix for every seat of its role and for no other role (the null control).
+    def seats(role: str) -> list:
+        a = dict(env_id="env_x", model="m-1", repo="owner/name", pr="7", topic="t-1", nonce="abc123", brief="One.\n",
+                 design=head)
+        b = dict(env_id="env_y", model="m-2", repo="other/repo", pr="" if role != "reviewer" else "81",
+                 topic="u-2", nonce="def456", brief="Two.\n", design="f" * 40, group="G-2")
+        h2 = "fedcba9876543210" * 2 + "fedcba98"
+        ev = lambda h, kw, **x: render(role, h, **kw, **x)["job_config"]["ccr"]["events"][0]["data"]["message"]["content"]
+        return [(ev(head, a), ev(h2, b)), (ev(head, a, publish_ref="dispatch/x-1", pin=head),
+                                           ev(h2, b, publish_ref="dispatch/y-2", pin=h2))]
+
+    def shared(x: str, y: str) -> int:
+        return next((i for i, (c, d) in enumerate(zip(x, y)) if c != d), min(len(x), len(y)))
+
+    def block_end(t: str) -> int:  # 0 where the marker is missing, which the checks below then fail on
+        at = t.find("\n" + SEAT_MARKER + "\n")
+        return at + len(SEAT_MARKER) + 2 if at >= 0 else 0
+    pairs = {r: seats(r) for r in ROLES}
+    check("two seats of one role, every role, whole prompt and stub alike, share every byte up to and including "
+          "the marker line, and first differ in the seat line right after it (R11-PROMPT-CACHE)",
+          all(x[:block_end(x)] == y[:block_end(y)] == _role_block(r)
+              and block_end(x) <= shared(x, y) < x.index("\n", block_end(x))
+              for r, ps in pairs.items() for x, y in ps))
+    check("and the five roles' blocks are five distinct texts, each with the marker line once, last",
+          len({_role_block(r) for r in ROLES}) == len(ROLES)
+          and all(_role_block(r).count(SEAT_MARKER) == 1 and _role_block(r).endswith(SEAT_MARKER + "\n") for r in ROLES))
+    moved = {}
+    for r in ROLES:
+        kept = ROLE_READ[r]
+        ROLE_READ[r] = kept + " (edited)"
+        try:
+            moved[r] = {q: [shared(x, x0) < block_end(x0) for (x, _), (x0, _) in zip(seats(q), pairs[q])] for q in ROLES}
+        finally:
+            ROLE_READ[r] = kept
+    check("null control: a role-constant edit (its ROLE_READ line) moves the prefix before the marker of every seat "
+          "of that role, whole prompt and stub, and of no other role's",
+          all(moved[r][q] == [q == r, q == r] for r in ROLES for q in ROLES))
     gen = "Part 1 of 2: build carries 0-4; the others are later parts dispatched at this part's handoff; answer none of them"
     check("a hand brief re-dispatching a split part inherits the part line its ref's prompt held (R11-PRE-TOOLCHAIN-PIN "
           "repair a546de28d0), once",
@@ -2207,13 +2295,16 @@ def self_test() -> int:
         pin = "fedcba9876543210" * 2 + "fedcba98"
         ptr = render(role, head, **base, **a, publish_ref=ref, pin=pin)["job_config"]["ccr"]["events"][0][
             "data"]["message"]["content"]
-        check(f"a published {role}'s event is a stub: the seat line, the footer ban and PROMPT.md at the pinned SHA",
-              ptr.startswith(_seat_line(role, "owner/name", a["pr"], head, a["topic"], a["nonce"]))
+        check(f"a published {role}'s event is a stub: the role's block (the footer ban in it), the seat line and "
+              "PROMPT.md at the pinned SHA",
+              ptr.startswith(_role_block(role))
+              and seat_text(ptr).startswith(_seat_line(role, "owner/name", a["pr"], head, a["topic"], a["nonce"]))
               and f"git fetch origin {pin} && git show {pin}:PROMPT.md" in ptr and f"of {ref} " in ptr
               and sum(FOOTER_BAN in x for x in ptr.splitlines()) == 1 and len(ptr) < len(prompts[role]))
         whole = render(role, head, **base, **a)["job_config"]["ccr"]["events"][0]["data"]["message"]["content"]
-        check(f"a published {role}'s stub ends its first line with the seat key its whole prompt carries",
-              token_ledger.parse_header(ptr.splitlines()[0]) == token_ledger.parse_header(whole.splitlines()[0])
+        check(f"a published {role}'s stub ends its seat line with the seat key its whole prompt carries there",
+              token_ledger.parse_header(seat_text(ptr).splitlines()[0])
+              == token_ledger.parse_header(seat_text(whole).splitlines()[0])
               is not None)
         check(f"a published {role} with no 40-hex pin is refused", refused(role, publish_ref=ref, pin="")
               and refused(role, publish_ref=ref, pin=ref) and not refused(role, publish_ref=ref, pin=pin))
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
diff --git a/tools/audit/seat/instruments/churn_guard.py.md b/tools/audit/seat/instruments/churn_guard.py.md
index a72269bb92..f321ed4bfd 100644
--- a/tools/audit/seat/instruments/churn_guard.py.md
+++ b/tools/audit/seat/instruments/churn_guard.py.md
@@ -32,7 +32,7 @@
   hold, is RANK_TOP here and not cp-hotfix there, and the guard follows
   `dispatch_rank` (the gate's definition). Exit 2 with exactly one `churn:
   UNREADABLE <what>` line, no memory written, on any failed read (`owed-reds` rc
-  2 included: RR is never silently 0). Limits: H72 counts only commits that
+  2 included: RR is never silently 0). A gh read refused for its rate limit (a 429, or a 403 naming one: `gh_read.refusal_wait`, its reset from the response or the free `rate_limit`, 60 s for a secondary limit) ends the pass at that read with the same one line, `<what>: rate limited, no read before <UTC>`, and writes only `not_before` into the memory; each pass before it prints `churn: UNREADABLE held: rate limited, no read before <UTC>` and makes no read (R11-CI-RATE-BUDGET-P2). No caller loops in-process, so nothing sleeps: the beat row's next 900 s pass is the retry. Limits: H72 counts only commits that
   survive on the live head, so a force-push that rewrites history lowers it (the
   activity API counts pushes exactly, #4067 12 there against 14 at 600 s, but
   cannot replay and costs a read per pull request); the exposed CHURN-CP set is
diff --git a/tools/audit/seat/instruments/cloud_dispatch.py.md b/tools/audit/seat/instruments/cloud_dispatch.py.md
index ace6a9f087..b6c6c82c5e 100644
--- a/tools/audit/seat/instruments/cloud_dispatch.py.md
+++ b/tools/audit/seat/instruments/cloud_dispatch.py.md
@@ -24,9 +24,10 @@
   (fast-forwarded, an identical tree adds nothing, a render refusal pushes
   nothing) and prints that ref name, the one line a standing trigger is fired
   with. A published payload's event is a stub, not the prompt (the runner
-  echoes the event into the orchestrator): the seat line and the footer ban
-  inline, and PROMPT.md at the commit that holds it, pinned by SHA and never
-  by the moving ref (PROMPT.md is committed alone, PAYLOAD.json on top);
+  echoes the event into the orchestrator): the role's block, then the seat line,
+  and PROMPT.md at the commit that holds it, pinned by SHA and never
+  by the moving ref (PROMPT.md is committed alone, PAYLOAD.json on top; it holds
+  the seat's own text below the marker, its first line the keyed seat line);
   `--publish`
   on the flag path publishes to `dispatch/<role>-<topic>`, else
   `dispatch/<role>-rev-<PR>`, the same way; `dev/audit/harnesses/r10_flow_dispatch_mutants.py`
@@ -74,6 +75,24 @@
   Until a session's setup script writes the profile that sets nothing a caller
   set, a cloud seat runs `tests/entities.py` with `env -u BASH_ENV`.
 
+The prompt cache (R11-PROMPT-CACHE, tvofi 2026-12-09): a cached prefix is shared
+only while the request text is byte-identical from its start, so every event, whole
+prompt or stub, opens with `_role_block(role)`, which reads no seat input: the
+footer ban, the setup line with the seat identity and the `role_pack.py` pack read
+first, the role file, the role's standing lines, then the `SEAT_MARKER` line; the
+seat line with its key, PR, head, nonce, topic and the brief or its pointer follow.
+Two seats of one role whose checkouts are at one main sha therefore share the event
+and the pack they render. `--self-test` checks that two seats of every role share
+every byte through the marker and first differ in the seat line, and that editing
+one role's constant line moves the prefix of every seat of that role and of no other.
+`dev/audit/harnesses/r11_prompt_cache_prefix.py --tree <checkout>` prints the shared
+prefix of two reviewers and two fixers at any revision. **A fire batch goes out
+within the cache lifetime of its first fire**: the seats of one role are fired back to
+back, all within 5 min of the first (the cache lifetime `WAIT_LINE` stays under), so
+each later seat reads the block and the pack from the cache the first fire wrote; the
+pacer admits `FIRES_PER_WINDOW` fires at once and so never spreads a batch, and a
+batch larger than that is held by the pacer and starts a new cache lifetime.
+
 Design roles (decision 0014): `--role designer` and `--role design-reviewer`
 take the roster group id as the topic (`dispatch/designer-<group>`,
 `dispatch/design-reviewer-<group>`); only L and XL groups are accepted. The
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
diff --git a/tools/audit/seat/instruments/token_ledger.py.md b/tools/audit/seat/instruments/token_ledger.py.md
index 1dfa3b1b37..bb90cd59c9 100644
--- a/tools/audit/seat/instruments/token_ledger.py.md
+++ b/tools/audit/seat/instruments/token_ledger.py.md
@@ -4,8 +4,9 @@
   of every seat, apart, keyed by group, role, dimension, model and seat
   (R11-PRE-TOKEN-LEDGER; the process convergence audit d5d7ff81, section 6 row
   a4). Its rules and null controls are the script's docstring; the commands are:
-  - **The key a dispatch writes** (`cloud_dispatch.render` ends the first line of
-    every cloud event with it, the published stub included; a local spawn writes
+  - **The key a dispatch writes** (`cloud_dispatch.render` ends the seat line, the
+    first after the role's constant block and its `SEAT_MARKER` line, of every cloud
+    event with it, the published stub included; a local spawn writes
     it as its brief's first line, which no rule checks, so an unkeyed spawn's row
     is `seat=-` and `check_scopes.py --round` prints its refusal unread):
 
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
diff --git a/tools/audit/seat/scorecard.py b/tools/audit/seat/scorecard.py
index 9734385d6d..058dfd150c 100644
--- a/tools/audit/seat/scorecard.py
+++ b/tools/audit/seat/scorecard.py
@@ -27,6 +27,14 @@ THE LINES (rule, then the null control the self-test holds it to):
            counts green here and red in A_run.
   A_run    share of the same runs whose run conclusion is success.
            NULL: the same run counts red.
+  A_prod   share of the same runs whose PRODUCT verdict is green, and A_mach of those whose
+  A_mach   MACHINERY is: `tools/ci/gate.py` `status`, loaded by path, over the run's cached
+           listing, each job at its latest attempt, under the push class (R11-CARRY-TOOLCHAIN
+           part B). A run concluded success is green in both without a listing (the shortcut
+           equals the function on its listing, a skipped instrument-self-tests included); a run
+           with no listing, or whose verdict is unread, is `unread`, reported and not guessed.
+           NULL: a success window prints 100% in both; a run red only in a machinery job
+           counts green in A_prod and red in A_mach.
   Y_rev    over the last 50 pull requests by first verdict (the earliest verdict by `t`,
            whatever the order of verdicts.json): share whose first verdict is `merge`.
            NULL: a bus of merge verdicts only prints 100%.
@@ -74,6 +82,7 @@ import argparse
 import ast
 import collections
 import csv
+import importlib.util
 import io
 import json
 import re
@@ -86,6 +95,9 @@ sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I drops the script'
 import round_metrics  # noqa: E402
 
 WINDOW_RUNS = 20
+#: The one rule splitting a run's jobs into PRODUCT and MACHINERY (tools/ci is no package).
+GATE_PY = Path(__file__).resolve().parent.parent.parent / "ci" / "gate.py"  # never raises in a temp copy
+GREEN, UNREAD = "green", "unread"  # gate.py's own words, which `status` returns
 WINDOW_PRS = 50
 WINDOW_MERGES = 50
 WINDOW_CANCEL = 50
@@ -112,8 +124,13 @@ def load_family(text: str) -> list:
     return ast.literal_eval(text[i:j].split("=", 1)[1].strip())
 
 
-def line_a(runs: list, gate: dict) -> list[str]:
-    ok = [r for r in sorted(runs, key=lambda r: r["t"]) if r["c"] in ("success", "failure")][-WINDOW_RUNS:]
+def concluded(runs: list) -> list:
+    """A's window: the last WINDOW_RUNS main runs concluded success or failure, oldest first."""
+    return [r for r in sorted(runs, key=lambda r: r["t"]) if r["c"] in ("success", "failure")][-WINDOW_RUNS:]
+
+
+def line_a(ok: list, gate: dict) -> list[str]:
+    """A_gate and A_run over A's window `ok` (`concluded`)."""
     if not ok:
         return ["A_gate  unread (no concluded main run)", "A_run   unread (no concluded main run)"]
     g = collections.Counter("success" if r["c"] == "success" else gate.get(r["id"], "unread") for r in ok)
@@ -124,6 +141,49 @@ def line_a(runs: list, gate: dict) -> list[str]:
             f"A_run   {run_ok}/{len(ok)} = {pct(run_ok, len(ok))}"]
 
 
+def load_gate(path: Path = GATE_PY):
+    """`tools/ci/gate.py` loaded by path, or None when it does not load (its pair lines print unread)."""
+    try:
+        spec = importlib.util.spec_from_file_location("ci_gate", path)
+        mod = importlib.util.module_from_spec(spec)
+        spec.loader.exec_module(mod)
+    except (OSError, ImportError, SyntaxError, AttributeError):  # AttributeError: no spec for the path
+        return None
+    return mod
+
+
+def latest_jobs(doc: dict) -> dict:
+    """A cached listing (every attempt) as `status`'s input: each job name at its latest attempt,
+    (status, conclusion). The cache keeps no status: a job with no conclusion is unfinished."""
+    best = {j["name"]: j for j in sorted(doc["jobs"], key=lambda j: j.get("run_attempt") or 0)}  # the latest wins
+    return {n: ("completed" if j.get("conclusion") else "in_progress", j.get("conclusion")) for n, j in best.items()}
+
+
+def run_pairs(d: Path, status) -> dict:
+    """Run id -> (PRODUCT, MACHINERY) of its cached listing; runs.json holds main's push runs."""
+    out: dict = {}
+    for f in sorted((d / "jobs").glob("jobs_*.json")) if (d / "jobs").is_dir() else []:
+        try:
+            out[int(f.stem.split("_")[1])] = status(latest_jobs(json.loads(f.read_text())), "push")
+        except (OSError, TypeError, KeyError, IndexError, ValueError):
+            continue
+    return out
+
+
+def line_prod(ok: list, pairs: dict | None) -> list[str]:
+    """A_prod and A_mach over A's window `ok` (`concluded`), from `run_pairs`' pairs (None: no gate.py)."""
+    if pairs is None or not ok:
+        why = "tools/ci/gate.py does not load" if pairs is None else "no concluded main run"
+        return [f"A_prod  unread ({why})", f"A_mach  unread ({why})"]
+    out = []
+    for i, name in enumerate(("A_prod", "A_mach")):
+        v = collections.Counter(GREEN if r["c"] == "success" else pairs.get(r["id"], (UNREAD, UNREAD))[i] for r in ok)
+        read = len(ok) - v[UNREAD]
+        out.append(f"{name}  {v[GREEN]}/{read} read = {pct(v[GREEN], read)}  (unread {v[UNREAD]} of {len(ok)})"
+                   if read else f"{name}  0/0 read  (unread {v[UNREAD]} of {len(ok)})")
+    return out
+
+
 def line_review(verdicts: list, fam: list | None) -> list[str]:
     first: dict = {}
     for v in sorted(verdicts, key=lambda v: v["t"]):  # the first verdict is the earliest by t, whatever the file order
@@ -248,7 +308,8 @@ def rd(path: Path):
         return None
 
 
-def report(d: Path, train_log: Path, repo: Path | None, record: Path | None, run=sh_out, now: float | None = None) -> list[str]:
+def report(d: Path, train_log: Path, repo: Path | None, record: Path | None, run=sh_out, now: float | None = None,
+           gate_py: Path = GATE_PY) -> list[str]:
     out: list[str] = []
     now = time.time() if now is None else now
 
@@ -261,7 +322,11 @@ def report(d: Path, train_log: Path, repo: Path | None, record: Path | None, run
 
     runs = load("runs.json")
     gate = round_metrics.gate_conclusions(d)
-    out += line_a(runs, gate) if runs else ["A_gate  unread (runs.json)", "A_run   unread (runs.json)"]
+    ok = concluded(runs) if runs else None
+    out += line_a(ok, gate) if runs else ["A_gate  unread (runs.json)", "A_run   unread (runs.json)"]
+    ci = load_gate(gate_py)
+    out += (line_prod(ok, run_pairs(d, ci.status) if ci else None) if runs
+            else ["A_prod  unread (runs.json)", "A_mach  unread (runs.json)"])
     v = load("verdicts.json")
     ytxt = rd(d.parent / "study" / "work" / "yield.py")
     try:
@@ -294,7 +359,7 @@ def line_round(d: Path, repo: Path | None, now: float) -> list[str]:
 def main(argv: list[str]) -> int:
     if argv[:1] == ["--self-test"]:
         import scorecard_selftest
-        return scorecard_selftest.run(Path(__file__), mutants="--no-mutants" not in argv)
+        return scorecard_selftest.run(Path(__file__), GATE_PY, mutants="--no-mutants" not in argv)
     ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
     ap.add_argument("cmd", choices=["report"])
     ap.add_argument("--dir", required=True, type=Path)
diff --git a/tools/audit/seat/scorecard_selftest.py b/tools/audit/seat/scorecard_selftest.py
index 5c6abf5e86..8856b2227f 100644
--- a/tools/audit/seat/scorecard_selftest.py
+++ b/tools/audit/seat/scorecard_selftest.py
@@ -37,21 +37,54 @@ FAM = [("carry-bookkeeping", r"carry"), ("code", r"code")]
 TRAIN_CLEAN = "BATCH #1001 #1002\nMERGED #1001\nMERGED #1002\n"
 
 
-def cases(sc) -> dict[str, bool]:
+def cases(sc, gate_py: Path) -> dict[str, bool]:
     r: dict[str, bool] = {}
     # A_gate / A_run
     rs = runs([("success", 1)] * 4 + [("failure", 5)])
-    ag, ar = sc.line_a(rs, {5: "success"})  # only a non-gate job failed
+    ag, ar = sc.line_a(sc.concluded(rs), {5: "success"})  # only a non-gate job failed
     r["A_gate null: a run failing only outside the gate job counts green"] = "5/5 read = 100%" in ag
     r["A_run null: the same run counts red"] = ar.startswith("A_run   4/5 = 80%")
-    ag, _ = sc.line_a(rs, {5: "failure"})
+    ag, _ = sc.line_a(sc.concluded(rs), {5: "failure"})
     r["A_gate planted: a run whose gate job failed counts red"] = "4/5 read = 80%" in ag
-    ag, _ = sc.line_a(rs, {})
+    ag, _ = sc.line_a(sc.concluded(rs), {})
     r["A_gate: a failed run with no job listing is unread, not guessed"] = "4/4 read = 100%" in ag and "unread 1 of 5" in ag
-    ag, ar = sc.line_a(runs([("cancelled", 9)] + [("success", 1)] * 2), {})
+    ag, ar = sc.line_a(sc.concluded(runs([("cancelled", 9)] + [("success", 1)] * 2)), {})
     r["A_*: a cancelled run is not a concluded run"] = "2/2" in ag and "2/2" in ar
-    ag, ar = sc.line_a(runs([("failure", 100 + i) for i in range(5)] + [("success", i) for i in range(20)]), {})
+    ag, ar = sc.line_a(sc.concluded(runs([("failure", 100 + i) for i in range(5)] + [("success", i) for i in range(20)])), {})
     r["A_*: only the last 20 concluded runs are read"] = "20/20 read = 100%" in ag and "20/20 = 100%" in ar
+    # A_prod / A_mach: gate.py's `status` per cached run (R11-CARRY-TOOLCHAIN part B)
+    pr, ma = sc.line_prod(sc.concluded(rs), {5: ("green", "red")})  # a run red only in machinery
+    r["A_prod planted: a run red only in machinery counts green in A_prod"] = "5/5 read = 100%" in pr
+    r["A_mach planted: the same run counts red in A_mach"] = ma.startswith("A_mach  4/5 read = 80%")
+    pr, ma = sc.line_prod(sc.concluded(rs), {5: ("red", "green")})
+    r["A_prod planted: a run red in a product job counts red, and green in A_mach"] = \
+        pr.startswith("A_prod  4/5 read = 80%") and ma.startswith("A_mach  5/5 read = 100%")
+    pr, ma = sc.line_prod(sc.concluded(runs([("success", i) for i in range(25)])), {})
+    r["A_prod, A_mach null: a success window prints 100% with no listing"] = \
+        pr.startswith("A_prod  20/20 read = 100%") and ma.startswith("A_mach  20/20 read = 100%")
+    pr, ma = sc.line_prod(sc.concluded(rs), {})
+    r["A_prod: a failed run with no job listing is unread, not guessed"] = "4/4 read" in pr and "unread 1 of 5" in pr and "unread 1 of 5" in ma
+    r["A_prod: no gate.py, every pair line unread"] = all("unread (tools/ci/gate.py" in x for x in sc.line_prod(sc.concluded(rs), None))
+    r["A_prod: no concluded run, every pair line unread"] = all("unread (no concluded main run)" in x for x in sc.line_prod([], {}))
+    ci = sc.load_gate(gate_py)
+    if ci is None:
+        r["A_prod: tools/ci/gate.py loads by path"] = False
+    else:
+        full = [{"name": n, "conclusion": "success", "run_attempt": 1} for n in (*ci.REQUIRED["push"], *ci.MACHINERY_JOBS)]
+        skip = [dict(j, conclusion="skipped") if j["name"] == "governance / instrument-self-tests" else j for j in full]
+        r["[dr11] a success run with a skipped instrument-self-tests: the shortcut equals the function"] = \
+            ci.status(sc.latest_jobs({"jobs": skip}), "push") == ("green", "green")
+        r["[dr11] null: a skipped required product job reads red, never not-applicable"] = \
+            ci.status(sc.latest_jobs({"jobs": [dict(j, conclusion="skipped") if j["name"] == "tests / typing" else j
+                                               for j in full]}), "push")[0] == "red"
+        rerun = full + [{"name": "tests / typing", "conclusion": "failure", "run_attempt": 0}]
+        r["A_prod: a job is read at its latest attempt"] = ci.status(sc.latest_jobs({"jobs": rerun}), "push") == ("green", "green")
+        r["A_prod null: the same job red at its latest attempt reads red"] = \
+            ci.status(sc.latest_jobs({"jobs": [dict(j, run_attempt=2) for j in rerun if j["conclusion"] == "failure"] + full}),
+                      "push")[0] == "red"
+        r["A_prod: a cached job with no conclusion is unfinished, so unread"] = \
+            ci.status(sc.latest_jobs({"jobs": [dict(j, conclusion=None) if j["name"] == "tests / typing" else j
+                                               for j in full]}), "push")[0] == "unread"
     # Y_rev / M_first
     bus = verdicts([(i, "merge", "none") for i in range(60)])
     y, m = sc.line_review(bus, FAM)
@@ -145,10 +178,14 @@ def cases(sc) -> dict[str, bool]:
         (Path(td) / "study" / "work" / "yield.py").write_text(f"FAMILY = {FAM!r}\ndef fam(c):\n    pass\n")
         (Path(td) / "train.log").write_text(TRAIN_CLEAN)
         (Path(td) / "sweep.txt").write_text("dispatch recycle\n")
-        out = sc.report(d, Path(td) / "train.log", None, Path(td) / "sweep.txt")
-        r["report: ten lines' worth over a planted state dir (S unread without a checkout)"] = \
-            len(out) == 10 and not any("unread (" in x for x in out if x[:2] not in ("S ", "R ")) and out[0].startswith("A_gate  5/5")
+        out = sc.report(d, Path(td) / "train.log", None, Path(td) / "sweep.txt", gate_py=gate_py)
+        r["report: twelve lines' worth over a planted state dir (S unread without a checkout)"] = \
+            len(out) == 12 and not any("unread (" in x for x in out if x[:2] not in ("S ", "R ")) and out[0].startswith("A_gate  5/5")
         r["report: A_gate reads the job named gate, not the last job listed"] = out[0].startswith("A_gate  5/5 read = 100%") and out[1].startswith("A_run   4/5")
+        r["report: A_prod and A_mach read the cached listing through gate.py's status"] = \
+            out[2].startswith("A_prod  4/4 read = 100%  (unread 1 of 5") and out[3].startswith("A_mach  4/5 read = 80%")
+        r["report null: a gate.py that does not load prints the pair lines unread"] = \
+            all("unread (tools/ci/gate.py" in x for x in sc.report(d, Path(td) / "train.log", None, None, gate_py=Path(td) / "no.py")[2:4])
         r["report: K reads the sweep record it is given"] = "K 1 " in out[-2] and "K unread" not in out[-2]
         r["report: without a checkout the round lines are one unread R line"] = out[-1].startswith("R       unread (")
         empty = sc.report(Path(td) / "none", Path(td) / "none.log", None, None)
@@ -161,6 +198,12 @@ def cases(sc) -> dict[str, bool]:
 MUTANTS = {
     "A_gate reads the run conclusion": ('"success" if r["c"] == "success" else gate.get(r["id"], "unread")', 'r["c"]', "A_gate null"),
     "A_gate window": ("WINDOW_RUNS = 20", "WINDOW_RUNS = 21", "only the last 20"),
+    "A_prod reads MACHINERY": ("enumerate((\"A_prod\", \"A_mach\"))", "zip((1, 0), (\"A_prod\", \"A_mach\"))",
+                               "A_prod planted: a run red only"),
+    "A_prod shortcut off": ('GREEN if r["c"] == "success" else', 'GREEN if False else', "A_prod, A_mach null"),
+    "A_prod unread guessed": ('pairs.get(r["id"], (UNREAD, UNREAD))[i]', 'pairs.get(r["id"], (GREEN, GREEN))[i]', "A_prod: a failed run with no job"),
+    "latest attempt": ('key=lambda j: j.get("run_attempt") or 0)', 'key=lambda j: -(j.get("run_attempt") or 0))', "A_prod: a job is read at its latest"),
+    "no conclusion unfinished": ('"completed" if j.get("conclusion") else "in_progress"', '"completed"', "A_prod: a cached job with no conclusion"),
     "A_run counts cancelled green": ('sum(r["c"] == "success" for r in ok)', 'sum(r["c"] != "cancelled" for r in ok)', "A_run null"),
     "Y_rev not merge": ('first_merge = sum(v["kind"] == "merge"', 'first_merge = sum(v["kind"] != "merge"', "Y_rev null"),
     "Y_rev window": ("WINDOW_PRS = 50", "WINDOW_PRS = 51", "Y_rev null"),
@@ -188,7 +231,7 @@ MUTANTS = {
 }
 
 
-def run(path: Path, mutants: bool = True) -> int:
+def run(path: Path, gate_py: Path, mutants: bool = True) -> int:
     bad: list[str] = []
 
     def show(res: dict[str, bool]) -> None:
@@ -197,7 +240,7 @@ def run(path: Path, mutants: bool = True) -> int:
             if not ok:
                 bad.append(name)
 
-    show(cases(load(path)))
+    show(cases(load(path), gate_py))
     if mutants:
         src = path.read_text()
         here = Path(__file__).resolve()
@@ -210,7 +253,8 @@ def run(path: Path, mutants: bool = True) -> int:
                 (Path(td) / path.name).write_text(src.replace(old, new))
                 (Path(td) / here.name).write_text(here.read_text())
                 (Path(td) / "round_metrics.py").write_text(path.with_name("round_metrics.py").read_text())
-                p = subprocess.run([sys.executable, "-I", str(Path(td) / here.name)], capture_output=True, text=True, timeout=120)
+                p = subprocess.run([sys.executable, "-I", str(Path(td) / here.name), str(gate_py)],
+                                   capture_output=True, text=True, timeout=120)
             killed = p.returncode != 0 and any(ln.startswith("FAIL") and case in ln for ln in p.stdout.splitlines())
             print(("ok   " if killed else "FAIL ") + f"mutant killed: {name} (by '{case}')")
             if not killed:
@@ -219,5 +263,5 @@ def run(path: Path, mutants: bool = True) -> int:
     return 1 if bad else 0
 
 
-if __name__ == "__main__":  # a mutant copy runs its cases only
-    sys.exit(run(Path(__file__).with_name("scorecard.py"), mutants=False))
+if __name__ == "__main__":  # a mutant copy runs its cases only, given the real gate.py's path
+    sys.exit(run(Path(__file__).with_name("scorecard.py"), Path(sys.argv[1]), mutants=False))
diff --git a/tools/audit/seat/token_ledger.py b/tools/audit/seat/token_ledger.py
index c836eab0e9..8bb364e8db 100644
--- a/tools/audit/seat/token_ledger.py
+++ b/tools/audit/seat/token_ledger.py
@@ -17,8 +17,9 @@ model=M seat=S` (`header`; `-` for a field that does not apply) into the seat's
 first message, at a line's start or after a space. `collect` reads it from the
 first user message of each transcript, and from no later one. The paths that
 write it: every cloud seat is fired with a `cloud_dispatch.render` event, and
-`render` ends that event's first line with the key, the stub `publish_seat`
-fires included. Residue, by category: a local seat spawned by a host session's
+`render` ends that event's seat line, the first after cloud_dispatch.SEAT_MARKER
+(the role's constant block comes first, R11-PROMPT-CACHE), with the key, the stub
+`publish_seat` fires included. Residue, by category: a local seat spawned by a host session's
 Agent tool, whose first message the spawning session writes and no rule keys;
 its row is `seat=-`, and check_scopes --round prints its refusal unread while
 the graded window holds one (`ledger_unread`).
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
 
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index dc8712e860..8e45a3a3b5 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -12787,17 +12787,23 @@
     "tools/audit/seat/round_metrics.py",
     "tools/audit/seat/scorecard.py",
     "tools/audit/seat/scorecard_selftest.py",
-    "tools/audit/seat/topic_grammar.py"
+    "tools/audit/seat/topic_grammar.py",
+    "tools/ci/gate.py",
+    "tools/ci/ghapi.py",
+    "tools/ci/prelude.py",
+    "tools/ci/shards.py"
    ],
    "probes": [
     ".",
     "dev/governance/dimensions/D8.md",
     "tools",
     "tools/audit",
-    "tools/audit/seat"
+    "tools/audit/seat",
+    "tools/ci"
    ],
    "dirs": [
-    "tools/audit/seat"
+    "tools/audit/seat",
+    "tools/ci"
    ],
    "index": false,
    "objects": false,
diff --git a/tools/ci/shards.py b/tools/ci/shards.py
index 84179e4874..75561f48f2 100644
--- a/tools/ci/shards.py
+++ b/tools/ci/shards.py
@@ -131,7 +131,6 @@ READERS = {
     "tools/pr/ci_predict.py": "label",
     "tools/pr/merge_main_bot.py": "fixture",
     "tools/pr/prepr.sh": "fixture",
-    "tools/release/stamp.py": "fixture",
 }
 
 
diff --git a/tools/release/stamp.py b/tools/release/stamp.py
index 6bf02bd365..ac4c4a94ee 100755
--- a/tools/release/stamp.py
+++ b/tools/release/stamp.py
@@ -18,10 +18,14 @@ claim file turned main red. So every rule below is a refusal, not a warning:
 
   1. The working tree is a checkout of origin/main (fetched), clean except for
      RELEASE_NOTES.md -- the stamper writes the notes section by hand first.
-  2. The `gate` job of HEAD's `ci.yml` push run has completed and succeeded
-     (R10-CI-LAYOUT P2b, B3: on push gate.py owes every job whose failure
-     reddened the old Tests push run, coverage-ratchet included; ci-ratchet
-     is report-only, gate.py's PUSH_REPORT_ONLY), so a release never publishes ahead of the unscoped gate; a
+  2. The PRODUCT verdict of HEAD's `ci.yml` push run is green: `tools/ci/gate.py`
+     `status` over the run's latest jobs, every job the push class requires
+     less MACHINERY_JOBS (coverage-ratchet included; ci-ratchet is report-only,
+     gate.py's PUSH_REPORT_ONLY), so a release never publishes ahead of the
+     unscoped product checks, and a main red only in a machinery job (the
+     `gate` job then red too) stamps (R11-CARRY-TOOLCHAIN part B, design
+     a37706d599 section 2 "Status"). `--gate-check [SHA]` prints the pair,
+     PRODUCT and MACHINERY, per run at a sha and writes nothing. A
      HEAD with no ci.yml push run predates the umbrella and is read off its
      Tests push run instead (`tests_run_fallback`). --allow-red
      overrides, loudly, for a red main whose cause is already understood.
@@ -126,6 +130,7 @@ from __future__ import annotations
 
 import argparse
 import contextlib
+import importlib.util
 import inspect
 import io
 import json
@@ -213,7 +218,6 @@ TESTS_WORKFLOW = "Tests"
 TESTS_WORKFLOW_FILE = "tests.yml"
 CI_WORKFLOW = "CI"
 CI_WORKFLOW_FILE = "ci.yml"
-GATE_JOB = "gate"
 GATE_RUN_LIMIT = 5
 GATE_TIMEOUT_S = 30.0
 # The deploy-key push. The URL is derived from REPO, never read off or written
@@ -771,21 +775,32 @@ def is_ci_run(run: dict) -> bool:
             or (run.get("path") or "").rsplit("/", 1)[-1] == CI_WORKFLOW_FILE)
 
 
-def gate_runs(payload: dict, jobs_of, limit: int = GATE_RUN_LIMIT) -> "list[dict] | None":
-    """B3: each of HEAD's newest five ci.yml push runs reduced to its `gate`
-    job -- that job's own status and conclusion, never the run's, whose other
-    jobs gate already judged -- or None when HEAD has no ci.yml push run (a
-    pre-umbrella HEAD, the fallback's). A completed run whose jobs name no
-    gate concluded "no gate job": not green."""
-    ci = [r for r in (payload.get("workflow_runs") or []) if is_ci_run(r)][:limit]
-    if not ci:
+def ci_gate():
+    """`tools/ci/gate.py`, loaded by path (tools/ci is no package): its `status` is the one rule
+    splitting a run's jobs into PRODUCT and MACHINERY, so rule 2 keeps no copy of either set."""
+    spec = importlib.util.spec_from_file_location("ci_gate", ROOT / "tools" / "ci" / "gate.py")
+    mod = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(mod)
+    return mod
+
+
+def product_runs(payload: dict, jobs_of, ci, limit: int = GATE_RUN_LIMIT) -> "list[dict] | None":
+    """Each of HEAD's newest five ci.yml push runs reduced to its PRODUCT verdict, `ci.status`
+    over the run's latest jobs under the push class (MACHINERY beside it, read by --gate-check),
+    or None when HEAD has no ci.yml push run (a pre-umbrella HEAD, the fallback's). Green is
+    final and red is final, whatever the run still runs; unread is pending while the run runs and
+    concluded "product unread", not green, once it completed."""
+    ci_runs = [r for r in (payload.get("workflow_runs") or []) if is_ci_run(r)][:limit]
+    if not ci_runs:
         return None
     out = []
-    for r in ci:
-        g = [j for j in jobs_of(r.get("id")) if j.get("name") == GATE_JOB]
-        st = g[0].get("status") if g else r.get("status")
-        concl = g[0].get("conclusion") if g else ("no gate job" if st == "completed" else None)
-        out.append({"status": st, "conclusion": concl, "databaseId": r.get("id")})
+    for r in ci_runs:
+        prod, mach = ci.status({j.get("name"): (j.get("status"), j.get("conclusion"))
+                                for j in jobs_of(r.get("id"))}, "push")
+        done = prod != ci.UNREAD or r.get("status") == "completed"
+        out.append({"status": "completed" if done else r.get("status"),
+                    "conclusion": ("success" if prod == ci.GREEN else f"product {prod}") if done else None,
+                    "product": prod, "machinery": mach, "databaseId": r.get("id")})
     return out
 
 
@@ -1252,43 +1267,90 @@ def self_test() -> int:
     check("rule 2: a source that cannot answer refuses, it does not raise",
           not unreadable[0] and "could not read the gate" in unreadable[1])
 
-    # B3 (R10-CI-LAYOUT P2b): HEAD's ci.yml push run is judged by its `gate`
-    # job, never by the run's conclusion; a HEAD with no ci.yml push run is
-    # the fallback's, read off Tests as before.
+    # Part B of R11-CARRY-TOOLCHAIN (design a37706d599 section 2 "Status"): HEAD's ci.yml push
+    # run is judged by its PRODUCT verdict, gate.py's `status` over the run's latest jobs, never by
+    # the run's conclusion nor by the `gate` job, which MACHINERY also reddens; a HEAD with no
+    # ci.yml push run is the fallback's, read off Tests as before.
     def world(runs: list[dict], jobs: dict) -> dict:
         def get(path: str) -> dict:
             if path == runs_path("cafe"):
                 return {"workflow_runs": runs}
             rid = int(path.split("/actions/runs/")[1].split("/")[0])
-            return {"jobs": jobs.get(rid, [])}
+            return {"jobs": jobs[rid]}  # a run the world does not hold is a read failure, never an empty listing
         return {"gh": get, "rest": get}
 
     ci_run = {"id": 41, "name": "CI", "path": ".github/workflows/ci.yml", "status": "completed",
               "conclusion": "failure"}
     tests_ok = {"id": 40, "name": "Tests", "path": ".github/workflows/tests.yml", "status": "completed",
                 "conclusion": "success"}
+    ci = ci_gate()
 
-    def job(concl, name=GATE_JOB, status="completed"):
+    def job(concl, name="gate", status="completed"):
         return {"name": name, "status": status, "conclusion": concl}
-    g_ok = tests_gate("cafe", fetchers=world([ci_run], {41: [job("success"), job("failure", "tests / nightly-ha")]}))
-    check("B3: the ci.yml push run's gate success is green, whatever the run concluded", g_ok[0])
-    g_red = tests_gate("cafe", fetchers=world([ci_run], {41: [job("failure")]}))
-    check("B3: a red push gate (a red coverage-ratchet reddens it) refuses, naming the gate",
-          not g_red[0] and "gate" in g_red[1] and "failure" in g_red[1])
-    check("B3: a gate that did not succeed is never green: RATE-LIMITED (a failed job), skipped, "
-          "cancelled, absent",
+
+    def listing(**over):  # every job a push run owes, green, then `over` (name -> conclusion, a job, or None: absent)
+        js = {n: job("success", n) for n in (*ci.REQUIRED["push"], *ci.MACHINERY_JOBS, "gate")}
+        js.update({n: None if v is None else v if isinstance(v, dict) else job(v, n) for n, v in over.items()})
+        return [j for j in js.values() if j is not None]
+    mach_red = listing(**{"tests / closures": "failure", "gate": "failure"})
+    g_mach = tests_gate("cafe", fetchers=world([ci_run], {41: mach_red}))
+    check("part B: a push run red only in machinery (tests / closures, so gate red) stamps: PRODUCT green",
+          g_mach[0])
+    g_ok = tests_gate("cafe", fetchers=world([ci_run], {41: listing(**{"tests / nightly-ha": "failure"})}))
+    check("part B null: a green product with a red job no class requires is green, whatever the run concluded",
+          g_ok[0])
+    g_red = tests_gate("cafe", fetchers=world([ci_run], {41: listing(**{"tests / coverage-ratchet": "failure"})}))
+    check("part B: a red product job (a red coverage-ratchet) refuses, naming PRODUCT red",
+          not g_red[0] and "product red" in g_red[1])
+    check("part B: a product that is not green is never green: failed, skipped, absent, cancelled",
           not any(tests_gate("cafe", fetchers=world([ci_run], {41: js}))[0]
-                  for js in ([job("failure")], [job("skipped")], [job("cancelled")], [job("success", "tests / fast (3.14)")])))
-    check("B3: a gate still running is not green",
-          not tests_gate("cafe", fetchers=world([dict(ci_run, status="in_progress")],
-                                                 {41: [job(None, status="in_progress")]}))[0])
-    check("B3: once HEAD has a ci.yml push run, a green Tests run there does not stand in for a red gate",
-          not tests_gate("cafe", fetchers=world([ci_run, tests_ok], {41: [job("failure")]}))[0])
+                  for js in (listing(**{"tests / typing": "failure"}), listing(**{"tests / typing": "skipped"}),
+                             listing(**{"tests / typing": None}), listing(**{"tests / typing": "cancelled"}))))
+    check("part B: a product job still running in a running run is pending, not green, not settled",
+          tests_gate("cafe", fetchers=world([dict(ci_run, status="in_progress")],
+                                            {41: listing(**{"tests / typing": job(None, "tests / typing", "in_progress")})}))
+          == (False, "no completed ci.yml push run's PRODUCT for HEAD yet; 1 run(s) still in progress"))
+    check("part B: a completed run whose product is unread is concluded, not green",
+          tests_gate("cafe", fetchers=world([ci_run], {41: listing(**{"tests / typing": None})}))
+          == (False, "ci.yml push run's PRODUCT for HEAD concluded ['product unread']"))
+    check("part B: once HEAD has a ci.yml push run, a green Tests run there does not stand in for a red product",
+          tests_gate("cafe", fetchers=world([ci_run, tests_ok], {41: listing(**{"tests / typing": "failure"})}))
+          == (False, "ci.yml push run's PRODUCT for HEAD concluded ['product red']"))
+    check("part B null: an empty listing (no product job read) is not green",
+          tests_gate("cafe", fetchers=world([ci_run], {41: []}))
+          == (False, "ci.yml push run's PRODUCT for HEAD concluded ['product unread']"))
     fb = tests_gate("cafe", fetchers=world([tests_ok], {}))
     check("fallback: a pre-umbrella HEAD (no ci.yml push run) is read off its Tests push run",
           fb[0] and "Tests run" in fb[1])
     check("fallback null: a pre-umbrella HEAD whose Tests run is red refuses",
           not tests_gate("cafe", fetchers=world([dict(tests_ok, conclusion="failure")], {}))[0])
+    # the check flag: the pair per run at a sha, read-only, exit 0 on every read
+    out = io.StringIO()
+    with contextlib.redirect_stdout(out):
+        rc = gate_check("cafe", fetchers=world([ci_run], {41: mach_red}))
+    check("part B check flag: prints PRODUCT and MACHINERY per run and exits 0",
+          rc == 0 and out.getvalue() == "stamp: gate-check cafe run=41 PRODUCT green MACHINERY red\n")
+    out = io.StringIO()
+    with contextlib.redirect_stdout(out):
+        rc = gate_check("cafe", which=lambda name: None, fetchers={"rest": _no_gh})
+    check("part B check flag: an unreadable source prints its reason and still exits 0, writing nothing",
+          rc == 0 and out.getvalue().startswith("stamp: gate-check cafe unread (could not read the gate"))
+    out = io.StringIO()
+    with contextlib.redirect_stdout(out):
+        rc = gate_check_ref("main", run=lambda *a: "cafe\n" if a == ("git", "rev-parse", "main") else "",
+                            fetchers=world([ci_run], {41: mach_red}))
+    check("part B check flag: the ref is resolved by git rev-parse, then read",
+          rc == 0 and out.getvalue() == "stamp: gate-check cafe run=41 PRODUCT green MACHINERY red\n")
+    out = io.StringIO()
+    with contextlib.redirect_stdout(out):
+        rc = gate_check("cafe", fetchers=world([tests_ok], {}))
+    seen: list = []
+    rc_main = main(["--gate-check", "abc123"], check=lambda ref: seen.append(ref) or 0)
+    rc_bare = main(["--gate-check"], check=lambda ref: seen.append(ref) or 0)
+    check("part B check flag: main takes --gate-check before the --bump/--title requirement, the ref as given, HEAD bare",
+          rc_main == 0 and rc_bare == 0 and seen == ["abc123", "HEAD"])
+    check("part B check flag null: a pre-umbrella HEAD has no pair",
+          rc == 0 and out.getvalue() == "stamp: gate-check cafe no ci.yml push run (pre-umbrella: rule 2 reads Tests)\n")
 
     # R10-FLY-GH-READ-RETRY carry 6: rule 2's two sources read under gh_read's
     # rule. Each source is driven through its own production function with a
@@ -1495,7 +1557,7 @@ def self_test() -> int:
           _pr.count("args.push_key, args.known_hosts") == 2)
     # rindex: main() is the last function, and these literals also occur in
     # this check's own source above it.
-    _pre = _push_src[_push_src.rindex("    args = ap.parse_args()"):]
+    _pre = _push_src[_push_src.rindex("    args = ap.parse_args(argv)"):]
     _pre = _pre[:_pre.index("    # Rule 1: a fetched, clean checkout")]
     check("push: the key is checked before rule 1, and a problem refuses",
           "problem = push_key_problem(args.push_key, args.known_hosts)" in _pre
@@ -1878,7 +1940,7 @@ def self_test() -> int:
 
     # Where main() calls it, and the null control: --dry-run returns before
     # the commit, so it writes nothing and never reaches the self-check.
-    _main_src = _push_src[_push_src.rindex("    args = ap.parse_args()"):]
+    _main_src = _push_src[_push_src.rindex("    args = ap.parse_args(argv)"):]
     check("claims self-check: main publishes only through publish_stamp, after the tag",
           -1 < _main_src.find('sh("git", "tag", f"v{nxt}")')
           < _main_src.find("return publish_stamp(args, nxt, head)")
@@ -2210,23 +2272,43 @@ def get_rest(path: str, opener=None, sleep=time.sleep) -> dict:
     return json.loads(raw.decode("utf-8"))
 
 
-def tests_gate(head: str, which=shutil.which, fetchers: dict | None = None) -> tuple[bool, str]:
-    """Rule 2's evidence, from gh or from REST: HEAD's ci.yml push `gate`
-    (gate_runs), else the pre-umbrella fallback. Never raises: a source that
-    cannot answer is a not-green verdict carrying its reason, so --allow-red
-    governs 'the gate says red' and 'nothing here can read the gate' alike."""
+def read_gate(head: str, which=shutil.which, fetchers: dict | None = None):
+    """(payload, product runs or None, None), or (None, None, why) when the source cannot answer:
+    rule 2's one read, from gh or from REST. Never raises."""
     source = gate_source(which)
     get = (fetchers or {"gh": get_gh, "rest": get_rest})[source]
     try:
         payload = get(runs_path(head))
-        runs = gate_runs(payload, lambda rid: get(jobs_path(rid)).get("jobs") or [])
+        return payload, product_runs(payload, lambda rid: get(jobs_path(rid)).get("jobs") or [], ci_gate()), None
     except Exception as exc:  # every failure to read is a verdict, never a crash
         stderr = getattr(exc, "stderr", None)  # gh's own complaint, when it is gh
         detail = stderr.strip().splitlines()[-1] if stderr else f"{type(exc).__name__}: {exc}"
-        return False, f"could not read the gate for HEAD via {source}: {detail}"
+        return None, None, f"could not read the gate for HEAD via {source}: {detail}"
+
+
+def tests_gate(head: str, which=shutil.which, fetchers: dict | None = None) -> tuple[bool, str]:
+    """Rule 2's evidence: HEAD's ci.yml push PRODUCT (product_runs), else the pre-umbrella
+    fallback. Never raises: a source that cannot answer is a not-green verdict carrying its
+    reason, so --allow-red governs 'the product is red' and 'nothing here can read it' alike."""
+    payload, runs, why = read_gate(head, which, fetchers)
+    if why:
+        return False, why
     if runs is None:
         return gate_verdict(tests_run_fallback(payload))
-    return gate_verdict(runs, "ci.yml push run's gate")
+    return gate_verdict(runs, "ci.yml push run's PRODUCT")
+
+
+def gate_check(head: str, which=shutil.which, fetchers: dict | None = None) -> int:
+    """--gate-check: the pair, PRODUCT and MACHINERY, of each of HEAD's ci.yml push runs, one
+    line each. Read-only: it writes nothing and exits 0 on every read, an unreadable one included."""
+    _, runs, why = read_gate(head, which, fetchers)
+    if why:
+        print(f"stamp: gate-check {head} unread ({why})")
+    elif runs is None:
+        print(f"stamp: gate-check {head} no ci.yml push run (pre-umbrella: rule 2 reads Tests)")
+    for r in runs or []:
+        print(f"stamp: gate-check {head} run={r['databaseId']} PRODUCT {r['product']} MACHINERY {r['machinery']}")
+    return 0
 
 
 # --- the D6 register, re-recorded before the commit (rule "register") --------
@@ -2932,7 +3014,12 @@ def stamp_hold(armed: bool, key: str | None = None, known_hosts: str | None = No
                   "old enough, or delete it by hand", file=sys.stderr)
 
 
-def main() -> int:
+def gate_check_ref(ref: str, run=None, **read) -> int:
+    """--gate-check's entry: the ref resolved by git (`run`, default `sh`), then `gate_check`."""
+    return gate_check((run or sh)("git", "rev-parse", ref).strip(), **read)
+
+
+def main(argv: "list[str] | None" = None, check=gate_check_ref) -> int:
     ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
     ap.add_argument("--bump", choices=("patch", "minor", "major"),
                     help="patch or minor; major refuses, pointing at --round-close (decision 0016)")
@@ -2954,10 +3041,15 @@ def main() -> int:
     ap.add_argument("--no-flush", action="store_true",
                     help="do not dispatch the record beat for a window that owes rows; rule 5 "
                          "decides alone")
+    ap.add_argument("--gate-check", nargs="?", const="HEAD", metavar="SHA",
+                    help="print PRODUCT and MACHINERY of each ci.yml push run at SHA (default HEAD); "
+                         "writes nothing, takes no other flag")
     ap.add_argument("--self-test", action="store_true")
-    args = ap.parse_args()
+    args = ap.parse_args(argv)
     if args.self_test:
         return self_test()
+    if args.gate_check is not None:
+        return check(args.gate_check)
     if not (args.bump or args.round_close is not None) or not args.title:
         ap.error("--bump or --round-close, and --title, are required (or --self-test)")
     why = title_refusal(args.title)
@@ -2995,7 +3087,7 @@ def stamp_run(args) -> int:
     if any(not l.endswith("RELEASE_NOTES.md") for l in dirty):
         raise Refuse(1, f"working tree has changes beyond RELEASE_NOTES.md: {dirty}")
 
-    # Rule 2: HEAD's unscoped gate is green, read through gh or through REST.
+    # Rule 2: HEAD's unscoped PRODUCT is green, read through gh or through REST.
     # One verdict, one refusal, one override, whichever source answered.
     green, why = tests_gate(head)
     if not green:

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
