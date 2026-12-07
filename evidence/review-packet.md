# Review packet #4106
head: 4905ff6a6e60f36c79b7034c4427e5696926ac3e
base: 0dca3ae40a2b4215429fef610fdf3c5f73770c04

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=146281885491 success
arch-score / arch-score id=146341564884 success
budget-raise-gate / budget-raise-gate id=146341533436 success
cancel-superseded id=146341532577 success
codeql id=146341576072 skipped
codeql / Analyze (actions) id=146280604636 success
codeql / Analyze (javascript-typescript) id=146280604654 success
codeql / Analyze (python) id=146280604680 success
gate id=146341532082 success
governance id=146341561986 skipped
governance / env-matrix id=146280604641 success
governance / instrument-self-tests id=146280604679 success
governance / policy-docs id=146280604658 success
governance / record id=146280605959 skipped
governance / wave-script id=146280604653 success
hassfest id=146341532380 skipped
hassfest / hassfest id=146280604616 success
kernel-points id=146341564058 skipped
pr-contract id=146341533338 skipped
pr-contract / pr-contract id=146317375679 success
prelude id=146341565609 success
sweep-self id=146342665455 skipped
tests id=146341579447 skipped
tests / arch-instrument id=146283459925 success
tests / briefs id=146280604734 success
tests / browser id=146283459910 success
tests / ci-ratchet id=146298147176 skipped
tests / claims-autofix id=146293791981 skipped
tests / closure-scope id=146280604707 success
tests / closures id=146283460001 success
tests / closures-autofix id=146296098060 skipped
tests / coverage id=146283459866 success
tests / coverage-ratchet id=146298145219 success
tests / fast (3.14, 1/4) id=146283459956 success
tests / fast (3.14, 2/4) id=146283459975 success
tests / fast (3.14, 3/4) id=146283460008 success
tests / fast (3.14, 4/4) id=146283459967 success
tests / graders-head-copy id=146298145169 success
tests / lane-proofs id=146298145165 success
tests / mutation id=146280604738 success
tests / mutation-autofix id=146317376946 skipped
tests / mutation-pins id=146317376825 skipped
tests / nightly-ha id=146283461558 skipped
tests / nightly-status id=146280604739 failure
tests / replay id=146283459999 success
tests / typing id=146283459927 success
validate id=146341533080 skipped
validate / validate-hacs id=146280604740 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4106's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item 98dbea8f: R11-OUTSIDE-HYBRID-SOURCE: R11-OUTSIDE-HYBRID-SOURCE resolved on origin/handoff/audit-r11-roster
NOTE body item 1f71bcea: R11-OUTSIDE-HYBRID-SOURCE: R11-OUTSIDE-HYBRID-SOURCE resolved on origin/handoff/audit-r11-roster
NOTE body item 9a8aed07: R11-OUTSIDE-HYBRID-SOURCE: R11-OUTSIDE-HYBRID-SOURCE resolved on origin/handoff/audit-r11-roster
NOTE body item 5bfc492a: R11-OUTSIDE-HYBRID-SOURCE: R11-OUTSIDE-HYBRID-SOURCE resolved on origin/handoff/audit-r11-roster
NOTE body item 0bb0282c: R11-OUTSIDE-HYBRID-SOURCE: R11-OUTSIDE-HYBRID-SOURCE resolved on origin/handoff/audit-r11-roster
NOTE body item 39b32c0d: R11-OUTSIDE-HYBRID-SOURCE: R11-OUTSIDE-HYBRID-SOURCE resolved on origin/handoff/audit-r11-roster
NOTE body item c852b3e1: dismissed:P-R11-PREPR-FILLRED-CHECKNAME already owns it
CARRY-AUDIT: 7 finding item(s): 7 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r11_outside_hybrid_source.py
             `dev/audit/harnesses/r11_outside_hybrid_source.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/features.py
             `tests/features.py` is in the tree at this head
  ok         python3 tests/closure.py select --diff 7eec6bb935f0f5dc56f15f63b86de564611cc82d
             `tests/closure.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 37086c73d85be71e3f64b801695be40ed9befa92 HEAD
             `tools/audit/archscore/score.py` is in the tree at this head
  unverified git grep -n -e "_valve_flow_set(" -e "_tank_bounded_draw(" -e "emitter_delivery(" -- custom_components/heatpump_optimizer/thermal_model.py custom_components/heatpump_optimizer/valve_store.py
             `git grep` resolves; its flags are not checked -- git prints a man page rather than a flag list, and a list carried in this file would rot into false refusals
  unverified python3 vacuous_probe.py --repo . --head HEAD --base 7eec6bb935f0f5dc56f15f63b86de564611cc82d --body BODY.md
             `vacuous_probe.py` does not look like a path in this tree
  ok         python3 tests/mutation_table.py --anchor 'custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CMP_BOUND 74f34255' --scripts tests/features_model.py
             `tests/mutation_table.py` is in the tree at this head

FIGURES: 8 resolved, 2 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._simulate_step_two_zone.BOOLOP.f3639ddf.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._simulate_step_two_zone.BOOLOP.f3639ddf.json
new file mode 100644
index 0000000000..6380953958
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._simulate_step_two_zone.BOOLOP.f3639ddf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel._simulate_step_two_zone BOOLOP f3639ddf",
+  "killed_by": "tests/features_model.py",
+  "old": "        two_tank = throttled and two_tank_active(p, state)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`two_tank = throttled or two_tank_active(p, state)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._simulate_step_two_zone.GUARD_OFF.ea6443a6.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._simulate_step_two_zone.GUARD_OFF.ea6443a6.json
new file mode 100644
index 0000000000..388d810c64
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel._simulate_step_two_zone.GUARD_OFF.ea6443a6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel._simulate_step_two_zone GUARD_OFF ea6443a6",
+  "killed_by": "tests/features_model.py",
+  "old": "            if source is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.flow_target_for_indoor.RETURN_DEL.9ce9c613.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.flow_target_for_indoor.RETURN_DEL.257af5f5.json
similarity index 59%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.flow_target_for_indoor.RETURN_DEL.9ce9c613.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.flow_target_for_indoor.RETURN_DEL.257af5f5.json
index 08e5981ab2..6a4f9a7f08 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.flow_target_for_indoor.RETURN_DEL.9ce9c613.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.flow_target_for_indoor.RETURN_DEL.257af5f5.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.flow_target_for_indoor RETURN_DEL 9ce9c613",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.flow_target_for_indoor RETURN_DEL 257af5f5",
   "killed_by": "tests/features.py",
-  "old": "            return _valve_flow_set(p, indoor_target, outdoor_temp, u, _valve_ua(p), u_lower)",
+  "old": "            return valve_flow_set(p, indoor_target, outdoor_temp, u, valve_ua(p), u_lower)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.4096b88d.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.4096b88d.json
new file mode 100644
index 0000000000..f1052111f1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.4096b88d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP 4096b88d",
+  "killed_by": "tests/features_model.py",
+  "old": "        lifts = lift is not None and source_lifts(p, throttled, two_tank)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`lifts = lift is not None or source_lifts(p, throttled, two_tank)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.5f858782.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.5f858782.json
new file mode 100644
index 0000000000..3004a3b86d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.5f858782.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP 5f858782",
+  "killed_by": "tests/features_model.py",
+  "old": "        two_tank = throttled and two_tank_active(p, initial_state)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`two_tank = throttled or two_tank_active(p, initial_state)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.e38116c3.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.e38116c3.json
new file mode 100644
index 0000000000..f717c50808
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.e38116c3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP e38116c3",
+  "killed_by": "tests/features_model.py",
+  "old": "            src_i = lift.at(i) if lift is not None and lifts else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`src_i = lift.at(i) if lift is not None or lifts else None`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.073bc54f.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.073bc54f.json
deleted file mode 100644
index 3af896387e..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.073bc54f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF 073bc54f",
-  "killed_by": "tests/edge.py",
-  "old": "        if two_tank:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/edge.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.2678681b.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.2678681b.json
new file mode 100644
index 0000000000..ecb43c6926
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.2678681b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF 2678681b",
+  "killed_by": "tests/features_model.py",
+  "old": "                    elif throttled:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.64f3736a~3.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.64f3736a~3.json
deleted file mode 100644
index 1c23bf8609..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.64f3736a~3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF 64f3736a#3",
-  "killed_by": "tests/features.py",
-  "old": "                    if throttled:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.9cae5c77.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.9cae5c77.json
new file mode 100644
index 0000000000..40a3a47b8d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.9cae5c77.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF 9cae5c77",
+  "killed_by": "tests/features_model.py",
+  "old": "                    if src_i is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.9cae5c77~2.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.9cae5c77~2.json
new file mode 100644
index 0000000000..c8417a567b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.9cae5c77~2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF 9cae5c77#2",
+  "killed_by": "tests/features_model.py",
+  "old": "                    if src_i is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.ea6443a6.json b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.ea6443a6.json
new file mode 100644
index 0000000000..b407db6a94
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.ea6443a6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF ea6443a6",
+  "killed_by": "tests/features_model.py",
+  "old": "            if source is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.318fb78d.json b/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.318fb78d.json
deleted file mode 100644
index 263c14d852..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.318fb78d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_single_valve_rates CLAMP_DROP 318fb78d",
-  "killed_by": "tests/features.py",
-  "old": "    return q_slab, np.minimum(dT_buf, dT_cap), refused",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return q_slab, (dT_buf), refused`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.RETURN_DEL.318fb78d.json b/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.RETURN_DEL.318fb78d.json
deleted file mode 100644
index c6f0d377ec..0000000000
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.RETURN_DEL.318fb78d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_single_valve_rates RETURN_DEL 318fb78d",
-  "killed_by": "tests/features.py",
-  "old": "    return q_slab, np.minimum(dT_buf, dT_cap), refused",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.775f3e96.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.BOOLOP.8c87cbc7.json
similarity index 66%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.775f3e96.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.BOOLOP.8c87cbc7.json
index cd1e82cb27..df948fb000 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.775f3e96.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.BOOLOP.8c87cbc7.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP 775f3e96",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch BOOLOP 8c87cbc7",
   "killed_by": "tests/features.py",
-  "old": "                            if two_tank and T_wood is not None",
+  "old": "        if two_tank and T_wood is not None",
   "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`if two_tank or T_wood is not None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.99e5fb39.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.BOOLOP.bc652e25.json
similarity index 70%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.99e5fb39.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.BOOLOP.bc652e25.json
index 8b4bb1c52f..a43fa5703b 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.BOOLOP.99e5fb39.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.BOOLOP.bc652e25.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch BOOLOP 99e5fb39",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch BOOLOP bc652e25",
   "killed_by": "tests/features.py",
-  "old": "                        if two_tank and T_wood is not None:",
+  "old": "    if two_tank and T_wood is not None:",
   "reason": "Recorded by `mutation_table.py --drain` against 3976515a08228598ea3863f4f36dc4c7c4846865: BOOLOP (`if two_tank or T_wood is not None:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.d3a9222b.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.19d07290.json
similarity index 66%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.d3a9222b.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.19d07290.json
index 33cb8de5c7..14754909e4 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.d3a9222b.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.19d07290.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP d3a9222b",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 19d07290",
   "killed_by": "tests/features.py",
-  "old": "                        q_rad = np.maximum(0.0, ua_rad * (t_mix - T_upper))",
+  "old": "    q_rad = np.maximum(0.0, ua_rad * (t_mix - T_upper))",
   "reason": "Recorded by `mutation_table.py --drain` against 15f0b5924f3c2a75befe984d156cb3e602effd2e: CLAMP_DROP (`q_rad = (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=15."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.41b35033.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.3dcd1a27.json
similarity index 64%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.41b35033.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.3dcd1a27.json
index c728f2d2de..f17df90340 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.41b35033.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.3dcd1a27.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 41b35033",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 3dcd1a27",
   "killed_by": "tests/features.py",
-  "old": "                        t_mix = np.minimum(supply, flow_set)",
+  "old": "    t_mix = np.minimum(supply, flow_set)",
   "reason": "Recorded by `mutation_table.py --drain`: CLAMP_DROP (`t_mix = (supply)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=19."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.99f8e5db.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.68203bb8.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.99f8e5db.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.68203bb8.json
index f5df605ec8..5e0626f98a 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.99f8e5db.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.68203bb8.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 99f8e5db",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 68203bb8",
   "killed_by": "tests/features.py",
-  "old": "                                w * drawn, np.maximum(avail_wood, 0.0)",
+  "old": "            w * drawn, np.maximum(avail_wood, 0.0)",
   "reason": "Recorded by the R11-D3-PINS-plant fixer (features_block.py, block 'The batched trajectory'): CLAMP_DROP (`w * drawn, (avail_wood)`) took it from rc=0 failed=0 to rc=1 failed=2 (D3-wave 7068e39e4608027f)."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.58df506a.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.74c33d00.json
similarity index 61%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.58df506a.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.74c33d00.json
index d3a3ded389..5361f69519 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.58df506a.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.74c33d00.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 58df506a",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 74c33d00",
   "killed_by": "tests/edge.py",
-  "old": "                                * np.maximum(0.0, T_buf - floor_temp)",
+  "old": "            * np.maximum(0.0, T_buf - floor_temp)",
   "reason": "Recorded by `mutation_table.py --drain`: CLAMP_DROP (`* (0.0)`) took tests/edge.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.58df506a~2.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.74c33d00~2.json
similarity index 62%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.58df506a~2.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.74c33d00~2.json
index d68ef55a44..96f0b007a8 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.58df506a~2.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.74c33d00~2.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 58df506a#2",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 74c33d00#2",
   "killed_by": "tests/features.py",
-  "old": "                                * np.maximum(0.0, T_buf - floor_temp)",
+  "old": "            * np.maximum(0.0, T_buf - floor_temp)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`* (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=14."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.b186b210.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.7a660745.json
similarity index 65%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.b186b210.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.7a660745.json
index b5fbbb32e0..b9b9cda399 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.b186b210.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.7a660745.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP b186b210",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 7a660745",
   "killed_by": "tests/features.py",
-  "old": "                            np.maximum(T_wood, T_buf)",
+  "old": "        np.maximum(T_wood, T_buf)",
   "reason": "Recorded by `mutation_table.py --drain`: CLAMP_DROP (`(T_wood)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.90e6ed4e.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.90e6ed4e.json
new file mode 100644
index 0000000000..523bc51536
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.90e6ed4e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 90e6ed4e",
+  "killed_by": "tests/stress.py",
+  "old": "    floor_temp = np.minimum(T_upper, T_slab)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`floor_temp = (T_upper)`) took tests/stress.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.eef19624.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.f4f6706f.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.eef19624.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.f4f6706f.json
index 964f5102de..243fcf5f30 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.eef19624.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.f4f6706f.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP eef19624",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP f4f6706f",
   "killed_by": "tests/features.py",
-  "old": "                                drawn - wood_draw, np.maximum(avail_hp, 0.0)",
+  "old": "            drawn - wood_draw, np.maximum(avail_hp, 0.0)",
   "reason": "Recorded by the R11-D3-PINS-plant fixer (features_block.py, block 'The batched trajectory'): CLAMP_DROP (`drawn - wood_draw, (avail_hp)`) took it from rc=0 failed=0 to rc=1 failed=2 (D3-wave 6462c28df2f973e0)."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CMP_BOUND.6428a6b2.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.447b2b1a.json
similarity index 66%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CMP_BOUND.6428a6b2.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.447b2b1a.json
index 12706f06fa..c464d34db0 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.CMP_BOUND.6428a6b2.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.447b2b1a.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CMP_BOUND 6428a6b2",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CMP_BOUND 447b2b1a",
   "killed_by": "tests/guard_pins.py",
-  "old": "                        drawn_safe = np.where(drawn > 0.0, drawn, 1.0)",
+  "old": "    drawn_safe = np.where(drawn > 0.0, drawn, 1.0)",
   "reason": "Recorded by `mutation_table.py --anchor`: CMP_BOUND (`drawn_safe = np.where(drawn >= 0.0, drawn, 1.0)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.74f34255.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.74f34255.json
new file mode 100644
index 0000000000..7c9dd65e52
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.74f34255.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CMP_BOUND 74f34255",
+  "killed_by": "tests/features_model.py",
+  "old": "    zero = np.where(delivered <= 0.0, 0.0, 1.0)",
+  "reason": "Killed by the check `two-zone valve batch twin at the store's floor` (R11-OUTSIDE-HYBRID-SOURCE, #4001, Markus8510): `mutation_table.py --anchor` with --scripts tests/features_model.py prints `killed by tests/features_model.py`. A store 1e-4 K above the coldest zone with the pump off has an availability under its loss, so `delivered` is exactly 0 while `drawn` is not; `delivered < 0.0` keeps the trickle and the batch's upper floor leaves the scalar step's by 4e-6 K."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.99e5fb39.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.GUARD_OFF.bc652e25.json
similarity index 65%
rename from tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.99e5fb39.json
rename to tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.GUARD_OFF.bc652e25.json
index 5e20845bf9..e22db624a6 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/ThermalModel.simulate_trajectory_batch.GUARD_OFF.99e5fb39.json
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.GUARD_OFF.bc652e25.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch GUARD_OFF 99e5fb39",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch GUARD_OFF bc652e25",
   "killed_by": "tests/typing_ruler.py",
-  "old": "                        if two_tank and T_wood is not None:",
+  "old": "    if two_tank and T_wood is not None:",
   "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.RETURN_DEL.45d9a0be.json b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.RETURN_DEL.45d9a0be.json
new file mode 100644
index 0000000000..f2c300f9c1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/_valve_two_zone_batch.RETURN_DEL.45d9a0be.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch RETURN_DEL 45d9a0be",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return q_rad, q_floor, wood_draw, q_wood_loss",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.CMP_BOUND.af23ee5b.json b/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.CMP_BOUND.af23ee5b.json
new file mode 100644
index 0000000000..78ea029d56
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.CMP_BOUND.af23ee5b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:SecondSource.at CMP_BOUND af23ee5b",
+  "killed_by": "tests/features_model.py",
+  "old": "        if not cap > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if not cap >= 0.0:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.GUARD_OFF.af23ee5b.json b/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.GUARD_OFF.af23ee5b.json
new file mode 100644
index 0000000000..dd93a98232
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.GUARD_OFF.af23ee5b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:SecondSource.at GUARD_OFF af23ee5b",
+  "killed_by": "tests/features_model.py",
+  "old": "        if not cap > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.RETURN_DEL.75960803.json b/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.RETURN_DEL.75960803.json
new file mode 100644
index 0000000000..44338fde75
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/SecondSource.at.RETURN_DEL.75960803.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:SecondSource.at RETURN_DEL 75960803",
+  "killed_by": "tests/features_model.py",
+  "old": "        return SourceStep(cap, self.hold_temp_c, self.design_spread_k)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_circuit_draw.CLAMP_DROP.34318259.json b/tests/mutation_ledger/killed_by/valve_store.py/_circuit_draw.CLAMP_DROP.34318259.json
similarity index 78%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_circuit_draw.CLAMP_DROP.34318259.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_circuit_draw.CLAMP_DROP.34318259.json
index dc1e9e6116..f4bedb797e 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_circuit_draw.CLAMP_DROP.34318259.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_circuit_draw.CLAMP_DROP.34318259.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_circuit_draw CLAMP_DROP 34318259",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_circuit_draw CLAMP_DROP 34318259",
   "killed_by": "tests/features.py",
   "old": "    return sum(ua * max(0.0, min(tank, top) - zone) for ua, top, zone in circuits)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return sum(ua * (0.0) for ua, top, zone in circuits)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4. Each of the 2 sites under this anchor was killed."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_circuit_draw.RETURN_DEL.34318259.json b/tests/mutation_ledger/killed_by/valve_store.py/_circuit_draw.RETURN_DEL.34318259.json
similarity index 72%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_circuit_draw.RETURN_DEL.34318259.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_circuit_draw.RETURN_DEL.34318259.json
index 74a89a0e4c..bd3a7f8179 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_circuit_draw.RETURN_DEL.34318259.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_circuit_draw.RETURN_DEL.34318259.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_circuit_draw RETURN_DEL 34318259",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_circuit_draw RETURN_DEL 34318259",
   "killed_by": "tests/features.py",
   "old": "    return sum(ua * max(0.0, min(tank, top) - zone) for ua, top, zone in circuits)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/_circuit_total.RETURN_DEL.5da28076.json b/tests/mutation_ledger/killed_by/valve_store.py/_circuit_total.RETURN_DEL.5da28076.json
new file mode 100644
index 0000000000..f9e59ec6c4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_circuit_total.RETURN_DEL.5da28076.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_circuit_total RETURN_DEL 5da28076",
+  "killed_by": "tests/features_model.py",
+  "old": "    return total",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.1305bbb0.json b/tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.CLAMP_DROP.1305bbb0.json
similarity index 74%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.1305bbb0.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.CLAMP_DROP.1305bbb0.json
index 1be72ad386..702eadafcd 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.1305bbb0.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.CLAMP_DROP.1305bbb0.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_tank_bounded_draw CLAMP_DROP 1305bbb0",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_tank_bounded_draw CLAMP_DROP 1305bbb0",
   "killed_by": "tests/features.py",
   "old": "    return np.minimum(drawn, np.maximum(available, 0.0))",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (drawn)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.2de26f4c.json b/tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.CLAMP_DROP.2de26f4c.json
similarity index 69%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.2de26f4c.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.CLAMP_DROP.2de26f4c.json
index cc683f9945..2232a25720 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.2de26f4c.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.CLAMP_DROP.2de26f4c.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_tank_bounded_draw CLAMP_DROP 2de26f4c",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_tank_bounded_draw CLAMP_DROP 2de26f4c",
   "killed_by": "tests/features.py",
   "old": "        * np.maximum(0.0, T_buf - floor_temp)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`* (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.RETURN_DEL.1305bbb0.json b/tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.RETURN_DEL.1305bbb0.json
similarity index 69%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.RETURN_DEL.1305bbb0.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.RETURN_DEL.1305bbb0.json
index d353f3c4d6..e1faf09126 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_tank_bounded_draw.RETURN_DEL.1305bbb0.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_tank_bounded_draw.RETURN_DEL.1305bbb0.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_tank_bounded_draw RETURN_DEL 1305bbb0",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_tank_bounded_draw RETURN_DEL 1305bbb0",
   "killed_by": "tests/features.py",
   "old": "    return np.minimum(drawn, np.maximum(available, 0.0))",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_draw_circuits.GUARD_OFF.d85c286a.json b/tests/mutation_ledger/killed_by/valve_store.py/_valve_draw_circuits.GUARD_OFF.d85c286a.json
similarity index 67%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_valve_draw_circuits.GUARD_OFF.d85c286a.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_valve_draw_circuits.GUARD_OFF.d85c286a.json
index ad7eb9f7dc..f25e97f98a 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_draw_circuits.GUARD_OFF.d85c286a.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_valve_draw_circuits.GUARD_OFF.d85c286a.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_draw_circuits GUARD_OFF d85c286a",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_valve_draw_circuits GUARD_OFF d85c286a",
   "killed_by": "tests/features.py",
   "old": "    if not p.two_zone_enabled:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_draw_circuits.RETURN_DEL.8d0172cd.json b/tests/mutation_ledger/killed_by/valve_store.py/_valve_draw_circuits.RETURN_DEL.8d0172cd.json
similarity index 69%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_valve_draw_circuits.RETURN_DEL.8d0172cd.json
rename to tests/mutation_ledger/killed_by/valve_store.py/_valve_draw_circuits.RETURN_DEL.8d0172cd.json
index 7f667419c2..02364d96a8 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_draw_circuits.RETURN_DEL.8d0172cd.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/_valve_draw_circuits.RETURN_DEL.8d0172cd.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_draw_circuits RETURN_DEL 8d0172cd",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_valve_draw_circuits RETURN_DEL 8d0172cd",
   "killed_by": "tests/features.py",
   "old": "        return [(ua, flow_set, state.slab_temperature)]",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_buffer_capacity.RETURN_DEL.c7ca72ab.json b/tests/mutation_ledger/killed_by/valve_store.py/buffer_capacity.RETURN_DEL.c7ca72ab.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_buffer_capacity.RETURN_DEL.c7ca72ab.json
rename to tests/mutation_ledger/killed_by/valve_store.py/buffer_capacity.RETURN_DEL.c7ca72ab.json
index 16022a1555..9f8cf0cef4 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_buffer_capacity.RETURN_DEL.c7ca72ab.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/buffer_capacity.RETURN_DEL.c7ca72ab.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_buffer_capacity RETURN_DEL c7ca72ab",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:buffer_capacity RETURN_DEL c7ca72ab",
   "killed_by": "tests/features.py",
   "old": "    return 0.04 if c_buf < 1e-6 else c_buf",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.BOOLOP.c416f8f1.json b/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.BOOLOP.c416f8f1.json
new file mode 100644
index 0000000000..170913d6a4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.BOOLOP.c416f8f1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:lift_delivery BOOLOP c416f8f1",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not (source_active(source) and source_lifts(p, True, two_tank_active(p, state))):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not (source_active(source) or source_lifts(p, True, two_tank_active(p, state))):`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.GUARD_OFF.c416f8f1.json b/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.GUARD_OFF.c416f8f1.json
new file mode 100644
index 0000000000..3e27738080
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.GUARD_OFF.c416f8f1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:lift_delivery GUARD_OFF c416f8f1",
+  "killed_by": "tests/features_model.py",
+  "old": "    if not (source_active(source) and source_lifts(p, True, two_tank_active(p, state))):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.RETURN_DEL.d6c5d42f.json b/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.RETURN_DEL.d6c5d42f.json
new file mode 100644
index 0000000000..e4d2f8f34a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/lift_delivery.RETURN_DEL.d6c5d42f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:lift_delivery RETURN_DEL d6c5d42f",
+  "killed_by": "tests/features_model.py",
+  "old": "    return float(lift[0]), float(lift[1]), float(lift[2]), float(lift[3])",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.1088f23c.json b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.1088f23c.json
new file mode 100644
index 0000000000..49100acab9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.1088f23c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CLAMP_DROP 1088f23c",
+  "killed_by": "tests/features_model.py",
+  "old": "    stores = [np.maximum(0.0, st + src) - src for st, src in zip(stores, sources)]",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`stores = [(0.0) - src for st, src in zip(stores, sources)]`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.652d1bdd.json b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.652d1bdd.json
new file mode 100644
index 0000000000..b922dbedf4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.652d1bdd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CLAMP_DROP 652d1bdd",
+  "killed_by": "tests/features_model.py",
+  "old": "            (np.minimum(tank_c, lift_c) - return_c) / np.where(span_k > 0.0, span_k, 1.0),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`((tank_c) - return_c) / np.where(span_k > 0.0, span_k, 1.0),`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.8122fdca.json b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.8122fdca.json
new file mode 100644
index 0000000000..54545cf63c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.CLAMP_DROP.8122fdca.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CLAMP_DROP 8122fdca",
+  "killed_by": "tests/features_model.py",
+  "old": "    lift_c = flow_c if source.hold_temp_c is None else np.maximum(flow_c, source.hold_temp_c)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`lift_c = flow_c if source.hold_temp_c is None else (flow_c)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/series_lift.RETURN_DEL.41131301.json b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.RETURN_DEL.41131301.json
new file mode 100644
index 0000000000..20e4b48749
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/series_lift.RETURN_DEL.41131301.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift RETURN_DEL 41131301",
+  "killed_by": "tests/features_model.py",
+  "old": "    return [st * scale for st in stores], sources",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.1469b0e4.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.1469b0e4.json
similarity index 70%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.1469b0e4.json
rename to tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.1469b0e4.json
index 2d15437df1..0e9fbc67e4 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.1469b0e4.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.1469b0e4.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_single_valve_rates CLAMP_DROP 1469b0e4",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 1469b0e4",
   "killed_by": "tests/features.py",
   "old": "    headroom_k = np.maximum(0.0, p.buffer_max_temp - T_buf)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`headroom_k = (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.e6e980ff.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.4cd94517.json
similarity index 55%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.e6e980ff.json
rename to tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.4cd94517.json
index 8efa2ecb59..f065606ce2 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.e6e980ff.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.4cd94517.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_single_valve_rates CLAMP_DROP e6e980ff",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 4cd94517",
   "killed_by": "tests/features.py",
-  "old": "    drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab))",
+  "old": "        drawn = np.maximum(0.0, ua * (np.minimum(T_buf, flow_set) - T_slab))",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`drawn = (0.0)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4. Each of the 2 sites under this anchor was killed."
 }
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.67408c0f.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.67408c0f.json
new file mode 100644
index 0000000000..4aad033554
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.67408c0f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 67408c0f",
+  "killed_by": "tests/features_model.py",
+  "old": "            [(np.maximum(0.0, ua * (flow_set - T_slab)), T_slab)], flow_set, T_buf,",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`[((0.0), T_slab)], flow_set, T_buf,`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.6d1d7cb0.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.6d1d7cb0.json
new file mode 100644
index 0000000000..89ebc47caa
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.6d1d7cb0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 6d1d7cb0",
+  "killed_by": "tests/features.py",
+  "old": "    return q_emitted, np.minimum(dT_buf, dT_cap), refused, source_kw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return q_emitted, (dT_buf), refused, source_kw`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.b88f46e9.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.b88f46e9.json
similarity index 70%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.b88f46e9.json
rename to tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.b88f46e9.json
index cf4f2b7127..68bfc3b177 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_single_valve_rates.CLAMP_DROP.b88f46e9.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.CLAMP_DROP.b88f46e9.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_single_valve_rates CLAMP_DROP b88f46e9",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP b88f46e9",
   "killed_by": "tests/features.py",
   "old": "    refused = np.maximum(0.0, dT_buf - dT_cap) * c_buf",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`refused = (0.0) * c_buf`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.GUARD_OFF.75da5a6a.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.GUARD_OFF.75da5a6a.json
new file mode 100644
index 0000000000..2f69450db7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.GUARD_OFF.75da5a6a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates GUARD_OFF 75da5a6a",
+  "killed_by": "tests/features_model.py",
+  "old": "    if lifted:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.RETURN_DEL.6d1d7cb0.json b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.RETURN_DEL.6d1d7cb0.json
new file mode 100644
index 0000000000..f0c2d2158e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/single_valve_rates.RETURN_DEL.6d1d7cb0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates RETURN_DEL 6d1d7cb0",
+  "killed_by": "tests/features.py",
+  "old": "    return q_emitted, np.minimum(dT_buf, dT_cap), refused, source_kw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/source_active.BOOLOP.76dcc6aa.json b/tests/mutation_ledger/killed_by/valve_store.py/source_active.BOOLOP.76dcc6aa.json
new file mode 100644
index 0000000000..495d6239a2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/source_active.BOOLOP.76dcc6aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:source_active BOOLOP 76dcc6aa",
+  "killed_by": "tests/features.py",
+  "old": "    return source is not None and source.capacity_kw > 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return source is not None or source.capacity_kw > 0.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/source_active.CMP_BOUND.76dcc6aa.json b/tests/mutation_ledger/killed_by/valve_store.py/source_active.CMP_BOUND.76dcc6aa.json
new file mode 100644
index 0000000000..a8a8be7408
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/source_active.CMP_BOUND.76dcc6aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:source_active CMP_BOUND 76dcc6aa",
+  "killed_by": "tests/features_model.py",
+  "old": "    return source is not None and source.capacity_kw > 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return source is not None and source.capacity_kw >= 0.0`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/source_active.RETURN_DEL.76dcc6aa.json b/tests/mutation_ledger/killed_by/valve_store.py/source_active.RETURN_DEL.76dcc6aa.json
new file mode 100644
index 0000000000..0d167c53fc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/source_active.RETURN_DEL.76dcc6aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:source_active RETURN_DEL 76dcc6aa",
+  "killed_by": "tests/features_model.py",
+  "old": "    return source is not None and source.capacity_kw > 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/source_lifts.RETURN_DEL.587abb11.json b/tests/mutation_ledger/killed_by/valve_store.py/source_lifts.RETURN_DEL.587abb11.json
new file mode 100644
index 0000000000..3b19c449f1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/source_lifts.RETURN_DEL.587abb11.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:source_lifts RETURN_DEL 587abb11",
+  "killed_by": "tests/features_model.py",
+  "old": "    return throttled and not (p.two_zone_enabled and (two_tank or p.slab_fed_direct))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/source_steps.RETURN_DEL.bb98ed21.json b/tests/mutation_ledger/killed_by/valve_store.py/source_steps.RETURN_DEL.bb98ed21.json
new file mode 100644
index 0000000000..544146271c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/source_steps.RETURN_DEL.bb98ed21.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:source_steps RETURN_DEL bb98ed21",
+  "killed_by": "tests/plan_view.py",
+  "old": "    return steps, np.zeros(n_steps)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/plan_view.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/source_track.RETURN_DEL.d0666646.json b/tests/mutation_ledger/killed_by/valve_store.py/source_track.RETURN_DEL.d0666646.json
new file mode 100644
index 0000000000..84e64f1c65
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/source_track.RETURN_DEL.d0666646.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:source_track RETURN_DEL d0666646",
+  "killed_by": "tests/features_model.py",
+  "old": "    return None if series is None else track",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_tank_active.BOOLOP.37ed06a1.json b/tests/mutation_ledger/killed_by/valve_store.py/two_tank_active.BOOLOP.37ed06a1.json
new file mode 100644
index 0000000000..98425579a7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_tank_active.BOOLOP.37ed06a1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_tank_active BOOLOP 37ed06a1",
+  "killed_by": "tests/features.py",
+  "old": "    return p.two_tank_modelled and state.wood_tank_temperature is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`return p.two_tank_modelled or state.wood_tank_temperature is not None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_tank_active.RETURN_DEL.37ed06a1.json b/tests/mutation_ledger/killed_by/valve_store.py/two_tank_active.RETURN_DEL.37ed06a1.json
new file mode 100644
index 0000000000..65be87ce51
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_tank_active.RETURN_DEL.37ed06a1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_tank_active RETURN_DEL 37ed06a1",
+  "killed_by": "tests/features.py",
+  "old": "    return p.two_tank_modelled and state.wood_tank_temperature is not None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=14."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.90e6ed4e.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.90e6ed4e.json
new file mode 100644
index 0000000000..7da14f6520
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.90e6ed4e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP 90e6ed4e",
+  "killed_by": "tests/features_model.py",
+  "old": "    floor_temp = np.minimum(T_upper, T_slab)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`floor_temp = (T_upper)`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a1b52744.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a1b52744.json
new file mode 100644
index 0000000000..23d9c9a5c6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a1b52744.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP a1b52744",
+  "killed_by": "tests/features_model.py",
+  "old": "         (np.maximum(0.0, ua_floor * (flow_set - T_slab)), T_slab)],",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`((0.0), T_slab)],`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a7e43078.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a7e43078.json
new file mode 100644
index 0000000000..3904ae430c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.CLAMP_DROP.a7e43078.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift CLAMP_DROP a7e43078",
+  "killed_by": "tests/features_model.py",
+  "old": "        [(np.maximum(0.0, ua_rad * (flow_set - T_upper)), T_upper),",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`[((0.0), T_upper),`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.RETURN_DEL.319cc177.json b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.RETURN_DEL.319cc177.json
new file mode 100644
index 0000000000..668506062d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/valve_store.py/two_zone_lift.RETURN_DEL.319cc177.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:two_zone_lift RETURN_DEL 319cc177",
+  "killed_by": "tests/features_model.py",
+  "old": "    return st_rad, st_floor, src_rad, src_floor",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_charge_demand.CMP_BOUND.58cc0276.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_charge_demand.CMP_BOUND.58cc0276.json
similarity index 67%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_charge_demand.CMP_BOUND.58cc0276.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_charge_demand.CMP_BOUND.58cc0276.json
index 615c1a98ac..9efc854d22 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_charge_demand.CMP_BOUND.58cc0276.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_charge_demand.CMP_BOUND.58cc0276.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_charge_demand CMP_BOUND 58cc0276",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_charge_demand CMP_BOUND 58cc0276",
   "killed_by": "tests/features.py",
   "old": "    if need_kw <= 0.0:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if need_kw < 0.0:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_charge_demand.GUARD_OFF.58cc0276.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_charge_demand.GUARD_OFF.58cc0276.json
similarity index 66%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_charge_demand.GUARD_OFF.58cc0276.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_charge_demand.GUARD_OFF.58cc0276.json
index 9579dafa8b..39400de595 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_charge_demand.GUARD_OFF.58cc0276.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_charge_demand.GUARD_OFF.58cc0276.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_charge_demand GUARD_OFF 58cc0276",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_charge_demand GUARD_OFF 58cc0276",
   "killed_by": "tests/stress.py",
   "old": "    if need_kw <= 0.0:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/stress.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_flow_set.GUARD_OFF.d85c286a.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_flow_set.GUARD_OFF.d85c286a.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_valve_flow_set.GUARD_OFF.d85c286a.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_flow_set.GUARD_OFF.d85c286a.json
index 81c6f49837..32ffcc725f 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_flow_set.GUARD_OFF.d85c286a.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_flow_set.GUARD_OFF.d85c286a.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_flow_set GUARD_OFF d85c286a",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_flow_set GUARD_OFF d85c286a",
   "killed_by": "tests/features.py",
   "old": "    if not p.two_zone_enabled:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=6."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_flow_set.GUARD_OFF.ed2b88db.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_flow_set.GUARD_OFF.ed2b88db.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/thermal_model.py/_valve_flow_set.GUARD_OFF.ed2b88db.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_flow_set.GUARD_OFF.ed2b88db.json
index cfe482ead5..b6e3f31117 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/_valve_flow_set.GUARD_OFF.ed2b88db.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_flow_set.GUARD_OFF.ed2b88db.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_flow_set GUARD_OFF ed2b88db",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_flow_set GUARD_OFF ed2b88db",
   "killed_by": "tests/features.py",
   "old": "    elif p.slab_fed_direct:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_hold_temperature.CLAMP_DROP.4f2d48ae.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_hold_temperature.CLAMP_DROP.4f2d48ae.json
similarity index 74%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_hold_temperature.CLAMP_DROP.4f2d48ae.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_hold_temperature.CLAMP_DROP.4f2d48ae.json
index b3713e87d0..19e5f0741f 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_hold_temperature.CLAMP_DROP.4f2d48ae.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_hold_temperature.CLAMP_DROP.4f2d48ae.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_hold_temperature CLAMP_DROP 4f2d48ae",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_hold_temperature CLAMP_DROP 4f2d48ae",
   "killed_by": "tests/features.py",
   "old": "        min(t, p.buffer_max_temp) for _, top, zone in circuits for t in (top, zone)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`(t) for _, top, zone in circuits for t in (top, zone)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_hold_temperature.RETURN_DEL.0b22e8fe.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_hold_temperature.RETURN_DEL.0b22e8fe.json
similarity index 71%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_hold_temperature.RETURN_DEL.0b22e8fe.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_hold_temperature.RETURN_DEL.0b22e8fe.json
index 62f2f9751b..de007f50cb 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_hold_temperature.RETURN_DEL.0b22e8fe.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_hold_temperature.RETURN_DEL.0b22e8fe.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_hold_temperature RETURN_DEL 0b22e8fe",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_hold_temperature RETURN_DEL 0b22e8fe",
   "killed_by": "tests/features.py",
   "old": "    return float(np.interp(need_kw, [_circuit_draw(circuits, k) for k in kinks], kinks))",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_top_draw.RETURN_DEL.21d92eb4.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_top_draw.RETURN_DEL.21d92eb4.json
similarity index 71%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_top_draw.RETURN_DEL.21d92eb4.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_top_draw.RETURN_DEL.21d92eb4.json
index ea6965068f..9b776a0ae6 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_top_draw.RETURN_DEL.21d92eb4.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_top_draw.RETURN_DEL.21d92eb4.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_top_draw RETURN_DEL 21d92eb4",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_top_draw RETURN_DEL 21d92eb4",
   "killed_by": "tests/features.py",
   "old": "    return _circuit_draw(circuits, model.params.buffer_max_temp)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_top_equilibrium.CLAMP_DROP.530a5658.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_top_equilibrium.CLAMP_DROP.530a5658.json
similarity index 77%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_top_equilibrium.CLAMP_DROP.530a5658.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_top_equilibrium.CLAMP_DROP.530a5658.json
index 2cb06d04e9..76e1a38dab 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_top_equilibrium.CLAMP_DROP.530a5658.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_top_equilibrium.CLAMP_DROP.530a5658.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_top_equilibrium CLAMP_DROP 530a5658",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_top_equilibrium CLAMP_DROP 530a5658",
   "killed_by": "tests/features.py",
   "old": "    t_rad, t_floor = min(top_rad, p.buffer_max_temp), min(top_floor, p.buffer_max_temp)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`t_rad, t_floor = (top_rad), min(top_floor, p.buffer_max_temp)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/valve_top_equilibrium.GUARD_OFF.43d78bdc.json b/tests/mutation_ledger/killed_by/valve_store.py/valve_top_equilibrium.GUARD_OFF.43d78bdc.json
similarity index 68%
rename from tests/mutation_ledger/killed_by/thermal_model.py/valve_top_equilibrium.GUARD_OFF.43d78bdc.json
rename to tests/mutation_ledger/killed_by/valve_store.py/valve_top_equilibrium.GUARD_OFF.43d78bdc.json
index 878e599b52..67b7186f7e 100644
--- a/tests/mutation_ledger/killed_by/thermal_model.py/valve_top_equilibrium.GUARD_OFF.43d78bdc.json
+++ b/tests/mutation_ledger/killed_by/valve_store.py/valve_top_equilibrium.GUARD_OFF.43d78bdc.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_top_equilibrium GUARD_OFF 43d78bdc",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_top_equilibrium GUARD_OFF 43d78bdc",
   "killed_by": "tests/features.py",
   "old": "    if upper >= t_rad or slab >= t_floor:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.5bd5b2b0.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.5bd5b2b0.json
new file mode 100644
index 0000000000..cf1ac8a16f
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.5bd5b2b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 5bd5b2b0",
+  "old": "        ) / max(dt, 1e-6)",
+  "reason": "Dropping `max(dt, 1e-6)` from the wood store's availability bound (`avail_wood`, two-tank branch) changes the arithmetic only for a sub-step shorter than 1e-6 h, the same shape as the heat-pump side's bound triaged under 673651e9: at dt = 0 every state increment is multiplied by dt, and for 0 < dt < 1e-6 h a separation needs the wood tank within C_w*1e-6*drawn of its floor. No killing input was found; the sibling's parity probes (dt_hours 1e-7..1e-9) cover the same expression. The bound sits in `_valve_two_zone_batch`, lifted out of `simulate_trajectory_batch` unchanged by R11-OUTSIDE-HYBRID-SOURCE (#4001, Markus8510), which re-keyed the site; mutation-autofix reported it alive at eaaca4829d (run 47525773240), and a hand drive against tests/features_model.py left it alive at 759b97a991.",
+  "verdict": "gap"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.8291ce8c.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9.json
similarity index 90%
rename from tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.8291ce8c.json
rename to tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9.json
index 99e7abb240..5baf5e0ff2 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/ThermalModel.simulate_trajectory_batch.CLAMP_DROP.8291ce8c.json
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 8291ce8c",
-  "old": "                                / max(dt, 1e-6)",
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 673651e9",
+  "old": "            / max(dt, 1e-6)",
   "reason": "Alive in the 2026-12-02 01:05 UTC nightly's mutation-ledger shards (run 46784374957, every driver whose closure holds the file) and re-driven at 7c9ffb60 by `mutation_table.py --anchor` against tests/guard_pins.py. Dropping `max(dt, 1e-6)` from the heat-pump side's availability bound (`avail_hp`) changes the arithmetic only for a sub-step shorter than 1e-6 h. At dt = 0 the mutant's 0/0 NaN reaches only `delivered`. There the selectors `drawn > delivered` and `delivered <= 0` both read False, so no scaling and no zeroing happen. The original also leaves deliveries unscaled whenever the store can back them, and every state increment is multiplied by dt = 0, so the trajectories are identical. The scalar twin `_valve_two_zone_delivery` keeps the clamp, so a separation needs a bitwise batch/scalar parity run at 0 < dt < 1e-6 h with the buffer within C_buf*1e-6*drawn of its floor. Parity probes at dt_hours 1e-7..1e-9 with buffer offsets 0..1e-3 K on a two-tank valved house (tests/profiles house, MODE_MANUAL) stayed bitwise equal under the mutant: no killing input was found.",
   "verdict": "gap"
 }
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9~2.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9~2.json
new file mode 100644
index 0000000000..3c039ad854
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.673651e9~2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP 673651e9#2",
+  "old": "            / max(dt, 1e-6)",
+  "reason": "The second `/ max(dt, 1e-6)` in the scope, the single-store branch's `available`: dropping the clamp changes the arithmetic only for a sub-step shorter than 1e-6 h, the argument of the first occurrence's triage (673651e9, `avail_hp`) word for word, the expression being the same with the store's own capacity. No killing input was found. The bound sits in `_valve_two_zone_batch`, lifted out of `simulate_trajectory_batch` unchanged by R11-OUTSIDE-HYBRID-SOURCE (#4001, Markus8510), which re-keyed the site; mutation-autofix reported it alive at eaaca4829d (run 47525773240), and a hand drive against tests/features_model.py left it alive at 759b97a991.",
+  "verdict": "gap"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.e11a9a3f.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.e11a9a3f.json
new file mode 100644
index 0000000000..83b18e0f82
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CLAMP_DROP.e11a9a3f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CLAMP_DROP e11a9a3f",
+  "old": "            drawn, np.maximum(available, 0.0)",
+  "reason": "Equivalent: with the clamp dropped, a negative `available` makes `delivered` negative instead of 0. Both values read the same through every use: `cond_scale` needs `delivered > 0.0` (False for either), and `zero` is 0.0 for `delivered <= 0.0` (True for either), so `q_rad` and `q_floor` are zeroed alike; `delivered` is not returned. The bound sits in `_valve_two_zone_batch`, lifted out of `simulate_trajectory_batch` unchanged by R11-OUTSIDE-HYBRID-SOURCE (#4001, Markus8510), which re-keyed the site; mutation-autofix reported it alive at eaaca4829d (run 47525773240), and a hand drive against tests/features_model.py left it alive at 759b97a991.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.1e248bc9.json b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.1e248bc9.json
new file mode 100644
index 0000000000..15d8932cab
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/thermal_model.py/_valve_two_zone_batch.CMP_BOUND.1e248bc9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_valve_two_zone_batch CMP_BOUND 1e248bc9",
+  "old": "    cond_scale = (drawn > delivered) & (delivered > 0.0)",
+  "reason": "Equivalent, both mutants of the line. `drawn >= delivered` adds only drawn == delivered, where `scale` is delivered / drawn = 1.0 exactly (x / x is 1.0 for any finite non-zero float), so q * 1.0 is unchanged. `delivered >= 0.0` adds only delivered == 0, where `scale` is 0 / drawn = 0.0 (drawn > 0 in the selected arm) and `zero` is 0.0 already, so the product is 0.0 either way. The bound sits in `_valve_two_zone_batch`, lifted out of `simulate_trajectory_batch` unchanged by R11-OUTSIDE-HYBRID-SOURCE (#4001, Markus8510), which re-keyed the site; mutation-autofix reported it alive at eaaca4829d (run 47525773240), and a hand drive against tests/features_model.py left it alive at 759b97a991.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/@module.GUARD_OFF.e1433e05.json b/tests/mutation_ledger/survivor_triage/valve_store.py/@module.GUARD_OFF.e1433e05.json
new file mode 100644
index 0000000000..fa91261885
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/@module.GUARD_OFF.e1433e05.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:<module> GUARD_OFF e1433e05",
+  "old": "if TYPE_CHECKING:",
+  "reason": "Equivalent (GUARD_OFF, `if TYPE_CHECKING:` -> `if False:`): the block imports ThermalModel, ThermalParameters and ThermalState for annotations only, and the module has `from __future__ import annotations`, so no annotation is evaluated at run time and no name the block binds is read outside one; the import exists for type checkers, which read the source, not the run. Survival measured by `tools/audit/seat/mutant_run.py --spec` against the R11-OUTSIDE-HYBRID-SOURCE block of tests/features.py, which kills every other arm of the same expression.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.ebabcabd.json b/tests/mutation_ledger/survivor_triage/valve_store.py/_tank_bounded_draw.CLAMP_DROP.ebabcabd.json
similarity index 93%
rename from tests/mutation_ledger/survivor_triage/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.ebabcabd.json
rename to tests/mutation_ledger/survivor_triage/valve_store.py/_tank_bounded_draw.CLAMP_DROP.ebabcabd.json
index 7e0d4a998e..677747fbd0 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/_tank_bounded_draw.CLAMP_DROP.ebabcabd.json
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/_tank_bounded_draw.CLAMP_DROP.ebabcabd.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_tank_bounded_draw CLAMP_DROP ebabcabd",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:_tank_bounded_draw CLAMP_DROP ebabcabd",
   "old": "        / max(dt_hours, 1e-6)",
   "reason": "Equivalent on every reachable input (CLAMP_DROP, `max(dt_hours, 1e-6)` -> `dt_hours`): the floor binds only for dt_hours < 1e-6 h (3.6 ms). `_tank_bounded_draw` is called only from `_single_valve_rates`, which both the scalar step and `simulate_trajectory_batch` call. Every production caller of the step, named (fix review 1 of #2887): the plan's trajectories pass the plan step, 0.25 h by default, or its sub-step dt_hours / n_sub with n_sub >= 1; diagnosis.py's replay maps a missing or zero dt to 0.25; sysid refuses dts <= 1e-3 h; and the coordinator's interval replay (`_propagated_slab` -> `_replay_interval`) passes the wall time elapsed between two coordinator updates, guarded `0.0 < dt_h`, so a zero never reaches it and a positive one is the gap between two serialized update cycles, each of which reads every input and runs the model, far above 3.6 ms. The mutant is not equivalent on the whole domain: through the public `simulate_step` it diverges at dt_hours <= 1e-7 h and goes NaN at 0 (the reviewer's dt_floor_probe); neither input is produced by a caller above, which is the whole of the equivalence claim. The same unreachable divisor floor in tariff.py `_window_means_batch` is triaged equivalent for the same reason. Survival measured by the `mutation-pins` drive of run 40574874260 at cd731ff0d1ec231db24054d197c5a86d0f9d5757 (24 drivers in play, every one whose closure holds thermal_model.py, null control NULL_COMMENT surviving every driver), shard job 122440356297: `thermal_model.py:1720 CLAMP_DROP -- lives` (unchanged line; moved to 1727 by the merge of origin/main).",
   "verdict": "equivalent"
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_buffer_capacity.CMP_BOUND.c7ca72ab.json b/tests/mutation_ledger/survivor_triage/valve_store.py/buffer_capacity.CMP_BOUND.c7ca72ab.json
similarity index 92%
rename from tests/mutation_ledger/survivor_triage/thermal_model.py/_buffer_capacity.CMP_BOUND.c7ca72ab.json
rename to tests/mutation_ledger/survivor_triage/valve_store.py/buffer_capacity.CMP_BOUND.c7ca72ab.json
index 9aa17439c2..4cd001592e 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/_buffer_capacity.CMP_BOUND.c7ca72ab.json
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/buffer_capacity.CMP_BOUND.c7ca72ab.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_buffer_capacity CMP_BOUND c7ca72ab",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:buffer_capacity CMP_BOUND c7ca72ab",
   "old": "    return 0.04 if c_buf < 1e-6 else c_buf",
   "reason": "Equivalent on every reachable input (CMP_BOUND, `c_buf < 1e-6` -> `c_buf <= 1e-6`): the arms differ only at c_buf == 1e-6 exactly, where the mutant returns the 35 L fallback 0.04 instead of 1e-6. c_buf is `ThermalParameters.buffer_tank_thermal_mass` = buffer_tank_volume * WATER_SPECIFIC_HEAT (0.00116 kWh/L/K); every writer of the volume is the options selector `_number(10, 1500, 5, 'L')` (config_flow.py, both the building step and the topology form), the quick-setup constant or DEFAULT_BUFFER_TANK_VOLUME (35 L), so c_buf >= 0.0116 kWh/K on every configured install, and the zero a test fixture may set takes the fallback in both arms. A volume of exactly 1e-6 / 0.00116 L (8.6e-4 L) is the only way in, and no selector reaches it. Survival measured by the `mutation-pins` drive of run 40574874260 at cd731ff0d1ec231db24054d197c5a86d0f9d5757 (24 drivers in play, every one whose closure holds thermal_model.py, null control NULL_COMMENT surviving every driver), shard job 122440356132: `thermal_model.py:1677 CMP_BOUND -- lives` (the line is unchanged since; the merge of origin/main moved it to 1684).",
   "verdict": "equivalent"
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CLAMP_DROP.bb4bd647.json b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CLAMP_DROP.bb4bd647.json
new file mode 100644
index 0000000000..ad11be97b4
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CLAMP_DROP.bb4bd647.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CLAMP_DROP bb4bd647",
+  "old": "        return_c = flow_c - np.maximum(0.0, flow_c - zone_c) * spread_ratio",
+  "reason": "Equivalent on every reachable input (CLAMP_DROP, `np.maximum(0.0, flow_c - zone_c)` -> `flow_c - zone_c`): the arms differ only where the zone is above the flow, and there every caller's circuit heat is zero (single_valve_rates and two_zone_lift pass q_kw = max(0, ua * (flow - zone))), so the store share and the source share are both that zero times a finite share. Survival measured by `tools/audit/seat/mutant_run.py --spec` against the R11-OUTSIDE-HYBRID-SOURCE block of tests/features.py, which kills every other arm of the same expression.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.4ad76652.json b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.4ad76652.json
new file mode 100644
index 0000000000..71be608687
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.4ad76652.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CMP_BOUND 4ad76652",
+  "old": "        source.capacity_kw / np.where(total_kw > 0.0, total_kw, 1.0),",
+  "reason": "Equivalent on every input (CMP_BOUND on the divisor's guard, `total_kw > 0.0` -> `>=`): the arms differ only at total_kw == 0.0, where the outer selector needs total_kw > capacity_kw and capacity_kw > 0 (source_active gates every caller), so this arm is never selected there. Survival measured by `tools/audit/seat/mutant_run.py --spec` against the R11-OUTSIDE-HYBRID-SOURCE block of tests/features.py, which kills every other arm of the same expression.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.652d1bdd.json b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.652d1bdd.json
new file mode 100644
index 0000000000..8b30f870c3
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.652d1bdd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CMP_BOUND 652d1bdd",
+  "old": "            (np.minimum(tank_c, lift_c) - return_c) / np.where(span_k > 0.0, span_k, 1.0),",
+  "reason": "Equivalent on every input (CMP_BOUND on the inner selector, `span_k > 0.0` -> `span_k >= 0.0`): the arms differ only at span_k == 0.0, where the outer selector (`span_k > 0.0`) takes the constant 1.0 and discards this arm's value whatever it is. Survival measured by `tools/audit/seat/mutant_run.py --spec` against the R11-OUTSIDE-HYBRID-SOURCE block of tests/features.py, which kills every other arm of the same expression.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.97ed481a.json b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.97ed481a.json
new file mode 100644
index 0000000000..4f89bdc7c8
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.97ed481a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CMP_BOUND 97ed481a",
+  "old": "            span_k > 0.0,",
+  "reason": "Equivalent on every reachable input (CMP_BOUND, `span_k > 0.0` -> `span_k >= 0.0` in the share's outer selector): the arms differ only at span_k == 0.0 exactly, where the mutant takes (min(tank, lift) - return) / 1.0 in place of the share 1.0. The return is the flow less max(0, flow - zone) times spread over design difference, so return <= flow <= lift, and span_k = lift - return is zero only when the lift is the flow (no hold above the curve) and the circuit's flow-to-zone difference is not positive, where its emitter heat q_kw is max(0, ua * (flow - zone)) = 0; both arms are then multiplied by q_kw = 0 for the store and the source. Survival measured by `tools/audit/seat/mutant_run.py --spec` (mutant span_guard) against the R11-OUTSIDE-HYBRID-SOURCE features block, which kills the inner selector's const swap and every other arm of the share.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.a755384a.json b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.a755384a.json
new file mode 100644
index 0000000000..87cfe1fa79
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.a755384a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CMP_BOUND a755384a",
+  "old": "        total_kw > source.capacity_kw,",
+  "reason": "Equivalent on every input (CMP_BOUND, `total_kw > capacity` -> `>=`): the arms differ only at total_kw == capacity_kw exactly, where the clip is capacity / total = 1.0 exactly and the unclipped arm is 1.0. Survival measured by `tools/audit/seat/mutant_run.py --spec` against the R11-OUTSIDE-HYBRID-SOURCE block of tests/features.py, which kills every other arm of the same expression.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.e61fd354.json b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.e61fd354.json
new file mode 100644
index 0000000000..5bca81e4ce
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/series_lift.CMP_BOUND.e61fd354.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:series_lift CMP_BOUND e61fd354",
+  "old": "    scale = np.where(drawn > bounded, bounded / np.where(drawn > 0.0, drawn, 1.0), 1.0)",
+  "reason": "Equivalent on every input (CMP_BOUND on the divisor's guard, `drawn > 0.0` -> `>=`): the arms differ only at drawn == 0.0, where the bound gives bounded = min(0, max(available, 0)) = 0 = drawn, so the outer selector (`drawn > bounded`) takes 1.0 and discards this arm. Survival measured by `tools/audit/seat/mutant_run.py --spec` against the R11-OUTSIDE-HYBRID-SOURCE block of tests/features.py, which kills every other arm of the same expression.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/_single_valve_rates.CLAMP_DROP.31345538.json b/tests/mutation_ledger/survivor_triage/valve_store.py/single_valve_rates.CLAMP_DROP.31345538.json
similarity index 94%
rename from tests/mutation_ledger/survivor_triage/thermal_model.py/_single_valve_rates.CLAMP_DROP.31345538.json
rename to tests/mutation_ledger/survivor_triage/valve_store.py/single_valve_rates.CLAMP_DROP.31345538.json
index 5f66f093bb..2c96f78088 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/_single_valve_rates.CLAMP_DROP.31345538.json
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/single_valve_rates.CLAMP_DROP.31345538.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:_single_valve_rates CLAMP_DROP 31345538",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:single_valve_rates CLAMP_DROP 31345538",
   "old": "    dT_cap = headroom_k / max(dt_hours, 1e-6)",
   "reason": "Equivalent on every reachable input (CLAMP_DROP, `max(dt_hours, 1e-6)` -> `dt_hours`), for the reason `_tank_bounded_draw`'s identical floor is: the floor binds only for dt_hours < 1e-6 h (3.6 ms). Every production caller of the step, named (fix review 1 of #2887): the plan's trajectories pass the plan step, 0.25 h by default, or its sub-step dt_hours / n_sub with n_sub >= 1; diagnosis.py's replay maps a missing or zero dt to 0.25; sysid refuses dts <= 1e-3 h; and the coordinator's interval replay (`_propagated_slab` -> `_replay_interval`) passes the wall time elapsed between two coordinator updates, guarded `0.0 < dt_h`, so a zero never reaches it and a positive one is the gap between two serialized update cycles, each of which reads every input and runs the model, far above 3.6 ms. The mutant is not equivalent on the whole domain: through the public `simulate_step` it diverges at dt_hours <= 1e-7 h and goes NaN at 0 (the reviewer's dt_floor_probe); neither input is produced by a caller above, which is the whole of the equivalence claim. Survival measured by the `mutation-pins` drive of run 40574874260 at cd731ff0d1ec231db24054d197c5a86d0f9d5757 (24 drivers in play, every one whose closure holds thermal_model.py, null control NULL_COMMENT surviving every driver), shard job 122440356131: `thermal_model.py:1749 CLAMP_DROP -- lives`, on the line before it was split -- `np.maximum(0.0, p.buffer_max_temp - T_buf) / max(dt_hours, 1e-6)`, whose second site is this mutant; the split (bcffa2649) moves the clamp to its own line `headroom_k = ...` with bit-identical arithmetic, so the mutant evaluates the same expression. The split exists so this mark does not cover the clamp, which tests/features.py kills (the same drive: `1749 CLAMP_DROP -- killed by tests/features.py, but its anchor also covers a site no run killed`); `mutation-autofix` pins the clamp's own anchor.",
   "verdict": "equivalent"
diff --git a/tests/mutation_ledger/survivor_triage/thermal_model.py/valve_top_equilibrium.CMP_BOUND.43d78bdc.json b/tests/mutation_ledger/survivor_triage/valve_store.py/valve_top_equilibrium.CMP_BOUND.43d78bdc.json
similarity index 84%
rename from tests/mutation_ledger/survivor_triage/thermal_model.py/valve_top_equilibrium.CMP_BOUND.43d78bdc.json
rename to tests/mutation_ledger/survivor_triage/valve_store.py/valve_top_equilibrium.CMP_BOUND.43d78bdc.json
index 1fd0a9b988..8de0a04e27 100644
--- a/tests/mutation_ledger/survivor_triage/thermal_model.py/valve_top_equilibrium.CMP_BOUND.43d78bdc.json
+++ b/tests/mutation_ledger/survivor_triage/valve_store.py/valve_top_equilibrium.CMP_BOUND.43d78bdc.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:valve_top_equilibrium CMP_BOUND 43d78bdc",
+  "anchor": "custom_components/heatpump_optimizer/valve_store.py:valve_top_equilibrium CMP_BOUND 43d78bdc",
   "old": "    if upper >= t_rad or slab >= t_floor:",
   "reason": "Equivalent on every reachable input, and measured (CMP_BOUND on either comparison). The arms differ only where a solved zone equals its circuit's top to the last bit: that circuit then draws exactly 0, the affine solve and the plant's clipped draw agree, and either return (the equilibrium or the level bisection's fallback) is the plant's own state at that boundary. The guard itself is killed (GUARD_OFF, the sunlit 3 C curve case in the group's block); `tools/audit/seat/mutant_run.py --diff` reads this bound SURVIVED.",
   "verdict": "equivalent"


## Review scope: delta (later round over the reviewed head a2272f6e080eeba72ec2a57cc1a4088b943b99ac)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at a2272f6e080eeba72ec2a57cc1a4088b943b99ac
Fix review: merge a2272f6e080eeba72ec2a57cc1a4088b943b99ac

bus-nonce: 8b1d46231d1fc2a0128a1c7a6f260087

Round 2 of this review: a delta round over the reviewed head 6afe7c97e4f808a7a50b7463b8b1e4163e252ef1, with the hand resolution at 262c2bbb03 reviewed as the fire note asks. The tree at a2272f6e is the same as at 262c2bbb03 (`git diff --stat 262c2bbb a2272f6e` is empty).

## Previous findings

- Block 1, `class-open: axis d12 unenumerated`: resolved. The body now has a `## D12 combination matrix` covering every row round 1 named. The combi store with `buffer_exo_kw` travelling beside the source, scalar and batch, at one and two sub-steps, is checked. So are free heat of 3 kW with the source, a separate tank charging 0 and 1 kW, and a wood probe on a single-zone valve. Cooling, control surface and the optional sensors are stated as not reached, with the reason for each. I re-drove two of the body's D12 mutants at this head, and each fails the `hybrid source, D12 rows ...` check alone (`1 of 76`). The first is `thermal_model.py:417` `elif self.wood_tank_configured:`. The second is `thermal_model.py:4496` `exo_i = 0.0` (ev/hand_mutants.txt).
- Block 2, `mutation-vacuous`: resolved. `vacuous_probe.py --repo . --head HEAD --base f6ac703681 --body <live body>` at this head prints `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (24 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- The round-1 finding on stale hand-mutant counts: resolved. The body's counts are re-taken. I re-drove `* spread_ratio` dropped at `valve_store.py:386` and got `5 of 76 FEATURE CHECKS (MODEL SEAM) FAILED`, as the body says.

## Evidence

- RESULT resolution: only one merge in 6afe7c97..a2272f6e differs from git's automatic merge tree: 262c2bbb03. For every other merge, `git diff <merge-tree of its parents> <merge>` is empty. The diff from 262c2bbb03 to the automatic tree f03ddb64 (`git merge-tree --write-tree 03ae7b79 f6ac703681`) is 3 files, +11/−309 (ev/resolution_vs_auto.diff).
  - `thermal_model.py`, −299: this is main's conflicted copy of the valve-store block (`_valve_ua` through `valve_charge_demand`, and the batch two-zone branch) that this PR moved into `valve_store.py`. The resolution drops it.
  - `valve_store.py`: two loss lines switch from `TANK_ROOM_AMBIENT_TEMP` to `p.tank_room_temp`, and the now-unused aliased import is removed.
  - `tests/features_model.py`: the conflict markers go, both sides' sections are kept, and the tank-room census drivers are re-pointed at `valve_store`. A driver is added for `_valve_two_zone_batch`.
- RESULT #4113 preserved: I compared #4113's own edit lines in `thermal_model.py` (`git diff 3f27f27d60 f6ac703681`) with the lines this merge brings into the PR's `thermal_model.py` (`git diff 03ae7b79 262c2bbb`). The only differences are two lines that now sit in `valve_store.py`: `single_valve_rates` `T_buf - p.tank_room_temp` and `valve_charge_demand` `loss = ... (tank - p.tank_room_temp)`. There is also one re-indented `T_wood - p.tank_room_temp`, which is in `_valve_two_zone_batch` because the PR moved the batch branch there (ev/4113_lines_vs_merge_thermal.txt). Every other #4113 line is present in `thermal_model.py`. At this head, `git grep TANK_ROOM_AMBIENT_TEMP custom_components` finds only the constant's definition and the two dataclass defaults, the state #4113's own first check pins.
- RESULT #4113's checks at the head: all 25 of the `every tank loses standing heat to the room it stands in (R11-D12-tank-ambient)` section print `ok`. That includes the AST census (`the census drives exactly the readers the AST enumerates`) and its physics check (ev/4113_section_head.txt). Because the census enumerates readers by AST, it would refuse a moved reader left unpointed. It passes with the readers now in `valve_store`.
- RESULT resolution mutants, each `PYTHONPATH=tests/hastub python3 tests/features_model.py` with the file restored afterwards (ev/hand_mutants.txt):
  - `valve_store.py:120` `T_buf - 20.0`: `3 of 76 FAILED` (`a colder room ends every modelled buffer colder ...`, census coverage, census physics).
  - `valve_store.py:281` `tank - 20.0`: `2 of 76 FAILED`.
  - Both together: `3 of 76 FAILED`.
  #4113's checks therefore guard the moved copies.
- RESULT no behaviour of either side dropped: I ran `features_model.py` at each parent, 03ae7b79 (`ALL 51 ... PASSED`) and f6ac703681 (`ALL 66 ... PASSED`), and at the head. The sorted union of the parents' check names has 76 entries and equals the head's set exactly (`comm -3` is empty; ev/checks_*.txt, ev/union.txt).
- RESULT kernels: `PYTHONPATH=tests/hastub bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_model.py` printed `ALL 76 FEATURE CHECKS (MODEL SEAM) PASSED` four times, then `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels_features_model.txt). A first attempt without the hastub path failed on `ModuleNotFoundError: homeassistant` under every kernel. That was a harness setup error, not a result; the run above supersedes it.
- RESULT drift: in a clean worktree at the head, `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all origin/main` printed `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, rc 0 (ev/env_drift_all_clean.txt). An earlier run shared a worktree with my hand mutants and timed out. I discarded it.
- RESULT untouched: `git diff --stat f6ac703681...a2272f6e -- VERSION RELEASE_NOTES.md custom_components/heatpump_optimizer/manifest.json tests/golden/` prints nothing. The delta's `VERSION` and notes lines are main's v10.2.1 stamp, which arrived through the merge.
- RESULT merge: `git merge-tree --write-tree origin/main a2272f6e` at origin/main 8a9c9a5e54 exits 0 (ev/merge_tree.txt).
- RESULT ci: `merge_train.py classify a2272f6e --pr 4106` printed `GREEN a2272f6e080eeba72ec2a57cc1a4088b943b99ac pending: none red: none` at the start and again before this verdict (ev/classify.txt). There are no owed reds (`owed-reds`: `tests / mutation`, `tests / typing`, `validate / validate-hacs`, all green), so no `## Red checks` answer is due.
- RESULT head: the live PR head read over REST is `a2272f6e080eeba72ec2a57cc1a4088b943b99ac`, the head I measured (ev/HEAD.txt).
- Scope: the production part of the delta, beyond main's own merged changes, is the resolution's two `valve_store.py` loss lines and the removed import. The 309 removed lines are copies this PR had already moved. Nothing outside the resolution is widened.
- `review_packet.py` refused `head-ready` because its classify read used GraphQL (HTTP 403). It still wrote the packet (ev/review-packet.md). I re-read the live checks with `merge_train.py classify`, which reads GREEN.
- Not re-run: the gate, the mutation table and `tests/features.py`. I cite CI's runs, which are green at this head.

## Findings

- D12 crossing introduced by this merge: #4113's tank-room option now reaches the source law, because `q_buf_loss` (`valve_store.py:117-119`, read against `p.tank_room_temp`) feeds `_tank_bounded_draw` inside the lifted branch of `single_valve_rates`. The census drives every reader only with the source off, so no check covers a room other than 20 °C with the source on. The body declares this row not added and carries it. Tank-room temperature is not one of the owner order's enumerated axes, so this does not block. Part 3's matrix, where a caller first passes a source, should add a source-on row in an 8 °C room, re-measured at its own base. Carry: R11-OUTSIDE-HYBRID-SOURCE

## Delta diff: git diff a2272f6e080eeba72ec2a57cc1a4088b943b99ac 4905ff6a6e60f36c79b7034c4427e5696926ac3e
diff --git a/README.md b/README.md
index ab79e362a2..31517943a6 100644
--- a/README.md
+++ b/README.md
@@ -755,11 +755,18 @@ and apply no heat.
 
 **Block DHW** and **Block Space Heating** are the opposite, for two hours: the blocked duty is held at zero and the pump arbiter drops it. The
 later press wins when a block and a boost share a channel. A safety floor
-releases the block and the switch says why: an anti-legionella cycle that is
+holds the block off while it acts, and the switch says why: an anti-legionella cycle that is
 due or a disinfection hold, the tank at its minimum inside a demand window,
 the room at the economy floor, the house below its plan while it is cold
-outside, a measurement experiment, or a stale plan. A block does not switch
-the heat pump's supply off.
+outside, a measurement experiment, or a stale plan. The block then resumes for
+what is left of its period. Frost hold, fault hold and the supply minimum
+run/pause keep acting over a block. A block of one duty does not switch
+the heat pump's supply off; a block of every duty the install has (both
+switches, or the card's block panel) does, and that is the only way it stops
+cooling, so cooling can only be stopped through a configured supply switch. The `set_boost` service with `block: true` and `channel: all`
+blocks heating, cooling and hot water together for 15 to 480 minutes (`extend`
+adds to it, `active: false` clears it); the switches stay two-hour switches per
+channel.
 
 **External Heat Block Override** keeps the plan from holding back while
 external heat (a wood fire) is detected: the fire stays detected and shown, but
diff --git a/RELEASE_NOTES.md b/RELEASE_NOTES.md
index d3bbccce74..7a70ea38d0 100644
--- a/RELEASE_NOTES.md
+++ b/RELEASE_NOTES.md
@@ -1,3 +1,33 @@
+## v10.2.2
+
+**Patch stamp: 24 merges since v10.2.1 (`git log --first-parent --format=%s v10.2.1..HEAD | grep -c '#'`): heat measured by a flow meter feeds the COP learner; a heat block now holds the supply write through the block; a tank's standing loss is taken against its own room; no space-circuit writer writes while the pump is cooling; the rest is tests and tooling.**
+
+No action is needed to update.
+
+### Integration changes
+
+- #4108 Flow-meter heat (R11-OWNER-FLOW-METER-HEAT): heat measured from a mapped flow meter is read as measured heat for the COP learner.
+- #3907 Start approach (R11-OUTSIDE-START-APPROACH): a space run's approach to its floor is learned and priced in the plan.
+- #4097 Heat block: the supply write is held through a block, and the block is reported on its panel.
+- #4113 Tank ambient (R11-D12-tank-ambient): a tank's standing loss is taken against its own room, not a fixed 20 C.
+- #4114 Cooling writers (R11-D12-cooling-writers): no space-circuit writer writes while the pump reads cooling.
+- #4112 Wood/heat-pump tank probe (R11-D12-wood-hp-tank-probe): the external-heat detector reads the tank level only from a probe.
+- #4116 Card buffer label (R11-D12-card-buffer-label): the setup diagram names the buffer by the model's own buffer rule.
+
+### Evidence, tests and tooling
+
+No change to the integration's behaviour.
+
+- #4128, #4137, #4135, #4126, #4134, #4124, #4122, #4121 mutation pins for binary_sensor, device prefill, prefill offer, pump arbiter, legionella, frontend, services and climate.
+- #4115, #4107 instrument head readiness, parts 4 and 3.
+- #4111 predictor residue.
+- #4099 relay: a conflicted update goes to the fixer, a disposed refusal is not re-run.
+- #4103 merge train, part 3.
+- #4079 record beat reads the thread.
+- #4109 fixer policy for generalization (D12).
+- #4096 DX0 mirror: a 30-day default window.
+- #4131 record: delivery rows (autofix).
+
 ## v10.2.1
 
 **Patch stamp: 8 merges since v10.2.0 (`git log --first-parent --merges --format=%h v10.2.0..HEAD | wc -l`): you can now give the optimizer your heat pump's own COP performance map in place of the nominal COP curve; on a combi tank the hot-water cost and energy figures now count hot water by use, so space heat drawn from the tank is counted as space heating; the rest is tooling work.**
diff --git a/VERSION b/VERSION
index 26ee5b054e..68e8fcedcb 100644
--- a/VERSION
+++ b/VERSION
@@ -1 +1 @@
-10.2.1
+10.2.2
diff --git a/custom_components/heatpump_optimizer/accuracy.py b/custom_components/heatpump_optimizer/accuracy.py
index 01a17e149b..65d8392ba2 100644
--- a/custom_components/heatpump_optimizer/accuracy.py
+++ b/custom_components/heatpump_optimizer/accuracy.py
@@ -1282,7 +1282,7 @@ class MeasuredCop:
     @staticmethod
     def judge_floor(
         asked_kw: float, drawn_kw: float | None, params: Any, draw: DrawRange | None = None,
-        experiment: bool = False,
+        experiment: bool = False, approach: bool = False,
     ) -> str | None:
         """The first judgement every interval meets, or None.
 
@@ -1290,7 +1290,9 @@ class MeasuredCop:
         ceiling probe; the action that governed it was the
         system-identification override, the action ``asked_kw`` is read from):
         an experiment's ask is not the plan's, so drawn over asked is no
-        efficiency reading. Where heat is metered the COP is heat over the
+        efficiency reading. The same holds inside a run's learned ``approach``
+        (``draw_range.expect``): the pump draws above its ask by its own
+        wind-down. Where heat is metered the COP is heat over the
         draw, and the reason is the scale's. It is one scalar on a law of lift
         alone, learned where the plan runs the compressor. An experiment
         drives it to its band ends, where an inverter's efficiency departs from
@@ -1300,7 +1302,7 @@ class MeasuredCop:
         ``drawn_kw`` ``None``: no per-cycle draw (a heat counter's install),
         judged on the experiment alone, so its span fails the cycle's gate.
         """
-        if experiment:
+        if experiment or approach:
             return COP_REFUSED_OFF_ASK
         if drawn_kw is not None and min(asked_kw, drawn_kw) < power_floor_kw(draw, params):
             return COP_REFUSED_DUTY_FLOOR
diff --git a/custom_components/heatpump_optimizer/approach.py b/custom_components/heatpump_optimizer/approach.py
new file mode 100644
index 0000000000..e53622a514
--- /dev/null
+++ b/custom_components/heatpump_optimizer/approach.py
@@ -0,0 +1,228 @@
+"""What the pump draws in a space run's first steps, and in a pause's first.
+
+The finding and its series are Bankaifan's (comment 6944433306 on pull
+request 3670). An on/off install holds its running floor, but a space run
+entered from a higher compressor state (off, or a hot-water charge) draws well
+above the floor for most of an hour before it settles there. Once the gate is
+written, the compressor winds down for minutes while the plan books the step
+as off. The plan booked the floor; the meter read more.
+
+:class:`ApproachProfile` keeps that evidence. Per age bin since a
+**space-run entry** (a step with a space level after one with none) it keeps
+the draw while the space ask sat at the floor in force. Per age bin since a
+space run's end it keeps the draw while nothing was asked. It keeps the live
+run's age too. :func:`entry_levels`
+and :func:`ramp_levels` read it as levels by bin, which ``runs.received``
+reads as the draw a plan's run takes. Nothing here books a fee: the heat the
+excess buys is delivered, so the plan reads it as received draw.
+
+A leaf: numpy and the plan's running rule, no Home Assistant.
+"""
+from __future__ import annotations
+
+from collections import deque
+from dataclasses import dataclass, field
+from typing import Any, Deque
+
+import numpy as np
+
+from .const import finite_float
+from .thermal_model import planned_draw_runs
+
+#: Age bin width, minutes. This, :data:`BINS`, :data:`RAMP_BINS`,
+#: :data:`DEPTH` and :data:`MIN_COUNT` are constants from one install's series
+#: (Bankaifan's series D and H), not measured thresholds.
+BIN_MIN = 5.0
+#: The longest age the entry profile keeps, in bins (2 h): series D settles
+#: at the floor after 50 to 60 minutes.
+BINS = 24
+#: The longest age the ramp-down profile keeps, in bins: series H's wind-down
+#: lasted 330 s.
+RAMP_BINS = 3
+#: Samples kept per bin; a bin's level is their median.
+DEPTH = 9
+#: Samples a bin needs before it reads as a level.
+MIN_COUNT = 3
+#: Float slack on an age read into a bin, in bins.
+_SLACK = 1e-9
+
+
+def _bins(n: int) -> list[Deque[float]]:
+    return [deque(maxlen=DEPTH) for _ in range(n)]
+
+
+@dataclass
+class ApproachProfile:
+    """Draw by age since a space-run entry and since a space run's end."""
+
+    #: Metered draw per :data:`BIN_MIN` bin after an entry, oldest first.
+    entry: list[Deque[float]] = field(default_factory=lambda: _bins(BINS))
+    #: Metered draw per bin after a space run's end while nothing was asked.
+    ramp: list[Deque[float]] = field(default_factory=lambda: _bins(RAMP_BINS))
+    #: Epoch seconds the live space run was entered, or ``None``: unknown, or
+    #: no space run live (``running`` says which).
+    entered_s: float | None = None
+    #: Epoch seconds the last space run ended, or ``None``.
+    ended_s: float | None = None
+    #: Whether the last folded interval asked a space level; ``None`` unknown.
+    running: bool | None = None
+    #: The configured ``(min, max)`` the evidence belongs to.
+    config: tuple[float, float] | None = None
+    #: Epoch seconds the last folded interval ended, or ``None``.
+    seen_s: float | None = None
+    #: The draw expected of the interval in hand where it sits inside the
+    #: profile, kW (``draw_range.expect``); not stored: a restart pairs none.
+    expected_kw: float | None = None
+
+    def observe(
+        self, drawn_kw: float | None, split: tuple[float, float], floor_kw: float,
+        start_s: float, end_s: float, *, sample: bool, standby_kw: float,
+        tolerance: float, config: tuple[float, float],
+    ) -> str | None:
+        """Fold one interval ``[start_s, end_s)`` and move the run's clock:
+        ``"ramp"`` for a wind-down sample, ``"inside"`` for an entry sample at
+        an age the profile still covers, else ``None``.
+
+        ``sample`` is ``draw_range.is_running_space`` for a space interval
+        and the learners' gates (not frozen, not distorted, no defrost) for
+        one asking nothing. An entry sample is a running space interval whose
+        ask sits at or under ``floor_kw`` by ``tolerance``: a higher ask draws
+        more by asking more. A ramp-down sample is the first interval after
+        a space run, asking nothing, metered above ``standby_kw``. A changed
+        ``config`` drops the evidence, as ``DrawRange.observe`` drops its own.
+        A gap since the last interval longer than this one (a restart, a
+        stall) leaves the run's state unknown: no entry is read across it.
+        """
+        if self.config != config:
+            self.entry, self.ramp, self.config = _bins(BINS), _bins(RAMP_BINS), config
+        runs, was = self._clock(split[0], start_s, end_s)
+        if drawn_kw is None or not sample:
+            return None
+        if runs and self.entered_s is not None and split[0] <= (1.0 + tolerance) * floor_kw:
+            age_min = (start_s - self.entered_s) / 60.0
+            _put(self.entry, age_min, drawn_kw)
+            return "inside" if age_min < _levels(self.entry, floor_kw, tolerance).size * BIN_MIN else None
+        quiet = not runs and not planned_draw_runs(split[1], modulation_floor=0.0)
+        if quiet and was and drawn_kw > standby_kw and self.ended_s is not None:
+            _put(self.ramp, (start_s - self.ended_s) / 60.0, drawn_kw)
+            return "ramp"
+        return None
+
+    def _clock(self, space_kw: float, start_s: float, end_s: float) -> tuple[bool, bool | None]:
+        """Move the run's clock by one interval: whether it asks a space
+        level, and whether the one before did (``None`` across a gap)."""
+        runs = planned_draw_runs(space_kw, modulation_floor=0.0)
+        gap = self.seen_s is None or start_s - self.seen_s > end_s - start_s
+        was = None if gap else self.running
+        self.seen_s, self.running = end_s, runs
+        if runs and was is False:
+            self.entered_s = start_s
+        elif not runs and was:
+            self.ended_s, self.entered_s = start_s, None
+        elif gap or not runs:
+            self.entered_s = None
+        return runs, was
+
+    def expect(self, total_kw: float, *, inside: bool) -> float:
+        """Keep the draw expected of the interval in hand where it sits
+        inside the profile (``expected_kw``); ``total_kw`` back."""
+        self.expected_kw = total_kw if inside else None
+        return total_kw
+
+    def age_h(self, now_s: float) -> float | None:
+        """The live space run's age, hours: ``0.0`` with none live (a step
+        that runs space next is an entry), ``None`` where unknown, which books
+        no entry and reads as no profile."""
+        if self.running is False:
+            return 0.0
+        if self.running is None or self.entered_s is None or now_s < self.entered_s:
+            return None
+        return (now_s - self.entered_s) / 3600.0
+
+    def as_dict(self) -> dict[str, Any]:
+        return {
+            "entry": [[round(v, 3) for v in b] for b in self.entry],
+            "ramp": [[round(v, 3) for v in b] for b in self.ramp],
+            **({} if self.config is None else {"config": list(self.config)}),
+            **({} if self.entered_s is None else {"entered_s": self.entered_s}),
+            **({} if self.ended_s is None else {"ended_s": self.ended_s}),
+            **({} if self.running is None else {"running": self.running}),
+            **({} if self.seen_s is None else {"seen_s": self.seen_s}),
+        }
+
+    @classmethod
+    def of_record(cls, draw: Any) -> "ApproachProfile":
+        """The profile a stored ``DrawRange`` record carries, if any."""
+        return cls.from_dict(draw.get("approach") if isinstance(draw, dict) else None)
+
+    @classmethod
+    def from_dict(cls, data: Any) -> "ApproachProfile":
+        """A stored profile; a bad cell costs that cell, a bad key its field."""
+        out = cls()
+        out.config = stored_config(data)
+        if out.config is None:
+            return out
+        out.entry = _stored_bins(data.get("entry"), BINS)
+        out.ramp = _stored_bins(data.get("ramp"), RAMP_BINS)
+        out.entered_s = finite_float(data.get("entered_s"))
+        out.ended_s = finite_float(data.get("ended_s"))
+        out.seen_s = finite_float(data.get("seen_s"))
+        running = data.get("running")
+        out.running = running if isinstance(running, bool) else None
+        if out.running and out.entered_s is None:
+            out.running = None
+        return out
+
+
+def stored_config(data: Any) -> tuple[float, float] | None:
+    """A stored record's configured ``(min, max)`` key, or ``None`` where
+    unreadable or not finite: the evidence it keys is dropped with it."""
+    try:
+        lo, hi = (finite_float(v) for v in data["config"])
+    except (TypeError, ValueError, KeyError, IndexError):
+        return None
+    return None if lo is None or hi is None else (lo, hi)
+
+
+def _put(bins: list[Deque[float]], age_min: float, drawn_kw: float) -> None:
+    j = int(np.floor(age_min / BIN_MIN + _SLACK))
+    if 0 <= j < len(bins):
+        bins[j].append(float(drawn_kw))
+
+
+def _stored_bins(raw: Any, n: int) -> list[Deque[float]]:
+    out = _bins(n)
+    for b, cells in zip(out, raw if isinstance(raw, list) else []):
+        b.extend(v for cell in (cells if isinstance(cells, list) else []) if (v := finite_float(cell)) is not None and v >= 0.0)
+    return out
+
+
+def _levels(bins: list[Deque[float]], floor_kw: float, tolerance: float) -> np.ndarray:
+    """Median per bin, at least ``floor_kw``, up to the first bin with too
+    few samples or within ``tolerance`` of the floor: the profile ends there."""
+    out: list[float] = []
+    for b in bins:
+        if len(b) < MIN_COUNT:
+            break
+        level = max(float(np.median(list(b))), floor_kw)
+        if level <= (1.0 + tolerance) * floor_kw:
+            break
+        out.append(level)
+    return np.array(out, dtype=np.float64)
+
+
+def entry_levels(profile: ApproachProfile | None, floor_kw: float, tolerance: float) -> np.ndarray:
+    """The space draw by :data:`BIN_MIN` bin after an entry, kW; empty with
+    no evidence above the floor."""
+    if profile is None or floor_kw <= 0.0:
+        return np.zeros(0)
+    return _levels(profile.entry, floor_kw, tolerance)
+
+
+def ramp_levels(profile: ApproachProfile | None, floor_kw: float, tolerance: float) -> np.ndarray:
+    """The draw by bin after a space run's end, kW; empty with no evidence.
+    Read against the floor, as the entry is: a wind-down at or under it is
+    noise beside the standby draw."""
+    if profile is None or floor_kw <= 0.0:
+        return np.zeros(0)
+    return _levels(profile.ramp, floor_kw, tolerance)
diff --git a/custom_components/heatpump_optimizer/boost.py b/custom_components/heatpump_optimizer/boost.py
index 59bbde0a1c..c4f2fad64b 100644
--- a/custom_components/heatpump_optimizer/boost.py
+++ b/custom_components/heatpump_optimizer/boost.py
@@ -2,14 +2,18 @@
 
 Each channel is a maximum-heat overlay on the live action for the length
 the user chose (two hours from the switch, 15 min to eight hours from the
-``set_boost`` service), or a two-hour block that zeroes that duty. Space
+``set_boost`` service), or a block that zeroes that duty. A block switch
+blocks for two hours. The card's block panel blocks every channel the entry
+has at once (``CHANNEL_ALL``) for the length chosen. Space
 boost matches the global boost mode (nameplate electrical power, the comfort
 ceiling, full ECL displace).
 DHW boost matches the planner's own hot-water ceiling (80 % of nameplate).
 The channels are independent: one does not rewrite the other, and neither
 stomps comfort or economy the way selecting the global boost mode does. A
-block and a boost on one channel exclude each other. A safety floor releases
-a block; there is no separate frost-protection feature.
+block and a boost on one channel exclude each other. A safety floor holds a
+block off while it acts, and the block resumes for what is left of its
+period (``hold_off``); ``frost_hold`` and ``fault_hold`` act downstream of
+the block on the supply switch and override it the same way.
 
 State lives in a Store next to the away override, and in a weak map keyed
 by coordinator so the coordinator class does not grow another attribute.
@@ -20,6 +24,7 @@ from __future__ import annotations
 
 import asyncio
 import math
+from functools import partial
 from collections.abc import Callable, Coroutine, Mapping
 from dataclasses import dataclass, field
 from datetime import datetime, timedelta
@@ -44,7 +49,7 @@ from .const import (
 from .dhw_schedule import hour_in_windows, windows_in_force
 from .drift import stored_instant
 from .entity import has_hot_water
-from .payload import CurrentAction, REASON_BOOST, REASON_LEGIONELLA
+from .payload import CurrentAction, REASON_BLOCK, REASON_BOOST, REASON_LEGIONELLA
 
 BOOST_STORE_VERSION = 1
 #: The switch's boost length, and the length of a boost stored without one.
@@ -52,8 +57,20 @@ BOOST_HOURS = 2
 #: The bounds of a chosen length, and of a boost extended past its start.
 BOOST_MIN = timedelta(minutes=15)
 BOOST_MAX = timedelta(hours=BOOST_MAX_HOURS)
-#: A block is the opposite of a boost: two hours, the duty zeroed.
+#: A block is the opposite of a boost, the duty zeroed: a block switch's
+#: length, and that of a block stored without one.
 BLOCK_HOURS = 2
+#: ``set_boost``'s channel for a block of every channel the entry has.
+CHANNEL_ALL = "all"
+#: A held-off block resumes no sooner than this after it was held off, and
+#: only once its reason's test fails by the margin below (no 15 min flapping:
+#: the plan, which does not see the block, keeps planning heat).
+HOLD_OFF_MIN = timedelta(minutes=60)
+#: Resume margins, K: above the room threshold, above the cold rail outdoors,
+#: and above the tank's minimum.
+RESUME_ROOM_K = 0.5
+RESUME_OUTDOOR_K = 1.0
+RESUME_TANK_K = 2.0
 _BLOCK_LEAD = timedelta(hours=BLOCK_HOURS)
 #: The store's look-ahead: the furthest a stored expiry legitimately lies.
 _MAX_LEAD = max(BOOST_MAX, _BLOCK_LEAD)
@@ -65,7 +82,8 @@ RELEASE_ROOM = "the room is at the safety floor"
 RELEASE_COLD = "the house is below its plan while it is cold outside"
 RELEASE_SYSID = "a measurement experiment is running"
 RELEASE_STALE = "the plan is stale"
-#: Installed by the pump arbiter. boost does not import that module.
+#: Installed by the pump arbiter, called ``(snap, now, room_k, outdoor_k)``.
+#: boost does not import that module.
 _cold_lease: Any = None
 #: #1935: how long after a two-hour space overlay ends the interval
 #: learners stay frozen; ``settle_tail`` scales it to the boosted time. The replay integrates from a plant state
@@ -120,15 +138,18 @@ CHANNELS = (CHANNEL_DHW, CHANNEL_SPACE)
 
 @dataclass(frozen=True)
 class BoostOverlay:
-    """The three numbers the overlay prices its channels with (#1739).
+    """The numbers the overlay prices its channels with (#1739).
 
     Built by the coordinator at each cycle from its own members; ``apply``
-    receives it instead of reading the coordinator's privates.
+    receives it instead of reading the coordinator's privates. ``ecl_min``
+    is the Off row's displace, which a space block writes; ``None`` leaves
+    the plan's.
     """
 
     max_power: float
     max_temp: float
     ecl_max: float
+    ecl_min: float | None = None
 
 
 class _BoostCoord(Protocol):
@@ -149,6 +170,19 @@ class BoostState:
     #: Per-duty block expiry. Same channel names as ``until``; a block and a
     #: boost on one channel are never both set.
     blocked: dict[str, datetime] = field(default_factory=dict)
+    #: The block's length, the mirror of ``length``; absent is ``BLOCK_HOURS``.
+    block_length: dict[str, timedelta] = field(default_factory=dict)
+    #: The hold-off verdict: channel -> (reason, since) for a live block a
+    #: safety floor holds off. Computed once per cycle by ``apply``, never
+    #: persisted: a restart recomputes it at its first cycle.
+    held_off: dict[str, tuple[str, datetime]] = field(default_factory=dict)
+    #: The channels the entry has, set by ``apply``: a tankless entry has
+    #: space alone, so its space block is a full block.
+    channels: tuple[str, ...] = CHANNELS
+    #: The block wrote the supply switch OFF over a cooling mode that read
+    #: it ON; ``supply_link`` writes it ON once when the full block ends.
+    #: Persisted: in a cooling season nothing else writes the switch back.
+    cool_off: bool = False
     #: #1935: when the space overlay's settling tail ends -- set when the
     #: overlay ends (expiry or cancel) and when the global boost mode is
     #: left, ``settle_tail`` of the boosted sum from that end. Persisted: the replay
@@ -201,9 +235,12 @@ class BoostState:
         already running from an earlier boost is kept when it outlasts the
         live overlay's.
         """
-        end = self.until.get(CHANNEL_SPACE)
+        end, since = self.until.get(CHANNEL_SPACE), self.space_since
+        if end is None and CHANNEL_SPACE in self.blocked:
+            # A space block diverges the slab the other way, and is priced alike.
+            end, since = self.blocked[CHANNEL_SPACE], self.started(CHANNEL_SPACE, block=True)
         projected = None if end is None else utc_shift(
-            end, settle_tail(self._boosted_with(end, self.space_since)))
+            end, settle_tail(self._boosted_with(end, since)))
         held = self.space_settle_until
         if projected is None or (held is not None and utc_elapsed_seconds(held, projected) > 0):
             return held
@@ -213,7 +250,8 @@ class BoostState:
         """Free the learners of past boosts once their tail ran out with no overlay live."""
         tail = self.space_settle_until
         if (tail is not None and utc_elapsed_seconds(tail, now) <= 0
-                and CHANNEL_SPACE not in self.until and self.mode_since is None):
+                and CHANNEL_SPACE not in self.until and CHANNEL_SPACE not in self.blocked
+                and self.mode_since is None):
             self.space_settle_until, self.space_boosted = None, timedelta(0)
 
     def note_mode(self, live: bool, now: datetime, *, seen: bool = True) -> None:
@@ -239,14 +277,28 @@ class BoostState:
         end = self.blocked.get(channel)
         return end is not None and utc_elapsed_seconds(end, now) > 0
 
-    def length_of(self, channel: str) -> timedelta:
-        """The boost's length on ``channel``: what it was pressed or extended to."""
-        return self.length.get(channel, _BOOST_WINDOW)
+    def block_in_force(self, channel: str, now: datetime | None = None) -> bool:
+        """A block set on ``channel`` and not held off; ``now`` also tests it live."""
+        if channel not in self.blocked or channel in self.held_off:
+            return False
+        return now is None or self.block_active(channel, now)
 
-    def started(self, channel: str) -> datetime | None:
-        """When the running boost on ``channel`` began, ``None`` while off."""
-        end = self.until.get(channel)
-        return None if end is None else utc_shift(end, -self.length_of(channel))
+    def full_block(self, now: datetime | None = None) -> bool:
+        """Every channel the entry has is blocked and in force: no duty left."""
+        return all(self.block_in_force(c, now) for c in self.channels)
+
+    def _slots(self, block: bool) -> tuple[dict[str, datetime], dict[str, timedelta]]:
+        """The (expiry, length) pair a boost or a block is kept in."""
+        return (self.blocked, self.block_length) if block else (self.until, self.length)
+
+    def length_of(self, channel: str, *, block: bool = False) -> timedelta:
+        """The boost's (or block's) length on ``channel``: what it was pressed or extended to."""
+        return self._slots(block)[1].get(channel, _BOOST_WINDOW)
+
+    def started(self, channel: str, *, block: bool = False) -> datetime | None:
+        """When the running boost (or block) on ``channel`` began, ``None`` while off."""
+        end = self._slots(block)[0].get(channel)
+        return None if end is None else utc_shift(end, -self.length_of(channel, block=block))
 
     def _expire_one(
         self,
@@ -277,26 +329,44 @@ class BoostState:
                 self.until, channel, end, now, self.length_of(channel), settle=True
             )
         for channel, end in list(self.blocked.items()):
+            since = self.started(channel, block=True)
             self._expire_one(
-                self.blocked, channel, end, now, _BLOCK_LEAD, settle=False
+                self.blocked, channel, end, now, self.length_of(channel, block=True), settle=False
             )
+            if channel not in self.blocked:
+                self._block_ended(channel, end, since)
         self._clear_spent(now)
 
+    def _block_ended(self, channel: str, end: datetime, since: datetime | None) -> None:
+        """Forget an ended block; a space block owes the learners its tail."""
+        self.blocked.pop(channel, None)
+        self.block_length.pop(channel, None)
+        self.held_off.pop(channel, None)
+        if channel == CHANNEL_SPACE:
+            self.settle(end, since)
+
     def _note_space_boost_ended(self, now: datetime) -> None:
         # A cancel leaves the same diverged plant state an expiry does
         # (#1935), so it owes the same settling tail, for the time it ran.
         self.settle(now, self.space_since)
 
-    def _set_blocked(self, channel: str, active: bool, now: datetime) -> None:
+    def _set_blocked(
+        self, channel: str, active: bool, now: datetime, duration: timedelta = _BLOCK_LEAD
+    ) -> None:
+        if channel in self.blocked:
+            # A re-press or cancel ends the running block where it stands.
+            self._block_ended(channel, now, self.started(channel, block=True))
         if active:
             # The later press wins. Cancelling a live space boost owes the
             # settling tail a cancel from the switch owes.
             if channel == CHANNEL_SPACE and self.active(channel, now):
                 self._note_space_boost_ended(now)
             self.until.pop(channel, None)
-            self.blocked[channel] = utc_shift(now, _BLOCK_LEAD)
-        else:
-            self.blocked.pop(channel, None)
+            if channel == CHANNEL_SPACE:
+                self._clear_spent(now)
+            self.blocked[channel] = utc_shift(now, duration)
+            if duration != _BLOCK_LEAD:
+                self.block_length[channel] = duration
 
     def set(
         self,
@@ -308,20 +378,21 @@ class BoostState:
         duration: timedelta = _BOOST_WINDOW,
         extend: timedelta | None = None,
     ) -> None:
-        """One press: a block, a boost started ``duration`` long, the running
+        """One press: a block or a boost started ``duration`` long, the running
         one extended by ``extend``, or a cancel."""
         if channel not in CHANNELS:
             raise ValueError(channel)
-        if block:
-            self._set_blocked(channel, active, now)
-            return
         if active and extend is not None:
-            self.extend(channel, now, extend)
+            self.extend(channel, now, extend, block=block)
+            return
+        if block:
+            self._set_blocked(channel, active, now, duration)
             return
         if active:
             # A boost press clears a block on the same channel, and a press
             # on a running boost restarts it: the later press wins.
-            self.blocked.pop(channel, None)
+            if channel in self.blocked:
+                self._block_ended(channel, now, self.started(channel, block=True))
             if channel == CHANNEL_SPACE and not self.active(channel, now):
                 self._clear_spent(now)
                 self.space_since = now
@@ -343,6 +414,8 @@ class BoostState:
         self.until.pop(channel, None)
         self.length.pop(channel, None)
         self.blocked.pop(channel, None)
+        self.block_length.pop(channel, None)
+        self.held_off.pop(channel, None)
 
     def restore_boost(self, channel: str, end: datetime, length: timedelta, now: datetime) -> None:
         """Adopt a stored boost, held to its own ``length`` from ``now``: the
@@ -352,22 +425,24 @@ class BoostState:
         self.length[channel] = length
         self._expire_one(self.until, channel, end, now, length, settle=False)
 
-    def extend(self, channel: str, now: datetime, delta: timedelta) -> None:
-        """Add ``delta`` to the running boost, its start kept; off, start one of ``delta``.
+    def extend(self, channel: str, now: datetime, delta: timedelta, *, block: bool = False) -> None:
+        """Add ``delta`` to the running boost (or block), its start kept; off, start one of ``delta``.
 
         Capped at ``BOOST_MAX`` from the start, so the countdown's bar and the
         learners' boosted sum both stay continuous.
         """
-        start = self.started(channel)
-        if start is None or not self.active(channel, now):
-            self.set(channel, True, now, duration=delta)
+        start = self.started(channel, block=block)
+        live = self.block_active(channel, now) if block else self.active(channel, now)
+        if start is None or not live:
+            self.set(channel, True, now, block=block, duration=delta)
             return
-        until = utc_shift(self.until[channel], delta)
+        slots, lengths = self._slots(block)
+        until = utc_shift(slots[channel], delta)
         cap = utc_shift(start, BOOST_MAX)
         if utc_elapsed_seconds(until, cap) > 0:
             until = cap
-        self.until[channel] = until
-        self.length[channel] = dt_util.as_utc(until) - dt_util.as_utc(start)
+        slots[channel] = until
+        lengths[channel] = dt_util.as_utc(until) - dt_util.as_utc(start)
 
     def as_dict(self) -> dict[str, Any]:
         self.expire(dt_util.now())
@@ -467,7 +542,9 @@ def space_learning_frozen(coord: Any, now: datetime | None = None) -> bool:
     """
     now = now or dt_util.now()
     held = held_for(coord)
-    if space_boost_active(coord, now) or CHANNEL_SPACE in held.until:
+    # A space block is frozen like a boost (R11-OWNER-HEAT-BLOCK): the plant
+    # state it leaves is as far from the plan's trajectory, the other way.
+    if space_boost_active(coord, now) or CHANNEL_SPACE in held.until or CHANNEL_SPACE in held.blocked:
         return True
     tail = held.space_settle_until
     return tail is not None and utc_elapsed_seconds(tail, now) > 0
@@ -525,6 +602,7 @@ def overlay(
     max_power: float,
     max_temp: float,
     ecl_max: float,
+    ecl_min: float | None = None,
 ) -> None:
     """Mutate ``action`` for every channel that is still live.
 
@@ -558,25 +636,40 @@ def overlay(
         # publish a false Heat Pump Action (#1499).
         if action.get("mode") in (None, "off", "idle"):
             action["mode"] = "hot_water"
-    _zero_blocked(action, held)
+    _zero_blocked(action, held, ecl_min)
 
 
-def _zero_blocked(action: CurrentAction, held: BoostState) -> None:
-    """Zero a blocked duty on the action copy. Never the power switch.
+def _zero_blocked(action: CurrentAction, held: BoostState, ecl_min: float | None = None) -> None:
+    """Zero a blocked duty in force on the action copy.
 
     A single-channel block leaves ``heat_pump_on`` as the plan wrote it.
     ``_apply_action`` commands the supply switch from that flag, and it
     skips OFF only when the pump's own mode blocks both channels or is
     cooling. Zeroing the flag here would switch the supply off for one
     duty. The arbiter drops that duty and serves the idle row instead.
+
+    A full block (``BoostState.full_block``) leaves no duty, so that reason
+    is gone: the action takes the Off row's ``heat_pump_on`` and mode too,
+    and a supply-switch-only or ECL install is told to stop. The space
+    block writes the ECL displace minimum, the one space actuation the
+    action carries for it. The setpoint is left as planned. No actuator
+    writes it outside a boost, and ``record_setpoint_override`` measures a
+    user's override against it.
     """
-    if CHANNEL_SPACE in held.blocked:
+    if held.block_in_force(CHANNEL_SPACE):
         action["power"] = 0.0
         if "power_normalized" in action:
             action["power_normalized"] = 0.0
-    if CHANNEL_DHW in held.blocked:
+        if ecl_min is not None:
+            action["displace_value"] = ecl_min
+        action["space_reason"] = REASON_BLOCK
+    if held.block_in_force(CHANNEL_DHW):
         action["dhw_power"] = 0.0
         action["dhw_heating_active"] = False
+        action["dhw_reason"] = REASON_BLOCK
+    if held.full_block():
+        action["heat_pump_on"] = False
+        action["mode"] = "idle"
 
 
 def apply(coord: _BoostCoord, specs: BoostOverlay) -> None:
@@ -597,8 +690,10 @@ def apply(coord: _BoostCoord, specs: BoostOverlay) -> None:
         # No tank to heat: a DHW boost or block set or restored anyway is
         # dropped here, the one place it could reach the action (#1527).
         held.drop(CHANNEL_DHW)
+    held.channels = CHANNELS if has_hot_water(coord) else (CHANNEL_SPACE,)
     snap = _floor_snap(coord)
-    released = snap is not None and release_blocked(coord, snap, now)
+    if snap is not None:
+        hold_off(held, partial(block_release_reason, coord, now=now, snap=snap), now)
     base = _PLAN_BASES.get(coord)
     action: CurrentAction = {**base} if base else {}
     overlay(
@@ -607,9 +702,10 @@ def apply(coord: _BoostCoord, specs: BoostOverlay) -> None:
         max_power=specs.max_power,
         max_temp=specs.max_temp,
         ecl_max=specs.ecl_max,
+        ecl_min=specs.ecl_min,
     )
     coord.adopt_action(action)
-    if released or held.space_settle_until != tail:
+    if held.space_settle_until != tail:
         _schedule_persist(coord)
 
 
@@ -638,11 +734,14 @@ def _store_payload(held: BoostState) -> dict[str, Any]:
     for channel, record in payload.items():
         if held.length_of(channel) != _BOOST_WINDOW:
             record["hours"] = held.length_of(channel).total_seconds() / 3600.0
-    # Absent when no block is set, so a boost-only store is unchanged.
-    payload.update({
-        f"block_{channel}": {"until": end.isoformat()}
-        for channel, end in held.blocked.items()
-    })
+    # Absent when no block is set, so a boost-only store is unchanged; a
+    # block's length likewise only when not a switch's two hours.
+    for channel, end in held.blocked.items():
+        record = payload[f"block_{channel}"] = {"until": end.isoformat()}
+        if held.length_of(channel, block=True) != _BLOCK_LEAD:
+            record["hours"] = held.length_of(channel, block=True).total_seconds() / 3600.0
+    if held.cool_off:
+        payload["block_cool_off"] = True
     # #1935: the settling tail, the boosted time it was priced on, and the
     # live space overlay's start, so a restart neither drops the tail nor
     # prices a boost from its restart.
@@ -693,16 +792,24 @@ async def restore(coord: Any) -> None:
                 parsed_block is not None
                 and dt_util.as_utc(parsed_block) > dt_util.as_utc(now)
             ):
-                # The store admits a boost's eight hours ahead; a block is
-                # held to its own two from here, before any cycle runs.
-                held.blocked[channel] = parsed_block
-                held._expire_one(held.blocked, channel, parsed_block, now, _BLOCK_LEAD, settle=False)
+                _restore_block(held, channel, parsed_block, block, now)
     held.ignore_extheat_block = bool(raw.get("ignore_extheat_block"))
+    held.cool_off = raw.get("block_cool_off") is True
     _restore_settle(held, raw, now)
 
 
+def _restore_block(held: BoostState, channel: str, end: datetime, record: Mapping[str, Any], now: datetime) -> None:
+    """Adopt a stored block: the store admits a boost's eight hours ahead, so a
+    block is held to its own length from ``now``, before any cycle runs."""
+    length = _restored_length(f"block_{channel}", record)
+    held.blocked[channel] = end
+    if length != _BLOCK_LEAD:
+        held.block_length[channel] = length
+    held._expire_one(held.blocked, channel, end, now, length, settle=False)
+
+
 def _restored_length(channel: str, payload: Mapping[str, Any] | None) -> timedelta:
-    """A stored boost's length; absent or outside its declaration, two hours."""
+    """A stored boost's (``block_<channel>``: block's) length; absent or outside its declaration, two hours."""
     hours = (payload or {}).get("hours")
     if isinstance(hours, (int, float)) and admitted("boost", {channel: {"hours": hours}}):
         return timedelta(hours=hours)
@@ -819,16 +926,38 @@ async def press(
     spawn(coord.async_apply_held())
 
 
+def _block_targets(held: BoostState, channel: str, entry: tuple[str, ...], now: datetime, *, extending: bool) -> tuple[str, ...]:
+    """The channels one block press writes: ``CHANNEL_ALL`` is every channel
+    in ``entry``, and its extension adds to the live blocks alone, so a
+    channel the user freed stays free."""
+    if channel != CHANNEL_ALL:
+        return (channel,)
+    if extending:
+        return tuple(one for one in entry if held.block_active(one, now))
+    return entry
+
+
 async def set_block(
-    coord: Any, channel: str, active: bool, *, refresh: bool = True
+    coord: Any,
+    channel: str,
+    active: bool,
+    *,
+    refresh: bool = True,
+    duration: timedelta = _BLOCK_LEAD,
+    extend: timedelta | None = None,
 ) -> None:
-    """Turn a block on or off. A live safety floor refuses the on-press."""
+    """Start (``duration`` long), extend by ``extend``, or cancel a block.
+
+    ``CHANNEL_ALL`` is every channel the entry has, one expiry for each
+    (``_block_targets``). A live safety floor does not refuse the
+    press: the block is held off until it clears (``hold_off``).
+    """
     await session_restored(coord)
     now = dt_util.now()
-    if active and block_release_reason(coord, channel, now) is not None:
-        held_for(coord).blocked.pop(channel, None)
-    else:
-        held_for(coord).set(channel, active, now, block=True)
+    held = held_for(coord)
+    entry = CHANNELS if has_hot_water(coord) else (CHANNEL_SPACE,)
+    for one in _block_targets(held, channel, entry, now, extending=active and extend is not None):
+        held.set(one, active, now, block=True, duration=duration, extend=extend)
     await persist(coord)
     if refresh:
         await coord.async_request_refresh()
@@ -887,7 +1016,7 @@ def _window_open(snap: Any, now: datetime) -> bool:
     return hour_in_windows(now.hour + now.minute / 60.0, windows)
 
 
-def _dhw_floor(coord: Any, snap: Any, now: datetime) -> str | None:
+def _dhw_floor(coord: Any, snap: Any, now: datetime, resume: bool = False) -> str | None:
     if snap.disinfecting:
         return RELEASE_DISINFECTION
     if _due_inside_horizon(coord):
@@ -897,40 +1026,46 @@ def _dhw_floor(coord: Any, snap: Any, now: datetime) -> str | None:
     if (
         temp is not None
         and floor is not None
-        and float(temp) <= float(floor)
+        and float(temp) <= float(floor) + (RESUME_TANK_K if resume else 0.0)
         and _window_open(snap, now)
     ):
         return RELEASE_TANK
     return None
 
 
-def _space_floor(snap: Any, now: datetime) -> str | None:
+def _space_floor(snap: Any, now: datetime, resume: bool = False) -> str | None:
     room = getattr(snap.state, "room_temperature", None)
+    room_k = RESUME_ROOM_K if resume else 0.0
     if (
         room is not None
-        and float(room) <= ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C
+        and float(room) <= ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C + room_k
     ):
         return RELEASE_ROOM
-    if _cold_lease is not None and _cold_lease(snap, now):
+    if _cold_lease is not None and _cold_lease(snap, now, room_k, RESUME_OUTDOOR_K if resume else 0.0):
         return RELEASE_COLD
     return None
 
 
 def block_release_reason(
-    coord: Any, channel: str, now: datetime | None = None, snap: Any = None
+    coord: Any, channel: str, now: datetime | None = None, snap: Any = None, *, resume: bool = False
 ) -> str | None:
-    """Why this block cannot hold, or None when the press may stand."""
+    """Why this block cannot hold, or None when it may stand.
+
+    ``resume`` asks the test a held-off block must fail to resume: each
+    threshold moved by its resume margin, so a reading at the line does not
+    flap the block every cycle.
+    """
     now = now or dt_util.now()
     if snap is None:
         snap = _floor_snap(coord)
     if snap is None:
         return None
     if channel == CHANNEL_DHW:
-        why = _dhw_floor(coord, snap, now)
+        why = _dhw_floor(coord, snap, now, resume)
         if why is not None:
             return why
     elif channel == CHANNEL_SPACE:
-        why = _space_floor(snap, now)
+        why = _space_floor(snap, now, resume)
         if why is not None:
             return why
     action = snap.action or {}
@@ -941,15 +1076,61 @@ def block_release_reason(
     return None
 
 
-def release_blocked(coord: Any, snap: Any, now: datetime) -> bool:
-    """Drop every live block a safety floor forbids. True if one dropped."""
-    held = held_for(coord)
-    released = False
-    for channel in list(held.blocked):
+def hold_off(held: BoostState, reason_of: Callable[..., str | None], now: datetime) -> None:
+    """The cycle's hold-off verdict over every live block (R11-OWNER-HEAT-BLOCK).
+
+    A safety floor holds a block off while it acts; the block is kept and
+    resumes for what is left of its period. A block held off stays so for
+    ``HOLD_OFF_MIN`` at least, then until the resume test passes.
+    ``reason_of(channel, resume=...)`` is ``block_release_reason`` bound to
+    the cycle's snapshot; ``apply`` skips the verdict with none.
+    """
+    for channel in list(held.held_off):
+        if channel not in held.blocked:
+            held.held_off.pop(channel)
+    for channel in held.blocked:
         if not held.block_active(channel, now):
             continue
-        if block_release_reason(coord, channel, now, snap) is None:
-            continue
-        held.blocked.pop(channel, None)
-        released = True
-    return released
+        prior = held.held_off.get(channel)
+        if prior is None:
+            why = reason_of(channel)
+            if why is not None:
+                held.held_off[channel] = (why, now)
+        elif utc_elapsed_seconds(now, prior[1]) >= HOLD_OFF_MIN.total_seconds():
+            why = reason_of(channel, resume=True)
+            if why is None:
+                held.held_off.pop(channel)
+            else:
+                held.held_off[channel] = (why, prior[1])
+
+
+def supply_link(
+    held: BoostState, value: bool | None, *, cooling: bool, switch_on: bool | None, now: datetime
+) -> bool | None:
+    """The block's link in the supply gate, after ``supply_write``.
+
+    ``supply_write`` writes neither direction while the pump's mode reads
+    cooling, so a full block writes OFF here. It marks that only where the
+    switch read ON: the ON owed at the block's end never turns on a supply
+    the user had off. The full block out of force (expiry, cancel, a
+    hold-off) with the mark standing: ON, until the switch reads ON or the
+    mode leaves cooling. With no mark and no full block, ``value`` passes.
+    The caller persists a mark that moved (``persist_soon``).
+    """
+    marked = held.cool_off
+    out = value
+    if held.full_block(now):
+        if cooling and value is None:
+            out = False
+            held.cool_off = marked or switch_on is True
+    elif marked:
+        if not cooling or switch_on is True:
+            held.cool_off = False
+        elif value is None:
+            out = True
+    return out
+
+
+def persist_soon(coord: Any) -> None:
+    """Persist ``coord``'s boost state from a synchronous caller, as ``apply`` does."""
+    _schedule_persist(coord)
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index 1a8e322a76..ca1990cc67 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -502,6 +502,7 @@ from . import (
 from .wood_fuel import wood_furnace_on
 from .entry_config import placed
 from . import cop_law
+from .flow_meter import needs_probes
 from .thermal_model import (
     ThermalParameters,
     dhw_enabled_from_config,
@@ -745,9 +746,8 @@ RANGE_ZONE_THERMAL_MASS: Final = (0.25, 60.0)
 RANGE_ZONE_HEAT_LOSS: Final = (0.001, 1.0)
 
 
-# Shown on the expert page while the questionnaire is armed. English here
-# is the fallback; the translated text lives beside the page's own strings.
-# Shown on the expert page while the questionnaire is armed. Home Assistant
+# Shown on the expert page while the questionnaire is armed, English the
+# fallback. Home Assistant
 # validates strings.json against a fixed schema, and a step may only carry
 # title/description/data/data_description/menu_options/submit/sections -- a
 # free-standing sentence under the step is rejected by hassfest. A
@@ -2512,16 +2512,16 @@ def _omit_unstored_computed(
 #: The DHW pair is presence-inferred (either key switches hot-water planning
 #: on); the wood trio and the wood-valve probe publish ``None`` while absent;
 #: the Tibber token could not be shown equivalent, and the initial flow
-#: always stores it; the two set-point limit sensors are read only inside a
-#: running feedback loop, which no refresh of an idle install reaches, so
-#: their absence is not shown equivalent either. ``tests/config_flow_steps.py``
-#: derives this whole set and fails when it moves.
+#: always stores it; the set-point limit sensors are read only in a running
+#: feedback loop, which no idle refresh reaches; the emitter answers reach the
+#: setup diagram only when given. ``tests/config_flow_steps.py`` derives this
+#: whole set and fails when it moves.
 _ABSENT_IS_NOT_DEFAULT: Final = frozenset({
     CONF_DHW_WINDOWS, CONF_DHW_TANK_VOLUME,
     CONF_WOOD_TYPE, CONF_WOOD_PACKING, CONF_WOOD_FURNACE_EFFICIENCY,
     CONF_VALVE_OUTLET_TEMP_ENTITY,
     CONF_SPACE_SETPOINT_LOW_LIMIT_ENTITY, CONF_SPACE_SETPOINT_HIGH_LIMIT_ENTITY,
-    CONF_TIBBER_TOKEN,
+    CONF_TIBBER_TOKEN, CONF_UPPER_EMITTER, CONF_LOWER_EMITTER,
 })
 
 
@@ -3521,7 +3521,7 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
             cleaned = _clear_absent(flat, step_id, merged) if clear else flat
             if check is not None:
                 errors = await check(cleaned, current)
-            errors = errors or _written_entity_collision(merged)
+            errors = errors or _written_entity_collision(merged) or needs_probes(cleaned, current)
             if not errors:
                 return await self._save_or_menu(
                     finish(cleaned, merged) if finish is not None else cleaned
diff --git a/custom_components/heatpump_optimizer/const.py b/custom_components/heatpump_optimizer/const.py
index d6a3afff59..aaf21f6293 100644
--- a/custom_components/heatpump_optimizer/const.py
+++ b/custom_components/heatpump_optimizer/const.py
@@ -1332,10 +1332,10 @@ CONF_COMPRESSOR_FREQ_ENTITY: Final = "compressor_freq_entity"
 #: value — feedback read from one can never diverge, which makes the
 #: watchdog decorative and teaches the map against a frozen setpoint.
 CONF_COMPRESSOR_FREQ_SENSOR: Final = "compressor_freq_sensor"
-#: Optional water mass-flow sensor on the heating circuit (#2016). With the
-#: supply and return temperatures it gives the heat the pump hands the water
-#: (``flow_meter.read_heat_output_kw``), used only while the install has
-#: neither a power nor a frequency signal.
+#: Optional water mass-flow sensor in the heat pump's own loop (#2016), on its
+#: supply and return probes' water, upstream of any mixing valve or secondary
+#: source; past a DHW diverter on the space side, or before it with
+#: ``CONF_HEAT_METER_SEES_DHW`` on. Measured heat (``flow_meter``).
 CONF_FLOW_METER_ENTITY: Final = "flow_meter_entity"
 #: Optional sensor carrying the heat the pump delivers, in W or kW (#1955
 #: fold e). The direct reading of what the flow meter estimates, so it
@@ -1355,8 +1355,8 @@ METER_SOURCE_METER: Final = "meter"
 METER_SOURCE_ESTIMATE: Final = "estimate"
 DEFAULT_METER_SOURCE: Final = METER_SOURCE_AUTO
 ESTIMATE_ID_MARK: Final = "estimat"
-#: Whether the heat reading (the heat counter, else the thermal power entity)
-#: sees the hot-water circuit, as a meter ahead of the diverter does. Declared,
+#: Whether the heat reading (the heat counter, else the thermal power entity,
+#: else the flow meter) sees the hot-water circuit, as a meter ahead of the diverter does. Declared,
 #: never assumed: off, a hot-water interval records no measured COP.
 CONF_HEAT_METER_SEES_DHW: Final = "heat_meter_sees_dhw"
 DEFAULT_HEAT_METER_SEES_DHW: Final = False
diff --git a/custom_components/heatpump_optimizer/coordinator.py b/custom_components/heatpump_optimizer/coordinator.py
index dc0b2a3282..f671bb895b 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -4960,7 +4960,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         ``None`` means "skip this sample": the entity is configured but stale
         (`read_power_kw`'s ok=False contract) or contaminated. Without any
         power entity the commanded draw is the only electrical estimate; a
-        flow meter measures the interval's heat instead (#2016). The hot
+        flow meter measures the interval's heat, power or not (#2016). The hot
         water subtracted is ``_commanded_split``'s, which zeroes a channel the
         observed mode cannot serve: a phantom allocation would bias every
         sample low, in one direction (v5.3.0). A dwell that saw hot water, or an
@@ -4994,7 +4994,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # fabricates a confident 0 kW sample. Same gate, same reasoning as
         # the COP fold: a large total gap is tracking, not measurement, so
         # the interval carries no usable split (v4.0.5 review).
-        commanded_total = commanded_space + dhw_share
+        commanded_total = draw_range.inside_approach(self._accuracy.draw) or commanded_space + dhw_share  # inside a run's learned approach, the expected draw
         if (
             abs(float(self._measured_power) - commanded_total)
             / max(commanded_total, 0.5)
@@ -5141,9 +5141,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         outlet = reader.read(CONF_VALVE_OUTLET_TEMP_ENTITY)
         wood_top = reader.read(CONF_WOOD_TANK_TOP_ENTITY)
         wood_bottom = reader.read(CONF_WOOD_TANK_BOTTOM_ENTITY)
-        # The rise inputs take the probes alone: the published levels may be
-        # the plan's own open-loop seed, whose planned rise is no evidence of
-        # outside heat. ``hp_tank_temp`` is a level, so it keeps the estimate.
+        # The probes alone: an open-loop seed's planned rise is no outside heat, and its level
+        # no measured mix (D12 G1); the two-tank model's own plan state is the one level kept.
         dhw = reader.read(CONF_DHW_TEMP_ENTITY)
         buffer = reader.read(CONF_BUFFER_TANK_TEMP_ENTITY)
         observation = ExternalHeatObservation(
@@ -5158,7 +5157,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             outlet_temp=outlet.value if outlet.ok else None,
             wood_top=wood_top.value if wood_top.ok else None,
             wood_bottom=wood_bottom.value if wood_bottom.ok else None,
-            hp_tank_temp=ctx._current_state.buffer_tank_temperature,
+            hp_tank_temp=tank_levels(ctx._thermal_params.combi_tank_active, dhw, buffer, self._optimization_result
+                                     if ctx._thermal_params.two_tank_modelled else None, dt_util.now())[1],
             space_demand_kw=self._space_demand_kw(),
         )
         state = self._external_heat.update(observation)
@@ -5270,7 +5270,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             self._fold_cop_evidence(row.asked_kw, row.drawn_kw, None, row.reference, row.cop_scale)
         if (owed := self._measured_cop.owed_scale(lambda: ctx._config.cop_scale, dt_util.now(), not experiment)) is not None:
             self._apply_cop_scale(owed)
-        if refusal := MeasuredCop.judge_floor(commanded, self._measured_power, params, draw, experiment):
+        if refusal := MeasuredCop.judge_floor(commanded, self._measured_power, params, draw, experiment, draw_range.inside_approach(draw) is not None):
             return refusal
 
         # In the frosting band the shortfall belongs to the defrost derate,
@@ -6147,6 +6147,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         return SolveRecord(config, params, SolveInputs(
             **duty_switch.solve_fields(duty_switch.record_for(self), state, self._pump_signals, self._current_action),
             start_time=solve_now,
+            approach=draw_range.solve_approach(self._accuracy.draw, params, solve_now.timestamp()),
             forecast=ForecastSeries(
                 prices=horizon.prices,
                 outdoor_temps=horizon.outdoor_temps,
@@ -6583,11 +6584,6 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             state.wood_tank_temperature = None
         _ctx_of(self).publish(self, state)
 
-        # The pump's own supply and return water (#1067; the reader's rules
-        # are in ``flow_meter.observe_water``). Written every cycle
-        # INCLUDING the unreadable case: ``observe_temps`` clears what it is
-        # not given, and a fresh supply reading gates the flow-bias fold.
-        observe_water(self._flow_bias, reader, self.effective_config)
         rooms.record(self, read_rooms(reader, ctx._config.room_temperature_entities))
 
         # The four heat-pump signals (v5.3.0), read through the same reader
@@ -6616,6 +6612,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             self._pump_mode_last_good = self._pump_signals.mode
             self._pump_mode_last_good_at = _mode_now
         _observe_heat_energy(self, reader, _mode_now)
+        # The pump's own water (#1067; ``flow_meter.observe_water``), after the
+        # mode read its run state reads. Written every cycle INCLUDING the
+        # unreadable case: ``observe_temps`` clears what it is not given.
+        observe_water(self._flow_bias, reader, self.effective_config, running_signal.running_now(running_signal.signal_for(self)), self._pump_signals)
         self._check_pump_mode_expired()
         # The arbiter's own gate, wired here: the coordinator owns both
         # sides of the seam, so setpoint_check needs no import-time hook
@@ -7487,7 +7487,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
 
     def _overlay_boost(self) -> None:
         boost.apply(self, boost.BoostOverlay(float(self._thermal_model.params.max_electrical_power),
-                                             float(_ctx_of(self)._opt_config.max_temp), float(self._ecl110_displace_max)))
+                                             float(_ctx_of(self)._opt_config.max_temp), float(self._ecl110_displace_max), ecl_min=float(self._ecl110_displace_min)))
 
     async def _async_step_tail(self, boundary: bool = False, reason: str = "scheduled_update") -> bool:
         """The step-derived writers the cycle and the step tick run, each best-effort; True
@@ -7598,10 +7598,10 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             self._cut_action, functools.partial(self._async_step_tail, True)), on)
 
     async def _write_supply(self, on: bool) -> None:
-        """The cycle's and the step tick's one supply gate: cooling return, cut-off, mode, minimums, frost hold, fault hold."""
+        """The cycle's and the step tick's one supply gate: cooling return, cut-off, mode, block, minimums, frost hold, fault hold."""
         held = pump_arbiter.state_for(self)
         value, reason = await supply_hold.gated(on, self.entry, held, self.arbiter_inputs, boost.held_for(self), self._pump_signals, functools.partial(
-            early_cutoff.allow_on, early_cutoff.state_for(self)), functools.partial(frost_hold.gate, held, self.arbiter_inputs))
+            early_cutoff.allow_on, early_cutoff.state_for(self)), functools.partial(frost_hold.gate, held, self.arbiter_inputs), functools.partial(supply_hold.block_link, self, self.arbiter_inputs(), self._pump_signals))
         switch_entity = getattr(self, "_ctx", self)._config.heat_pump_switch_entity
         if switch_entity and value is not None:
             await pump_arbiter.write_supply(self, switch_entity, value, reason)
@@ -9752,11 +9752,11 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         # The meter read now closes the interval ``pending`` governed, so the
         # draw pairs with that interval's ask and set-point, not the next one's
         # (#2262), within the window the accuracy pairing below trusts; a
-        # prediction recording no split, or a dwell that saw hot water, is none.
-        if pending is not None and pending.get("split") is not None and pairs_interval(_utc_age_seconds(now, pending["when"]) / 3600.0) and not heat_energy.ran_hot_water(heat_energy.meter_of(self).attribution(pending["split"])):
+        # prediction recording no split is none, and a dwell that saw hot water moves only the approach's run clock.
+        if pending is not None and pending.get("split") is not None and pairs_interval(_utc_age_seconds(now, pending["when"]) / 3600.0):
             # An unplanned charge is no running space sample (#3760): the pending split's own evidence.
             space_frozen = self._learning_frozen(CONF_POWER_ENTITY, sample=learning_freeze.Sample.SPACE_HEAT, evidence=_space_evidence(self, pending["split"]))
-            draw_range.fold(self._accuracy.draw, self._measured_power, pending["split"], ctx._thermal_params, frozen=space_frozen is not None, distorted=_cop_fold_blocked(self), defrost=defrost_window.any_defrost, command=pending.get("flow_command"), experiment_s=pending["when"].timestamp() if pending.get("mode") == "system_identification" else None, ceiling_frozen=_ceiling_frozen(self))
+            draw_range.fold(self._accuracy.draw, self._measured_power, pending["split"], ctx._thermal_params, frozen=space_frozen is not None, distorted=_cop_fold_blocked(self), defrost=defrost_window.any_defrost, command=pending.get("flow_command"), ceiling_frozen=_ceiling_frozen(self), span=draw_range.Span(pending["when"].timestamp(), now.timestamp(), heat_energy.ran_hot_water(heat_energy.meter_of(self).attribution(pending["split"])), pending.get("mode") == "system_identification"))
 
         # T5 #16: settle every matured lead-time promise against the same
         # measured temperature the one-step sample below uses. The window
@@ -9843,11 +9843,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
 
         self._pending_prediction = {
             "when": now,
-            # The meter sees the whole heat pump, so the prediction it is
-            # compared against has to be the whole plan. Recording space
-            # heating alone made every hot-water charge look like the unit
-            # under-delivering, which fed straight into the defrost derate.
-            "power": self._commanded_power(),
+            # The meter sees the whole heat pump, so the prediction it is compared against is the whole
+            # plan (space alone read every charge as a defrost loss), a run's learned approach included.
+            "power": draw_range.expect(self._accuracy.draw, self._commanded_split(), ctx._thermal_params, now.timestamp(), interval_h),
             "split": self._commanded_split(),
             "flow_command": pump_arbiter.flow_command(self),
             "mode": self._current_action.get("mode"),  # routes draw_range.fold
@@ -9965,9 +9963,9 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
         trajectory = result.sensor_trajectory(ctx._thermal_params.two_zone_enabled)
         if not trajectory:
             return
-        self._accuracy.note_promise(  # R9-UX-6: the day-ahead replay's promise
-            solve_time, dt_h, trajectory, result.power_schedule,
-            result.dhw_power_schedule, result.prices,
+        space = draw_range.received_schedule(self._accuracy.draw, ctx._thermal_params, result.power_schedule, result.dhw_power_schedule, solve_time, dt_h)
+        self._accuracy.note_promise(  # R9-UX-6: the day-ahead replay's promise, on the draw the pump takes
+            solve_time, dt_h, trajectory, space, result.dhw_power_schedule, result.prices,
         )
         for lead in LEAD_BUCKETS:
             idx = int(round(lead / dt_h))
@@ -11044,6 +11042,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             **duty_switch.solved_fields(duty_switch.record_for(self), state),
             start_time=solve_at,
             held_start=held_start,
+            approach=draw_range.solve_approach(self._accuracy.draw, scratch_params, solve_at.timestamp()),
             forecast=ForecastSeries(
                 prices=horizon.prices,
                 outdoor_temps=horizon.outdoor_temps,
diff --git a/custom_components/heatpump_optimizer/draw_range.py b/custom_components/heatpump_optimizer/draw_range.py
index 064d02365c..f6b1c6a86e 100644
--- a/custom_components/heatpump_optimizer/draw_range.py
+++ b/custom_components/heatpump_optimizer/draw_range.py
@@ -35,10 +35,12 @@ from __future__ import annotations
 
 from collections import deque
 from dataclasses import dataclass, field
-from typing import Any, Deque
+from typing import Any, Deque, NamedTuple
 
 import numpy as np
 
+from . import runs
+from .approach import BIN_MIN, ApproachProfile, entry_levels, ramp_levels, stored_config
 from .thermal_model import InstallCapability, on_threshold_kw, planned_draw_runs
 
 #: A metered draw at or below this is standby, circulation and controller
@@ -477,6 +479,7 @@ class DrawRange:
     floor_since: int = 0
     #: The steady-run map rows: never read by the window or the latch.
     map: MapRows = field(default_factory=MapRows)
+    approach: ApproachProfile = field(default_factory=ApproachProfile)
 
     def idle_kw(self) -> float | None:
         """The learned idle draw, or ``None`` while too few readings."""
@@ -697,6 +700,7 @@ class DrawRange:
             **({} if self.floor_kw is None else {"floor_kw": self.floor_kw}),
             # Absent with no rows: a store that never kept one is unchanged.
             **({"map_rows": self.map.as_columns()} if self.map.rows else {}),
+            **({"approach": self.approach.as_dict()} if self.approach.config is not None else {}),
             **({} if self.map.sweep is None else {"sweep": self.map.sweep.as_dict()}),
         }
 
@@ -714,13 +718,11 @@ class DrawRange:
         out.ceiling.extend(_stored_ceiling(data))
         out.overdraws = _stored_overdraws(data)
         out.map = _stored_map(data)
-        try:
-            lo, hi = (float(v) for v in data["config"])
-        except (TypeError, ValueError, OverflowError, KeyError, IndexError):
-            return out
-        if not (np.isfinite(lo) and np.isfinite(hi)):
+        out.approach = ApproachProfile.of_record(data)
+        config = stored_config(data)
+        if config is None:
             return out
-        out.config = (lo, hi)
+        out.config = lo, _ = config
         out.engaged = data.get("engaged") is True
         raw = data.get("samples")
         rows = raw if isinstance(raw, list) else []
@@ -1026,8 +1028,8 @@ def fold(
     distorted: bool,
     defrost: bool,
     command: Any = None,
-    experiment_s: float | None = None,
     ceiling_frozen: bool = False,
+    span: Span | None = None,
 ) -> None:
     """Fold one interval into ``draw`` when it is a running sample.
 
@@ -1038,10 +1040,10 @@ def fold(
     ``ceiling_c``), or ``None`` where nothing commands the draw. An interval
     held at the gate with no hot water asked is an idle reading.
 
-    ``experiment_s`` is the interval's start, epoch seconds, where the
-    system-identification experiment commanded it -- the mode the interval's
-    own action carried, captured beside its split and command, never the
-    action adopted since -- else ``None``. Such an interval that
+    ``span.experiment``: the system-identification experiment commanded the
+    interval -- the mode the interval's own action carried, captured beside
+    its split and command, never the action adopted since; its start keys the
+    ceiling store's sample. Such an interval that
     ``takes_ceiling`` goes to the ceiling store and NOT to the window, so no
     experiment's draw can trip the window's latch; every other interval
     folds into the window as before. ``ceiling_frozen`` refuses that store
@@ -1055,17 +1057,57 @@ def fold(
     A sweep's interval is one any of whose passes the sweep commanded
     (``MapRows.commit_runs`` says so). It is the one place decided here to
     feed the map rows. It also feeds the ceiling store where it ``takes_ceiling``
-    (its band-top level, the probe's command exactly). It feeds nothing else: never the window,
-    whose latch and draw-floor judgement read the plan's asks, and never an
-    idle reading.
+    (its band-top level, the probe's command exactly). It feeds nothing else:
+    never the window, whose latch and draw-floor judgement read the plan's
+    asks, and never an idle reading. Nor is it an approach sample, whose entry
+    and wind-down read the plan's asks too; it moves only the approach's run clock.
+
+    Then, given a ``span`` (the interval's start and end, epoch seconds),
+    the approach learner folds it (:func:`note_approach`). A wind-down is no
+    idle reading. A sample inside the learned approach adds no pair to the
+    window, where it would read as a pump that ignores its ask. A
+    ``span.charged`` interval (a dwell that saw hot water) moves only the
+    approach's run clock: a charge before a space run leaves the run an entry.
     """
-    space, dhw = split
     sweep = draw.map.commit_runs(keep=not (frozen or distorted))
+    if span is not None and span.charged:
+        note_approach(draw, None, split, params, span, sample=False)
+        return
+    experiment_s = span.start_s if span is not None and span.experiment else None
+    blocked = frozen or distorted or defrost
+    running = is_running_space(drawn_kw, *split, frozen=frozen, distorted=distorted, defrost=defrost)
+    kind = None if span is None else note_approach(
+        draw, drawn_kw, split, params, span, sample=not sweep and (running or not blocked))
+    _fold_window(
+        draw, None if kind else drawn_kw, split, params, blocked=blocked, running=running,
+        command=command, experiment_s=experiment_s, ceiling_frozen=ceiling_frozen, sweep=sweep)
+
+
+def _fold_window(
+    draw: DrawRange,
+    drawn_kw: float | None,
+    split: tuple[float, float],
+    params: Any,
+    *,
+    blocked: bool,
+    running: bool,
+    command: Any = None,
+    experiment_s: float | None = None,
+    ceiling_frozen: bool = False,
+    sweep: bool = False,
+) -> None:
+    """:func:`fold`'s window, idle and ceiling arms, the map rows already
+    committed: the interval as a running sample (``running``,
+    :func:`is_running_space`), an idle reading (nothing ``blocked`` on the
+    meter), or a ceiling-store sample. ``drawn_kw`` is ``None`` after the
+    approach took the interval; ``sweep`` marks a sweep's interval.
+    """
+    space, dhw = split
     if drawn_kw is None:
         return
-    if not sweep and is_idle_reading(dhw, command, blocked=frozen or distorted or defrost):
+    if not sweep and is_idle_reading(dhw, command, blocked=blocked):
         draw.observe_idle(drawn_kw)
-    if not is_running_space(drawn_kw, space, dhw, frozen=frozen, distorted=distorted, defrost=defrost):
+    if not running:
         return
     if experiment_s is not None and draw.takes_ceiling(drawn_kw, command):
         if not ceiling_frozen:
@@ -1077,6 +1119,86 @@ def fold(
         )
 
 
+class Span(NamedTuple):
+    """One settled interval for :func:`fold`: its start and end, epoch
+    seconds, and whether its dwell saw hot water."""
+
+    start_s: float
+    end_s: float
+    charged: bool = False
+    #: The system-identification experiment commanded it (``fold``'s ceiling arm).
+    experiment: bool = False
+
+
+def inside_approach(draw: DrawRange | None) -> float | None:
+    """The draw :func:`expect` expected of the interval in hand where it sits
+    inside a run's learned approach, kW, else ``None``."""
+    return None if draw is None else draw.approach.expected_kw
+
+
+def approach_floor_kw(draw: DrawRange, params: Any) -> float:
+    """The floor an approach is read against: the learned floor where set,
+    else the live configured minimum (the window may be keyed to none yet)."""
+    return float(params.min_electrical_power) if draw.floor_kw is None else draw.floor_kw
+
+
+def note_approach(
+    draw: DrawRange, drawn_kw: float | None, split: tuple[float, float], params: Any,
+    span: Span | tuple[float, float], *, sample: bool,
+) -> str | None:
+    """Fold one interval into the approach learner and move its run clock:
+    ``"ramp"`` for a wind-down sample, ``"inside"`` for an entry sample at an
+    age the learned profile still covers, else ``None``. Every paired interval
+    comes here, a hot-water one with ``drawn_kw`` ``None``, so a charge before
+    a space run leaves the run an entry."""
+    floor = approach_floor_kw(draw, params)
+    configured = (float(params.min_electrical_power), float(params.max_electrical_power))
+    return draw.approach.observe(
+        drawn_kw, split, floor, span[0], span[1], sample=sample, standby_kw=RUNNING_FLOOR_KW,
+        tolerance=AGREE_TOLERANCE, config=configured,
+    )
+
+
+def solve_approach(draw: DrawRange | None, params: Any, now_s: float) -> runs.Approach | None:
+    """The learned approach a solve at ``now_s`` reads (``runs.received``),
+    or ``None``: no evidence above the floor, or evidence keyed to another
+    configured range."""
+    if draw is None or draw.approach.config != (float(params.min_electrical_power), float(params.max_electrical_power)):
+        return None
+    floor = approach_floor_kw(draw, params)
+    entry = entry_levels(draw.approach, floor, AGREE_TOLERANCE)
+    ramp = ramp_levels(draw.approach, floor, AGREE_TOLERANCE)
+    if entry.size == 0 and ramp.size == 0:
+        return None
+    return runs.Approach(entry, ramp, draw.approach.age_h(now_s), BIN_MIN / 60.0)
+
+
+def expect(
+    draw: DrawRange, split: tuple[float, float], params: Any, now_s: float, dt_h: float,
+) -> float:
+    """The draw the plan expects of the meter over the live step, kW: the
+    shipped total plus the learned approach's excess at the live age
+    (``runs.received`` on that step); with none, the shipped total. Kept on
+    the profile while the step sits inside the approach, for the interval's
+    readers when it settles (:func:`inside_approach`)."""
+    space, dhw = split
+    got = runs.received(
+        np.array([float(space)]), dhw, solve_approach(draw, params, now_s),
+        dt=dt_h, p_max=params.max_electrical_power)
+    excess = float(got[0]) - float(space)
+    total = float(space) + float(dhw) + excess
+    return draw.approach.expect(total, inside=excess > 0.0)
+
+
+def received_schedule(draw: DrawRange | None, params: Any, space: Any, dhw: Any, now: Any, dt_h: float) -> Any:
+    """A published space schedule as the pump draws it (``runs.received``):
+    the array the objective costed, for a reader that prices or compares it.
+    ``now``: the solve's time, a timezone-aware datetime."""
+    if not space:
+        return space
+    return runs.received(np.asarray(space, dtype=float), np.asarray(dhw if dhw else 0.0, dtype=float), solve_approach(draw, params, now.timestamp()), dt=dt_h, p_max=params.max_electrical_power)
+
+
 def planned_range(
     draw: DrawRange, params: Any, cap: InstallCapability
 ) -> tuple[float, float] | None:
@@ -1157,6 +1279,9 @@ class SolveBand:
     min_reason: str = "awaiting"
     learned_min_kw: float | None = None
     min_samples: int = 0
+    #: The learned approach's entry energy above the floor this solve booked
+    #: per run out of a pause, kWh (``solve_approach``), or ``None``.
+    approach_kwh: float | None = None
 
     def as_dict(self) -> dict[str, Any]:
         return {
@@ -1173,6 +1298,7 @@ class SolveBand:
             "min_reason": self.min_reason,
             "learned_min_kw": None if self.learned_min_kw is None else round(self.learned_min_kw, 3),
             "min_samples": self.min_samples,
+            "approach_kwh": None if self.approach_kwh is None else round(self.approach_kwh, 3),
         }
 
 
@@ -1201,6 +1327,8 @@ def solve_band(
     samples = len(draw.ceiling)
     bottom = _bottom_fields(draw, cfg_min, cfg_max, cap.plan_writes_power(), applies_floor)
     floor = bottom["learned_min_kw"] if bottom["min_source"] == "metered" else None
+    entry = solve_approach(draw, params, now_s)
+    bottom["approach_kwh"] = None if entry is None else entry.entry_kwh(approach_floor_kw(draw, params), cfg_max)
 
     def band(top: float, source: str, reason: str, learned: float | None = None) -> SolveBand:
         min_kw = cfg_min if floor is None and source == "configured" else min(floor or cfg_min, top)
diff --git a/custom_components/heatpump_optimizer/flow_meter.py b/custom_components/heatpump_optimizer/flow_meter.py
index e0bd436b31..a230fbc7d9 100644
--- a/custom_components/heatpump_optimizer/flow_meter.py
+++ b/custom_components/heatpump_optimizer/flow_meter.py
@@ -6,11 +6,11 @@ learner never mixes two. A delivered-heat counter (#2261) ranks first: it
 integrates the compressor's cycling, which a point reading samples, and it
 answers per span (``heat_energy``), so a cycle reads ``None`` from it. A
 thermal power entity (#1955 fold e) is the direct reading at one instant.
-Without a heat meter, thermal output is flow x c_p x (supply - return) (#2016): the
-stand-in for the signals an install does not have, so a power entity or a
-frequency entity or sensor each outrank it
-(:func:`~.thermal_model.probe_install`). An install with none of the three
-keys reads exactly what it read before.
+Without either, a flow meter with both of the heat pump's water probes gives
+flow x c_p x (supply - return) (#2016), a measured heat ranked above every
+inference (``probe_install``'s ``flow_heat``), whatever electrical signal the
+install has. The meter sits in the heat-pump loop, on the probes' water. An
+install with none of the keys reads exactly what it read before.
 
 Kept free of Home Assistant imports so it can be unit-tested directly, like
 ``flow_lift``.
@@ -21,21 +21,78 @@ from typing import Any
 
 from . import const
 from .flow_lift import read_water_temps
-from .thermal_model import UNMETERED_POWER_FREEZE, probe_install
+from .heat_energy import SPACE, observed_duty
+from .thermal_model import FLOW_HEAT_KEYS, UNMETERED_POWER_FREEZE, probe_install
+
+#: The least flow, kg/s (1.2 L/min), the meter reads as water moving while the
+#: compressor runs on a duty it sees. Below it the loop's pump is off, air-locked
+#: or the meter dead: the reading is the input problem ``no_flow``.
+MIN_RUN_FLOW_KG_S = 0.02
+
+#: :func:`metered_run`'s answers. ``None`` is a compressor whose state is not
+#: known, which reads today's rule.
+RUN_METERED = "metered"
+RUN_STOPPED = "stopped"
+RUN_UNSEEN = "unseen"
+
+
+def metered_run(running: bool | None, duty: str | None, sees_dhw: bool) -> str | None:
+    """What the flow meter's water carries of the compressor's heat this cycle.
+
+    ``running``: the compressor's settled class (``running_signal.running_now``),
+    ``None`` unknown. ``duty``: the observed duty (``heat_energy.observed_duty``),
+    ``None`` for a combined or unobserved mode. ``sees_dhw``: the meter sits
+    before the hot-water diverter (``CONF_HEAT_METER_SEES_DHW``).
+
+    Stopped is :data:`RUN_STOPPED`: no heat, at any circulation. Running on a
+    duty the meter sees is :data:`RUN_METERED`. Running on hot water past a
+    space-side meter is :data:`RUN_UNSEEN`: that leg carries none of the heat,
+    a missing figure and no fault. Running on an unknown duty, and an unknown
+    compressor, are ``None``.
+    """
+    if running is None:
+        return None
+    if not running:
+        return RUN_STOPPED
+    if sees_dhw or duty == SPACE:
+        return RUN_METERED
+    return None if duty is None else RUN_UNSEEN
+
+
+def needs_probes(page: Any, current: Any) -> dict[str, str]:
+    """The options flow's refusal of a flow meter without both water probes.
+
+    ``page`` is one page's save, ``current`` the stored config it merges onto.
+    Judged only on a save that changes one of ``FLOW_HEAT_KEYS``, so a stored
+    install's unrelated edit is never blocked by a slot it did not touch.
+    """
+    saved = {**current, **page}
+    flow, *probes = FLOW_HEAT_KEYS
+    changed = any(k in page and page[k] != current.get(k) for k in FLOW_HEAT_KEYS)
+    if changed and saved.get(flow) and not all(map(saved.get, probes)):
+        return {"base": "flow_meter_needs_probes"}
+    return {}
 
 
 def thermal_output_kw(
     flow_kg_s: float | None,
     supply_c: float | None,
     return_c: float | None,
+    run: str | None = None,
 ) -> float | None:
     """Heat handed to the water in kW, or ``None`` with any input missing.
 
-    A supply no warmer than the return is no output: the pump is idle, or
-    the probes are crossed, and a negative kW is not a measurement.
+    ``run`` is :func:`metered_run`'s answer: a stopped compressor hands the
+    water nothing, a hot-water run past a space-side meter is not on this
+    water. Otherwise a supply no warmer than the return is no output (a
+    defrost, or the probes crossed): a negative kW is not a measurement.
     """
     if flow_kg_s is None or supply_c is None or return_c is None:
         return None
+    if run == RUN_STOPPED:
+        return 0.0
+    if run == RUN_UNSEEN:
+        return None
     drop = supply_c - return_c
     return (
         None
@@ -48,35 +105,36 @@ def read_heat_output_kw(
     reader: Any,
     config: Any,
     temps: tuple[float | None, float | None] | None = None,
+    run: str | None = None,
 ) -> float | None:
     """This cycle's thermal output, or ``None`` when it is not to be used.
 
     A configured heat counter answers alone and per span, so ``None`` here. A
     configured thermal entity answers alone: its reading in kW, ``None``
-    when unusable or negative. Otherwise the flow meter: ``temps`` is the
-    cycle's (supply, return) when already read, so the two slots are not
-    read twice. ``None`` when the flow key is unset, when a power or
-    frequency signal exists, or when the flow, supply or return cannot be
-    read.
+    when unusable or negative. Otherwise the flow meter with both water
+    probes (``probe_install``'s ``flow_heat``). ``temps`` is the cycle's
+    (supply, return) when already read, so the two slots are not read twice.
+    ``run`` is :func:`metered_run`'s: on a metered run a flow under
+    :data:`MIN_RUN_FLOW_KG_S` is the reader's ``no_flow`` problem and
+    ``None``. ``None`` without a source, or when the flow, supply or return
+    cannot be read.
     """
     cfg = config or {}
-    cap = probe_install(cfg)
     if cfg.get(const.CONF_HEAT_ENERGY_ENTITY):
         return None
-    if cap.measured_heat:
+    if cfg.get(const.CONF_THERMAL_POWER_ENTITY):
         heat = reader.read_power_kw(const.CONF_THERMAL_POWER_ENTITY)
         kw = heat.value if heat.ok else None
         return kw if kw is not None and kw >= 0.0 else None
-    if (
-        not cfg.get(const.CONF_FLOW_METER_ENTITY)
-        or cap.measured_power
-        or cap.frequency
-    ):
+    if not probe_install(cfg).flow_heat:
         return None
-    flow = reader.read_flow_kg_s(const.CONF_FLOW_METER_ENTITY)
+    flow = reader.read_flow_kg_s(
+        const.CONF_FLOW_METER_ENTITY,
+        min_kg_s=MIN_RUN_FLOW_KG_S if run == RUN_METERED else None,
+    )
     supply, returned = temps or read_water_temps(reader)
     return thermal_output_kw(
-        flow.value if flow.ok else None, supply, returned
+        flow.value if flow.ok else None, supply, returned, run
     )
 
 
@@ -92,7 +150,7 @@ def replay_freeze(
     interval whose delivered heat a thermal entity measured (``heat_kw``,
     the replay's own figure) replays that heat instead, so the reason is
     gone. Every other reason stands, and so does this one for an interval
-    without a measurement or an install whose figure is the flow meter's.
+    without a measurement.
     """
     lifted = (
         frozen == UNMETERED_POWER_FREEZE
@@ -143,9 +201,17 @@ def space_reference_cop(
     return float(model.compute_cop_dhw(outdoor_c, supply_c))
 
 
-def observe_water(bias: Any, reader: Any, config: Any) -> None:
-    """Fold this cycle's supply temperature and flow output into the flow-bias holder."""
+def observe_water(
+    bias: Any, reader: Any, config: Any, running: bool | None = None, signals: Any = None
+) -> None:
+    """Fold this cycle's supply temperature and heat output into the flow-bias holder.
+
+    ``running`` is the compressor's settled class and ``signals`` this cycle's
+    ``pump_signals`` read, whose duty :func:`metered_run` reads.
+    """
     temps = read_water_temps(reader)
+    duty = None if signals is None else observed_duty(signals.mode.key, signals.mode_live)
+    run = metered_run(running, duty, probe_install(config).heat_sees_dhw)
     bias.observe_temps(
-        temps[0], heat_output_kw=read_heat_output_kw(reader, config, temps)
+        temps[0], heat_output_kw=read_heat_output_kw(reader, config, temps, run)
     )
diff --git a/custom_components/heatpump_optimizer/inputs.py b/custom_components/heatpump_optimizer/inputs.py
index 830d93e496..8cf7e0380c 100644
--- a/custom_components/heatpump_optimizer/inputs.py
+++ b/custom_components/heatpump_optimizer/inputs.py
@@ -1080,12 +1080,7 @@ class InputReader:
     def _age_minutes(self, state: Any) -> float | None:
         """Minutes since the sensor last reported, or ``None`` if not knowable.
 
-        ``last_reported`` is preferred where Home Assistant provides it:
-        ``last_updated`` only moves when the state *object* changes, so a live
-        sensor re-reporting an unchanged value — a stable tank overnight — was
-        flagged stale while a genuinely dead sensor looked no different. A dead
-        sensor stops reporting too, so the fail-closed intent is preserved.
-        The chain and the comparison are :func:`state_age`'s.
+        The stamp chain (:func:`state_stamp`) and the comparison are :func:`state_age`'s.
         """
         age = state_age(state, self._utcnow())
         # A stamp ahead of now is not freshness. Clamping to 0.0 made a
@@ -1303,8 +1298,7 @@ class InputReader:
         )
         flag = parse_bool(reading.text, strict=strict_now)
         if flag is None:
-            if reading.problem is None:
-                reading.problem = "not_boolean"
+            _set_problem(reading, "not_boolean")
             return reading
         # Set even on a stale reading, mirroring ``read`` keeping ``value``:
         # ``ok`` is already False, and a caller that deliberately wants the
@@ -1321,8 +1315,7 @@ class InputReader:
         converted = normalize_power_kw(reading.value, state_unit(state))
         if converted is None:
             reading.value = None
-            if reading.problem is None:
-                reading.problem = "unknown_unit"
+            _set_problem(reading, "unknown_unit")
             return reading
         reading.value = converted
         return reading
@@ -1335,10 +1328,11 @@ class InputReader:
             return None
         return state_power_kw(self.hass.states.get(entity_id), sign=sign)
 
-    def read_flow_kg_s(self, key: str) -> InputReading:
+    def read_flow_kg_s(self, key: str, *, min_kg_s: float | None = None) -> InputReading:
         """Read a water-flow entity and normalise it to kg/s (#2016).
 
-        An unknown unit and a negative reading are absent, not adopted.
+        An unknown unit and a negative reading are absent, not adopted; a flow
+        under ``min_kg_s``, where water must move (``flow_meter.metered_run``), is ``no_flow``.
         """
         reading = self.read(key)
         if reading.value is None:
@@ -1350,6 +1344,8 @@ class InputReader:
             _set_problem(reading, "unknown_unit" if converted is None else "implausible")
             return reading
         reading.value = converted
+        if min_kg_s is not None and converted < min_kg_s:
+            _set_problem(reading, "no_flow")
         return reading
 
 
@@ -1536,6 +1532,7 @@ def stale_summary(health: InputHealth) -> str:
 PROBLEM_WORDS: dict[str, str] = {
     "implausible": "outside its plausible range",
     "missing_entity": "entity not found",
+    "no_flow": "no flow while the compressor runs",
     "not_boolean": "not a yes/no flag",
     "not_numeric": "not a number",
     "stale": "stale",
diff --git a/custom_components/heatpump_optimizer/manifest.json b/custom_components/heatpump_optimizer/manifest.json
index bdc7442306..d2fdcc6a44 100644
--- a/custom_components/heatpump_optimizer/manifest.json
+++ b/custom_components/heatpump_optimizer/manifest.json
@@ -25,5 +25,5 @@
     "scipy>=1.10.0",
     "threadpoolctl>=3.5.0"
   ],
-  "version": "10.2.1"
+  "version": "10.2.2"
 }
diff --git a/custom_components/heatpump_optimizer/optimizer.py b/custom_components/heatpump_optimizer/optimizer.py
index db1e0de9f6..54ab12eff9 100644
--- a/custom_components/heatpump_optimizer/optimizer.py
+++ b/custom_components/heatpump_optimizer/optimizer.py
@@ -353,9 +353,11 @@ def _shipped_and_received(
 ) -> tuple[np.ndarray, np.ndarray | None, np.ndarray]:
     """The level each circuit ships at, and the space draw the house receives.
 
-    The two differ only where a priced stop keeps the compressor off for part
-    of a step (``duty_legs.delivered_space``); with no availability vector the
-    received draw is the shipped array itself, the same object. Space is
+    The two differ where a run's first steps or a pause's draw the learned
+    approach (``runs.received``, true objective only). They differ too where a
+    priced stop then keeps the compressor off for part of a step
+    (``duty_legs.delivered_space``). With neither, the received draw is the
+    shipped array itself, the same object. Space is
     scored as it stands, and what stands is a committed plan
     (:func:`_commit_runs`); hot water is its planner's, so a clamped install's
     ships as its projection, which a descent leaves out.
@@ -363,9 +365,11 @@ def _shipped_and_received(
     if dhw is not None and opt.config.clamp_planned_levels and not descent:
         dhw = project_planned_levels(
             dhw, opt.model.params.min_electrical_power, opt.model.params.max_electrical_power)
+    received = space if descent else runs.received(space, 0.0 if dhw is None else dhw, opt._approach, dt=opt.config.dt_hours, p_max=opt.model.params.max_electrical_power)
     if avail is None or dhw is None:
-        return space, dhw, space
-    return space, dhw, duty_legs.delivered_space(space, dhw, avail, _duty_floor(opt))
+        return space, dhw, received
+    return space, dhw, duty_legs.delivered_space(received, dhw, avail, _duty_floor(opt))
+
 
 
 def _switch_cost_fn(
@@ -564,7 +568,7 @@ def _run_plans(
     heats = (hi >= floor) & ((other <= 0.0) | (space >= floor / 2.0))
     masks = runs.candidates(
         space + other, h.prices, floor, hi + other, opt.config.start_price,
-        dt=h.dt, running=h.compressor_running,
+        dt=h.dt, running=h.compressor_running, entry_kwh=0.0 if opt._approach is None else opt._approach.entry_kwh(floor, opt.model.params.max_electrical_power),
         forced=np.where((other > 0.0) | (lo > 0.0), 1.0, np.where(hi + other <= 0.0, 0.0, np.nan)),
     )
     idle = np.where(cycled, space, lo)
@@ -3204,6 +3208,7 @@ class SolveInputs:
     #: The compressor runs at solve time: a run that continues from it is no
     #: start, in the start term and in the published count alike.
     compressor_running: bool = False
+    approach: runs.Approach | None = None  # a run's learned first steps, read as received draw
 
 
 def _horizon_weather(series: ForecastSeries, n_steps: int) -> WeatherSeries:
@@ -3554,6 +3559,7 @@ class HeatPumpOptimizer:
         #: The ``duty_legs.availability`` vector the last space solve scored
         #: with, riding beside its plan; ``None`` when no stop is charged.
         self._space_avail: np.ndarray | None = None
+        self._approach: runs.Approach | None = None
         #: The solve's starting buffer temperature; floors the settlement
         #: value cap so pre-stored heat cannot be drained for free.
         self._initial_buffer_temp: float | None = None
@@ -4438,18 +4444,12 @@ class HeatPumpOptimizer:
         # Only reduce slab pre-heating, not immediate comfort heating
         solar_reduction = 1.0 - 0.4 * solar_fraction  # max 40% reduction
 
-        # --- Wind analysis ---
-        # Look at future wind speeds and compute anticipated heat loss increase
-        wind_weights = np.exp(-np.arange(n) * dt_hours / 12.0)  # decay over 12h
-        wind_weights /= wind_weights.sum()
-        avg_future_wind = float(np.sum(wind_speeds * wind_weights))
+        # --- Wind and rain: upcoming, weighted by a 12 h decay, raise heat loss ---
+        future_weights = np.exp(-np.arange(n) * dt_hours / 12.0)
+        future_weights /= future_weights.sum()
+        avg_future_wind = float(np.sum(wind_speeds * future_weights))
         wind_anticipation = 1.0 + self.model.params.wind_sensitivity * avg_future_wind
-
-        # --- Rain analysis ---
-        # Upcoming rain increases heat loss
-        rain_weights = np.exp(-np.arange(n) * dt_hours / 12.0)
-        rain_weights /= rain_weights.sum()
-        avg_future_precip = float(np.sum(precipitation * rain_weights))
+        avg_future_precip = float(np.sum(precipitation * future_weights))
         rain_anticipation = 1.0
         if avg_future_precip > 0.1:
             rain_intensity = min(avg_future_precip / 2.0, 1.0)
@@ -4675,6 +4675,7 @@ class HeatPumpOptimizer:
         # #1295: the plan the caller hands in -- the coordinator seeds it from
         # the last shipped plan -- is one extra candidate on the FIRST solve
         # only; ``_warm_start_starts`` says why later solves get none.
+        self._approach = inputs.approach
         # Later rungs ship per stage call's lowest (``_first_solve_branches``).
         result = _solve(self._warm_start_starts(n_steps), branch=_first_solve_branches(
             self, space_pins, dhw_pins, repair_caps is not None))
@@ -5526,7 +5527,7 @@ class HeatPumpOptimizer:
 
             # Electricity cost, piecewise in PV surplus. ``float()`` is
             # identity on the 1-D branch's return and states it.
-            drawn = combined if heat_power is space_power else heat_power + dhw_plan_power
+            drawn = combined if heat_power is space_power else heat_power + (0.0 if dhw_plan_power is None else dhw_plan_power)
             energy_cost = (
                 float(energy_cost_of(drawn)) * self.config.price_weight
             )
@@ -5592,7 +5593,7 @@ class HeatPumpOptimizer:
             )
             return self._cost_terms_batch(
                 traj,
-                grid_power if heat_matrix is space_matrix else heat_matrix + dhw_plan_power,
+                grid_power if heat_matrix is space_matrix else heat_matrix + (0.0 if dhw_plan_power is None else dhw_plan_power),
                 level_cost=_with_switch_cost(
                     _with_switch_cost(capacity_batch(grid_power, descent), start_cost(grid_power, descent)),
                     switch_cost(space_matrix, dhw_plan_power, descent)),
@@ -5723,7 +5724,7 @@ class HeatPumpOptimizer:
             optimal_power = initial_power
             status = f"failed ({e})"
 
-        # Simulate with optimal schedule
+        # Simulate with optimal schedule, as received (``_shipped_and_received``)
         (
             room_temps,
             slab_temps,
@@ -5733,7 +5734,7 @@ class HeatPumpOptimizer:
             _,
             wood_temps,
             _,
-        ) = _space_traj(optimal_power)
+        ) = _space_traj(_shipped_and_received(self, optimal_power, None, None)[2])
         # The achieved objective, for candidate comparison across valve
         # schedules. One extra evaluation, robust on the failure path too.
         achieved_objective = float(objective(optimal_power))
@@ -5963,8 +5964,7 @@ class HeatPumpOptimizer:
             space, dhw = _realize_joint(self.config.clamp_planned_levels, space, dhw, p_min, p_max)
             # Received through the vector the adopted solve scored with, never a
             # rebuilt one; the schedule and the achieved objective keep the level.
-            heat = space if self._space_avail is None else duty_legs.delivered_space(
-                space, dhw, self._space_avail, _duty_floor(self))
+            heat = _shipped_and_received(self, space, dhw, self._space_avail)[2]
             end: list[ThermalState] = []
             walk = self.model.simulate_trajectory_with_dhw(
                 initial_state=initial_state, space_power_schedule=heat, dhw_power_schedule=dhw,
diff --git a/custom_components/heatpump_optimizer/payload.py b/custom_components/heatpump_optimizer/payload.py
index 49c2919dee..c4e089a2d3 100644
--- a/custom_components/heatpump_optimizer/payload.py
+++ b/custom_components/heatpump_optimizer/payload.py
@@ -107,6 +107,11 @@ REASON_PUMP_MODE = "pump_mode"
 #: heating" was the costliest attribution category (#2256).
 REASON_BOOST = "boost"
 
+#: A channel is empty because the user blocked it with a block switch or the
+#: card's block panel (``boost.py``). Neither the plan nor the pump's mode
+#: chose that. The settlement books no planned heat on it (an idle code).
+REASON_BLOCK = "block"
+
 #: The user selected the global comfort mode, which commands a fixed share of
 #: nameplate power. Like ``REASON_BOOST`` it is a whole-action cause and not a
 #: plan step's reason; without it that mode's draw booked "untagged".
@@ -139,7 +144,7 @@ REASON_UNTAGGED = "untagged"
 #: and planned to another.
 IDLE_REASONS = frozenset({
     REASON_IDLE, REASON_IDLE_OTHER, REASON_IDLE_FUSE, REASON_IDLE_SOLAR,
-    REASON_IDLE_DEARER, REASON_IDLE_COASTING, REASON_PUMP_MODE,
+    REASON_IDLE_DEARER, REASON_IDLE_COASTING, REASON_PUMP_MODE, REASON_BLOCK,
 })
 
 #: The ledger lines a resistive element's kWh book under, one per source
diff --git a/custom_components/heatpump_optimizer/pump_arbiter.py b/custom_components/heatpump_optimizer/pump_arbiter.py
index c8cfd60fe1..75d2c5c105 100644
--- a/custom_components/heatpump_optimizer/pump_arbiter.py
+++ b/custom_components/heatpump_optimizer/pump_arbiter.py
@@ -1425,10 +1425,10 @@ def _sweep_tank_cold(inp: ArbiterInputs) -> bool:
 
 
 def _without_block(coord: Any, duty: str | None, now: datetime) -> str | None:
-    """Drop a blocked duty. No block leaves ``duty`` unchanged, including None."""
+    """Drop a blocked duty in force. No block leaves ``duty`` unchanged, including None."""
     held = boost.held_for(coord)
-    space_off = held.block_active(boost.CHANNEL_SPACE, now)
-    dhw_off = held.block_active(boost.CHANNEL_DHW, now)
+    space_off = held.block_in_force(boost.CHANNEL_SPACE, now)
+    dhw_off = held.block_in_force(boost.CHANNEL_DHW, now)
     if not space_off and not dhw_off:
         return duty
     if duty == "idle":
@@ -1448,22 +1448,23 @@ def _without_block(coord: Any, duty: str | None, now: datetime) -> str | None:
     return "idle"
 
 
-def block_cold_lease(inp: ArbiterInputs, now: datetime) -> bool:
+def block_cold_lease(inp: ArbiterInputs, now: datetime, room_k: float = 0.0, outdoor_k: float = 0.0) -> bool:
     """Whether the cold rail would hand space heat back.
 
     Outdoor below :data:`COLD_RAIL_C` and the room below the plan's
     temperature for this step — the pair :func:`_leased` consults, without
     the lease timer. An unknown room or plan while it is that cold counts,
-    so a block cannot keep space heat off on a missing reading.
+    so a block cannot keep space heat off on a missing reading. The ``_k``
+    margins raise both: the resume test of ``boost.hold_off``.
     """
     outdoor = getattr(inp.state, "outdoor_temperature", None)
-    if outdoor is None or float(outdoor) >= COLD_RAIL_C:
+    if outdoor is None or float(outdoor) >= COLD_RAIL_C + outdoor_k:
         return False
     room = getattr(inp.state, "room_temperature", None)
     planned = _planned_room(None if inp.plan_stale else inp.plan, now)
     if room is None or planned is None:
         return True
-    return float(room) < float(planned)
+    return float(room) < float(planned) + room_k
 
 
 def ran_kw(inp: ArbiterInputs) -> float:
@@ -1901,8 +1902,6 @@ async def _arbitrate(coord: Any, held: ArbiterState, inp: ArbiterInputs, mode: s
             await _persist(coord)
         if inp.mode == MODE_OFF:
             return
-    if boost.release_blocked(coord, inp, now):
-        await boost.persist(coord)
     duty = _step_duty(coord, held, inp, now)
     closed = _observe(held, inp, duty, now, faulted)
     await _save_closed_row(held, coord.hass, coord.entry, closed)
@@ -1987,7 +1986,7 @@ def _share(coord: Any, inp: ArbiterInputs, duty: str | None, now: datetime) -> s
     held = boost.held_for(coord)
     i = plan_step_index(inp.plan, now)
     if (i is None or inp.mode not in (MODE_AUTO, MODE_ECONOMY) or inp.disinfecting
-            or any(held.active(c, now) or held.block_active(c, now) for c in (boost.CHANNEL_SPACE, boost.CHANNEL_DHW))):
+            or any(held.active(c, now) or held.block_in_force(c, now) for c in (boost.CHANNEL_SPACE, boost.CHANNEL_DHW))):
         return duty
     return duty_switch.served_leg(
         duty_switch.record_for(coord), inp.plan, i, duty, now, EntryConfig.from_mapping(inp.config), PLAN_STEP_MINUTES)
@@ -2055,14 +2054,14 @@ def step_supply(inp: ArbiterInputs, boosts: Any, now: datetime) -> bool | None:
 
     ``None`` wherever the cycle's own write does not come from the plan's
     step: a non-plan mode, an experiment's override, a stale or missing plan,
-    or an instant outside it. A live boost on either channel (``boosts``, the
-    coordinator's ``boost.BoostState``) is on, as ``boost.overlay`` makes the
-    action the cycle writes.
+    or an instant outside it. A full block (``boosts``, the coordinator's
+    ``boost.BoostState``) is off, and a live boost on either channel is on,
+    as ``boost.overlay`` makes the action the cycle writes.
     """
     if not _plan_speaks(inp):
         return None
-    if boosts.active(boost.CHANNEL_SPACE, now) or boosts.active(boost.CHANNEL_DHW, now):
-        return True
+    if boosts.full_block(now) or boosts.active(boost.CHANNEL_SPACE, now) or boosts.active(boost.CHANNEL_DHW, now):
+        return not boosts.full_block(now)
     i = _covering_step(inp, now)
     return None if i is None else plan_step_runs(inp.plan, i)
 
diff --git a/custom_components/heatpump_optimizer/runs.py b/custom_components/heatpump_optimizer/runs.py
index 0e3e068a09..ebf576af5a 100644
--- a/custom_components/heatpump_optimizer/runs.py
+++ b/custom_components/heatpump_optimizer/runs.py
@@ -26,7 +26,7 @@ shortest run and pause.
 from __future__ import annotations
 
 from datetime import timedelta
-from typing import Any, Callable
+from typing import Any, Callable, NamedTuple
 
 import numpy as np
 
@@ -54,6 +54,33 @@ _TIE_BREAK = 1e-9
 #: Float slack on a level or an energy compared against the floor, kW or kWh.
 _SLACK = 1e-9
 
+class Start(NamedTuple):
+    """What a start costs :func:`commit`: its price, and the learned entry's
+    energy above the level a run out of a pause draws (:meth:`Approach.entry_kwh`)."""
+
+    cost: float
+    entry_kwh: float = 0.0
+
+
+class Approach(NamedTuple):
+    """The learned approach a plan's runs draw (``approach.entry_levels``,
+    ``approach.ramp_levels``): levels by ``bin_h`` bin after a space-run
+    entry and after a run's end, kW, and the live run's age at step 0, hours
+    (``ApproachProfile.age_h``: ``0.0`` with none live, ``None`` unknown)."""
+
+    entry: np.ndarray
+    ramp: np.ndarray
+    age_h: float | None
+    bin_h: float
+
+    def entry_kwh(self, level: float, p_max: float = np.inf) -> float:
+        """The entry's energy above ``level``, kWh: what a run started from a
+        pause draws beyond its shipped level, each bin's excess under
+        ``p_max`` as :func:`received` adds it (an on/off pump, ``level`` at
+        ``p_max``, books none)."""
+        return float(np.sum(np.clip(self.entry - level, 0.0, max(p_max - level, 0.0)))) * self.bin_h
+
+
 #: One thing a step may do in a program: from the scalars of the cells it
 #: leaves, and whether those cells were running, to the scalars it arrives
 #: with and what it pays (infinite where it may not be done).
@@ -108,6 +135,64 @@ def edge_count(total: Any, running: bool = False) -> int:
     return int(np.sum(on & ~np.r_[bool(running), on[:-1]]))
 
 
+def _mean_excess(levels: np.ndarray, bin_h: float, age_h: float, dt: float, shipped: float) -> float:
+    """The mean over ``[age_h, age_h + dt)`` of ``levels`` (one per ``bin_h``
+    bin, none past the last) above ``shipped``, kW."""
+    total = 0.0
+    for j in range(max(int(age_h // bin_h), 0), min(levels.size, int(np.ceil((age_h + dt) / bin_h)))):
+        overlap = min(age_h + dt, (j + 1) * bin_h) - max(age_h, j * bin_h)
+        if overlap > 0.0:
+            total += max(float(levels[j]) - shipped, 0.0) * overlap
+    return total / dt
+
+
+def received(space: Any, dhw: Any, approach: Approach | None, *, dt: float, p_max: float) -> Any:
+    """The space draw the pump takes for a shipped space plan, kW per step,
+    given the learned ``approach``. A ``[B, n]`` batch is read row by row, so
+    each row is the one-row answer bit for bit.
+
+    A space run is read off the space plan alone (``MIN_RUNNING_DRAW_KW``): a
+    charge beside a run is no entry, a charge before one leaves it one. A step
+    inside a run at age ``a`` takes the shipped level plus the mean of
+    ``approach.entry`` above it over ``[a, a + dt)``: ``max(shipped, entry)``
+    at bin resolution. A pause's steps after a run's end take
+    ``approach.ramp`` alike, and every other step the shipped level. What is added never
+    takes the step above ``p_max`` less its hot water. ``approach.age_h`` is
+    the live run's age at step 0: ``0.0`` with no run live, ``None`` unknown,
+    which books no entry and no ramp until the plan's next edge. No approach
+    or no levels: ``space`` itself, the same object.
+    """
+    if approach is None or (approach.entry.size == 0 and approach.ramp.size == 0):
+        return space
+    shipped = np.asarray(space, dtype=float)
+    hot = np.broadcast_to(np.asarray(dhw, dtype=float), shipped.shape)
+    if shipped.ndim == 2:
+        return np.stack([_received_row(shipped[b], hot[b], approach, dt, p_max) for b in range(shipped.shape[0])])
+    return _received_row(shipped, hot, approach, dt, p_max)
+
+
+def _received_row(shipped: np.ndarray, hot: np.ndarray, approach: Approach, dt: float, p_max: float) -> np.ndarray:
+    """:func:`received` of one plan: a walk carrying the run's age and the
+    time since its end."""
+    out = shipped.copy()
+    age_h = approach.age_h
+    live = age_h is None or age_h > 0.0
+    age: float | None = None if age_h is None or age_h <= 0.0 else float(age_h)
+    for k in range(shipped.size):
+        on = bool(shipped[k] > MIN_RUNNING_DRAW_KW)
+        if on != live:
+            # an edge: a run entered starts its age at 0, a run left starts the pause's;
+            # a run of unknown age leaves no pause to time
+            age = 0.0 if on or age is not None else None
+        live = on
+        if age is None:
+            continue
+        add = _mean_excess(approach.entry if on else approach.ramp, approach.bin_h, age, dt, float(shipped[k]))
+        out[k] = shipped[k] + min(add, max(float(p_max) - float(hot[k]) - float(shipped[k]), 0.0))
+        age += dt
+    return out
+
+
 def realizable(total: Any, floor: float) -> bool:
     """Every step off or at the floor or above: the plan runs as it stands."""
     q = np.asarray(total, dtype=float)
@@ -115,7 +200,7 @@ def realizable(total: Any, floor: float) -> bool:
 
 
 def commit(
-    q: Any, prices: Any, floor: float, caps: Any, start_cost: float, band: int,
+    q: Any, prices: Any, floor: float, caps: Any, start_cost: float | Start, band: int,
     *, dt: float, running: bool = False, forced: Any = None,
     lengths: tuple[int, int] = (1, 1),
 ) -> tuple[np.ndarray, bool]:
@@ -133,10 +218,15 @@ def commit(
     cut a run or a pause short. A balance outside the band is held at the
     edge cell and pays :data:`OUT_OF_BAND` for the energy outside: ``False``
     says the mask left the band, a best effort and never a refusal.
+    A :class:`Start` carries the learned entry's energy above the level: a
+    run started out of a pause also moves the balance by it and pays its
+    step's price for it, so the energy an entry delivers is left out later.
+    At zero the run action is :func:`_shift`.
     """
     q = np.asarray(q, dtype=float)
     n = q.size
     min_on = lengths[0]
+    start_cost, entry_kwh = start_cost if isinstance(start_cost, Start) else Start(float(start_cost))
     f = floor_kw(floor)
     cap = np.broadcast_to(np.asarray(caps, dtype=float), (n,))
     want = np.full(n, np.nan) if forced is None else np.array(forced, dtype=float)[:n]
@@ -159,12 +249,13 @@ def commit(
         ran, paused = tie_break(bool(q[k] > 0.0))
         cost, bal, back = advance(
             cost, bal, state_moves(*lengths, want[k]),
-            ([_shift((level[k] - q[k]) * dt, price[k] * level[k] * dt + ran)], [_shift(-q[k] * dt, paused)]),
+            ([_entry_action((level[k] - q[k]) * dt, price[k] * level[k] * dt + ran, entry_kwh, price[k])], [_shift(-q[k] * dt, paused)]),
             float(start_cost), cells, min_on)
         trail.append(back)
     ending = cost + fine * np.maximum(np.abs(bal) - f * dt / 2.0, 0.0)
     mask = read_back(trail, ending, min_on)[0]
-    walk = np.cumsum(np.where(mask, level, 0.0) - q) * dt
+    entered = mask & ~np.r_[bool(running), mask[:-1]]
+    walk = np.cumsum(np.where(mask, level, 0.0) * dt + entered * float(entry_kwh) - q * dt)
     tracked = bool(
         np.all(np.abs(walk) <= half * quantum + _SLACK) and abs(walk[-1]) <= f * dt / 2.0 + _SLACK)
     return mask, tracked
@@ -172,7 +263,7 @@ def commit(
 
 def candidates(
     q: Any, prices: Any, floor: float, caps: Any, start_cost: float,
-    *, dt: float, running: bool = False, forced: Any = None,
+    *, dt: float, running: bool = False, forced: Any = None, entry_kwh: float = 0.0,
 ) -> list[np.ndarray]:
     """:func:`commit`'s distinct masks over :data:`BANDS`, tightest first, at
     the step counts of :data:`MIN_RUN` and :data:`MIN_PAUSE`.
@@ -187,7 +278,7 @@ def candidates(
         if tracked and band > BANDS[-1]:
             break
         mask, exact = commit(
-            q, prices, floor, caps, start_cost, band, dt=dt, running=running,
+            q, prices, floor, caps, Start(float(start_cost), entry_kwh), band, dt=dt, running=running,
             forced=forced, lengths=lengths,
         )
         tracked |= exact
@@ -229,6 +320,14 @@ def _shift(change: float, paid: float) -> Action:
     return lambda bal, _ran: (bal + change, paid)
 
 
+def _entry_action(change: float, paid: float, entry_kwh: float, price: float) -> Action:
+    """:func:`commit`'s run action: :func:`_shift`, and out of a pause the
+    entry's energy above the level besides, at the step's price."""
+    if not entry_kwh > 0.0:
+        return _shift(change, paid)
+    return lambda bal, ran: (bal + change + (0.0 if ran else entry_kwh), paid + (0.0 if ran else price * entry_kwh))
+
+
 def advance(
     cost: np.ndarray, val: np.ndarray, allowed: list[tuple[int, int, bool]],
     actions: tuple[list[Action], list[Action]], start_cost: float, place: CellRule, min_on: int,
diff --git a/custom_components/heatpump_optimizer/sensor.py b/custom_components/heatpump_optimizer/sensor.py
index 9ecd71410c..cd334fe61f 100644
--- a/custom_components/heatpump_optimizer/sensor.py
+++ b/custom_components/heatpump_optimizer/sensor.py
@@ -2130,7 +2130,7 @@ def _pump_min_power(band: Any) -> dict[str, Any]:
 _MAX_ROW = {k: k for k in ("configured_max_kw", "planned_max_kw", "learned_max_kw", "samples", "since_s")}
 _MIN_ROW = {
     "configured_min_kw": "configured_min_kw", "planned_min_kw": "planned_min_kw",
-    "learned_min_kw": "learned_min_kw", "samples": "min_samples",
+    "learned_min_kw": "learned_min_kw", "samples": "min_samples", "approach_kwh": "approach_kwh",
 }
 
 
diff --git a/custom_components/heatpump_optimizer/services.py b/custom_components/heatpump_optimizer/services.py
index e8bdfecf40..81a33d464d 100644
--- a/custom_components/heatpump_optimizer/services.py
+++ b/custom_components/heatpump_optimizer/services.py
@@ -200,11 +200,15 @@ SERVICE_SCHEMA_SET_AWAY = vol.All(
 # minutes, extended by ``extend`` minutes, or cancelled with ``active: false``.
 # Neither length given starts the switch's two hours; both is refused here.
 # The range is judged in the handler, so its refusal is translated.
+# ``block: true`` blocks instead: the card's block panel sends channel
+# ``all`` (every channel the entry has) with a length; a single channel's
+# block is its switch's two-hour press, no length.
 SERVICE_SCHEMA_SET_BOOST = vol.Schema(
     {
-        vol.Required("channel"): vol.In(boost.CHANNELS),
+        vol.Required("channel"): vol.In((*boost.CHANNELS, boost.CHANNEL_ALL)),
         vol.Optional("entry_id"): cv.string,
         vol.Optional("active", default=True): cv.boolean,
+        vol.Optional("block", default=False): cv.boolean,
         vol.Exclusive("duration", "length"): vol.Coerce(float),
         vol.Exclusive("extend", "length"): vol.Coerce(float),
     }
@@ -681,7 +685,7 @@ def _boost_minutes(call: ServiceCall, key: str) -> timedelta | None:
     if length is None or boost.length_refused(length):
         low, high = (int(b.total_seconds() // 60) for b in (boost.BOOST_MIN, boost.BOOST_MAX))
         raise ServiceValidationError(
-            f'Invalid {key} "{minutes:g}": a boost lasts {low} to {high} minutes',
+            f'Invalid {key} "{minutes:g}": a boost or block lasts {low} to {high} minutes',
             translation_domain=DOMAIN,
             translation_key="boost_invalid_duration",
             translation_placeholders={
@@ -690,9 +694,32 @@ def _boost_minutes(call: ServiceCall, key: str) -> timedelta | None:
     return length
 
 
+def _refuse_block_shape(call: ServiceCall, channel: str, block: bool) -> None:
+    """Refuse ``all`` without ``block``, and a single channel's block given a
+    length: no single-channel chosen-length block exists (its switch is two
+    hours). A single channel's lengthless block passes."""
+    if block and channel != boost.CHANNEL_ALL and not any(call.data.get(k) is not None for k in ("duration", "extend")):
+        return
+    if channel == boost.CHANNEL_ALL:
+        raise ServiceValidationError(
+            "A channel of all needs block: true: it blocks every channel and boosts none",
+            translation_domain=DOMAIN,
+            translation_key="boost_all_needs_block",
+        )
+    raise ServiceValidationError(
+        f"A block of {channel} alone is the switch's two-hour block: it takes no duration or extend; "
+        "use channel all for a block of another length",
+        translation_domain=DOMAIN,
+        translation_key="block_length_needs_all",
+        translation_placeholders={"channel": channel},
+    )
+
+
 async def handle_set_boost(hass: HomeAssistant, call: ServiceCall) -> None:
-    """Start, extend or cancel one boost channel of each targeted entry (``boost.press``)."""
-    channel, active = call.data["channel"], call.data["active"]
+    """Start, extend or cancel one boost channel, or a block, of each targeted entry (``boost.press``)."""
+    channel, active, block = call.data["channel"], call.data["active"], call.data["block"]
+    if (channel == boost.CHANNEL_ALL) != block:
+        _refuse_block_shape(call, channel, block)
     duration = _boost_minutes(call, "duration")
     extend = _boost_minutes(call, "extend")
     targets = _loaded_entries(hass, call.data.get("entry_id"))
@@ -707,7 +734,8 @@ async def handle_set_boost(hass: HomeAssistant, call: ServiceCall) -> None:
         )
     for entry in targets:
         coord = entry.runtime_data
-        write = boost.set_channel(
+        setter = boost.set_block if block else boost.set_channel
+        write = setter(
             coord, channel, active, refresh=False,
             duration=duration or timedelta(hours=boost.BOOST_HOURS), extend=extend)
         await boost.press(
diff --git a/custom_components/heatpump_optimizer/services.yaml b/custom_components/heatpump_optimizer/services.yaml
index b56bcbcb92..b7fb86a16a 100644
--- a/custom_components/heatpump_optimizer/services.yaml
+++ b/custom_components/heatpump_optimizer/services.yaml
@@ -33,6 +33,7 @@ set_boost:
           options:
           - dhw
           - space
+          - all
     entry_id:
       selector:
         text: null
@@ -41,6 +42,11 @@ set_boost:
       example: true
       selector:
         boolean: null
+    block:
+      default: false
+      example: false
+      selector:
+        boolean: null
     duration:
       selector:
         number:
diff --git a/custom_components/heatpump_optimizer/store.py b/custom_components/heatpump_optimizer/store.py
index 77404e8479..7a19d00c1e 100644
--- a/custom_components/heatpump_optimizer/store.py
+++ b/custom_components/heatpump_optimizer/store.py
@@ -365,6 +365,13 @@ _ACCURACY: dict[str, Domain | str] = {
     # unset or 0 (_stored_floor) and costs only itself, never the record.
     "draw/floor_kw": Domain("real", _POS),
     "draw/floor_since": _COUNT,
+    # R11-OUTSIDE-START-APPROACH: the draw by age bin after a space-run entry
+    # and after a run's end, the configuration it is keyed to, and the run's
+    # clock; a bad cell or key costs only itself (ApproachProfile.from_dict).
+    "draw/approach/entry/#/#": _Z, "draw/approach/ramp/#/#": _Z,
+    "draw/approach/config/#": Domain("real", whole="the configuration keys the profile: unreadable, its evidence and clock are dropped with it"),
+    "draw/approach/entered_s": _R, "draw/approach/ended_s": _R, "draw/approach/seen_s": _R,
+    "draw/approach/running": _FLAG,
 }
 
 #: The COP health watch's memory, keyed ``_measured``: a heat measurement
@@ -548,8 +555,11 @@ DOMAINS: dict[str, dict[str, Domain | str]] = {
     "boost": {
         "dhw/until": _AT, "space/until": _AT, "space/since": _AT,
         "block_dhw/until": _AT, "block_space/until": _AT,
+        # boost.supply_link's mark: the block wrote OFF over cooling.
+        "block_cool_off": _FLAG,
         # The boost's length, written only when not the switch's two hours.
-        **{f"{ch}/hours": Domain("real", 0.25, c.BOOST_MAX_HOURS) for ch in ("dhw", "space")},
+        **{f"{ch}/hours": Domain("real", 0.25, c.BOOST_MAX_HOURS)
+           for ch in ("dhw", "space", "block_dhw", "block_space")},
         # #1935: the settling tail runs past the overlay's own window.
         "space_settle/until": Domain("instant", ahead_h=c.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS),
         "space_settle/boosted_h": Domain("real", 0.0, _SPAN_MAX_H, null=True),
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index d036fc20cf..7464e02f89 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -449,7 +449,13 @@
       "message": "Invalid return_time \"{return_time}\": not a date and time"
     },
     "boost_invalid_duration": {
-      "message": "Invalid {field} \"{value}\": a boost lasts {min} to {max} minutes"
+      "message": "Invalid {field} \"{value}\": a boost or block lasts {min} to {max} minutes"
+    },
+    "boost_all_needs_block": {
+      "message": "A channel of all needs block: true: it blocks every channel and boosts none"
+    },
+    "block_length_needs_all": {
+      "message": "A block of {channel} alone is the switch's two-hour block: it takes no duration or extend; use channel all for a block of another length"
     },
     "boost_no_hot_water": {
       "message": "No hot water is configured for {entry_ids}: there is no tank to boost"
@@ -1264,7 +1270,7 @@
               "heat_pump_thermal_power_entity": "Heat pump thermal power meter (optional)",
               "heat_pump_power_source": "Heat pump power meter: meter or estimate",
               "heat_pump_thermal_power_source": "Heat pump thermal power meter: meter or estimate",
-              "heat_meter_sees_dhw": "Heat reading covers hot water",
+              "heat_meter_sees_dhw": "Heat reading (meter or flow sensor) covers hot water",
               "house_power_entity": "Whole-house power meter (optional)"
             },
             "data_description": {
@@ -1274,7 +1280,7 @@
               "heat_pump_thermal_power_entity": "The heat the pump delivers, from a heat meter, in watts or kilowatts. With the power meter it makes efficiency an observation rather than an inference, and the house heat-loss learner and the capacity curve read the heat that was actually delivered. When set it is used instead of the water flow sensor.",
               "heat_pump_power_source": "Whether the power meter is a real meter or a figure the pump or its integration estimates, such as an \"Estimated Power Draw\" sensor. Every learner trains on either; only metered heat over metered power is shown and graded as a measured COP. Auto reads an entity whose id contains \"estimat\" as an estimate.",
               "heat_pump_thermal_power_source": "Whether the thermal power meter is a real heat meter or a figure the pump or its integration estimates, such as an \"Estimated Heating Output\" sensor. An estimate trains the learners but never makes a measured COP. Auto reads an entity whose id contains \"estimat\" as an estimate.",
-              "heat_meter_sees_dhw": "Turn on only if the heat energy meter or the thermal power meter also measures the heat sent to the hot-water tank, for example a meter ahead of the diverter valve. Off, hot-water runs record no measured COP.",
+              "heat_meter_sees_dhw": "Turn on only if the heat reading also measures the heat sent to the hot-water tank: the heat energy meter, else the thermal power meter, else the water flow sensor, placed ahead of the diverter valve. Off, hot-water runs record no measured COP.",
               "house_power_entity": "Total consumption at the meter. A capacity tariff is billed on the whole house, not on the heat pump alone, so without this the peak the optimizer avoids is only part of the real one."
             }
           },
@@ -1291,7 +1297,7 @@
             "data_description": {
               "compressor_freq_entity": "A number entity exposing the compressor frequency, typically from a Modbus or ESPHome integration. With it configured the optimizer learns a kW-per-Hz map and recommends a frequency — observation only, until you explicitly switch the mode below to control.",
               "compressor_freq_sensor": "A sensor carrying the compressor's ACTUAL frequency, if your integration exposes one separately. Many number entities are setpoint registers that simply echo the last written value — read from an echo, the watchdog can never see divergence and the learned map follows the setpoint instead of the machine. Leave empty only if the number entity's state genuinely tracks the real frequency. Without a number entity this sensor alone is enough to observe; control needs the number.",
-              "flow_meter_entity": "A sensor carrying the heating circuit's water flow, in L/min, L/s, m³/h or kg/s. With the supply and return temperatures it lets the integration read the heat the pump delivers on an install with no power or frequency signal. Ignored when either exists; an energy sensor does not switch it off.",
+              "flow_meter_entity": "A sensor carrying the water flow in the heat pump's own loop, in L/min, L/s, m³/h or kg/s: the same water as the heat pump's supply and return temperature sensors, which it needs, upstream of any mixing valve or wood tank. With a diverter valve, place it after the valve on the space-heating side (recommended: it never sees hot water), or before it and turn on \"covers hot water\". It gives the measured heat the pump delivers, beside any power or frequency signal; a heat energy meter or a thermal power meter outranks it.",
               "freq_control_mode": "Observe learns and recommends but never writes. Switch to control only after you have validated the entity against your real hardware: writes go via number.set_value, at most one per five minutes, clamped to the entity's own range, and a reported frequency diverging from the commanded one for three ticks stands the controller back down to observe. Control needs the number entity.",
               "compressor_freq_min_hz": "The compressor's frequency range, used when only the sensor is configured, or when the number entity does not publish its own minimum and maximum. The learned map is divided across this range.",
               "compressor_freq_max_hz": "The top of that range. A number entity's own maximum always wins over this."
@@ -1660,6 +1666,7 @@
       "invalid_dhw_windows": "Those time frames could not be read. Use 24-hour times separated by commas, for example \"06:00-08:30, 17:00-22:00\".",
       "dhw_window_too_short": "A hot water time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
       "freq_control_needs_number": "Control writes the frequency through a number entity. Choose one, or keep the mode on observe: a frequency sensor alone can only be observed.",
+      "flow_meter_needs_probes": "A water flow sensor needs both of the heat pump's supply and return temperature sensors, on the same water. Set them on the heat pump page, or clear the flow sensor.",
       "silent_mode_window_too_short": "A silent mode time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
       "silent_mode_fraction_uncapped": "A kept silent mode schedule needs the power kept in silent mode below 1.0: at 1.0 the schedule caps nothing. Lower it, or clear the schedule.",
       "disinfection_control_needs_entity": "Control turns the pump's disinfection switch on and off, so it needs one. Pick the switch above, or set the mode back to observe.",
@@ -2420,7 +2427,7 @@
       "fields": {
         "channel": {
           "name": "Channel",
-          "description": "Which boost: dhw (hot water) or space (space heating)."
+          "description": "Which boost: dhw (hot water) or space (space heating). With block: true also all, which blocks every channel the entry has."
         },
         "entry_id": {
           "name": "Config entry",
@@ -2434,6 +2441,10 @@
           "name": "Duration",
           "description": "Minutes the boost runs from now, 15 to 480. A press on a running boost restarts it. Not with an extension."
         },
+        "block": {
+          "name": "Block",
+          "description": "Block instead of boost: the channel is held at zero. A single channel is its switch's two-hour block; channel all with a duration (15 to 480 minutes) or extend blocks space heating, cooling and hot water together. Active false clears the block."
+        },
         "extend": {
           "name": "Extend by",
           "description": "Minutes to add to the running boost, 15 to 480, its start kept; on a stopped channel, a boost of this length. Not with a duration."
diff --git a/custom_components/heatpump_optimizer/supply_hold.py b/custom_components/heatpump_optimizer/supply_hold.py
index f1bd1af272..e19ebcd1de 100644
--- a/custom_components/heatpump_optimizer/supply_hold.py
+++ b/custom_components/heatpump_optimizer/supply_hold.py
@@ -73,7 +73,7 @@ from typing import Any
 
 from homeassistant.util import dt as dt_util
 
-from . import fault_hold, issues, off_restore, pump_mode
+from . import boost, fault_hold, issues, off_restore, pump_mode
 from .boost import CHANNEL_DHW, CHANNEL_SPACE
 from .const import MODE_AUTO, MODE_ECONOMY, MODE_OFF
 from .entry_config import EntryConfig
@@ -155,6 +155,23 @@ def _held_for(inp: ArbiterInputs, value: bool, now: datetime) -> timedelta | Non
     return switch_age(switch, now)
 
 
+def switch_reads_on(inp: ArbiterInputs) -> bool | None:
+    """The supply switch's reading: on, off, or ``None`` unreadable or unconfigured."""
+    state = getattr(supply_switch(inp), "state", None)
+    return None if state is None or state in _UNREADABLE else state == "on"
+
+
+def block_link(coord: Any, inp: ArbiterInputs, signals: Any, value: bool | None) -> bool | None:
+    """``boost.supply_link`` over this gate's readings: the cooling mode and the switch."""
+    held = boost.held_for(coord)
+    marked = held.cool_off
+    out = boost.supply_link(held, value, cooling=cooling_mode(inp, signals) is not None,
+                            switch_on=switch_reads_on(inp), now=dt_util.now())
+    if held.cool_off != marked:
+        boost.persist_soon(coord)
+    return out
+
+
 def switch_age(switch: Any, now: datetime) -> timedelta | None:
     """How long the switch has held its value, by its ``last_changed``, or ``None``.
 
@@ -185,13 +202,16 @@ def _ends_soon(inp: ArbiterInputs, boosts: Any, now: datetime) -> bool:
 
 
 async def gated(on: bool, entry: Any, held: ArbiterState, inputs: Any, boosts: Any, signals: Any,
-                cutoff: Callable[[bool], bool], frost: Callable[[bool | None], bool | None]) -> tuple[bool | None, str]:
+                cutoff: Callable[[bool], bool], frost: Callable[[bool | None], bool | None],
+                link: Callable[[bool | None], bool | None]) -> tuple[bool | None, str]:
     """``on`` through every supply gate, and the reason the write carries on the duty ledger.
 
     The gates run in order: the early cut-off (``cutoff``), this module's
-    :func:`supply_write` and :func:`hold_supply`, the frost hold (``frost``),
-    then the fault hold (``fault_hold.gate``); ``coordinator._write_supply``
-    passes ``cutoff`` and ``frost``. The reason is the first gate whose
+    :func:`supply_write`, the block's link (``link``, :func:`block_link`),
+    :func:`hold_supply`, the frost hold (``frost``), then the fault hold
+    (``fault_hold.gate``); ``coordinator._write_supply`` passes ``cutoff``,
+    ``frost`` and ``link``. A write the block's link changes is noted
+    ``supply_hold``. The reason is the first gate whose
     output differs from its input, else the source of ``on``
     (:func:`supply_source`). The fault hold only turns an OFF into "leave",
     so it never names a write that lands, and ``duty_ledger.WRITE_REASONS``
@@ -199,7 +219,7 @@ async def gated(on: bool, entry: Any, held: ArbiterState, inputs: Any, boosts: A
     """
     gates: tuple[tuple[str, Callable[[Any], Any]], ...] = (
         ("early_cutoff", cutoff), ("supply_hold", lambda v: supply_write(entry, held, inputs(), v, signals)),
-        ("supply_hold", lambda v: hold_supply(held, inputs, boosts, v)), ("frost_hold", frost),
+        ("supply_hold", link), ("supply_hold", lambda v: hold_supply(held, inputs, boosts, v)), ("frost_hold", frost),
         ("fault_hold", lambda v: fault_hold.gate(entry, held, inputs(), v)))
     value: bool | None = on
     reason = source = supply_source(inputs(), boosts)
diff --git a/custom_components/heatpump_optimizer/switch.py b/custom_components/heatpump_optimizer/switch.py
index 22048dd47b..c99653785f 100644
--- a/custom_components/heatpump_optimizer/switch.py
+++ b/custom_components/heatpump_optimizer/switch.py
@@ -14,8 +14,10 @@ front of the user (v6.6.12).
 * "DHW Boost" and "Boost Space Heating" — maximum boosts of the hot water
   and the space heating, released when their window ends: two hours from the
   switch, the length chosen on the card through ``set_boost``.
-* "Block DHW" and "Block Space Heating" — the opposite, for two hours. A
-  safety floor releases a block and the switch says why.
+* "Block DHW" and "Block Space Heating" — the opposite, for two hours from
+  the switch, the length chosen on the card's block panel through
+  ``set_boost`` (``block: true``). A safety floor holds a block off while it
+  acts and the switch says why; the block then resumes.
 * "External heat block override" — while on, a detected fire (inferred or
   from the stove entity) no longer holds the plan back; detection and the
   learning freeze are unchanged. Persisted, no timeout, inert with detection
@@ -31,7 +33,7 @@ from homeassistant.core import HomeAssistant
 from homeassistant.helpers.entity_platform import AddEntitiesCallback
 from homeassistant.util import dt as dt_util
 
-from . import boost
+from . import boost, pump_arbiter
 from .const import MODE_AUTO, MODE_OFF
 from .coordinator import HeatPumpOptimizerConfigEntry, HeatPumpOptimizerCoordinator
 from .entity import DHWEntityMixin
@@ -153,7 +155,7 @@ class AwaySwitch(_KeyedSwitch):
 
 
 class TimedDutySwitch(_KeyedSwitch):
-    """A boost or a two-hour block of one duty. The four switches share this.
+    """A boost or a block of one duty. The four switches share this.
 
     Subclasses set the channel, the polarity and the registry key. Hot-water
     switches also mix in ``DHWEntityMixin``. State stays in ``boost``'s weak
@@ -173,12 +175,20 @@ class TimedDutySwitch(_KeyedSwitch):
 
     @property
     def extra_state_attributes(self) -> dict[str, Any] | None:
+        held = boost.held_for(self.coordinator)
         if not self._block:
-            return _boost_window(boost.held_for(self.coordinator), self._channel)
-        why = boost.block_release_reason(self.coordinator, self._channel)
-        if why is None:
-            return None
-        return {"block_release": why}
+            return _boost_window(held, self._channel)
+        window = _boost_window(held, self._channel, block=True)
+        if window is None:
+            # Off: why a press would be held off now, as before the panel.
+            why = boost.block_release_reason(self.coordinator, self._channel)
+            return None if why is None else {"block_release": why}
+        held_off = held.held_off.get(self._channel)
+        if held_off is not None:
+            window["block_release"] = held_off[0]
+        if self._channel == boost.CHANNEL_SPACE and _cooling_unswitched(self.coordinator.arbiter_inputs()):
+            window["cooling_not_blocked"] = True
+        return window
 
     async def _press(self, active: bool) -> None:
         setter = boost.set_block if self._block else boost.set_channel
@@ -194,18 +204,26 @@ class TimedDutySwitch(_KeyedSwitch):
         await self._press(False)
 
 
-def _boost_window(held: boost.BoostState, channel: str) -> dict[str, Any] | None:
-    """The running boost's window for the card's countdown; ``None`` while off."""
-    start = held.started(channel)
-    if start is None or not held.active(channel, dt_util.now()):
+def _boost_window(held: boost.BoostState, channel: str, *, block: bool = False) -> dict[str, Any] | None:
+    """The running boost's (or block's) window for the card's countdown; ``None`` while off."""
+    start = held.started(channel, block=block)
+    now = dt_util.now()
+    if start is None or not (held.block_active(channel, now) if block else held.active(channel, now)):
         return None
+    end = (held.blocked if block else held.until)[channel]
     return {
         "started_at": dt_util.as_utc(start).isoformat(),
-        "finishes_at": dt_util.as_utc(held.until[channel]).isoformat(),
-        "duration": str(held.length_of(channel)),
+        "finishes_at": dt_util.as_utc(end).isoformat(),
+        "duration": str(held.length_of(channel, block=block)),
     }
 
 
+def _cooling_unswitched(inp: Any) -> bool:
+    """The pump reads cooling and no supply switch is readable: no write of
+    this integration's stops cooling, so a block cannot (``boost.supply_link``)."""
+    return inp is not None and pump_arbiter.cooling_mode(inp) is not None and pump_arbiter.supply_switch(inp) is None
+
+
 class BoostDhwSwitch(DHWEntityMixin, TimedDutySwitch):
     """Maximum hot-water heat; gated like every hot-water entity (#1527).
 
diff --git a/custom_components/heatpump_optimizer/thermal_model.py b/custom_components/heatpump_optimizer/thermal_model.py
index 66479e58b1..9b499f9ded 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -1325,7 +1325,8 @@ class InstallCapability:
     ``writes`` is a subset of ``switch``, ``setpoint`` and ``frequency``.
     ``measured_power`` is a power entity. ``frequency`` is a frequency
     entity or sensor, read or write. ``measured_heat`` is a thermal power
-    entity or a heat counter (fold e). ``heat_counter`` is the heat counter
+    entity, a heat counter (fold e) or ``flow_heat``: the flow meter with both
+    water probes and neither of those (``flow_meter``). ``heat_counter`` is the heat counter
     alone and ``electric_counter`` the electric counter its span divides by.
     ``heat_estimated`` and ``power_estimated``: the heat and the electrical
     figure a COP divides are a vendor's model, not a meter; ``heat_sees_dhw``:
@@ -1337,6 +1338,7 @@ class InstallCapability:
     measured_power: bool
     frequency: bool
     measured_heat: bool = False
+    flow_heat: bool = False
     heat_counter: bool = False
     electric_counter: bool = False
     heat_estimated: bool = False
@@ -1394,14 +1396,7 @@ class InstallCapability:
         """
         if self.on_off:
             return False
-        return (
-            True
-            if self.frequency or "frequency" in self.writes
-            else not (
-                "switch" in self.writes
-                and "setpoint" in self.writes
-            )
-        )
+        return self.frequency or "frequency" in self.writes or not {"switch", "setpoint"} <= self.writes
 
     def plan_writes_power(self) -> bool:
         """The plan sets the compressor's draw itself: a frequency write.
@@ -1438,10 +1433,17 @@ def plan_step_runs(result: Any, i: int) -> bool:
     return planned_draw_runs(result.power_schedule[i], dhw[i] if i < len(dhw) else 0.0)
 
 
+#: The flow meter and the heat pump's two water probes: ``flow_heat``'s keys.
+FLOW_HEAT_KEYS: tuple[str, ...] = (
+    const.CONF_FLOW_METER_ENTITY, const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)
+
+
 def probe_install(config: Any) -> InstallCapability:
     """The one install-capability probe (#1955)."""
     cfg = config or {}
     freq_entity = bool(cfg.get(const.CONF_COMPRESSOR_FREQ_ENTITY))
+    metered = bool(cfg.get(const.CONF_HEAT_ENERGY_ENTITY) or cfg.get(const.CONF_THERMAL_POWER_ENTITY))
+    flow_heat = not metered and all(cfg.get(key) for key in FLOW_HEAT_KEYS)
     return InstallCapability(
         writes=frozenset(filter(None, (
             "switch" if cfg.get(const.CONF_HEAT_PUMP_SWITCH_ENTITY) else None,
@@ -1458,9 +1460,8 @@ def probe_install(config: Any) -> InstallCapability:
         frequency=bool(
             freq_entity or cfg.get(const.CONF_COMPRESSOR_FREQ_SENSOR)
         ),
-        measured_heat=bool(
-            cfg.get(const.CONF_HEAT_ENERGY_ENTITY) or cfg.get(const.CONF_THERMAL_POWER_ENTITY)
-        ),
+        measured_heat=metered or flow_heat,
+        flow_heat=flow_heat,
         heat_counter=bool(cfg.get(const.CONF_HEAT_ENERGY_ENTITY)),
         electric_counter=bool(cfg.get(const.CONF_ENERGY_ENTITY)),
         # A counter outranks the entity on its side, and is read as metered.
diff --git a/custom_components/heatpump_optimizer/topology.py b/custom_components/heatpump_optimizer/topology.py
index e8b876c32f..ad57d301c5 100644
--- a/custom_components/heatpump_optimizer/topology.py
+++ b/custom_components/heatpump_optimizer/topology.py
@@ -28,6 +28,7 @@ from typing import Any, Final
 import numpy as np
 
 from . import mixing_valve
+from .presets import EMITTERS
 from .payload import SensorAdvisor, SensorAdvisorRow
 from .tariff import metering_windows
 from .wood_fuel import wood_furnace_on
@@ -51,6 +52,7 @@ from .const import (
     CONF_HEAT_PUMP_SWITCH_ENTITY,
     CONF_HOUSE_POWER_ENTITY,
     CONF_INDOOR_TEMP_ENTITY,
+    CONF_LOWER_EMITTER,
     CONF_LOWER_FLOOR_TEMP_ENTITY,
     CONF_MIXING_VALVE_TARGET,
     CONF_MIXING_VALVE_TARGET_ENTITY,
@@ -58,6 +60,7 @@ from .const import (
     CONF_POWER_ENTITY,
     CONF_PV_PRODUCTION_ENTITY,
     CONF_SOLAR_RADIATION_ENTITY,
+    CONF_UPPER_EMITTER,
     CONF_VALVE_OUTLET_TEMP_ENTITY,
     CONF_WOOD_TANK_BOTTOM_ENTITY,
     CONF_WOOD_TANK_TOP_ENTITY,
@@ -184,6 +187,7 @@ _SV: dict[str, str] = {
     "Indoor temperature": "Inomhustemperatur",
     "Lower floor temperature": "Temperatur nedre plan",
     "Floor loop return": "Golvslingans retur",
+    "Radiator loop return": "Radiatorkretsens retur",
     "Heat pump switch": "Värmepumpens brytare",
     "Power meter": "Effektmätare",
     "Energy meter": "Energimätare",
@@ -273,6 +277,8 @@ _DE: dict[str, str] = {
         "Temperatur Untergeschoss",
     "Floor loop return":
         "Fußbodenkreis-Rücklauf",
+    "Radiator loop return":
+        "Heizkörperkreis-Rücklauf",
     "Heat pump switch":
         "Wärmepumpenschalter",
     "Power meter":
@@ -583,6 +589,29 @@ def layout_edges(
     return edges
 
 
+def _zone_emitters(
+    config: Mapping[str, Any], *, two_zone: bool
+) -> dict[str, str | None]:
+    """Each drawn zone's emitter answer, by place (R11 D12 P2-G4).
+
+    The model puts the emitter loop on the lower answer whether or not there
+    are two zones (``presets.derive``), so the single-zone house, drawn at
+    ``upper_zone``, is the lower answer. An answer not given, or not one of
+    ``EMITTERS``, is None, and the card draws the box's positional type.
+    """
+
+    def answer(key: str) -> str | None:
+        value = config.get(key)
+        return value if value in EMITTERS else None
+
+    if two_zone:
+        return {
+            "upper_zone": answer(CONF_UPPER_EMITTER),
+            "lower_zone": answer(CONF_LOWER_EMITTER),
+        }
+    return {"upper_zone": answer(CONF_LOWER_EMITTER), "lower_zone": None}
+
+
 def describe_setup(
     config: dict[str, Any], language: str = "en"
 ) -> dict[str, Any]:
@@ -597,6 +626,11 @@ def describe_setup(
     """
     p = ThermalParameters.from_config(config)
     valve = mixing_valve.is_throttling(p.mixing_valve_mode)
+    zone_emitters = _zone_emitters(config, two_zone=p.two_zone_enabled)
+    # The floor-loop return probe is drawn in the lower-zone box and sits on
+    # that zone's emitter loop, so a radiator answer names it as such.
+    labels = {CONF_FLOOR_RETURN_TEMP_ENTITY: "Radiator loop return"} if (
+        zone_emitters["lower_zone"] == "radiators") else {}
     # Whether the wood tank is simulated as its own store, or folded into the
     # heat-pump tank. Both read from the model, never re-derived here, so a
     # picture cannot claim physics the model does not run (issue #40) — the
@@ -617,7 +651,7 @@ def describe_setup(
     slots = [
         {
             "key": key,
-            "label": _tr(label, language),
+            "label": _tr(labels.get(key, label), language),
             "place": _place_home(place, two_tank=two_tank),
             "entity": config.get(key) or None,
             # Carried so the card's picker offers only what the service will
@@ -676,7 +710,7 @@ def describe_setup(
         for layout in LAYOUTS.values()
     ]
     positions = config.get(CONF_TOPOLOGY_POSITIONS) or {}
-    return {
+    setup: dict[str, Any] = {
         "language": language,
         "two_zone": p.two_zone_enabled,
         "dhw": p.dhw_enabled,
@@ -717,6 +751,12 @@ def describe_setup(
         "slots": slots,
         "sensor_gaps": rank_sensor_gaps(config, language=language),
     }
+    # Published only where the install answered at least one emitter
+    # question, so an install that never did describes itself exactly as
+    # before; the card reads an absent field as the positional picture.
+    if any(zone_emitters.values()):
+        setup["zone_emitters"] = zone_emitters
+    return setup
 
 
 def _slot_lines(setup: dict[str, Any], place: str) -> list[str]:
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index be237ae667..8350eda978 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -449,7 +449,13 @@
       "message": "Ungültiger Wert für return_time \"{return_time}\": kein Datum mit Uhrzeit"
     },
     "boost_invalid_duration": {
-      "message": "Ungültiger Wert für {field} \"{value}\": ein Boost dauert {min} bis {max} Minuten"
+      "message": "Ungültiger Wert für {field} \"{value}\": ein Boost oder eine Sperre dauert {min} bis {max} Minuten"
+    },
+    "boost_all_needs_block": {
+      "message": "Der Kanal all braucht block: true: er sperrt alle Kanäle und boostet keinen"
+    },
+    "block_length_needs_all": {
+      "message": "Eine Sperre allein für {channel} ist die Zwei-Stunden-Sperre des Schalters: sie nimmt keine Dauer oder Verlängerung an; für eine andere Länge den Kanal all verwenden"
     },
     "boost_no_hot_water": {
       "message": "Für {entry_ids} ist kein Warmwasser konfiguriert: es gibt keinen Speicher zum Boosten"
@@ -1264,7 +1270,7 @@
               "heat_pump_thermal_power_entity": "Thermischer Leistungsmesser der Wärmepumpe (optional)",
               "heat_pump_power_source": "Leistungsmesser der Wärmepumpe: Messung oder Schätzung",
               "heat_pump_thermal_power_source": "Thermischer Leistungsmesser der Wärmepumpe: Messung oder Schätzung",
-              "heat_meter_sees_dhw": "Der Wärmewert schließt Warmwasser ein",
+              "heat_meter_sees_dhw": "Der Wärmewert (Zähler oder Durchflusssensor) schließt Warmwasser ein",
               "house_power_entity": "Leistungsmesser des ganzen Hauses (optional)"
             },
             "data_description": {
@@ -1274,7 +1280,7 @@
               "heat_pump_thermal_power_entity": "Die von der Wärmepumpe abgegebene Wärme, von einem Wärmemengenzähler, in Watt oder Kilowatt. Zusammen mit dem Leistungsmesser macht sie die Effizienz zu einer Beobachtung statt einer Schlussfolgerung, und der Lernalgorithmus für den Wärmeverlust des Hauses sowie die Leistungskurve lesen die tatsächlich abgegebene Wärme. Wenn gesetzt, wird sie anstelle des Durchflusssensors verwendet.",
               "heat_pump_power_source": "Ob der Leistungsmesser ein echter Zähler ist oder ein Wert, den die Pumpe oder ihre Integration schätzt, etwa ein Sensor „Estimated Power Draw“. Alles Lernen trainiert mit beiden; nur gemessene Wärme über gemessener Leistung wird als gemessene COP angezeigt und bewertet. Auto liest eine Entität, deren ID „estimat“ enthält, als Schätzung.",
               "heat_pump_thermal_power_source": "Ob der thermische Leistungsmesser ein echter Wärmemengenzähler ist oder ein Wert, den die Pumpe oder ihre Integration schätzt, etwa ein Sensor „Estimated Heating Output“. Eine Schätzung trainiert das Lernen, ergibt aber nie eine gemessene COP. Auto liest eine Entität, deren ID „estimat“ enthält, als Schätzung.",
-              "heat_meter_sees_dhw": "Nur einschalten, wenn der Wärmemengenzähler oder der thermische Leistungsmesser auch die Wärme für den Warmwasserspeicher erfasst, etwa ein Zähler vor dem Umschaltventil. Ausgeschaltet erhalten Warmwasserläufe keine gemessene COP.",
+              "heat_meter_sees_dhw": "Nur einschalten, wenn der Wärmewert auch die Wärme für den Warmwasserspeicher erfasst: der Wärmemengenzähler, sonst der thermische Leistungsmesser, sonst der Wasserdurchflusssensor, vor dem Umschaltventil eingebaut. Ausgeschaltet erhalten Warmwasserläufe keine gemessene COP.",
               "house_power_entity": "Gesamtverbrauch am Zähler. Ein Leistungstarif wird auf das ganze Haus berechnet, nicht nur auf die Wärmepumpe; ohne dies ist die Spitze, die der Optimierer vermeidet, nur ein Teil der echten."
             }
           },
@@ -1291,7 +1297,7 @@
             "data_description": {
               "compressor_freq_entity": "Eine Number-Entität, die die Verdichterfrequenz bereitstellt, typischerweise aus einer Modbus- oder ESPHome-Integration. Ist sie konfiguriert, lernt der Optimierer eine kW-pro-Hz-Kennlinie und empfiehlt eine Frequenz – nur beobachtend, bis du den Modus unten ausdrücklich auf Steuerung umstellst.",
               "compressor_freq_sensor": "Ein Sensor mit der TATSÄCHLICHEN Frequenz des Verdichters, falls deine Integration eine solche separat bereitstellt. Viele Number-Entitäten sind Sollwertregister, die lediglich den zuletzt geschriebenen Wert zurückgeben – liest man aus einem solchen Echo, kann die Überwachung nie eine Abweichung erkennen, und die gelernte Kennlinie folgt dem Sollwert statt der Maschine. Lass ihn nur leer, wenn der Zustand der Number-Entität tatsächlich der echten Frequenz folgt. Ohne Number-Entität genügt dieser Sensor allein zum Beobachten; für die Steuerung wird die Number-Entität benötigt.",
-              "flow_meter_entity": "Ein Sensor mit dem Wasserdurchfluss des Heizkreises, in L/min, L/s, m³/h oder kg/s. Zusammen mit Vor- und Rücklauftemperatur kann die Integration damit die von der Wärmepumpe abgegebene Wärme bei einer Installation ohne Leistungs- oder Frequenzsignal ermitteln. Wird ignoriert, wenn eines von beiden vorhanden ist; ein Energiesensor schaltet ihn nicht ab.",
+              "flow_meter_entity": "Ein Sensor mit dem Wasserdurchfluss im Kreis der Wärmepumpe selbst, in L/min, L/s, m³/h oder kg/s: dasselbe Wasser wie die Vor- und Rücklauffühler der Wärmepumpe, die er braucht, vor jedem Mischventil und Holzspeicher. Mit Umschaltventil: nach dem Ventil auf der Heizungsseite einbauen (empfohlen: er sieht nie Warmwasser) oder davor, dann „schließt Warmwasser ein“ einschalten. Er liefert die gemessene Wärme der Pumpe, neben jedem Leistungs- oder Frequenzsignal; ein Wärmemengenzähler oder ein thermischer Leistungsmesser hat Vorrang.",
               "freq_control_mode": "Beobachten lernt und empfiehlt, schreibt aber nie. Wechsle erst auf Steuerung, nachdem du die Entität an deiner echten Hardware validiert hast: Geschrieben wird über number.set_value, höchstens einmal pro fünf Minuten, begrenzt auf den eigenen Bereich der Entität, und weicht eine gemeldete Frequenz drei Zyklen lang von der angeforderten ab, fällt der Regler zurück auf Beobachten. Die Steuerung benötigt die Number-Entität.",
               "compressor_freq_min_hz": "Der Frequenzbereich des Verdichters, verwendet, wenn nur der Sensor konfiguriert ist oder die Number-Entität kein eigenes Minimum und Maximum veröffentlicht. Die gelernte Kennlinie wird über diesen Bereich aufgeteilt.",
               "compressor_freq_max_hz": "Das obere Ende dieses Bereichs. Das eigene Maximum einer Number-Entität hat stets Vorrang."
@@ -1660,6 +1666,7 @@
       "invalid_dhw_windows": "Diese Zeitfenster konnten nicht gelesen werden. Verwende 24-Stunden-Zeiten, durch Kommas getrennt, zum Beispiel „06:00-08:30, 17:00-22:00“.",
       "dhw_window_too_short": "Ein Warmwasser-Zeitfenster ist kürzer als {min_window_minutes} Minuten. Der Plan wird in {min_window_minutes}-Minuten-Schritten erstellt, daher kann ein kürzeres Fenster zwischen zwei Schritte fallen und nie wirksam werden.",
       "freq_control_needs_number": "Steuern schreibt die Frequenz über eine Number-Entität. Wähle eine aus oder belasse den Modus auf Beobachten: Ein Frequenzsensor allein kann nur beobachtet werden.",
+      "flow_meter_needs_probes": "Ein Wasserdurchflusssensor braucht beide Vor- und Rücklauftemperaturfühler der Wärmepumpe am selben Wasser. Lege sie auf der Wärmepumpen-Seite fest oder entferne den Durchflusssensor.",
       "silent_mode_window_too_short": "Ein Flüstermodus-Zeitfenster ist kürzer als {min_window_minutes} Minuten. Der Plan wird in {min_window_minutes}-Minuten-Schritten erstellt, daher kann ein kürzeres Fenster zwischen zwei Schritte fallen und nie wirksam werden.",
       "silent_mode_fraction_uncapped": "Ein übernommener Flüstermodus-Zeitplan braucht eine im Flüstermodus beibehaltene Leistung unter 1.0: bei 1.0 begrenzt der Zeitplan nichts. Senken Sie sie oder leeren Sie den Zeitplan.",
       "disinfection_control_needs_entity": "Steuern schaltet den Desinfektionsschalter der Pumpe ein und aus und braucht daher einen. Wähle oben den Schalter oder setze den Modus zurück auf Beobachten.",
@@ -2420,7 +2427,7 @@
       "fields": {
         "channel": {
           "name": "Kanal",
-          "description": "Welcher Boost: dhw (Warmwasser) oder space (Raumheizung)."
+          "description": "Welcher Boost: dhw (Warmwasser) oder space (Raumheizung). Mit block: true auch all, das alle Kanäle des Eintrags sperrt."
         },
         "entry_id": {
           "name": "Konfigurationseintrag",
@@ -2434,6 +2441,10 @@
           "name": "Dauer",
           "description": "Minuten, die der Boost ab jetzt läuft, 15 bis 480. Ein Druck auf einen laufenden Boost startet ihn neu. Nicht zusammen mit einer Verlängerung."
         },
+        "block": {
+          "name": "Sperren",
+          "description": "Sperren statt boosten: der Kanal wird auf null gehalten. Ein einzelner Kanal ist die Zwei-Stunden-Sperre des Schalters; der Kanal all mit Dauer (15 bis 480 Minuten) oder Verlängerung sperrt Raumheizung, Kühlung und Warmwasser gemeinsam. Aktiv aus hebt die Sperre auf."
+        },
         "extend": {
           "name": "Verlängern um",
           "description": "Minuten, die dem laufenden Boost hinzugefügt werden, 15 bis 480, sein Start bleibt; auf einem gestoppten Kanal ein Boost dieser Länge. Nicht zusammen mit einer Dauer."
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index d036fc20cf..7464e02f89 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -449,7 +449,13 @@
       "message": "Invalid return_time \"{return_time}\": not a date and time"
     },
     "boost_invalid_duration": {
-      "message": "Invalid {field} \"{value}\": a boost lasts {min} to {max} minutes"
+      "message": "Invalid {field} \"{value}\": a boost or block lasts {min} to {max} minutes"
+    },
+    "boost_all_needs_block": {
+      "message": "A channel of all needs block: true: it blocks every channel and boosts none"
+    },
+    "block_length_needs_all": {
+      "message": "A block of {channel} alone is the switch's two-hour block: it takes no duration or extend; use channel all for a block of another length"
     },
     "boost_no_hot_water": {
       "message": "No hot water is configured for {entry_ids}: there is no tank to boost"
@@ -1264,7 +1270,7 @@
               "heat_pump_thermal_power_entity": "Heat pump thermal power meter (optional)",
               "heat_pump_power_source": "Heat pump power meter: meter or estimate",
               "heat_pump_thermal_power_source": "Heat pump thermal power meter: meter or estimate",
-              "heat_meter_sees_dhw": "Heat reading covers hot water",
+              "heat_meter_sees_dhw": "Heat reading (meter or flow sensor) covers hot water",
               "house_power_entity": "Whole-house power meter (optional)"
             },
             "data_description": {
@@ -1274,7 +1280,7 @@
               "heat_pump_thermal_power_entity": "The heat the pump delivers, from a heat meter, in watts or kilowatts. With the power meter it makes efficiency an observation rather than an inference, and the house heat-loss learner and the capacity curve read the heat that was actually delivered. When set it is used instead of the water flow sensor.",
               "heat_pump_power_source": "Whether the power meter is a real meter or a figure the pump or its integration estimates, such as an \"Estimated Power Draw\" sensor. Every learner trains on either; only metered heat over metered power is shown and graded as a measured COP. Auto reads an entity whose id contains \"estimat\" as an estimate.",
               "heat_pump_thermal_power_source": "Whether the thermal power meter is a real heat meter or a figure the pump or its integration estimates, such as an \"Estimated Heating Output\" sensor. An estimate trains the learners but never makes a measured COP. Auto reads an entity whose id contains \"estimat\" as an estimate.",
-              "heat_meter_sees_dhw": "Turn on only if the heat energy meter or the thermal power meter also measures the heat sent to the hot-water tank, for example a meter ahead of the diverter valve. Off, hot-water runs record no measured COP.",
+              "heat_meter_sees_dhw": "Turn on only if the heat reading also measures the heat sent to the hot-water tank: the heat energy meter, else the thermal power meter, else the water flow sensor, placed ahead of the diverter valve. Off, hot-water runs record no measured COP.",
               "house_power_entity": "Total consumption at the meter. A capacity tariff is billed on the whole house, not on the heat pump alone, so without this the peak the optimizer avoids is only part of the real one."
             }
           },
@@ -1291,7 +1297,7 @@
             "data_description": {
               "compressor_freq_entity": "A number entity exposing the compressor frequency, typically from a Modbus or ESPHome integration. With it configured the optimizer learns a kW-per-Hz map and recommends a frequency — observation only, until you explicitly switch the mode below to control.",
               "compressor_freq_sensor": "A sensor carrying the compressor's ACTUAL frequency, if your integration exposes one separately. Many number entities are setpoint registers that simply echo the last written value — read from an echo, the watchdog can never see divergence and the learned map follows the setpoint instead of the machine. Leave empty only if the number entity's state genuinely tracks the real frequency. Without a number entity this sensor alone is enough to observe; control needs the number.",
-              "flow_meter_entity": "A sensor carrying the heating circuit's water flow, in L/min, L/s, m³/h or kg/s. With the supply and return temperatures it lets the integration read the heat the pump delivers on an install with no power or frequency signal. Ignored when either exists; an energy sensor does not switch it off.",
+              "flow_meter_entity": "A sensor carrying the water flow in the heat pump's own loop, in L/min, L/s, m³/h or kg/s: the same water as the heat pump's supply and return temperature sensors, which it needs, upstream of any mixing valve or wood tank. With a diverter valve, place it after the valve on the space-heating side (recommended: it never sees hot water), or before it and turn on \"covers hot water\". It gives the measured heat the pump delivers, beside any power or frequency signal; a heat energy meter or a thermal power meter outranks it.",
               "freq_control_mode": "Observe learns and recommends but never writes. Switch to control only after you have validated the entity against your real hardware: writes go via number.set_value, at most one per five minutes, clamped to the entity's own range, and a reported frequency diverging from the commanded one for three ticks stands the controller back down to observe. Control needs the number entity.",
               "compressor_freq_min_hz": "The compressor's frequency range, used when only the sensor is configured, or when the number entity does not publish its own minimum and maximum. The learned map is divided across this range.",
               "compressor_freq_max_hz": "The top of that range. A number entity's own maximum always wins over this."
@@ -1660,6 +1666,7 @@
       "invalid_dhw_windows": "Those time frames could not be read. Use 24-hour times separated by commas, for example \"06:00-08:30, 17:00-22:00\".",
       "dhw_window_too_short": "A hot water time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
       "freq_control_needs_number": "Control writes the frequency through a number entity. Choose one, or keep the mode on observe: a frequency sensor alone can only be observed.",
+      "flow_meter_needs_probes": "A water flow sensor needs both of the heat pump's supply and return temperature sensors, on the same water. Set them on the heat pump page, or clear the flow sensor.",
       "silent_mode_window_too_short": "A silent mode time frame is shorter than {min_window_minutes} minutes. The plan is made in {min_window_minutes}-minute steps, so a shorter frame can fall between two steps and never take effect.",
       "silent_mode_fraction_uncapped": "A kept silent mode schedule needs the power kept in silent mode below 1.0: at 1.0 the schedule caps nothing. Lower it, or clear the schedule.",
       "disinfection_control_needs_entity": "Control turns the pump's disinfection switch on and off, so it needs one. Pick the switch above, or set the mode back to observe.",
@@ -2420,7 +2427,7 @@
       "fields": {
         "channel": {
           "name": "Channel",
-          "description": "Which boost: dhw (hot water) or space (space heating)."
+          "description": "Which boost: dhw (hot water) or space (space heating). With block: true also all, which blocks every channel the entry has."
         },
         "entry_id": {
           "name": "Config entry",
@@ -2434,6 +2441,10 @@
           "name": "Duration",
           "description": "Minutes the boost runs from now, 15 to 480. A press on a running boost restarts it. Not with an extension."
         },
+        "block": {
+          "name": "Block",
+          "description": "Block instead of boost: the channel is held at zero. A single channel is its switch's two-hour block; channel all with a duration (15 to 480 minutes) or extend blocks space heating, cooling and hot water together. Active false clears the block."
+        },
         "extend": {
           "name": "Extend by",
           "description": "Minutes to add to the running boost, 15 to 480, its start kept; on a stopped channel, a boost of this length. Not with a duration."
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index 0bab5a2dda..61f9dfc170 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -449,7 +449,13 @@
       "message": "Ogiltig return_time \"{return_time}\": inte ett datum med tid"
     },
     "boost_invalid_duration": {
-      "message": "Ogiltig {field} \"{value}\": en boost varar {min} till {max} minuter"
+      "message": "Ogiltig {field} \"{value}\": en boost eller blockering varar {min} till {max} minuter"
+    },
+    "boost_all_needs_block": {
+      "message": "Kanalen all kräver block: true: den blockerar alla kanaler och boostar ingen"
+    },
+    "block_length_needs_all": {
+      "message": "En blockering av enbart {channel} är brytarens tvåtimmarsblockering: den tar ingen varaktighet eller förlängning; använd kanalen all för en blockering av annan längd"
     },
     "boost_no_hot_water": {
       "message": "Inget varmvatten är konfigurerat för {entry_ids}: det finns ingen tank att boosta"
@@ -1264,7 +1270,7 @@
               "heat_pump_thermal_power_entity": "Värmeeffektmätare för värmepumpen (valfritt)",
               "heat_pump_power_source": "Värmepumpens effektmätare: mätare eller uppskattning",
               "heat_pump_thermal_power_source": "Värmepumpens värmeeffektmätare: mätare eller uppskattning",
-              "heat_meter_sees_dhw": "Värmeavläsningen omfattar varmvatten",
+              "heat_meter_sees_dhw": "Värmeavläsningen (mätare eller flödesgivare) omfattar varmvatten",
               "house_power_entity": "Effektmätare för hela huset (valfritt)"
             },
             "data_description": {
@@ -1274,7 +1280,7 @@
               "heat_pump_thermal_power_entity": "Värmen pumpen levererar, från en värmemätare, i watt eller kilowatt. Tillsammans med effektmätaren blir verkningsgraden en mätning i stället för en slutsats, och husets värmeförlustinlärning och kapacitetskurvan läser den värme som faktiskt levererades. När den är vald används den i stället för givaren för vattenflöde.",
               "heat_pump_power_source": "Om effektmätaren är en verklig mätare eller ett värde som pumpen eller dess integration uppskattar, till exempel en sensor för \"Estimated Power Draw\". All inlärning tränar på båda; bara uppmätt värme genom uppmätt effekt visas och betygsätts som uppmätt COP. Auto läser en entitet vars id innehåller \"estimat\" som en uppskattning.",
               "heat_pump_thermal_power_source": "Om värmeeffektmätaren är en verklig värmemätare eller ett värde som pumpen eller dess integration uppskattar, till exempel en sensor för \"Estimated Heating Output\". En uppskattning tränar inlärningen men ger aldrig en uppmätt COP. Auto läser en entitet vars id innehåller \"estimat\" som en uppskattning.",
-              "heat_meter_sees_dhw": "Slå på bara om värmemängdsmätaren eller värmeeffektmätaren även mäter värmen till varmvattenberedaren, till exempel en mätare före växelventilen. Avstängd ger varmvattenkörningar ingen uppmätt COP.",
+              "heat_meter_sees_dhw": "Slå på bara om värmeavläsningen även mäter värmen till varmvattenberedaren: värmemängdsmätaren, annars värmeeffektmätaren, annars flödesgivaren, placerad före växelventilen. Avstängd ger varmvattenkörningar ingen uppmätt COP.",
               "house_power_entity": "Total förbrukning vid mätaren. Effekttariff debiteras på hela huset, inte bara på värmepumpen, så utan denna är den topp optimeraren undviker bara en del av den verkliga."
             }
           },
@@ -1291,7 +1297,7 @@
             "data_description": {
               "compressor_freq_entity": "En number-entitet som exponerar kompressorfrekvensen, oftast från en Modbus- eller ESPHome-integration. Med den konfigurerad lär sig optimeraren en kW-per-Hz-karta och rekommenderar en frekvens — enbart observation tills du uttryckligen byter läget nedan till styrning.",
               "compressor_freq_sensor": "En sensor som bär kompressorns FAKTISKA frekvens, om din integration exponerar en separat. Många number-entiteter är börvärdesregister som bara ekar det senast skrivna värdet — läst från ett eko kan väktaren aldrig se någon avvikelse och den inlärda kartan följer börvärdet i stället för maskinen. Lämna tomt bara om number-entitetens tillstånd verkligen följer den riktiga frekvensen. Utan en number-entitet räcker den här sensorn ensam för att observera; styrning kräver number-entiteten.",
-              "flow_meter_entity": "En givare för värmekretsens vattenflöde, i L/min, L/s, m³/h eller kg/s. Tillsammans med framlednings- och returtemperaturen kan integrationen då läsa värmen pumpen levererar på en anläggning utan effekt- eller frekvenssignal. Ignoreras när någon av dem finns; en energigivare stänger inte av den.",
+              "flow_meter_entity": "En givare för vattenflödet i värmepumpens egen krets, i L/min, L/s, m³/h eller kg/s: samma vatten som värmepumpens framlednings- och returgivare, som den behöver, före varje shuntventil och vedtank. Med växelventil: placera den efter ventilen på värmesidan (rekommenderas: den ser aldrig varmvatten), eller före den och slå på ”omfattar varmvatten”. Den ger den uppmätta värmen pumpen levererar, bredvid varje effekt- eller frekvenssignal; en värmemängdsmätare eller värmeeffektmätare går före.",
               "freq_control_mode": "Observera lär sig och rekommenderar men skriver aldrig. Byt till styrning först när du har validerat entiteten mot din verkliga hårdvara: skrivningar går via number.set_value, högst en per fem minuter, begränsade till entitetens eget intervall, och en rapporterad frekvens som avviker från den kommenderade i tre cykler ställer ner styrningen till observation igen. Styrning kräver number-entiteten.",
               "compressor_freq_min_hz": "Kompressorns frekvensintervall, som används när bara sensorn är konfigurerad eller när number-entiteten inte publicerar sitt eget minimum och maximum. Den inlärda kartan delas upp över det här intervallet.",
               "compressor_freq_max_hz": "Intervallets övre gräns. En number-entitets eget maximum går alltid före det här."
@@ -1658,6 +1664,7 @@
       "invalid_dhw_windows": "Tiderna kunde inte tolkas. Använd 24-timmarsformat separerat med komma, till exempel \"06:00-08:30, 17:00-22:00\".",
       "dhw_window_too_short": "En varmvattenperiod är kortare än {min_window_minutes} minuter. Planen görs i steg om {min_window_minutes} minuter, så en kortare period kan hamna mellan två steg och aldrig få någon verkan.",
       "freq_control_needs_number": "Styrning skriver frekvensen via en number-entitet. Välj en, eller behåll läget observera: en frekvenssensor ensam kan bara observeras.",
+      "flow_meter_needs_probes": "En flödesgivare behöver både värmepumpens framlednings- och returgivare, på samma vatten. Ange dem på värmepumpssidan, eller töm flödesgivaren.",
       "silent_mode_window_too_short": "Ett tidsfönster för tyst läge är kortare än {min_window_minutes} minuter. Planen görs i steg om {min_window_minutes} minuter, så ett kortare fönster kan hamna mellan två steg och aldrig få effekt.",
       "silent_mode_fraction_uncapped": "Ett behållet schema för tyst läge behöver en effekt i tyst läge under 1.0: vid 1.0 begränsar schemat ingenting. Sänk den, eller töm schemat.",
       "disinfection_control_needs_entity": "Styra slår på och av pumpens desinfektionsbrytare, så det kräver en sådan. Välj brytaren ovan, eller ställ tillbaka läget på observera.",
@@ -2420,7 +2427,7 @@
       "fields": {
         "channel": {
           "name": "Kanal",
-          "description": "Vilken boost: dhw (varmvatten) eller space (rumsvärme)."
+          "description": "Vilken boost: dhw (varmvatten) eller space (rumsvärme). Med block: true även all, som blockerar alla kanaler posten har."
         },
         "entry_id": {
           "name": "Konfigurationspost",
@@ -2434,6 +2441,10 @@
           "name": "Varaktighet",
           "description": "Minuter boosten varar från nu, 15 till 480. Ett tryck på en pågående boost startar om den. Inte tillsammans med en förlängning."
         },
+        "block": {
+          "name": "Blockera",
+          "description": "Blockera i stället för att boosta: kanalen hålls på noll. En enskild kanal är brytarens tvåtimmarsblockering; kanalen all med en varaktighet (15 till 480 minuter) eller förlängning blockerar rumsvärme, kyla och varmvatten tillsammans. Aktiv av rensar blockeringen."
+        },
         "extend": {
           "name": "Förläng med",
           "description": "Minuter att lägga till den pågående boosten, 15 till 480, med starten kvar; på en stoppad kanal en boost av den längden. Inte tillsammans med en varaktighet."
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index 8f57e3280f..e640547ce8 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -11,7 +11,7 @@
 
 const CARD_TAG = "heatpump-optimizer-card";
 const EDITOR_TAG = "heatpump-optimizer-card-editor";
-const CARD_VERSION = "10.2.1";
+const CARD_VERSION = "10.2.2";
 
 // Home Assistant's default --primary-color (#03a9f4) is 2.63:1 on a white
 // card — too light for text or for white label text on a filled button.
@@ -70,6 +70,7 @@ const STRINGS = {
     "health.p_unknown_value": "Unrecognised state",
     "health.p_not_boolean": "Not a yes/no flag",
     "health.p_unknown_unit": "Unknown unit",
+    "health.p_no_flow": "No flow while running",
     "health.p_not_configured": "Not set up",
     "health.ago": "{age} ago",
     "health.limit": "limit {limit}",
@@ -374,6 +375,14 @@ const STRINGS = {
     "boost.blocked_dhw": "Hot water is blocked; a boost lifts the block",
     "boost.blocked_space": "Space heating is blocked; a boost lifts the block",
     "boost.mode_on": "Boost mode is on for the whole plan",
+    "boost.block": "Block",
+    "boost.block_sub": "Heating, cooling and hot water",
+    "boost.block_sub_nodhw": "Heating and cooling",
+    "boost.start_block": "Block for {hours} hours",
+    "boost.free_dhw": "Hot water is not blocked",
+    "boost.free_space": "Heating is not blocked",
+    "boost.held": "Held off: {reason}",
+    "boost.cooling_continues": "Cooling continues: no supply switch is configured",
     "boost.no_entry": "This card cannot tell which heat pump it belongs to, so it sent no boost; reload the page and try again",
     "setup.tanks": "Tanks",
     "setup.tank_dhw": "DHW tank",
@@ -462,6 +471,7 @@ const STRINGS = {
       "to a heating mode.",
     "reasons.idle": "Not heating",
     "reasons.boost": "A boost you turned on",
+    "reasons.block": "A block you turned on",
     "reasons.comfort_mode": "Comfort mode you selected",
     "reasons.system_identification": "Measuring the house (step-response test)",
     "reasons.untagged": "No plan step to attribute it to",
@@ -690,6 +700,7 @@ const STRINGS = {
     // setup diagram boxes and captions
     "setup.box_hp_tank": "Heat pump tank",
     "setup.box_buffer_tank": "Buffer tank",
+    "setup.box_system_water": "System water",
     "setup.box_4way_valve": "4-way mixing valve",
     "setup.box_mixing_valve": "Mixing valve",
     "setup.box_outside": "Outside",
@@ -710,6 +721,7 @@ const STRINGS = {
     "setup.box_upper_floor": "Upper floor",
     "setup.box_house": "House",
     "setup.box_lower_floor": "Lower floor (slab)",
+    "setup.box_lower_floor_radiators": "Lower floor (radiators)",
 
     // setup slot rows / live values
     "setup.unavailable": "unavailable",
@@ -995,6 +1007,7 @@ const STRINGS = {
     "health.p_unknown_value": "Okänt tillstånd",
     "health.p_not_boolean": "Ingen ja/nej-flagga",
     "health.p_unknown_unit": "Okänd enhet",
+    "health.p_no_flow": "Inget flöde under drift",
     "health.p_not_configured": "Inte inställd",
     "health.ago": "{age} sedan",
     "health.limit": "gräns {limit}",
@@ -1292,6 +1305,14 @@ const STRINGS = {
     "boost.blocked_dhw": "Varmvattnet är blockerat; en boost häver blockeringen",
     "boost.blocked_space": "Rumsvärmen är blockerad; en boost häver blockeringen",
     "boost.mode_on": "Boostläget är på för hela planen",
+    "boost.block": "Blockera",
+    "boost.block_sub": "Värme, kyla och varmvatten",
+    "boost.block_sub_nodhw": "Värme och kyla",
+    "boost.start_block": "Blockera i {hours} timmar",
+    "boost.free_dhw": "Varmvattnet är inte blockerat",
+    "boost.free_space": "Värmen är inte blockerad",
+    "boost.held": "Hålls av: {reason}",
+    "boost.cooling_continues": "Kylan fortsätter: ingen tilloppsbrytare är konfigurerad",
     "boost.no_entry": "Kortet kan inte avgöra vilken värmepump det hör till, så ingen boost skickades; ladda om sidan och försök igen",
     "setup.tanks": "Tankar",
     "setup.tank_dhw": "Varmvattentank",
@@ -1356,6 +1377,7 @@ const STRINGS = {
       "om aggregatet till ett värmeläge.",
     "reasons.idle": "Värmer inte",
     "reasons.boost": "En boost som du slog på",
+    "reasons.block": "En blockering som du slog på",
     "reasons.comfort_mode": "Komfortläge som du valde",
     "reasons.system_identification": "Mäter huset (stegsvarstest)",
     "reasons.untagged": "Inget planerat steg att knyta det till",
@@ -1582,6 +1604,7 @@ const STRINGS = {
 
     "setup.box_hp_tank": "Värmepumpstank",
     "setup.box_buffer_tank": "Ackumulatortank",
+    "setup.box_system_water": "Systemvatten",
     "setup.box_4way_valve": "4-vägs shuntventil",
     "setup.box_mixing_valve": "Shuntventil",
     "setup.box_outside": "Ute",
@@ -1602,6 +1625,7 @@ const STRINGS = {
     "setup.box_upper_floor": "Övervåning",
     "setup.box_house": "Hus",
     "setup.box_lower_floor": "Nedervåning (platta)",
+    "setup.box_lower_floor_radiators": "Nedervåning (radiatorer)",
 
     "setup.unavailable": "otillgänglig",
     "setup.source_weather": "väderprognos",
@@ -1868,6 +1892,7 @@ const STRINGS = {
     "health.p_unknown_value": "Unbekannter Zustand",
     "health.p_not_boolean": "Kein Ja/Nein-Wert",
     "health.p_unknown_unit": "Unbekannte Einheit",
+    "health.p_no_flow": "Kein Durchfluss im Betrieb",
     "health.p_not_configured": "Nicht eingerichtet",
     "health.ago": "vor {age}",
     "health.limit": "Grenzwert {limit}",
@@ -2149,6 +2174,14 @@ const STRINGS = {
     "boost.blocked_dhw": "Warmwasser ist gesperrt; ein Boost hebt die Sperre auf",
     "boost.blocked_space": "Raumheizung ist gesperrt; ein Boost hebt die Sperre auf",
     "boost.mode_on": "Der Boost-Modus gilt für den ganzen Plan",
+    "boost.block": "Sperre",
+    "boost.block_sub": "Heizung, Kühlung und Warmwasser",
+    "boost.block_sub_nodhw": "Heizung und Kühlung",
+    "boost.start_block": "{hours} Stunden sperren",
+    "boost.free_dhw": "Warmwasser ist nicht gesperrt",
+    "boost.free_space": "Die Heizung ist nicht gesperrt",
+    "boost.held": "Ausgesetzt: {reason}",
+    "boost.cooling_continues": "Kühlung läuft weiter: kein Vorlaufschalter konfiguriert",
     "boost.no_entry": "Die Karte kann nicht erkennen, zu welcher Wärmepumpe sie gehört, daher wurde kein Boost gesendet; lade die Seite neu und versuche es erneut",
     "setup.tanks": "Speicher",
     "setup.tank_dhw": "Warmwasserspeicher",
@@ -2189,6 +2222,7 @@ const STRINGS = {
     "reasons.pump_mode_space": "Keine Heizung: Der Betriebsmodus der Wärmepumpe – am Gerät eingestellt – kann keine Räume beheizen (nur Warmwasser oder Kühlen). Stelle das Gerät auf einen Heizmodus um.",
     "reasons.idle": "Heizt nicht",
     "reasons.boost": "Ein von dir aktivierter Boost",
+    "reasons.block": "Eine von dir eingeschaltete Sperre",
     "reasons.comfort_mode": "Von dir gewählter Komfortmodus",
     "reasons.system_identification": "Das Haus wird vermessen (Sprungantwort-Test)",
     "reasons.untagged": "Kein Planschritt als Ursache zuzuordnen",
@@ -2341,6 +2375,7 @@ const STRINGS = {
     "places.slab_shunt": "Estrich-Beimischung",
     "setup.box_hp_tank": "Wärmepumpenspeicher",
     "setup.box_buffer_tank": "Pufferspeicher",
+    "setup.box_system_water": "Systemwasser",
     "setup.box_4way_valve": "4-Wege-Mischventil",
     "setup.box_mixing_valve": "Mischventil",
     "setup.box_outside": "Außen",
@@ -2361,6 +2396,7 @@ const STRINGS = {
     "setup.box_upper_floor": "Obergeschoss",
     "setup.box_house": "Haus",
     "setup.box_lower_floor": "Untergeschoss (Estrich)",
+    "setup.box_lower_floor_radiators": "Untergeschoss (Heizkörper)",
     "setup.unavailable": "nicht verfügbar",
     "setup.source_weather": "Wettervorhersage",
     "setup.not_configured": "nicht konfiguriert",
@@ -3293,6 +3329,10 @@ const SETUP_PLACE_TYPE = {
   upper_zone: "radiator",
   lower_zone: "slab",
 };
+// A zone's type is its configured emitter where `describe_setup` publishes
+// one in `zone_emitters` (R11 D12 P2-G4); the positional type above stands
+// only where the install gave no answer.
+const SETUP_EMITTER_TYPE = { floor: "slab", radiators: "radiator" };
 
 // ---- Text metrics for the setup drawing -----------------------------------
 //
@@ -3603,6 +3643,7 @@ const REASON_LABELS = {
   // The settlement's whole-action causes (R10-SAV-REASONS, #2256): energy a
   // receipt books under them is the overlay's or the experiment's, not a step's.
   boost: "reasons.boost",
+  block: "reasons.block",
   comfort_mode: "reasons.comfort_mode",
   system_identification: "reasons.system_identification",
   untagged: "reasons.untagged",
@@ -4472,7 +4513,10 @@ function setupSvgHtml(topo, ctx) {
     box(1, `${valveTitle} (${esc(String(topo.valve_mode))})`,
       ["mixing_valve"]);
   }
-  box(1, `${tankTitle} (${Math.round(buf.volume_l || 0)} L)`,
+  // Water the optimizer cannot plan around -- no buffer at all is modelled as
+  // 35 L of loop water -- is named by that role, not as a tank (R11 D12 G6).
+  const bufTitle = buf.is_store ? tankTitle : L("setup.box_system_water");
+  box(1, `${bufTitle} (${Math.round(buf.volume_l || 0)} L)`,
     ["buffer_tank"], bufExtra);
   // Where a coil is possible at all -- a wood tank and a hot water tank --
   // the hot water box says which of the three states it is in, in words, so
@@ -4491,7 +4535,10 @@ function setupSvgHtml(topo, ctx) {
   box(2, L(topo.two_zone ? "setup.box_upper_floor" : "setup.box_house"),
     ["upper_zone"]);
   if (topo.two_zone) {
-    box(2, L("setup.box_lower_floor"), ["lower_zone", "floor_loop"]);
+    const lowerEmitter = (topo.zone_emitters || {}).lower_zone;
+    box(2, L(lowerEmitter === "radiators"
+      ? "setup.box_lower_floor_radiators" : "setup.box_lower_floor"),
+    ["lower_zone", "floor_loop"]);
   }
 
   // ---- what each box draws ------------------------------------------------
@@ -5031,7 +5078,8 @@ function setupSvgHtml(topo, ctx) {
     // is configured in it, dimmed while that coil is not modelled.
     const type = b.place === "wood_tank" && coilState !== "none"
       ? "coil"
-      : SETUP_PLACE_TYPE[b.place];
+      : SETUP_EMITTER_TYPE[(topo.zone_emitters || {})[b.place]] ||
+        SETUP_PLACE_TYPE[b.place];
     const badge = type
       ? `<g class="type-badge${type === "coil" && coilState === "off" ? " off" : ""}" data-type="${type}" aria-hidden="true"><circle class="badge-disc" cx="${b.x + colW - 2}" cy="${b.y + 2}" r="${SETUP_BADGE_R}" /><g transform="translate(${b.x + colW - 2} ${b.y + 2}) scale(0.92)">${SETUP_BADGE_GLYPH[type]}</g></g>`
       : "";
@@ -9886,6 +9934,8 @@ const BOOST_ROWS = [
   { channel: "space", suffix: "_boost_space", key: "boost_space", block: "_block_space", blockKey: "block_space" },
 ];
 // The pills, hours; the longest is the integration's BOOST_MAX_HOURS.
+// The block row (same panel, `set_boost` with `channel: "all", block: true`).
+const BLOCK_ROW = { channel: "block" };
 const BOOST_PILL_HOURS = [2, 4, 6, 8];
 const BOOST_MAX_MIN = 480;
 const BOOST_EXTEND_MIN = 60;
@@ -9993,6 +10043,20 @@ class BoostStrip {
       if (!sw || sw.state === "unavailable") continue;
       rows.push({ row, sw, block: find(row.block, row.blockKey) });
     }
+    // The block row: one panel over both block switches, drawn when the space
+    // block switch exists. Its `sw` is the pair read as one window, the later end.
+    const space = find("_block_space", "block_space");
+    const dhw = find("_block_dhw", "block_dhw");
+    if (space && space.state !== "unavailable") {
+      const parts = [space, dhw].filter((x) => x && x.state === "on");
+      const wins = parts.map((x) => ({ x, win: boostWindow(x) }));
+      const last = wins.reduce((a, b) => (!a || (b.win && (!a.win || b.win.end > a.win.end)) ? b : a), null);
+      const a = last ? last.x.attributes || {} : {};
+      rows.push({ row: BLOCK_ROW, block: dhw, space, dhw, sw: {
+        state: parts.length ? "on" : "off",
+        attributes: { started_at: a.started_at, finishes_at: a.finishes_at,
+          parts: [space, dhw].map((x) => (x ? [x.state, x.attributes || {}] : null)) } } });
+    }
     return rows;
   }
 
@@ -10033,10 +10097,11 @@ class BoostStrip {
     const mode = planTwin(this.plan, "switch", "_optimizer_active");
     const modeBoost = !!(mode && mode.attributes && mode.attributes.mode === "boost");
     let running = false;
-    const out = rows.map(({ row, sw, block }) => {
+    const out = rows.map((r) => {
+      const { row, sw, block } = r;
       const state = this._state(row.channel, sw, now);
       running = running || state === "running";
-      return this._rowHtml(row, sw, block, state, now, modeBoost, prefix);
+      return this._rowHtml(row, sw, block, state, now, modeBoost, prefix, r);
     });
     if (running) this._startTick();
     else this._stopTick();
@@ -10045,7 +10110,7 @@ class BoostStrip {
     return `${boostStyleBlock(dark)}<div class="boost-strip">${out.join("")}</div>`;
   }
 
-  _rowHtml(row, sw, block, state, now, modeBoost, prefix) {
+  _rowHtml(row, sw, block, state, now, modeBoost, prefix, r = {}) {
     const label = L(`boost.${row.channel}`);
     const id = `${prefix}hpo-boost-${row.channel}`;
     let body;
@@ -10068,7 +10133,17 @@ class BoostStrip {
         + `<button type="button" class="boost-act" data-boost-stop="${row.channel}">${esc(L("boost.stop"))}</button>`;
     }
     const lines = [];
-    if (block && block.state === "on") lines.push(L(`boost.blocked_${row.channel}`));
+    if (row === BLOCK_ROW) {
+      lines.push(L(r.dhw ? "boost.block_sub" : "boost.block_sub_nodhw"));
+      if (state === "running" || state === "expiring") {
+        const on = (x) => !!x && x.state === "on";
+        if (r.dhw && on(r.space) !== on(r.dhw)) lines.push(L(on(r.space) ? "boost.free_dhw" : "boost.free_space"));
+        for (const x of [r.space, r.dhw]) {
+          if (on(x) && x.attributes && x.attributes.block_release) lines.push(L("boost.held", { reason: x.attributes.block_release }));
+        }
+        if (on(r.space) && r.space.attributes && r.space.attributes.cooling_not_blocked) lines.push(L("boost.cooling_continues"));
+      }
+    } else if (block && block.state === "on") lines.push(L(`boost.blocked_${row.channel}`));
     if (modeBoost && row.channel === "space") lines.push(L("boost.mode_on"));
     if (this.errors[row.channel]) lines.push(this.errors[row.channel]);
     return `<div class="boost-row" data-boost-row="${row.channel}" data-boost-state="${state}">`
@@ -10118,7 +10193,7 @@ class BoostStrip {
     // registry that does not name this card's entry refuses the tap here.
     const entryId = await configEntryId(this.host);
     if (!entryId) return this._refused(channel, L("boost.no_entry"));
-    const data = { channel, ...fields, entry_id: entryId };
+    const data = { ...(channel === "block" ? { channel: "all", block: true } : { channel }), ...fields, entry_id: entryId };
     return Promise.resolve(hass.callService("heatpump_optimizer", "set_boost", data))
       .catch((err) => this._refused(channel, serviceFailureText(hass, err)));
   }
diff --git a/dev/audit/harnesses/ancestry_tip_runs.py b/dev/audit/harnesses/ancestry_tip_runs.py
new file mode 100644
index 0000000000..1af249ce30
--- /dev/null
+++ b/dev/audit/harnesses/ancestry_tip_runs.py
@@ -0,0 +1,116 @@
+#!/usr/bin/env python3
+"""When a branch commit gains check runs, measured against when it was a tip.
+
+    python3 -I dev/audit/harnesses/ancestry_tip_runs.py [--repo O/R] [--merges N] [SHA ...]
+
+`tools/pr/prepr.sh`'s ancestry read keeps a commit's check-run read once its
+runs settle; this prints the two numbers that rule rests on, over the last N
+(default 25) first-parent merges of origin/main, read through `gh api`:
+
+  GAP <sha> <seconds> <run>   per commit (each SHA given, else each commit of
+      each merged branch): the widest wait from the latest completion of a
+      run that finished before a run started to that run's start, with that
+      run's name. A wait past the settle window defeats a time-only rule.
+  LATE <sha> ...              each branch commit with a descendant on its
+      branch whose github-actions check suites include one created after the
+      first suite on any descendant (the moment a later push superseded it).
+  RESULT tip_gap_s=<max over merged heads> ancestor_gap_s=<max over the rest>
+      superseded=<commits with a suited descendant> late=<LATE count>
+
+Read-only and network-bound: `gh` must reach the repository; no EXPECTED
+RESULT line, because the corpus grows with every merge. Measured at
+origin/main 0f18cf2491 (2026-12-05): tip_gap_s=26980, ancestor_gap_s=16615,
+superseded=79, late=0.
+
+Perturbation: name a merged head as a SHA argument with --merges 0 and its
+GAP line prints the head's wait (26980 s on the widest); a superseded commit
+whose suites are re-run through the Actions UI after the next push gains a
+suite past its supersession and prints a LATE line.
+"""
+from __future__ import annotations
+
+import argparse
+import json
+import subprocess
+from datetime import datetime
+
+
+def gh(path: str):
+    out = subprocess.run(["gh", "api", path], capture_output=True, text=True, check=True)
+    return json.loads(out.stdout)
+
+
+def git(*args: str) -> list[str]:
+    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout.split()
+
+
+def ts(s: str) -> float:
+    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").timestamp()
+
+
+def runs(repo: str, sha: str) -> list[dict]:
+    out, page = [], 1
+    while True:
+        got = gh(f"repos/{repo}/commits/{sha}/check-runs?per_page=100&page={page}")["check_runs"]
+        out += got
+        if len(got) < 100:
+            return out
+        page += 1
+
+
+def widest_gap(repo: str, sha: str) -> tuple[float, str]:
+    rs = [r for r in runs(repo, sha) if r.get("started_at")]
+    best = (0.0, "-")
+    for r in rs:
+        st = ts(r["started_at"])
+        done = [ts(q["completed_at"]) for q in rs
+                if q is not r and q.get("completed_at") and ts(q["completed_at"]) <= st]
+        if done and st - max(done) > best[0]:
+            best = (st - max(done), r["name"])
+    return best
+
+
+def suites(repo: str, sha: str) -> list[str]:
+    got = gh(f"repos/{repo}/commits/{sha}/check-suites?per_page=100")["check_suites"]
+    return sorted(s["created_at"] for s in got if (s.get("app") or {}).get("slug") == "github-actions")
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--repo", default="tvofi/heatpump_optimizer")
+    ap.add_argument("--merges", type=int, default=25)
+    ap.add_argument("shas", nargs="*")
+    a = ap.parse_args()
+    heads, rest, superseded, late = list(a.shas), [], 0, 0
+    merges = git("log", "--first-parent", "--merges", f"-{a.merges}", "--format=%H", "origin/main") if a.merges else []
+    for m in merges:
+        b = git("merge-base", f"{m}^1", f"{m}^2")[0]
+        chain = list(reversed(git("rev-list", "--first-parent", f"{b}..{m}^2")))  # oldest first
+        heads.append(chain[-1])
+        rest += chain[:-1]
+        cs = {c: suites(a.repo, c) for c in chain}
+        for i, c in enumerate(chain[:-1]):
+            desc = [t for d in chain[i + 1:] for t in cs[d]]
+            if not desc or not cs[c]:
+                continue
+            superseded += 1
+            after = [t for t in cs[c] if t > min(desc)]
+            if after:
+                late += 1
+                print(f"LATE {c[:10]} superseded {min(desc)}, suites created after: {' '.join(after)}")
+    tip_gap = anc_gap = 0.0
+    for group, shas in (("tip", heads), ("ancestor", rest)):
+        for sha in shas:
+            g, name = widest_gap(a.repo, sha)
+            print(f"GAP {sha[:10]} {g:.0f} {name} ({group})")
+            if group == "tip":
+                tip_gap = max(tip_gap, g)
+            else:
+                anc_gap = max(anc_gap, g)
+    print(f"RESULT tip_gap_s={tip_gap:.0f} ancestor_gap_s={anc_gap:.0f} "
+          f"superseded={superseded} late={late}")
+    return 0
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/dev/audit/harnesses/ceiling_probe.py b/dev/audit/harnesses/ceiling_probe.py
index eb00b933af..07ca4e156e 100644
--- a/dev/audit/harnesses/ceiling_probe.py
+++ b/dev/audit/harnesses/ceiling_probe.py
@@ -153,7 +153,7 @@ def store_arm() -> None:
             if pending is not None:
                 dr.fold(store, 3.0 if pending["cmd"] is ceil else 1.5, (pending["kw"], 0.0), params,
                         frozen=False, distorted=False, defrost=False, command=pending["cmd"],
-                        experiment_s=pending["when"] if pending["sid"] else None)
+                        span=dr.Span(pending["when"], pending["when"], experiment=True) if pending["sid"] else None)
             kw = 1.5 if override is None else override
             pending = {"sid": override is not None, "kw": kw, "when": now.timestamp(),
                        "cmd": ceil if kw >= 5.0 else mid}
diff --git a/dev/audit/harnesses/ci_predict_import_roots.py b/dev/audit/harnesses/ci_predict_import_roots.py
new file mode 100644
index 0000000000..e6ca391fc7
--- /dev/null
+++ b/dev/audit/harnesses/ci_predict_import_roots.py
@@ -0,0 +1,88 @@
+#!/usr/bin/env python3
+"""Every import edge `tools/pr/ci_predict.py`'s `imported_paths` resolves, at a ref and at this tree.
+
+    python3 -I dev/audit/harnesses/ci_predict_import_roots.py [--base REF] [--quiet]
+
+The corpus is every tracked `.py` file of this checkout, its whole source
+(imports at every level), resolved against the tracked set by the base ref's
+copy of ci_predict.py (`git show REF:tools/pr/ci_predict.py`, default
+origin/main) and by this tree's. One line per edge only one copy draws:
+`GAINED <file> -> <target>` or `LOST <file> -> <target>`, then
+
+  RESULT files=<parsed> gained=<edges> lost=<edges> pkg_gained=<gained edges from a
+         package directory> stdlib_gained=<gained targets named like a stdlib module>
+
+R11-PREDICT-RESIDUE searches the importer's own directory after SEARCH and
+never for a directory holding a tracked `__init__.py`: a script's own
+directory is on sys.path, a package's is not. With --base 0f18cf2491, at
+eab0b617ea: files=2274 gained=643 lost=0 pkg_gained=0 stdlib_gained=0. `lost=0` is
+the claim that no edge SEARCH resolved moved; the two package numbers are
+the claim that no edge was drawn where Python would import the standard
+library instead. `--quiet` prints the RESULT line alone.
+
+Perturbation: with the own directory searched first and for a package too
+(the first cut of the change, 381bea65f9), the same run read gained=705
+lost=2 pkg_gained=60 stdlib_gained=60 -- 60 package modules' `from datetime import` drawn to the
+integration's datetime.py, and two harnesses' `tests/` edges moved to a
+sibling.
+"""
+from __future__ import annotations
+
+import argparse
+import importlib.util
+import subprocess
+import sys
+import tempfile
+from pathlib import Path
+
+
+def load(path: Path, name: str):
+    spec = importlib.util.spec_from_file_location(name, path)
+    mod = importlib.util.module_from_spec(spec)
+    spec.loader.exec_module(mod)
+    return mod
+
+
+def main() -> int:
+    ap = argparse.ArgumentParser()
+    ap.add_argument("--base", default="origin/main")
+    ap.add_argument("--quiet", action="store_true")
+    a = ap.parse_args()
+    root = Path(subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True,
+                               text=True, check=True).stdout.strip())
+    src = subprocess.run(["git", "show", f"{a.base}:tools/pr/ci_predict.py"], cwd=root,
+                         capture_output=True, text=True, check=True).stdout
+    with tempfile.TemporaryDirectory() as td:
+        bpath = Path(td) / "ci_predict_base.py"
+        bpath.write_text(src)
+        base = load(bpath, "ci_predict_base")
+    head = load(root / "tools" / "pr" / "ci_predict.py", "ci_predict_head")
+    tracked = set(subprocess.run(["git", "ls-files"], cwd=root, capture_output=True,
+                                 text=True, check=True).stdout.split())
+    stdlib = set(sys.stdlib_module_names)
+    files = gained = lost = pkg = std = 0
+    for f in sorted(t for t in tracked if t.endswith(".py")):
+        try:
+            text = (root / f).read_text()
+        except (OSError, UnicodeDecodeError):
+            continue
+        files += 1
+        eb, eh = base.imported_paths(text, f, tracked), head.imported_paths(text, f, tracked)
+        d = str(Path(f).parent)
+        for x in sorted(eh - eb):
+            gained += 1
+            pkg += f"{d}/__init__.py" in tracked
+            p = Path(x)
+            std += (p.parent.name if p.name == "__init__.py" else p.stem) in stdlib
+            if not a.quiet:
+                print(f"GAINED {f} -> {x}")
+        for x in sorted(eb - eh):
+            lost += 1
+            if not a.quiet:
+                print(f"LOST {f} -> {x}")
+    print(f"RESULT files={files} gained={gained} lost={lost} pkg_gained={pkg} stdlib_gained={std}")
+    return 0
+
+
+if __name__ == "__main__":
+    raise SystemExit(main())
diff --git a/dev/audit/harnesses/draw_map_sweep.py b/dev/audit/harnesses/draw_map_sweep.py
index dc1d7b2bf7..71457a700f 100644
--- a/dev/audit/harnesses/draw_map_sweep.py
+++ b/dev/audit/harnesses/draw_map_sweep.py
@@ -237,7 +237,7 @@ def _night(sweep: bool):
             before = len(coord.draw.ceiling)
             dr.fold(coord.draw, round(pump.kw(), 3), (pending["kw"], 0.0), coord.params, frozen=False,
                     distorted=False, defrost=False, command=pending["cmd"],
-                    experiment_s=pending["when"] if pending["sid"] else None)
+                    span=dr.Span(pending["when"], pending["when"], experiment=True) if pending["sid"] else None)
             if len(coord.draw.ceiling) > before:
                 ceiling_rows.append((round(pump.kw(), 3), pending["when"]))
         if sweep and (why := sysid.sweep_hold_reason(s, lambda: pa.sweep_band_k(coord.arbiter_inputs()))):
diff --git a/dev/audit/harnesses/r11_honest_dhw_runs.py b/dev/audit/harnesses/r11_honest_dhw_runs.py
index ba8cafd9ba..2441bde50b 100644
--- a/dev/audit/harnesses/r11_honest_dhw_runs.py
+++ b/dev/audit/harnesses/r11_honest_dhw_runs.py
@@ -7,8 +7,8 @@ Synthetic throughout; no private data. The finding, the store program and
 the tail are outside pull request 3529's (Bankaifan), which has no finder
 harness; this one prints what the commit stage
 (``dhw_charges.commit_charges``) does to the plans the group's design note
-reads. Nothing here asserts; ``tests/features.py``'s block of the same name
-does.
+reads. Nothing here asserts; ``tests/features_plan.py``'s span of the same
+name does.
 
 ``fixtures``: the two golden plan scenarios that price a start
 (``cycling_cost``, ``everything_on``), each solved as the tree solves it and
diff --git a/dev/audit/harnesses/r11_honest_starts_runs.py b/dev/audit/harnesses/r11_honest_starts_runs.py
index ead07321ab..2dc5e40ed4 100644
--- a/dev/audit/harnesses/r11_honest_starts_runs.py
+++ b/dev/audit/harnesses/r11_honest_starts_runs.py
@@ -1,12 +1,25 @@
 """R11-OUTSIDE-HONEST-STARTS-RUNS: what the committed runs ship, measured on one tree.
 
     PYTHONPATH=tests/hastub:custom_components:tests \\
-        python3 dev/audit/harnesses/r11_honest_starts_runs.py fixtures|c1|descents|grid|defaults|gradient|stress|kernels|identity|stage|scan|gap|coopt
+        python3 dev/audit/harnesses/r11_honest_starts_runs.py fixtures|c1|descents|grid|defaults|gradient|stress|kernels|identity|stage|scan|gap|approach|coopt
 
 Synthetic throughout; no private data. The finding is outside pull request
 3529 (Bankaifan), which has no finder harness; this one reproduces the pull
 request body's figures.
 
+``approach`` (R11-OUTSIDE-START-APPROACH, Bankaifan's comment 6944433306 on
+pull request 3670, whose series are one install's): series D's shape as
+1.25 kW falling 12.6 W/min to a 0.53 kW floor, 5-minute means. Printed: the
+excess over the floor (sum of (kW - 0.53) x 5/60), and runs of 15, 30, 45 and
+60 minutes from off as metered over floor energy; the same shape folded five
+times through ``draw_range.fold`` and the entry energy the learner reads;
+then a clamped 0.53 to 3.0 kW house solved with no approach and with the
+learned one: off-to-on edges per day, shipped and received energy, received
+energy cost, lowest room temperature, and the steps whose received space draw
+passes a 1.0 kW cap the shipped plan keeps. Null controls: a run already at
+the floor has no excess, and the plan with no approach receives its shipped
+array (exits 1 otherwise).
+
 ``fixtures``: the two golden plan scenarios that set a cycling cost
 (``cycling_cost``, ``everything_on``), captured by ``tests/golden.py`` on the
 tree this runs in. Printed per scenario: the space plan's steps between the
@@ -905,7 +918,55 @@ def kernels() -> int:
     return 1 if bad else 0
 
 
+def approach() -> int:
+    import dataclasses
+    from types import SimpleNamespace
+    from heatpump_optimizer import draw_range, runs
+    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
+    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
+    from profiles import solve_inputs
+
+    floor, bin_h = 0.53, 5 / 60
+    shape = [max(1.25 - 0.0126 * 5 * i, floor) for i in range(13)]
+    excess = sum(kw - floor for kw in shape) * bin_h
+    print(f"series D shape: excess over the floor {excess:.3f} kWh over {len(shape) * 5} min")
+    for minutes in (15, 30, 45, 60):
+        k = minutes // 5
+        print(f"  run of {minutes} min from off: metered / floor energy {sum(shape[:k]) / (floor * k):.2f}")
+    null = sum(kw - floor for kw in [floor] * 13) * bin_h
+    print(f"null, a run at the floor: excess {null:.3f} kWh")
+    params = SimpleNamespace(min_electrical_power=floor, max_electrical_power=3.0)
+    draw, t = draw_range.DrawRange(), 1.0e9
+    rows = [(0.02, 0.0)] + ([(kw, floor) for kw in shape[:12]] + [(floor, floor)] * 12 + [(0.785, 0.0)] + [(0.02, 0.0)] * 11) * 5
+    for drawn, ask in rows:
+        draw_range.fold(draw, drawn, (ask, 0.0), params, frozen=False, distorted=False, defrost=False, span=draw_range.Span(t, t + 300))
+        t += 300
+    learned = draw_range.solve_approach(draw, params, t)
+    print(f"learned after five runs: entry {learned.entry_kwh(floor):.3f} kWh over the floor, ramp {learned.ramp}")
+    bad = 0
+    for label, ap in (("no approach", None), ("learned", learned)):
+        opt = HeatPumpOptimizer(
+            ThermalModel(dataclasses.replace(ThermalParameters(), min_electrical_power=floor, max_electrical_power=3.0)),
+            dataclasses.replace(OptimizationConfig(), clamp_planned_levels=True))
+        n, dt = opt.config.n_steps, opt.config.dt_hours
+        prices = 0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n)
+        state = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=5.0)
+        inputs = solve_inputs(initial_state=state, prices=prices, outdoor_temps=np.full(n, 5.0),
+                              start_time=datetime(2026, 1, 10, tzinfo=timezone.utc))
+        result = opt.optimize(inputs=dataclasses.replace(inputs, approach=ap))
+        shipped = np.asarray(result.power_schedule)
+        got = runs.received(shipped, 0.0, learned, dt=dt, p_max=3.0)
+        mine = runs.received(shipped, 0.0, ap, dt=dt, p_max=3.0)
+        if ap is None and mine is not shipped:
+            bad += 1
+        print(f"{label}: edges/day {edges(shipped) * 24 / (n * dt):.1f}, shipped {shipped.sum() * dt:.2f} kWh, "
+              f"received {got.sum() * dt:.2f} kWh, received cost {float(np.sum(got * prices)) * dt:.3f}, "
+              f"lowest room {min(result.room_temp_trajectory):.2f} C, steps over a 1.0 kW cap shipped "
+              f"{int(np.sum(shipped > 1.0))} received {int(np.sum(got > 1.0))}")
+    return 1 if bad else 0
+
+
 if __name__ == "__main__":
     sys.exit({"fixtures": fixtures, "c1": c1, "descents": descents, "grid": grid, "defaults": defaults, "gradient": gradient,
               "stress": stress_cost, "kernels": kernels,
-              "identity": identity, "stage": stage, "scan": scan, "gap": gap, "coopt": coopt}[sys.argv[1]]())
+              "identity": identity, "stage": stage, "scan": scan, "gap": gap, "approach": approach, "coopt": coopt}[sys.argv[1]]())
diff --git a/dev/audit/harnesses/r11_relay_update_conflict_mutants.json b/dev/audit/harnesses/r11_relay_update_conflict_mutants.json
new file mode 100644
index 0000000000..58c66083f4
--- /dev/null
+++ b/dev/audit/harnesses/r11_relay_update_conflict_mutants.json
@@ -0,0 +1,68 @@
+[
+ {
+  "name": "conflictexit",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "if [ \"$urc\" = 76 ] && [ -n \"$cm\" ]; then  # mut:conflictexit",
+  "new": "if false; then  # mut:conflictexit"
+ },
+ {
+  "name": "conflictmain-hold",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "if [ -z \"$mainnow\" ] || [ \"$mainnow\" = \"$cm\" ]; then  # mut:conflictmain",
+  "new": "if true; then  # mut:conflictmain"
+ },
+ {
+  "name": "conflictmain-never",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "if [ -z \"$mainnow\" ] || [ \"$mainnow\" = \"$cm\" ]; then  # mut:conflictmain",
+  "new": "if false; then  # mut:conflictmain"
+ },
+ {
+  "name": "disposedkey",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "[ -f \"$f.disposed\" ] && grep -qxF \"$key\" \"$f.disposed\" && continue  # mut:disposedkey",
+  "new": ":  # mut:disposedkey"
+ },
+ {
+  "name": "disposerecord",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "| sort -u >> \"$hf.disposed\";; esac  # mut:disposerecord",
+  "new": "| sort -u > /dev/null;; esac  # mut:disposerecord"
+ },
+ {
+  "name": "stalefixer",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "case $3 in \"stale-verdict blocked \"*) ;; *) return 0;; esac  # mut:stalefixer",
+  "new": "return 0  # mut:stalefixer"
+ },
+ {
+  "name": "verdictkind",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "why=\"stale-verdict ${vk:-unread} verdict at handoff head",
+  "new": "why=\"stale-verdict verdict at handoff head"
+ },
+ {
+  "name": "replayfixer",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "{ level_line probe-refused \"$ref\" \"$sha\" \"$why\" >> \"$state/cloud-level-refused.$$\"; stale_fixer \"$ref\" \"$sha\" \"$why\"; }",
+  "new": "{ level_line probe-refused \"$ref\" \"$sha\" \"$why\" >> \"$state/cloud-level-refused.$$\"; }"
+ },
+ {
+  "name": "disposeconflict",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "cut -f1 \"$hf.tries\" \"$hf.conflict\" 2>/dev/null",
+  "new": "cut -f1 \"$hf.tries\" 2>/dev/null"
+ },
+ {
+  "name": "disposeanykey",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "awk -v p=\"${1#refs/heads/handoff/} $2 \" 'index($0, p) == 1'",
+  "new": "awk 1"
+ },
+ {
+  "name": "conflictclear",
+  "file": "tools/audit/seat/cloud_relay.sh",
+  "old": "awk -F'\\t' -v k=\"$key\" '$1 != k' \"$f.conflict\" > \"$f.conflict.$$\"; mv -f \"$f.conflict.$$\" \"$f.conflict\"",
+  "new": ":"
+ }
+]
\ No newline at end of file
diff --git a/dev/audit/harnesses/wood_hp_tank_level.py b/dev/audit/harnesses/wood_hp_tank_level.py
new file mode 100644
index 0000000000..a3b6fcc6e5
--- /dev/null
+++ b/dev/audit/harnesses/wood_hp_tank_level.py
@@ -0,0 +1,94 @@
+#!/usr/bin/env python3
+"""The wood detector's cold side on an install with no buffer probe (R11-D12-wood-hp-tank-probe).
+
+Round 11's D12 survey gap G1, carried into the tree with its fix:
+
+    PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/wood_hp_tank_level.py
+
+Instrumented symbols: ``external_heat.ExternalHeatDetector.update`` (the
+``detector`` arms) and ``HeatPumpOptimizerCoordinator._update_external_heat_detection``
+(the ``cycle`` arms), which builds the observation the detector folds.
+
+``detector`` arms, the survey's own, hand ``hp_tank_temp`` straight in: ``probe``
+45.0 (a buffer probe reading), ``absent`` None (the contract's "zero when any
+needed sensor is missing"), ``default`` 40.0 (``ThermalState``'s dataclass
+default) and ``seed30`` 30.0 (a plan seed). They measure the detector, which
+the fix leaves alone, so they read the same at both ends.
+
+``cycle`` arms run one coordinator state read (``_update_current_state``, which
+reads the probes and then calls the detection) with a declared fire, wood 75/55 degC
+and outlet 50 degC, and print the level the coordinator passed and what the
+detector made of it: ``probe`` maps a buffer probe reading 45.0; ``unmapped``
+maps none and leaves the state at its default, the case the survey measured.
+The perturbation: ``cycle unmapped`` reads hp_tank_temp=40.0 and non-zero free
+heat while the coordinator hands the detector a modelled level, None and 0.000
+once it passes only a measured one.
+
+Rows: ``RESULT arm=<detector|cycle>:<arm> hp_tank_temp= free_heat_kw=
+displacement= wood_energy_kwh=``.
+"""
+from __future__ import annotations
+
+import asyncio
+import os
+import sys
+from datetime import datetime, timezone
+
+for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
+    os.environ.setdefault(_v, "1")
+sys.path[:0] = ["tests", "custom_components"]
+
+from harness import FakeEntry, FakeHass, FakeState  # noqa: E402
+from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator  # noqa: E402
+from heatpump_optimizer.external_heat import (  # noqa: E402
+    ExternalHeatConfig, ExternalHeatDetector, ExternalHeatObservation,
+)
+
+
+def _row(arm, hp, st):
+    energy = "None" if st.wood_energy_kwh is None else f"{st.wood_energy_kwh:.2f}"
+    print(f"RESULT arm={arm} hp_tank_temp={hp} free_heat_kw={st.free_heat_kw:.3f} "
+          f"displacement={st.displacement:.3f} wood_energy_kwh={energy}")
+
+
+def detector(hp):
+    det = ExternalHeatDetector(ExternalHeatConfig(enabled=True))
+    return det.update(ExternalHeatObservation(
+        now=datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc),
+        override=True, outlet_temp=50.0, wood_top=75.0, wood_bottom=55.0,
+        hp_tank_temp=hp, space_demand_kw=6.0,
+    ))
+
+
+def cycle(buffer_probe):
+    cfg = {
+        "tibber_token": "x", "weather_entity": "weather.home",
+        "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
+        "wood_furnace_enabled": True, "external_heat_detection_enabled": True,
+        "external_heat_entity": "input_boolean.stove",
+        "wood_tank_top_entity": "sensor.wood_top",
+        "wood_tank_bottom_entity": "sensor.wood_bottom",
+        "valve_outlet_temp_entity": "sensor.outlet",
+    }
+    states = {"sensor.indoor": "21.0", "sensor.outdoor": "5.0", "sensor.wood_top": "75.0",
+              "sensor.wood_bottom": "55.0", "sensor.outlet": "50.0"}
+    if buffer_probe is not None:
+        cfg["buffer_tank_temp_entity"] = "sensor.buffer"
+        states["sensor.buffer"] = f"{buffer_probe}"
+    coord = HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data=cfg))
+    coord._snapshots_loaded = True
+    now = datetime.now(timezone.utc)
+    for entity, value in states.items():
+        coord.hass.states.set(entity, FakeState(value, last_updated=now, unit="°C"))
+    coord.hass.states.set("input_boolean.stove", FakeState("on", last_updated=now))
+    seen = []
+    real = coord._external_heat.update
+    coord._external_heat.update = lambda obs: (seen.append(obs), real(obs))[1]
+    asyncio.run(coord._update_current_state())
+    return seen[-1].hp_tank_temp, coord._external_heat.state
+
+
+for arm, hp in (("probe", 45.0), ("absent", None), ("default", 40.0), ("seed30", 30.0)):
+    _row(f"detector:{arm}", hp, detector(hp))
+for arm, probe in (("probe", 45.0), ("unmapped", None)):
+    _row(f"cycle:{arm}", *cycle(probe))
diff --git a/dev/audit/rounds/round11/D2/s3/m5_drawrange.py b/dev/audit/rounds/round11/D2/s3/m5_drawrange.py
index 9983f6d1d4..0045f415de 100644
--- a/dev/audit/rounds/round11/D2/s3/m5_drawrange.py
+++ b/dev/audit/rounds/round11/D2/s3/m5_drawrange.py
@@ -98,12 +98,12 @@ def run(cell, top):
         drawn = max(ask, 1.5) if cell == "uncensored" else 1.5
         drawn = min(drawn, top)
         draw_range.fold(d, drawn, (ask, 0.0), P, frozen=False, distorted=False, defrost=False,
-                        command=None, experiment_s=None)
+                        command=None)
         t += 1800.0
     for k in range(14):
         drawn = top if cell == "uncensored" else 1.5
         draw_range.fold(d, drawn, (6.0, 0.0), P, frozen=False, distorted=False, defrost=False,
-                        command=CEIL, experiment_s=t, **_ceiling_ask(d, drawn))
+                        command=CEIL, span=draw_range.Span(t, t, experiment=True), **_ceiling_ask(d, drawn))
         t += 1800.0
     band = draw_range.solve_band(d, P, CAP, t)
     pr = draw_range.planned_range(d, P, CAP)
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index f54c8cb77b..11381b09da 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -373,7 +373,7 @@
   "source": "manifest.json",
   "claim": "manifest version equals VERSION",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented='10.2.1' measured='10.2.1'",
+  "result": "documented='10.2.2' measured='10.2.2'",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index 38ad977161..9af7d20b8d 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -45,7 +45,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C39 | `docs/architecture.md:module map` | sensor.py -- 62 sensors | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=62 measured=62 | **true** |  |
 | C40 | `docs/architecture.md:module map` | switch.py -- the comment names every switch the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'], the platform constructs ['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
 | C41 | `docs/architecture.md:module map` | binary_sensor.py -- the comment names every binary sensor the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'], the platform constructs ['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
-| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.2.1' measured='10.2.1' | **true** |  |
+| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.2.2' measured='10.2.2' | **true** |  |
 | C43 | `hacs.json` | hacs.json requires Home Assistant 2025.6.0 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C44 | `README.md badge` | Home Assistant 2025.6.0+ badge matches hacs.json | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C45 | `README.md Requirements` | Home Assistant 2025.6.0 or newer | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
diff --git a/dev/programme/delivery/3907.md b/dev/programme/delivery/3907.md
new file mode 100644
index 0000000000..a3b37bb848
--- /dev/null
+++ b/dev/programme/delivery/3907.md
@@ -0,0 +1 @@
+- [#3907](https://github.com/tvofi/heatpump_optimizer/pull/3907) — **open**, R11-OUTSIDE-START-APPROACH: a space run's approach to its floor, learned and priced (R11-OUTSIDE-START-APPROACH)
diff --git a/dev/programme/delivery/4079.md b/dev/programme/delivery/4079.md
index 1a0b43e280..2d77cf5deb 100644
--- a/dev/programme/delivery/4079.md
+++ b/dev/programme/delivery/4079.md
@@ -1 +1 @@
-- [#4079](https://github.com/tvofi/heatpump_optimizer/pull/4079) — **open**, Record beat reads the thread; class_wait_s 900; HANDOVER seats cite standing.md (R11-CARRY-BEAT-RECORD)
+- [#4079](https://github.com/tvofi/heatpump_optimizer/pull/4079) — **merged `004f30d`**, Record beat reads the thread; class_wait_s 900; HANDOVER seats cite standing.md (R11-CARRY-BEAT-RECORD).
diff --git a/dev/programme/delivery/4096.md b/dev/programme/delivery/4096.md
index 85f9ba205b..bf539cefd1 100644
--- a/dev/programme/delivery/4096.md
+++ b/dev/programme/delivery/4096.md
@@ -1 +1 @@
-- [#4096](https://github.com/tvofi/heatpump_optimizer/pull/4096) — **open**, DX0 mirror: a 30-day default window, --full for the whole history (-)
+- [#4096](https://github.com/tvofi/heatpump_optimizer/pull/4096) — **merged `856c1d5`**, DX0 mirror: a 30-day default window, --full for the whole history.
diff --git a/dev/programme/delivery/4097.md b/dev/programme/delivery/4097.md
new file mode 100644
index 0000000000..3e6e5d938c
--- /dev/null
+++ b/dev/programme/delivery/4097.md
@@ -0,0 +1 @@
+- [#4097](https://github.com/tvofi/heatpump_optimizer/pull/4097) — **open**, heat block: hold the supply write through a block, reported on its panel (R11-OWNER-HEAT-BLOCK)
diff --git a/dev/programme/delivery/4099.md b/dev/programme/delivery/4099.md
new file mode 100644
index 0000000000..5b45f2209c
--- /dev/null
+++ b/dev/programme/delivery/4099.md
@@ -0,0 +1 @@
+- [#4099](https://github.com/tvofi/heatpump_optimizer/pull/4099) — **open**, R11-RELAY-UPDATE-CONFLICT: a conflicted update goes to the fixer, a disposed refusal is not re-run (R11-RELAY-UPDATE-CONFLICT)
diff --git a/dev/programme/delivery/4103.md b/dev/programme/delivery/4103.md
index 7d19bbe94f..fac0b5b3c1 100644
--- a/dev/programme/delivery/4103.md
+++ b/dev/programme/delivery/4103.md
@@ -1 +1 @@
-- [#4103](https://github.com/tvofi/heatpump_optimizer/pull/4103) — **open**, R11-CARRY-MERGE-TRAIN-P3: merge train, part 3 (R11-CARRY-MERGE-TRAIN-P3)
+- [#4103](https://github.com/tvofi/heatpump_optimizer/pull/4103) — **merged `96ddd13`**, R11-CARRY-MERGE-TRAIN-P3: merge train, part 3 (R11-CARRY-MERGE-TRAIN).
diff --git a/dev/programme/delivery/4107.md b/dev/programme/delivery/4107.md
index ef096f8abb..56421f9b5c 100644
--- a/dev/programme/delivery/4107.md
+++ b/dev/programme/delivery/4107.md
@@ -1 +1 @@
-- [#4107](https://github.com/tvofi/heatpump_optimizer/pull/4107) — **open**, R11-INSTR-head-readiness-P3: r11 instr head readiness p3 (R11-INSTR-head-readiness-P3)
+- [#4107](https://github.com/tvofi/heatpump_optimizer/pull/4107) — **merged `f1c2152`**, R11-INSTR-head-readiness-P3: r11 instr head readiness p3.
diff --git a/dev/programme/delivery/4108.md b/dev/programme/delivery/4108.md
new file mode 100644
index 0000000000..8accc12c93
--- /dev/null
+++ b/dev/programme/delivery/4108.md
@@ -0,0 +1 @@
+- [#4108](https://github.com/tvofi/heatpump_optimizer/pull/4108) — **open**, R11-OWNER-FLOW-METER-HEAT: r11 owner flow meter heat (R11-OWNER-FLOW-METER-HEAT)
diff --git a/dev/programme/delivery/4109.md b/dev/programme/delivery/4109.md
index 0743cea935..09aa49f9ae 100644
--- a/dev/programme/delivery/4109.md
+++ b/dev/programme/delivery/4109.md
@@ -1 +1 @@
-- [#4109](https://github.com/tvofi/heatpump_optimizer/pull/4109) — **open**, R11-POLICY-D12-FIXER: r11 policy d12 fixer (R11-POLICY-D12-FIXER)
+- [#4109](https://github.com/tvofi/heatpump_optimizer/pull/4109) — **merged `3d17024`**, R11-POLICY-D12-FIXER: r11 policy d12 fixer.
diff --git a/dev/programme/delivery/4111.md b/dev/programme/delivery/4111.md
new file mode 100644
index 0000000000..bf117bd940
--- /dev/null
+++ b/dev/programme/delivery/4111.md
@@ -0,0 +1 @@
+- [#4111](https://github.com/tvofi/heatpump_optimizer/pull/4111) — **open**, R11-PREDICT-RESIDUE: r11 predict residue (R11-PREDICT-RESIDUE)
diff --git a/dev/programme/delivery/4112.md b/dev/programme/delivery/4112.md
new file mode 100644
index 0000000000..4282db1055
--- /dev/null
+++ b/dev/programme/delivery/4112.md
@@ -0,0 +1 @@
+- [#4112](https://github.com/tvofi/heatpump_optimizer/pull/4112) — **merged `c6e70c0`**, R11-D12-wood-hp-tank-probe: the external-heat detector reads the tank level only from a probe.
diff --git a/dev/programme/delivery/4113.md b/dev/programme/delivery/4113.md
index d707339ea9..0abba1f8a8 100644
--- a/dev/programme/delivery/4113.md
+++ b/dev/programme/delivery/4113.md
@@ -1 +1 @@
-- [#4113](https://github.com/tvofi/heatpump_optimizer/pull/4113) — **open**, R11-D12-tank-ambient: a tank's standing loss is taken against its own room, not a fixed 20 C (R11-D12-tank-ambient)
+- [#4113](https://github.com/tvofi/heatpump_optimizer/pull/4113) — **merged `f6ac703`**, R11-D12-tank-ambient: a tank's standing loss is taken against its own room, not a fixed 20 C.
diff --git a/dev/programme/delivery/4114.md b/dev/programme/delivery/4114.md
index da0a28ea10..40b3740d1c 100644
--- a/dev/programme/delivery/4114.md
+++ b/dev/programme/delivery/4114.md
@@ -1 +1 @@
-- [#4114](https://github.com/tvofi/heatpump_optimizer/pull/4114) — **open**, R11-D12-cooling-writers: no space-circuit writer writes while the pump reads cooling (R11-D12-cooling-writers)
+- [#4114](https://github.com/tvofi/heatpump_optimizer/pull/4114) — **merged `3f27f27`**, R11-D12-cooling-writers: no space-circuit writer writes while the pump reads cooling.
diff --git a/dev/programme/delivery/4115.md b/dev/programme/delivery/4115.md
new file mode 100644
index 0000000000..bfd2e0462d
--- /dev/null
+++ b/dev/programme/delivery/4115.md
@@ -0,0 +1 @@
+- [#4115](https://github.com/tvofi/heatpump_optimizer/pull/4115) — **open**, R11-INSTR-head-readiness-P4: r11 instr head readiness p4 (R11-INSTR-head-readiness-P4)
diff --git a/dev/programme/delivery/4116.md b/dev/programme/delivery/4116.md
new file mode 100644
index 0000000000..220d62c86d
--- /dev/null
+++ b/dev/programme/delivery/4116.md
@@ -0,0 +1 @@
+- [#4116](https://github.com/tvofi/heatpump_optimizer/pull/4116) — **open**, R11-D12-card-buffer-label: the setup diagram names the buffer by the model's own buffer_is_store rule (R11-D12-card-buffer-label)
diff --git a/dev/programme/delivery/4121.md b/dev/programme/delivery/4121.md
new file mode 100644
index 0000000000..73a48872b9
--- /dev/null
+++ b/dev/programme/delivery/4121.md
@@ -0,0 +1 @@
+- [#4121](https://github.com/tvofi/heatpump_optimizer/pull/4121) — **open**, R11-MUTPIN-climate: pin the one unpinned mutation site in climate.py (1/1 killed) (R11-MUTPIN-climate)
diff --git a/dev/programme/delivery/4122.md b/dev/programme/delivery/4122.md
new file mode 100644
index 0000000000..178065993d
--- /dev/null
+++ b/dev/programme/delivery/4122.md
@@ -0,0 +1 @@
+- [#4122](https://github.com/tvofi/heatpump_optimizer/pull/4122) — **open**, R11-MUTPIN-services: pin the nine unpinned mutation sites in services.py (9/9 killed) (R11-MUTPIN-services)
diff --git a/dev/programme/delivery/4124.md b/dev/programme/delivery/4124.md
new file mode 100644
index 0000000000..5716e11fa6
--- /dev/null
+++ b/dev/programme/delivery/4124.md
@@ -0,0 +1 @@
+- [#4124](https://github.com/tvofi/heatpump_optimizer/pull/4124) — **open**, R11-MUTPIN-frontend: pin the three unpinned mutation sites in frontend.py (R11-MUTPIN-frontend)
diff --git a/dev/programme/delivery/4126.md b/dev/programme/delivery/4126.md
new file mode 100644
index 0000000000..e94da0ffa6
--- /dev/null
+++ b/dev/programme/delivery/4126.md
@@ -0,0 +1 @@
+- [#4126](https://github.com/tvofi/heatpump_optimizer/pull/4126) — **open**, R11-MUTPIN-pump-arbiter: pin the unpinned mutation sites in pump_arbiter.py (R11-MUTPIN-pump-arbiter)
diff --git a/dev/programme/delivery/4128.md b/dev/programme/delivery/4128.md
new file mode 100644
index 0000000000..d30f086e9e
--- /dev/null
+++ b/dev/programme/delivery/4128.md
@@ -0,0 +1 @@
+- [#4128](https://github.com/tvofi/heatpump_optimizer/pull/4128) — **open**, R11-MUTPIN-binary-sensor: pin the four unpinned mutation sites in binary_sensor.py (4/4 killed) (R11-MUTPIN-binary-sensor)
diff --git a/dev/programme/delivery/4131.md b/dev/programme/delivery/4131.md
new file mode 100644
index 0000000000..9cc0713c48
--- /dev/null
+++ b/dev/programme/delivery/4131.md
@@ -0,0 +1 @@
+- [#4131](https://github.com/tvofi/heatpump_optimizer/pull/4131) — **open**, record: delivery rows (autofix)
diff --git a/dev/programme/delivery/4134.md b/dev/programme/delivery/4134.md
new file mode 100644
index 0000000000..e4b01b7a1e
--- /dev/null
+++ b/dev/programme/delivery/4134.md
@@ -0,0 +1 @@
+- [#4134](https://github.com/tvofi/heatpump_optimizer/pull/4134) — **open**, R11-MUTPIN-legionella: pin the ten unpinned mutation sites in legionella.py (R11-MUTPIN-legionella)
diff --git a/dev/programme/delivery/4135.md b/dev/programme/delivery/4135.md
new file mode 100644
index 0000000000..13c5b2857f
--- /dev/null
+++ b/dev/programme/delivery/4135.md
@@ -0,0 +1 @@
+- [#4135](https://github.com/tvofi/heatpump_optimizer/pull/4135) — **open**, R11 mutpin prefill offer (R11-MUTPIN-prefill-offer)
diff --git a/dev/programme/delivery/4137.md b/dev/programme/delivery/4137.md
new file mode 100644
index 0000000000..05c72e859b
--- /dev/null
+++ b/dev/programme/delivery/4137.md
@@ -0,0 +1 @@
+- [#4137](https://github.com/tvofi/heatpump_optimizer/pull/4137) — **open**, R11 mutpin device prefill (R11-MUTPIN-device-prefill)
diff --git a/docs/architecture.md b/docs/architecture.md
index b255e84097..57b538b379 100644
--- a/docs/architecture.md
+++ b/docs/architecture.md
@@ -192,6 +192,7 @@ custom_components/heatpump_optimizer/
 │                         #   values: buffer cooling, hourly gains, the house
 │                         #   heat-loss step and its re-anchor
 ├── draw_range.py         # The metered running draw, and the range it clamps a plan to
+├── approach.py           # The draw by age after a space run's entry and end (Bankaifan)
 ├── diagnosis.py          # One-input-at-a-time attribution of the last interval's error
 ├── drift.py              # The CUSUM primitive shared by every drift detector
 ├── snapshots.py          # Weekly learner snapshots and the rollback alarm
diff --git a/docs/configuration.md b/docs/configuration.md
index a7a14a3505..01ec9d4f18 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -653,11 +653,11 @@ are on **Power and solar sensors**; mode / defrost / online / fault are on
 | Heat pump thermal power meter: meter or estimate (`heat_pump_thermal_power_source`) | auto | auto, meter or estimate | The same answer for the thermal power meter (an "Estimated Heating Output" sensor is an estimate). |
 | Heat pump energy meter | none | an `energy` sensor | A cumulative kWh meter of the pump's electricity: the electricity side of the efficiency measured with the heat energy meter, and the `energy_meter` attribute of the Measured Power sensor. On its own it changes no plan. |
 | Heat pump heat energy meter | none | an `energy` sensor in Wh, kWh or MWh | A cumulative kWh meter of the heat the pump delivers. It is read over each span of about an hour, so short compressor runs count, and when set it is used instead of the thermal power meter and the water flow sensor. With the energy meter on the same read instants, efficiency is measured as heat over electricity for the span; the house heat-loss learner replays the heat that was delivered. A span whose counter went backwards (a meter reset), jumped past the pump's nameplate, or whose counter resolution is too coarse for the heat expected in it is not learned from. A meter that also counts hot water is split by the operating mode entity, by the time the pump spent in each mode; without that entity, or in a combined mode, the split falls back to the plan's, and an hour that heated the tank is not read as space heating. |
-| Heat reading covers hot water (`heat_meter_sees_dhw`) | off | on or off | Turn on only if the heat energy meter, or else the thermal power meter, also measures the heat sent to the hot-water tank (a meter ahead of the diverter valve). Off, a hot-water interval records no measured COP. A measured COP, and the heat pump grade, need metered heat over metered power; without a heat reading at all the Health tab says COP cannot be measured on this install. |
+| Heat reading (meter or flow sensor) covers hot water (`heat_meter_sees_dhw`) | off | on or off | Turn on only if the heat reading also measures the heat sent to the hot-water tank: the heat energy meter, else the thermal power meter, else the water flow sensor, placed ahead of the diverter valve. Off, a hot-water interval records no measured COP. A measured COP, and the heat pump grade, need metered heat over metered power; without a heat reading at all the Health tab says COP cannot be measured on this install. |
 | Whole-house power meter | none | a `power` sensor | A capacity tariff is billed on the whole house, so without this the peak being avoided is only part of the real one. |
 | Compressor frequency entity | none | a `number` entity | Typically from Modbus or ESPHome. With it the optimizer learns a kW-per-Hz map and recommends a frequency. |
 | Actual frequency sensor | none | a `frequency` sensor | Many number entities are setpoint registers that echo the last written value. Read from an echo, the watchdog can never see divergence. Leave empty only if the number entity genuinely tracks the machine. Without a number entity, this sensor alone is enough to observe. |
-| Water flow sensor | none | a `sensor` in L/min, L/s, m³/h or kg/s | The heating circuit's water flow. With the supply and return temperatures it gives the heat the pump delivers (flow × 4.186 kJ/kg/K × the drop), published as `measured_heat_output_kw` on the Recommended Power sensor. Used only while there is no power or frequency signal (an energy sensor does not switch it off) and no thermal power meter; an unavailable, negative or unknown-unit reading is ignored. It is published on that sensor, and it is the heat the two interval learners replay the elapsed period with — the house heat-loss scale and the lower-floor ratio — for an interval the plan gave to space heating alone; a hot-water interval carries no usable space figure, so that replay falls back to the commanded draw. |
+| Water flow sensor | none | a `sensor` in L/min, L/s, m³/h or kg/s | The water flow in the heat pump's own loop: the same water as the heat pump's supply and return temperature sensors, upstream of any mixing valve, buffer-to-house circuit or wood tank. Both of those sensors are required; saving the flow sensor without them is refused. With a hot-water diverter valve there are two valid places: after the valve on the space-heating side (recommended; it never sees hot water, and *Heat reading (meter or flow sensor) covers hot water* stays off), or on the common leg before the valve, with *Heat reading (meter or flow sensor) covers hot water* on. It gives the measured heat the pump delivers (flow × the water's heat capacity × the drop), published as `measured_heat_output_kw` on the Recommended Power sensor, beside any power or frequency signal; a heat energy meter or a thermal power meter outranks it. While the compressor is stopped the reading is 0 kW at any circulation; while it runs on a duty the sensor sees, a flow under 1.2 L/min (0.02 kg/s) is reported on the Health tab as *no flow while the compressor runs* (pump off, air lock or a dead sensor) and the reading is skipped; a hot-water run past a space-side sensor is skipped without a report. An unavailable, negative or unknown-unit reading is ignored. It is the heat the two interval learners replay the elapsed period with — the house heat-loss scale and the lower-floor ratio — for an interval the plan gave to space heating alone; a hot-water interval carries no usable space figure, so that replay falls back to the commanded draw. |
 | Frequency mode | Observe | Observe / Control | Observe learns and recommends but never writes. Switch to Control only after validating the entity against your hardware: writes go through `number.set_value`, at most one per five minutes, clamped to the entity's own range, and three ticks of divergence stand the controller back down to Observe. Control needs the number entity; with only the sensor the page refuses it. |
 | Lowest compressor frequency | 20 Hz | 1–250, 1 steps | The bottom of the compressor's frequency range, used when only the sensor is configured or when the number entity does not publish its own minimum. The learned map is divided across this range. |
 | Highest compressor frequency | 120 Hz | 1–250, 1 steps | The top of that range. A number entity's own maximum always wins over this. |
@@ -1525,7 +1525,7 @@ or is not loaded — fails with a validation error rather than doing nothing.
 | `factory_reset` | `entry_id`, `scope` (both required) | optional |
 | `diagnose_interval` | `entry_id` | optional |
 | `debug_collect` | `action` (required), `entry_id` | optional |
-| `set_boost` | `channel` (required), `duration` or `extend`, `active`, `entry_id` | — |
+| `set_boost` | `channel` (required), `duration` or `extend`, `active`, `block`, `entry_id` | — |
 
 **`run_optimization`** fetches prices and weather and re-solves the 24-hour plan
 immediately. The **Optimize Now** button does the same thing. A run that cannot
@@ -1552,7 +1552,11 @@ to the running one, and a call naming neither starts the switch's two hours;
 the two fields cannot be given together. Both lengths run from 15 minutes to
 8 hours, and an extension never takes a boost past 8 hours from its start.
 `active` set to false stops the boost. A hot-water boost that targets an entry
-with no tank is refused before anything is written.
+with no tank is refused before anything is written. `block` set to true blocks
+instead: with `channel` `all` (accepted only with `block`) it blocks space
+heating, cooling and hot water for `duration` minutes, `extend` adds to it and
+`active` false clears it, as the card's block panel does; a single channel's
+block takes no length and is its switch's two hours.
 
 **`set_thermal_parameters`** writes model parameters at runtime. All 31 fields
 are optional and anything omitted is left alone. Unparseable `dhw_windows`
diff --git a/docs/dashboard-card.md b/docs/dashboard-card.md
index 0f9512e4de..3f9a641a96 100644
--- a/docs/dashboard-card.md
+++ b/docs/dashboard-card.md
@@ -109,6 +109,18 @@ the `set_boost` service for this card's heat pump only, and never opens the
 enlarged view. With no boost switch the row is not drawn; `show_boost: false`
 hides it.
 
+A third panel under the two boosts, **Block**, has the same `2 h`, `4 h`, `6 h`
+and `8 h` pills and blocks heating, cooling and hot water together for the
+chosen period; while it runs it offers **+1 h** and **Stop** like a boost. It
+calls `set_boost` with `channel: all` and `block: true`. Frost hold, fault hold
+and the supply minimum run/pause keep acting over it, and a safety floor (the
+room at its floor, cold outside with the house below plan, an anti-legionella
+cycle due, disinfection, a cold tank in a demand window, a measurement
+experiment, a stale plan) holds the block off while it acts; the block then
+resumes for what is left of its period. Cooling can only be stopped through a
+configured supply switch. The block switches stay two-hour switches per
+channel.
+
 ### The legend
 
 The legend is a row of compact chips, one per series; on a phone it is a
diff --git a/tests/block_duty.py b/tests/block_duty.py
index 444c91979a..960b54ba85 100644
--- a/tests/block_duty.py
+++ b/tests/block_duty.py
@@ -13,6 +13,7 @@ import asyncio
 import sys
 from datetime import datetime, timedelta, timezone
 from dataclasses import replace
+from functools import partial
 from types import SimpleNamespace
 
 sys.path.insert(0, "tests")
@@ -93,6 +94,420 @@ def _snap(**kw):
     )
 
 
+# --- R11-OWNER-HEAT-BLOCK: the card's block panel (design c8db6534) ---------
+
+H = timedelta(hours=1)
+_BASE = {
+    "mode": "heating", "power": 3.0, "power_normalized": 0.5, "heat_pump_on": True,
+    "setpoint": 22.0, "displace_value": 2.0, "dhw_power": 1.5, "dhw_heating_active": True,
+    "valve_target": 45.0, "space_reason": "cheap_price", "dhw_reason": "dhw_window",
+}
+_SPECS = boost_mod.BoostOverlay(6.0, 24.0, 8.0, ecl_min=-10.0)
+
+
+def _panel_coord(*, dhw=True, snap=None, config=None, states=None):
+    coord = _Coord(snap if snap is not None else _snap(config=config), {"dhw_enabled": dhw})
+    if states is not None:
+        coord.hass.states = type(coord.hass.states)(states)
+    if snap is None:
+        coord._snap = _snap(config=config or {})
+        coord._snap = replace(coord._snap, hass=coord.hass)
+    coord.persists = []
+    coord.hass.async_create_task = lambda coro: (coord.persists.append(1), coro.close())
+    return coord
+
+
+def _applied(coord, base=None):
+    boost_mod._PLAN_BASES[coord] = dict(base or _BASE)
+    boost_mod.apply(coord, _SPECS)
+    return coord._current_action
+
+
+def _press_all(coord, hours=6, active=True, **kw):
+    real = boost_mod.persist
+
+    async def _no_persist(_c):
+        return None
+
+    boost_mod.persist = _no_persist
+    try:
+        asyncio.run(boost_mod.set_block(coord, boost_mod.CHANNEL_ALL, active, refresh=False,
+                                        duration=timedelta(hours=hours), **kw))
+    finally:
+        boost_mod.persist = real
+
+
+def _verdict(coord, held, snap, now):
+    """``boost.apply``'s hold-off call, on a given snapshot and instant."""
+    boost_mod.hold_off(held, partial(boost_mod.block_release_reason, coord, now=now, snap=snap), now)
+
+
+def _link(coord, switch: str | None, value=None):
+    """The supply gate's block link over the coordinator's real readings,
+    the switch set to ``switch`` first (``None``: left as it is)."""
+    from heatpump_optimizer import supply_hold  # noqa: PLC0415
+    if switch is not None:
+        coord.hass.states.set("switch.hp", FakeState(switch))
+    return supply_hold.block_link(coord, coord.arbiter_inputs(), None, value)
+
+
+def _heat_block_panel() -> None:
+    now = boost_mod.dt_util.now
+    # Evidence 3: the DHW arm of a six-hour general block.
+    c = _panel_coord()
+    _press_all(c)
+    t = now()
+    held = boost_mod.held_for(c)
+    act = _applied(c)
+    check("a six-hour panel block zeroes hot water and space, tagged as a block",
+          lambda: act["dhw_power"] == 0.0 and not act["dhw_heating_active"] and act["power"] == 0.0
+          and act["dhw_reason"] == act["space_reason"] == "block")
+    check("the arbiter drops hot water and space at +3 h of a six-hour block (past the switches' two)",
+          lambda: arb._without_block(c, "both", t + 3 * H) == "idle"
+          and arb._without_block(c, "dhw", t + 3 * H) == "idle")
+    _press_all(c, active=False)
+    check("cancel clears both channels", lambda: held.blocked == {})
+
+    # Evidence 6: the full block switches the supply; a single-channel block does not.
+    full = _panel_coord()
+    _press_all(full)
+    act = _applied(full)
+    fh = boost_mod.held_for(full)
+    plan_snap = _snap(plan=SimpleNamespace(timestamps=[NOW], power_schedule=[3.0]))
+    check("a full block: heat_pump_on false, mode idle, and step_supply off",
+          lambda: act["heat_pump_on"] is False and act["mode"] == "idle"
+          and arb.step_supply(plan_snap, fh, now()) is False)
+    one = _panel_coord()
+    asyncio.run(boost_mod.set_block(one, "space", True, refresh=False))
+    act1 = _applied(one)
+    check("invariant: a single-channel space block keeps heat_pump_on and the plan's mode",
+          lambda: act1["heat_pump_on"] is True and act1["mode"] == "heating"
+          and not boost_mod.held_for(one).full_block())
+    # Evidence 7: ECL displace follows the zeroed action.
+    check("a blocked space step publishes the ECL displace minimum; null control: unblocked keeps the plan's",
+          lambda: act1["displace_value"] == -10.0
+          and _applied(_panel_coord())["displace_value"] == 2.0)
+    check("setpoint-row: a block leaves the planned setpoint (record_setpoint_override's baseline)",
+          lambda: act1["setpoint"] == 22.0 and act["setpoint"] == 22.0)
+    check("valve-target: a blocked step keeps the plan's valve target",
+          lambda: act["valve_target"] == 45.0)
+
+    # Evidence 8: a floor holds the block off, it resumes, and expiry ends it.
+    cold_room = SimpleNamespace(room_temperature=ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C,
+                                outdoor_temperature=5.0, dhw_temperature=50.0)
+    rf = _panel_coord(snap=_snap(state=cold_room))
+    _press_all(rf)
+    rh = boost_mod.held_for(rf)
+    t0 = now()
+    _verdict(rf, rh, rf._snap, t0)
+    check("the room at its floor holds the space block off and keeps it",
+          lambda: rh.held_off["space"][0] == boost_mod.RELEASE_ROOM and "space" in rh.blocked
+          and not rh.full_block(t0))
+    check("held off, the arbiter serves space again while hot water stays blocked",
+          lambda: arb._without_block(rf, "both", t0) == "space")
+    act_rf = _applied(rf)
+    check("held off, the space duty is the plan's and the supply follows the plan",
+          lambda: act_rf["power"] == 3.0 and act_rf["heat_pump_on"] is True)
+    warm_room = replace(rf._snap, state=SimpleNamespace(
+        room_temperature=ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C + 0.6,
+        outdoor_temperature=5.0, dhw_temperature=50.0))
+    _verdict(rf, rh, warm_room, t0 + timedelta(minutes=30))
+    check("recovered +0.6 K inside the 60 min minimum: still held off",
+          lambda: "space" in rh.held_off)
+    _verdict(rf, rh, warm_room, t0 + timedelta(minutes=61))
+    check("recovered +0.6 K after 60 min: the block resumes",
+          lambda: "space" not in rh.held_off and rh.block_in_force("space", t0 + timedelta(minutes=61)))
+    rh.expire(rh.blocked["space"])
+    check("at its end the block is gone, its verdict with it",
+          lambda: "space" not in rh.blocked and "space" not in rh.held_off)
+
+    # Evidence 9: hysteresis. Room oscillating +-0.1 K at the plan line, cold.
+    def resumes(margins: bool) -> list[int]:
+        plan = SimpleNamespace(timestamps=[NOW + i * timedelta(minutes=15) for i in range(40)],
+                               optimal_setpoints=[21.0] * 40)
+        cc = _panel_coord(snap=_snap(plan=plan))
+        ch = boost_mod.held_for(cc)
+        ch.set("space", True, NOW, block=True, duration=6 * H)
+        saved = boost_mod.RESUME_ROOM_K, boost_mod.RESUME_OUTDOOR_K, boost_mod.HOLD_OFF_MIN
+        if not margins:
+            boost_mod.RESUME_ROOM_K, boost_mod.RESUME_OUTDOOR_K, boost_mod.HOLD_OFF_MIN = 0.0, 0.0, timedelta(0)
+        out, was = [], False
+        try:
+            for i in range(16):
+                at = NOW + i * timedelta(minutes=15)
+                state = SimpleNamespace(room_temperature=21.0 + (0.1 if i % 2 else -0.1),
+                                        outdoor_temperature=-15.0, dhw_temperature=50.0)
+                _verdict(cc, ch, replace(cc._snap, state=state), at)
+                off = "space" in ch.held_off
+                if was and not off:
+                    out.append(i)
+                was = off
+        finally:
+            boost_mod.RESUME_ROOM_K, boost_mod.RESUME_OUTDOOR_K, boost_mod.HOLD_OFF_MIN = saved
+        return out
+
+    flaps, damped = resumes(False), resumes(True)
+
+    def flaps_min() -> list[int]:
+        # Margins zeroed, the 60 min minimum kept: the minimum alone bounds the rate.
+        saved = boost_mod.RESUME_ROOM_K, boost_mod.RESUME_OUTDOOR_K
+        boost_mod.RESUME_ROOM_K = boost_mod.RESUME_OUTDOOR_K = 0.0
+        try:
+            return resumes(True)
+        finally:
+            boost_mod.RESUME_ROOM_K, boost_mod.RESUME_OUTDOOR_K = saved
+    check("hysteresis: a room +-0.1 K at the plan line never clears the +0.5 K resume margin in 4 h; "
+          "null control (margins and minimum zeroed) flaps",
+          lambda: damped == [] and len(flaps) >= 6)
+    check("a block held off resumes at most once per 60 min (the minimum), whatever the reading",
+          lambda: len(flaps_min()) >= 2 and all(b - a >= 4 for a, b in zip(flaps_min(), flaps_min()[1:])))
+
+    # Evidence 4: the cooling arm.
+    cfg = {"heat_pump_mode_entity": "select.mode", "heat_pump_switch_entity": "switch.hp"}
+    cool = _panel_coord(config=cfg, states={"select.mode": FakeState("cool"), "switch.hp": FakeState("on")})
+    _press_all(cool)
+    _applied(cool)
+    ch = boost_mod.held_for(cool)
+    inp = cool.arbiter_inputs()
+    from heatpump_optimizer import supply_hold  # noqa: PLC0415
+    cooling = arb.cooling_mode(inp) is not None
+    check("precondition: the select reads cooling and the switch reads on",
+          lambda: cooling and supply_hold.switch_reads_on(inp) is True)
+    out = _link(cool, None)
+    check("a full block over cooling writes the supply OFF, marks it and persists the mark",
+          lambda: out is False and ch.cool_off is True and len(cool.persists) >= 1)
+    check("null control: with no block and no mark the link passes cooling's None",
+          lambda: _link(_panel_coord(config=cfg, states={"select.mode": FakeState("cool"), "switch.hp": FakeState("on")}), None) is None)
+    # cooling-holdoff-resume: a DHW hold-off ends the full block; ON once resumes cooling.
+    ch.held_off["dhw"] = (boost_mod.RELEASE_LEGIONELLA, now())
+    resumed = _link(cool, "off")
+    check("a DHW hold-off during a full block in cooling writes ON once (R-B), mark kept until it lands",
+          lambda: resumed is True and ch.cool_off is True)
+    landed = _link(cool, "on")
+    check("the ON landed: the mark clears and the link writes nothing more",
+          lambda: landed is None and ch.cool_off is False)
+    ch.held_off.pop("dhw")
+    rearmed = _link(cool, "on")
+    check("the block resumes: OFF again and the mark re-armed",
+          lambda: rearmed is False and ch.cool_off is True)
+    _press_all(cool, active=False)
+    ended = _link(cool, "off")
+    check("the block ends: ON once over cooling", lambda: ended is True)
+    off_first = _panel_coord(config=cfg, states={"select.mode": FakeState("cool"), "switch.hp": FakeState("off")})
+    _press_all(off_first)
+    _applied(off_first)
+    out_off = _link(off_first, None)
+    oh = boost_mod.held_for(off_first)
+    _press_all(off_first, active=False)
+    check("marker-only-if-on: a switch already off is not marked, and nothing turns it on at the end",
+          lambda: out_off is False and oh.cool_off is False
+          and _link(off_first, None) is None)
+
+    # Evidence 5: cooling with no supply switch cannot be stopped; the switch says so.
+    no_sw = _panel_coord(config={"heat_pump_mode_entity": "select.mode"},
+                         states={"select.mode": FakeState("cool")})
+    _press_all(no_sw)
+    attrs = switch_mod.BlockSpaceSwitch(no_sw, no_sw.entry).extra_state_attributes
+    attrs_sw = switch_mod.BlockSpaceSwitch(cool, cool.entry)
+    _press_all(cool)
+    check("cooling with no supply switch: the space block switch reports cooling not blocked; null control: with one, absent",
+          lambda: attrs.get("cooling_not_blocked") is True
+          and "cooling_not_blocked" not in (attrs_sw.extra_state_attributes or {}))
+
+    # Evidence 10: a frost hold acts past the block link.
+    import inspect  # noqa: PLC0415
+    from heatpump_optimizer import coordinator as coord_mod  # noqa: PLC0415
+    from heatpump_optimizer import frost_hold  # noqa: PLC0415
+    src = inspect.getsource(coord_mod.HeatPumpOptimizerCoordinator._write_supply)
+    chain = inspect.getsource(supply_hold.gated)
+    chain = chain[chain.index("gates:"):]
+    check("the block link sits after supply_write and inside hold_supply, the frost gate and the fault gate",
+          lambda: "supply_hold.block_link" in src
+          and chain.index("supply_write(") < chain.index("link)") < chain.index("hold_supply(")
+          < chain.index("frost)") < chain.index("fault_hold.gate"))
+    real_active = frost_hold._active
+    frost_hold._active = lambda _h, _i: True
+    try:
+        fsnap = _snap(config=cfg)
+        fsnap = replace(fsnap, hass=FakeHass({"switch.hp": FakeState("off")}))
+        forced = frost_hold.gate(arb.state_for(_Coord()), lambda: fsnap, False)
+    finally:
+        frost_hold._active = real_active
+    check("a latched frost hold turns the block link's OFF into ON", lambda: forced is True)
+
+    # Evidence 11: the learners freeze inside a space block, with a tail after.
+    lc = _panel_coord()
+    _press_all(lc, hours=4)
+    frozen_in = boost_mod.space_learning_frozen(lc)
+    lh = boost_mod.held_for(lc)
+    _press_all(lc, active=False)
+    check("a space block freezes the learners and its cancel leaves a settling tail",
+          lambda: frozen_in and lh.space_settle_until is not None and boost_mod.space_learning_frozen(lc))
+    check("null control: no block, no freeze", lambda: not boost_mod.space_learning_frozen(_panel_coord()))
+
+    _survivor_kills()
+    _d12_matrix()
+
+
+def _survivor_kills() -> None:
+    """One check per site the diff's mutation pass left alive."""
+    rail = arb.COLD_RAIL_C
+    near = _snap(state=SimpleNamespace(room_temperature=None, outdoor_temperature=rail + 0.5, dhw_temperature=50.0))
+    clear = _snap(state=SimpleNamespace(room_temperature=None, outdoor_temperature=rail + 1.5, dhw_temperature=50.0))
+    check("the outdoor resume margin: 0.5 K above the rail still holds off, 1.5 K resumes; null: no margin, none",
+          lambda: boost_mod.block_release_reason(None, "space", NOW, near, resume=True) == boost_mod.RELEASE_COLD
+          and boost_mod.block_release_reason(None, "space", NOW, clear, resume=True) is None
+          and boost_mod.block_release_reason(None, "space", NOW, near) is None)
+    real_window = boost_mod._window_open
+    boost_mod._window_open = lambda _s, _n: True
+    try:
+        tank = lambda t: _snap(state=SimpleNamespace(room_temperature=21.0, outdoor_temperature=5.0, dhw_temperature=t))  # noqa: E731
+        held_tank = boost_mod.block_release_reason(None, "dhw", NOW, tank(41.5), resume=True)
+        free_tank = boost_mod.block_release_reason(None, "dhw", NOW, tank(42.5), resume=True)
+        plain = boost_mod.block_release_reason(None, "dhw", NOW, tank(41.5))
+    finally:
+        boost_mod._window_open = real_window
+    check("the tank resume margin: 1.5 K above its minimum still holds off, 2.5 K resumes; null: no margin, none",
+          lambda: held_tank == boost_mod.RELEASE_TANK and free_tank is None and plain is None)
+    fe = boost_mod.BoostState()
+    fe.set("space", True, NOW, block=True, duration=4 * H)
+    check("a space block projects the learners' freeze to its end plus the tail of its length",
+          lambda: fe.freeze_end() == NOW + 4 * H + boost_mod.settle_tail(4 * H))
+    at_floor = ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C
+    room_snap = _snap(state=SimpleNamespace(room_temperature=at_floor + 0.3, outdoor_temperature=5.0, dhw_temperature=50.0))
+    check("the room resume margin: 0.3 K above the floor still holds off; null: no margin, none",
+          lambda: boost_mod.block_release_reason(None, "space", NOW, room_snap, resume=True) == boost_mod.RELEASE_ROOM
+          and boost_mod.block_release_reason(None, "space", NOW, room_snap) is None)
+    dc = _panel_coord()
+    _press_all(dc)
+    boost_mod.held_for(dc).held_off["dhw"] = (boost_mod.RELEASE_LEGIONELLA, NOW)
+    check("a held-off DHW block: the arbiter serves hot water again while space stays blocked",
+          lambda: arb._without_block(dc, "both", boost_mod.dt_util.now()) == "dhw")
+    from heatpump_optimizer import payload as payload_mod  # noqa: PLC0415
+    check("a blocked channel's reason is an idle code: the settlement books no planned heat on it",
+          lambda: payload_mod.REASON_BLOCK in payload_mod.IDLE_REASONS)
+    import inspect  # noqa: PLC0415
+    from heatpump_optimizer import coordinator as coord_mod  # noqa: PLC0415
+    check("the coordinator hands the overlay the ECL displace minimum a space block writes",
+          lambda: "ecl_min=float(self._ecl110_displace_min)"
+          in inspect.getsource(coord_mod.HeatPumpOptimizerCoordinator._overlay_boost))
+    sc = _panel_coord()
+    _press_all(sc)
+    real_leg = arb.duty_switch.served_leg
+    arb.duty_switch.served_leg = lambda *_a, **_k: "leg"
+    try:
+        t = boost_mod.dt_util.now()
+        plan_snap = _snap(plan=SimpleNamespace(timestamps=[t - timedelta(minutes=1)], power_schedule=[3.0]))
+        in_force = arb._share(sc, plan_snap, "both", t)
+        boost_mod.held_for(sc).held_off["space"] = (boost_mod.RELEASE_ROOM, t)
+        boost_mod.held_for(sc).held_off["dhw"] = (boost_mod.RELEASE_TANK, t)
+        held = arb._share(sc, plan_snap, "both", t)
+    finally:
+        arb.duty_switch.served_leg = real_leg
+    check("a block in force keeps the step's duty; held off, duty_switch's leg order applies again",
+          lambda: in_force == "both" and held == "leg")
+    tail_only = boost_mod.BoostState()
+    tail_only.space_settle_until = NOW + H
+    check("null control: no boost and no block project no freeze, a running tail projects itself",
+          lambda: boost_mod.BoostState().freeze_end() is None and tail_only.freeze_end() == NOW + H)
+    spent = boost_mod.BoostState()
+    spent.space_settle_until, spent.space_boosted = NOW - H, 3 * H
+    spent.set("space", True, NOW, block=True)
+    check("a space block pressed after a spent tail starts the boosted sum afresh",
+          lambda: spent.space_boosted == timedelta(0))
+    pc = _panel_coord()
+    boost_mod.held_for(pc).blocked["space"] = boost_mod.dt_util.now() - timedelta(seconds=1)
+    _applied(pc)
+    check("a space block ending at a cycle persists its learner tail; null control: no block, no write",
+          lambda: len(pc.persists) == 1 and (_applied(_panel_coord()) is not None)
+          and boost_mod.held_for(pc).space_settle_until is not None)
+    stray = boost_mod.BoostState()
+    stray.held_off["dhw"] = (boost_mod.RELEASE_TANK, NOW)
+    boost_mod.hold_off(stray, lambda _c, resume=False: None, NOW)
+    check("a verdict whose block is gone is dropped", lambda: stray.held_off == {})
+    edge = boost_mod.BoostState()
+    edge.set("space", True, NOW, block=True, duration=6 * H)
+    edge.held_off["space"] = (boost_mod.RELEASE_ROOM, NOW)
+    boost_mod.hold_off(edge, lambda _c, resume=False: None, NOW + boost_mod.HOLD_OFF_MIN)
+    check("a held-off block resumes at exactly the 60 min minimum", lambda: edge.held_off == {})
+    warm = boost_mod.BoostState()
+    warm.set("space", True, NOW, block=True)
+    warm.set("dhw", True, NOW, block=True)
+    warm.channels = boost_mod.CHANNELS
+    check("a full block outside cooling passes a held-back None: no OFF written over a write the gate withheld",
+          lambda: boost_mod.supply_link(warm, None, cooling=False, switch_on=True, now=NOW) is None
+          and not warm.cool_off)
+    held_sw = _panel_coord(snap=_snap(state=SimpleNamespace(
+        room_temperature=ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C, outdoor_temperature=5.0, dhw_temperature=50.0)))
+    _press_all(held_sw)
+    _applied(held_sw)
+    attrs = switch_mod.BlockSpaceSwitch(held_sw, held_sw.entry).extra_state_attributes
+    check("a held-off block's switch keeps its window and says why it is held off",
+          lambda: attrs.get("block_release") == boost_mod.RELEASE_ROOM and "finishes_at" in attrs)
+
+
+def _d12_matrix() -> None:
+    """D12: per setup, what the full block suppresses and what still acts.
+
+    Each row builds the setup's action keys, applies a full block and the
+    null control (no block): the null action must equal the plan base byte
+    for byte, the blocked one must carry the row's suppression.
+    """
+    rows = [
+        # (setup, has_dhw, base overrides, predicate on the blocked action)
+        ("supply switch only", True, {}, lambda a: a["heat_pump_on"] is False),
+        ("ECL displace", True, {}, lambda a: a["displace_value"] == -10.0 and a["heat_pump_on"] is False),
+        ("setpoint writers (attributes only)", True, {}, lambda a: a["setpoint"] == 22.0),
+        ("compressor frequency", True, {}, lambda a: a["power"] == 0.0 and a["power_normalized"] == 0.0),
+        ("DHW tank or combi", True, {}, lambda a: a["dhw_power"] == 0.0 and not a["dhw_heating_active"]),
+        ("tankless", False, {"dhw_power": 0.0, "dhw_heating_active": False},
+         lambda a: a["heat_pump_on"] is False and a["power"] == 0.0),
+        ("buffer / mixing valve", True, {}, lambda a: a["valve_target"] == 45.0),
+        ("no power_normalized key (fixed-mode row)", True, {"power_normalized": None},
+         lambda a: a["power"] == 0.0 and "power_normalized" not in a),
+    ]
+    for setup, dhw, over, pred in rows:
+        base = {k: v for k, v in {**_BASE, **over}.items() if v is not None}
+        null = _applied(_panel_coord(dhw=dhw), base)
+        c = _panel_coord(dhw=dhw)
+        _press_all(c)
+        blocked = _applied(c, base)
+        check(f"D12 {setup}: the full block suppresses its write; null control byte-identical",
+              lambda: null == base and pred(blocked))
+    # Duty control: the arbiter's idle row past a full block, the plan's duty without one.
+    dc = _panel_coord()
+    _press_all(dc)
+    check("D12 duty control: a full block serves the idle row; null control keeps the duty",
+          lambda: arb._without_block(dc, "both", boost_mod.dt_util.now()) == "idle"
+          and arb._without_block(_panel_coord(), "both", NOW) == "both")
+    # Sensors absent: the room floor cannot fire, the cold lease counts an unknown room; no outdoor, no lease.
+    no_room = SimpleNamespace(room_temperature=None, outdoor_temperature=-15.0, dhw_temperature=50.0)
+    no_out = SimpleNamespace(room_temperature=None, outdoor_temperature=None, dhw_temperature=50.0)
+    check("D12 room sensor absent: cold lease holds the block off; outdoor absent too: nothing does",
+          lambda: boost_mod.block_release_reason(None, "space", NOW, _snap(state=no_room)) == boost_mod.RELEASE_COLD
+          and boost_mod.block_release_reason(None, "space", NOW, _snap(state=no_out)) is None)
+    # D12 E9: cooling x tankless, the row the extend filter protects: with the
+    # space block freed, an extension starts no full block, so the link writes
+    # no OFF over cooling. Null control: the same extension over a live block keeps it OFF.
+    cfg = {"heat_pump_mode_entity": "select.mode", "heat_pump_switch_entity": "switch.hp"}
+    links = {}
+    for row, free in (("freed", True), ("live", False)):
+        c = _panel_coord(dhw=False, config=cfg, states={"select.mode": FakeState("cool"), "switch.hp": FakeState("on")})
+        _press_all(c, hours=4)
+        _applied(c)
+        first = _link(c, None)
+        if free:
+            asyncio.run(boost_mod.set_block(c, "space", False, refresh=False))
+            _applied(c)
+            first = (first, _link(c, "off"), _link(c, "on"))
+        _press_all(c, extend=H)
+        _applied(c)
+        links[row] = (first, _link(c, "off" if not free else "on"))
+    check("D12 E9 cooling, tankless, space block freed: extend writes no OFF over cooling; "
+          "null control: over a live block the supply stays OFF",
+          lambda: links["freed"] == ((False, True, None), None) and links["live"] == (False, False))
+
+
 def main() -> int:
     check("BLOCK_HOURS is 2", lambda: boost_mod.BLOCK_HOURS == 2)
     check(
@@ -115,8 +530,8 @@ def main() -> int:
     ended.blocked["space"] = NOW
     ended.expire(NOW)
     check(
-        "expiry at the end drops the block and does not settle a block",
-        lambda: "space" not in ended.blocked and ended.space_settle_until is None,
+        "expiry at the end drops a space block and settles its learner tail",
+        lambda: "space" not in ended.blocked and ended.space_settle_until is not None,
     )
 
     far = boost_mod.BoostState()
@@ -316,10 +731,11 @@ def main() -> int:
     finally:
         boost_mod._store = real_store
     check(
-        "a due cycle releases the block before the overlay and asks to persist",
-        lambda: "dhw" not in boost_mod.held_for(apply_c).blocked
+        "a due cycle holds the block off before the overlay, keeps it, and persists nothing",
+        lambda: "dhw" in boost_mod.held_for(apply_c).blocked
+        and boost_mod.held_for(apply_c).held_off["dhw"][0] == boost_mod.RELEASE_LEGIONELLA
         and apply_c._current_action["dhw_power"] == 0.5
-        and len(scheduled) == 1,
+        and len(scheduled) == 0,
     )
 
     bare = SimpleNamespace(data={}, hass=FakeHass())
@@ -402,17 +818,18 @@ def main() -> int:
 
     stale_block = _Coord(warm, {"dhw_legionella_due_in_hours": 1.0, "horizon_hours": 24.0})
     boost_mod.held_for(stale_block).blocked["dhw"] = clock - timedelta(hours=3)
-    dropped = boost_mod.release_blocked(stale_block, warm, clock)
+    _verdict(stale_block, boost_mod.held_for(stale_block), warm, clock)
     check(
-        "an already-expired block is not released",
-        lambda: dropped is False and "dhw" in boost_mod.held_for(stale_block).blocked,
+        "an already-expired block is not held off",
+        lambda: boost_mod.held_for(stale_block).held_off == {} and "dhw" in boost_mod.held_for(stale_block).blocked,
     )
     live = _Coord(warm)
     boost_mod.held_for(live).set("space", True, clock, block=True)
+    _verdict(live, boost_mod.held_for(live), warm, clock)
     check(
-        "a live block with no floor is kept",
-        lambda: boost_mod.release_blocked(live, warm, clock) is False
-        and "space" in boost_mod.held_for(live).blocked,
+        "a live block with no floor is kept in force",
+        lambda: boost_mod.held_for(live).held_off == {}
+        and boost_mod.held_for(live).block_in_force("space", clock),
     )
 
     refresh = _Coord(warm)
@@ -423,9 +840,11 @@ def main() -> int:
     )
     refused = _Coord(warm, {"dhw_legionella_due_in_hours": 1.0, "horizon_hours": 24.0})
     asyncio.run(boost_mod.set_block(refused, "dhw", True, refresh=False))
+    _verdict(refused, boost_mod.held_for(refused), refused.arbiter_inputs(), boost_mod.dt_util.now())
     check(
-        "a due cycle refuses the on-press",
-        lambda: "dhw" not in boost_mod.held_for(refused).blocked,
+        "a due cycle holds the on-press off and keeps it (R-B: the block resumes)",
+        lambda: "dhw" in boost_mod.held_for(refused).blocked
+        and not boost_mod.held_for(refused).block_in_force("dhw"),
     )
 
     entry = FakeEntry()
@@ -495,8 +914,8 @@ def main() -> int:
     arb_held = arb.state_for(arb_coord)
     asyncio.run(arb._arbitrate(arb_coord, arb_held, warm, "observe", boost_mod.dt_util.now()))
     check(
-        "the arbiter releases a block a floor forbids before it serves a duty",
-        lambda: "dhw" not in boost_mod.held_for(arb_coord).blocked,
+        "the arbiter pops no block a floor forbids: the verdict is boost.apply's, the block kept",
+        lambda: "dhw" in boost_mod.held_for(arb_coord).blocked,
     )
     both_off = _Coord(warm)
     boost_mod.held_for(both_off).set("space", True, NOW, block=True)
@@ -508,6 +927,10 @@ def main() -> int:
 
     disinfection_checks()
     hysteresis_checks()
+    try:
+        _heat_block_panel()
+    except Exception as exc:  # noqa: BLE001 - a section that raises is red
+        R.check("_heat_block_panel runs", False, f"{type(exc).__name__}: {exc}")
     _ledger_kept()
     return R.close("BLOCK DUTY CHECKS")
 
diff --git a/tests/boost_duration.py b/tests/boost_duration.py
index 51bf392c3e..f6d8ad2cbe 100644
--- a/tests/boost_duration.py
+++ b/tests/boost_duration.py
@@ -358,6 +358,52 @@ def _one_helper() -> None:
           lambda: asked == 1 and direct.refreshes == 1)
 
 
+def _extend_matrix(call, coords, tank, tankless, sw_space, sw_dhw) -> None:
+    """D12 rows of ``_block_targets``' extend arm past the freed-side loop.
+
+    An extension adds to the live blocks alone. A channel not live (freed,
+    lapsed, boosted) stays as it was. A tankless entry with its space block
+    freed starts nothing. The live tankless row is the null control."""
+    call(channel="all", block=True, entry_id="tank", duration=240)
+    _run(sw_space.async_turn_off())
+    _run(sw_dhw.async_turn_off())
+    call(channel="all", block=True, entry_id="tank", extend=60)
+    check("D12 E4 tank, both channels freed: extend starts no block",
+          lambda: tank.blocked == {} and not tank.full_block())
+    call(channel="all", block=True, entry_id="tank", duration=240)
+    lapsed = dt_mod.now() - M
+    tank.blocked[DHW] = lapsed
+    end = tank.blocked[SPACE]
+    call(channel="all", block=True, entry_id="tank", extend=60)
+    check("D12 E7 tank, hot water's block lapsed unexpired: extend adds to space alone, the lapsed end kept",
+          lambda: tank.blocked.get(DHW) == lapsed and tank.blocked[SPACE] == end + H)
+    call(channel="all", block=True, entry_id="tank", duration=240)
+    call(channel=SPACE, entry_id="tank", duration=60)
+    boost_end, end = tank.until[SPACE], tank.blocked[DHW]
+    call(channel="all", block=True, entry_id="tank", extend=60)
+    check("D12 E8 tank, space boosted beside a hot-water block: extend adds to hot water alone, the boost kept",
+          lambda: tank.until.get(SPACE) == boost_end and SPACE not in tank.blocked
+          and tank.blocked[DHW] == end + H)
+    call(channel="all", block=True, entry_id="tank", duration=240)
+    tank.held_off[SPACE] = (boost_mod.RELEASE_ROOM, dt_mod.now())
+    ends = dict(tank.blocked)
+    call(channel="all", block=True, entry_id="tank", extend=60)
+    check("D12 E10 tank, space block held off by a floor: extend adds an hour to both, the held-off one kept",
+          lambda: tank.blocked == {one: end + H for one, end in ends.items()} and len(ends) == 2)
+    tank.held_off.clear()
+    call(channel="all", block=True, entry_id="tank", active=False)
+    call(channel=SPACE, entry_id="tank", active=False)
+    sw_tl = switch_mod.BlockSpaceSwitch(coords["tankless"], coords["tankless"].entry)
+    end = tankless.blocked[SPACE]
+    call(channel="all", block=True, entry_id="tankless", extend=60)
+    check("D12 E5 tankless, space block live (null control): extend adds the hour",
+          lambda: tankless.blocked[SPACE] == end + H and DHW not in tankless.blocked)
+    _run(sw_tl.async_turn_off())
+    call(channel="all", block=True, entry_id="tankless", extend=60)
+    check("D12 E6 tankless, space block freed: extend starts no block",
+          lambda: tankless.blocked == {})
+
+
 def _tail() -> None:
     tails = {m: _rounded_hours(boost_mod.settle_tail(None if m is None else m * M))
              for m in (None, 120, 180, 240, 480, 600)}
@@ -381,9 +427,125 @@ def _tail() -> None:
           lambda: held.space_settle_until == NOW + 4 * H + boost_mod.settle_tail(4 * H))
 
 
+def _block_panel_service() -> None:
+    """R11-OWNER-HEAT-BLOCK evidence items 1 and 2: the card's block panel
+    through ``set_boost`` (``channel: all``, ``block: true``)."""
+    hass = FakeHass()
+    services_mod.async_register_services(hass)
+    coords = {}
+    for entry_id, dhw in (("tank", True), ("tankless", False)):
+        coord = _Coord(entry_id=entry_id, dhw=dhw)
+        coord.hass = hass
+        coord.entry.runtime_data = coord
+        coord.entry.state = ConfigEntryState.LOADED
+        hass.config_entries.entries.append(coord.entry)
+        coords[entry_id] = coord
+
+    def call(**data):
+        return _run(hass.services.async_call(const_mod.DOMAIN, "set_boost", data))
+
+    def refused(**data) -> str | None:
+        try:
+            call(**data)
+        except ServiceValidationError as exc:
+            return getattr(exc, "translation_key", None)
+        except vol.Invalid:
+            return "schema"
+        return None
+
+    tank, tankless = (boost_mod.held_for(coords[k]) for k in ("tank", "tankless"))
+    before = dt_mod.now()
+    call(channel="all", block=True, entry_id="tank", duration=360)
+    check("a six-hour panel block blocks space and hot water for six hours each",
+          lambda: tank.length_of(SPACE, block=True) == tank.length_of(DHW, block=True) == 6 * H
+          and tank.blocked[SPACE] == tank.blocked[DHW]
+          and 6 * H - M < tank.blocked[SPACE] - before <= 6 * H + M)
+    sw_space = switch_mod.BlockSpaceSwitch(coords["tank"], coords["tank"].entry)
+    sw_dhw = switch_mod.BlockDhwSwitch(coords["tank"], coords["tank"].entry)
+    check("both block switches read on and publish the six-hour window",
+          lambda: sw_space.is_on and sw_dhw.is_on
+          and sw_space.extra_state_attributes["duration"] == "6:00:00"
+          and sw_dhw.extra_state_attributes["duration"] == "6:00:00")
+    end = tank.blocked[SPACE]
+    call(channel="all", block=True, entry_id="tank", extend=60)
+    check("extend: 60 adds an hour to every live channel's block, the start kept",
+          lambda: tank.blocked[SPACE] == tank.blocked[DHW] == end + H
+          and tank.length_of(SPACE, block=True) == 7 * H)
+    # The design's "extend adds to every live channel's block" read from the
+    # freed side: a channel the user switched off mid-block stays free. The
+    # both-live case above is this check's null control.
+    for freed, kept, switch in ((DHW, SPACE, sw_dhw), (SPACE, DHW, sw_space)):
+        call(channel="all", block=True, entry_id="tank", duration=240)
+        _run(switch.async_turn_off())
+        end = tank.blocked[kept]
+        call(channel="all", block=True, entry_id="tank", extend=60)
+        check(f"extend after {freed}'s switch-off adds an hour to {kept} alone, {freed} stays free",
+              lambda: freed not in tank.blocked and tank.blocked[kept] == end + H
+              and not tank.full_block())
+    call(channel="all", block=True, entry_id="tankless", duration=240)
+    check("a tankless entry's panel block is its space block alone, a full block",
+          lambda: tankless.length_of(SPACE, block=True) == 4 * H and DHW not in tankless.blocked)
+    _extend_matrix(call, coords, tank, tankless, sw_space, sw_dhw)
+    call(channel="all", block=True, entry_id="tank", active=False)
+    check("active: false clears both channels",
+          lambda: tank.blocked == {} and tank.block_length == {})
+    check("a single channel's block with a length is refused, translated",
+          lambda: refused(channel=DHW, block=True, entry_id="tank", duration=360) == "block_length_needs_all"
+          and refused(channel=SPACE, block=True, entry_id="tank", extend=60) == "block_length_needs_all")
+    check("D12 X3 tankless: a hot-water block is refused like a hot-water boost, nothing blocked",
+          lambda: refused(channel=DHW, block=True, entry_id="tankless") == "boost_no_hot_water"
+          and DHW not in tankless.blocked)
+    check("channel all without block is refused, translated",
+          lambda: refused(channel="all", entry_id="tank", duration=240) == "boost_all_needs_block")
+    check("a panel length outside the bounds is refused, translated",
+          lambda: refused(channel="all", block=True, entry_id="tank", duration=600) == "boost_invalid_duration")
+    call(channel=SPACE, block=True, entry_id="tank")
+    check("null control: a single channel's lengthless block is the switch's two hours, unstored length",
+          lambda: tank.blocked.get(SPACE) is not None and SPACE not in tank.block_length
+          and DHW not in tank.blocked)
+    call(channel=SPACE, entry_id="tank", duration=60)
+    check("a boost pressed during a block wins its channel (later press wins)",
+          lambda: SPACE in tank.until and SPACE not in tank.blocked)
+
+
+def _block_persistence() -> None:
+    """A chosen block length is stored and restored; a two-hour block stores today's bytes."""
+    held = boost_mod.BoostState()
+    held.set(SPACE, True, NOW, block=True)
+    check("null control: a two-hour block stores the bytes it stored before the panel",
+          lambda: boost_mod._store_payload(held) == {"block_space": {"until": (NOW + 2 * H).isoformat()}})
+    held.set(DHW, True, NOW, block=True, duration=6 * H)
+    held.cool_off = True
+    payload = boost_mod._store_payload(held)
+    check("a six-hour block stores its hours, and the cooling mark is stored",
+          lambda: payload["block_dhw"] == {"until": (NOW + 6 * H).isoformat(), "hours": 6.0}
+          and payload["block_cool_off"] is True
+          and store_mod.admitted("boost", payload))
+    stamp = dt_mod.now
+    dt_mod.now = lambda: NOW
+    try:
+        coord = _Coord(entry_id="block-restore")
+        storage_stub._reset_store_disk()
+        _run(boost_mod._store(coord).async_save(payload))
+        _run(boost_mod.restore(coord))
+        back = boost_mod.held_for(coord)
+    finally:
+        dt_mod.now = stamp
+        storage_stub._reset_store_disk()
+    check("restore keeps the six-hour block's length and the cooling mark",
+          lambda: back.blocked[DHW] == NOW + 6 * H and back.length_of(DHW, block=True) == 6 * H
+          and back.cool_off is True)
+    stepped = boost_mod.BoostState()
+    stepped.set(SPACE, True, NOW, block=True, duration=6 * H)
+    stepped.expire(NOW - 3 * H)
+    check("a clock stepped back holds a six-hour block to six hours from now",
+          lambda: stepped.blocked[SPACE] == NOW + 3 * H)
+
+
 def main() -> int:
     for section in (_length_and_extension, _clock_step, _interval_boosted, _persistence,
-                    _attributes, _set_boost_service, _one_helper, _tail):
+                    _attributes, _set_boost_service, _one_helper, _tail,
+                    _block_panel_service, _block_persistence):
         try:
             section()
         except Exception as exc:  # noqa: BLE001 - a section that raises is red, the rest still run
diff --git a/tests/card.mjs b/tests/card.mjs
index 1a2c3c195a..6d698f98fb 100644
--- a/tests/card.mjs
+++ b/tests/card.mjs
@@ -5646,6 +5646,155 @@ const restartStates = (patch = {}) => {
     ]) === "" && sharedTooltipHtml([row("space_power", 1.2, T0)]) === "");
 }
 
+// --- Scenario: a buffer that is not a store is drawn as system water (R11 D12 G6)
+// `describe_setup` always publishes the buffer's volume and the pump-to-buffer
+// edge, and a plant with no buffer tank is modelled as 35 L of loop water
+// (`buffer.is_store` false). The box used to carry the tank title on every
+// install; it now names the modelled role wherever `is_store` is false, keeps
+// the caption the valve axis picks, and leaves a store install's text alone.
+// The matrix: store or not x mixing valve present or absent x wood, hot water
+// and lower zone each present or absent, plus the two-tank layout's title. A
+// store without a valve is unreachable (`buffer_is_store` needs a throttling
+// valve), so that arm is not drawn.
+{
+  const setupPage = (topo) => {
+    const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
+    states[DEFAULT_SPACE].attributes.setup_topology = topo;
+    const su = build(states);
+    su._onCardClick({});
+    su.dialog.page = "setup";
+    su._render();
+    return collect(su.shadowRoot).join("\n");
+  };
+  const rows = [];
+  for (const store of [true, false]) {
+    for (const valve of ["manual", "none"]) {
+      if (store && valve === "none") continue;
+      for (const wood of [true, false]) {
+        for (const dhw of [true, false]) {
+          for (const twoZone of [true, false]) {
+            rows.push({ store, valve, wood, dhw, twoZone, twoTank: false });
+          }
+        }
+      }
+    }
+  }
+  rows.push({ store: true, valve: "manual", wood: true, dhw: true,
+    twoZone: true, twoTank: true });
+  rows.push({ store: false, valve: "manual", wood: true, dhw: true,
+    twoZone: true, twoTank: true });
+  const failed = [];
+  for (const r of rows) {
+    const vol = r.store ? 750 : 35;
+    const edges = [["heat_pump", "buffer_tank"]];
+    if (r.valve !== "none") edges.push(["buffer_tank", "mixing_valve"]);
+    if (r.wood) edges.push(["wood_tank", "buffer_tank"]);
+    if (r.dhw) edges.push(["heat_pump", "dhw_tank"]);
+    const page = setupPage({
+      two_zone: r.twoZone, dhw: r.dhw, valve_mode: r.valve,
+      two_tank_modelled: r.twoTank,
+      buffer: { volume_l: vol, is_store: r.store, max_temp: 70 },
+      wood: r.wood ? { present: true, volume_l: 500 } : { present: false },
+      edges, slots: [],
+    });
+    const tankTitle = r.twoTank ? "Heat pump tank" : "Buffer tank";
+    const caption = r.valve === "none"
+      ? "no mixing valve: delivery is not throttled"
+      : r.store ? "stores up to 70 °C" : "too small to store";
+    const want = {
+      title: r.store
+        ? page.includes(`${tankTitle} (${vol} L)`)
+          && !page.includes("System water")
+        : page.includes(`System water (${vol} L)`)
+          && !/Buffer tank \(|Heat pump tank \(/.test(page),
+      // A caption wraps to the box's width: read it with the tags gone.
+      caption: page.replace(/<[^>]*>/g, " ").replace(/\s+/g, " ")
+        .includes(caption),
+      wood: page.includes("Wood furnace tank (500 L)") === r.wood,
+      dhw: page.includes("Hot water tank") === r.dhw,
+      lower: page.includes("Lower floor (slab)") === r.twoZone,
+    };
+    const bad = Object.keys(want).filter((k) => !want[k]);
+    if (bad.length) failed.push(`${JSON.stringify(r)}: ${bad.join(",")}`);
+  }
+  check(`every row of the buffer matrix draws its role (${rows.length} rows)`,
+    rows.length === 26 && failed.length === 0, failed.join("; "));
+}
+
+// --- Scenario: each zone box is typed from its configured emitter (R11 D12 P2-G4)
+// The zone boxes were typed by position, the upper (or the single-zone house)
+// a radiator circuit and the lower a slab, whatever the questionnaire said,
+// while the model derives its slab store from the answer. `describe_setup`
+// now publishes `zone_emitters`, each drawn zone's answer (the single-zone
+// house is modelled from the lower answer), and the card types the box and
+// names the lower floor from it. The matrix: one or two zones x each zone's
+// answer floor, radiators or not given. Null control: an answer not given
+// draws exactly what it drew before, the positional type and title.
+{
+  const setupPage = (topo) => {
+    const states = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
+    states[DEFAULT_SPACE].attributes.setup_topology = topo;
+    const su = build(states);
+    su._onCardClick({});
+    su.dialog.page = "setup";
+    su._render();
+    return collect(su.shadowRoot).join("\n");
+  };
+  // Each zone box is read by its accessible name, the box title and the
+  // type its disc draws ("House, underfloor slab circuit"), as a screen
+  // reader gets it.
+  const TYPE = { floor: "underfloor slab circuit", radiators: "radiator circuit" };
+  const named = (page, name) => page.includes(`<g><title>${name}</title>`);
+  const answers = ["floor", "radiators", "none"];
+  const rows = [];
+  for (const twoZone of [false, true]) {
+    for (const upper of twoZone ? answers : ["none"]) {
+      for (const lower of answers) rows.push({ twoZone, upper, lower });
+    }
+  }
+  const failed = [];
+  for (const r of rows) {
+    const em = (a) => (a === "none" ? null : a);
+    // The single-zone house is the upper place, drawn from the lower answer.
+    const zone_emitters = r.twoZone
+      ? { upper_zone: em(r.upper), lower_zone: em(r.lower) }
+      : { upper_zone: em(r.lower), lower_zone: null };
+    const page = setupPage({
+      two_zone: r.twoZone, dhw: false, valve_mode: "manual",
+      buffer: { volume_l: 750, is_store: true, max_temp: 70 },
+      wood: { present: false },
+      edges: [["heat_pump", "buffer_tank"]], slots: [],
+      zone_emitters,
+    });
+    const houseAnswer = r.twoZone ? r.upper : r.lower;
+    const upperName = `${r.twoZone ? "Upper floor" : "House"}, ` +
+      (TYPE[houseAnswer] || TYPE.radiators);
+    const lowerName = (r.lower === "radiators"
+      ? "Lower floor (radiators)" : "Lower floor (slab)") + ", " +
+      (TYPE[r.lower] || TYPE.floor);
+    const want = {
+      upper: named(page, upperName),
+      lower: r.twoZone ? named(page, lowerName) : !page.includes("Lower floor"),
+    };
+    const bad = Object.keys(want).filter((k) => !want[k]);
+    if (bad.length) failed.push(`${JSON.stringify(r)}: ${bad.join(",")} (want ${upperName}; ${lowerName})`);
+  }
+  check(`every row of the zone emitter matrix types its box (${rows.length} rows)`,
+    rows.length === 12 && failed.length === 0, failed.join("; "));
+
+  // Null control: a description with no `zone_emitters` at all (an older
+  // backend) draws the positional picture, byte-identical to one whose
+  // answers are not given.
+  const base = {
+    two_zone: true, dhw: false, valve_mode: "manual",
+    buffer: { volume_l: 750, is_store: true, max_temp: 70 },
+    wood: { present: false }, edges: [["heat_pump", "buffer_tank"]], slots: [],
+  };
+  check("a description without zone emitters draws the positional picture",
+    setupPage(base) ===
+      setupPage({ ...base, zone_emitters: { upper_zone: null, lower_zone: null } }));
+}
+
 // --- Scenario: the Outside box and the plan's real irradiance (T3b) --------
 // With no radiation sensor configured the plan still runs on Open-Meteo or
 // weather-derived irradiance every cycle; the setup diagram used to call
@@ -14671,6 +14820,75 @@ check("without an indoor reading the corner now label is absent",
   check("boost: every boost key is in en, sv and de",
     boostKeys.length >= 14 && ["sv", "de"].every((l) => boostKeys.every((k) => typeof tables[l][k] === "string")),
     boostKeys.join(","));
+
+  // The block row: a third panel under the boosts over both block switches,
+  // written through `set_boost` with channel "all" and block true.
+  const BLK_SPACE = "switch.heat_pump_optimizer_block_space";
+  const BLK_DHW = "switch.heat_pump_optimizer_block_dhw";
+  const idle = { state: "off", attributes: {} };
+  const blkOff = build(withBoost({ [BLK_SPACE]: idle, [BLK_DHW]: idle }));
+  check("block: the space block switch draws a third row of the pills 2, 4, 6 and 8 h",
+    JSON.stringify(rowsOf(blkOff)) === JSON.stringify(["block:off"])
+    && [...dump(blkOff).matchAll(/data-boost-minutes="(\d+)"/g)].map((m) => m[1]).join(",") === "120,240,360,480"
+    && />Block</.test(dump(blkOff)) && /Heating, cooling and hot water/.test(dump(blkOff)), JSON.stringify(rowsOf(blkOff)));
+  const blkUnder = build(withBoost({ [DHW_SW]: idle, [SPACE_SW]: idle, [BLK_SPACE]: idle }));
+  check("block: the row is drawn under the two boost rows, naming heating and cooling with no hot-water block",
+    JSON.stringify(rowsOf(blkUnder)) === JSON.stringify(["dhw:off", "space:off", "block:off"])
+    && /Heating and cooling/.test(dump(blkUnder)) && !/Heating, cooling and hot water/.test(dump(blkUnder)), JSON.stringify(rowsOf(blkUnder)));
+  check("block: no space block switch, no block row (null control)",
+    !/data-boost-row="block"/.test(dump(build(withBoost({ [BLK_DHW]: idle, [SPACE_SW]: idle })))));
+  check("block: show_boost false hides it", !/data-boost-row/.test(dump(build(withBoost({ [BLK_SPACE]: idle }), { show_boost: false }))));
+  {
+    const { c, calls } = wired(withBoost({ [BLK_SPACE]: idle, [BLK_DHW]: idle }));
+    click(c, '[data-boost-minutes="240"]');
+    check("block: the pressed pill reads starting", JSON.stringify(rowsOf(c)) === JSON.stringify(["block:starting"]));
+    await flush();
+    check("block: the 4 h pill sends set_boost channel all, block true, duration 240 and the entry_id",
+      calls.length === 1 && calls[0].service === "set_boost"
+      && JSON.stringify(calls[0].data) === JSON.stringify({ channel: "all", block: true, duration: 240, entry_id: "E1" }),
+      JSON.stringify(calls));
+    c.boostStrip.disconnect();
+  }
+  {
+    const { c, calls } = wired(withBoost({ [BLK_SPACE]: running(4, 60), [BLK_DHW]: running(2, 60) }));
+    const d = dump(c);
+    check("block: running shows the later end as a countdown with its bar",
+      /role="timer" data-boost-left="block">3 h left · until /.test(d) && /data-boost-bar="block" style="width:75\.0%"/.test(d),
+      d.match(/data-boost-left[^<]*/)?.[0]);
+    check("block: both switches on, no not-blocked line", !/is not blocked/.test(d));
+    click(c, '[data-boost-extend="block"]');
+    await flush();
+    click(c, '[data-boost-stop="block"]');
+    await flush();
+    check("block: +1 h sends extend 60 and Stop sends active false",
+      JSON.stringify(calls.map((x) => x.data)) === JSON.stringify([
+        { channel: "all", block: true, extend: 60, entry_id: "E1" },
+        { channel: "all", block: true, active: false, entry_id: "E1" }]), JSON.stringify(calls));
+    c.boostStrip.disconnect();
+  }
+  const blkCapped = build(withBoost({ [BLK_SPACE]: running(7.5, 10) }));
+  check("block: +1 h is disabled within an hour of the maximum", /data-boost-extend="block" disabled/.test(dump(blkCapped)));
+  blkCapped.boostStrip.disconnect();
+  {
+    const one = build(withBoost({ [BLK_SPACE]: { ...running(4, 60), attributes: { ...running(4, 60).attributes,
+      block_release: "frost floor", cooling_not_blocked: true } }, [BLK_DHW]: idle }));
+    const d = dump(one);
+    check("block: only heating blocked names hot water as not blocked", /Hot water is not blocked/.test(d) && !/Heating is not blocked/.test(d));
+    check("block: a block_release shows a held-off line", /class="boost-line">Held off: frost floor</.test(d));
+    check("block: cooling_not_blocked shows the cooling line",
+      /Cooling continues: no supply switch is configured/.test(d));
+    one.boostStrip.disconnect();
+    const dhwOnly = build(withBoost({ [BLK_SPACE]: idle, [BLK_DHW]: running(4, 60) }));
+    check("block: only hot water blocked names heating as not blocked",
+      /Heating is not blocked/.test(dump(dhwOnly)) && !/Held off|Cooling continues/.test(dump(dhwOnly)));
+    dhwOnly.boostStrip.disconnect();
+  }
+  {
+    const blockKeys = ["boost.block", "boost.block_sub", "boost.block_sub_nodhw", "boost.start_block",
+      "boost.free_dhw", "boost.free_space", "boost.held", "boost.cooling_continues"];
+    check("block: every new key is in en, sv and de",
+      ["en", "sv", "de"].every((l) => blockKeys.every((k) => typeof tables[l][k] === "string")), blockKeys.join(","));
+  }
 }
 
 console.log(fails ? `\n${fails} CARD CHECK(S) FAILED` : "\nALL CARD CHECKS PASSED");
diff --git a/tests/closure.py b/tests/closure.py
index 860ccb0a74..4f550a6a2e 100644
--- a/tests/closure.py
+++ b/tests/closure.py
@@ -650,6 +650,10 @@ INERT_EXCEPT = (
     # owed_unactioned's reader (the cap line, the design-review line), so that self-test reads it;
     # ci_predict's self-test-reads arm names it UNDER-SCOPED. Same route as owed_watch.py.
     "tools/audit/seat/owed_unactioned.py",
+    # R11-INSTR-head-readiness part E: the tick imports open_driver.py at load (`odrv`), so that
+    # self-test reads it; ci_predict's self-test-reads arm names it UNDER-SCOPED, at the merge base
+    # too. Same route as owed_watch.py.
+    "tools/audit/seat/open_driver.py",
     # ... and that self-test reads these three (pr_cap.py, budget_raise_gate.py,
     # app_approve.sh), which ci_predict's self-test-reads arm names UNDER-SCOPED.
     "tools/audit/seat/pr_cap.py",
diff --git a/tests/closures.json b/tests/closures.json
index 96fc96a78d..e958765253 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -171,6 +171,7 @@
   "tests/arch_score_head.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -331,6 +332,7 @@
   "tests/backtest.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/comfort_floor.py",
    "custom_components/heatpump_optimizer/const.py",
@@ -382,6 +384,7 @@
   "tests/block_duty.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -530,6 +533,7 @@
   "tests/boost_drift_replay.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -655,6 +659,7 @@
   "tests/boost_duration.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -792,6 +797,7 @@
    "VERSION",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -934,6 +940,7 @@
    "VERSION",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -1072,6 +1079,7 @@
   "tests/config_flow_steps.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -1237,6 +1245,7 @@
   "tests/cycle_lane.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -1361,6 +1370,7 @@
   "tests/debug_collect.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -1498,6 +1508,7 @@
   "tests/deployment_shape.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -1668,6 +1679,7 @@
    "blueprints/automation/notify_wood_cheaper_window.yaml",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -1982,6 +1994,7 @@
   "tests/edge.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/comfort_floor.py",
    "custom_components/heatpump_optimizer/const.py",
@@ -2087,6 +2100,7 @@
    "blueprints/automation/notify_wood_cheaper_window.yaml",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -2587,6 +2601,7 @@
    "tools/audit/seat/head_ready.py",
    "tools/audit/seat/ledger.py",
    "tools/audit/seat/merge_train.py",
+   "tools/audit/seat/open_driver.py",
    "tools/audit/seat/orchestrator_tick.py",
    "tools/audit/seat/owed_unactioned.py",
    "tools/audit/seat/owed_watch.py",
@@ -2666,6 +2681,7 @@
    "VERSION",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -2896,6 +2912,7 @@
    "blueprints/automation/notifications.yaml",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -3077,6 +3094,7 @@
   "tests/features_actuation.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -3206,6 +3224,7 @@
   "tests/features_inputs.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -3328,6 +3347,7 @@
   "tests/features_model.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -3473,6 +3493,7 @@
   "tests/features_plan.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -3555,7 +3576,9 @@
    "custom_components/heatpump_optimizer/rooms.py",
    "custom_components/heatpump_optimizer/running_signal.py",
    "custom_components/heatpump_optimizer/runs.py",
+   "custom_components/heatpump_optimizer/sensor.py",
    "custom_components/heatpump_optimizer/setpoint_check.py",
+   "custom_components/heatpump_optimizer/silent_mode.py",
    "custom_components/heatpump_optimizer/slab_seed.py",
    "custom_components/heatpump_optimizer/slot_drivers.py",
    "custom_components/heatpump_optimizer/snapshots.py",
@@ -3580,6 +3603,7 @@
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
    "tests/hastub/homeassistant/components/mqtt.py",
+   "tests/hastub/homeassistant/components/sensor.py",
    "tests/hastub/homeassistant/config_entries.py",
    "tests/hastub/homeassistant/const.py",
    "tests/hastub/homeassistant/core.py",
@@ -3591,6 +3615,7 @@
    "tests/hastub/homeassistant/helpers/device_registry.py",
    "tests/hastub/homeassistant/helpers/dispatcher.py",
    "tests/hastub/homeassistant/helpers/entity.py",
+   "tests/hastub/homeassistant/helpers/entity_platform.py",
    "tests/hastub/homeassistant/helpers/entity_registry.py",
    "tests/hastub/homeassistant/helpers/event.py",
    "tests/hastub/homeassistant/helpers/issue_registry.py",
@@ -3607,6 +3632,7 @@
   "tests/features_surface.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -3765,6 +3791,7 @@
   "tests/finite_boundary.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -3925,6 +3952,7 @@
    "VERSION",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -4156,6 +4184,7 @@
   "tests/guard_pins.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -4344,6 +4373,7 @@
    "VERSION",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -4770,6 +4800,7 @@
   "tests/manual_plan.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -4931,6 +4962,7 @@
   "tests/optimality.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/comfort_floor.py",
    "custom_components/heatpump_optimizer/const.py",
@@ -4982,6 +5014,7 @@
   "tests/plan_view.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -5111,6 +5144,7 @@
   "tests/solar_alignment.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -5234,6 +5268,7 @@
   "tests/stress.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/comfort_floor.py",
    "custom_components/heatpump_optimizer/const.py",
@@ -5290,6 +5325,7 @@
   "tests/structure.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -5410,6 +5446,7 @@
   "tests/typing_ruler.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -5530,6 +5567,7 @@
   "tests/validate.py": [
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/batchmath.py",
    "custom_components/heatpump_optimizer/comfort_floor.py",
    "custom_components/heatpump_optimizer/const.py",
@@ -5581,6 +5619,7 @@
    "blueprints/automation/notify_wood_cheaper_window.yaml",
    "custom_components/heatpump_optimizer/__init__.py",
    "custom_components/heatpump_optimizer/accuracy.py",
+   "custom_components/heatpump_optimizer/approach.py",
    "custom_components/heatpump_optimizer/arbiter_record.py",
    "custom_components/heatpump_optimizer/away.py",
    "custom_components/heatpump_optimizer/batchmath.py",
@@ -5743,7 +5782,6 @@
    "tools/audit/seat/merge_train.py",
    "tools/audit/seat/moved_paths.py",
    "tools/audit/seat/mutant_run.py",
-   "tools/audit/seat/open_driver.py",
    "tools/audit/seat/open_driver_selftest.py",
    "tools/audit/seat/orchestrator_tick.py",
    "tools/audit/seat/outside_intake.py",
@@ -5814,6 +5852,7 @@
   "tests/harness_headers.py": [
    "LICENSE",
    "dev/audit/harnesses/agreement_two_pr.mjs",
+   "dev/audit/harnesses/ancestry_tip_runs.py",
    "dev/audit/harnesses/archscore_layering_seam_census.py",
    "dev/audit/harnesses/archscore_shape_family_coverage.py",
    "dev/audit/harnesses/boost_duration_mutants.py",
@@ -5831,6 +5870,7 @@
    "dev/audit/harnesses/ci3885_light.py",
    "dev/audit/harnesses/ci3885_queue.py",
    "dev/audit/harnesses/ci3885_sampling.py",
+   "dev/audit/harnesses/ci_predict_import_roots.py",
    "dev/audit/harnesses/ci_script_seconds.py",
    "dev/audit/harnesses/claim_merge_census.py",
    "dev/audit/harnesses/claim_merge_mutants.py",
@@ -6206,6 +6246,7 @@
    "dev/audit/harnesses/ux5_idle_codes_sites.py",
    "dev/audit/harnesses/ux9_flow_unit_guard.py",
    "dev/audit/harnesses/vendor_text_census.py",
+   "dev/audit/harnesses/wood_hp_tank_level.py",
    "dev/audit/rounds/round10/D0/leads/tail_floor_own_bounds.py",
    "dev/audit/rounds/round10/D0/s1/race.py",
    "dev/audit/rounds/round10/D0/s2/ftol_race.py",
@@ -7519,7 +7560,7 @@
   },
   "tests/boost_duration.py": {
    "rc": 0,
-   "seconds": 0.9
+   "seconds": 7.1
   },
   "tests/card.mjs": {
    "rc": 0,
@@ -7579,11 +7620,11 @@
   },
   "tests/features_model.py": {
    "rc": 0,
-   "seconds": 3.6
+   "seconds": 6.1
   },
   "tests/features_plan.py": {
    "rc": 0,
-   "seconds": 158.4
+   "seconds": 162.6
   },
   "tests/features_surface.py": {
    "rc": 0,
@@ -7655,7 +7696,7 @@
   },
   "tests/validate.py": {
    "rc": 0,
-   "seconds": 21.5
+   "seconds": 70.0
   },
   "tests/wood_advisor.py": {
    "rc": 0,
diff --git a/tests/config_flow_steps.py b/tests/config_flow_steps.py
index 2a4d8d42a0..6251964fd2 100644
--- a/tests/config_flow_steps.py
+++ b/tests/config_flow_steps.py
@@ -4311,6 +4311,31 @@ async def residual_statement_branches():
         "entities_metering",
         {const.CONF_COMPRESSOR_FREQ_ENTITY: "number.freq", const.CONF_FREQ_CONTROL_MODE: "control", **SAVE_CLOSE},
     )
+    # R11-OWNER-FLOW-METER-HEAT (b): a flow sensor is measured heat only with
+    # both of the heat pump's water probes, so saving one without them is
+    # refused (``flow_meter.needs_probes``); with both stored it saves.
+    _probes = (const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY, const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)
+    _flow_save = {const.CONF_FLOW_METER_ENTITY: "sensor.flow", **SAVE_CLOSE}
+    refused_flow, refused_entry, _ = fresh_options({_probes[0]: "sensor.sup", _probes[1]: None})
+    await refused_flow.async_step_entities_metering(None)
+    refused = await submit(refused_flow, "entities_metering", _flow_save)
+    refused_options = dict(refused_entry.options)
+    flow, _, _ = fresh_options({_probes[0]: "sensor.sup", _probes[1]: "sensor.ret"})
+    await flow.async_step_entities_metering(None)
+    saved = await submit(flow, "entities_metering", _flow_save)
+    check(
+        "opt_entities_metering",
+        "error",
+        "a flow sensor without both heat-pump water probes is refused and saves nothing; "
+        "with both stored it saves (null control)",
+        shows(refused, "entities_metering")
+        and (refused.get("errors") or {}).get("base") == "flow_meter_needs_probes"
+        and const.CONF_FLOW_METER_ENTITY not in refused_options
+        and saved.get("type") == "create_entry"
+        and (saved.get("data") or {}).get(const.CONF_FLOW_METER_ENTITY) == "sensor.flow",
+        f"errors={refused.get('errors')} refused={refused_options!r} saved={str(saved)[:200]}",
+    )
+    await recover(refused_flow, "entities_metering", dict(SAVE_CLOSE))
     flow, entry, _ = fresh_options()
     await flow.async_step_entities_metering(None)
     result = await submit(
@@ -5972,6 +5997,11 @@ _NOOP_CONTEXT = {
     const.CONF_PEAK_TARIFF_HOURS: {const.CONF_PEAK_TARIFF_ENABLED: True},
     const.CONF_PV_PRODUCTION_ENTITY: {const.CONF_PV_ENABLED: True, const.CONF_PV_PEAK_KW: 5.0},
     const.CONF_AWAY_DHW_MIN_TEMP: {const.CONF_AWAY_PRESENCE_ENTITY: "input_boolean.away"},
+    # The flow sensor is read only with both of the heat pump's water probes.
+    const.CONF_FLOW_METER_ENTITY: {
+        const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.hp_supply",
+        const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hp_return",
+    },
     const.CONF_MIXING_VALVE_WRITE_TARGET_KIND: {
         const.CONF_MIXING_VALVE_MODE: "smart_write",
         const.CONF_MIXING_VALVE_WRITE_ENTITY: "number.valve",
@@ -6445,6 +6475,14 @@ async def untouched_option_pages_do_not_reload():
         const.CONF_DHW_ENABLED not in minimal
         and not config_flow.dhw_enabled_from_config(minimal)
     )
+    # A `_DYNAMIC` row (the building questionnaire) posts the keys its builder
+    # returns, each at the default it shows, so those keys are read from the
+    # builder rather than from the row's own empty key.
+    def _dynamic_keys(row):
+        if row.default is not config_flow._DYNAMIC:
+            return []
+        return [str(getattr(k, "schema", k)) for k in row.widget(minimal)]
+
     expected = [
         page.step for page in config_flow._OPTION_PAGES
         if any(
@@ -6454,6 +6492,10 @@ async def untouched_option_pages_do_not_reload():
                 no_dhw
                 and row.key in config_flow._DHW_PRESENCE_PAIR_DEFAULTS
             )
+            or any(
+                k in config_flow._ABSENT_IS_NOT_DEFAULT and k not in minimal
+                for k in _dynamic_keys(row)
+            )
             for row in config_flow._page_rows(page.step, minimal)
         )
     ]
diff --git a/tests/debug_collect.py b/tests/debug_collect.py
index a556fb864d..ea7ff42512 100644
--- a/tests/debug_collect.py
+++ b/tests/debug_collect.py
@@ -2186,6 +2186,8 @@ _PRECEDENCE_ROWS = [
      lambda r, k: r.read(k)),
     ("implausible", CONF_FLOW_METER_ENTITY, "-1", "kg/s",
      lambda r, k: r.read_flow_kg_s(k)),
+    ("no_flow", CONF_FLOW_METER_ENTITY, "0", "kg/s",
+     lambda r, k: r.read_flow_kg_s(k, min_kg_s=0.02)),
     ("unknown_unit", CONF_POWER_ENTITY, "2", "furlong",
      lambda r, k: r.read_power_kw(k)),
     ("unknown_value", CONF_OUTDOOR_TEMP_ENTITY, "banana", None,
diff --git a/tests/entities.py b/tests/entities.py
index 8d63b461af..a60c00dafb 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -5242,9 +5242,9 @@ _EC_RESIDUAL = {
                    "options at setup and written back through an options update; EntryConfig "
                    "does not declare it",
     "dhw_schedule.py": "day_overrides_enabled also judges the options form's answers",
-    "flow_meter.py": "read_heat_output_kw .gets the flow-meter key off the config mapping it "
-                     "is handed and passes that mapping to probe_install; EntryConfig does "
-                     "not declare the key",
+    "flow_meter.py": "read_heat_output_kw .gets the heat-counter and thermal-entity keys off "
+                     "the config mapping it is handed and passes that mapping to probe_install; "
+                     "EntryConfig does not declare the keys",
     "grid_fee.py": "GridFeeSchedule.from_config is parsed once per EntryConfig, cached on identity",
     "price_model.py": "pull_prices resolves the price source from the merged mapping each pull",
     # #2816 moved the questionnaire's own reads here from config_flow.py, which
@@ -7762,6 +7762,53 @@ R.check(
     f"stale floor={_stale_entity.extra_state_attributes.get('floor_c')!r} "
     f"unplanned floor={_unplanned_entity.extra_state_attributes.get('floor_c')!r}",
 )
+# A plan step covers [its label, the next label): at an instant equal to a
+# boundary the step STARTING there covers it, not the one ending there. The
+# clock is pinned to the second label, whose -3 °C step fires the cold damp
+# room; the step ending there forecasts +20 °C and would leave it quiet.
+# An exclusive start reads no covering step (no floor), an inclusive end reads
+# the +20 °C step's floor: each boundary of _plan_outdoor_now's interval.
+_edge_coord, _edge_entity = _breach_sensor(_breach_config, _breach_states)
+# Taken after the humidity reading is stamped: a clock frozen before that
+# stamp reads the reading as from the future, which publishes no floor.
+_edge_now = dt_util.utcnow()
+_edge_coord.data["space_plan"]["forecast"] = [
+    {"t": (_edge_now - timedelta(minutes=15)).isoformat(), "outdoor": 20.0},
+    {"t": _edge_now.isoformat(), "outdoor": -3.0},
+    {"t": (_edge_now + timedelta(minutes=15)).isoformat(), "outdoor": 20.0},
+]
+_edge_expected = _edge_coord._mold_floor_series(_np_breach.array([-3.0]))
+dt_util.freeze(_edge_now)
+try:
+    _edge_attrs = _edge_entity.extra_state_attributes
+    _edge_is_on = _edge_entity.is_on
+finally:
+    dt_util.freeze(None)
+R.check(
+    "at a step boundary the step starting there covers now, not the one ending",
+    _edge_expected is not None
+    and _edge_attrs["floor_c"] == round(float(_edge_expected[0]), 2)
+    and _edge_is_on,
+    f"floor={_edge_attrs.get('floor_c')!r} "
+    f"expected={None if _edge_expected is None else round(float(_edge_expected[0]), 2)!r} "
+    f"is_on={_edge_is_on}",
+)
+# The margin is inclusive: a shortfall exactly at the configured margin fires.
+# The margin is set to the cold damp room's own published shortfall, so the
+# comparison is the equality case and nothing else.
+_at_margin_config = {
+    **_breach_config,
+    const.CONF_MOLD_FLOOR_BREACH_MARGIN: _breach_attrs["shortfall_c"],
+}
+_at_margin_coord, _at_margin_entity = _breach_sensor(_at_margin_config, _breach_states)
+_at_margin_shortfall = _at_margin_entity.extra_state_attributes["shortfall_c"]
+R.check(
+    "a shortfall exactly at the configured margin fires the breach",
+    _at_margin_shortfall == _at_margin_entity._margin_c()
+    and _at_margin_entity.is_on,
+    f"shortfall={_at_margin_shortfall!r} margin={_at_margin_entity._margin_c()!r} "
+    f"is_on={_at_margin_entity.is_on}",
+)
 
 # The floor is taken at the forecast the SOLVE used, not at the thermometer:
 # a real solve under a -10 °C forecast with a stale outdoor thermometer last
diff --git a/tests/features.py b/tests/features.py
index b799d389c5..ae10697c5e 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -2241,45 +2241,44 @@ R.check(
 )
 
 
-# The wood arm: the level input ``hp_tank_temp`` is the useful floor of the
-# wood energy and the reference of the displacement, so it reads the best
-# level estimate (the seed), never None. Wood 70/60 degC (mean 65), outlet 55.
+# The wood arm (R11-D12-wood-hp-tank-probe, D12 G1): ``hp_tank_temp`` is a probe reading ok (combi: either probe of the
+# one store) or the two-tank model's plan state, else None ("zero when any needed sensor is missing"). Wood 70/60, outlet 55.
 def _r10bo_wood_expect(hp):
-    energy = (max(0.0, 65.0 - (hp + _r10bo_eh.WOOD_TANK_MIN_MARGIN))
-              * 1000.0 * _r10bo_eh.WATER_SPECIFIC_HEAT)
-    return round(energy, 6), round(min(1.0, max(0.0, (55.0 - hp) / (70.0 - hp))), 6)
-
-
-def _r10bo_wood(**kw):
-    _, _, _, coord = _r10bo_run(wood=True, **kw)
-    st = coord._external_heat.state
-    return (None if st.wood_energy_kwh is None else round(st.wood_energy_kwh, 6),
-            round(st.displacement, 6))
-
-
-_r10bo_wlv, _, _r10bo_wobs, _ = _r10bo_run(wood=True)
-_r10bo_w = _r10bo_wood()
-R.check(
-    "R10-BUFFER-OPENLOOP (wood_seed): with no buffer probe the wood reference "
-    "hp_tank_temp is the plan's seed, and wood energy and displacement follow it",
-    [o.hp_tank_temp for o in _r10bo_wobs] == [41.0, 43.0]
-    and _r10bo_w == _r10bo_wood_expect(43.0) != _r10bo_wood_expect(40.0),
-    "hp_tank_temp=%r outputs=%r expect(43)=%r expect(40)=%r"
-    % ([o.hp_tank_temp for o in _r10bo_wobs], _r10bo_w,
-       _r10bo_wood_expect(43.0), _r10bo_wood_expect(40.0)),
-)
-R.check(
-    "R10-BUFFER-OPENLOOP (wood_seed): a buffer probe wins and the wood outputs "
-    "follow the reading (null control)",
-    _r10bo_wood(probe=38.0) == _r10bo_wood_expect(38.0),
-    "outputs=%r expect=%r" % (_r10bo_wood(probe=38.0), _r10bo_wood_expect(38.0)),
-)
-R.check(
-    "R10-BUFFER-OPENLOOP (wood_seed): no seed and no reading keeps today's 40 degC "
-    "level, so wood energy and displacement stay on, as at base",
-    _r10bo_wood(trajectory=()) == _r10bo_wood_expect(40.0),
-    "outputs=%r expect=%r" % (_r10bo_wood(trajectory=()), _r10bo_wood_expect(40.0)),
-)
+    if hp is None:
+        return None, 0.0, 0.0
+    energy = max(0.0, 65.0 - (hp + _r10bo_eh.WOOD_TANK_MIN_MARGIN)) * 1000.0 * _r10bo_eh.WATER_SPECIFIC_HEAT
+    return round(energy, 6), round(min(1.0, max(0.0, (55.0 - hp) / (70.0 - hp))), 6), None
+
+
+def _r11wp(wood=True, **kw):
+    _, _, obs, coord = _r10bo_run(wood=wood, **kw)
+    st, p = coord._external_heat.state, getattr(coord, "_ctx", coord)._thermal_params
+    return ([o.hp_tank_temp for o in obs], (None if st.wood_energy_kwh is None else round(st.wood_energy_kwh, 6), round(
+        st.displacement, 6), 0.0 if st.free_heat_kw == 0.0 else None), p.two_tank_modelled, p.combi_tank_active)
+
+
+# The D12 matrix: every cell of two-tank x combi x buffer probe x hot-water probe x plan seed, 72 in all. A probe is unmapped,
+# reads (38.0 buffer, 47.0 hot water) or is "unavailable"; plan seeds 41.0, 43.0, the rig's valve and 500 L buffer. A quadrant's
+# literal is the expected hp_tank_temp per cell in that axis order: B the buffer reading, D the hot-water one, S the seed, - None.
+# The separate hot-water tank (non-combi, hot-water probe, no buffer probe) is the "------" quadrant's third and fourth cells.
+_r11wp_tt, _r11wp_cb = {"two_zone_mode": "on", "topology_layout": "two_tank_4way"}, {"dhw_combi_tank_enabled": True, "dhw_enabled": True}
+_r11wp_lv, _r11wp_ax = {"B": [38.0] * 2, "D": [47.0] * 2, "S": [41.0, 43.0], "-": [None] * 2}, (None, 38.0, "unavailable")
+_r11wp_grid = {(False, False): "------BBBBBB------", (False, True): "--DD--BBBBBB--DD--",
+               (True, False): "S-S-S-BBBBBBS-S-S-", (True, True): "S-DDS-BBBBBBS-DDS-"}
+_r11wp_cells = [(tt, cb, b, d, pl, code) for (tt, cb), codes in _r11wp_grid.items() for (b, d, pl), code in zip([
+    (b, d, pl) for b in _r11wp_ax for d in (None, 47.0, "unavailable") for pl in (True, False)], codes, strict=True)]
+_r11wp_bad = [(cell, got) for cell in _r11wp_cells if (got := _r11wp(probe=cell[2], dhw_probe=cell[3], extra={**(
+    _r11wp_tt if cell[0] else {}), **(_r11wp_cb if cell[1] else {})}, **({} if cell[4] else {"trajectory": ()}))) != (
+    _r11wp_lv[cell[5]], _r10bo_wood_expect(_r11wp_lv[cell[5]][-1]), cell[0], cell[1])]
+R.check("R11-D12-wood-hp-tank-probe: the wood reference hp_tank_temp is a probe reading or the two-tank model's plan state, else "
+        "None, and wood energy, displacement and free heat follow it (all 72 matrix cells)", len(_r11wp_cells) == 72 and not _r11wp_bad,
+        "cells=%d off=%r" % (len(_r11wp_cells), _r11wp_bad))
+_r11wp_off = {arm: _r11wp(**kw) for arm, kw in (
+    ("furnace_off", dict(extra={"wood_furnace_enabled": False})), ("no_wood_probes", dict(wood=False)),
+    ("detection_off", dict(extra={"external_heat_detection_enabled": False})), ("furnace_off_probe", dict(probe=38.0, extra={"wood_furnace_enabled": False})))}
+R.check("R11-D12-wood-hp-tank-probe: a gated-off detector hands the solve no free heat whatever the level, and an install with no wood probes publishes no wood energy",
+        all(out[1:] == (0.0, 0.0) for _hp, out, *_ in _r11wp_off.values()) and _r11wp_off["furnace_off"][0] == [None] * 2 and _r11wp_off[
+            "no_wood_probes"][1][0] is None and _r11wp_off["furnace_off_probe"][1][0] == _r10bo_wood_expect(38.0)[0], "off arms=%r" % (_r11wp_off,))
 
 # --- R10-DEMAND-OVERBOOK (#2499): the slab advances by the heat delivered ----
 R.section("R10-DEMAND-OVERBOOK: the unsensed slab advances by metered heat (#2499)")
@@ -4983,7 +4982,7 @@ R.check(
     and _block_space_action["power_normalized"] == 0.0
     and _block_space_action["heat_pump_on"] is True
     and _block_space_action["dhw_power"] == 0.4
-    and set(_block_space_action) == set(_block_base),
+    and _block_space_action["space_reason"] == "block" and set(_block_space_action) == set(_block_base) | {"space_reason"},
     str(_block_space_action),
 )
 R.check(
@@ -4992,7 +4991,7 @@ R.check(
     and _block_dhw_action["dhw_heating_active"] is False
     and _block_dhw_action["power"] == 1.2
     and _block_dhw_action["heat_pump_on"] is True
-    and set(_block_dhw_action) == set(_block_base),
+    and _block_dhw_action["dhw_reason"] == "block" and set(_block_dhw_action) == set(_block_base) | {"dhw_reason"},
     str(_block_dhw_action),
 )
 _block_excl = boost_mod.BoostState()
@@ -5229,13 +5228,12 @@ _block_why = _block_switch.BlockDhwSwitch(
     _block_why_coord, SimpleNamespace(entry_id="block-why"),
 )
 _r9f13_aio.run(boost_mod.set_block(_block_why_coord, "dhw", True, refresh=False))
+boost_mod.hold_off(boost_mod.held_for(_block_why_coord), lambda ch, resume=False: boost_mod.RELEASE_LEGIONELLA, _block_noon)
 R.check(
-    "a due cycle refuses the block press and the switch says why",
-    not _block_why.is_on
-    and "dhw" not in boost_mod.held_for(_block_why_coord).blocked
-    and _block_why.extra_state_attributes == {
-        "block_release": boost_mod.RELEASE_LEGIONELLA,
-    },
+    "a due cycle holds the block press off (kept, R-B) and the switch says why",
+    _block_why.is_on
+    and "dhw" in boost_mod.held_for(_block_why_coord).blocked
+    and _block_why.extra_state_attributes.get("block_release") == boost_mod.RELEASE_LEGIONELLA,
     f"on={_block_why.is_on} attrs={_block_why.extra_state_attributes}",
 )
 
@@ -35003,6 +35001,7 @@ class _Split:
         self._measured_power = measured
         self._immersion_active = False
         self._pump_signals = signals
+        self._accuracy = AccuracyTracker()  # R11-OUTSIDE-START-APPROACH: the tracking gate reads its draw window
 
 
 _sp_blind = _Split(PumpSignals())
@@ -42775,8 +42774,7 @@ _ET_KEYS = {
     "simulate_plan_invalid_windows": {"error", "windows"},
     "simulate_plan_failed": {"error", "entry_ids"},
     "diagnose_interval_failed": {"error", "entry_ids"},
-    "restore_learned_snapshot_no_snapshot": {"entry_ids"},
-    "restore_learned_snapshot_no_refit": {"entry_ids"},
+    "restore_learned_snapshot_no_snapshot": {"entry_ids"}, "restore_learned_snapshot_no_refit": {"entry_ids"},
     "set_thermal_params_invalid_dhw_windows": {"error", "windows"},
     "set_temperature_comfort_band_violation": {"violations"},
     # #1546: the coordinator's UpdateFailed raises, through _raise_update_failed.
@@ -42790,6 +42788,7 @@ _ET_KEYS = {
     "debug_collect_inactive": {"entry_id"},
     # R10-FACTORY-RESET: an unload Home Assistant refuses.
     "factory_reset_not_applied": {"entry_id"},
+    "boost_all_needs_block": set(), "block_length_needs_all": {"channel"},  # R11-OWNER-HEAT-BLOCK
 }
 
 
@@ -66578,15 +66577,16 @@ _pa_run(_pa_blk_both, 1)
 _pa_blk_stale = _PaCoord(_PA_TUYA, duties="ss")
 _pa_blk_stale.stale = True
 boost_mod.held_for(_pa_blk_stale).set("space", True, _PA_T0, block=True)
+boost_mod.held_for(_pa_blk_stale).held_off["space"] = (boost_mod.RELEASE_STALE, _PA_T0)  # boost.apply's verdict
 _pa_run(_pa_blk_stale, 1)
 R.check(
     "a block drops that duty: a space step goes idle, a both step keeps heating, "
-    "and a stale plan releases the block onto the baseline",
+    "and a stale plan holds the block off onto the baseline",
     all(w[0] != "select" for w in _pa_blk_space.writes())
     and ("select", "select_option", "Heating") in _pa_blk_both.writes()
     and ("select", "select_option", "DHW (Hot Water)") not in _pa_blk_both.writes()
     and ("select", "select_option", "Heating + DHW") in _pa_blk_stale.writes()
-    and "space" not in boost_mod.held_for(_pa_blk_stale).blocked
+    and "space" in boost_mod.held_for(_pa_blk_stale).blocked
     and all(w[1] != "turn_off" for w in _pa_blk_space.writes()),
     f"{_pa_blk_space.writes()} / {_pa_blk_both.writes()} / {_pa_blk_stale.writes()}",
 )
@@ -83360,7 +83360,7 @@ def _wrr_folded(command, experiment_s=None):
     """A fresh store after one running 3.0 kW space interval held at ``command``."""
     d = _dr.DrawRange()
     _dr.fold(d, 3.0, (5.0, 0.0), _dr_params(1.5, 5.5), frozen=False, distorted=False,
-             defrost=False, command=command, experiment_s=experiment_s)
+             defrost=False, command=command, span=None if experiment_s is None else _dr.Span(experiment_s, experiment_s, experiment=True))
     return d
 
 
@@ -83814,13 +83814,6 @@ R.check(
         for bad in ("unavailable", "unknown", "-3.0", "nan")
     ),
 )
-R.check(
-    "a power or a frequency signal keeps the estimate off (the signal outranks the flow meter)",
-    _fm.read_heat_output_kw(*_fm_reader({_fb_const.CONF_POWER_ENTITY: "sensor.p"}, "15.0")) is None
-    and _fm.read_heat_output_kw(
-        *_fm_reader({_fb_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}, "15.0")
-    ) is None,
-)
 _fm_unset = _fm_reader({}, "15.0")
 _fm_unset[1].pop(_fb_const.CONF_FLOW_METER_ENTITY)
 R.check(
@@ -84332,8 +84325,6 @@ R.check(
 # breaking the replay.
 _FM_ARMS = (
     # label, extra config, planted meter, plant kwargs, commanded action
-    ("a power entity", {_fb_const.CONF_POWER_ENTITY: "sensor.hp_power"}, 2.0, {}, None),
-    ("a frequency sensor", {_fb_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}, None, {}, None),
     ("stale (45 min against the key's 30)", {}, None, {"age_min": 45}, None),
     ("negative (-3.0 L/min)", {}, None, {"flow": "-3.0"}, None),
     ("unreadable (unavailable)", {}, None, {"flow": "unavailable"}, None),
@@ -84351,18 +84342,22 @@ for _fm_label, _fm_cfg, _fm_meter, _fm_plant_kw, _fm_action in _FM_ARMS:
         action=_fm_action,
         **_fm_plant_kw,
     )
+# A power entity or a frequency sensor no longer outranks the flow meter
+# (R11-OWNER-FLOW-METER-HEAT): both reach the learner, as the null controls do.
+_fm_beside = [_fm_replay(_HOUSE_LEARNER, config={k: "sensor.x"}, meter=m)[0] for k, m in (
+    (_fb_const.CONF_POWER_ENTITY, 2.0), (_fb_const.CONF_COMPRESSOR_FREQ_SENSOR, None))]
 # Each refusal's own null control: the same fixture with the one refused thing
 # put right does reach the replay, so a learner that refused everything could
-# not pass the seven above.
+# not pass the six above.
 _fm_fresh_seen, _fm_fresh = _fm_replay(_HOUSE_LEARNER, age_min=20)
 _fm_space_seen, _fm_space = _fm_replay(
     _HOUSE_LEARNER, action={"power": 2.0, "dhw_power": 0.0}
 )
 R.check(
-    "an outranked, stale, negative, unreadable, unknown-unit, hot-water or "
+    "a stale, negative, unreadable, unknown-unit, hot-water or "
     "nothing-commanded interval reaches no learner input (null controls: "
-    "20 min old, and the same interval with the hot water at zero, both "
-    "reach one)",
+    "20 min old, the hot water at zero, a power entity and a frequency "
+    "sensor all reach one)",
     all(
         seen["kwargs"].get("measured_heat_kw") is None
         and coord._t2_escaped is None
@@ -84371,8 +84366,8 @@ R.check(
     )
     and _fm_fresh_seen["kwargs"].get("measured_heat_kw") is not None
     and abs(_fm_fresh_seen["kwargs"]["measured_heat_kw"] - _FM_LEARN_KW) < 1e-9
-    and _fm_space_seen["kwargs"].get("measured_heat_kw") is not None
-    and abs(_fm_space_seen["kwargs"]["measured_heat_kw"] - _FM_LEARN_KW) < 1e-9,
+    and all(abs((seen["kwargs"].get("measured_heat_kw") or 0.0) - _FM_LEARN_KW) < 1e-9
+            for seen in (_fm_space_seen, *_fm_beside)),
     f"{ {k: v[0]['kwargs'].get('measured_heat_kw') for k, v in _fm_refusals.items()} } "
     f"samples {[v[1]._house_heat_loss_samples for v in _fm_refusals.values()]} "
     f"fresh {_fm_fresh_seen['kwargs'].get('measured_heat_kw')!r} space-only "
@@ -87703,14 +87698,16 @@ R.check(
 )
 
 # The interval learners. The unmetered-power freeze (#1955 c) lifts for an
-# interval a heat meter measured, and only for it: every other reason, an
-# interval without a reading and a flow-meter figure all keep it.
+# interval a heat meter (or a flow meter with both probes, n2) measured, and only
+# for it. Every other reason, no reading, and a flow meter one probe short keep it.
 _tp_heat_cfg = {_TP_KEY: "sensor.heat"}
+_tp_flow_short = {k: v for k, v in _FM_FLOW_CFG.items() if k != _fb_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY}
 R.check(
     "the unmetered freeze lifts only for a heat-metered interval with a reading",
     _tp_replay_freeze(_PP_FREEZE, _tp_heat_cfg, 4.2) is None
     and _tp_replay_freeze(_PP_FREEZE, _tp_heat_cfg, None) == _PP_FREEZE
-    and _tp_replay_freeze(_PP_FREEZE, _FM_FLOW_CFG, 4.2) == _PP_FREEZE
+    and _tp_replay_freeze(_PP_FREEZE, _FM_FLOW_CFG, 4.2) is None
+    and _tp_replay_freeze(_PP_FREEZE, _tp_flow_short, 4.2) == _PP_FREEZE
     and _tp_replay_freeze("ventilation", _tp_heat_cfg, 4.2) == "ventilation"
     and _tp_replay_freeze(None, _tp_heat_cfg, 4.2) is None,
 )
@@ -87743,8 +87740,8 @@ _tp_unk_seen, _tp_unk = _tp_replay(_HOUSE_LEARNER, config=_PP_UNMETERED, heat_st
 _fm_un_seen, _fm_un = _fm_replay(_HOUSE_LEARNER, config=_PP_UNMETERED)
 R.check(
     "on an unmetered switch-plus-setpoint install both interval learners replay "
-    "the measured heat (null controls: an unreadable heat meter freezes, and "
-    "the flow meter keeps today's freeze)",
+    "the measured heat, and so does a flow meter's (n2; null control: an "
+    "unreadable heat meter freezes)",
     _tp_un._t2_escaped is None
     and _tp_un._house_heat_loss_samples == 1
     and abs((_tp_un_seen["kwargs"].get("measured_heat_kw") or 0.0) - 4.2) < 1e-9
@@ -87752,8 +87749,8 @@ R.check(
     and abs((_tp_un_lf_seen["kwargs"].get("measured_heat_kw") or 0.0) - 4.2) < 1e-9
     and _tp_unk._house_heat_loss_samples == 0
     and _tp_unk._learner_freezes.last is not None
-    and _fm_un._house_heat_loss_samples == 0
-    and _fm_un._learner_freezes.last == _PP_FREEZE,
+    and _fm_un._house_heat_loss_samples == 1
+    and _fm_un._learner_freezes.last is None,
     f"house {_tp_un_seen['kwargs'].get('measured_heat_kw')!r} samples "
     f"{_tp_un._house_heat_loss_samples}; lower "
     f"{_tp_un_lf_seen['kwargs'].get('measured_heat_kw')!r}; unreadable "
@@ -89780,8 +89777,9 @@ R.check(
 
 # The earned basis. A thermal-power install's first replay of a measured heat
 # earns ``measured_heat``: the void path resets the scale before that fold, the
-# basis is saved, and a later fold does not void again. Null controls: the
-# same interval with no heat reading, and a flow-meter install, keep theirs.
+# basis is saved, and a later fold does not void again. A flow meter with both
+# probes earns it alike (n2). Null controls: the same interval with no heat
+# reading, and a flow meter one probe short, keep theirs.
 def _he_earn(config, heat_state="4200", scale=1.4, runs=2, flow=False):
     out = []
     dt_util.freeze(NOW)
@@ -89810,17 +89808,19 @@ def _he_earn(config, heat_state="4200", scale=1.4, runs=2, flow=False):
 _he_earned, _he_earned_c = _he_earn({_TP_KEY: "sensor.heat"})
 _he_unread_e, _ = _he_earn({_TP_KEY: "sensor.heat"}, heat_state="unavailable")
 _he_flow_e, _ = _he_earn(dict(_FM_FLOW_CFG), flow=True)
+_he_short_e, _ = _he_earn(dict(_tp_flow_short), flow=True)
 R.check(
     "the first fold that replays a measured heat earns the measured_heat basis, "
     "voiding the earlier fit first; the next fold keeps it (null controls: no "
-    "heat reading and a flow-meter estimate keep their basis and scale)",
+    "heat reading and a flow meter one probe short keep their basis and scale)",
     _he_earned[0][3] == "measured_heat" and _he_earned[1][3] == "measured_heat"
     and _he_earned[0][2] == 1 and _he_earned[1][2] == 2
     and abs(_he_earned[0][1] - 1.0) < 0.2 and abs(_he_earned[1][1] - _he_earned[0][1]) < 0.2
     and all(row[:3] == (1.4, 1.4, 25) and row[3] == "commanded" for row in _he_unread_e)
-    and _he_flow_e[0][2] == 26 and abs(_he_flow_e[0][1] - 1.4) < 0.2
-    and all(row[3] == "commanded" for row in _he_flow_e),
-    f"earned {_he_earned}; unreadable {_he_unread_e}; flow {_he_flow_e}",
+    and [row[2:] for row in _he_flow_e] == [(1, "measured_heat"), (2, "measured_heat")]
+    and _he_short_e[0][2] == 26 and abs(_he_short_e[0][1] - 1.4) < 0.2
+    and all(row[3] == "commanded" for row in _he_short_e),
+    f"earned {_he_earned}; unreadable {_he_unread_e}; flow {_he_flow_e}; short {_he_short_e}",
 )
 _he_saved_payload = _he_earned_c._thermal_learning_payload()
 _he_restored = _t2_house(**{_TP_KEY: "sensor.heat"})
@@ -91341,7 +91341,7 @@ def _sh_both(cold):
 
 
 _sh_boost_mod = importlib.import_module(_sa_pa.__package__ + ".boost")
-_sh_boost = lambda ch: SimpleNamespace(active=lambda c, _n: c == ch)  # noqa: E731
+_sh_boost = lambda ch: SimpleNamespace(active=lambda c, _n: c == ch, full_block=lambda _n=None: False)  # noqa: E731
 for _ms_name, _ms_got, _ms_want in (
     ("economy is a plan mode: an OFF three minutes into a run is held", _sh_at(12, False, 9, "on", mode="economy"), (None, True)),
     ("a fixed mode (comfort) passes an OFF three minutes into a run", _sh_at(12, False, 9, "on", mode="comfort"), (False, False)),
@@ -93967,7 +93967,7 @@ def _cp_params(lo=1.0, hi=5.0):
 
 def _cp_fold(d, drawn, command, experiment_s, split=(5.0, 0.0), hi=5.0):
     _cp_dr.fold(d, drawn, split, _cp_params(hi=hi), frozen=False, distorted=False,
-                defrost=False, command=command, experiment_s=experiment_s)
+                defrost=False, command=command, span=None if experiment_s is None else _cp_dr.Span(experiment_s, experiment_s, experiment=True))
 
 
 def _cp_store(values, newest_s=_CP_NOW):
@@ -94389,7 +94389,7 @@ def _cp_pump(house, nights, late=False, noise=0.02, seed=3):
                 drawn = (3.0 if pending["command"] is _CP_CEIL else 1.5) * (1.0 + noise * rng.standard_normal())
                 _cp_dr.fold(store, drawn, (pending["power"], 0.0), _cp_params(), frozen=False,
                             distorted=False, defrost=False, command=pending["command"],
-                            experiment_s=pending["when"] if key == "system_identification" else None)
+                            span=_cp_dr.Span(pending["when"], pending["when"], experiment=True) if key == "system_identification" else None)
             pending = {"mode": mode, "power": power, "when": now.timestamp(),
                        "command": _CP_CEIL if power >= 5.0 else _CP_MID}
             prev_mode = mode
@@ -99748,16 +99748,8 @@ R.check(
 # plan the true objective scores above the one that kept it. Such a solve
 # therefore descends twice, with the switch operand and as a solve that
 # prices no stop would, and the true objective judges the candidates of both.
-# Two duty-cycle days, one where each descent supplies the plan that ships.
-# Each is the duty-cycle solve at price phase 30 that
-# dev/audit/harnesses/r11_honest_starts_runs.py's descents mode runs, at an
-# outdoor mean of 1.0 (mild) and -1.0 (cold), both and each descent alone
-# (design verdict r2). The scores are of one
-# non-convex solve per arm (``fixer.md`` step 15). So each day is one whose
-# shipping arm stands apart, by the 0.01 the checks ask for, in each of four
-# kernel classes measured. They are OPENBLAS_CORETYPE unset with numpy's own
-# dispatch, Haswell without AVX-512, and Sandybridge and Nehalem without AVX,
-# numpy narrowed to match by NPY_DISABLE_CPU_FEATURES.
+# That it ships the lower of the two is pinned at the commit stage, in
+# tests/features_plan.py's R11-OUTSIDE-HONEST-DHW-RUNS span.
 _dsp_real_plans, _dsp_real_term = _dsp_om._relaxed_plans, _dsp_om._switch_cost_fn
 _dsp_descents = []
 
@@ -99783,77 +99775,15 @@ def _dsp_arm(arm, **kw):
         _dsp_om._relaxed_plans, _dsp_om._switch_cost_fn = _dsp_real_plans, _dsp_real_term
 
 
-_dsp_days = {
-    day: {arm: _dsp_arm(arm, **kw) for arm in ("both", "operand", "unpriced", "no operand")}
-    # Both days moved with R11-OUTSIDE-HONEST-DHW-RUNS. With the hot water
-    # committed as runs both descents ship one plan at -4 degC. At 2 degC
-    # the operand's descent alone comes within 0.01 of the shipped plan once
-    # numpy's dispatch has no AVX.
-    for day, kw in (("mild", {"out_mean": 1.0}), ("cold", {"out_mean": -1.0}))
-}
-# What the commit stage guarantees is read where it decides: each commit call
-# scores the committed form of every relaxed plan (one per descent) on the
-# true objective, start term included, and ships the lowest. The solve's final
-# objective is not that score: stages after the commit move it. So which arm
-# alone ships the lower final objective is a property of one non-convex solve
-# per arm, and it moved with the CPU class (``fixer.md`` step 15). With hot
-# water committed as runs, the 2 degC day's operand arm alone scored under both
-# descents on one CI runner class and on arm64, and above them on another.
-# The 1 degC day chosen over four x86 kernel classes failed on arm64.
-_dsp_real_best, _dsp_real_commit = _dsp_om._best_runs, _dsp_om._commit_runs
-
-
-def _dsp_commit_calls(**kw):
-    """Per commit call of one priced duty-cycle solve with both descents:
-    each descent's committed (score, plan) and the plan that shipped."""
-    calls = []
-
-    def best(*args):
-        out = _dsp_real_best(*args)
-        calls[-1][0].append((float(out[0]), np.array(out[1], float)))
-        return out
-
-    def commit(*args, **kwargs):
-        calls.append(([], None))
-        out = _dsp_real_commit(*args, **kwargs)
-        calls[-1] = (calls[-1][0], np.array(out[0], float))
-        return out
-
-    _dsp_om._best_runs, _dsp_om._commit_runs = best, commit
-    try:
-        _dsp_solve(_DSP_PAIR, _DSP_OFF, **kw)
-    finally:
-        _dsp_om._best_runs, _dsp_om._commit_runs = _dsp_real_best, _dsp_real_commit
-    return calls
-
-
-_dsp_stage = {day: _dsp_commit_calls(**kw) for day, kw in (("mild", {}), ("cold", {"out_mean": -1.0}))}
-_dsp_stage_calls = [c for calls in _dsp_stage.values() for c in calls]
-_dsp_stage_scores = [[round(c[0], 6) for c in cands] for cands, _ in _dsp_stage_calls]
-R.check(
-    "a solve that prices a stop commits both descents and ships the lower: on the "
-    "duty-cycle days at 2 and -1 degC every commit call scores one committed plan per "
-    "descent and ships the one that scores lowest",
-    bool(_dsp_stage_calls)
-    and all(
-        len(cands) == 2 and shipped is not None
-        and np.array_equal(shipped, min(cands, key=lambda c: c[0])[1])
-        for cands, shipped in _dsp_stage_calls
-    ),
-    f"{_dsp_stage_scores}",
-)
-R.check(
-    "and the choice is live: on some commit call the unpriced descent's committed plan "
-    "scores below the operand's, so shipping the first descent's plan would ship the higher",
-    any(len(cands) == 2 and cands[1][0] < cands[0][0] - 1e-9 for cands, _ in _dsp_stage_calls),
-    f"{_dsp_stage_scores}",
-)
+# The cold day is -1 degC since R11-OUTSIDE-HONEST-DHW-RUNS: with the hot water
+# committed as runs both descents ship one plan at -4 degC.
+_dsp_cold = {arm: _dsp_arm(arm, out_mean=-1.0) for arm in ("both", "no operand")}
 R.check(
     "the relaxed descent still leaves a priced switch: with the switch operand "
     "taken out of the relaxed closure the cold day's plan scores higher on the "
     "true objective",
-    _dsp_days["cold"]["both"] < _dsp_days["cold"]["no operand"] - 0.01,
-    f"{_dsp_days['cold']}",
+    _dsp_cold["both"] < _dsp_cold["no operand"] - 0.01,
+    f"{_dsp_cold}",
 )
 _dsp_descents.clear()
 _dsp_real_min = _dsp_om._multi_start_minimize
@@ -102175,7 +102105,7 @@ R.check(
     and _mf_set_attrs == _mf_cfg_attrs
     and _mf_min_attrs == {
         "pump_min_power": {"configured_min_kw": 0.53, "planned_min_kw": 1.1,
-                           "learned_min_kw": 1.1, "samples": 0},
+                           "learned_min_kw": 1.1, "samples": 0, "approach_kwh": None},
         "pump_min_power_source": "metered", "pump_min_power_reason": "measured"}
     and _mf_sensor._pump_min_power(_mf_within.as_dict())["pump_min_power"]["samples"]
     == _mf_within.min_samples != _mf_within.samples
@@ -105724,7 +105654,7 @@ def _cf_fold(drawn, floor_kw=None):
     frozen = _lf.reason(_lf.Facts(), (), _LF_K.CEILING,
                         _lf.Evidence(at_running_floor=_cf_dr.at_running_floor(d, drawn))) is not None
     _cf_dr.fold(d, drawn, (6.0, 0.0), _CF_P, frozen=False, distorted=False, defrost=False,
-                command=_CF_CEIL, experiment_s=1.0e9, ceiling_frozen=frozen)
+                command=_CF_CEIL, span=_cf_dr.Span(1.0e9, 1.0e9, experiment=True), ceiling_frozen=frozen)
     return frozen, len(d.ceiling), len(d.samples) - window
 
 
diff --git a/tests/features_actuation.py b/tests/features_actuation.py
index 461a143659..5195fae946 100644
--- a/tests/features_actuation.py
+++ b/tests/features_actuation.py
@@ -47,6 +47,11 @@ from plants import (  # the shared fixture plants, not local copies
     _mr_plain,
     _MR_T0,
     _MrParams,
+    _PA_T0,
+    _PA_TUYA,
+    _pa_run,
+    _pa_settled,
+    _PaCoord,
 )
 
 from heatpump_optimizer import boost as _ca_boost
@@ -1352,7 +1357,7 @@ def _sw_fold(draw, drawn, command, experiment=True, *, sweep_pass=True, split=(2
         _mr_dr.note_pass(draw, _mr_pass(0, origin="sweep"))
     kw = {"frozen": False, "distorted": False, "defrost": False, **flags}
     _mr_dr.fold(draw, drawn, split, _MrParams(), command=command,
-                experiment_s=_SW_S0 if experiment else None, **kw)
+                span=_mr_dr.Span(_SW_S0, _SW_S0, experiment=True) if experiment else None, **kw)
     return len(draw.samples), len(draw.idle), [c[2] for c in draw.ceiling]
 
 
@@ -1365,6 +1370,51 @@ R.check(
     and _sw_fold(_mr_dr.DrawRange(), 3.2, _SW_CEIL) == (0, 0, ["sweep"])
     and _sw_fold(_mr_dr.DrawRange(), 0.3, _SW_GATE, split=(0.0, 0.0)) == (0, 0, []),
 )
+
+
+def _sw_approach(sweep_pass):
+    """A store whose approach learned three runs from off at 1.2 kW over a
+    0.5 kW ask, then one more entry whose first interval holds the band top:
+    a sweep's (``sweep_pass``) or the plan's own. Returns the entry bin's
+    sample count after it and the ceiling rows' sources."""
+    d, t = _mr_dr.DrawRange(), _SW_S0
+    for ask, drawn in [(0.0, 0.05)] * 2 + ([(0.5, 1.2)] * 3 + [(0.0, 0.05)] * 2) * 3:
+        _mr_dr.fold(d, drawn, (ask, 0.0), _MrParams(), frozen=False, distorted=False, defrost=False,
+                    span=_mr_dr.Span(t, t + 300.0))
+        t += 300.0
+    before = len(d.approach.entry[0])
+    if sweep_pass:
+        _mr_dr.note_pass(d, _mr_pass(0, origin="sweep"))
+    _mr_dr.fold(d, 3.9, (0.5, 0.0), _MrParams(), command=_SW_CEIL, frozen=False, distorted=False,
+                defrost=False, span=_mr_dr.Span(t, t + 300.0, experiment=True))
+    return before, len(d.approach.entry[0]), [c[2] for c in d.ceiling]
+
+
+R.check(
+    "a sweep's interval is no approach sample (draw_range.fold): at an entry the learned "
+    "approach covers, the sweep's band-top draw leaves the entry bin as it was and is "
+    "still its ceiling row; the plan's own interval there is a sample (the control)",
+    _sw_approach(True) == (3, 3, ["sweep"]) and _sw_approach(False) == (3, 4, []),
+)
+
+
+def _sw_after_charge(charged):
+    """Window samples after a sweep pass whose interval charged hot water
+    (``charged``) or ran space, then one plan interval running space."""
+    d = _mr_dr.DrawRange()
+    _mr_dr.note_pass(d, _mr_pass(0, origin="sweep"))
+    for k, split in enumerate([(0.0, 2.0) if charged else (2.0, 0.0), (2.0, 0.0)]):
+        _mr_dr.fold(d, 2.0, split, _MrParams(), command=_SW_MID, frozen=False, distorted=False, defrost=False,
+                    span=_mr_dr.Span(_SW_S0 + 300.0 * k, _SW_S0 + 300.0 * (k + 1), charged=charged and k == 0))
+    return len(d.samples)
+
+
+R.check(
+    "a sweep's mark ends with its interval (draw_range.fold commits the map rows before a "
+    "hot-water interval returns): the plan's next space interval is a window sample after "
+    "the sweep's charge as after its space interval",
+    _sw_after_charge(True) == 1 and _sw_after_charge(False) == 1,
+)
 R.check(
     "null: the same three intervals with no sweep pass in them route as before -- "
     "the window, a ceiling row marked probe, an idle reading",
@@ -1511,7 +1561,7 @@ def _sw_night(sweep=True, levels=None, tank=None):
             before = len(coord.draw.ceiling)
             _mr_dr.fold(coord.draw, round(pump.kw(), 3), (pending["kw"], 0.0), coord._thermal_params,
                         frozen=False, distorted=False, defrost=False, command=pending["cmd"],
-                        experiment_s=pending["when"] if pending["sid"] else None)
+                        span=_mr_dr.Span(pending["when"], pending["when"], experiment=True) if pending["sid"] else None)
             taken += [round(pump.kw(), 3)] * (len(coord.draw.ceiling) - before)
         why = _sw_sid.sweep_hold_reason(s, lambda: _mr_pa.sweep_band_k(coord.arbiter_inputs()))
         assert why is None, why
@@ -1927,4 +1977,65 @@ R.check(
 )
 
 
+R.section("R11-MUTPIN-pump-arbiter: the arbiter's boundaries -- the echo window, the set-point tolerance, the lease's warm room")
+
+
+# The echo window is half-open, as _edited reads it: a differing reading at
+# exactly ECHO_GRACE_S after the write is past it and written back; one a
+# second earlier is not.
+def _mp_grace_pass(seconds):
+    coord = _PaCoord(_PA_TUYA)
+    _pa_run(coord, 0)
+    coord.device("number.dhw_set", "48")
+    coord.device("number.water_set", "25")
+    coord.device("select.pump_mode", "Heating")
+    coord.hass.services.calls.clear()
+    _asyncio.run(_ca_pa.apply(coord, _PA_T0 + timedelta(seconds=seconds)))
+    return coord.writes()
+
+
+_mp_grace_at = _mp_grace_pass(_ca_pa.ECHO_GRACE_S)
+_mp_grace_in = _mp_grace_pass(_ca_pa.ECHO_GRACE_S - 1.0)
+R.check(
+    "a differing reading at exactly the echo window's end is written back; one a second inside it is not",
+    _mp_grace_at == [("select", "select_option", "DHW (Hot Water)")] and _mp_grace_in == [],
+    f"at {_mp_grace_at} / inside {_mp_grace_in}",
+)
+
+# A set-point reading exactly SETPOINT_TOLERANCE from the write is held, the
+# inclusive band _cut_of and the misdeclared-indoor bound read too; a larger
+# gap differs. Two doubles differ by exactly fl(0.3) only below about 0.5
+# degC (the ulp of a larger value is coarser than fl(0.3)'s last bit), so the
+# edge is driven with the write at 0.0.
+R.check(
+    "a set-point reading exactly the tolerance from the write is held; 0.5 K from it differs",
+    not _ca_pa._differs("space_setpoint", _ca_pa.SETPOINT_TOLERANCE, 0.0)
+    and _ca_pa._differs("space_setpoint", 0.5, 0.0),
+    f"{_ca_pa._differs('space_setpoint', _ca_pa.SETPOINT_TOLERANCE, 0.0)=}",
+)
+
+
+# The lease's warm test is inclusive: a room exactly at the plan's
+# temperature is not cold, as block_cold_lease reads the same pair, so the
+# lease keeps hot water; a room just below it is released.
+def _mp_warm_lease(room):
+    coord = _PaCoord(_PA_TUYA, duties="d" + "-" * 11)
+    coord._current_state.room_temperature = room
+    _pa_settled(coord, 0)
+    _pa_settled(coord, 89)
+    _pa_run(coord, 91)
+    return coord.writes()
+
+
+_mp_warm_at = _mp_warm_lease(21.0)
+_mp_warm_below = _mp_warm_lease(20.9)
+R.check(
+    "a room exactly at the plan's temperature keeps the DHW-only lease past it; "
+    "one 0.1 K below is handed Heating + DHW",
+    _mp_warm_at == []
+    and ("select", "select_option", "Heating + DHW") in _mp_warm_below,
+    f"at {_mp_warm_at} / below {_mp_warm_below}",
+)
+
+
 sys.exit(R.close("FEATURE CHECKS (ACTUATION SEAM)"))
diff --git a/tests/features_frozen_budgets.json b/tests/features_frozen_budgets.json
index 5a961bfad4..4e77f67126 100644
--- a/tests/features_frozen_budgets.json
+++ b/tests/features_frozen_budgets.json
@@ -1,5 +1,5 @@
 {
- "lines": 106452,
+ "lines": 106383,
  "seam_pins": {},
  "spans": [
   "Input staleness watchdog (item 12)",
diff --git a/tests/features_inputs.py b/tests/features_inputs.py
index 0186c3cbb4..97ca973eb8 100644
--- a/tests/features_inputs.py
+++ b/tests/features_inputs.py
@@ -5,23 +5,33 @@
 A seam script of the R11-OWNER-FEATURES-SPLIT freeze
 (dev/audit/harnesses/features_freeze.py): each span here is one whose home,
 by that harness's module table, is the `inputs` seam.
+
+The flow-heat span is R11-OWNER-FLOW-METER-HEAT part 1 (owner report, tvofi
+2026-12-04). It pins that a flow meter with both of the heat pump's water
+probes is a measured heat beside any electrical signal
+(``flow_meter.read_heat_output_kw``, ``probe_install``'s ``flow_heat``). It
+also pins that heat's run guard (``flow_meter.metered_run``, the reader's
+``no_flow`` class) and the options flow's probe rule.
 """
 from __future__ import annotations
 
 import sys
 from dataclasses import replace
-from datetime import datetime, timedelta
+from datetime import datetime, timedelta, timezone
 
 import numpy as np
-from harness import Results, UTC
+from harness import FakeHass, FakeState, Results, UTC, minutes_ago
 from plants import _ct_params, _t2_coord
 from profiles import solve_inputs
 
+from heatpump_optimizer import const as _in_const
+from heatpump_optimizer import flow_meter as _in
 from heatpump_optimizer import heat_energy
 from heatpump_optimizer import optimizer as _cr_om
 from heatpump_optimizer.accuracy import AccuracySample
 from heatpump_optimizer.dhw_planner import DhwPlanner
 from heatpump_optimizer.heat_energy import Segment
+from heatpump_optimizer.inputs import InputReader as _InReader
 from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
 from heatpump_optimizer.thermal_model import ThermalModel, ThermalState
 
@@ -284,4 +294,345 @@ R.check(
 )
 
 
+#: The instant every planted reading is aged from.
+_IN_NOW = datetime(2026, 2, 1, 12, 0, tzinfo=timezone.utc)
+
+R.section("flow heat is measured heat, placed in the heat-pump loop and guarded by the run (R11-OWNER-FLOW-METER-HEAT)")
+
+
+def _in_reader(cfg, flow, unit="kg/s", sup="45.0", ret="40.0", extra=None):
+    """A reader over a flow meter and the heat pump's two probes, all read a minute ago."""
+    fresh = minutes_ago(1, _IN_NOW)
+    states = {
+        "sensor.flow": FakeState(flow, last_updated=fresh, unit=unit),
+        "sensor.sup": FakeState(sup, last_updated=fresh, unit="°C"),
+        "sensor.ret": FakeState(ret, last_updated=fresh, unit="°C"),
+        **(extra or {}),
+    }
+    config = {
+        _in_const.CONF_FLOW_METER_ENTITY: "sensor.flow",
+        _in_const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.sup",
+        _in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.ret",
+        **cfg,
+    }
+    return _InReader(FakeHass(states), config, now=lambda: _IN_NOW), config
+
+
+# R11-OWNER-FLOW-METER-HEAT (a): flow heat is a measured heat, ranked above the
+# electrical signals rather than beneath them. 0.2 kg/s over 40 -> 35 degC is
+# the production ``thermal_output_kw``'s figure on every arm; the base read
+# ``None`` on the power and frequency arms.
+_in_ah = _in.thermal_output_kw(0.2, 40.0, 35.0)
+
+
+def _in_a(extra, run=None):
+    r, cfg = _in_reader(extra, "0.2", unit="kg/s", sup="40.0", ret="35.0")
+    return _in.read_heat_output_kw(r, cfg, run=run), _in_probe(cfg)
+
+
+from heatpump_optimizer.thermal_model import probe_install as _in_probe  # noqa: E402
+
+_in_a_arms = {
+    "power": _in_a({_in_const.CONF_POWER_ENTITY: "sensor.p"}),
+    "frequency": _in_a({_in_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}),
+    "neither": _in_a({}),
+}
+R.check(
+    "a flow meter with both probes reads its heat beside a power or frequency signal, "
+    "and the install measures heat (flow_heat), on every arm",
+    _in_ah is not None
+    and all(kw == _in_ah and cap.measured_heat and cap.flow_heat for kw, cap in _in_a_arms.values()),
+    f"{_in_ah} {_in_a_arms}",
+)
+_in_a_thermal = _in_a({_in_const.CONF_THERMAL_POWER_ENTITY: "sensor.th"})
+_in_a_counter = _in_a({_in_const.CONF_HEAT_ENERGY_ENTITY: "sensor.hkwh"})
+_in_a_noret = _in_reader({}, "0.2", unit="kg/s")
+_in_a_noret[1].pop(_in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)
+_in_a_both = _in_reader(
+    {_in_const.CONF_HEAT_ENERGY_ENTITY: "sensor.hkwh", _in_const.CONF_THERMAL_POWER_ENTITY: "sensor.th"},
+    "0.2", unit="kg/s", extra={"sensor.th": FakeState("4.0", last_updated=minutes_ago(1, _IN_NOW), unit="kW")})
+_in_a_th = _in_reader({_in_const.CONF_THERMAL_POWER_ENTITY: "sensor.th"}, "0.2", unit="kg/s",
+                      extra={"sensor.th": FakeState("4.0", last_updated=minutes_ago(1, _IN_NOW), unit="kW")})
+R.check(
+    "the thermal entity and the counter each outrank the flow meter and answer alone "
+    "(an unread thermal entity is None, never the flow's figure); one probe is no flow heat",
+    _in_a_thermal[0] is None and not _in_a_thermal[1].flow_heat and _in_a_thermal[1].measured_heat
+    and _in_a_counter[0] is None and not _in_a_counter[1].flow_heat
+    and _in.read_heat_output_kw(*_in_a_noret) is None
+    and _in_const.CONF_FLOW_METER_ENTITY not in _in_a_noret[0].health.readings
+    and _in.read_heat_output_kw(*_in_a_both) is None and _in.read_heat_output_kw(*_in_a_th) == 4.0
+    and not _in_probe(_in_a_noret[1]).flow_heat and not _in_probe(_in_a_noret[1]).measured_heat,
+    f"{_in_a_thermal} {_in_a_counter}",
+)
+
+# n2: an install whose measured heat is the flow meter's now gets the measured
+# heat's three readings; the same config without the return probe keeps today's.
+from heatpump_optimizer.thermal_model import UNMETERED_POWER_FREEZE as _IN_UPF  # noqa: E402
+
+_in_n2 = _in_reader({}, "0.2")[1]
+_in_n2_null = {k: v for k, v in _in_n2.items() if k != _in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY}
+R.check(
+    "n2: flow heat lifts the unmetered-power freeze for a measured interval and refuses a "
+    "cop_sample with no reading; one probe short, the freeze stands and the sample is False",
+    _in.replay_freeze(_IN_UPF, _in_n2, 3.0) is None
+    and _in.replay_freeze(_IN_UPF, _in_n2, None) == _IN_UPF
+    and _in_probe(_in_n2).cop_sample(None, False) is None
+    and _in.replay_freeze(_IN_UPF, _in_n2_null, 3.0) == _IN_UPF
+    and _in_probe(_in_n2_null).cop_sample(None, False) is False,
+)
+
+# (c) the run guard. ``metered_run``'s rule, every cell, and the reading table:
+# stopped is 0.0 at any flow, a hot-water run past a space-side meter None with
+# no problem, a metered run under 0.02 kg/s None with the ``no_flow`` problem.
+_IN_SP, _IN_DHW = "space", "dhw"
+_in_runs = {
+    (r_, d_, s_): _in.metered_run(r_, d_, s_)
+    for r_ in (None, False, True) for d_ in (None, _IN_SP, _IN_DHW) for s_ in (False, True)
+}
+_in_runs_want = {
+    k: (None if k[0] is None else _in.RUN_STOPPED if not k[0]
+        else _in.RUN_METERED if k[2] or k[1] == _IN_SP
+        else None if k[1] is None else _in.RUN_UNSEEN)
+    for k in _in_runs
+}
+R.check(
+    "metered_run: unknown compressor None; stopped; running on a seen duty metered; "
+    "running on hot water past a space-side meter unseen; an unknown duty there None",
+    _in_runs == _in_runs_want
+    and _in.metered_run(True, _IN_DHW, False) == _in.RUN_UNSEEN
+    and _in.metered_run(True, _IN_DHW, True) == _in.RUN_METERED
+    and _in.metered_run(False, _IN_SP, True) == _in.RUN_STOPPED,
+    f"{_in_runs}",
+)
+
+
+def _in_c(flow, run, sees=False):
+    extra = {_in_const.CONF_POWER_ENTITY: "sensor.p"}
+    if sees:
+        extra[_in_const.CONF_HEAT_METER_SEES_DHW] = True
+    r, cfg = _in_reader(extra, flow, unit="kg/s")
+    kw = _in.read_heat_output_kw(r, cfg, run=run)
+    return kw, r.health.readings[_in_const.CONF_FLOW_METER_ENTITY].problem
+
+
+_in_hi = _in.thermal_output_kw(0.3, 45.0, 40.0)
+_in_cells = {
+    ("metered", "0.0"): _in_c("0.0", _in.RUN_METERED),
+    ("metered", "0.019"): _in_c("0.019", _in.RUN_METERED),
+    ("metered", "0.02"): _in_c("0.02", _in.RUN_METERED),
+    ("metered", "0.3"): _in_c("0.3", _in.RUN_METERED),
+    ("stopped", "0.0"): _in_c("0.0", _in.RUN_STOPPED),
+    ("stopped", "0.3"): _in_c("0.3", _in.RUN_STOPPED),
+    ("unseen", "0.0"): _in_c("0.0", _in.RUN_UNSEEN),
+    ("unseen", "0.3"): _in_c("0.3", _in.RUN_UNSEEN),
+    ("none", "0.0"): _in_c("0.0", None),
+    ("none", "0.3"): _in_c("0.3", None),
+}
+R.check(
+    "the guard table: metered under 0.02 kg/s is None and no_flow, at or over it the drop "
+    "rule; stopped is 0.0 at any flow (n3: idle at 0.3 reads 0.0); unseen is None with no "
+    "problem; an unknown run is today's rule (0 flow a measured 0.0)",
+    _in_cells[("metered", "0.0")] == (None, "no_flow")
+    and _in_cells[("metered", "0.019")] == (None, "no_flow")
+    and _in_cells[("metered", "0.02")] == (_in.thermal_output_kw(0.02, 45.0, 40.0), None)
+    and _in_cells[("metered", "0.3")] == (_in_hi, None)
+    and _in_cells[("stopped", "0.0")] == (0.0, None)
+    and _in_cells[("stopped", "0.3")] == (0.0, None)
+    and _in_cells[("unseen", "0.0")] == (None, None)
+    and _in_cells[("unseen", "0.3")] == (None, None)
+    and _in_cells[("none", "0.0")] == (0.0, None)
+    and _in_cells[("none", "0.3")] == (_in_hi, None),
+    f"{_in_cells}",
+)
+from types import SimpleNamespace as _InNs  # noqa: E402
+from heatpump_optimizer.thermal_model import InstallCapability as _InCap  # noqa: E402
+
+
+class _InBias:
+    def observe_temps(self, supply, heat_output_kw=None):
+        self.seen = (supply, heat_output_kw)
+
+
+def _in_obs(flow, running, mode_key, live=True, sees=False):
+    extra = {_in_const.CONF_POWER_ENTITY: "sensor.p"}
+    if sees:
+        extra[_in_const.CONF_HEAT_METER_SEES_DHW] = True
+    r, cfg = _in_reader(extra, flow, unit="kg/s")
+    bias = _InBias()
+    sig = _InNs(mode=_InNs(key=mode_key), mode_live=live)
+    _in.observe_water(bias, r, cfg, running, sig)
+    return bias.seen, r.health.readings[_in_const.CONF_FLOW_METER_ENTITY].problem
+
+
+from heatpump_optimizer.pump_mode import MODE_DHW as _IN_DHWM, MODE_HEAT as _IN_HEAT  # noqa: E402
+R.check(
+    "observe_water resolves the run from the compressor's class, this cycle's mode read and the "
+    "meter's side: running on heat at 0 flow is no_flow, stopped is 0.0, a hot-water run on a "
+    "space-side meter None and no problem, a mode not read live today's rule; the supply is folded",
+    _in_obs("0.0", True, _IN_HEAT) == ((45.0, None), "no_flow")
+    and _in_obs("0.3", False, _IN_HEAT) == ((45.0, 0.0), None)
+    and _in_obs("0.3", True, _IN_DHWM) == ((45.0, None), None)
+    and _in_obs("0.0", True, _IN_DHWM, sees=True) == ((45.0, None), "no_flow")
+    and _in_obs("0.0", True, _IN_HEAT, live=False) == ((45.0, 0.0), None)
+    and _in_obs("0.3", None, _IN_HEAT) == ((45.0, _in_hi), None),
+    f"{_in_obs('0.3', True, _IN_DHWM)}",
+)
+R.check(
+    "an InstallCapability built without flow_heat reads none (the default every direct caller gets)",
+    _InCap(writes=frozenset(), measured_power=False, frequency=False).flow_heat is False,
+)
+R.check(
+    "a frequency write alone duty-cycles a switch-plus-setpoint surface; without it that surface cannot",
+    _InCap(writes=frozenset({"switch", "setpoint", "frequency"}), measured_power=False, frequency=False).can_duty_cycle()
+    and not _InCap(writes=frozenset({"switch", "setpoint"}), measured_power=False, frequency=False).can_duty_cycle(),
+)
+_in_dhw_space = _in_c("0.0", _in.metered_run(True, _IN_DHW, False))
+_in_dhw_seen = _in_c("0.0", _in.metered_run(True, _IN_DHW, True), sees=True)
+R.check(
+    "a hot-water run on a space-side meter at zero flow reads None and no problem; "
+    "with the meter declared to see hot water the same flow is the no_flow problem",
+    _in_dhw_space == (None, None) and _in_dhw_seen == (None, "no_flow"),
+    f"{_in_dhw_space} {_in_dhw_seen}",
+)
+_in_dr, _in_dcfg = _in_reader({_in_const.CONF_POWER_ENTITY: "sensor.p"}, "0.3", unit="kg/s", sup="38.0")
+R.check(
+    "a metered run whose supply is no warmer than the return (defrost) stays None, no problem",
+    _in.read_heat_output_kw(_in_dr, _in_dcfg, run=_in.RUN_METERED) is None
+    and _in_dr.health.readings[_in_const.CONF_FLOW_METER_ENTITY].problem is None,
+)
+
+from heatpump_optimizer.flow_meter import needs_probes as _in_probes_rule  # noqa: E402
+
+_IN_K = (_in_const.CONF_FLOW_METER_ENTITY, _in_const.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY,
+         _in_const.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY)
+_in_full = dict(zip(_IN_K, ("sensor.flow", "sensor.sup", "sensor.ret")))
+_IN_REFUSED = {"base": "flow_meter_needs_probes"}
+R.check(
+    "the options flow refuses a save that sets or clears one of the three keys into a flow sensor "
+    "without both water probes; a cleared flow sensor saves; a save leaving all three as stored "
+    "is not refused for a stored one (null control: all three save)",
+    _in_probes_rule({_IN_K[0]: "sensor.flow"}, dict(_in_full)) == {}
+    and _in_probes_rule({_IN_K[2]: None}, dict(_in_full)) == _IN_REFUSED
+    and _in_probes_rule({_IN_K[0]: "sensor.flow"}, {_IN_K[1]: "sensor.sup"}) == _IN_REFUSED
+    and _in_probes_rule({_IN_K[0]: None}, {_IN_K[0]: "sensor.flow"}) == {}
+    and _in_probes_rule({_IN_K[0]: "sensor.flow"}, {_IN_K[0]: "sensor.flow"}) == {}
+    and _in_probes_rule({"solar_radiation_entity": None}, {_IN_K[0]: "sensor.flow"}) == {},
+)
+# The measured_heat readers (``git grep -n "measured_heat\b" -- custom_components``)
+# in accuracy.py and the coordinator's COP fold move with flow heat. They move
+# as on a thermal-entity install: the heat-ask scale probe stops
+# (``MeasuredCop._admits``). A release resets it (``ScaleProbe.reset``),
+# dropping a due restore. The twin is the same install one probe short. 672 flat 1.5 kW asks drawn at 2.2 kW leave the
+# window's evidence unobtainable (R11-OUTSIDE-SELF-SETTING-PUMP's run).
+import random as _in_random  # noqa: E402
+
+from harness import FakeEntry as _InEntry  # noqa: E402
+from heatpump_optimizer import accuracy as _in_acc, draw_range as _in_drm  # noqa: E402
+from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as _InCoord  # noqa: E402
+
+_IN_COP_CFG = {
+    "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor",
+    "outdoor_temp_entity": "sensor.outdoor", _in_const.CONF_POWER_ENTITY: "sensor.pump_power",
+    "heat_pump_max_power": 4.0, "heat_pump_min_power": 1.0,
+}
+_IN_COP_ST = {"sensor.indoor": FakeState("21.0", unit="°C"), "sensor.outdoor": FakeState("8.0", unit="°C"),
+              "sensor.pump_power": FakeState("2700", unit="W")}
+_in_rng = _in_random.Random(7)
+_in_flat = [(a, 2.2 * _in_rng.uniform(0.97, 1.03)) for a in (1.5 * _in_rng.uniform(0.98, 1.02) for _ in range(672))]
+
+
+def _in_cop(cfg, pairs=_in_flat, until=None, heat=None):
+    """A live coordinator on ``cfg`` fed ``pairs`` in the cycle's order (the draw fold,
+    then the COP learner), its flow heat ``heat``; stops on the verdict ``until``."""
+    c = cfg if isinstance(cfg, _InCoord) else _InCoord(FakeHass(dict(_IN_COP_ST)), _InEntry(data=dict(_IN_COP_CFG, **cfg)))
+    for asked, drawn in pairs:
+        c._current_action, c._measured_power = {"power": asked, "dhw_power": 0.0}, drawn
+        c._current_state.outdoor_temperature, c._flow_bias.heat_output_kw = 8.0, heat
+        _in_drm.fold(c._accuracy.draw, drawn, c._commanded_split(), c._thermal_params,
+                     frozen=False, distorted=False, defrost=False)
+        c._learn_measured_cop(c._accuracy.draw)
+        if c._measured_cop.scale_response == until:
+            break
+    return c
+
+
+def _in_cop_end(c):
+    m = c._measured_cop
+    return round(c._cop_scale, 4), m.scale_response, m.refusal, m.probe.base, m.probe.restore_due
+
+
+_in_n2_th = dict(_in_n2_null, **{_in_const.CONF_THERMAL_POWER_ENTITY: "sensor.th"})
+_in_cop_runs = {k: _in_cop_end(_in_cop(cfg)) for k, cfg in
+                (("flow", _in_n2), ("thermal", _in_n2_th), ("one probe", _in_n2_null))}
+_in_unob = _in_cop(_in_n2_null)._accuracy.draw
+# The frequency row reads no power, so its fold refuses before any reader (unreachable there).
+_in_hz = _InCoord(FakeHass(dict(_IN_COP_ST)), _InEntry(data={
+    k: v for k, v in dict(_IN_COP_CFG, **_in_n2, **{_in_const.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}).items()
+    if k != _in_const.CONF_POWER_ENTITY}))
+_in_hz._measured_power = None
+_in_hz_fold = (_in_hz._fold_measured_cop(_in_unob), _in_hz._measured_cop.probe.dither.rows, _in_hz._measured_cop.probe.base)
+R.check(
+    "the COP fold, _judge_ratio and _admits: 672 flat cycles reading no heat on a flow-heat install "
+    "with a power meter probe nothing, like the thermal-entity twin (pending, no_heat_reading, the "
+    "configured scale); one probe short, the probe runs and latches draw_off_ask; a frequency "
+    "signal without a power meter refuses no_measured_power first",
+    _in_drm.ask_evidence(_in_unob) == _in_drm.ASK_UNOBTAINABLE
+    and not _in_acc.MeasuredCop._admits(_in_drm.ASK_UNOBTAINABLE, _in_unob, _in_probe(_in_n2).measured_heat)
+    and _in_acc.MeasuredCop._admits(_in_drm.ASK_UNOBTAINABLE, _in_unob, _in_probe(_in_n2_null).measured_heat)
+    and _in_cop_runs["flow"] == _in_cop_runs["thermal"] == (1.0, _in_acc.ASK_PENDING, "no_heat_reading", None, False)
+    and _in_cop_runs["one probe"][1:3] == (_in_acc.ASK_IGNORED, _in_acc.COP_REFUSED_OFF_ASK)
+    and _in_hz_fold == (_in_acc.COP_REFUSED_NO_POWER, 0, None),
+    f"{_in_cop_runs} {_in_hz_fold}",
+)
+
+
+def _in_cop_upgrade(cfg, heat=None):
+    """The previous release's store (the one-probe twin latched draw_off_ask, its scale at a
+    dither level, the restore due) loaded on ``cfg`` with its window; one cycle."""
+    src = _in_cop(_in_n2_null, until=_in_acc.ASK_IGNORED)
+    c = _in_cop(cfg, pairs=[])
+    c._measured_cop, c._accuracy.draw = _in_acc.MeasuredCop.from_dict(src._measured_cop.as_dict()), src._accuracy.draw
+    c._apply_cop_scale(src._cop_scale)
+    loaded = _in_cop_end(c)
+    return loaded, _in_cop_end(_in_cop(c, pairs=[(1.5, 2.2)], heat=heat))
+
+
+_in_up = {k: _in_cop_upgrade(cfg) for k, cfg in (("flow", _in_n2), ("thermal", _in_n2_th), ("one probe", _in_n2_null))}
+_in_up_heat = _in_cop_upgrade(_in_n2, heat=6.0)
+R.check(
+    "release and ScaleProbe.reset: a stored draw_off_ask latch owing its restore, loaded on a flow-heat "
+    "install, resets the probe and drops the restore, the dither level kept, as the thermal-entity "
+    "twin does; one probe short, the restore is paid; a cycle reading flow heat walks the scale",
+    _in_up["flow"][0][1:] == (_in_acc.ASK_IGNORED, None, None, True)
+    and _in_up["flow"][0][0] in (0.9325, 1.0724)
+    and _in_up["flow"][1] == _in_up["thermal"][1] == (_in_up["flow"][0][0], _in_acc.ASK_PENDING, "tracking_gate", None, False)
+    and _in_up["one probe"][1][0] == 1.0 and not _in_up["one probe"][1][4]
+    and _in_up_heat[1][2] is None and _in_up_heat[1][0] != _in_up_heat[0][0],
+    f"{_in_up} {_in_up_heat}",
+)
+
+_in_rec = {k: (c._measured_cop.cop, c._measured_cop.refusal) for k, c in (
+    (k, _in_cop(cfg, pairs=[(1.5, 1.5)] * 3, heat=4.5)) for k, cfg in
+    (("flow", _in_n2), ("thermal", _in_n2_th), ("one probe", _in_n2_null)))}
+R.check(
+    "cop_measured: cycles reading 4.5 kW of heat on 1.5 kW folded on a flow-heat install record the "
+    "measured COP 3.0, as the thermal-entity twin; one probe short, nothing is recorded (the scale alone)",
+    _in_rec == {"flow": (3.0, None), "thermal": (3.0, None), "one probe": (None, None)},
+    f"{_in_rec}",
+)
+
+from pathlib import Path as _in_Path  # noqa: E402
+
+_in_src = _in_Path(__file__).resolve().parent.parent.joinpath(
+    "custom_components/heatpump_optimizer/coordinator.py").read_text()
+R.check(
+    "observe_water runs after this cycle's mode read and heat-energy observation, so its run "
+    "state reads this cycle's duty",
+    _in_src.count("observe_water(self._flow_bias") == 1
+    and _in_src.index("_observe_heat_energy(self, reader, _mode_now)")
+    < _in_src.index("observe_water(self._flow_bias")
+    and _in_src.index("self._pump_signals = pump_arbiter.own(") < _in_src.index("observe_water(self._flow_bias"),
+)
+
+
 sys.exit(R.close("FEATURE CHECKS (inputs)"))
diff --git a/tests/features_model.py b/tests/features_model.py
index 1845a86e20..01cc0ffdb5 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -828,6 +828,109 @@ R.check(
         for k, i in (("room", 0), ("slab", 1), ("upper", 2), ("lower", 3), ("buffer", 4))),
     f"upper scalar {np.asarray(_hy_ft[2]).tolist()} batch {_hy_fb['upper'][0].tolist()}",
 )
+
+
+# ---------------------------------------------------------------------------
+# R11 D12 P2-G4: each drawn zone's emitter is published, so the card types the
+# box from the answer the model derives its slab store from rather than from
+# the box's position. The single-zone house is modelled from the lower answer
+# (`presets.derive`'s loop emitter), so the house's emitter is that answer,
+# pinned here against the model's own slab mass. An answer not given, or not
+# one of `presets.EMITTERS`, is None. With no answer at all the field is
+# absent. That is the null control: an install that never answered describes
+# itself, and so renders its goldens, as before, and the card draws the
+# positional picture.
+# ---------------------------------------------------------------------------
+R.section("R11 D12 P2-G4: the setup description publishes each zone's emitter")
+
+from heatpump_optimizer import const as _ze_const  # noqa: E402
+from heatpump_optimizer import presets as _ze_presets  # noqa: E402
+from heatpump_optimizer import topology as _ze_topo  # noqa: E402
+
+
+def _ze(two_zone, **answers):
+    cfg = {"two_zone_mode": "on" if two_zone else "off"}
+    for k, v in answers.items():
+        cfg[{"upper": _ze_const.CONF_UPPER_EMITTER, "lower": _ze_const.CONF_LOWER_EMITTER}[k]] = v
+    return _ze_topo.describe_setup(cfg).get("zone_emitters")
+
+
+_ze_rows = {
+    (two, up, lo): _ze(two, **{k: v for k, v in (("upper", up), ("lower", lo)) if v is not None})
+    for two in (False, True)
+    for up in (*_ze_presets.EMITTERS, None, "steam")
+    for lo in (*_ze_presets.EMITTERS, None, "steam")
+}
+
+
+def _ze_want(two, up, lo):
+    def ok(a):
+        return a if a in _ze_presets.EMITTERS else None
+    want = {"upper_zone": ok(up), "lower_zone": ok(lo)} if two else {"upper_zone": ok(lo), "lower_zone": None}
+    return want if any(want.values()) else None
+
+
+R.check(
+    f"zone emitters: every row of the matrix publishes each drawn zone's answer ({len(_ze_rows)} rows)",
+    len(_ze_rows) == 32 and all(v == _ze_want(*k) for k, v in _ze_rows.items()),
+    str([(k, v) for k, v in _ze_rows.items() if v != _ze_want(*k)][:4]),
+)
+
+
+def _ze_slab(up, lo):
+    return _ze_presets.derive(_ze_presets.BuildingPreset(upper_emitter=up, lower_emitter=lo).validate())[
+        "slab_thermal_mass"]
+
+
+R.check(
+    "zone emitters: the single-zone house is drawn from the answer the model reads "
+    "(the slab follows the lower answer, never the upper)",
+    _ze(False, upper="floor", lower="radiators")["upper_zone"] == "radiators"
+    and _ze_slab("floor", "radiators") == _ze_slab("radiators", "radiators")
+    and _ze_slab("floor", "radiators") != _ze_slab("floor", "floor"),
+    f"{_ze(False, upper='floor', lower='radiators')} "
+    f"{_ze_slab('floor', 'radiators')} {_ze_slab('radiators', 'radiators')} {_ze_slab('floor', 'floor')}",
+)
+
+
+# The floor-loop return probe is drawn in the lower-zone box and sits on that
+# zone's emitter loop, so its label names the lower answer. A radiator lower
+# floor's probe is a radiator-loop return, never a "floor loop" inside a box
+# titled "Lower floor (radiators)". Null control: floor, not given or invalid
+# keep the label every install had; one zone draws no such slot.
+def _ze_loop_labels(two, up, lo, language):
+    cfg = {"two_zone_mode": "on" if two else "off"}
+    if up is not None:
+        cfg[_ze_const.CONF_UPPER_EMITTER] = up
+    if lo is not None:
+        cfg[_ze_const.CONF_LOWER_EMITTER] = lo
+    return [s["label"] for s in _ze_topo.describe_setup(cfg, language)["slots"]
+            if s["key"] == _ze_const.CONF_FLOOR_RETURN_TEMP_ENTITY]
+
+
+_ze_loop_want = {
+    "en": ("Floor loop return", "Radiator loop return"),
+    "sv": ("Golvslingans retur", "Radiatorkretsens retur"),
+    "de": ("Fußbodenkreis-Rücklauf", "Heizkörperkreis-Rücklauf"),
+}
+_ze_loop_rows = {
+    (two, up, lo, lang): _ze_loop_labels(two, up, lo, lang)
+    for (two, up, lo) in _ze_rows for lang in _ze_loop_want
+}
+
+
+def _ze_loop_expect(two, up, lo, lang):
+    return [_ze_loop_want[lang][lo == "radiators"]] if two else []
+
+
+R.check(
+    f"zone emitters: the floor-loop return slot is named by the lower answer ({len(_ze_loop_rows)} rows)",
+    len(_ze_loop_rows) == 96
+    and all(v == _ze_loop_expect(*k) for k, v in _ze_loop_rows.items()),
+    str([(k, v) for k, v in _ze_loop_rows.items() if v != _ze_loop_expect(*k)][:4]),
+)
+
+
 R.section("every tank loses standing heat to the room it stands in (R11-D12-tank-ambient)")
 
 # One option, ``tank_room_temperature``, names the air around every storage
diff --git a/tests/features_plan.py b/tests/features_plan.py
index 2d71b9b68c..bb208969af 100644
--- a/tests/features_plan.py
+++ b/tests/features_plan.py
@@ -8,12 +8,15 @@ are mostly the plan seam's runs here instead, in its own process. Its
 fixtures are built below rather than imported: a seam script shares no
 process and no kill path with the frozen file.
 
-The first span is R11-OWNER-MODE-LEGS (#3859): the minimum heating and
-hot-water mode legs, through ``duty_legs`` (the plan rule), ``duty_switch``
-(the execution check) and ``optimizer`` (the solve's availability). The
-second is R11-OUTSIDE-HONEST-DHW-RUNS: hot-water charges committed as runs,
-through ``optimizer`` and ``runs`` (the start price and the run rule) and
-``dhw_charges`` (the commit).
+The spans here:
+
+- R11-OWNER-MODE-LEGS (#3859): the minimum heating and hot-water mode legs,
+  through ``duty_legs`` (the plan rule), ``duty_switch`` (the execution
+  check) and ``optimizer`` (the solve's availability).
+- R11-OUTSIDE-HONEST-DHW-RUNS (#3805): hot-water charges committed as runs
+  (``dhw_charges``), and the commit stage of a solve that prices a stop.
+- R11-OUTSIDE-START-APPROACH (#3907): a run's first steps draw what the
+  pump draws (``approach``, ``runs.received``, ``draw_range``).
 
 The span 'R11 seam actuation writes' (#3897) drives each write rail the step
 tick added, at its own branch, through ``pump_arbiter`` and ``freq_control``.
@@ -30,6 +33,7 @@ import numpy as np
 from homeassistant.util import dt as _sa_dt
 
 from harness import FakeEntry as _DsFakeEntry, FakeHass, FakeState, Results, UTC
+from profiles import solve_inputs
 
 from heatpump_optimizer import boost as boost_mod
 from heatpump_optimizer import duty_legs as _ds_legs
@@ -2292,6 +2296,853 @@ R.check(
 )
 
 
+# The commit stage of a solve that prices a stop, moved from tests/features.py's
+# R10-DUTY-SWITCH-PLANNER-PRICE block, which restates its days for this group.
+# The solve is that block's (_dsp_solve): a duty-cycle install with hot water
+# and a 750 l buffer, Bankaifan's pair (every hot water to heating switch
+# stopped the compressor, 501 s off), prices at phase 30.
+_HDR_DSP_STEPS = np.arange(96)
+_HDR_DSP_PRICES = 1.3 + 0.9 * np.sin(2 * np.pi * (_HDR_DSP_STEPS - 30) / 96.0)
+
+
+# The hot-water horizon is unbranched (``branch_descents=False``), as in
+# tests/features.py's ``_dsp_solve``: a branched horizon adds a commit call per
+# arm, each handed one relaxed plan, which the commit-stage checks do not read.
+def _hdr_dsp_solve(out_mean=2.0):
+    """One full priced duty-cycle ``optimize`` with both descents, its hot-water
+    horizon unbranched."""
+    params = ThermalParameters()
+    params.mixing_valve_mode = "none"
+    params.buffer_tank_volume = 750.0
+    params.min_electrical_power, params.max_electrical_power = 1.5, 5.5
+    params.dhw_enabled = True
+    cfg = _StoreCfg(clamp_planned_levels=False, cycling_cost=0.3)
+    cfg.duty_switch_stop_probability, cfg.duty_switch_off_seconds = (1.0, 0.0), (501.0, 0.0)
+    cfg.duty_switch_unlatched = (False, False)
+    outdoor = out_mean + 3.0 * np.sin(2 * np.pi * (_HDR_DSP_STEPS - 50) / 96.0)
+    opt = _StoreOpt(ThermalModel(params), cfg)
+    opt._optimize_with_dhw = lambda h, planner, run=opt._optimize_with_dhw: run(
+        _hdr_with(h, branch_descents=False), planner)
+    return opt.optimize(inputs=solve_inputs(
+        initial_state=ThermalState(
+            room_temperature=20.5, upper_floor_temperature=20.5, lower_floor_temperature=20.5,
+            slab_temperature=21.0, outdoor_temperature=float(outdoor[0]), buffer_tank_temperature=30.0,
+            dhw_temperature=45.0, dhw_hours_since_legionella=20.0),
+        prices=_HDR_DSP_PRICES, outdoor_temps=outdoor, start_time=datetime(2026, 1, 10, tzinfo=UTC), dhw_pins=None))
+
+
+# What the commit stage guarantees is read where it decides: each commit call
+# scores the committed form of every relaxed plan (one per descent) on the
+# true objective, start term included, and ships the lowest. The solve's final
+# objective is not that score: stages after the commit move it. So which arm
+# alone ships the lower final objective is a property of one non-convex solve
+# per arm, and it moved with the CPU class (``fixer.md`` step 15). With hot
+# water committed as runs, the 2 degC day's operand arm alone scored under both
+# descents on one CI runner class and on arm64, and above them on another.
+# The 1 degC day chosen over four x86 kernel classes failed on arm64.
+_hdr_st_real_best, _hdr_st_real_commit = _hdr_om._best_runs, _hdr_om._commit_runs
+
+
+def _hdr_st_commit_calls(**kw):
+    """Per commit call of one priced duty-cycle solve with both descents:
+    each descent's committed (score, plan) and the plan that shipped."""
+    calls = []
+
+    def best(*args):
+        out = _hdr_st_real_best(*args)
+        calls[-1][0].append((float(out[0]), np.array(out[1], float)))
+        return out
+
+    def commit(*args, **kwargs):
+        calls.append(([], None))
+        out = _hdr_st_real_commit(*args, **kwargs)
+        calls[-1] = (calls[-1][0], np.array(out[0], float))
+        return out
+
+    _hdr_om._best_runs, _hdr_om._commit_runs = best, commit
+    try:
+        _hdr_dsp_solve(**kw)
+    finally:
+        _hdr_om._best_runs, _hdr_om._commit_runs = _hdr_st_real_best, _hdr_st_real_commit
+    return calls
+
+
+_hdr_st_stage = {day: _hdr_st_commit_calls(**kw) for day, kw in (("mild", {}), ("cold", {"out_mean": -1.0}))}
+_hdr_st_stage_calls = [c for calls in _hdr_st_stage.values() for c in calls]
+_hdr_st_stage_scores = [[round(c[0], 6) for c in cands] for cands, _ in _hdr_st_stage_calls]
+R.check(
+    "a solve that prices a stop commits both descents and ships the lower: on the "
+    "duty-cycle days at 2 and -1 degC every commit call scores one committed plan per "
+    "descent and ships the one that scores lowest",
+    bool(_hdr_st_stage_calls)
+    and all(
+        len(cands) == 2 and shipped is not None
+        and np.array_equal(shipped, min(cands, key=lambda c: c[0])[1])
+        for cands, shipped in _hdr_st_stage_calls
+    ),
+    f"{_hdr_st_stage_scores}",
+)
+R.check(
+    "and the choice is live: on some commit call the unpriced descent's committed plan "
+    "scores below the operand's, so shipping the first descent's plan would ship the higher",
+    any(len(cands) == 2 and cands[1][0] < cands[0][0] - 1e-9 for cands, _ in _hdr_st_stage_calls),
+    f"{_hdr_st_stage_scores}",
+)
+
+
+R.section("R11-OUTSIDE-START-APPROACH: a run's first steps draw what the pump draws (Bankaifan, comment 6944433306 on #3670)")
+# Series D's shape (Bankaifan's): from off, 1.25 kW falling 12.6 W/min to the
+# 0.53 kW floor; series H's: 0.785 kW for the first interval after the gate.
+
+# The fixture: a live coordinator over the fake bus with config overrides
+# applied (_t2_coord, from tests/plants.py).
+from datetime import timezone  # noqa: E402
+from homeassistant.util import dt as dt_util  # noqa: E402
+
+from plants import _t2_coord  # noqa: E402
+
+# Figures are one install's; the checks pin the mechanism, not the install.
+from types import SimpleNamespace as _sa_NS  # noqa: E402
+import dataclasses as _sa_dc  # noqa: E402
+from heatpump_optimizer import approach as _sa_ap, draw_range as _sa_dr, runs as _sa_runs  # noqa: E402
+from heatpump_optimizer import optimizer as _sa_om  # noqa: E402
+from heatpump_optimizer.accuracy import COP_REFUSED_OFF_ASK as _SA_OFF_ASK, MeasuredCop as _SaCop  # noqa: E402
+
+_SA_P = _sa_NS(min_electrical_power=0.53, max_electrical_power=3.0)
+_SA_STEP_S = 300.0
+
+
+def _sa_feed(draw, rows, t0=1.0e9, params=_SA_P):
+    """Fold (drawn, space ask, hot water ask, gates) rows, 5 min each; the time after."""
+    t = t0
+    for drawn, space, dhw, *gates in rows:
+        g = {"frozen": False, "distorted": False, "defrost": False, **(gates[0] if gates else {})}
+        _sa_dr.fold(draw, drawn, (space, dhw), params, span=_sa_dr.Span(t, t + _SA_STEP_S), **g)
+        t += _SA_STEP_S
+    return t
+
+
+def _sa_run(n_floor=12, ramp=0.785):
+    """One series-D run from off, then a pause opening with series H's wind-down."""
+    return ([(1.25 - 0.0126 * 5 * i, 0.53, 0.0) for i in range(12)] + [(0.53, 0.53, 0.0)] * n_floor
+            + [(ramp, 0.0, 0.0)] + [(0.02, 0.0, 0.0)] * 11)
+
+
+def _sa_learned(runs_n=5, **kw):
+    d = _sa_dr.DrawRange()
+    t = _sa_feed(d, [(0.02, 0.0, 0.0)])
+    for _ in range(runs_n):
+        t = _sa_feed(d, _sa_run(**kw), t)
+    return d, t
+
+
+_sa_d, _sa_t = _sa_learned()
+# One outlier run (2.0 kW in its first bin) beside four of series D: a bin's
+# level is its median, so the first bin still reads 1.25 kW (a max or a mean moves).
+_sa_o, _sa_ot = _sa_learned(runs_n=4)
+_sa_ot = _sa_feed(_sa_o, [(2.0, 0.53, 0.0)] + _sa_run()[1:], _sa_ot)
+_sa_oa = _sa_dr.solve_approach(_sa_o, _SA_P, _sa_ot)
+_sa_a = _sa_dr.solve_approach(_sa_d, _SA_P, _sa_t)
+_sa_none, _ = _sa_learned(runs_n=0)
+_sa_two, _sa_t2 = _sa_learned(runs_n=2)
+# 3. The learner at both ends: zero evidence and a bin under its count read
+# none; five runs reproduce series D's excess within one bin's width
+# (5/60 h at 0.72 kW over the floor, 0.06 kWh; spike s1 read 0.377 kWh).
+R.check(
+    "approach learner: zero evidence and two runs (bins under MIN_COUNT) read no approach; five series-D "
+    "runs read an entry whose energy over the floor is series D's within one bin, and series H's ramp",
+    _sa_dr.solve_approach(_sa_none, _SA_P, 1e9) is None and _sa_dr.solve_approach(_sa_two, _SA_P, _sa_t2) is None
+    and _sa_a is not None and abs(_sa_a.entry_kwh(0.53) - 0.377) < 5 / 60 * 0.72
+    and _sa_a.ramp.size == 1 and abs(_sa_a.ramp[0] - 0.785) < 1e-9 and _sa_a.age_h == 0.0
+    and _sa_oa is not None and abs(_sa_oa.entry[0] - 1.25) < 1e-9,
+    f"entry {None if _sa_a is None else _sa_a.entry} kwh {None if _sa_a is None else _sa_a.entry_kwh(0.53)}",
+)
+
+
+def _sa_gated(**gates):
+    d, t = _sa_learned(runs_n=0)
+    for _ in range(5):
+        t = _sa_feed(d, [(r[0], r[1], r[2], gates) for r in _sa_run()], t)
+    return _sa_dr.solve_approach(d, _SA_P, t)
+
+
+_sa_high, _ = _sa_learned(runs_n=0)
+_sa_th = 1.0e9
+for _ in range(5):
+    _sa_th = _sa_feed(_sa_high, [(r[0], 1.5 if r[1] else 0.0, 0.0) for r in _sa_run(ramp=0.02)], _sa_th)
+R.check(
+    "approach learner folds nothing from a frozen, a distorted or a defrost interval, nor an entry asked above "
+    "the floor (a higher ask draws more by asking more)",
+    all(_sa_gated(**{k: True}) is None for k in ("frozen", "distorted", "defrost"))
+    and _sa_dr.solve_approach(_sa_high, _SA_P, _sa_th) is None,
+    str([_sa_gated(**{k: True}) for k in ("frozen", "distorted", "defrost")]),
+)
+_sa_stored = _sa_d.as_dict()
+_sa_stored["approach"]["entry"][0][0] = "x"
+_sa_back = _sa_dr.DrawRange.from_dict(_sa_stored)
+_sa_moved = _sa_dr.DrawRange.from_dict(_sa_d.as_dict())
+_sa_moved.approach.observe(0.02, (0.0, 0.0), 0.53, _sa_t, _sa_t + 300, sample=True, standby_kw=0.25,
+                           tolerance=0.15, config=(0.5, 3.0))
+R.check(
+    "a stored approach round-trips, a bad cell costs only that cell, and a changed configured range drops it",
+    _sa_dr.DrawRange.from_dict(_sa_d.as_dict()).approach.as_dict() == _sa_d.approach.as_dict()
+    and len(_sa_back.approach.entry[0]) == len(_sa_d.approach.entry[0]) - 1
+    and len(_sa_back.approach.entry[1]) == len(_sa_d.approach.entry[1])
+    and all(len(b) == 0 for b in _sa_moved.approach.entry),
+    str(_sa_back.approach.entry[0]),
+)
+# A restart (a gap longer than an interval) leaves the run's age unknown: no
+# entry is read across it, and the age reads None (books no entry at step 0).
+_sa_gap = _sa_dr.DrawRange.from_dict(_sa_d.as_dict())
+_sa_gap_t = _sa_feed(_sa_gap, [(1.25, 0.53, 0.0)], _sa_t + 3600)
+R.check(
+    "after a gap the live run's age is unknown and no entry sample is folded across it",
+    _sa_gap.approach.age_h(_sa_gap_t) is None
+    and [len(b) for b in _sa_gap.approach.entry] == [len(b) for b in _sa_d.approach.entry],
+    str(_sa_gap.approach.age_h(_sa_gap_t)),
+)
+
+# The learner's boundaries. Three runs (MIN_COUNT) already read a profile. An
+# ask exactly at the floor's tolerance is an entry sample; a draw exactly at
+# standby is no ramp sample. An interval starting exactly one interval after
+# the last ended is no gap, so the run continues; a gap inside a live run
+# leaves its age unknown. A sample at the age the profile covers is outside it.
+def _sa_obs(prof, drawn, space, t, **kw):
+    return prof.observe(drawn, (space, 0.0), 0.53, t, t + 300.0, sample=True, standby_kw=0.25,
+                        tolerance=0.15, config=(0.53, 3.0), **kw)
+
+
+_sa_three = _sa_dr.solve_approach(_sa_learned(runs_n=3)[0], _SA_P, _sa_learned(runs_n=3)[1])
+_sa_b = _sa_dr.DrawRange.from_dict(_sa_d.as_dict()).approach
+_sa_bt = _sa_t
+_sa_bn = len(_sa_b.entry[0])
+_sa_obs(_sa_b, 1.25, (1.0 + 0.15) * 0.53, _sa_bt)
+_sa_at_edge = len(_sa_b.entry[0]) == _sa_bn + 1
+_sa_cont = _sa_b.age_h(_sa_bt + 900.0)
+_sa_obs(_sa_b, 1.2, 0.53, _sa_bt + 600.0)
+_sa_cont_after = _sa_b.age_h(_sa_bt + 900.0)
+_sa_obs(_sa_b, 1.2, 0.53, _sa_bt + 7200.0)
+_sa_gap_age = _sa_b.age_h(_sa_bt + 7500.0)
+_sa_r0 = _sa_dr.DrawRange.from_dict(_sa_d.as_dict()).approach
+_sa_obs(_sa_r0, 0.6, 0.53, _sa_t)
+_sa_rk = len(_sa_r0.ramp[0])
+_sa_standby = _sa_obs(_sa_r0, 0.25, 0.0, _sa_t + 300.0)
+_sa_cov = _sa_dr.DrawRange.from_dict(_sa_d.as_dict()).approach
+_sa_obs(_sa_cov, 1.25, 0.53, _sa_t)
+_sa_edge_age = _sa_a.entry.size * 5 * 60.0
+_sa_kinds = [_sa_obs(_sa_cov, 0.6, 0.53, _sa_t + age) for age in np.arange(300.0, _sa_edge_age + 1.0, 300.0)][-2:]
+R.check(
+    "approach learner boundaries: three runs read a profile; an ask at the tolerance's edge is an entry sample; a "
+    "draw at standby is no ramp sample; an interval one interval after the last is no gap; a gap in a live run "
+    "reads its age unknown; the last covered bin is inside and the next is not",
+    _sa_three is not None and _sa_at_edge and _sa_cont_after is not None and _sa_cont_after > 0.0
+    and _sa_gap_age is None and _sa_standby is None and len(_sa_r0.ramp[0]) == _sa_rk
+    and _sa_kinds == ["inside", None],
+    f"three {_sa_three is not None} edge {_sa_at_edge} cont {_sa_cont_after} gap {_sa_gap_age} "
+    f"standby {_sa_standby} kinds {_sa_kinds}",
+)
+
+# 4. The ramp-down: the first pause interval after a space run is a ramp sample and
+# no idle reading (design note s3); with no run before it, it is the idle store's.
+_SA_GATE = _sa_NS(written_c=20.0, gate_c=20.0, ceiling_c=45.0)
+_sa_r, _sa_rt = _sa_learned(runs_n=1)
+_sa_r2 = _sa_dr.DrawRange.from_dict(_sa_r.as_dict())
+_sa_rt = _sa_feed(_sa_r2, [(1.0, 0.53, 0.0)], _sa_rt)
+_sa_idle0 = len(_sa_r2.idle)
+_sa_dr.fold(_sa_r2, 0.785, (0.0, 0.0), _SA_P, frozen=False, distorted=False, defrost=False, command=_SA_GATE, span=_sa_dr.Span(_sa_rt, _sa_rt + 300))
+_sa_r3 = _sa_dr.DrawRange.from_dict(_sa_r.as_dict())
+_sa_rt3 = _sa_feed(_sa_r3, [(0.02, 0.0, 0.0)], _sa_rt - 300)
+_sa_dr.fold(_sa_r3, 0.785, (0.0, 0.0), _SA_P, frozen=False, distorted=False, defrost=False, command=_SA_GATE, span=_sa_dr.Span(_sa_rt3, _sa_rt3 + 300))
+R.check(
+    "the first pause interval after a space run folds a ramp sample and no idle reading; after a pause "
+    "(null control) the same interval is an idle reading and no ramp sample",
+    len(_sa_r2.idle) == _sa_idle0 and len(_sa_r2.approach.ramp[0]) == len(_sa_r.approach.ramp[0]) + 1
+    and len(_sa_r3.idle) == len(_sa_r.idle) + 1 and len(_sa_r3.approach.ramp[0]) == len(_sa_r.approach.ramp[0]),
+    f"idle {_sa_idle0}->{len(_sa_r2.idle)}, null idle {len(_sa_r.idle)}->{len(_sa_r3.idle)}",
+)
+
+# The received draw. A 15-minute run at the floor from off takes the mean of
+# the profile's first three bins. A live run of unknown age books no entry. A
+# charge before a space run leaves it an entry (2: the space edge, not the start).
+_sa_plan = np.array([0.0, 0.53, 0.0, 0.0])
+_sa_got = _sa_runs.received(_sa_plan, 0.0, _sa_a, dt=0.25, p_max=3.0)
+_sa_unknown = _sa_runs.received(_sa_plan[1:], 0.0, _sa_a._replace(age_h=None), dt=0.25, p_max=3.0)
+_sa_charge = _sa_runs.received(np.array([0.0, 0.53, 0.53]), np.array([1.0, 0.0, 0.0]), _sa_a, dt=0.25, p_max=3.0)
+R.check(
+    "runs.received: a 15-minute run from off takes the mean of the first three bins, the pause after it the "
+    "ramp's share; unknown age books nothing; no approach is the shipped array itself",
+    abs(_sa_got[1] - float(np.mean(_sa_a.entry[:3]))) < 1e-9 and abs(_sa_got[2] - _sa_a.ramp[0] / 3) < 1e-9
+    and _sa_got[0] == 0.0 and np.array_equal(_sa_unknown, _sa_plan[1:])
+    and _sa_runs.received(_sa_plan, 0.0, None, dt=0.25, p_max=3.0) is _sa_plan
+    and _sa_runs.received(_sa_plan, 0.0, _sa_a, dt=0.25, p_max=0.8)[1] == 0.8,
+    f"{_sa_got} unknown {_sa_unknown}",
+)
+R.check(
+    "a charge before a space run leaves the run an entry while the combined draw starts once",
+    abs(_sa_charge[1] - float(np.mean(_sa_a.entry[:3]))) < 1e-9
+    and _sa_runs.edge_count(np.array([1.0, 0.53, 0.53])) == 1,
+    str(_sa_charge),
+)
+_sa_rows = np.stack([_sa_plan, np.array([0.53, 0.53, 0.0, 0.53])])
+_sa_b = _sa_runs.received(_sa_rows, 0.0, _sa_a._replace(age_h=0.5), dt=0.25, p_max=3.0)
+R.check(
+    "runs.received of a batch is the one-row answer per row, bit for bit, the live age continued at step 0",
+    all(np.array_equal(_sa_b[i], _sa_runs.received(_sa_rows[i], 0.0, _sa_a._replace(age_h=0.5), dt=0.25, p_max=3.0)) for i in range(2))
+    and abs(_sa_b[1][0] - float(np.mean(_sa_a.entry[6:9]))) < 1e-9,
+    str(_sa_b),
+)
+
+# The learner's and the reader's edges the checks above leave open (#3907's
+# mutation repair): each a value the profile, runs.received or the solve's
+# reader holds at an edge of its domain, beside the null that moves it.
+_SV_CFG = (0.53, 3.0)
+
+
+def _sv_obs(prof, drawn, split, t):
+    return prof.observe(drawn, split, 0.53, t, t + 300.0, sample=True, standby_kw=0.25,
+                        tolerance=0.15, config=_SV_CFG)
+
+
+def _sv_prof(entry=(), ramp=(), **extra):
+    return _sa_ap.ApproachProfile.from_dict(
+        {"config": list(_SV_CFG), "entry": [list(b) for b in entry], "ramp": [list(b) for b in ramp], **extra})
+
+
+# The run clock: a stamp one float step short of a bin's edge reads into that
+# bin (the age slack), the age at the entry instant is 0, not unknown; a
+# stored live run with no entry stamp reads unknown.
+_SV_T = 1.7e9
+_sv_c = _sa_ap.ApproachProfile()
+for _sv_k, _sv_split in enumerate([(0.0, 0.0), (0.53, 0.0), (0.53, 0.0)]):
+    _sv_obs(_sv_c, 1.2, _sv_split, _SV_T + (_sv_k - 1) * 300.0)
+_sv_c_age0 = _sv_c.age_h(_SV_T)
+_sv_obs(_sv_c, 1.2, (0.53, 0.0), float(np.nextafter(_SV_T + 600.0, 0.0)))
+R.check(
+    "approach clock: a stamp one float step before a bin's edge reads into that bin; the age at the entry "
+    "instant is 0.0; a stored live run without its entry stamp reads not running",
+    [len(b) for b in _sv_c.entry[:3]] == [1, 1, 1] and _sv_c_age0 == 0.0
+    and _sv_prof(running=True).running is None and _sv_prof(running=True, entered_s=_SV_T).running is True,
+    f"entry {[len(b) for b in _sv_c.entry[:3]]} age0 {_sv_c_age0} running {_sv_prof(running=True).running}",
+)
+
+# The profile's shape: two hours of entry bins, fifteen minutes of ramp
+# bins, nine samples a bin (the latest), and a stored 0.0 kW cell is a sample (only a negative one is not).
+_sv_deep = _sv_prof(entry=[[1.0] * 3 + [2.0] * 9], ramp=[[0.0, -1.0, 1.0]])
+R.check(
+    "approach profile: the entry spans two hours and the ramp fifteen minutes, a bin keeps its latest nine samples, a stored 0.0 cell is "
+    "kept and a negative one dropped",
+    len(_sa_ap.ApproachProfile().entry) * _sa_ap.BIN_MIN == 120.0
+    and len(_sa_ap.ApproachProfile().ramp) * _sa_ap.BIN_MIN == 15.0
+    and list(_sv_deep.entry[0]) == [2.0] * 9 and list(_sv_deep.ramp[0]) == [0.0, 1.0],
+    f"bins {len(_sa_ap.ApproachProfile().entry)} bin0 {list(_sv_deep.entry[0])} ramp0 {list(_sv_deep.ramp[0])}",
+)
+
+# Reading levels: a bin exactly at the floor's tolerance ends the profile;
+# no floor (0.0) or no profile reads none. Null: the same bins one step
+# above the edge read a level each.
+_SV_EDGE = (1.0 + 0.15) * 0.53
+_sv_at = _sv_prof(entry=[[_SV_EDGE] * 3, [1.0] * 3], ramp=[[_SV_EDGE] * 3])
+_sv_above = _sv_prof(entry=[[_SV_EDGE + 0.01] * 3, [1.0] * 3], ramp=[[_SV_EDGE + 0.01] * 3])
+R.check(
+    "approach levels: a bin at the tolerance's edge ends the entry and the ramp (null: one above reads a level "
+    "each); a zero floor and no profile read none",
+    _sa_ap.entry_levels(_sv_at, 0.53, 0.15).size == 0 and _sa_ap.ramp_levels(_sv_at, 0.53, 0.15).size == 0
+    and _sa_ap.entry_levels(_sv_above, 0.53, 0.15).size == 2 and _sa_ap.ramp_levels(_sv_above, 0.53, 0.15).size == 1
+    and _sa_ap.entry_levels(_sv_above, 0.0, 0.15).size == 0 and _sa_ap.ramp_levels(_sv_above, 0.0, 0.15).size == 0
+    and _sa_ap.entry_levels(None, 0.53, 0.15).size == 0 and _sa_ap.ramp_levels(None, 0.53, 0.15).size == 0,
+    f"at {_sa_ap.entry_levels(_sv_at, 0.53, 0.15)} above {_sa_ap.entry_levels(_sv_above, 0.53, 0.15)}",
+)
+
+# A hot-water charge straight after a space run is no wind-down sample: it
+# asks something. Null: the same interval asking nothing is one.
+_sv_runs = []
+for _sv_dhw in (1.0, 0.0):
+    _sv_p = _sa_ap.ApproachProfile()
+    _sv_obs(_sv_p, 0.02, (0.0, 0.0), _SV_T)
+    _sv_obs(_sv_p, 1.2, (0.53, 0.0), _SV_T + 300.0)
+    _sv_runs.append((_sv_obs(_sv_p, 1.5, (0.0, _sv_dhw), _SV_T + 600.0), len(_sv_p.ramp[0])))
+R.check(
+    "a charge right after a space run folds no ramp sample; the same interval asking nothing does",
+    _sv_runs == [(None, 0), ("ramp", 1)],
+    str(_sv_runs),
+)
+
+# runs.received at its edges: an entry with no ramp learned is still read; a
+# shipped level above the entry's stays as shipped; a step exactly at the
+# running rule's draw is no run (edge_count's rule). Null: one above it is.
+# A step whose hot water already fills p_max takes no excess, never less than
+# shipped; an entry bin under the level adds no energy below it.
+_SV_BIN_H = _sa_ap.BIN_MIN / 60.0
+_sv_ent = _sa_runs.Approach(np.array([1.25, 1.0]), np.zeros(0), 0.0, _SV_BIN_H)
+_SV_RUN = _sa_runs.MIN_RUNNING_DRAW_KW
+_sv_rx = [_sa_runs.received(np.array([0.0, q]), 0.0, _sv_ent, dt=_SV_BIN_H, p_max=3.0)[1]
+          for q in (0.53, 2.0, _SV_RUN, _SV_RUN + 0.01)]
+_sv_full = _sa_runs.received(np.array([0.0, 0.53]), np.array([0.0, 1.0]), _sv_ent, dt=_SV_BIN_H, p_max=1.2)[1]
+_sv_kwh = _sa_runs.Approach(np.array([1.25, 0.4]), np.zeros(0), 0.0, _SV_BIN_H).entry_kwh(0.53)
+R.check(
+    "runs.received: an entry with no ramp is read; a level above the entry's stays shipped; a step at the "
+    "running rule's draw is no entry (null: above it is); a step whose hot water fills p_max stays shipped; an "
+    "entry bin under the level adds no energy",
+    abs(_sv_rx[0] - 1.25) < 1e-12 and _sv_rx[1] == 2.0 and _sv_rx[2] == _SV_RUN
+    and abs(_sv_rx[3] - 1.25) < 1e-12 and _sa_runs.edge_count(np.array([0.0, _SV_RUN])) == 0
+    and _sv_full == 0.53 and abs(_sv_kwh - (1.25 - 0.53) * _SV_BIN_H) < 1e-12,
+    f"{_sv_rx} full {_sv_full} kwh {_sv_kwh}",
+)
+
+# The solve's reader: no window, or evidence keyed to another configured
+# range, reads no approach; an entry learned with no wind-down (every pause
+# at standby) is read; a published schedule that is empty or absent is
+# returned as it is. Null: the same window under its own range reads one.
+_sv_ne, _sv_net = _sa_learned(ramp=0.02)
+_sv_ne_a = _sa_dr.solve_approach(_sv_ne, _SA_P, _sv_net)
+_sv_empty: list = []
+_sv_now = datetime.fromtimestamp(_sa_t, timezone.utc)
+R.check(
+    "solve_approach: none without a window or under another configured range (null: its own reads one); an "
+    "entry with no ramp learned is read; an empty or absent published schedule is returned as it is",
+    _sa_dr.solve_approach(None, _SA_P, _sa_t) is None
+    and _sa_dr.solve_approach(_sa_d, _sa_NS(min_electrical_power=0.6, max_electrical_power=3.0), _sa_t) is None
+    and _sa_dr.solve_approach(_sa_d, _SA_P, _sa_t) is not None
+    and _sv_ne_a is not None and _sv_ne_a.ramp.size == 0 and _sv_ne_a.entry.size > 0
+    and _sa_dr.received_schedule(_sa_d, _SA_P, _sv_empty, _sv_empty, _sv_now, 0.25) is _sv_empty
+    and _sa_dr.received_schedule(_sa_d, _SA_P, None, None, _sv_now, 0.25) is None,
+    f"no-ramp {_sv_ne_a}",
+)
+
+# 1. The objective: _shipped_and_received hands the true objective the received
+# draw, and a descent and an install with no approach the shipped one.
+_sa_opt = _sa_om.HeatPumpOptimizer(
+    _sa_om.ThermalModel(_sa_dc.replace(_sa_om.ThermalParameters(), min_electrical_power=0.53, max_electrical_power=3.0)),
+    _sa_dc.replace(_sa_om.OptimizationConfig(), clamp_planned_levels=True))
+_sa_opt._approach = _sa_a
+_sa_sr = _sa_om._shipped_and_received(_sa_opt, _sa_plan, None, None)
+_sa_sd = _sa_om._shipped_and_received(_sa_opt, _sa_plan, None, None, "relaxed")
+_sa_opt._approach = None
+_sa_s0 = _sa_om._shipped_and_received(_sa_opt, _sa_plan, None, None)
+R.check(
+    "the true objective's received draw is runs.received of the shipped plan; a descent and no approach "
+    "receive the shipped array itself",
+    np.array_equal(_sa_sr[2], _sa_got) and _sa_sr[0] is _sa_plan and _sa_sd[2] is _sa_plan and _sa_s0[2] is _sa_plan,
+    f"{_sa_sr[2]}",
+)
+
+# The published trajectory simulates the received draw the objective scored,
+# on every plant row the received draw reaches (D12, owner order 2026-12-04/05).
+# The simulation whose room trajectory a full solve publishes is runs.received
+# of the plan it ships, through a priced stop's share where the solve scored one
+# (duty_legs.delivered_space). Each row learns its approach at its own floor
+# (series D scaled), so no row reads as another configured range. Null per row:
+# with no approach the walk simulates the shipped plan, through the same share.
+from unittest import mock as _sa_mk  # noqa: E402
+from heatpump_optimizer import duty_legs as _sa_dl  # noqa: E402
+
+_SA_TP, _SA_MOD = _sa_om.ThermalParameters, {"min_electrical_power": 0.53, "max_electrical_power": 3.0}
+
+
+def _sa_scaled(params):
+    """Five series-D runs scaled to ``params``' floor: the window, the time after, solve_approach's answer."""
+    d, k = _sa_dr.DrawRange(), params.min_electrical_power / 0.53
+    t = _sa_feed(d, [(0.02, 0.0, 0.0)], params=params)
+    for _ in range(5):
+        t = _sa_feed(d, [(w * k, a * k, h) for w, a, h in _sa_run()], t, params)
+    return d, t, _sa_dr.solve_approach(d, params, t)
+
+
+def _sa_solve(approach, params, cfg=None, branch=False, out_c=9.0):
+    """One full ``optimize`` of ``params``' plant. It returns the shipped plans, the space draw its published
+    walk simulated and the stop's availability it scored. It also returns the branch flag each ``_lowest_arm``
+    call ran with, the entry energy each ``runs.candidates`` call booked, and the objective pair (with its args) each
+    ``_multi_start_minimize`` call descended on."""
+    opt = _sa_om.HeatPumpOptimizer(
+        _sa_om.ThermalModel(params), cfg or _sa_dc.replace(_sa_om.OptimizationConfig(), clamp_planned_levels=True))
+    n, seen, arms, booked, pairs = opt.config.n_steps, [], [], [], []
+    real, real_dhw, real_owd, real_lo, real_cand, real_msm = (
+        opt.model.simulate_trajectory, opt.model.simulate_trajectory_with_dhw, opt._optimize_with_dhw,
+        _sa_om._lowest_arm, _sa_runs.candidates, _sa_om._multi_start_minimize)
+
+    def msm(objective, candidates, bounds, args=(), *a, **k):
+        pairs.append((objective, k.get("batch_objective"), args))
+        return real_msm(objective, candidates, bounds, args, *a, **k)
+
+    def spy(sim, key):
+        def run(*a, **k):
+            out = sim(*a, **k)
+            seen.append((np.array(k.get(key)), [np.asarray(o) for o in out if o is not None]))
+            return out
+        return run
+
+    # A combi store's walk is the joint one, and its room, fed from the store through the valve, can
+    # read the same on another space draw: the store's trajectory identifies the walk too.
+    opt.model.simulate_trajectory = spy(real, "power_schedule")
+    opt.model.simulate_trajectory_with_dhw = spy(real_dhw, "space_power_schedule")
+    if branch:  # every descent arm through every stage call, forced as the R11-SEAM-solver-coopt checks force it
+        opt._optimize_with_dhw = lambda h, planner: real_owd(_hdr_with(h, branch_descents=True), planner)
+    state = _sa_om.ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=out_c)
+    inputs = solve_inputs(initial_state=state, prices=0.2 + 0.1 * np.sin(np.arange(n) * 4 * np.pi / n),
+                          outdoor_temps=np.full(n, out_c), start_time=datetime(2026, 1, 10, tzinfo=timezone.utc))
+    with _sa_mk.patch.object(_sa_om, "_lowest_arm", lambda o, through, b: arms.append(b) or real_lo(o, through, b)), \
+            _sa_mk.patch.object(_sa_runs, "candidates", lambda *a, **k: booked.append(k.get("entry_kwh")) or real_cand(*a, **k)), \
+            _sa_mk.patch.object(_sa_om, "_multi_start_minimize", msm):
+        result = opt.optimize(inputs=_sa_dc.replace(inputs, approach=approach))
+    # The published simulation: the call whose room trajectory, and store trajectory where one is
+    # published, the result carries.
+    room, store = np.asarray(result.room_temp_trajectory), np.asarray(result.buffer_temp_trajectory)
+    published = [p for p, out in seen if np.array_equal(out[0], room)
+                 and (store.size == 0 or any(np.array_equal(o, store) for o in out))]
+    hot = result.dhw_power_schedule is not None and len(result.dhw_power_schedule) > 0
+    return _sa_NS(space=np.asarray(result.power_schedule), hot=hot,
+                  dhw=np.asarray(result.dhw_power_schedule, dtype=float) if hot else np.zeros(n),
+                  published=published[-1] if published else None, avail=opt._space_avail,
+                  floor=_sa_om._duty_floor(opt), arms=arms, booked=booked, pairs=pairs, opt=opt)
+
+
+def _sa_walked(s, approach, p_max):
+    """What a published walk simulates: runs.received of the shipped plan, then a scored stop's share."""
+    got = _sa_runs.received(s.space, s.dhw, approach, dt=0.25, p_max=p_max)
+    return got if s.avail is None or not s.hot else _sa_dl.delivered_space(got, s.dhw, s.avail, s.floor)
+
+
+_sa_dsc = _sa_om.OptimizationConfig(cycling_cost=0.3)
+_sa_dsc.duty_switch_stop_probability, _sa_dsc.duty_switch_off_seconds = (1.0, 0.0), (501.0, 0.0)
+_sa_dsc.duty_switch_unlatched = (False, False)
+# name, plant, solve options. The buffer row's house is at 0 C: at 9 C its buffer carries the day and no run ships.
+_SA_ROWS = [
+    ("space-only solve", _SA_TP(dhw_enabled=False, **_SA_MOD), {}),
+    ("hot-water solve", _SA_TP(dhw_enabled=True, **_SA_MOD), {}),
+    ("combi hot-water store", _SA_TP(
+        dhw_combi_tank_enabled=True, combi_dhw_effectiveness=0.85, combi_potable_volume_l=40.0, buffer_tank_volume=504.0,
+        mixing_valve_mode="smart_write", dhw_enabled=True, dhw_tank_volume=200.0, **_SA_MOD), {}),
+    ("buffer tank behind a valve", _SA_TP(buffer_tank_volume=750.0, mixing_valve_mode="manual", **_SA_MOD), {"out_c": 0.0}),
+    ("two zones behind a mixing valve", _SA_TP(
+        two_zone_enabled=True, buffer_tank_volume=750.0, mixing_valve_mode="manual", **_SA_MOD), {}),
+    ("secondary heat: a wood tank beside two zones", _SA_TP(
+        two_zone_enabled=True, mixing_valve_mode="manual", buffer_tank_volume=750.0, wood_tank_configured=True,
+        wood_tank_volume=500.0, **_SA_MOD), {"out_c": 0.0}),
+    ("on/off pump, min == max", _SA_TP(min_electrical_power=1.25, max_electrical_power=1.25), {}),
+    ("duty-cycle reading: no start price, levels unclamped", _SA_TP(dhw_enabled=False, **_SA_MOD),
+     {"cfg": _sa_dc.replace(_sa_om.OptimizationConfig(), cycling_cost=0.0, clamp_planned_levels=False)}),
+    ("each descent arm under a priced stop, branch_descents=True", _SA_TP(
+        buffer_tank_volume=750.0, mixing_valve_mode="none", dhw_enabled=True, min_electrical_power=1.5,
+        max_electrical_power=5.5), {"cfg": _sa_dsc, "branch": True}),
+]
+_sa_plants = {}
+for _sa_name, _sa_p, _sa_kw in _SA_ROWS:
+    _sa_rd, _sa_rt, _sa_ra = _sa_scaled(_sa_p)
+    _sa_s1, _sa_s0 = _sa_solve(_sa_ra, _sa_p, **_sa_kw), _sa_solve(None, _sa_p, **_sa_kw)
+    _sa_plants[_sa_name] = (_sa_p, _sa_rd, _sa_rt, _sa_ra, _sa_s1, _sa_s0)
+    _sa_pm = _sa_p.max_electrical_power
+    R.check(
+        f"the published trajectory simulates runs.received of the shipped plan; with no approach, the shipped "
+        f"plan ({_sa_name})",
+        _sa_ra is not None and _sa_s1.published is not None and _sa_s0.published is not None
+        and np.allclose(_sa_s1.published, _sa_walked(_sa_s1, _sa_ra, _sa_pm))
+        and not np.allclose(_sa_s1.published, _sa_walked(_sa_s1, None, _sa_pm))
+        and np.allclose(_sa_s0.published, _sa_walked(_sa_s0, None, _sa_pm))
+        and float(np.max(_sa_s1.published)) <= _sa_pm + 1e-9
+        and (all(_sa_s1.arms + _sa_s0.arms) if _sa_kw.get("branch") else not any(_sa_s1.arms + _sa_s0.arms))
+        and bool(_sa_s1.arms) == bool(_sa_s0.arms) == _sa_s1.hot,
+        f"published {None if _sa_s1.published is None else np.round(_sa_s1.published[:8], 3)} shipped "
+        f"{np.round(_sa_s1.space[:8], 3)} arms {_sa_s1.arms}",
+    )
+
+# Unengaged (no start price, levels unclamped) the multi-start descends on the
+# true objective and its batch twin, both on the received draw: the batch is the
+# scalar objective row for row under the approach, and the approach moves both.
+# Null: the same pair with the optimizer's approach cleared.
+_sa_ue1 = _sa_plants["duty-cycle reading: no start price, levels unclamped"][4]
+_sa_uo, _sa_ub, _sa_ua = _sa_ue1.pairs[0] if _sa_ue1.pairs else (None, None, ())
+_sa_um = np.stack([_sa_ue1.space, np.roll(_sa_ue1.space, 4), np.full_like(_sa_ue1.space, 0.53)])
+_sa_uv1 = None if _sa_ub is None else (_sa_ub(_sa_um, *_sa_ua), [_sa_uo(r, *_sa_ua) for r in _sa_um])
+_sa_ue1.opt._approach = None
+_sa_uv0 = None if _sa_ub is None else (_sa_ub(_sa_um, *_sa_ua), [_sa_uo(r, *_sa_ua) for r in _sa_um])
+R.check(
+    "unengaged, the batch objective is the scalar objective row for row on the received draw; the approach "
+    "moves both (null: the pair with no approach)",
+    _sa_uv1 is not None and np.allclose(_sa_uv1[0], _sa_uv1[1], rtol=1e-12, atol=1e-9)
+    and np.allclose(_sa_uv0[0], _sa_uv0[1], rtol=1e-12, atol=1e-9) and not np.allclose(_sa_uv1[0], _sa_uv0[0]),
+    f"{_sa_uv1} null {_sa_uv0}",
+)
+
+# The run generator books the entry energy runs.received adds: each bin's excess
+# under the configured maximum. So an on/off pump (min == max), whose received
+# entry is capped at its level, books none and its band stamp shows none, while
+# a modulating one books the entry's. Null: no approach books nothing.
+_sa_ofp, _sa_ofd, _sa_oft, _sa_ofa, _sa_of1, _sa_of0 = _sa_plants["on/off pump, min == max"]
+_sa_mdp, _, _, _sa_mda, _sa_md1, _sa_md0 = _sa_plants["space-only solve"]
+_sa_ofband = _sa_dr.solve_band(_sa_ofd, _sa_ofp, _sa_NS(plan_writes_power=lambda: False), _sa_oft).as_dict()
+R.check(
+    "the run generator books the entry energy runs.received adds: none on an on/off pump (min == max), whose "
+    "band stamp shows none, nor one read at a level above its maximum (never a negative entry), the entry's "
+    "above the floor on a modulating one; none with no approach",
+    bool(_sa_of1.booked) and all(b == 0.0 for b in _sa_of1.booked) and _sa_ofa.entry_kwh(1.25) > 0.0
+    and _sa_ofband["approach_kwh"] == 0.0 and _sa_ofa.entry_kwh(2.0, 1.25) == 0.0
+    and bool(_sa_md1.booked) and all(b == _sa_mda.entry_kwh(_sa_runs.floor_kw(0.53)) > 0.0 for b in _sa_md1.booked)
+    and all(b == 0.0 for b in _sa_of0.booked + _sa_md0.booked),
+    f"on/off {_sa_of1.booked[:2]} band {_sa_ofband['approach_kwh']} modulating {_sa_md1.booked[:2]} null {_sa_md0.booked[:2]}",
+)
+
+# 7, the coordinator's wiring: the pending prediction it files for the live
+# step carries the expected draw (the accuracy sample's predicted power, the
+# cost error, the defrost derate's delivered ratio), and the day-ahead promise
+# is costed on the received schedule. Null: the same coordinator with no
+# learned approach files the shipped total and the shipped schedule.
+def _sa_coord(runs_n, **config):
+    """A coordinator whose window learned ``runs_n`` series-D runs, scaled to its own floor."""
+    c = _t2_coord(**config)
+    params = getattr(c, "_ctx", c)._thermal_params
+    k = params.min_electrical_power / 0.53
+    t = _sa_feed(c._accuracy.draw, [(0.02, 0.0, 0.0)], params=params)
+    for _ in range(runs_n):
+        t = _sa_feed(c._accuracy.draw, [(d * k, a * k, h) for d, a, h in _sa_run()], t, params)
+    c._current_action = {**c._current_action, "power": params.min_electrical_power, "dhw_power": 0.0}
+    c._pending_prediction = None
+    with _sa_frozen_now(t):
+        c._record_accuracy()
+    return c, params.min_electrical_power
+
+
+import contextlib as _sa_cl  # noqa: E402
+from unittest import mock as _sa_mock  # noqa: E402
+
+
+@_sa_cl.contextmanager
+def _sa_frozen_now(epoch_s):
+    """The coordinator's clock at ``epoch_s``: the learned run's clock reads it."""
+    at = datetime.fromtimestamp(epoch_s, tz=timezone.utc)
+    with _sa_mock.patch("heatpump_optimizer.coordinator.dt_util.now", lambda *a: at):
+        yield
+
+
+_sa_c1, _sa_f = _sa_coord(5)
+_sa_c0, _ = _sa_coord(0)
+_sa_pend1, _sa_pend0 = _sa_c1._pending_prediction["power"], _sa_c0._pending_prediction["power"]
+
+
+def _sa_promise(c, f):
+    """The space schedule the coordinator files as the day-ahead promise of a plan with one run."""
+    seen = []
+    c._mode = "auto"
+    c._file_dhw_lead_predictions = lambda *a: None
+    c._accuracy.note_promise = lambda *a: seen.append(list(a[3]))
+    plan = _sa_NS(sensor_trajectory=lambda _two: [21.0] * 5, power_schedule=[0.0, f, 0.0, 0.0, 0.0],
+                           dhw_power_schedule=[0.0] * 5, prices=[0.1] * 5)
+    c._file_lead_predictions(plan, datetime(2026, 1, 10, tzinfo=timezone.utc))
+    return seen[0] if seen else None
+
+
+_sa_prom1, _sa_prom0 = _sa_promise(_sa_c1, _sa_f), _sa_promise(_sa_c0, _sa_f)
+R.check(
+    "the coordinator files the expected draw as the interval's predicted power, above the shipped floor on an "
+    "entry, and the promise costed on the received schedule; with no learned approach the shipped total and "
+    "the shipped schedule",
+    _sa_pend1 > 1.5 * _sa_f and _sa_pend0 == _sa_f
+    and _sa_prom1 is not None and _sa_prom1[1] > 1.5 * _sa_f and _sa_prom0 == [0.0, _sa_f, 0.0, 0.0, 0.0],
+    f"pending {_sa_pend1} null {_sa_pend0} floor {_sa_f} promise {_sa_prom1} null {_sa_prom0}",
+)
+
+# The COP fold of the interval the coordinator filed inside the approach reads
+# it as off its ask; the same fold with no learned approach does not.
+def _sa_cop(c):
+    c._measured_power = 1.2
+    return c._fold_measured_cop(c._accuracy.draw)
+
+
+_sa_cop1, _sa_cop0 = _sa_cop(_sa_c1), _sa_cop(_sa_c0)
+# A charge between two space runs moves the run clock (``fold``'s ``charged``):
+# the run after it is an entry, its sample inside the profile adds no window pair.
+_sa_ch = _sa_dr.DrawRange.from_dict(_sa_d.as_dict())
+_sa_cht = _sa_feed(_sa_ch, [(0.53, 0.53, 0.0)] * 2, _sa_t)
+_sa_dr.fold(_sa_ch, 1.4, (0.0, 1.0), _SA_P, frozen=False, distorted=False, defrost=False, span=_sa_dr.Span(_sa_cht, _sa_cht + 300, True))
+_sa_chn = len(_sa_ch.samples)
+_sa_feed(_sa_ch, [(1.25, 0.53, 0.0)], _sa_cht + 300)
+R.check(
+    "the COP fold refuses the interval filed inside the approach as off its ask, and not with none learned; a "
+    "charge between two space runs leaves the second an entry",
+    _sa_cop1 == _SA_OFF_ASK and _sa_cop0 != _SA_OFF_ASK and len(_sa_ch.samples) == _sa_chn
+    and _sa_ch.approach.entered_s == _sa_cht + 300,
+    f"cop {_sa_cop1} null {_sa_cop0} pairs {_sa_chn}->{len(_sa_ch.samples)}",
+)
+
+# The fabric learner's tracking gate reads the expected draw: an entry metered
+# at series D's first-step level is kept (the metered figure, less no hot
+# water); with no learned approach the same reading is tracking and skipped.
+def _sa_fabric(runs_n):
+    c, f = _sa_coord(runs_n, heat_pump_power_entity="sensor.hp_power")
+    c._measured_power = 1.2 * f / 0.53
+    return c._interval_space_power(), c._measured_power
+
+
+_sa_fab1, _sa_fab0 = _sa_fabric(5), _sa_fabric(0)
+R.check(
+    "the fabric interval of an entry inside the learned approach keeps its metered space figure; with none "
+    "learned the tracking gate skips it (spike s3)",
+    _sa_fab1[0] == _sa_fab1[1] and _sa_fab0[0] is None,
+    f"kept {_sa_fab1} null {_sa_fab0}",
+)
+
+# The power meter row (D12): the coordinator's own fold (_record_accuracy, the
+# pending prediction's split and the meter read at its close) learns the
+# approach where a meter is mapped. Where none is (_measured_power None, as the
+# power reading leaves it) it learns none, so every solve reads no approach, and
+# its run clock still runs. A dwell the meter saw on hot water moves only the
+# clock, so a space run after a charge is an entry on either row.
+def _sa_cycle(c, split, drawn, t, charged=False):
+    """One settled interval through the coordinator's fold: filed at ``t``, the meter read at ``t`` + 5 min."""
+    c._pending_prediction = {"when": datetime.fromtimestamp(t, timezone.utc), "split": split,
+                             "power": sum(split), "flow_command": None, "mode": None}
+    c._measured_power = drawn
+    with _sa_frozen_now(t + _SA_STEP_S), _sa_mk.patch("heatpump_optimizer.heat_energy.ran_hot_water", lambda a: charged):
+        c._record_accuracy()
+    return t + _SA_STEP_S
+
+
+def _sa_metered(mapped):
+    c = _t2_coord(**({"heat_pump_power_entity": "sensor.hp_power"} if mapped else {}))
+    params = getattr(c, "_ctx", c)._thermal_params
+    k, read = params.min_electrical_power / 0.53, (lambda kw: kw) if mapped else (lambda kw: None)
+    t = _sa_cycle(c, (0.0, 0.0), read(0.02), 1.0e9)
+    for _ in range(5):
+        for w, a, h in _sa_run():
+            t = _sa_cycle(c, (a * k, h), read(w * k), t)
+    learned = _sa_dr.solve_approach(c._accuracy.draw, params, t)
+    t = _sa_cycle(c, (0.53 * k, 0.0), read(0.53 * k), t)
+    t = _sa_cycle(c, (0.0, 1.0), read(1.4 * k), t, charged=True)
+    entry = t
+    _sa_cycle(c, (0.53 * k, 0.0), read(1.25 * k), t)
+    return learned, c._accuracy.draw.approach.entered_s == entry, c._accuracy.draw.approach.running
+
+
+_sa_mt1, _sa_mt0 = _sa_metered(True), _sa_metered(False)
+R.check(
+    "the coordinator's fold learns the approach with a power meter mapped and none with it omitted, whose run "
+    "clock still runs; a space run after a dwell the meter saw on hot water is an entry on both",
+    _sa_mt1[0] is not None and _sa_mt1[0].entry.size > 0 and _sa_mt1[1]
+    and _sa_mt0[0] is None and _sa_mt0[1] and _sa_mt0[2] is True,
+    f"mapped {_sa_mt1} omitted {_sa_mt0}",
+)
+
+# The plan's band stamp carries the learned entry energy, and the status
+# sensor's pump_min_power row shows it. Null: none learned stamps None.
+from heatpump_optimizer import sensor as _sa_sensor  # noqa: E402
+
+_SA_CAP = _sa_NS(plan_writes_power=lambda: False)
+_sa_band1 = _sa_dr.solve_band(_sa_d, _SA_P, _SA_CAP, _sa_t).as_dict()
+_sa_band0 = _sa_dr.solve_band(_sa_none, _SA_P, _SA_CAP, 1e9).as_dict()
+R.check(
+    "the solve band stamps the learned entry energy above the floor and pump_min_power shows it; none learned "
+    "stamps None",
+    abs(_sa_band1["approach_kwh"] - round(_sa_a.entry_kwh(0.53), 3)) < 1e-9 and _sa_band0["approach_kwh"] is None
+    and _sa_sensor._pump_min_power(_sa_band1)["pump_min_power"]["approach_kwh"] == _sa_band1["approach_kwh"],
+    f"{_sa_band1['approach_kwh']} null {_sa_band0['approach_kwh']}",
+)
+
+# Under a priced stop the received draw passes through the stop's share after
+# the approach (design note s6): delivered_space of runs.received, never the
+# reverse. Null: with no approach it is delivered_space of the shipped plan.
+from heatpump_optimizer import duty_legs as _sa_legs  # noqa: E402
+
+_sa_opt._approach = _sa_a
+_sa_hw = np.array([0.0, 0.0, 1.0, 0.0])
+_sa_av = np.array([1.0, 0.5, 1.0, 1.0])
+_sa_st = _sa_om._shipped_and_received(_sa_opt, _sa_plan, _sa_hw, _sa_av)[2]
+_sa_want = _sa_legs.delivered_space(_sa_runs.received(_sa_plan, _sa_hw, _sa_a, dt=0.25, p_max=3.0), _sa_hw, _sa_av, _sa_om._duty_floor(_sa_opt))
+_sa_opt._approach = None
+_sa_st0 = _sa_om._shipped_and_received(_sa_opt, _sa_plan, _sa_hw, _sa_av)[2]
+R.check(
+    "under a priced stop the received draw is the stop's share of the approach's draw; with no approach, of "
+    "the shipped plan",
+    np.array_equal(_sa_st, _sa_want) and not np.array_equal(_sa_st, _sa_st0)
+    and np.array_equal(_sa_st0, _sa_legs.delivered_space(_sa_plan, _sa_hw, _sa_av, _sa_om._duty_floor(_sa_opt))),
+    f"{_sa_st} vs {_sa_st0}",
+)
+
+# 5. The generator: with no approach the masks are the base's; with one, a
+# run out of a pause books the entry's energy, so the committed plan runs
+# fewer floor steps for the same relaxed energy.
+_sa_q, _sa_pr = np.full(12, 0.3), np.linspace(0.1, 0.3, 12)
+_sa_m0 = _sa_runs.candidates(_sa_q, _sa_pr, 0.53, 3.0, 0.05, dt=0.25)
+_sa_m00 = _sa_runs.candidates(_sa_q, _sa_pr, 0.53, 3.0, 0.05, dt=0.25, entry_kwh=0.0)
+_sa_m1 = _sa_runs.candidates(_sa_q, _sa_pr, 0.53, 3.0, 0.05, dt=0.25, entry_kwh=_sa_a.entry_kwh(0.53))
+# Rule: a mask's energy is its floor steps at 0.53 kW x 0.25 h plus the entry's
+# energy per run begun out of a pause; the commit ends within half a floor step
+# of the relaxed plan's 0.9 kWh. Null: the same rule on the base masks with no entry.
+def _sa_energy(mask, entry):
+    begun = int(np.sum(mask & ~np.r_[False, mask[:-1]]))
+    return float(mask.sum()) * 0.53 * 0.25 + begun * entry
+
+
+R.check(
+    "runs.commit: no entry energy leaves the masks equal; with the learned entry the tightest mask's floor "
+    "steps plus one entry per run out of a pause meet the relaxed energy within half a floor step",
+    all(np.array_equal(a, b) for a, b in zip(_sa_m0, _sa_m00)) and len(_sa_m0) == len(_sa_m00)
+    and abs(_sa_energy(_sa_m1[0], _sa_a.entry_kwh(0.53)) - 0.9) <= 0.53 * 0.25 / 2
+    and abs(_sa_energy(_sa_m0[0], 0.0) - 0.9) <= 0.53 * 0.25 / 2 and int(_sa_m1[0].sum()) < int(_sa_m0[0].sum()),
+    f"{[int(m.sum()) for m in _sa_m0]} vs {[int(m.sum()) for m in _sa_m1]}, "
+    f"energy {_sa_energy(_sa_m1[0], _sa_a.entry_kwh(0.53))}",
+)
+
+# 7. The axis: the expected draw at an entry is the received total, which the
+# accuracy sample pairs with the meter; the COP judge refuses the interval; an
+# entry sample inside the profile adds no pair to the window. Null: no profile.
+_sa_e = _sa_dr.DrawRange.from_dict(_sa_d.as_dict())
+_sa_exp = _sa_dr.expect(_sa_e, (0.53, 0.0), _SA_P, _sa_t, 0.25)
+_sa_in = _sa_dr.inside_approach(_sa_e)
+_sa_n = _sa_dr.DrawRange.from_dict(_sa_none.as_dict())
+_sa_exp0 = _sa_dr.expect(_sa_n, (0.53, 0.0), _SA_P, 1e9, 0.25)
+_sa_pairs = len(_sa_e.samples)
+_sa_feed(_sa_e, [(1.25, 0.53, 0.0)], _sa_t)
+R.check(
+    "the expected draw of an entry step is the received total and flags the step inside the approach; the "
+    "COP judge refuses it as off its ask; its sample adds no window pair. Null: no profile expects the "
+    "shipped total, flags nothing, and the judge reads the floor as before",
+    abs(_sa_exp - float(np.mean(_sa_a.entry[:3]))) < 1e-9 and _sa_in == _sa_exp
+    and _SaCop.judge_floor(_sa_exp, 1.2, _sa_NS(flow_lift_power_floor_kw=0.2, min_electrical_power=0.53, max_electrical_power=3.0), None, False, True) == _SA_OFF_ASK
+    and _SaCop.judge_floor(_sa_exp, 1.2, _sa_NS(flow_lift_power_floor_kw=0.2, min_electrical_power=0.53, max_electrical_power=3.0), None, False, False) is None
+    and len(_sa_e.samples) == _sa_pairs
+    and _sa_exp0 == 0.53 and _sa_dr.inside_approach(_sa_n) is None,
+    f"expected {_sa_exp} null {_sa_exp0} pairs {_sa_pairs}->{len(_sa_e.samples)}",
+)
+
+# 8. The solve's wiring. Both coordinator roads into the optimizer are the
+# scheduled record and the what-if scratch solve. Each hands SolveInputs the
+# profile draw_range.solve_approach reads off the coordinator's own window,
+# for that road's params, at the solve's instant. The optimizer prices that
+# field (inputs.approach) and nothing else. Null: a coordinator that learned
+# no runs hands None on both roads.
+from heatpump_optimizer import whatif as _sa_whatif  # noqa: E402
+from heatpump_optimizer.plan_step import plan_step_start as _sa_pss  # noqa: E402
+
+
+def _sa_roads(c):
+    """The approach each solve road hands the optimizer, each beside
+    solve_approach's own answer for that road's params at that instant."""
+    now = _sa_pss(dt_util.now())
+    horizon = c._forecast_arrays(now)
+    rec = c._solve_record(now, horizon)
+    config, params, state = c._solve_hubs(len(horizon.prices), banded=False)
+    w_inputs = c._whatif_solve({}, config, params, state, horizon, now, False)[1]
+    w_params = _sa_whatif.scratch_copies(config, params, {})[1]
+    return (rec.inputs.approach, _sa_dr.solve_approach(c._accuracy.draw, rec.params, now.timestamp()),
+            w_inputs.approach, _sa_dr.solve_approach(c._accuracy.draw, w_params, now.timestamp()))
+
+
+def _sa_same(a, b):
+    """Two profiles agree field by field, neither absent."""
+    return (a is not None and b is not None and np.array_equal(a.entry, b.entry)
+            and np.array_equal(a.ramp, b.ramp) and a.age_h == b.age_h and a.bin_h == b.bin_h)
+
+
+_sa_w1, _sa_w0 = _sa_roads(_sa_c1), _sa_roads(_sa_c0)
+R.check(
+    "the scheduled solve record and the what-if scratch solve hand the optimizer the approach solve_approach "
+    "reads off the coordinator's window at the solve's instant, a profile with entry levels; null: the "
+    "coordinator that learned no runs hands None on both roads",
+    _sa_same(_sa_w1[0], _sa_w1[1]) and _sa_same(_sa_w1[2], _sa_w1[3]) and _sa_w1[0].entry.size > 0
+    and _sa_w0 == (None, None, None, None),
+    f"record {_sa_w1[0]} want {_sa_w1[1]}; what-if {_sa_w1[2]} want {_sa_w1[3]}; null {_sa_w0}",
+)
+
+
 R.section("#3795: the seen-sets hold the persisted retention window")
 from plants import _t2_quarterly  # noqa: E402
 # -- #3795: the seen-sets hold the persisted retention window, no more -----
diff --git a/tests/features_surface.py b/tests/features_surface.py
index f1c3d7a5b8..6fdc7db69c 100644
--- a/tests/features_surface.py
+++ b/tests/features_surface.py
@@ -1011,6 +1011,71 @@ R.check(
     f"refused={_cr_refused} calls={_cr_away_coord.calls}",
 )
 
+# -- R11-MUTPIN-services: set_away needs a field, and forwards exactly the fields sent --
+_cr_away_schema = {}
+for _cr_name, _cr_data in (("empty", {}), ("active", {"active": True}), ("return_time", {"return_time": None})):
+    try:
+        _cr_away_schema[_cr_name] = _cr_svc.SERVICE_SCHEMA_SET_AWAY(_cr_data)
+    except _cr_svc.vol.Invalid as _cr_err:
+        _cr_away_schema[_cr_name] = f"Invalid: {_cr_err}"
+R.check(
+    "set_away's schema refuses a call carrying neither active nor return_time; null control, "
+    "each field alone passes through unchanged",
+    str(_cr_away_schema["empty"]).startswith("Invalid: at least one of active or return_time")
+    and _cr_away_schema["active"] == {"active": True}
+    and _cr_away_schema["return_time"] == {"return_time": None},
+    f"{_cr_away_schema}",
+)
+_cr_away_fwd = _CrAwayCoord()
+_cr_svc._loaded_coordinators = lambda hass, target_entry=None: [("e1", _cr_away_fwd)]
+try:
+    for _cr_data in ({"active": False}, {"active": True}, {"return_time": None},
+                     {"active": True, "return_time": None}):
+        _cr_aio.run(_cr_svc.handle_set_away(FakeHass(), _CrNS(data=_cr_data)))
+finally:
+    _cr_svc._loaded_coordinators = _cr_loaded
+R.check(
+    "set_away hands the coordinator exactly the fields the call carried: active alone (False and "
+    "True), return_time alone, and both",
+    _cr_away_fwd.calls == [{"active": False}, {"active": True}, {"return_time": None},
+                           {"active": True, "return_time": None}],
+    f"calls={_cr_away_fwd.calls}",
+)
+
+# -- R11-MUTPIN-services: apply_topology fills a missing tank volume only when it enables hot water --
+_CR_VOL, _CR_DHW_ON = _cr_svc.CONF_DHW_TANK_VOLUME, _cr_svc.CONF_DHW_ENABLED
+_CR_TOPO_ROWS = [
+    # (row, the call's dhw field, entry data extra, entry options, want volume option, want dhw option)
+    ("dhw on, no volume anywhere", {"dhw": True}, {}, {}, _cr_svc.DEFAULT_DHW_TANK_VOLUME, True),
+    ("dhw on, volume in options", {"dhw": True}, {}, {_CR_VOL: 150.0}, 150.0, True),
+    ("dhw on, volume in data only", {"dhw": True}, {_CR_VOL: 120.0}, {}, None, True),
+    ("dhw off, no volume anywhere", {"dhw": False}, {}, {}, None, False),
+    ("dhw off, volume in options", {"dhw": False}, {}, {_CR_VOL: 150.0}, 150.0, False),
+    ("no dhw field (null control)", {}, {}, {}, None, None),
+]
+_cr_topo_got = []
+_cr_loaded_entries = _cr_svc._loaded_entries
+try:
+    for _cr_row, _cr_field, _cr_extra, _cr_opts, _cr_want_vol, _cr_want_on in _CR_TOPO_ROWS:
+        _cr_t_entry = _CrEntry(data={**_FL_LC_DATA, **_cr_extra}, options=dict(_cr_opts))
+        _cr_written = []
+        _cr_t_hass = _CrNS(config_entries=_CrNS(
+            async_update_entry=lambda entry, options, _w=_cr_written: _w.append(dict(options))))
+        _cr_svc._loaded_entries = lambda hass, target_entry=None, _e=_cr_t_entry: [_e]
+        _cr_aio.run(_cr_svc.handle_apply_topology(
+            _cr_t_hass, _CrNS(data={"layout": "no_valve", **_cr_field})))
+        _cr_out = _cr_written[0] if len(_cr_written) == 1 else {}
+        _cr_topo_got.append((_cr_row, len(_cr_written), _cr_out.get(_CR_VOL), _cr_out.get(_CR_DHW_ON)))
+finally:
+    _cr_svc._loaded_entries = _cr_loaded_entries
+R.check(
+    "apply_topology writes the default tank volume only when the call enables hot water and no "
+    "volume is configured in options or data; disabling hot water writes no volume, and a call "
+    "without a dhw field touches neither key",
+    _cr_topo_got == [(r[0], 1, r[4], r[5]) for r in _CR_TOPO_ROWS],
+    f"{_cr_topo_got}",
+)
+
 # -- D7-s2-03 / ADR-003: a change publishes a new context; the held cutoff reads it --
 _cr_ctx = _cr_coord()
 _cr_old = _cr_ctx._ctx
diff --git a/tests/frontend.py b/tests/frontend.py
index 203bfdc8a9..a95a36d638 100644
--- a/tests/frontend.py
+++ b/tests/frontend.py
@@ -276,6 +276,98 @@ async def main() -> None:
         f"updated={res_stale_no_id.updated} created={res_stale_no_id.created}",
     )
 
+    # --- what each early return tells the user ----------------------------
+    # The log line is the whole user-facing outcome of these branches, so the
+    # level and wording are what the checks read.
+    async def _logged(hass, url=URL):
+        seen: list[logging.LogRecord] = []
+
+        class _All(logging.Handler):
+            def emit(self, record):
+                seen.append(record)
+
+        handler = _All(level=logging.DEBUG)
+        old_level = frontend._LOGGER.level
+        frontend._LOGGER.setLevel(logging.DEBUG)
+        frontend._LOGGER.addHandler(handler)
+        try:
+            await register(hass, url)
+        finally:
+            frontend._LOGGER.removeHandler(handler)
+            frontend._LOGGER.setLevel(old_level)
+        return seen
+
+    # Lovelace not set up yet (integration loaded first at startup): a debug
+    # note, never the INFO telling the user to add the resource by hand,
+    # which would be false a few seconds later.
+    seen = await _logged(types.SimpleNamespace(data={}))
+    check(
+        "absent lovelace data logs only the not-initialised debug note",
+        [r.levelno for r in seen] == [logging.DEBUG]
+        and "not initialised" in seen[0].getMessage(),
+        str([(r.levelname, r.getMessage()) for r in seen]),
+    )
+
+    # Object-style lovelace with no resources collection: the INFO naming the
+    # manual step, not a swallowed AttributeError reported as a failure.
+    seen = await _logged(
+        types.SimpleNamespace(
+            data={"lovelace": types.SimpleNamespace(mode="storage")}
+        )
+    )
+    check(
+        "object-style lovelace without resources gets the manual-add INFO, no warning",
+        [r.levelno for r in seen] == [logging.INFO]
+        and "resources unavailable" in seen[0].getMessage(),
+        str([(r.levelname, r.getMessage()) for r in seen]),
+    )
+
+    # The shadow-copy warning names another copy of the card file only: an
+    # unrelated resource, or our own entry under a stale query, is no
+    # shadowing copy and must not raise a false alarm.
+    res = Resources(
+        [
+            {"id": "u", "url": "/local/some-other-card.js"},
+            {"id": "s", "url": f"{CARD_URL_BASE}?v=2.8.0"},
+        ]
+    )
+    seen = await _logged(_hass(res))
+    check(
+        "no shadow-copy warning for an unrelated resource or our own stale entry",
+        not [r for r in seen if r.levelno >= logging.WARNING]
+        and [(i, d.get("url")) for i, d in res.updated] == [("s", URL)],
+        str([(r.levelname, r.getMessage()) for r in seen]),
+    )
+
+    # --- async_register_frontend: once per instance ------------------------
+    # Every config entry calls it; Home Assistant refuses a second static
+    # route on the same path, and a second resource pass is wasted churn.
+    class _Http:
+        def __init__(self):
+            self.calls = []
+
+        def register_static_path(self, url, path, cache_headers):
+            self.calls.append((url, path, cache_headers))
+
+    async def _executor(fn, *args):
+        return fn(*args)
+
+    once_res = Resources([])
+    once_http = _Http()
+    once_hass = types.SimpleNamespace(
+        data={"lovelace": types.SimpleNamespace(mode="storage", resources=once_res)},
+        http=once_http,
+        async_add_executor_job=_executor,
+    )
+    await frontend.async_register_frontend(once_hass, "9.9.9")
+    await frontend.async_register_frontend(once_hass, "9.9.9")
+    check(
+        "a second config entry registers neither the static path nor the resource again",
+        len(once_http.calls) == 1
+        and [d.get("url") for d in once_res.created] == [URL],
+        f"static={once_http.calls} created={once_res.created}",
+    )
+
     # --- _register_static_path: serving the card's JS itself -------------
     static = frontend._register_static_path
 
diff --git a/tests/golden/card_claimed_drift.txt b/tests/golden/card_claimed_drift.txt
index 1c78bcd415..f055cdf044 100644
--- a/tests/golden/card_claimed_drift.txt
+++ b/tests/golden/card_claimed_drift.txt
@@ -19,9 +19,9 @@
 #
 # The state names are the ones `node tests/card_drift.mjs --list` prints.
 #
-# claims-for: 10.2.1
+# claims-for: 10.2.2
 #
-# v10.2.1: COP performance map; combi-tank hot water counted by use. The stamp empties the list; the
+# v10.2.2: Flow-meter heat, heat-block hold, tank ambient, cooling writers. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index 949bef0dc2..9b276f08a6 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -62,12 +62,11 @@
 # about one release's diff, it does not expire with the stamp and is not part
 # of the inherited-claims comparison.
 #
-# claims-for: 10.2.1
+# claims-for: 10.2.2
 #
-# v10.2.1: COP performance map; combi-tank hot water counted by use. The stamp empties the list; the
+# v10.2.2: Flow-meter heat, heat-block hold, tank ambient, cooling writers. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
-config_flow # R11-D12-tank-ambient: the heat-storage page gains a collapsed plant_room section holding tank_room_temperature (a NumberSelector, -10..35 °C, default 20.0), so the seed and the seeded and plain renders each gain the section; every moved leaf is "present on one side only", ADDED at this head. Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow). No solve fixture stores the option, so every other fixture is byte-identical to the merge base (env_drift.py --all), which is the null.
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
 # -1.2171e-03, deterministic on one box), so which runner sees it move is the
diff --git a/tests/guard_pins.py b/tests/guard_pins.py
index 5a9558dddb..40c46249e8 100644
--- a/tests/guard_pins.py
+++ b/tests/guard_pins.py
@@ -5696,6 +5696,137 @@ def _msv_pins() -> dict[str, bool]:
 # <<< R11-D3-mutant-survivors
 
 
+
+# --- R11-MUTPIN-legionella
+# The seven legionella.py sites the mutpin drain at 004f30d3f5 left alive.
+# In async_track: the hold rule's cap, its threshold and its reset band. In
+# async_track_cycle: the credit instant and the reached-temperature edge. In
+# check_mode_block: the due edge and the notice memo. Each pin drives
+# LegionellaGuard on a frozen clock at the boundary the line states, with the
+# step past it as the null control.
+
+_LGM_T0 = datetime(2026, 3, 2, 12, 0, tzinfo=timezone.utc)
+
+
+def _lgm_guard(*, free=True, probe=True, action=None, hass=None):
+    params = ThermalParameters(dhw_legionella_temp=60.0, dhw_legionella_enabled=True,
+                               dhw_enabled=True, dhw_legionella_interval_days=7.0)
+    config = {"dhw_free_disinfection_enabled": free}
+    if probe:
+        config["dhw_temp_entity"] = "sensor.tank"
+    guard = LegionellaGuard(
+        hass or FakeHass(), "guard-pins-lgm", lambda p=params: p, config,
+        action=action or (lambda: {}),
+        disinfect=DisinfectionSwitch({}, lambda *a, **k: None, lambda e: None),
+        dhw_blocked=lambda: False,
+    )
+    return guard
+
+
+def _lgm_at(minutes):
+    return mock.patch.object(legionella_mod.dt_util, "now", lambda m=minutes: _LGM_T0 + timedelta(minutes=m))
+
+
+def _lgm_track(guard, readings):
+    """``async_track`` on each (minutes after _LGM_T0, tank reading) in turn."""
+    for minutes, reading in readings:
+        with _lgm_at(minutes):
+            asyncio.run(guard.async_track(reading))
+    return guard
+
+
+def _lgm_hold_credits(gap_min, hold_min=None):
+    """(credited, hold_minutes) after two hot readings ``gap_min`` apart, optionally under another hold."""
+    guard = _lgm_guard()
+    patch = (mock.patch.object(legionella_mod, "DHW_LEGIONELLA_HOLD_MINUTES", hold_min)
+             if hold_min is not None else contextlib.nullcontext())
+    with patch:
+        _lgm_track(guard, ((0.0, 60.0), (gap_min, 60.0)))
+    return guard.last_cycle is not None, guard.hold_minutes
+
+
+def _lgm_reset_band(reading):
+    """hold_minutes after a cold reading lands on a 10-minute hold."""
+    guard = _lgm_guard()
+    guard.hold_minutes = 10.0
+    _lgm_track(guard, ((0.0, reading),))
+    return guard.hold_minutes
+
+
+def _lgm_boost(peak, *, credit_at_start):
+    """A commanded boost peaking at ``peak``, closed one cycle later: (attempt, unreachable raised)."""
+    action = {"dhw_reason": legionella_mod.REASON_LEGIONELLA}
+    hass = FakeHass()
+    guard = _lgm_guard(action=lambda: action, hass=hass)
+    if credit_at_start:
+        guard.last_cycle = _LGM_T0
+    with _lgm_at(0.0):
+        asyncio.run(guard.async_track_cycle(peak))
+    action.clear()
+    with _lgm_at(30.0):
+        asyncio.run(guard.async_track_cycle(peak))
+    return guard.attempt, "dhw_legionella_unreachable" in _standing(hass)
+
+
+def _lgm_mode_block(hours_since):
+    """mode_block_notice after one blocked check, the last cycle ``hours_since`` ago on a 7-day interval."""
+    guard = _lgm_guard()
+    with _lgm_at(0.0):
+        guard.last_cycle = _LGM_T0 - timedelta(hours=hours_since)
+        guard.check_mode_block(True)
+    return guard.mode_block_notice
+
+
+def _lgm_mode_block_calls(states):
+    """How many times the notice writer ran over ``check_mode_block`` on each state in turn, 13 days overdue."""
+    guard = _lgm_guard()
+    with _lgm_at(0.0), mock.patch.object(legionella_mod, "set_issue") as writer:
+        guard.last_cycle = _LGM_T0 - timedelta(days=20)
+        for blocked in states:
+            guard.check_mode_block(blocked)
+    return writer.call_count
+
+
+def _lgm_pins() -> dict[str, bool]:
+    hold = legionella_mod.DHW_LEGIONELLA_HOLD_MINUTES
+    return {
+        # 20ba716f: a hot-to-hot gap claims at most 90 minutes; under a hold
+        # above 90 one 120-minute gap is not enough, an 80-minute one claims 80.
+        "20ba716f one long observation gap claims at most 90 min of hold": (
+            _lgm_hold_credits(120.0, hold_min=120.0) == (False, 90.0)
+        ),
+        "null 20ba716f a gap under the cap claims all of it": (
+            _lgm_hold_credits(80.0, hold_min=120.0) == (False, 80.0)
+        ),
+        # 667a5f81: a hold of exactly DHW_LEGIONELLA_HOLD_MINUTES credits.
+        "667a5f81 a hold of exactly the hold minutes credits the cycle": _lgm_hold_credits(hold)[0],
+        "null 667a5f81 a minute short of the hold credits nothing": not _lgm_hold_credits(hold - 1.0)[0],
+        # 44ac87d4: target less 1.5 is still inside the band that keeps the hold.
+        "44ac87d4 a reading on target less 1.5 keeps the hold": _lgm_reset_band(58.5) == 10.0,
+        "null 44ac87d4 a reading under target less 1.5 starts it over": _lgm_reset_band(58.49) == 0.0,
+        # dc140971: a credit at the boost's start instant counts as during it.
+        "dc140971 a credit at the boost's start instant is success": (
+            _lgm_boost(59.0, credit_at_start=True) == (None, False)
+        ),
+        "null dc140971 an uncredited boost records its attempt": (
+            _lgm_boost(59.0, credit_at_start=False)[0] is not None
+        ),
+        # bb4d484e: a peak on target less 1.0 reached temperature.
+        "bb4d484e a peak on target less 1.0 raises no unreachable notice": (
+            _lgm_boost(59.0, credit_at_start=False)[1] is False
+        ),
+        "null bb4d484e a peak under target less 1.0 raises it": (
+            _lgm_boost(58.99, credit_at_start=False)[1] is True
+        ),
+        # d21ebba6: due in exactly 0 h is due, not overdue.
+        "d21ebba6 a cycle due this hour is not mode-blocked overdue": _lgm_mode_block(7 * 24.0) is None,
+        "null d21ebba6 an hour past due is one day overdue": _lgm_mode_block(7 * 24.0 + 1.0) == 1,
+        # 6a65d5f8: an unchanged overdue count writes the notice once.
+        "6a65d5f8 an unchanged mode block writes its notice once": _lgm_mode_block_calls((True, True)) == 1,
+        "null 6a65d5f8 a cleared block writes again": _lgm_mode_block_calls((True, False)) == 2,
+    }
+# <<< R11-MUTPIN-legionella
+
 # --- R11-RECUT-sysid
 # The six D3 sysid survivors R11-D3-PINS-sysid left until R11-SEAM-learners part 2
 # landed (#3921): conditions_met's outdoor floor, _in_night's wrapped end hour and
@@ -5890,6 +6021,8 @@ def main() -> int:
         R.check(f"R11-D3-mutant-survivors {name}", ok)
     for name, ok in _sidE_pins().items():
         R.check(f"R11-RECUT-sysid {name}", ok)
+    for name, ok in _lgm_pins().items():
+        R.check(f"R11-MUTPIN-legionella {name}", ok)
     return R.close("GUARD PIN CHECKS")
 
 
diff --git a/tests/mutation_ledger/killed_by/accuracy.py/MeasuredCop.judge_floor.GUARD_OFF.ac9b3721.json b/tests/mutation_ledger/killed_by/accuracy.py/MeasuredCop.judge_floor.GUARD_OFF.6fa3c432.json
similarity index 73%
rename from tests/mutation_ledger/killed_by/accuracy.py/MeasuredCop.judge_floor.GUARD_OFF.ac9b3721.json
rename to tests/mutation_ledger/killed_by/accuracy.py/MeasuredCop.judge_floor.GUARD_OFF.6fa3c432.json
index bd324872f3..af36290343 100644
--- a/tests/mutation_ledger/killed_by/accuracy.py/MeasuredCop.judge_floor.GUARD_OFF.ac9b3721.json
+++ b/tests/mutation_ledger/killed_by/accuracy.py/MeasuredCop.judge_floor.GUARD_OFF.6fa3c432.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/accuracy.py:MeasuredCop.judge_floor GUARD_OFF ac9b3721",
+  "anchor": "custom_components/heatpump_optimizer/accuracy.py:MeasuredCop.judge_floor GUARD_OFF 6fa3c432",
   "killed_by": "tests/features.py",
-  "old": "        if experiment:",
+  "old": "        if experiment or approach:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
 }
diff --git a/tests/mutation_ledger/killed_by/approach.py/@module.CONST.05db123d.json b/tests/mutation_ledger/killed_by/approach.py/@module.CONST.05db123d.json
new file mode 100644
index 0000000000..f672866ab0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/@module.CONST.05db123d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:<module> CONST 05db123d",
+  "killed_by": "tests/features_plan.py",
+  "old": "BIN_MIN = 5.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`BIN_MIN = 10.0`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/@module.CONST.43c6dea2.json b/tests/mutation_ledger/killed_by/approach.py/@module.CONST.43c6dea2.json
new file mode 100644
index 0000000000..ae80678da9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/@module.CONST.43c6dea2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:<module> CONST 43c6dea2",
+  "killed_by": "tests/features_plan.py",
+  "old": "BINS = 24",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`BINS = 48`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/@module.CONST.79d882d9.json b/tests/mutation_ledger/killed_by/approach.py/@module.CONST.79d882d9.json
new file mode 100644
index 0000000000..661a152f00
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/@module.CONST.79d882d9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:<module> CONST 79d882d9",
+  "killed_by": "tests/features_plan.py",
+  "old": "RAMP_BINS = 3",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`RAMP_BINS = 6`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/@module.CONST.7f5866e2.json b/tests/mutation_ledger/killed_by/approach.py/@module.CONST.7f5866e2.json
new file mode 100644
index 0000000000..5c16c7cfec
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/@module.CONST.7f5866e2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:<module> CONST 7f5866e2",
+  "killed_by": "tests/features_plan.py",
+  "old": "_SLACK = 1e-9",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`_SLACK = 0.0e-9`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/@module.CONST.9cf0878c.json b/tests/mutation_ledger/killed_by/approach.py/@module.CONST.9cf0878c.json
new file mode 100644
index 0000000000..2b6a8ffc2a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/@module.CONST.9cf0878c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:<module> CONST 9cf0878c",
+  "killed_by": "tests/features_plan.py",
+  "old": "MIN_COUNT = 3",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`MIN_COUNT = 6`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/@module.CONST.ea2c3412.json b/tests/mutation_ledger/killed_by/approach.py/@module.CONST.ea2c3412.json
new file mode 100644
index 0000000000..003f4df6b1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/@module.CONST.ea2c3412.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:<module> CONST ea2c3412",
+  "killed_by": "tests/features_plan.py",
+  "old": "DEPTH = 9",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`DEPTH = 18`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.BOOLOP.6de2f733.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.BOOLOP.6de2f733.json
new file mode 100644
index 0000000000..76cbfefbcd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.BOOLOP.6de2f733.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile._clock BOOLOP 6de2f733",
+  "killed_by": "tests/features_plan.py",
+  "old": "        elif not runs and was:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`elif not runs or was:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.BOOLOP.ef7c822d.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.BOOLOP.ef7c822d.json
new file mode 100644
index 0000000000..ea03ad4985
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.BOOLOP.ef7c822d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile._clock BOOLOP ef7c822d",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if runs and was is False:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if runs or was is False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.CMP_BOUND.f832ba8e.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.CMP_BOUND.f832ba8e.json
new file mode 100644
index 0000000000..35cfec1a68
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.CMP_BOUND.f832ba8e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile._clock CMP_BOUND f832ba8e",
+  "killed_by": "tests/features_plan.py",
+  "old": "        gap = self.seen_s is None or start_s - self.seen_s > end_s - start_s",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`gap = self.seen_s is None or start_s - self.seen_s >= end_s - start_s`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.GUARD_OFF.5f41031e.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.GUARD_OFF.5f41031e.json
new file mode 100644
index 0000000000..b04bae327c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.GUARD_OFF.5f41031e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile._clock GUARD_OFF 5f41031e",
+  "killed_by": "tests/features_plan.py",
+  "old": "        elif gap or not runs:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.GUARD_OFF.6de2f733.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.GUARD_OFF.6de2f733.json
new file mode 100644
index 0000000000..5a9365eb6b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.GUARD_OFF.6de2f733.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile._clock GUARD_OFF 6de2f733",
+  "killed_by": "tests/features_plan.py",
+  "old": "        elif not runs and was:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.GUARD_OFF.ef7c822d.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.GUARD_OFF.ef7c822d.json
new file mode 100644
index 0000000000..cad0bbfe31
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.GUARD_OFF.ef7c822d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile._clock GUARD_OFF ef7c822d",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if runs and was is False:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.RETURN_DEL.e993d893.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.RETURN_DEL.e993d893.json
new file mode 100644
index 0000000000..9e7cd63ff5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile._clock.RETURN_DEL.e993d893.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile._clock RETURN_DEL e993d893",
+  "killed_by": "tests/features.py",
+  "old": "        return runs, was",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.age_h.CMP_BOUND.673c0d9c.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.age_h.CMP_BOUND.673c0d9c.json
new file mode 100644
index 0000000000..ecc95bfbc3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.age_h.CMP_BOUND.673c0d9c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.age_h CMP_BOUND 673c0d9c",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if self.running is None or self.entered_s is None or now_s < self.entered_s:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if self.running is None or self.entered_s is None or now_s <= self.entered_s:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.age_h.GUARD_OFF.498597f7.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.age_h.GUARD_OFF.498597f7.json
new file mode 100644
index 0000000000..a616d23c48
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.age_h.GUARD_OFF.498597f7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.age_h GUARD_OFF 498597f7",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if self.running is False:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.age_h.GUARD_OFF.673c0d9c.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.age_h.GUARD_OFF.673c0d9c.json
new file mode 100644
index 0000000000..335b0a2877
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.age_h.GUARD_OFF.673c0d9c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.age_h GUARD_OFF 673c0d9c",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if self.running is None or self.entered_s is None or now_s < self.entered_s:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.age_h.RETURN_DEL.822ee1d1.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.age_h.RETURN_DEL.822ee1d1.json
new file mode 100644
index 0000000000..e20d0ff939
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.age_h.RETURN_DEL.822ee1d1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.age_h RETURN_DEL 822ee1d1",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return (now_s - self.entered_s) / 3600.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.expect.RETURN_DEL.7c08e532.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.expect.RETURN_DEL.7c08e532.json
new file mode 100644
index 0000000000..46fd4ef461
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.expect.RETURN_DEL.7c08e532.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.expect RETURN_DEL 7c08e532",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return total_kw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.from_dict.BOOLOP.124bdb4c.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.from_dict.BOOLOP.124bdb4c.json
new file mode 100644
index 0000000000..45906b41fc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.from_dict.BOOLOP.124bdb4c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.from_dict BOOLOP 124bdb4c",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if out.running and out.entered_s is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if out.running or out.entered_s is None:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.from_dict.GUARD_OFF.124bdb4c.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.from_dict.GUARD_OFF.124bdb4c.json
new file mode 100644
index 0000000000..4db7e6cc3a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.from_dict.GUARD_OFF.124bdb4c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.from_dict GUARD_OFF 124bdb4c",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if out.running and out.entered_s is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.from_dict.GUARD_OFF.41cf368e.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.from_dict.GUARD_OFF.41cf368e.json
new file mode 100644
index 0000000000..f8b4409471
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.from_dict.GUARD_OFF.41cf368e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.from_dict GUARD_OFF 41cf368e",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if out.config is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.from_dict.RETURN_DEL.7edb83fa.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.from_dict.RETURN_DEL.7edb83fa.json
new file mode 100644
index 0000000000..ad3eea9801
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.from_dict.RETURN_DEL.7edb83fa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.from_dict RETURN_DEL 7edb83fa",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.BOOLOP.cb174ea2.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.BOOLOP.cb174ea2.json
new file mode 100644
index 0000000000..1293b62a3b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.BOOLOP.cb174ea2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.observe BOOLOP cb174ea2",
+  "killed_by": "tests/features_plan.py",
+  "old": "        quiet = not runs and not planned_draw_runs(split[1], modulation_floor=0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`quiet = not runs or not planned_draw_runs(split[1], modulation_floor=0.0)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.CMP_BOUND.58b8715b.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.CMP_BOUND.58b8715b.json
new file mode 100644
index 0000000000..fec1976c43
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.CMP_BOUND.58b8715b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.observe CMP_BOUND 58b8715b",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if quiet and was and drawn_kw > standby_kw and self.ended_s is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if quiet and was and drawn_kw >= standby_kw and self.ended_s is not None:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.CMP_BOUND.751fed99.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.CMP_BOUND.751fed99.json
new file mode 100644
index 0000000000..099c5fe151
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.CMP_BOUND.751fed99.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.observe CMP_BOUND 751fed99",
+  "killed_by": "tests/features_plan.py",
+  "old": "            return \"inside\" if age_min < _levels(self.entry, floor_kw, tolerance).size * BIN_MIN else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return \"inside\" if age_min <= _levels(self.entry, floor_kw, tolerance).size * BIN_MIN else None`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.CMP_BOUND.86aaa99c.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.CMP_BOUND.86aaa99c.json
new file mode 100644
index 0000000000..da7446d924
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.CMP_BOUND.86aaa99c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.observe CMP_BOUND 86aaa99c",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if runs and self.entered_s is not None and split[0] <= (1.0 + tolerance) * floor_kw:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if runs and self.entered_s is not None and split[0] < (1.0 + tolerance) * floor_kw:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.GUARD_OFF.093ddc2f.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.GUARD_OFF.093ddc2f.json
new file mode 100644
index 0000000000..3fc43263ee
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.GUARD_OFF.093ddc2f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.observe GUARD_OFF 093ddc2f",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if self.config != config:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.GUARD_OFF.58b8715b.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.GUARD_OFF.58b8715b.json
new file mode 100644
index 0000000000..afe4a7606a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.GUARD_OFF.58b8715b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.observe GUARD_OFF 58b8715b",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if quiet and was and drawn_kw > standby_kw and self.ended_s is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.GUARD_OFF.86aaa99c.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.GUARD_OFF.86aaa99c.json
new file mode 100644
index 0000000000..49e6a9a7a2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.GUARD_OFF.86aaa99c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.observe GUARD_OFF 86aaa99c",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if runs and self.entered_s is not None and split[0] <= (1.0 + tolerance) * floor_kw:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.GUARD_OFF.aa28b450.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.GUARD_OFF.aa28b450.json
new file mode 100644
index 0000000000..114a879c4d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.GUARD_OFF.aa28b450.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.observe GUARD_OFF aa28b450",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if drawn_kw is None or not sample:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.RETURN_DEL.4e30eae3.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.RETURN_DEL.4e30eae3.json
new file mode 100644
index 0000000000..a9d16af8a3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.RETURN_DEL.4e30eae3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.observe RETURN_DEL 4e30eae3",
+  "killed_by": "tests/features_plan.py",
+  "old": "            return \"ramp\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.RETURN_DEL.751fed99.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.RETURN_DEL.751fed99.json
new file mode 100644
index 0000000000..c5f3223e17
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.observe.RETURN_DEL.751fed99.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.observe RETURN_DEL 751fed99",
+  "killed_by": "tests/features_plan.py",
+  "old": "            return \"inside\" if age_min < _levels(self.entry, floor_kw, tolerance).size * BIN_MIN else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.of_record.RETURN_DEL.e64d7241.json b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.of_record.RETURN_DEL.e64d7241.json
new file mode 100644
index 0000000000..9a401da260
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ApproachProfile.of_record.RETURN_DEL.e64d7241.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.of_record RETURN_DEL e64d7241",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return cls.from_dict(draw.get(\"approach\") if isinstance(draw, dict) else None)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/_levels.CMP_BOUND.033bcbeb.json b/tests/mutation_ledger/killed_by/approach.py/_levels.CMP_BOUND.033bcbeb.json
new file mode 100644
index 0000000000..64d01ac896
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/_levels.CMP_BOUND.033bcbeb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:_levels CMP_BOUND 033bcbeb",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if len(b) < MIN_COUNT:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if len(b) <= MIN_COUNT:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/_levels.CMP_BOUND.e52c5876.json b/tests/mutation_ledger/killed_by/approach.py/_levels.CMP_BOUND.e52c5876.json
new file mode 100644
index 0000000000..52eef909df
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/_levels.CMP_BOUND.e52c5876.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:_levels CMP_BOUND e52c5876",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if level <= (1.0 + tolerance) * floor_kw:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if level < (1.0 + tolerance) * floor_kw:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/_levels.GUARD_OFF.033bcbeb.json b/tests/mutation_ledger/killed_by/approach.py/_levels.GUARD_OFF.033bcbeb.json
new file mode 100644
index 0000000000..5b51324cde
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/_levels.GUARD_OFF.033bcbeb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:_levels GUARD_OFF 033bcbeb",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if len(b) < MIN_COUNT:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/_levels.GUARD_OFF.e52c5876.json b/tests/mutation_ledger/killed_by/approach.py/_levels.GUARD_OFF.e52c5876.json
new file mode 100644
index 0000000000..3d44a410e4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/_levels.GUARD_OFF.e52c5876.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:_levels GUARD_OFF e52c5876",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if level <= (1.0 + tolerance) * floor_kw:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/_levels.RETURN_DEL.0c7baf38.json b/tests/mutation_ledger/killed_by/approach.py/_levels.RETURN_DEL.0c7baf38.json
new file mode 100644
index 0000000000..e0d55b13bd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/_levels.RETURN_DEL.0c7baf38.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:_levels RETURN_DEL 0c7baf38",
+  "killed_by": "tests/features.py",
+  "old": "    return np.array(out, dtype=np.float64)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/_put.CMP_BOUND.ef7a944f.json b/tests/mutation_ledger/killed_by/approach.py/_put.CMP_BOUND.ef7a944f.json
new file mode 100644
index 0000000000..5aebce7e74
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/_put.CMP_BOUND.ef7a944f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:_put CMP_BOUND ef7a944f",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if 0 <= j < len(bins):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if 0 < j < len(bins):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/_put.GUARD_OFF.ef7a944f.json b/tests/mutation_ledger/killed_by/approach.py/_put.GUARD_OFF.ef7a944f.json
new file mode 100644
index 0000000000..0d06f99aa5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/_put.GUARD_OFF.ef7a944f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:_put GUARD_OFF ef7a944f",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if 0 <= j < len(bins):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/_stored_bins.BOOLOP.07dbf8e9.json b/tests/mutation_ledger/killed_by/approach.py/_stored_bins.BOOLOP.07dbf8e9.json
new file mode 100644
index 0000000000..1084cf3d44
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/_stored_bins.BOOLOP.07dbf8e9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:_stored_bins BOOLOP 07dbf8e9",
+  "killed_by": "tests/features_plan.py",
+  "old": "        b.extend(v for cell in (cells if isinstance(cells, list) else []) if (v := finite_float(cell)) is not None and v >= 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`b.extend(v for cell in (cells if isinstance(cells, list) else []) if (v := finite_float(cell)) is not None or v >= 0.0)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/_stored_bins.CMP_BOUND.07dbf8e9.json b/tests/mutation_ledger/killed_by/approach.py/_stored_bins.CMP_BOUND.07dbf8e9.json
new file mode 100644
index 0000000000..db6d7d28b3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/_stored_bins.CMP_BOUND.07dbf8e9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:_stored_bins CMP_BOUND 07dbf8e9",
+  "killed_by": "tests/features_plan.py",
+  "old": "        b.extend(v for cell in (cells if isinstance(cells, list) else []) if (v := finite_float(cell)) is not None and v >= 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`b.extend(v for cell in (cells if isinstance(cells, list) else []) if (v := finite_float(cell)) is not None and v > 0.0)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/_stored_bins.RETURN_DEL.a8227ccf.json b/tests/mutation_ledger/killed_by/approach.py/_stored_bins.RETURN_DEL.a8227ccf.json
new file mode 100644
index 0000000000..ddb0d57f13
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/_stored_bins.RETURN_DEL.a8227ccf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:_stored_bins RETURN_DEL a8227ccf",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/entry_levels.CMP_BOUND.1f7b7342.json b/tests/mutation_ledger/killed_by/approach.py/entry_levels.CMP_BOUND.1f7b7342.json
new file mode 100644
index 0000000000..ced42ffd7f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/entry_levels.CMP_BOUND.1f7b7342.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:entry_levels CMP_BOUND 1f7b7342",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if profile is None or floor_kw <= 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if profile is None or floor_kw < 0.0:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/entry_levels.GUARD_OFF.1f7b7342.json b/tests/mutation_ledger/killed_by/approach.py/entry_levels.GUARD_OFF.1f7b7342.json
new file mode 100644
index 0000000000..cce8587976
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/entry_levels.GUARD_OFF.1f7b7342.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:entry_levels GUARD_OFF 1f7b7342",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if profile is None or floor_kw <= 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.length_of.RETURN_DEL.7b54910f.json b/tests/mutation_ledger/killed_by/approach.py/entry_levels.RETURN_DEL.f3d97057.json
similarity index 52%
rename from tests/mutation_ledger/killed_by/boost.py/BoostState.length_of.RETURN_DEL.7b54910f.json
rename to tests/mutation_ledger/killed_by/approach.py/entry_levels.RETURN_DEL.f3d97057.json
index 7d9fe96d65..bf3daa6ffd 100644
--- a/tests/mutation_ledger/killed_by/boost.py/BoostState.length_of.RETURN_DEL.7b54910f.json
+++ b/tests/mutation_ledger/killed_by/approach.py/entry_levels.RETURN_DEL.f3d97057.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.length_of RETURN_DEL 7b54910f",
+  "anchor": "custom_components/heatpump_optimizer/approach.py:entry_levels RETURN_DEL f3d97057",
   "killed_by": "tests/features.py",
-  "old": "        return self.length.get(channel, _BOOST_WINDOW)",
+  "old": "    return _levels(profile.entry, floor_kw, tolerance)",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/approach.py/ramp_levels.CMP_BOUND.1f7b7342.json b/tests/mutation_ledger/killed_by/approach.py/ramp_levels.CMP_BOUND.1f7b7342.json
new file mode 100644
index 0000000000..cd53815f70
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ramp_levels.CMP_BOUND.1f7b7342.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ramp_levels CMP_BOUND 1f7b7342",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if profile is None or floor_kw <= 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if profile is None or floor_kw < 0.0:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ramp_levels.GUARD_OFF.1f7b7342.json b/tests/mutation_ledger/killed_by/approach.py/ramp_levels.GUARD_OFF.1f7b7342.json
new file mode 100644
index 0000000000..36cf087dea
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ramp_levels.GUARD_OFF.1f7b7342.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ramp_levels GUARD_OFF 1f7b7342",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if profile is None or floor_kw <= 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/ramp_levels.RETURN_DEL.bfb9ec42.json b/tests/mutation_ledger/killed_by/approach.py/ramp_levels.RETURN_DEL.bfb9ec42.json
new file mode 100644
index 0000000000..d2ae710609
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/ramp_levels.RETURN_DEL.bfb9ec42.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ramp_levels RETURN_DEL bfb9ec42",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return _levels(profile.ramp, floor_kw, tolerance)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/approach.py/stored_config.RETURN_DEL.2ca738b1.json b/tests/mutation_ledger/killed_by/approach.py/stored_config.RETURN_DEL.2ca738b1.json
new file mode 100644
index 0000000000..e9c029d8e0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/approach.py/stored_config.RETURN_DEL.2ca738b1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:stored_config RETURN_DEL 2ca738b1",
+  "killed_by": "tests/features.py",
+  "old": "    return None if lo is None or hi is None else (lo, hi)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=13."
+}
diff --git a/tests/mutation_ledger/killed_by/battery.py/VirtualBattery.round_trip_efficiency.GUARD_OFF.0e07e8fd.json b/tests/mutation_ledger/killed_by/battery.py/VirtualBattery.round_trip_efficiency.GUARD_OFF.0e07e8fd.json
new file mode 100644
index 0000000000..2d7b1195eb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/battery.py/VirtualBattery.round_trip_efficiency.GUARD_OFF.0e07e8fd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/battery.py:VirtualBattery.round_trip_efficiency GUARD_OFF 0e07e8fd",
+  "killed_by": "tests/entities.py",
+  "old": "        if stored <= 1e-9:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/binary_sensor.py/InputHealthBinarySensor.is_on.RETURN_DEL.aa039ef2.json b/tests/mutation_ledger/killed_by/binary_sensor.py/InputHealthBinarySensor.is_on.RETURN_DEL.aa039ef2.json
new file mode 100644
index 0000000000..b0b99ca6a8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/binary_sensor.py/InputHealthBinarySensor.is_on.RETURN_DEL.aa039ef2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/binary_sensor.py:InputHealthBinarySensor.is_on RETURN_DEL aa039ef2",
+  "killed_by": "tests/entities.py",
+  "old": "        return bool(data.get(\"stale_inputs\") or data.get(\"input_problems\"))",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/entities.py from rc=0 failed=0 to rc=1 failed=10."
+}
diff --git a/tests/mutation_ledger/killed_by/binary_sensor.py/MoldFloorBreachBinarySensor._plan_outdoor_now.CMP_BOUND.689fc3e1.json b/tests/mutation_ledger/killed_by/binary_sensor.py/MoldFloorBreachBinarySensor._plan_outdoor_now.CMP_BOUND.689fc3e1.json
new file mode 100644
index 0000000000..c225272288
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/binary_sensor.py/MoldFloorBreachBinarySensor._plan_outdoor_now.CMP_BOUND.689fc3e1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/binary_sensor.py:MoldFloorBreachBinarySensor._plan_outdoor_now CMP_BOUND 689fc3e1",
+  "killed_by": "tests/entities.py",
+  "old": "            if dt_util.as_utc(start) <= now < dt_util.as_utc(end):",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --in-place --spec` (NULL survived): CMP_BOUND (`if dt_util.as_utc(start) < now < dt_util.as_utc(end):` and `if dt_util.as_utc(start) <= now <= dt_util.as_utc(end):`) each took tests/entities.py from rc=0 to rc=1 on the check 'at a step boundary the step starting there covers now, not the one ending'. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/binary_sensor.py/MoldFloorBreachBinarySensor.is_on.CMP_BOUND.2837b3da.json b/tests/mutation_ledger/killed_by/binary_sensor.py/MoldFloorBreachBinarySensor.is_on.CMP_BOUND.2837b3da.json
new file mode 100644
index 0000000000..bdc0da9b39
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/binary_sensor.py/MoldFloorBreachBinarySensor.is_on.CMP_BOUND.2837b3da.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/binary_sensor.py:MoldFloorBreachBinarySensor.is_on CMP_BOUND 2837b3da",
+  "killed_by": "tests/entities.py",
+  "old": "        return bool(shortfall is not None and shortfall >= self._margin_c())",
+  "reason": "Recorded by hand from `tools/audit/seat/mutant_run.py --in-place --spec` (NULL survived): CMP_BOUND (`return bool(shortfall is not None and shortfall > self._margin_c())`) took tests/entities.py from rc=0 to rc=1 on the check 'a shortfall exactly at the configured margin fires the breach'."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/@module.CONST.2486b641.json b/tests/mutation_ledger/killed_by/boost.py/@module.CONST.2486b641.json
new file mode 100644
index 0000000000..ea6c0f4f3f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/@module.CONST.2486b641.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:<module> CONST 2486b641",
+  "killed_by": "tests/block_duty.py",
+  "old": "RESUME_OUTDOOR_K = 1.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`RESUME_OUTDOOR_K = 2.0`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/@module.CONST.a4bd662d.json b/tests/mutation_ledger/killed_by/boost.py/@module.CONST.a4bd662d.json
new file mode 100644
index 0000000000..3a2e410394
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/@module.CONST.a4bd662d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:<module> CONST a4bd662d",
+  "killed_by": "tests/block_duty.py",
+  "old": "RESUME_TANK_K = 2.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`RESUME_TANK_K = 4.0`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/@module.CONST.fcff51bd.json b/tests/mutation_ledger/killed_by/boost.py/@module.CONST.fcff51bd.json
new file mode 100644
index 0000000000..22d4a0808e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/@module.CONST.fcff51bd.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:<module> CONST fcff51bd",
+  "killed_by": "tests/block_duty.py",
+  "old": "RESUME_ROOM_K = 0.5",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`RESUME_ROOM_K = 1.0`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState._block_ended.GUARD_OFF.06c9063e.json b/tests/mutation_ledger/killed_by/boost.py/BoostState._block_ended.GUARD_OFF.06c9063e.json
new file mode 100644
index 0000000000..32b239781d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState._block_ended.GUARD_OFF.06c9063e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState._block_ended GUARD_OFF 06c9063e",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if channel == CHANNEL_SPACE:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState._set_blocked.GUARD_OFF.2051165d.json b/tests/mutation_ledger/killed_by/boost.py/BoostState._set_blocked.GUARD_OFF.2051165d.json
new file mode 100644
index 0000000000..5b44ab94fb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState._set_blocked.GUARD_OFF.2051165d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState._set_blocked GUARD_OFF 2051165d",
+  "killed_by": "tests/boost_duration.py",
+  "old": "            if duration != _BLOCK_LEAD:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState._set_blocked.GUARD_OFF.34328c0a.json b/tests/mutation_ledger/killed_by/boost.py/BoostState._set_blocked.GUARD_OFF.34328c0a.json
new file mode 100644
index 0000000000..c0ff436438
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState._set_blocked.GUARD_OFF.34328c0a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState._set_blocked GUARD_OFF 34328c0a",
+  "killed_by": "tests/block_duty.py",
+  "old": "            if channel == CHANNEL_SPACE:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState._set_blocked.GUARD_OFF.f0d98295.json b/tests/mutation_ledger/killed_by/boost.py/BoostState._set_blocked.GUARD_OFF.f0d98295.json
new file mode 100644
index 0000000000..f063c28080
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState._set_blocked.GUARD_OFF.f0d98295.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState._set_blocked GUARD_OFF f0d98295",
+  "killed_by": "tests/boost_duration.py",
+  "old": "        if channel in self.blocked:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState._slots.RETURN_DEL.dc224369.json b/tests/mutation_ledger/killed_by/boost.py/BoostState._slots.RETURN_DEL.dc224369.json
new file mode 100644
index 0000000000..5f1e37e396
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState._slots.RETURN_DEL.dc224369.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState._slots RETURN_DEL dc224369",
+  "killed_by": "tests/boost_duration.py",
+  "old": "        return (self.blocked, self.block_length) if block else (self.until, self.length)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=17."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.block_in_force.GUARD_OFF.027baf8f.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.block_in_force.GUARD_OFF.027baf8f.json
new file mode 100644
index 0000000000..decf969540
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState.block_in_force.GUARD_OFF.027baf8f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.block_in_force GUARD_OFF 027baf8f",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if channel not in self.blocked or channel in self.held_off:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=20."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.block_in_force.RETURN_DEL.876a4ab0.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.block_in_force.RETURN_DEL.876a4ab0.json
new file mode 100644
index 0000000000..64e72ecfd1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState.block_in_force.RETURN_DEL.876a4ab0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.block_in_force RETURN_DEL 876a4ab0",
+  "killed_by": "tests/block_duty.py",
+  "old": "        return now is None or self.block_active(channel, now)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=25."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.1d8f9622.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.1d8f9622.json
new file mode 100644
index 0000000000..9829900d15
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.1d8f9622.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.expire GUARD_OFF 1d8f9622",
+  "killed_by": "tests/block_duty.py",
+  "old": "            if channel not in self.blocked:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.extend.GUARD_OFF.a1b2ccec.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.extend.GUARD_OFF.b8454ee6.json
similarity index 71%
rename from tests/mutation_ledger/killed_by/boost.py/BoostState.extend.GUARD_OFF.a1b2ccec.json
rename to tests/mutation_ledger/killed_by/boost.py/BoostState.extend.GUARD_OFF.b8454ee6.json
index 40b17b7978..623c9ea613 100644
--- a/tests/mutation_ledger/killed_by/boost.py/BoostState.extend.GUARD_OFF.a1b2ccec.json
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState.extend.GUARD_OFF.b8454ee6.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.extend GUARD_OFF a1b2ccec",
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.extend GUARD_OFF b8454ee6",
   "killed_by": "tests/boost_duration.py",
-  "old": "        if start is None or not self.active(channel, now):",
+  "old": "        if start is None or not live:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.freeze_end.BOOLOP.032c3d5c.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.freeze_end.BOOLOP.032c3d5c.json
new file mode 100644
index 0000000000..35122cbec7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState.freeze_end.BOOLOP.032c3d5c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.freeze_end BOOLOP 032c3d5c",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if end is None and CHANNEL_SPACE in self.blocked:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if end is None or CHANNEL_SPACE in self.blocked:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.freeze_end.GUARD_OFF.032c3d5c.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.freeze_end.GUARD_OFF.032c3d5c.json
new file mode 100644
index 0000000000..ff7ec74f07
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState.freeze_end.GUARD_OFF.032c3d5c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.freeze_end GUARD_OFF 032c3d5c",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if end is None and CHANNEL_SPACE in self.blocked:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.full_block.RETURN_DEL.9a440f5f.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.full_block.RETURN_DEL.9a440f5f.json
new file mode 100644
index 0000000000..eb440f7c07
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState.full_block.RETURN_DEL.9a440f5f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.full_block RETURN_DEL 9a440f5f",
+  "killed_by": "tests/block_duty.py",
+  "old": "        return all(self.block_in_force(c, now) for c in self.channels)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.length_of.RETURN_DEL.e0a17005.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.length_of.RETURN_DEL.e0a17005.json
new file mode 100644
index 0000000000..a8a82aebac
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState.length_of.RETURN_DEL.e0a17005.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.length_of RETURN_DEL e0a17005",
+  "killed_by": "tests/boost_duration.py",
+  "old": "        return self._slots(block)[1].get(channel, _BOOST_WINDOW)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=16."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.set.GUARD_OFF.7d2ccdfc.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.set.GUARD_OFF.7d2ccdfc.json
new file mode 100644
index 0000000000..d6a537a5a8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState.set.GUARD_OFF.7d2ccdfc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.set GUARD_OFF 7d2ccdfc",
+  "killed_by": "tests/boost_duration.py",
+  "old": "            if channel in self.blocked:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/BoostState.started.RETURN_DEL.a6795f82.json b/tests/mutation_ledger/killed_by/boost.py/BoostState.started.RETURN_DEL.01e21c22.json
similarity index 75%
rename from tests/mutation_ledger/killed_by/boost.py/BoostState.started.RETURN_DEL.a6795f82.json
rename to tests/mutation_ledger/killed_by/boost.py/BoostState.started.RETURN_DEL.01e21c22.json
index 68c5160e46..6580062412 100644
--- a/tests/mutation_ledger/killed_by/boost.py/BoostState.started.RETURN_DEL.a6795f82.json
+++ b/tests/mutation_ledger/killed_by/boost.py/BoostState.started.RETURN_DEL.01e21c22.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.started RETURN_DEL a6795f82",
+  "anchor": "custom_components/heatpump_optimizer/boost.py:BoostState.started RETURN_DEL 01e21c22",
   "killed_by": "tests/boost_duration.py",
-  "old": "        return None if end is None else utc_shift(end, -self.length_of(channel))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=10."
+  "old": "        return None if end is None else utc_shift(end, -self.length_of(channel, block=block))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=12."
 }
diff --git a/tests/mutation_ledger/killed_by/boost.py/_block_targets.GUARD_OFF.5cd1c11c.json b/tests/mutation_ledger/killed_by/boost.py/_block_targets.GUARD_OFF.5cd1c11c.json
new file mode 100644
index 0000000000..263ae7f175
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_block_targets.GUARD_OFF.5cd1c11c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_block_targets GUARD_OFF 5cd1c11c",
+  "killed_by": "tests/boost_duration.py",
+  "old": "    if extending:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_block_targets.GUARD_OFF.960e82b6.json b/tests/mutation_ledger/killed_by/boost.py/_block_targets.GUARD_OFF.960e82b6.json
new file mode 100644
index 0000000000..a0130aaa5e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_block_targets.GUARD_OFF.960e82b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_block_targets GUARD_OFF 960e82b6",
+  "killed_by": "tests/boost_duration.py",
+  "old": "    if channel != CHANNEL_ALL:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_block_targets.RETURN_DEL.49f04e8d.json b/tests/mutation_ledger/killed_by/boost.py/_block_targets.RETURN_DEL.49f04e8d.json
new file mode 100644
index 0000000000..079d5d5bd7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_block_targets.RETURN_DEL.49f04e8d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_block_targets RETURN_DEL 49f04e8d",
+  "killed_by": "tests/boost_duration.py",
+  "old": "    return entry",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_dhw_floor.CMP_BOUND.420c3be4.json b/tests/mutation_ledger/killed_by/boost.py/_dhw_floor.CMP_BOUND.420c3be4.json
new file mode 100644
index 0000000000..1f7f256313
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_dhw_floor.CMP_BOUND.420c3be4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_dhw_floor CMP_BOUND 420c3be4",
+  "killed_by": "tests/block_duty.py",
+  "old": "        and float(temp) <= float(floor) + (RESUME_TANK_K if resume else 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`and float(temp) < float(floor) + (RESUME_TANK_K if resume else 0.0)`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_dhw_floor.CMP_BOUND.d9c89cd1.json b/tests/mutation_ledger/killed_by/boost.py/_dhw_floor.CMP_BOUND.d9c89cd1.json
deleted file mode 100644
index eec529d151..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/_dhw_floor.CMP_BOUND.d9c89cd1.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:_dhw_floor CMP_BOUND d9c89cd1",
-  "killed_by": "tests/block_duty.py",
-  "old": "        and float(temp) <= float(floor)",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: CMP_BOUND (`and float(temp) < float(floor)`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_restore_block.GUARD_OFF.5d85a8e9.json b/tests/mutation_ledger/killed_by/boost.py/_restore_block.GUARD_OFF.5d85a8e9.json
new file mode 100644
index 0000000000..a7f053e7c2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_restore_block.GUARD_OFF.5d85a8e9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_restore_block GUARD_OFF 5d85a8e9",
+  "killed_by": "tests/boost_duration.py",
+  "old": "    if length != _BLOCK_LEAD:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_space_floor.BOOLOP.3cf153eb.json b/tests/mutation_ledger/killed_by/boost.py/_space_floor.BOOLOP.3cf153eb.json
deleted file mode 100644
index 399ff81212..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/_space_floor.BOOLOP.3cf153eb.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:_space_floor BOOLOP 3cf153eb",
-  "killed_by": "tests/block_duty.py",
-  "old": "    if _cold_lease is not None and _cold_lease(snap, now):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: BOOLOP (`if _cold_lease is not None or _cold_lease(snap, now):`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=5."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_space_floor.BOOLOP.b56f6351.json b/tests/mutation_ledger/killed_by/boost.py/_space_floor.BOOLOP.b56f6351.json
new file mode 100644
index 0000000000..c4c7d3a27c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_space_floor.BOOLOP.b56f6351.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_space_floor BOOLOP b56f6351",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if _cold_lease is not None and _cold_lease(snap, now, room_k, RESUME_OUTDOOR_K if resume else 0.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if _cold_lease is not None or _cold_lease(snap, now, room_k, RESUME_OUTDOOR_K if resume else 0.0):`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=23."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_space_floor.CMP_BOUND.257b528f.json b/tests/mutation_ledger/killed_by/boost.py/_space_floor.CMP_BOUND.257b528f.json
new file mode 100644
index 0000000000..5bb2639b1d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_space_floor.CMP_BOUND.257b528f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_space_floor CMP_BOUND 257b528f",
+  "killed_by": "tests/block_duty.py",
+  "old": "        and float(room) <= ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C + room_k",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`and float(room) < ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C + room_k`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_space_floor.CMP_BOUND.768636cc.json b/tests/mutation_ledger/killed_by/boost.py/_space_floor.CMP_BOUND.768636cc.json
deleted file mode 100644
index 1be28fd833..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/_space_floor.CMP_BOUND.768636cc.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:_space_floor CMP_BOUND 768636cc",
-  "killed_by": "tests/block_duty.py",
-  "old": "        and float(room) <= ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: CMP_BOUND (`and float(room) < ECONOMY_ABSOLUTE_FLOOR + SPACE_PUMP_FLOOR_MARGIN_C`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_space_floor.GUARD_OFF.3cf153eb.json b/tests/mutation_ledger/killed_by/boost.py/_space_floor.GUARD_OFF.3cf153eb.json
deleted file mode 100644
index 1a0aee8c51..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/_space_floor.GUARD_OFF.3cf153eb.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:_space_floor GUARD_OFF 3cf153eb",
-  "killed_by": "tests/block_duty.py",
-  "old": "    if _cold_lease is not None and _cold_lease(snap, now):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_space_floor.GUARD_OFF.b56f6351.json b/tests/mutation_ledger/killed_by/boost.py/_space_floor.GUARD_OFF.b56f6351.json
new file mode 100644
index 0000000000..5492a19fd6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_space_floor.GUARD_OFF.b56f6351.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_space_floor GUARD_OFF b56f6351",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if _cold_lease is not None and _cold_lease(snap, now, room_k, RESUME_OUTDOOR_K if resume else 0.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_store_payload.GUARD_OFF.4fd04b80.json b/tests/mutation_ledger/killed_by/boost.py/_store_payload.GUARD_OFF.4fd04b80.json
new file mode 100644
index 0000000000..5fb31fc71e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_store_payload.GUARD_OFF.4fd04b80.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_store_payload GUARD_OFF 4fd04b80",
+  "killed_by": "tests/boost_duration.py",
+  "old": "    if held.cool_off:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_store_payload.GUARD_OFF.f845c617.json b/tests/mutation_ledger/killed_by/boost.py/_store_payload.GUARD_OFF.f845c617.json
new file mode 100644
index 0000000000..f1ce1b9f9a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_store_payload.GUARD_OFF.f845c617.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_store_payload GUARD_OFF f845c617",
+  "killed_by": "tests/boost_duration.py",
+  "old": "        if held.length_of(channel, block=True) != _BLOCK_LEAD:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.391602b0.json b/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.391602b0.json
new file mode 100644
index 0000000000..f93e87d3dd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.391602b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_zero_blocked GUARD_OFF 391602b0",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if held.block_in_force(CHANNEL_DHW):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.a8c65551.json b/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.a8c65551.json
new file mode 100644
index 0000000000..1f130ca488
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.a8c65551.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_zero_blocked GUARD_OFF a8c65551",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if ecl_min is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.be8fbe91.json b/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.be8fbe91.json
new file mode 100644
index 0000000000..465f3f637e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.be8fbe91.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_zero_blocked GUARD_OFF be8fbe91",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if held.block_in_force(CHANNEL_SPACE):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.c7af6d98.json b/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.c7af6d98.json
deleted file mode 100644
index fc4b5cf94b..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.c7af6d98.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:_zero_blocked GUARD_OFF c7af6d98",
-  "killed_by": "tests/block_duty.py",
-  "old": "    if CHANNEL_SPACE in held.blocked:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.c995f092.json b/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.c995f092.json
deleted file mode 100644
index 728de34279..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.c995f092.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:_zero_blocked GUARD_OFF c995f092",
-  "killed_by": "tests/block_duty.py",
-  "old": "    if CHANNEL_DHW in held.blocked:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.f76fc24a.json b/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.f76fc24a.json
new file mode 100644
index 0000000000..337e00f3cc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/_zero_blocked.GUARD_OFF.f76fc24a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:_zero_blocked GUARD_OFF f76fc24a",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if held.full_block():",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/apply.BOOLOP.3418e11d.json b/tests/mutation_ledger/killed_by/boost.py/apply.BOOLOP.3418e11d.json
deleted file mode 100644
index 3ca20f5cc3..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/apply.BOOLOP.3418e11d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:apply BOOLOP 3418e11d",
-  "killed_by": "tests/block_duty.py",
-  "old": "    released = snap is not None and release_blocked(coord, snap, now)",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: BOOLOP (`released = snap is not None or release_blocked(coord, snap, now)`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/apply.GUARD_OFF.b7961aa5.json b/tests/mutation_ledger/killed_by/boost.py/apply.GUARD_OFF.1f3cb02f.json
similarity index 74%
rename from tests/mutation_ledger/killed_by/boost.py/apply.GUARD_OFF.b7961aa5.json
rename to tests/mutation_ledger/killed_by/boost.py/apply.GUARD_OFF.1f3cb02f.json
index dc7149634f..aaaef202be 100644
--- a/tests/mutation_ledger/killed_by/boost.py/apply.GUARD_OFF.b7961aa5.json
+++ b/tests/mutation_ledger/killed_by/boost.py/apply.GUARD_OFF.1f3cb02f.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/boost.py:apply GUARD_OFF b7961aa5",
+  "anchor": "custom_components/heatpump_optimizer/boost.py:apply GUARD_OFF 1f3cb02f",
   "killed_by": "tests/block_duty.py",
-  "old": "    if released or held.space_settle_until != tail:",
+  "old": "    if snap is not None:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/boost.py/apply.GUARD_OFF.3311d585.json b/tests/mutation_ledger/killed_by/boost.py/apply.GUARD_OFF.3311d585.json
new file mode 100644
index 0000000000..1541d0dd39
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/apply.GUARD_OFF.3311d585.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:apply GUARD_OFF 3311d585",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if held.space_settle_until != tail:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/hold_off.CMP_BOUND.eacf3b99.json b/tests/mutation_ledger/killed_by/boost.py/hold_off.CMP_BOUND.eacf3b99.json
new file mode 100644
index 0000000000..21adee997a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/hold_off.CMP_BOUND.eacf3b99.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:hold_off CMP_BOUND eacf3b99",
+  "killed_by": "tests/block_duty.py",
+  "old": "        elif utc_elapsed_seconds(now, prior[1]) >= HOLD_OFF_MIN.total_seconds():",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`elif utc_elapsed_seconds(now, prior[1]) > HOLD_OFF_MIN.total_seconds():`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.07cdf57f.json b/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.07cdf57f.json
new file mode 100644
index 0000000000..51fe7352f5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.07cdf57f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:hold_off GUARD_OFF 07cdf57f",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if channel not in held.blocked:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.1672242a.json b/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.1672242a.json
new file mode 100644
index 0000000000..9107cb3a35
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.1672242a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:hold_off GUARD_OFF 1672242a",
+  "killed_by": "tests/block_duty.py",
+  "old": "            if why is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=8."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.6dbba714.json b/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.6dbba714.json
new file mode 100644
index 0000000000..53698594b7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.6dbba714.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:hold_off GUARD_OFF 6dbba714",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if not held.block_active(channel, now):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.a7f2521e.json b/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.a7f2521e.json
new file mode 100644
index 0000000000..9a49023fc1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.a7f2521e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:hold_off GUARD_OFF a7f2521e",
+  "killed_by": "tests/block_duty.py",
+  "old": "            if why is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.b855f9f8.json b/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.b855f9f8.json
new file mode 100644
index 0000000000..570b368d57
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.b855f9f8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:hold_off GUARD_OFF b855f9f8",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if prior is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.eacf3b99.json b/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.eacf3b99.json
new file mode 100644
index 0000000000..12d76e6f6d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/hold_off.GUARD_OFF.eacf3b99.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:hold_off GUARD_OFF eacf3b99",
+  "killed_by": "tests/block_duty.py",
+  "old": "        elif utc_elapsed_seconds(now, prior[1]) >= HOLD_OFF_MIN.total_seconds():",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/release_blocked.GUARD_OFF.6dbba714.json b/tests/mutation_ledger/killed_by/boost.py/release_blocked.GUARD_OFF.6dbba714.json
deleted file mode 100644
index e45cdc1ec6..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/release_blocked.GUARD_OFF.6dbba714.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:release_blocked GUARD_OFF 6dbba714",
-  "killed_by": "tests/block_duty.py",
-  "old": "        if not held.block_active(channel, now):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/release_blocked.GUARD_OFF.cba84026.json b/tests/mutation_ledger/killed_by/boost.py/release_blocked.GUARD_OFF.cba84026.json
deleted file mode 100644
index 8c0e0d7172..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/release_blocked.GUARD_OFF.cba84026.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:release_blocked GUARD_OFF cba84026",
-  "killed_by": "tests/block_duty.py",
-  "old": "        if block_release_reason(coord, channel, now, snap) is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/release_blocked.RETURN_DEL.eeb279c7.json b/tests/mutation_ledger/killed_by/boost.py/release_blocked.RETURN_DEL.eeb279c7.json
deleted file mode 100644
index 946b2af86d..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/release_blocked.RETURN_DEL.eeb279c7.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:release_blocked RETURN_DEL eeb279c7",
-  "killed_by": "tests/block_duty.py",
-  "old": "    return released",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/set_block.BOOLOP.217ce83a.json b/tests/mutation_ledger/killed_by/boost.py/set_block.BOOLOP.217ce83a.json
deleted file mode 100644
index a9227722a2..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/set_block.BOOLOP.217ce83a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:set_block BOOLOP 217ce83a",
-  "killed_by": "tests/block_duty.py",
-  "old": "    if active and block_release_reason(coord, channel, now) is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: BOOLOP (`if active or block_release_reason(coord, channel, now) is not None:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/set_block.BOOLOP.68a33215.json b/tests/mutation_ledger/killed_by/boost.py/set_block.BOOLOP.68a33215.json
new file mode 100644
index 0000000000..f14ca6c162
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/set_block.BOOLOP.68a33215.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:set_block BOOLOP 68a33215",
+  "killed_by": "tests/boost_duration.py",
+  "old": "    for one in _block_targets(held, channel, entry, now, extending=active and extend is not None):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`for one in _block_targets(held, channel, entry, now, extending=active or extend is not None):`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/set_block.GUARD_OFF.217ce83a.json b/tests/mutation_ledger/killed_by/boost.py/set_block.GUARD_OFF.217ce83a.json
deleted file mode 100644
index c4a011c264..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/set_block.GUARD_OFF.217ce83a.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:set_block GUARD_OFF 217ce83a",
-  "killed_by": "tests/block_duty.py",
-  "old": "    if active and block_release_reason(coord, channel, now) is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/space_learning_frozen.GUARD_OFF.102df8a4.json b/tests/mutation_ledger/killed_by/boost.py/space_learning_frozen.GUARD_OFF.102df8a4.json
deleted file mode 100644
index 8a75ebd47d..0000000000
--- a/tests/mutation_ledger/killed_by/boost.py/space_learning_frozen.GUARD_OFF.102df8a4.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/boost.py:space_learning_frozen GUARD_OFF 102df8a4",
-  "killed_by": "tests/boost_drift_replay.py",
-  "old": "    if space_boost_active(coord, now) or CHANNEL_SPACE in held.until:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 82d1f47f20c0557f6898f843960eaa64bb20cbfd: GUARD_OFF (`if False:`) took tests/boost_drift_replay.py from rc=0 failed=0 to rc=1 failed=4."
-}
diff --git a/tests/mutation_ledger/killed_by/boost.py/space_learning_frozen.GUARD_OFF.9c80bb99.json b/tests/mutation_ledger/killed_by/boost.py/space_learning_frozen.GUARD_OFF.9c80bb99.json
new file mode 100644
index 0000000000..e25e9ba0f1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/space_learning_frozen.GUARD_OFF.9c80bb99.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:space_learning_frozen GUARD_OFF 9c80bb99",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if space_boost_active(coord, now) or CHANNEL_SPACE in held.until or CHANNEL_SPACE in held.blocked:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/supply_link.BOOLOP.726249f4.json b/tests/mutation_ledger/killed_by/boost.py/supply_link.BOOLOP.726249f4.json
new file mode 100644
index 0000000000..c785d1b372
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/supply_link.BOOLOP.726249f4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:supply_link BOOLOP 726249f4",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if cooling and value is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if cooling or value is None:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.2ae4999e.json b/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.2ae4999e.json
new file mode 100644
index 0000000000..6a01cb53b4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.2ae4999e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:supply_link GUARD_OFF 2ae4999e",
+  "killed_by": "tests/block_duty.py",
+  "old": "        elif value is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.3895fa57.json b/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.3895fa57.json
new file mode 100644
index 0000000000..02e7e7439e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.3895fa57.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:supply_link GUARD_OFF 3895fa57",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if held.full_block(now):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.726249f4.json b/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.726249f4.json
new file mode 100644
index 0000000000..5f731347cb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.726249f4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:supply_link GUARD_OFF 726249f4",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if cooling and value is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.7f04eba5.json b/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.7f04eba5.json
new file mode 100644
index 0000000000..10cd152b7b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.7f04eba5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:supply_link GUARD_OFF 7f04eba5",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if not cooling or switch_on is True:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.fcd976f1.json b/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.fcd976f1.json
new file mode 100644
index 0000000000..1b0873bfe5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/supply_link.GUARD_OFF.fcd976f1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:supply_link GUARD_OFF fcd976f1",
+  "killed_by": "tests/block_duty.py",
+  "old": "    elif marked:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/boost.py/supply_link.RETURN_DEL.a8227ccf.json b/tests/mutation_ledger/killed_by/boost.py/supply_link.RETURN_DEL.a8227ccf.json
new file mode 100644
index 0000000000..f3ecc94159
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/boost.py/supply_link.RETURN_DEL.a8227ccf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/boost.py:supply_link RETURN_DEL a8227ccf",
+  "killed_by": "tests/block_duty.py",
+  "old": "    return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.RETURN_DEL.d7923b87.json b/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.RETURN_DEL.d7923b87.json
new file mode 100644
index 0000000000..f7733ef191
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/climate.py/HeatPumpOptimizerClimate.hvac_action.RETURN_DEL.d7923b87.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/climate.py:HeatPumpOptimizerClimate.hvac_action RETURN_DEL d7923b87",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        return None",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_suggested_optional.GUARD_OFF.072d9119.json b/tests/mutation_ledger/killed_by/config_flow.py/_suggested_optional.GUARD_OFF.072d9119.json
new file mode 100644
index 0000000000..e2b4e0693c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_suggested_optional.GUARD_OFF.072d9119.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_suggested_optional GUARD_OFF 072d9119",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if key in current:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.c294c9b7.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.c2bdda30.json
similarity index 64%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.c294c9b7.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.c2bdda30.json
index 7e0808e417..0714560d11 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.c294c9b7.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._fold_measured_cop.GUARD_OFF.c2bdda30.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_measured_cop GUARD_OFF c294c9b7",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._fold_measured_cop GUARD_OFF c2bdda30",
   "killed_by": "tests/features.py",
-  "old": "        if refusal := MeasuredCop.judge_floor(commanded, self._measured_power, params, draw, experiment):",
+  "old": "        if refusal := MeasuredCop.judge_floor(commanded, self._measured_power, params, draw, experiment, draw_range.inside_approach(draw) is not None):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=16."
 }
diff --git a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_accuracy.GUARD_OFF.fe5030a3.json b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_accuracy.GUARD_OFF.b36c07ff.json
similarity index 63%
rename from tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_accuracy.GUARD_OFF.fe5030a3.json
rename to tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_accuracy.GUARD_OFF.b36c07ff.json
index 55ee71d138..59f07af01f 100644
--- a/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_accuracy.GUARD_OFF.fe5030a3.json
+++ b/tests/mutation_ledger/killed_by/coordinator.py/HeatPumpOptimizerCoordinator._record_accuracy.GUARD_OFF.b36c07ff.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._record_accuracy GUARD_OFF fe5030a3",
+  "anchor": "custom_components/heatpump_optimizer/coordinator.py:HeatPumpOptimizerCoordinator._record_accuracy GUARD_OFF b36c07ff",
   "killed_by": "tests/features.py",
-  "old": "        if pending is not None and pending.get(\"split\") is not None and pairs_interval(_utc_age_seconds(now, pending[\"when\"]) / 3600.0) and not heat_energy.ran_hot_water(heat_energy.meter_of(self).attribution(pending[\"split\"])):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+  "old": "        if pending is not None and pending.get(\"split\") is not None and pairs_interval(_utc_age_seconds(now, pending[\"when\"]) / 3600.0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=10."
 }
diff --git a/tests/mutation_ledger/killed_by/device_prefill.py/resolve.GUARD_OFF.8dd2bd23.json b/tests/mutation_ledger/killed_by/device_prefill.py/resolve.GUARD_OFF.8dd2bd23.json
new file mode 100644
index 0000000000..5aa1f1d03a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/device_prefill.py/resolve.GUARD_OFF.8dd2bd23.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/device_prefill.py:resolve GUARD_OFF 8dd2bd23",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if source is None:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/@module.CONST.805aff0a.json b/tests/mutation_ledger/killed_by/dhw_charges.py/@module.CONST.805aff0a.json
index 4e1fcd591b..5a22fa20a6 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/@module.CONST.805aff0a.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/@module.CONST.805aff0a.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:<module> CONST 805aff0a",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "_STORE_MARGIN_K = 0.02",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`_STORE_MARGIN_K = 0.04`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`_STORE_MARGIN_K = 0.04`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/@module.CONST.819025de.json b/tests/mutation_ledger/killed_by/dhw_charges.py/@module.CONST.819025de.json
index 8f100f698d..545471c7ae 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/@module.CONST.819025de.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/@module.CONST.819025de.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:<module> CONST 819025de",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "_COP_KNOT_K = 1.0",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`_COP_KNOT_K = 2.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`_COP_KNOT_K = 2.0`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.__init__.CLAMP_DROP.073c5b69.json b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.__init__.CLAMP_DROP.073c5b69.json
index 59dfea130e..dbc9ac64bc 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.__init__.CLAMP_DROP.073c5b69.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.__init__.CLAMP_DROP.073c5b69.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:_StoreProgram.__init__ CLAMP_DROP 073c5b69",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "            self.lo, float(np.ceil(max(self.initial, float(np.max(self.ceilings))))) + 2.0 * _COP_KNOT_K, _COP_KNOT_K)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`self.lo, float(np.ceil((self.initial))) + 2.0 * _COP_KNOT_K, _COP_KNOT_K)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=10."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`self.lo, float(np.ceil((self.initial))) + 2.0 * _COP_KNOT_K, _COP_KNOT_K)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=10. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.__init__.CLAMP_DROP.e3d37ae9.json b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.__init__.CLAMP_DROP.e3d37ae9.json
index 1bb9441766..38e9a992ed 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.__init__.CLAMP_DROP.e3d37ae9.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.__init__.CLAMP_DROP.e3d37ae9.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:_StoreProgram.__init__ CLAMP_DROP e3d37ae9",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        self.lo = float(np.floor(min(self.initial, float(np.min(self.floors))))) - _COP_KNOT_K",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`self.lo = float(np.floor((self.initial))) - _COP_KNOT_K`) took tests/features.py from rc=0 failed=0 to rc=1 failed=12."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`self.lo = float(np.floor((self.initial))) - _COP_KNOT_K`) took tests/features.py from rc=0 failed=0 to rc=1 failed=12. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram._rise.RETURN_DEL.ad4cb87b.json b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram._rise.RETURN_DEL.ad4cb87b.json
index bb38f95872..12ae967ed0 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram._rise.RETURN_DEL.ad4cb87b.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram._rise.RETURN_DEL.ad4cb87b.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:_StoreProgram._rise RETURN_DEL ad4cb87b",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        return heat * self.ctx.dt / self.ctx.c_dhw",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.accepted.GUARD_OFF.268a674c.json b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.accepted.GUARD_OFF.268a674c.json
index 50c58a16d2..4f34c0ac36 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.accepted.GUARD_OFF.268a674c.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.accepted.GUARD_OFF.268a674c.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:_StoreProgram.accepted GUARD_OFF 268a674c",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "            if fitted is None or isinstance(fitted, np.ndarray):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.CMP_BOUND.b30ce7fa.json b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.CMP_BOUND.b30ce7fa.json
index 1c7dde9ba5..bf0a44d41f 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.CMP_BOUND.b30ce7fa.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.CMP_BOUND.b30ce7fa.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:_StoreProgram.plan CMP_BOUND b30ce7fa",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "                out[k] = self.levels[action[k]] if mask[k] and action[k] < len(self.levels) else float(",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`out[k] = self.levels[action[k]] if mask[k] and action[k] <= len(self.levels) else float(`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`out[k] = self.levels[action[k]] if mask[k] and action[k] <= len(self.levels) else float(`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.GUARD_OFF.2f0256bb.json b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.GUARD_OFF.2f0256bb.json
index 3ae8298cc0..ced5fd8af0 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.GUARD_OFF.2f0256bb.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.GUARD_OFF.2f0256bb.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:_StoreProgram.plan GUARD_OFF 2f0256bb",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        if not np.isfinite(cost).any():",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.place.CMP_BOUND.3a89afa4.json b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.place.CMP_BOUND.3a89afa4.json
index 50db5344b1..27f108bbf3 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.place.CMP_BOUND.3a89afa4.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.place.CMP_BOUND.3a89afa4.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:_StoreProgram.plan.place CMP_BOUND 3a89afa4",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "                    inside &= t <= self.ceilings[k] - _STORE_MARGIN_K + 1e-9",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`inside &= t < self.ceilings[k] - _STORE_MARGIN_K + 1e-9`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`inside &= t < self.ceilings[k] - _STORE_MARGIN_K + 1e-9`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.place.GUARD_OFF.11ab4ed8.json b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.place.GUARD_OFF.11ab4ed8.json
index 0bc1ea8e53..c16eacf274 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.place.GUARD_OFF.11ab4ed8.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/_StoreProgram.plan.place.GUARD_OFF.11ab4ed8.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:_StoreProgram.plan.place GUARD_OFF 11ab4ed8",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "                if charged:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=5. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/charge_refusal.GUARD_OFF.4763baed.json b/tests/mutation_ledger/killed_by/dhw_charges.py/charge_refusal.GUARD_OFF.4763baed.json
index d942d4aade..51f9797339 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/charge_refusal.GUARD_OFF.4763baed.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/charge_refusal.GUARD_OFF.4763baed.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:charge_refusal GUARD_OFF 4763baed",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "    if start_below is not None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/charge_refusal.GUARD_OFF.c9743976.json b/tests/mutation_ledger/killed_by/dhw_charges.py/charge_refusal.GUARD_OFF.c9743976.json
index da0bce1db4..19025779fd 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/charge_refusal.GUARD_OFF.c9743976.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/charge_refusal.GUARD_OFF.c9743976.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:charge_refusal GUARD_OFF c9743976",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        if lost.size:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.CLAMP_DROP.0f54c97d.json b/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.CLAMP_DROP.0f54c97d.json
index 5ab6a6c153..d595c99a23 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.CLAMP_DROP.0f54c97d.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.CLAMP_DROP.0f54c97d.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:commit_charges CLAMP_DROP 0f54c97d",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "    held = np.minimum(limits[0], walk[1:])",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`held = (limits[0])`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`held = (limits[0])`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.CLAMP_DROP.1e8af2ea.json b/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.CLAMP_DROP.1e8af2ea.json
index b3710d3bdd..d382bb69af 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.CLAMP_DROP.1e8af2ea.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.CLAMP_DROP.1e8af2ea.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:commit_charges CLAMP_DROP 1e8af2ea",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "    program = _StoreProgram(planner, ctx, plan, tank, (held, np.maximum(limits[1], walk[1:])), forced_off, space)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`program = _StoreProgram(planner, ctx, plan, tank, (held, (limits[1])), forced_off, space)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`program = _StoreProgram(planner, ctx, plan, tank, (held, (limits[1])), forced_off, space)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.RETURN_DEL.6881576e.json b/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.RETURN_DEL.6881576e.json
index 4c6cc3d5b7..db737a6a23 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.RETURN_DEL.6881576e.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.RETURN_DEL.6881576e.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:commit_charges RETURN_DEL 6881576e",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "    return min((c for c in proposed if isinstance(c, np.ndarray)), key=cost, default=plan)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.fits.RETURN_DEL.33f4dbe6.json b/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.fits.RETURN_DEL.33f4dbe6.json
index 8a3ade8608..29670bcc46 100644
--- a/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.fits.RETURN_DEL.33f4dbe6.json
+++ b/tests/mutation_ledger/killed_by/dhw_charges.py/commit_charges.fits.RETURN_DEL.33f4dbe6.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/dhw_charges.py:commit_charges.fits RETURN_DEL 33f4dbe6",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        return charge_refusal(candidate, start_below, temps_of, held, charge_running) or candidate",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=19."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=19. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.normalize_profile.CLAMP_DROP.e26d89c6.json b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.normalize_profile.CLAMP_DROP.e26d89c6.json
new file mode 100644
index 0000000000..ed8f430e26
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/dhw_learning.py/DhwProfileLearner.normalize_profile.CLAMP_DROP.e26d89c6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.normalize_profile CLAMP_DROP e26d89c6",
+  "killed_by": "tests/features.py",
+  "old": "            out = np.clip(raw * high, lo, hi)",
+  "reason": "Recorded by `mutation_table.py --drain`: CLAMP_DROP (`out = (raw * high)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.from_dict.BOOLOP.58d599ba.json b/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.from_dict.BOOLOP.58d599ba.json
deleted file mode 100644
index 3d4225c7d7..0000000000
--- a/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.from_dict.BOOLOP.58d599ba.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:DrawRange.from_dict BOOLOP 58d599ba",
-  "killed_by": "tests/features.py",
-  "old": "        if not (np.isfinite(lo) and np.isfinite(hi)):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 47b083b03a9dcbfb1e33679dc5f7d3313a5fed49: BOOLOP (`if not (np.isfinite(lo) or np.isfinite(hi)):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.from_dict.GUARD_OFF.58d599ba.json b/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.from_dict.GUARD_OFF.58d599ba.json
deleted file mode 100644
index 8302dfb391..0000000000
--- a/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.from_dict.GUARD_OFF.58d599ba.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:DrawRange.from_dict GUARD_OFF 58d599ba",
-  "killed_by": "tests/features.py",
-  "old": "        if not (np.isfinite(lo) and np.isfinite(hi)):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against b2b6acd64cde652676a568e93c05f021571ebe5e: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.from_dict.GUARD_OFF.9a5786aa.json b/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.from_dict.GUARD_OFF.9a5786aa.json
new file mode 100644
index 0000000000..2a8b2407e3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/DrawRange.from_dict.GUARD_OFF.9a5786aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:DrawRange.from_dict GUARD_OFF 9a5786aa",
+  "killed_by": "tests/features_surface.py",
+  "old": "        if config is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.BOOLOP.9ec55059.json b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.BOOLOP.9ec55059.json
new file mode 100644
index 0000000000..e29c7dfe3d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.BOOLOP.9ec55059.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_fold_window BOOLOP 9ec55059",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if not sweep and is_idle_reading(dhw, command, blocked=blocked):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not sweep or is_idle_reading(dhw, command, blocked=blocked):`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.dc29709b.json b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.BOOLOP.dc29709b.json
similarity index 92%
rename from tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.dc29709b.json
rename to tests/mutation_ledger/killed_by/draw_range.py/_fold_window.BOOLOP.dc29709b.json
index 704b09b3cd..f05a55d7e0 100644
--- a/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.dc29709b.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.BOOLOP.dc29709b.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold BOOLOP dc29709b",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_fold_window BOOLOP dc29709b",
   "killed_by": "tests/features.py",
   "old": "    if experiment_s is not None and draw.takes_ceiling(drawn_kw, command):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if experiment_s is not None or draw.takes_ceiling(drawn_kw, command):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.0a81fe2a.json b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.0a81fe2a.json
new file mode 100644
index 0000000000..1ffc567f9a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.0a81fe2a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_fold_window GUARD_OFF 0a81fe2a",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    if drawn_kw is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.55b57a0f.json b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.55b57a0f.json
new file mode 100644
index 0000000000..86c1bb553a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.55b57a0f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_fold_window GUARD_OFF 55b57a0f",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    if not running:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_actuation.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.d5c7f825.json b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.9ec55059.json
similarity index 51%
rename from tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.d5c7f825.json
rename to tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.9ec55059.json
index 0a25d3c053..ac73f3be6d 100644
--- a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.d5c7f825.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.9ec55059.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold GUARD_OFF d5c7f825",
-  "killed_by": "tests/structure.py",
-  "old": "    if not sweep and is_idle_reading(dhw, command, blocked=frozen or distorted or defrost):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_fold_window GUARD_OFF 9ec55059",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if not sweep and is_idle_reading(dhw, command, blocked=blocked):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.d042d302.json b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.d042d302.json
similarity index 89%
rename from tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.d042d302.json
rename to tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.d042d302.json
index bae72c78be..8271995631 100644
--- a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.d042d302.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.d042d302.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold GUARD_OFF d042d302",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_fold_window GUARD_OFF d042d302",
   "killed_by": "tests/features.py",
   "old": "        if not ceiling_frozen:",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=9."
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.d18dd8b6.json b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.d18dd8b6.json
new file mode 100644
index 0000000000..81c3d3e88a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.d18dd8b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_fold_window GUARD_OFF d18dd8b6",
+  "killed_by": "tests/features_surface.py",
+  "old": "    elif not sweep:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=6."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.dc29709b.json b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.dc29709b.json
similarity index 90%
rename from tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.dc29709b.json
rename to tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.dc29709b.json
index 33b15211f0..cb3dc2da4f 100644
--- a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.dc29709b.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/_fold_window.GUARD_OFF.dc29709b.json
@@ -1,5 +1,5 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold GUARD_OFF dc29709b",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:_fold_window GUARD_OFF dc29709b",
   "killed_by": "tests/structure.py",
   "old": "    if experiment_s is not None and draw.takes_ceiling(drawn_kw, command):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/approach_floor_kw.RETURN_DEL.0029f189.json b/tests/mutation_ledger/killed_by/draw_range.py/approach_floor_kw.RETURN_DEL.0029f189.json
new file mode 100644
index 0000000000..06bbbf45f2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/approach_floor_kw.RETURN_DEL.0029f189.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:approach_floor_kw RETURN_DEL 0029f189",
+  "killed_by": "tests/features_surface.py",
+  "old": "    return float(params.min_electrical_power) if draw.floor_kw is None else draw.floor_kw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/expect.CMP_BOUND.3d811fd1.json b/tests/mutation_ledger/killed_by/draw_range.py/expect.CMP_BOUND.3d811fd1.json
new file mode 100644
index 0000000000..733b7659e4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/expect.CMP_BOUND.3d811fd1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:expect CMP_BOUND 3d811fd1",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return draw.approach.expect(total, inside=excess > 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return draw.approach.expect(total, inside=excess >= 0.0)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/expect.RETURN_DEL.3d811fd1.json b/tests/mutation_ledger/killed_by/draw_range.py/expect.RETURN_DEL.3d811fd1.json
new file mode 100644
index 0000000000..d28dca42ff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/expect.RETURN_DEL.3d811fd1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:expect RETURN_DEL 3d811fd1",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return draw.approach.expect(total, inside=excess > 0.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.4c695e41.json b/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.4c695e41.json
new file mode 100644
index 0000000000..0f5358e2fe
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.4c695e41.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold BOOLOP 4c695e41",
+  "killed_by": "tests/features_surface.py",
+  "old": "        draw, drawn_kw, split, params, span, sample=not sweep and (running or not blocked))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`draw, drawn_kw, split, params, span, sample=not sweep or (running or not blocked))`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.ad5de89a.json b/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.ad5de89a.json
new file mode 100644
index 0000000000..c7c71ab78b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.ad5de89a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold BOOLOP ad5de89a",
+  "killed_by": "tests/features.py",
+  "old": "    experiment_s = span.start_s if span is not None and span.experiment else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`experiment_s = span.start_s if span is not None or span.experiment else None`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.d5c7f825.json b/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.d5c7f825.json
deleted file mode 100644
index 2fb05459ca..0000000000
--- a/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.d5c7f825.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold BOOLOP d5c7f825",
-  "killed_by": "tests/features.py",
-  "old": "    if not sweep and is_idle_reading(dhw, command, blocked=frozen or distorted or defrost):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not sweep or is_idle_reading(dhw, command, blocked=frozen or distorted or defrost):`) took tests/features.py from rc=0 failed=0 to rc=1 failed=19."
-}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.f468c920.json b/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.f468c920.json
new file mode 100644
index 0000000000..790d22987a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/fold.BOOLOP.f468c920.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold BOOLOP f468c920",
+  "killed_by": "tests/features.py",
+  "old": "    if span is not None and span.charged:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if span is not None or span.charged:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.50adad8e.json b/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.50adad8e.json
deleted file mode 100644
index 26a9f18c72..0000000000
--- a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.50adad8e.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold GUARD_OFF 50adad8e",
-  "killed_by": "tests/structure.py",
-  "old": "    if not is_running_space(drawn_kw, space, dhw, frozen=frozen, distorted=distorted, defrost=defrost):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.d18dd8b6.json b/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.d18dd8b6.json
deleted file mode 100644
index 2f3fc32118..0000000000
--- a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.d18dd8b6.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold GUARD_OFF d18dd8b6",
-  "killed_by": "tests/features.py",
-  "old": "    elif not sweep:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=45."
-}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.0a81fe2a.json b/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.f468c920.json
similarity index 70%
rename from tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.0a81fe2a.json
rename to tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.f468c920.json
index 7ae9595e05..c0d8d77f8a 100644
--- a/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.0a81fe2a.json
+++ b/tests/mutation_ledger/killed_by/draw_range.py/fold.GUARD_OFF.f468c920.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold GUARD_OFF 0a81fe2a",
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:fold GUARD_OFF f468c920",
   "killed_by": "tests/features.py",
-  "old": "    if drawn_kw is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "old": "    if span is not None and span.charged:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/inside_approach.RETURN_DEL.2fa8f3be.json b/tests/mutation_ledger/killed_by/draw_range.py/inside_approach.RETURN_DEL.2fa8f3be.json
new file mode 100644
index 0000000000..6fd598e0a2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/inside_approach.RETURN_DEL.2fa8f3be.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:inside_approach RETURN_DEL 2fa8f3be",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return None if draw is None else draw.approach.expected_kw",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/received_schedule.GUARD_OFF.eeef6d5a.json b/tests/mutation_ledger/killed_by/draw_range.py/received_schedule.GUARD_OFF.eeef6d5a.json
new file mode 100644
index 0000000000..514e01e56a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/received_schedule.GUARD_OFF.eeef6d5a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:received_schedule GUARD_OFF eeef6d5a",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if not space:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/received_schedule.RETURN_DEL.0b65ece9.json b/tests/mutation_ledger/killed_by/draw_range.py/received_schedule.RETURN_DEL.0b65ece9.json
new file mode 100644
index 0000000000..870e7c776d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/received_schedule.RETURN_DEL.0b65ece9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:received_schedule RETURN_DEL 0b65ece9",
+  "killed_by": "tests/features.py",
+  "old": "    return runs.received(np.asarray(space, dtype=float), np.asarray(dhw if dhw else 0.0, dtype=float), solve_approach(draw, params, now.timestamp()), dt=dt_h, p_max=params.max_electrical_power)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/solve_approach.BOOLOP.5e30d6e8.json b/tests/mutation_ledger/killed_by/draw_range.py/solve_approach.BOOLOP.5e30d6e8.json
new file mode 100644
index 0000000000..432f220ebc
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/solve_approach.BOOLOP.5e30d6e8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:solve_approach BOOLOP 5e30d6e8",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if entry.size == 0 and ramp.size == 0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if entry.size == 0 or ramp.size == 0:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/solve_approach.GUARD_OFF.5e30d6e8.json b/tests/mutation_ledger/killed_by/draw_range.py/solve_approach.GUARD_OFF.5e30d6e8.json
new file mode 100644
index 0000000000..69b86494ef
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/solve_approach.GUARD_OFF.5e30d6e8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:solve_approach GUARD_OFF 5e30d6e8",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if entry.size == 0 and ramp.size == 0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/solve_approach.GUARD_OFF.e036f3da.json b/tests/mutation_ledger/killed_by/draw_range.py/solve_approach.GUARD_OFF.e036f3da.json
new file mode 100644
index 0000000000..1cfc2434fe
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/solve_approach.GUARD_OFF.e036f3da.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:solve_approach GUARD_OFF e036f3da",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if draw is None or draw.approach.config != (float(params.min_electrical_power), float(params.max_electrical_power)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/draw_range.py/solve_approach.RETURN_DEL.f3066a86.json b/tests/mutation_ledger/killed_by/draw_range.py/solve_approach.RETURN_DEL.f3066a86.json
new file mode 100644
index 0000000000..4e85c21cc8
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/draw_range.py/solve_approach.RETURN_DEL.f3066a86.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/draw_range.py:solve_approach RETURN_DEL f3066a86",
+  "killed_by": "tests/structure.py",
+  "old": "    return runs.Approach(entry, ramp, draw.approach.age_h(now_s), BIN_MIN / 60.0)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/structure.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/entity.py/HeatPumpOptimizerEntity.__init_subclass__.GUARD_OFF.54254dc2.json b/tests/mutation_ledger/killed_by/entity.py/HeatPumpOptimizerEntity.__init_subclass__.GUARD_OFF.54254dc2.json
new file mode 100644
index 0000000000..19ecb03783
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/entity.py/HeatPumpOptimizerEntity.__init_subclass__.GUARD_OFF.54254dc2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/entity.py:HeatPumpOptimizerEntity.__init_subclass__ GUARD_OFF 54254dc2",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "            if getattr(prop.fget, \"_finite_scrubbed\", False):",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/@module.CONST.9b7aa69c.json b/tests/mutation_ledger/killed_by/flow_meter.py/@module.CONST.9b7aa69c.json
new file mode 100644
index 0000000000..28e0296636
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/@module.CONST.9b7aa69c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:<module> CONST 9b7aa69c",
+  "killed_by": "tests/features_inputs.py",
+  "old": "MIN_RUN_FLOW_KG_S = 0.02",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CONST (`MIN_RUN_FLOW_KG_S = 0.04`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/metered_run.GUARD_OFF.55b57a0f.json b/tests/mutation_ledger/killed_by/flow_meter.py/metered_run.GUARD_OFF.55b57a0f.json
new file mode 100644
index 0000000000..fc3a3dedd1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/metered_run.GUARD_OFF.55b57a0f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:metered_run GUARD_OFF 55b57a0f",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if not running:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/metered_run.GUARD_OFF.87805a14.json b/tests/mutation_ledger/killed_by/flow_meter.py/metered_run.GUARD_OFF.87805a14.json
new file mode 100644
index 0000000000..767037bbd5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/metered_run.GUARD_OFF.87805a14.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:metered_run GUARD_OFF 87805a14",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if sees_dhw or duty == SPACE:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/metered_run.GUARD_OFF.bf27f328.json b/tests/mutation_ledger/killed_by/flow_meter.py/metered_run.GUARD_OFF.bf27f328.json
new file mode 100644
index 0000000000..0bfb5d073f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/metered_run.GUARD_OFF.bf27f328.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:metered_run GUARD_OFF bf27f328",
+  "killed_by": "tests/features.py",
+  "old": "    if running is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/metered_run.RETURN_DEL.4f66f72f.json b/tests/mutation_ledger/killed_by/flow_meter.py/metered_run.RETURN_DEL.4f66f72f.json
new file mode 100644
index 0000000000..f94a2c3b22
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/metered_run.RETURN_DEL.4f66f72f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:metered_run RETURN_DEL 4f66f72f",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return None if duty is None else RUN_UNSEEN",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/needs_probes.BOOLOP.e003f59e.json b/tests/mutation_ledger/killed_by/flow_meter.py/needs_probes.BOOLOP.e003f59e.json
new file mode 100644
index 0000000000..858ace4c63
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/needs_probes.BOOLOP.e003f59e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:needs_probes BOOLOP e003f59e",
+  "killed_by": "tests/features.py",
+  "old": "    changed = any(k in page and page[k] != current.get(k) for k in FLOW_HEAT_KEYS)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`changed = any(k in page or page[k] != current.get(k) for k in FLOW_HEAT_KEYS)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/needs_probes.GUARD_OFF.60ea6e0b.json b/tests/mutation_ledger/killed_by/flow_meter.py/needs_probes.GUARD_OFF.60ea6e0b.json
new file mode 100644
index 0000000000..d2d9e2e50d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/needs_probes.GUARD_OFF.60ea6e0b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:needs_probes GUARD_OFF 60ea6e0b",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if changed and saved.get(flow) and not all(map(saved.get, probes)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/needs_probes.RETURN_DEL.5e4fa825.json b/tests/mutation_ledger/killed_by/flow_meter.py/needs_probes.RETURN_DEL.5e4fa825.json
new file mode 100644
index 0000000000..4e975fa6eb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/needs_probes.RETURN_DEL.5e4fa825.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:needs_probes RETURN_DEL 5e4fa825",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    return {}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_heat_output_kw.GUARD_OFF.4e893582.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_heat_output_kw.GUARD_OFF.4e893582.json
new file mode 100644
index 0000000000..edcb3f5772
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_heat_output_kw.GUARD_OFF.4e893582.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_heat_output_kw GUARD_OFF 4e893582",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if not probe_install(cfg).flow_heat:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_heat_output_kw.GUARD_OFF.6841a7c3.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_heat_output_kw.GUARD_OFF.6841a7c3.json
deleted file mode 100644
index 2225789295..0000000000
--- a/tests/mutation_ledger/killed_by/flow_meter.py/read_heat_output_kw.GUARD_OFF.6841a7c3.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_heat_output_kw GUARD_OFF 6841a7c3",
-  "killed_by": "tests/features.py",
-  "old": "    if cap.measured_heat:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 9586fce081411da3e552aab930919c40e2b2b233: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=8."
-}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/read_heat_output_kw.GUARD_OFF.889cc5e8.json b/tests/mutation_ledger/killed_by/flow_meter.py/read_heat_output_kw.GUARD_OFF.889cc5e8.json
new file mode 100644
index 0000000000..3bbf08bbea
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/read_heat_output_kw.GUARD_OFF.889cc5e8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:read_heat_output_kw GUARD_OFF 889cc5e8",
+  "killed_by": "tests/features.py",
+  "old": "    if cfg.get(const.CONF_THERMAL_POWER_ENTITY):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/thermal_output_kw.GUARD_OFF.94d23856.json b/tests/mutation_ledger/killed_by/flow_meter.py/thermal_output_kw.GUARD_OFF.94d23856.json
new file mode 100644
index 0000000000..e7303569a5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/thermal_output_kw.GUARD_OFF.94d23856.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:thermal_output_kw GUARD_OFF 94d23856",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if run == RUN_UNSEEN:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/flow_meter.py/thermal_output_kw.GUARD_OFF.affd4571.json b/tests/mutation_ledger/killed_by/flow_meter.py/thermal_output_kw.GUARD_OFF.affd4571.json
new file mode 100644
index 0000000000..fca272a662
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/flow_meter.py/thermal_output_kw.GUARD_OFF.affd4571.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/flow_meter.py:thermal_output_kw GUARD_OFF affd4571",
+  "killed_by": "tests/features_inputs.py",
+  "old": "    if run == RUN_STOPPED:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/freq_control.py/FrequencyMap.summary.RETURN_DEL.7edb83fa.json b/tests/mutation_ledger/killed_by/freq_control.py/FrequencyMap.summary.RETURN_DEL.7edb83fa.json
new file mode 100644
index 0000000000..f88896b9ce
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/freq_control.py/FrequencyMap.summary.RETURN_DEL.7edb83fa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.summary RETURN_DEL 7edb83fa",
+  "killed_by": "tests/features.py",
+  "old": "        return out",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.BOOLOP.38740219.json b/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.BOOLOP.38740219.json
new file mode 100644
index 0000000000..c22bf6ad22
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.BOOLOP.38740219.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/frontend.py:_register_lovelace_resource BOOLOP 38740219",
+  "killed_by": "tests/frontend.py",
+  "old": "            if other != base and other.endswith(f\"/{CARD_FILENAME}\"):",
+  "reason": "Measured by `tools/audit/seat/mutant_run.py --spec` at 201727cd67f357c525274790eebda9c26cf730dc (NULL survived; survived at the merge base's tests/frontend.py): the mutant fails tests/frontend.py's check 'no shadow-copy warning for an unrelated resource or our own stale entry' and no other."
+}
diff --git a/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.BOOLOP.82edf9b6.json b/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.BOOLOP.82edf9b6.json
new file mode 100644
index 0000000000..7eff05ec25
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.BOOLOP.82edf9b6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/frontend.py:_register_lovelace_resource BOOLOP 82edf9b6",
+  "killed_by": "tests/frontend.py",
+  "old": "        if resources is None and isinstance(lovelace, dict):",
+  "reason": "Measured by `tools/audit/seat/mutant_run.py --spec` at 201727cd67f357c525274790eebda9c26cf730dc (NULL survived; survived at the merge base's tests/frontend.py): the mutant fails tests/frontend.py's check 'object-style lovelace without resources gets the manual-add INFO, no warning' and no other."
+}
diff --git a/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.GUARD_OFF.4a3e0a82.json b/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.GUARD_OFF.4a3e0a82.json
new file mode 100644
index 0000000000..8f750b4bd9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.GUARD_OFF.4a3e0a82.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/frontend.py:_register_lovelace_resource GUARD_OFF 4a3e0a82",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "        if resources is None:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.GUARD_OFF.6932e9fb.json b/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.GUARD_OFF.6932e9fb.json
new file mode 100644
index 0000000000..f92aa34609
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.GUARD_OFF.6932e9fb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/frontend.py:_register_lovelace_resource GUARD_OFF 6932e9fb",
+  "killed_by": "tests/frontend.py",
+  "old": "        if lovelace is None:",
+  "reason": "Measured by `tools/audit/seat/mutant_run.py --spec` at 201727cd67f357c525274790eebda9c26cf730dc (NULL survived; survived at the merge base's tests/frontend.py): the mutant fails tests/frontend.py's check 'absent lovelace data logs only the not-initialised debug note' and no other."
+}
diff --git a/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.GUARD_OFF.8bed99e2.json b/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.GUARD_OFF.8bed99e2.json
new file mode 100644
index 0000000000..0dd71ef826
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/frontend.py/_register_lovelace_resource.GUARD_OFF.8bed99e2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/frontend.py:_register_lovelace_resource GUARD_OFF 8bed99e2",
+  "killed_by": "tests/frontend.py",
+  "old": "        elif hasattr(resources, \"data\"):",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`elif False:`) took tests/frontend.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/frontend.py/_www_dir.RETURN_DEL.d3737df2.json b/tests/mutation_ledger/killed_by/frontend.py/_www_dir.RETURN_DEL.d3737df2.json
new file mode 100644
index 0000000000..8c1cd786ee
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/frontend.py/_www_dir.RETURN_DEL.d3737df2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/frontend.py:_www_dir RETURN_DEL d3737df2",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return os.path.join(os.path.dirname(__file__), \"www\")",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/frontend.py/async_register_frontend.GUARD_OFF.4d947b84.json b/tests/mutation_ledger/killed_by/frontend.py/async_register_frontend.GUARD_OFF.4d947b84.json
new file mode 100644
index 0000000000..9fd5dd5a6c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/frontend.py/async_register_frontend.GUARD_OFF.4d947b84.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/frontend.py:async_register_frontend GUARD_OFF 4d947b84",
+  "killed_by": "tests/frontend.py",
+  "old": "    if hass.data.get(_FLAG):",
+  "reason": "Measured by `tools/audit/seat/mutant_run.py --spec` at 201727cd67f357c525274790eebda9c26cf730dc (NULL survived; survived at the merge base's tests/frontend.py): the mutant fails tests/frontend.py's check 'a second config entry registers neither the static path nor the resource again' and no other."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_bool.GUARD_OFF.1d38d74f.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_bool.GUARD_OFF.1d38d74f.json
deleted file mode 100644
index 4d7a9eca6b..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_bool.GUARD_OFF.1d38d74f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read_bool GUARD_OFF 1d38d74f",
-  "killed_by": "tests/debug_collect.py",
-  "old": "            if reading.problem is None:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_flow_kg_s.BOOLOP.dd50b407.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_flow_kg_s.BOOLOP.dd50b407.json
new file mode 100644
index 0000000000..f7e2c5daa1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_flow_kg_s.BOOLOP.dd50b407.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read_flow_kg_s BOOLOP dd50b407",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if min_kg_s is not None and converted < min_kg_s:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if min_kg_s is not None or converted < min_kg_s:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_flow_kg_s.CMP_BOUND.dd50b407.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_flow_kg_s.CMP_BOUND.dd50b407.json
new file mode 100644
index 0000000000..2c8059fda6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_flow_kg_s.CMP_BOUND.dd50b407.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read_flow_kg_s CMP_BOUND dd50b407",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        if min_kg_s is not None and converted < min_kg_s:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if min_kg_s is not None and converted <= min_kg_s:`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_flow_kg_s.GUARD_OFF.dd50b407.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_flow_kg_s.GUARD_OFF.dd50b407.json
new file mode 100644
index 0000000000..f39ff77fed
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_flow_kg_s.GUARD_OFF.dd50b407.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read_flow_kg_s GUARD_OFF dd50b407",
+  "killed_by": "tests/debug_collect.py",
+  "old": "        if min_kg_s is not None and converted < min_kg_s:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_power_kw.GUARD_OFF.1d38d74f.json b/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_power_kw.GUARD_OFF.1d38d74f.json
deleted file mode 100644
index d10f32453e..0000000000
--- a/tests/mutation_ledger/killed_by/inputs.py/InputReader.read_power_kw.GUARD_OFF.1d38d74f.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/inputs.py:InputReader.read_power_kw GUARD_OFF 1d38d74f",
-  "killed_by": "tests/debug_collect.py",
-  "old": "            if reading.problem is None:",
-  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/debug_collect.py from rc=0 failed=0 to rc=1 failed=3."
-}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard._load_switch_record.BOOLOP.20cf814b.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard._load_switch_record.BOOLOP.20cf814b.json
new file mode 100644
index 0000000000..ea8237e092
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard._load_switch_record.BOOLOP.20cf814b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard._load_switch_record BOOLOP 20cf814b",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "            self.disinfect.owned = [o for o in owned if isinstance(o, str) and o]",
+  "reason": "Recorded by `mutation_table.py --drain`: BOOLOP (`self.disinfect.owned = [o for o in owned if isinstance(o, str) or o]`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_save.GUARD_OFF.7873d025.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_save.GUARD_OFF.7873d025.json
new file mode 100644
index 0000000000..3c5bb710bd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_save.GUARD_OFF.7873d025.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.async_save GUARD_OFF 7873d025",
+  "killed_by": "tests/finite_boundary.py",
+  "old": "        if self.attempt is not None:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/finite_boundary.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track.CLAMP_DROP.20ba716f.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track.CLAMP_DROP.20ba716f.json
new file mode 100644
index 0000000000..870dfb081e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track.CLAMP_DROP.20ba716f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.async_track CLAMP_DROP 20ba716f",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                    self.hold_minutes += min(gap_min, 90.0)",
+  "reason": "Pinned by R11-MUTPIN-legionella (mutant_run.py --spec, NULL surviving): CLAMP_DROP (`self.hold_minutes += (gap_min)`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1, failing only `R11-MUTPIN-legionella 20ba716f one long observation gap claims at most 90 min of hold`."
+}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track.CMP_BOUND.44ac87d4.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track.CMP_BOUND.44ac87d4.json
new file mode 100644
index 0000000000..fc4bf1fea1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track.CMP_BOUND.44ac87d4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.async_track CMP_BOUND 44ac87d4",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if dhw_temp < target - 1.5:",
+  "reason": "Pinned by R11-MUTPIN-legionella (mutant_run.py --spec, NULL surviving): CMP_BOUND (`if dhw_temp <= target - 1.5:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1, failing only `R11-MUTPIN-legionella 44ac87d4 a reading on target less 1.5 keeps the hold`."
+}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track.CMP_BOUND.667a5f81.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track.CMP_BOUND.667a5f81.json
new file mode 100644
index 0000000000..7db3d33413
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track.CMP_BOUND.667a5f81.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.async_track CMP_BOUND 667a5f81",
+  "killed_by": "tests/guard_pins.py",
+  "old": "                if self.hold_minutes < DHW_LEGIONELLA_HOLD_MINUTES:",
+  "reason": "Pinned by R11-MUTPIN-legionella (mutant_run.py --spec, NULL surviving): CMP_BOUND (`if self.hold_minutes <= DHW_LEGIONELLA_HOLD_MINUTES:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1, failing only `R11-MUTPIN-legionella 667a5f81 a hold of exactly the hold minutes credits the cycle`."
+}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.bb4d484e.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.bb4d484e.json
new file mode 100644
index 0000000000..aa9441456d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.bb4d484e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.async_track_cycle CMP_BOUND bb4d484e",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if peak >= target - 1.0:",
+  "reason": "Pinned by R11-MUTPIN-legionella (mutant_run.py --spec, NULL surviving): CMP_BOUND (`if peak > target - 1.0:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1, failing only `R11-MUTPIN-legionella bb4d484e a peak on target less 1.0 raises no unreachable notice`."
+}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.dc140971.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.dc140971.json
new file mode 100644
index 0000000000..55322fd5f9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.async_track_cycle.CMP_BOUND.dc140971.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.async_track_cycle CMP_BOUND dc140971",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            and utc_elapsed_seconds(self.last_cycle, started) >= 0",
+  "reason": "Pinned by R11-MUTPIN-legionella (mutant_run.py --spec, NULL surviving): CMP_BOUND (`and utc_elapsed_seconds(self.last_cycle, started) > 0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1, failing only `R11-MUTPIN-legionella dc140971 a credit at the boost's start instant is success`."
+}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.check_mode_block.CMP_BOUND.d21ebba6.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.check_mode_block.CMP_BOUND.d21ebba6.json
new file mode 100644
index 0000000000..4e5605b18a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.check_mode_block.CMP_BOUND.d21ebba6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.check_mode_block CMP_BOUND d21ebba6",
+  "killed_by": "tests/guard_pins.py",
+  "old": "            and due < 0.0",
+  "reason": "Pinned by R11-MUTPIN-legionella (mutant_run.py --spec, NULL surviving): CMP_BOUND (`and due <= 0.0`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1, failing only `R11-MUTPIN-legionella d21ebba6 a cycle due this hour is not mode-blocked overdue`."
+}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.check_mode_block.GUARD_OFF.6a65d5f8.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.check_mode_block.GUARD_OFF.6a65d5f8.json
new file mode 100644
index 0000000000..c53422a7f3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.check_mode_block.GUARD_OFF.6a65d5f8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.check_mode_block GUARD_OFF 6a65d5f8",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if overdue_days == self.mode_block_notice:",
+  "reason": "Pinned by R11-MUTPIN-legionella (mutant_run.py --spec, NULL surviving): GUARD_OFF (`if False:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1, failing only `R11-MUTPIN-legionella 6a65d5f8 an unchanged mode block writes its notice once`."
+}
diff --git a/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.due_in_hours.RETURN_DEL.a193348e.json b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.due_in_hours.RETURN_DEL.a193348e.json
new file mode 100644
index 0000000000..c35eaf2905
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/legionella.py/LegionellaGuard.due_in_hours.RETURN_DEL.a193348e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/legionella.py:LegionellaGuard.due_in_hours RETURN_DEL a193348e",
+  "killed_by": "tests/features.py",
+  "old": "        return float(round(params.dhw_legionella_interval_days * 24.0 - since, 1))",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/mixing_valve.py/flow_setpoint.CLAMP_DROP.ed6e557b.json b/tests/mutation_ledger/killed_by/mixing_valve.py/flow_setpoint.CLAMP_DROP.ed6e557b.json
new file mode 100644
index 0000000000..32d594c61f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/mixing_valve.py/flow_setpoint.CLAMP_DROP.ed6e557b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/mixing_valve.py:flow_setpoint CLAMP_DROP ed6e557b",
+  "killed_by": "tests/features.py",
+  "old": "    return target_temp + q_hold / max(emitter_ua, 1e-6)",
+  "reason": "Recorded by `mutation_table.py --drain`: CLAMP_DROP (`return target_temp + q_hold / (emitter_ua)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_combi_flux_exchange.GUARD_OFF.5afe5330.json b/tests/mutation_ledger/killed_by/optimizer.py/_combi_flux_exchange.GUARD_OFF.5afe5330.json
index a4c946d049..ec06ad3d77 100644
--- a/tests/mutation_ledger/killed_by/optimizer.py/_combi_flux_exchange.GUARD_OFF.5afe5330.json
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_combi_flux_exchange.GUARD_OFF.5afe5330.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/optimizer.py:_combi_flux_exchange GUARD_OFF 5afe5330",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        if np.allclose(plan, dhw_power, atol=1e-4):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_combi_flux_exchange.short.RETURN_DEL.0581556e.json b/tests/mutation_ledger/killed_by/optimizer.py/_combi_flux_exchange.short.RETURN_DEL.0581556e.json
index 0fab3edeaf..95764d60fb 100644
--- a/tests/mutation_ledger/killed_by/optimizer.py/_combi_flux_exchange.short.RETURN_DEL.0581556e.json
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_combi_flux_exchange.short.RETURN_DEL.0581556e.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/optimizer.py:_combi_flux_exchange.short RETURN_DEL 0581556e",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        return float(np.max(gaps))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/optimizer.py/_shipped_and_received.RETURN_DEL.d631f182.json b/tests/mutation_ledger/killed_by/optimizer.py/_shipped_and_received.RETURN_DEL.f4412b97.json
similarity index 62%
rename from tests/mutation_ledger/killed_by/optimizer.py/_shipped_and_received.RETURN_DEL.d631f182.json
rename to tests/mutation_ledger/killed_by/optimizer.py/_shipped_and_received.RETURN_DEL.f4412b97.json
index f1bc862fd8..1308173fce 100644
--- a/tests/mutation_ledger/killed_by/optimizer.py/_shipped_and_received.RETURN_DEL.d631f182.json
+++ b/tests/mutation_ledger/killed_by/optimizer.py/_shipped_and_received.RETURN_DEL.f4412b97.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_shipped_and_received RETURN_DEL d631f182",
+  "anchor": "custom_components/heatpump_optimizer/optimizer.py:_shipped_and_received RETURN_DEL f4412b97",
   "killed_by": "tests/features.py",
-  "old": "    return space, dhw, duty_legs.delivered_space(space, dhw, avail, _duty_floor(opt))",
+  "old": "    return space, dhw, duty_legs.delivered_space(received, dhw, avail, _duty_floor(opt))",
   "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/prefill_offer.py/offered.GUARD_OFF.7bbf3a7d.json b/tests/mutation_ledger/killed_by/prefill_offer.py/offered.GUARD_OFF.7bbf3a7d.json
new file mode 100644
index 0000000000..9c67937283
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/prefill_offer.py/offered.GUARD_OFF.7bbf3a7d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/prefill_offer.py:offered GUARD_OFF 7bbf3a7d",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if qualifies(resolution, minimum):",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/prefill_offer.py/qualifies.RETURN_DEL.26f86aef.json b/tests/mutation_ledger/killed_by/prefill_offer.py/qualifies.RETURN_DEL.26f86aef.json
new file mode 100644
index 0000000000..0a41c68f9e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/prefill_offer.py/qualifies.RETURN_DEL.26f86aef.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/prefill_offer.py:qualifies RETURN_DEL 26f86aef",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return tabled > 0 or fallback_roles(resolution) >= minimum",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/config_flow_steps.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_arbitrate.GUARD_OFF.382420d1.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_arbitrate.GUARD_OFF.382420d1.json
deleted file mode 100644
index b0e8465048..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/_arbitrate.GUARD_OFF.382420d1.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_arbitrate GUARD_OFF 382420d1",
-  "killed_by": "tests/block_duty.py",
-  "old": "    if boost.release_blocked(coord, inp, now):",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_differs.CMP_BOUND.a7850068.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_differs.CMP_BOUND.a7850068.json
new file mode 100644
index 0000000000..bf5dbe622e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_differs.CMP_BOUND.a7850068.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_differs CMP_BOUND a7850068",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    return bool(abs(observed - value) > SETPOINT_TOLERANCE)",
+  "reason": "Pinned by R11-MUTPIN-pump-arbiter: CMP_BOUND (`return bool(abs(observed - value) >= SETPOINT_TOLERANCE)`) fails tests/features_actuation.py's check \"a set-point reading exactly the tolerance from the write is held; 0.5 K from it differs\" (mutant_run.py --spec: KILLED at the head, SURVIVED at the merge base, NULL survived both)."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.CMP_BOUND.32ebc689.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.CMP_BOUND.32ebc689.json
new file mode 100644
index 0000000000..8a43c15c08
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/_leased.CMP_BOUND.32ebc689.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:_leased CMP_BOUND 32ebc689",
+  "killed_by": "tests/features_actuation.py",
+  "old": "    warm = room is not None and planned is not None and float(room) >= float(planned)",
+  "reason": "Pinned by R11-MUTPIN-pump-arbiter: CMP_BOUND (`warm = room is not None and planned is not None and float(room) > float(planned)`) fails tests/features_actuation.py's check \"a room exactly at the plan's temperature keeps the DHW-only lease past it; one 0.1 K below is handed Heating + DHW\" (mutant_run.py --spec: KILLED at the head, SURVIVED at the merge base, NULL survived both)."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.4b08504e.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.4b08504e.json
new file mode 100644
index 0000000000..72aabcc9da
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.4b08504e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease CMP_BOUND 4b08504e",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if outdoor is None or float(outdoor) >= COLD_RAIL_C + outdoor_k:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`if outdoor is None or float(outdoor) > COLD_RAIL_C + outdoor_k:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.950f8fdf.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.950f8fdf.json
deleted file mode 100644
index 828bb0ce6a..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.950f8fdf.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease CMP_BOUND 950f8fdf",
-  "killed_by": "tests/block_duty.py",
-  "old": "    return float(room) < float(planned)",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: CMP_BOUND (`return float(room) <= float(planned)`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.d35fae2d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.d35fae2d.json
deleted file mode 100644
index aa27dd5b32..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.d35fae2d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease CMP_BOUND d35fae2d",
-  "killed_by": "tests/block_duty.py",
-  "old": "    if outdoor is None or float(outdoor) >= COLD_RAIL_C:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: CMP_BOUND (`if outdoor is None or float(outdoor) > COLD_RAIL_C:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.fadaa6f5.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.fadaa6f5.json
new file mode 100644
index 0000000000..b15bbb3d26
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.CMP_BOUND.fadaa6f5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease CMP_BOUND fadaa6f5",
+  "killed_by": "tests/block_duty.py",
+  "old": "    return float(room) < float(planned) + room_k",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return float(room) <= float(planned) + room_k`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.GUARD_OFF.4b08504e.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.GUARD_OFF.4b08504e.json
new file mode 100644
index 0000000000..5600b52418
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.GUARD_OFF.4b08504e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease GUARD_OFF 4b08504e",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if outdoor is None or float(outdoor) >= COLD_RAIL_C + outdoor_k:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=22."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.GUARD_OFF.d35fae2d.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.GUARD_OFF.d35fae2d.json
deleted file mode 100644
index 1b162c230c..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.GUARD_OFF.d35fae2d.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease GUARD_OFF d35fae2d",
-  "killed_by": "tests/block_duty.py",
-  "old": "    if outdoor is None or float(outdoor) >= COLD_RAIL_C:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=6."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.950f8fdf.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.950f8fdf.json
deleted file mode 100644
index 9dcebb83aa..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.950f8fdf.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease RETURN_DEL 950f8fdf",
-  "killed_by": "tests/block_duty.py",
-  "old": "    return float(room) < float(planned)",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.fadaa6f5.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.fadaa6f5.json
new file mode 100644
index 0000000000..c079a7d993
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/block_cold_lease.RETURN_DEL.fadaa6f5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:block_cold_lease RETURN_DEL fadaa6f5",
+  "killed_by": "tests/block_duty.py",
+  "old": "    return float(room) < float(planned) + room_k",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/hold.CMP_BOUND.3e7023db.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/hold.CMP_BOUND.3e7023db.json
new file mode 100644
index 0000000000..96119f650c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/hold.CMP_BOUND.3e7023db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:hold CMP_BOUND 3e7023db",
+  "killed_by": "tests/guard_pins.py",
+  "old": "        if held.misses[slot] > 1:",
+  "reason": "Recorded by `mutation_table.py --drain`: CMP_BOUND (`if held.misses[slot] >= 1:`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/hold.CMP_BOUND.7549b59b.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/hold.CMP_BOUND.7549b59b.json
new file mode 100644
index 0000000000..4286c6e778
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/hold.CMP_BOUND.7549b59b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:hold CMP_BOUND 7549b59b",
+  "killed_by": "tests/features_actuation.py",
+  "old": "        if observed is None or utc_elapsed_seconds(now, at) < ECHO_GRACE_S:",
+  "reason": "Pinned by R11-MUTPIN-pump-arbiter: CMP_BOUND (`if observed is None or utc_elapsed_seconds(now, at) <= ECHO_GRACE_S:`) fails tests/features_actuation.py's check \"a differing reading at exactly the echo window's end is written back; one a second inside it is not\" (mutant_run.py --spec: KILLED at the head, SURVIVED at the merge base, NULL survived both)."
+}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.030cf220.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.030cf220.json
deleted file mode 100644
index 116bf7d0f6..0000000000
--- a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.030cf220.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply GUARD_OFF 030cf220",
-  "killed_by": "tests/features.py",
-  "old": "    if boosts.active(boost.CHANNEL_SPACE, now) or boosts.active(boost.CHANNEL_DHW, now):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
-}
diff --git a/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.9023df1c.json b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.9023df1c.json
new file mode 100644
index 0000000000..f6a1105c95
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/pump_arbiter.py/step_supply.GUARD_OFF.9023df1c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/pump_arbiter.py:step_supply GUARD_OFF 9023df1c",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if boosts.full_block(now) or boosts.active(boost.CHANNEL_SPACE, now) or boosts.active(boost.CHANNEL_DHW, now):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/Approach.entry_kwh.CLAMP_DROP.6c260901.json b/tests/mutation_ledger/killed_by/runs.py/Approach.entry_kwh.CLAMP_DROP.6c260901.json
new file mode 100644
index 0000000000..76a99ff315
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/Approach.entry_kwh.CLAMP_DROP.6c260901.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:Approach.entry_kwh CLAMP_DROP 6c260901",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return float(np.sum(np.clip(self.entry - level, 0.0, max(p_max - level, 0.0)))) * self.bin_h",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return float(np.sum((self.entry - level))) * self.bin_h`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/Approach.entry_kwh.RETURN_DEL.6c260901.json b/tests/mutation_ledger/killed_by/runs.py/Approach.entry_kwh.RETURN_DEL.6c260901.json
new file mode 100644
index 0000000000..410ed87629
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/Approach.entry_kwh.RETURN_DEL.6c260901.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:Approach.entry_kwh RETURN_DEL 6c260901",
+  "killed_by": "tests/features_plan.py",
+  "old": "        return float(np.sum(np.clip(self.entry - level, 0.0, max(p_max - level, 0.0)))) * self.bin_h",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/_entry_action.RETURN_DEL.d5446df3.json b/tests/mutation_ledger/killed_by/runs.py/_entry_action.RETURN_DEL.d5446df3.json
new file mode 100644
index 0000000000..4db84628cb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/_entry_action.RETURN_DEL.d5446df3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_entry_action RETURN_DEL d5446df3",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return lambda bal, ran: (bal + change + (0.0 if ran else entry_kwh), paid + (0.0 if ran else price * entry_kwh))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/_mean_excess.CLAMP_DROP.3ea02c2d.json b/tests/mutation_ledger/killed_by/runs.py/_mean_excess.CLAMP_DROP.3ea02c2d.json
new file mode 100644
index 0000000000..9d02681d2f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/_mean_excess.CLAMP_DROP.3ea02c2d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_mean_excess CLAMP_DROP 3ea02c2d",
+  "killed_by": "tests/features_plan.py",
+  "old": "        overlap = min(age_h + dt, (j + 1) * bin_h) - max(age_h, j * bin_h)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`overlap = (age_h + dt) - max(age_h, j * bin_h)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=5. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/_mean_excess.CLAMP_DROP.b36cdf5c.json b/tests/mutation_ledger/killed_by/runs.py/_mean_excess.CLAMP_DROP.b36cdf5c.json
new file mode 100644
index 0000000000..8490daf42d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/_mean_excess.CLAMP_DROP.b36cdf5c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_mean_excess CLAMP_DROP b36cdf5c",
+  "killed_by": "tests/features_plan.py",
+  "old": "            total += max(float(levels[j]) - shipped, 0.0) * overlap",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`total += (float(levels[j]) - shipped) * overlap`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/_mean_excess.GUARD_OFF.c3a928c9.json b/tests/mutation_ledger/killed_by/runs.py/_mean_excess.GUARD_OFF.c3a928c9.json
new file mode 100644
index 0000000000..c0019c214e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/_mean_excess.GUARD_OFF.c3a928c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_mean_excess GUARD_OFF c3a928c9",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if overlap > 0.0:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=10."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/_mean_excess.RETURN_DEL.f9337feb.json b/tests/mutation_ledger/killed_by/runs.py/_mean_excess.RETURN_DEL.f9337feb.json
new file mode 100644
index 0000000000..7b8c5bc226
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/_mean_excess.RETURN_DEL.f9337feb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_mean_excess RETURN_DEL f9337feb",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return total / dt",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/_received_row.CLAMP_DROP.0deae1fc.json b/tests/mutation_ledger/killed_by/runs.py/_received_row.CLAMP_DROP.0deae1fc.json
new file mode 100644
index 0000000000..0a23ea54a5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/_received_row.CLAMP_DROP.0deae1fc.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_received_row CLAMP_DROP 0deae1fc",
+  "killed_by": "tests/features_plan.py",
+  "old": "        out[k] = shipped[k] + min(add, max(float(p_max) - float(hot[k]) - float(shipped[k]), 0.0))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`out[k] = shipped[k] + (add)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=2. Each of the 2 sites under this anchor was killed."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/_received_row.CMP_BOUND.1e82863e.json b/tests/mutation_ledger/killed_by/runs.py/_received_row.CMP_BOUND.1e82863e.json
new file mode 100644
index 0000000000..ddee6e7918
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/_received_row.CMP_BOUND.1e82863e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_received_row CMP_BOUND 1e82863e",
+  "killed_by": "tests/features_plan.py",
+  "old": "    age: float | None = None if age_h is None or age_h <= 0.0 else float(age_h)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`age: float | None = None if age_h is None or age_h < 0.0 else float(age_h)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/_received_row.CMP_BOUND.bef9733d.json b/tests/mutation_ledger/killed_by/runs.py/_received_row.CMP_BOUND.bef9733d.json
new file mode 100644
index 0000000000..412b64263c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/_received_row.CMP_BOUND.bef9733d.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_received_row CMP_BOUND bef9733d",
+  "killed_by": "tests/features_plan.py",
+  "old": "    live = age_h is None or age_h > 0.0",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`live = age_h is None or age_h >= 0.0`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/_received_row.CMP_BOUND.ea1d5c67.json b/tests/mutation_ledger/killed_by/runs.py/_received_row.CMP_BOUND.ea1d5c67.json
new file mode 100644
index 0000000000..9365d51893
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/_received_row.CMP_BOUND.ea1d5c67.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_received_row CMP_BOUND ea1d5c67",
+  "killed_by": "tests/features_plan.py",
+  "old": "        on = bool(shipped[k] > MIN_RUNNING_DRAW_KW)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`on = bool(shipped[k] >= MIN_RUNNING_DRAW_KW)`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/_received_row.GUARD_OFF.70a0f886.json b/tests/mutation_ledger/killed_by/runs.py/_received_row.GUARD_OFF.70a0f886.json
new file mode 100644
index 0000000000..98cc371e30
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/_received_row.GUARD_OFF.70a0f886.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_received_row GUARD_OFF 70a0f886",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if on != live:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=9."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/_received_row.GUARD_OFF.cd40a885.json b/tests/mutation_ledger/killed_by/runs.py/_received_row.GUARD_OFF.cd40a885.json
new file mode 100644
index 0000000000..1a42a49603
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/_received_row.GUARD_OFF.cd40a885.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_received_row GUARD_OFF cd40a885",
+  "killed_by": "tests/features_plan.py",
+  "old": "        if age is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/_received_row.RETURN_DEL.a8227ccf.json b/tests/mutation_ledger/killed_by/runs.py/_received_row.RETURN_DEL.a8227ccf.json
new file mode 100644
index 0000000000..efd6738b40
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/_received_row.RETURN_DEL.a8227ccf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_received_row RETURN_DEL a8227ccf",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/_shift.RETURN_DEL.f8e0538e.json b/tests/mutation_ledger/killed_by/runs.py/_shift.RETURN_DEL.f8e0538e.json
index d7f5bf2912..36000c0167 100644
--- a/tests/mutation_ledger/killed_by/runs.py/_shift.RETURN_DEL.f8e0538e.json
+++ b/tests/mutation_ledger/killed_by/runs.py/_shift.RETURN_DEL.f8e0538e.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:_shift RETURN_DEL f8e0538e",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "    return lambda bal, _ran: (bal + change, paid)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/advance.CMP_BOUND.25623db3.json b/tests/mutation_ledger/killed_by/runs.py/advance.CMP_BOUND.25623db3.json
index 5075a44941..db1700589a 100644
--- a/tests/mutation_ledger/killed_by/runs.py/advance.CMP_BOUND.25623db3.json
+++ b/tests/mutation_ledger/killed_by/runs.py/advance.CMP_BOUND.25623db3.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:advance CMP_BOUND 25623db3",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "            for a, act in enumerate(actions[0] if dest < min_on else actions[1])",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`for a, act in enumerate(actions[0] if dest <= min_on else actions[1])`) took tests/features.py from rc=0 failed=0 to rc=1 failed=29."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`for a, act in enumerate(actions[0] if dest <= min_on else actions[1])`) took tests/features.py from rc=0 failed=0 to rc=1 failed=29. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/advance.CMP_BOUND.3909ec94.json b/tests/mutation_ledger/killed_by/runs.py/advance.CMP_BOUND.3909ec94.json
index 597b9dd615..350dc3a4f2 100644
--- a/tests/mutation_ledger/killed_by/runs.py/advance.CMP_BOUND.3909ec94.json
+++ b/tests/mutation_ledger/killed_by/runs.py/advance.CMP_BOUND.3909ec94.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:advance CMP_BOUND 3909ec94",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        j, extra = place(b, dest < min_on)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`j, extra = place(b, dest <= min_on)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`j, extra = place(b, dest <= min_on)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/advance.CMP_BOUND.f2948235.json b/tests/mutation_ledger/killed_by/runs.py/advance.CMP_BOUND.f2948235.json
index 3181b63d30..091a192c1e 100644
--- a/tests/mutation_ledger/killed_by/runs.py/advance.CMP_BOUND.f2948235.json
+++ b/tests/mutation_ledger/killed_by/runs.py/advance.CMP_BOUND.f2948235.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:advance CMP_BOUND f2948235",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "            (s, starts, a, *act(val[s], s < min_on))",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`(s, starts, a, *act(val[s], s <= min_on))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`(s, starts, a, *act(val[s], s <= min_on))`) took tests/features.py from rc=0 failed=0 to rc=1 failed=7. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/advance.GUARD_OFF.329931dd.json b/tests/mutation_ledger/killed_by/runs.py/advance.GUARD_OFF.329931dd.json
index 22d6e7bca2..f251bd1902 100644
--- a/tests/mutation_ledger/killed_by/runs.py/advance.GUARD_OFF.329931dd.json
+++ b/tests/mutation_ledger/killed_by/runs.py/advance.GUARD_OFF.329931dd.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:advance GUARD_OFF 329931dd",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        if not ok.any():",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=1. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/advance.RETURN_DEL.a247a21c.json b/tests/mutation_ledger/killed_by/runs.py/advance.RETURN_DEL.a247a21c.json
index 7bff27325f..ff5925646f 100644
--- a/tests/mutation_ledger/killed_by/runs.py/advance.RETURN_DEL.a247a21c.json
+++ b/tests/mutation_ledger/killed_by/runs.py/advance.RETURN_DEL.a247a21c.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:advance RETURN_DEL a247a21c",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "    return new_cost, new_val, back",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/commit.cells.CLAMP_DROP.3103be9a.json b/tests/mutation_ledger/killed_by/runs.py/commit.cells.CLAMP_DROP.3103be9a.json
index e672ff4105..db1b0519f3 100644
--- a/tests/mutation_ledger/killed_by/runs.py/commit.cells.CLAMP_DROP.3103be9a.json
+++ b/tests/mutation_ledger/killed_by/runs.py/commit.cells.CLAMP_DROP.3103be9a.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:commit.cells CLAMP_DROP 3103be9a",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        outside = np.maximum(np.abs(b) - half * quantum, 0.0)",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`outside = (np.abs(b) - half * quantum)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=16."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`outside = (np.abs(b) - half * quantum)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=16. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/commit.cells.CLAMP_DROP.c77a9bdd.json b/tests/mutation_ledger/killed_by/runs.py/commit.cells.CLAMP_DROP.c77a9bdd.json
index c3ee0b1fd7..aa50e0e245 100644
--- a/tests/mutation_ledger/killed_by/runs.py/commit.cells.CLAMP_DROP.c77a9bdd.json
+++ b/tests/mutation_ledger/killed_by/runs.py/commit.cells.CLAMP_DROP.c77a9bdd.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:commit.cells CLAMP_DROP c77a9bdd",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        return np.clip(np.rint(b / quantum).astype(np.int64) + half, 0, 2 * half), fine * outside",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (np.rint(b / quantum).astype(np.int64) + half), fine * outside`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`return (np.rint(b / quantum).astype(np.int64) + half), fine * outside`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/commit.cells.RETURN_DEL.c77a9bdd.json b/tests/mutation_ledger/killed_by/runs.py/commit.cells.RETURN_DEL.c77a9bdd.json
index f2395cde90..da8e7a44dc 100644
--- a/tests/mutation_ledger/killed_by/runs.py/commit.cells.RETURN_DEL.c77a9bdd.json
+++ b/tests/mutation_ledger/killed_by/runs.py/commit.cells.RETURN_DEL.c77a9bdd.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:commit.cells RETURN_DEL c77a9bdd",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        return np.clip(np.rint(b / quantum).astype(np.int64) + half, 0, 2 * half), fine * outside",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=11. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/read_back.CMP_BOUND.50ea6816.json b/tests/mutation_ledger/killed_by/runs.py/read_back.CMP_BOUND.50ea6816.json
index 40ad80db11..1fc9a94f5b 100644
--- a/tests/mutation_ledger/killed_by/runs.py/read_back.CMP_BOUND.50ea6816.json
+++ b/tests/mutation_ledger/killed_by/runs.py/read_back.CMP_BOUND.50ea6816.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:read_back CMP_BOUND 50ea6816",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        mask[k], action[k] = u < min_on, trail[k][2, u, j]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`mask[k], action[k] = u <= min_on, trail[k][2, u, j]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=30."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`mask[k], action[k] = u <= min_on, trail[k][2, u, j]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=30. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/read_back.RETURN_DEL.3f4a837c.json b/tests/mutation_ledger/killed_by/runs.py/read_back.RETURN_DEL.3f4a837c.json
index d686774334..5b39141880 100644
--- a/tests/mutation_ledger/killed_by/runs.py/read_back.RETURN_DEL.3f4a837c.json
+++ b/tests/mutation_ledger/killed_by/runs.py/read_back.RETURN_DEL.3f4a837c.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:read_back RETURN_DEL 3f4a837c",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "    return mask, action",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/received.BOOLOP.a8c9943a.json b/tests/mutation_ledger/killed_by/runs.py/received.BOOLOP.a8c9943a.json
new file mode 100644
index 0000000000..02a0ecd3c4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/received.BOOLOP.a8c9943a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:received BOOLOP a8c9943a",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if approach is None or (approach.entry.size == 0 and approach.ramp.size == 0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if approach is None or (approach.entry.size == 0 or approach.ramp.size == 0):`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/received.GUARD_OFF.a8c9943a.json b/tests/mutation_ledger/killed_by/runs.py/received.GUARD_OFF.a8c9943a.json
new file mode 100644
index 0000000000..687961857b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/received.GUARD_OFF.a8c9943a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:received GUARD_OFF a8c9943a",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if approach is None or (approach.entry.size == 0 and approach.ramp.size == 0):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/received.GUARD_OFF.f04f7994.json b/tests/mutation_ledger/killed_by/runs.py/received.GUARD_OFF.f04f7994.json
new file mode 100644
index 0000000000..a5614b48d4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/received.GUARD_OFF.f04f7994.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:received GUARD_OFF f04f7994",
+  "killed_by": "tests/features_plan.py",
+  "old": "    if shipped.ndim == 2:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/received.RETURN_DEL.0592e3e4.json b/tests/mutation_ledger/killed_by/runs.py/received.RETURN_DEL.0592e3e4.json
new file mode 100644
index 0000000000..2c9887cb6f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/runs.py/received.RETURN_DEL.0592e3e4.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:received RETURN_DEL 0592e3e4",
+  "killed_by": "tests/features_plan.py",
+  "old": "    return _received_row(shipped, hot, approach, dt, p_max)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_plan.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/runs.py/state_moves.CLAMP_DROP.89e6a09b.json b/tests/mutation_ledger/killed_by/runs.py/state_moves.CLAMP_DROP.89e6a09b.json
index 8a1ace9abd..d31a7d4c73 100644
--- a/tests/mutation_ledger/killed_by/runs.py/state_moves.CLAMP_DROP.89e6a09b.json
+++ b/tests/mutation_ledger/killed_by/runs.py/state_moves.CLAMP_DROP.89e6a09b.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:state_moves CLAMP_DROP 89e6a09b",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        out += [(i, min(i + 1, states - 1), False) for i in range(min_on, states)]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`out += [(i, (i + 1), False) for i in range(min_on, states)]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`out += [(i, (i + 1), False) for i in range(min_on, states)]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/state_moves.CLAMP_DROP.b33258f0.json b/tests/mutation_ledger/killed_by/runs.py/state_moves.CLAMP_DROP.b33258f0.json
index 056c5dabf1..86080f6eab 100644
--- a/tests/mutation_ledger/killed_by/runs.py/state_moves.CLAMP_DROP.b33258f0.json
+++ b/tests/mutation_ledger/killed_by/runs.py/state_moves.CLAMP_DROP.b33258f0.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:state_moves CLAMP_DROP b33258f0",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        out += [(i, min(i + 1, last_on), False) for i in range(min_on)]",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`out += [(i, (i + 1), False) for i in range(min_on)]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=22."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CLAMP_DROP (`out += [(i, (i + 1), False) for i in range(min_on)]`) took tests/features.py from rc=0 failed=0 to rc=1 failed=22. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/state_moves.GUARD_OFF.853776b6.json b/tests/mutation_ledger/killed_by/runs.py/state_moves.GUARD_OFF.853776b6.json
index 68f8418bc0..80076091db 100644
--- a/tests/mutation_ledger/killed_by/runs.py/state_moves.GUARD_OFF.853776b6.json
+++ b/tests/mutation_ledger/killed_by/runs.py/state_moves.GUARD_OFF.853776b6.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:state_moves GUARD_OFF 853776b6",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "    if not want == 0.0:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=39."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=39. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/state_moves.GUARD_OFF.8742274c.json b/tests/mutation_ledger/killed_by/runs.py/state_moves.GUARD_OFF.8742274c.json
index c5ecc37c61..8aeb00d8e3 100644
--- a/tests/mutation_ledger/killed_by/runs.py/state_moves.GUARD_OFF.8742274c.json
+++ b/tests/mutation_ledger/killed_by/runs.py/state_moves.GUARD_OFF.8742274c.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:state_moves GUARD_OFF 8742274c",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "        if may_start or not free:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=37."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=37. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/state_moves.GUARD_OFF.edbdf8a8.json b/tests/mutation_ledger/killed_by/runs.py/state_moves.GUARD_OFF.edbdf8a8.json
index 0a02059388..8fc29c2ef4 100644
--- a/tests/mutation_ledger/killed_by/runs.py/state_moves.GUARD_OFF.edbdf8a8.json
+++ b/tests/mutation_ledger/killed_by/runs.py/state_moves.GUARD_OFF.edbdf8a8.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:state_moves GUARD_OFF edbdf8a8",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "    if not want == 1.0:",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=32."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=32. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/state_moves.RETURN_DEL.a8227ccf.json b/tests/mutation_ledger/killed_by/runs.py/state_moves.RETURN_DEL.a8227ccf.json
index 46c67baa2a..416f10213c 100644
--- a/tests/mutation_ledger/killed_by/runs.py/state_moves.RETURN_DEL.a8227ccf.json
+++ b/tests/mutation_ledger/killed_by/runs.py/state_moves.RETURN_DEL.a8227ccf.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:state_moves RETURN_DEL a8227ccf",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "    return out",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/runs.py/tie_break.RETURN_DEL.1cc6ddc1.json b/tests/mutation_ledger/killed_by/runs.py/tie_break.RETURN_DEL.1cc6ddc1.json
index d2cd574c1c..960b71de70 100644
--- a/tests/mutation_ledger/killed_by/runs.py/tie_break.RETURN_DEL.1cc6ddc1.json
+++ b/tests/mutation_ledger/killed_by/runs.py/tie_break.RETURN_DEL.1cc6ddc1.json
@@ -1,6 +1,6 @@
 {
   "anchor": "custom_components/heatpump_optimizer/runs.py:tie_break RETURN_DEL 1cc6ddc1",
-  "killed_by": "tests/features.py",
+  "killed_by": "tests/features_plan.py",
   "old": "    return _TIE_BREAK * (not asked), _TIE_BREAK * asked",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3. Re-pointed to tests/features_plan.py when the checks that kill it moved there (tests/features.py is frozen, R11-OWNER-FEATURES-SPLIT): `mutant_run.py --spec` drove it against that script's span and printed KILLED."
 }
diff --git a/tests/mutation_ledger/killed_by/services.py/_refuse_block_shape.GUARD_OFF.b477383e.json b/tests/mutation_ledger/killed_by/services.py/_refuse_block_shape.GUARD_OFF.b477383e.json
new file mode 100644
index 0000000000..69d4859092
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/_refuse_block_shape.GUARD_OFF.b477383e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:_refuse_block_shape GUARD_OFF b477383e",
+  "killed_by": "tests/boost_duration.py",
+  "old": "    if channel == boost.CHANNEL_ALL:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/_refuse_block_shape.GUARD_OFF.e83c915e.json b/tests/mutation_ledger/killed_by/services.py/_refuse_block_shape.GUARD_OFF.e83c915e.json
new file mode 100644
index 0000000000..77fbf04be0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/_refuse_block_shape.GUARD_OFF.e83c915e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:_refuse_block_shape GUARD_OFF e83c915e",
+  "killed_by": "tests/boost_duration.py",
+  "old": "    if block and channel != boost.CHANNEL_ALL and not any(call.data.get(k) is not None for k in (\"duration\", \"extend\")):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/_set_away_requires_a_field.GUARD_OFF.3a4204ff.json b/tests/mutation_ledger/killed_by/services.py/_set_away_requires_a_field.GUARD_OFF.3a4204ff.json
new file mode 100644
index 0000000000..646b4d2325
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/_set_away_requires_a_field.GUARD_OFF.3a4204ff.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:_set_away_requires_a_field GUARD_OFF 3a4204ff",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if \"active\" not in data and \"return_time\" not in data:",
+  "reason": "Recorded by hand for R11-MUTPIN-services, 2026-12-05: GUARD_OFF (`if False:`) fails tests/features_surface.py's check \"set_away's schema refuses a call carrying neither active nor return_time\" (KILLED), measured by tools/audit/seat/mutant_run.py --spec against 3f27f27d60 plus this group's checks; the unedited tree passes it (NULL SURVIVED), and at 3f27f27d60 without the checks the same mutant SURVIVED."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/_set_away_requires_a_field.RETURN_DEL.0890ced7.json b/tests/mutation_ledger/killed_by/services.py/_set_away_requires_a_field.RETURN_DEL.0890ced7.json
new file mode 100644
index 0000000000..931bf1ef4e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/_set_away_requires_a_field.RETURN_DEL.0890ced7.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:_set_away_requires_a_field RETURN_DEL 0890ced7",
+  "killed_by": "tests/features.py",
+  "old": "    return data",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_apply_manual_plan.RETURN_DEL.4347f217.json b/tests/mutation_ledger/killed_by/services.py/handle_apply_manual_plan.RETURN_DEL.4347f217.json
new file mode 100644
index 0000000000..3bc815c4b0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_apply_manual_plan.RETURN_DEL.4347f217.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_apply_manual_plan RETURN_DEL 4347f217",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return {\"applied\": applied}",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_apply_schedule.GUARD_OFF.cd942128.json b/tests/mutation_ledger/killed_by/services.py/handle_apply_schedule.GUARD_OFF.cd942128.json
new file mode 100644
index 0000000000..2aa3a4a7a5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_apply_schedule.GUARD_OFF.cd942128.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_apply_schedule GUARD_OFF cd942128",
+  "killed_by": "tests/features.py",
+  "old": "    if not updates:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.BOOLOP.3af62947.json b/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.BOOLOP.3af62947.json
new file mode 100644
index 0000000000..92f0735f9b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.BOOLOP.3af62947.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_apply_topology BOOLOP 3af62947",
+  "killed_by": "tests/features_surface.py",
+  "old": "            if call.data[\"dhw\"] and options.get(CONF_DHW_TANK_VOLUME) is None:",
+  "reason": "Recorded by hand for R11-MUTPIN-services, 2026-12-05: BOOLOP (` and ` to ` or `) fails tests/features_surface.py's check \"apply_topology writes the default tank volume only when the call enables hot water\" (KILLED), measured by tools/audit/seat/mutant_run.py --spec against 3f27f27d60 plus this group's checks; the unedited tree passes it (NULL SURVIVED), and at 3f27f27d60 without the checks the same mutant SURVIVED."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.RETURN_DEL.99be427f.json b/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.RETURN_DEL.99be427f.json
new file mode 100644
index 0000000000..4459664b48
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_apply_topology.RETURN_DEL.99be427f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_apply_topology RETURN_DEL 99be427f",
+  "killed_by": "tests/typing_ruler.py",
+  "old": "    return {\"layout\": key}",
+  "reason": "Recorded by `mutation_table.py --drain`: RETURN_DEL (`pass`) took tests/typing_ruler.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_run_optimization.GUARD_OFF.623ae357.json b/tests/mutation_ledger/killed_by/services.py/handle_run_optimization.GUARD_OFF.623ae357.json
new file mode 100644
index 0000000000..bfa31a1afd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_run_optimization.GUARD_OFF.623ae357.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_run_optimization GUARD_OFF 623ae357",
+  "killed_by": "tests/features.py",
+  "old": "        if reason is not None:",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=4."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_run_optimization.GUARD_OFF.ec011b79.json b/tests/mutation_ledger/killed_by/services.py/handle_run_optimization.GUARD_OFF.ec011b79.json
new file mode 100644
index 0000000000..681ffd5109
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_run_optimization.GUARD_OFF.ec011b79.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_run_optimization GUARD_OFF ec011b79",
+  "killed_by": "tests/features.py",
+  "old": "        if \"no_prices\" in not_run.values():",
+  "reason": "Recorded by `mutation_table.py --drain`: GUARD_OFF (`if False:`) took tests/features.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_set_away.GUARD_OFF.f0fb50cb.json b/tests/mutation_ledger/killed_by/services.py/handle_set_away.GUARD_OFF.f0fb50cb.json
new file mode 100644
index 0000000000..4b640d20b4
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_set_away.GUARD_OFF.f0fb50cb.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_set_away GUARD_OFF f0fb50cb",
+  "killed_by": "tests/features_surface.py",
+  "old": "    if \"active\" in call.data:",
+  "reason": "Recorded by hand for R11-MUTPIN-services, 2026-12-05: GUARD_OFF (`if False:`) fails tests/features_surface.py's check \"set_away hands the coordinator exactly the fields the call carried\" (KILLED), measured by tools/audit/seat/mutant_run.py --spec against 3f27f27d60 plus this group's checks; the unedited tree passes it (NULL SURVIVED), and at 3f27f27d60 without the checks the same mutant SURVIVED."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_set_boost.GUARD_OFF.3bc1893b.json b/tests/mutation_ledger/killed_by/services.py/handle_set_boost.GUARD_OFF.3bc1893b.json
new file mode 100644
index 0000000000..86d604f813
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_set_boost.GUARD_OFF.3bc1893b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_set_boost GUARD_OFF 3bc1893b",
+  "killed_by": "tests/boost_duration.py",
+  "old": "    if (channel == boost.CHANNEL_ALL) != block:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/boost_duration.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/supply_hold.py/block_link.GUARD_OFF.6b290e74.json b/tests/mutation_ledger/killed_by/supply_hold.py/block_link.GUARD_OFF.6b290e74.json
new file mode 100644
index 0000000000..0736f76b72
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/supply_hold.py/block_link.GUARD_OFF.6b290e74.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/supply_hold.py:block_link GUARD_OFF 6b290e74",
+  "killed_by": "tests/block_duty.py",
+  "old": "    if held.cool_off != marked:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/supply_hold.py/block_link.RETURN_DEL.a8227ccf.json b/tests/mutation_ledger/killed_by/supply_hold.py/block_link.RETURN_DEL.a8227ccf.json
new file mode 100644
index 0000000000..646f6cd9ca
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/supply_hold.py/block_link.RETURN_DEL.a8227ccf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/supply_hold.py:block_link RETURN_DEL a8227ccf",
+  "killed_by": "tests/features_surface.py",
+  "old": "    return out",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_surface.py from rc=0 failed=0 to rc=1 failed=13."
+}
diff --git a/tests/mutation_ledger/killed_by/supply_hold.py/switch_reads_on.RETURN_DEL.ea703c3a.json b/tests/mutation_ledger/killed_by/supply_hold.py/switch_reads_on.RETURN_DEL.ea703c3a.json
new file mode 100644
index 0000000000..5d44cdd05f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/supply_hold.py/switch_reads_on.RETURN_DEL.ea703c3a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/supply_hold.py:switch_reads_on RETURN_DEL ea703c3a",
+  "killed_by": "tests/block_duty.py",
+  "old": "    return None if state is None or state in _UNREADABLE else state == \"on\"",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.BOOLOP.2d729330.json b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.BOOLOP.2d729330.json
new file mode 100644
index 0000000000..ea6bf85d7e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.BOOLOP.2d729330.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/switch.py:TimedDutySwitch.extra_state_attributes BOOLOP 2d729330",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if self._channel == boost.CHANNEL_SPACE and _cooling_unswitched(self.coordinator.arbiter_inputs()):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if self._channel == boost.CHANNEL_SPACE or _cooling_unswitched(self.coordinator.arbiter_inputs()):`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.GUARD_OFF.2d729330.json b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.GUARD_OFF.2d729330.json
new file mode 100644
index 0000000000..3fa119cab5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.GUARD_OFF.2d729330.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/switch.py:TimedDutySwitch.extra_state_attributes GUARD_OFF 2d729330",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if self._channel == boost.CHANNEL_SPACE and _cooling_unswitched(self.coordinator.arbiter_inputs()):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.GUARD_OFF.5fd390f8.json b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.GUARD_OFF.5fd390f8.json
deleted file mode 100644
index d54046f595..0000000000
--- a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.GUARD_OFF.5fd390f8.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/switch.py:TimedDutySwitch.extra_state_attributes GUARD_OFF 5fd390f8",
-  "killed_by": "tests/block_duty.py",
-  "old": "        if why is None:",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.GUARD_OFF.bb2f6465.json b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.GUARD_OFF.bb2f6465.json
new file mode 100644
index 0000000000..12fd002bd9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.GUARD_OFF.bb2f6465.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/switch.py:TimedDutySwitch.extra_state_attributes GUARD_OFF bb2f6465",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if held_off is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.GUARD_OFF.e194416a.json b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.GUARD_OFF.e194416a.json
new file mode 100644
index 0000000000..c0b7442094
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.GUARD_OFF.e194416a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/switch.py:TimedDutySwitch.extra_state_attributes GUARD_OFF e194416a",
+  "killed_by": "tests/block_duty.py",
+  "old": "        if window is None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.RETURN_DEL.29f5a396.json b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.RETURN_DEL.29f5a396.json
new file mode 100644
index 0000000000..34a064b096
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.RETURN_DEL.29f5a396.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/switch.py:TimedDutySwitch.extra_state_attributes RETURN_DEL 29f5a396",
+  "killed_by": "tests/block_duty.py",
+  "old": "        return window",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.RETURN_DEL.9ca7c91b.json b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.RETURN_DEL.9ca7c91b.json
deleted file mode 100644
index 75ee237afb..0000000000
--- a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.RETURN_DEL.9ca7c91b.json
+++ /dev/null
@@ -1,6 +0,0 @@
-{
-  "anchor": "custom_components/heatpump_optimizer/switch.py:TimedDutySwitch.extra_state_attributes RETURN_DEL 9ca7c91b",
-  "killed_by": "tests/block_duty.py",
-  "old": "        return {\"block_release\": why}",
-  "reason": "Recorded by `mutation_table.py --pin-killed` against 62f604eb062bf88d3dc4b0f4ec85ca17359af229: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
-}
diff --git a/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.RETURN_DEL.efafb97c.json b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.RETURN_DEL.efafb97c.json
new file mode 100644
index 0000000000..90f460c556
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/switch.py/TimedDutySwitch.extra_state_attributes.RETURN_DEL.efafb97c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/switch.py:TimedDutySwitch.extra_state_attributes RETURN_DEL efafb97c",
+  "killed_by": "tests/block_duty.py",
+  "old": "            return None if why is None else {\"block_release\": why}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/switch.py/_boost_window.GUARD_OFF.0bd823a3.json b/tests/mutation_ledger/killed_by/switch.py/_boost_window.GUARD_OFF.c92aca37.json
similarity index 58%
rename from tests/mutation_ledger/killed_by/switch.py/_boost_window.GUARD_OFF.0bd823a3.json
rename to tests/mutation_ledger/killed_by/switch.py/_boost_window.GUARD_OFF.c92aca37.json
index eeb23a6a96..8b0d316ba6 100644
--- a/tests/mutation_ledger/killed_by/switch.py/_boost_window.GUARD_OFF.0bd823a3.json
+++ b/tests/mutation_ledger/killed_by/switch.py/_boost_window.GUARD_OFF.c92aca37.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/switch.py:_boost_window GUARD_OFF 0bd823a3",
+  "anchor": "custom_components/heatpump_optimizer/switch.py:_boost_window GUARD_OFF c92aca37",
   "killed_by": "tests/block_duty.py",
-  "old": "    if start is None or not held.active(channel, dt_util.now()):",
-  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+  "old": "    if start is None or not (held.block_active(channel, now) if block else held.active(channel, now)):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=2."
 }
diff --git a/tests/mutation_ledger/killed_by/switch.py/_cooling_unswitched.RETURN_DEL.8256848b.json b/tests/mutation_ledger/killed_by/switch.py/_cooling_unswitched.RETURN_DEL.8256848b.json
new file mode 100644
index 0000000000..404ccf1768
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/switch.py/_cooling_unswitched.RETURN_DEL.8256848b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/switch.py:_cooling_unswitched RETURN_DEL 8256848b",
+  "killed_by": "tests/block_duty.py",
+  "old": "    return inp is not None and pump_arbiter.cooling_mode(inp) is not None and pump_arbiter.supply_switch(inp) is None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/block_duty.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.can_duty_cycle.CMP_BOUND.4834b6ce.json b/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.can_duty_cycle.CMP_BOUND.4834b6ce.json
new file mode 100644
index 0000000000..01042b5665
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.can_duty_cycle.CMP_BOUND.4834b6ce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:InstallCapability.can_duty_cycle CMP_BOUND 4834b6ce",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return self.frequency or \"frequency\" in self.writes or not {\"switch\", \"setpoint\"} <= self.writes",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: CMP_BOUND (`return self.frequency or \"frequency\" in self.writes or not {\"switch\", \"setpoint\"} < self.writes`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.can_duty_cycle.RETURN_DEL.4834b6ce.json b/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.can_duty_cycle.RETURN_DEL.4834b6ce.json
new file mode 100644
index 0000000000..cd91dbc90b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/InstallCapability.can_duty_cycle.RETURN_DEL.4834b6ce.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:InstallCapability.can_duty_cycle RETURN_DEL 4834b6ce",
+  "killed_by": "tests/features_inputs.py",
+  "old": "        return self.frequency or \"frequency\" in self.writes or not {\"switch\", \"setpoint\"} <= self.writes",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_inputs.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/thermal_model.py/probe_install.BOOLOP.5ed7888a.json b/tests/mutation_ledger/killed_by/thermal_model.py/probe_install.BOOLOP.5ed7888a.json
new file mode 100644
index 0000000000..6b28b1e158
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/thermal_model.py/probe_install.BOOLOP.5ed7888a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/thermal_model.py:probe_install BOOLOP 5ed7888a",
+  "killed_by": "tests/features.py",
+  "old": "    flow_heat = not metered and all(cfg.get(key) for key in FLOW_HEAT_KEYS)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`flow_heat = not metered or all(cfg.get(key) for key in FLOW_HEAT_KEYS)`) took tests/features.py from rc=0 failed=0 to rc=1 failed=53."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_zone_emitters.GUARD_OFF.5bc95221.json b/tests/mutation_ledger/killed_by/topology.py/_zone_emitters.GUARD_OFF.5bc95221.json
new file mode 100644
index 0000000000..4a9b70e764
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_zone_emitters.GUARD_OFF.5bc95221.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_zone_emitters GUARD_OFF 5bc95221",
+  "killed_by": "tests/features_model.py",
+  "old": "    if two_zone:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_zone_emitters.RETURN_DEL.86321a5a.json b/tests/mutation_ledger/killed_by/topology.py/_zone_emitters.RETURN_DEL.86321a5a.json
new file mode 100644
index 0000000000..c11761e57e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_zone_emitters.RETURN_DEL.86321a5a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_zone_emitters RETURN_DEL 86321a5a",
+  "killed_by": "tests/env_drift.py",
+  "old": "    return {\"upper_zone\": answer(CONF_LOWER_EMITTER), \"lower_zone\": None}",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/env_drift.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/_zone_emitters.answer.RETURN_DEL.82d2b254.json b/tests/mutation_ledger/killed_by/topology.py/_zone_emitters.answer.RETURN_DEL.82d2b254.json
new file mode 100644
index 0000000000..3c8731a119
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/_zone_emitters.answer.RETURN_DEL.82d2b254.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:_zone_emitters.answer RETURN_DEL 82d2b254",
+  "killed_by": "tests/features_model.py",
+  "old": "        return value if value in EMITTERS else None",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/describe_setup.GUARD_OFF.8405495c.json b/tests/mutation_ledger/killed_by/topology.py/describe_setup.GUARD_OFF.8405495c.json
new file mode 100644
index 0000000000..f81ec086e5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/describe_setup.GUARD_OFF.8405495c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:describe_setup GUARD_OFF 8405495c",
+  "killed_by": "tests/features_model.py",
+  "old": "    if any(zone_emitters.values()):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/features_model.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/topology.py/describe_setup.RETURN_DEL.3ec57b0a.json b/tests/mutation_ledger/killed_by/topology.py/describe_setup.RETURN_DEL.3ec57b0a.json
new file mode 100644
index 0000000000..669ddb6aeb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/topology.py/describe_setup.RETURN_DEL.3ec57b0a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/topology.py:describe_setup RETURN_DEL 3ec57b0a",
+  "killed_by": "tests/guard_pins.py",
+  "old": "    return setup",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/guard_pins.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/survivor_triage/approach.py/ApproachProfile.observe.RETURN_DEL.d7923b87.json b/tests/mutation_ledger/survivor_triage/approach.py/ApproachProfile.observe.RETURN_DEL.d7923b87.json
new file mode 100644
index 0000000000..b59aa9a95f
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/approach.py/ApproachProfile.observe.RETURN_DEL.d7923b87.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:ApproachProfile.observe RETURN_DEL d7923b87",
+  "old": "        return None",
+  "reason": "Survived every check of tests/features_plan.py's approach section (its 15 checks, including the six checks this repair to pull request 3907 added, which kill 25 of the diff's 30 unpinned sites), driven one mutant at a time with a comment-only null control surviving beside it; `return None` is the last statement of ApproachProfile.observe, after an `if` whose arm returns; deleting it lets the method fall off its end and return None, the same value on every input to every reader. Measured at 9983dab637 plus the repair's checks.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/approach.py/_levels.CLAMP_DROP.b9e48136.json b/tests/mutation_ledger/survivor_triage/approach.py/_levels.CLAMP_DROP.b9e48136.json
new file mode 100644
index 0000000000..bbb254d8e7
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/approach.py/_levels.CLAMP_DROP.b9e48136.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/approach.py:_levels CLAMP_DROP b9e48136",
+  "old": "        level = max(float(np.median(list(b))), floor_kw)",
+  "reason": "Survived every check of tests/features_plan.py's approach section (its 15 checks, including the six checks this repair to pull request 3907 added, which kill 25 of the diff's 30 unpinned sites), driven one mutant at a time with a comment-only null control surviving beside it; the clamp `max(median, floor_kw)` is read only by the next line's `level <= (1.0 + tolerance) * floor_kw`, which breaks on every median at or under the floor once tolerance >= 0 and floor_kw >= 0: past that break the level is already above the floor and the clamp is the identity. Every caller passes AGREE_TOLERANCE (0.15) and a floor that is a configured minimum electrical power or the learned floor; entry_levels and ramp_levels refuse a floor at or under 0. The two forms differ only for a negative floor with a negative median under a positive tolerance, which no caller passes: not shown equivalent for that input. Measured at 9983dab637 plus the repair's checks.",
+  "verdict": "gap"
+}
diff --git a/tests/mutation_ledger/survivor_triage/runs.py/_entry_action.CMP_BOUND.f0975153.json b/tests/mutation_ledger/survivor_triage/runs.py/_entry_action.CMP_BOUND.f0975153.json
new file mode 100644
index 0000000000..e8d6cf87a1
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/runs.py/_entry_action.CMP_BOUND.f0975153.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_entry_action CMP_BOUND f0975153",
+  "old": "    if not entry_kwh > 0.0:",
+  "reason": "Survived every check of tests/features_plan.py's approach section (its 15 checks, including the six checks this repair to pull request 3907 added, which kill 25 of the diff's 30 unpinned sites), driven one mutant at a time with a comment-only null control surviving beside it; `not entry_kwh >= 0.0` differs from `not entry_kwh > 0.0` only at entry_kwh == 0.0, where the run action is the lambda instead of _shift: it returns (bal + change + 0.0, paid + 0.0) on both arms of `ran`, equal to _shift's (bal + change, paid) for every balance and payment, so no reader can tell them apart. Measured at 9983dab637 plus the repair's checks.",
+  "verdict": "equivalent"
+}
diff --git a/tests/mutation_ledger/survivor_triage/runs.py/_entry_action.GUARD_OFF.f0975153.json b/tests/mutation_ledger/survivor_triage/runs.py/_entry_action.GUARD_OFF.f0975153.json
new file mode 100644
index 0000000000..602b09842d
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/runs.py/_entry_action.GUARD_OFF.f0975153.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_entry_action GUARD_OFF f0975153",
+  "old": "    if not entry_kwh > 0.0:",
+  "reason": "Survived every check of tests/features_plan.py's approach section (its 15 checks, including the six checks this repair to pull request 3907 added, which kill 25 of the diff's 30 unpinned sites), driven one mutant at a time with a comment-only null control surviving beside it; with the guard off every entry_kwh takes the lambda. At entry_kwh == 0.0 it equals _shift (see the CMP_BOUND row on this line); it differs only for a negative or NaN entry, and commit's one source of a non-default entry_kwh is runs.Approach.entry_kwh, a sum of np.maximum(entry - level, 0.0) over finite levels times a positive bin width, never negative or NaN. Not shown equivalent for a direct call with one. Measured at 9983dab637 plus the repair's checks.",
+  "verdict": "gap"
+}
diff --git a/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CLAMP_DROP.2642504f.json b/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CLAMP_DROP.2642504f.json
new file mode 100644
index 0000000000..a8f34dc1f0
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CLAMP_DROP.2642504f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_mean_excess CLAMP_DROP 2642504f",
+  "old": "    for j in range(max(int(age_h // bin_h), 0), min(levels.size, int(np.ceil((age_h + dt) / bin_h)))):",
+  "reason": "Survived every check of tests/features_plan.py's approach section (its 15 checks, including the six checks this repair to pull request 3907 added, which kill 25 of the diff's 30 unpinned sites), driven one mutant at a time with a comment-only null control surviving beside it; two clamps share this anchor. Dropping `min(levels.size, ceil(...))` to `levels.size` is equivalent on every input: a bin j past ceil((age_h + dt) / bin_h) - 1 starts at or after age_h + dt, so its overlap is <= 0 and the next line's `overlap > 0.0` skips it. Dropping `max(int(age_h // bin_h), 0)` differs only for age_h < 0, which _mean_excess's one caller (_received_row) never passes: its age starts at 0.0 or at a positive approach.age_h and grows by dt. Not shown equivalent for a negative age. Measured at 9983dab637 plus the repair's checks.",
+  "verdict": "gap"
+}
diff --git a/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CMP_BOUND.c3a928c9.json b/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CMP_BOUND.c3a928c9.json
new file mode 100644
index 0000000000..1d34a0eb9f
--- /dev/null
+++ b/tests/mutation_ledger/survivor_triage/runs.py/_mean_excess.CMP_BOUND.c3a928c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/runs.py:_mean_excess CMP_BOUND c3a928c9",
+  "old": "        if overlap > 0.0:",
+  "reason": "Survived every check of tests/features_plan.py's approach section (its 15 checks, including the six checks this repair to pull request 3907 added, which kill 25 of the diff's 30 unpinned sites), driven one mutant at a time with a comment-only null control surviving beside it; `overlap >= 0.0` admits only overlap == 0.0 beyond `> 0.0`, which adds max(level - shipped, 0) * 0.0: 0.0 for every finite level and shipped value. The levels are bin medians of metered draws, stored cells filtered finite (approach._stored_bins); a non-finite live sample would make the product NaN, not shown unreachable. Measured at 9983dab637 plus the repair's checks.",
+  "verdict": "gap"
+}
diff --git a/tests/mutation_survivors.json b/tests/mutation_survivors.json
index 6a6a0a37f7..2c8300f621 100644
--- a/tests/mutation_survivors.json
+++ b/tests/mutation_survivors.json
@@ -44,16 +44,31 @@
     "old": "    return None",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/away.py:resolve RETURN_DEL 874a6461": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "        return state",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/battery.py:VirtualBattery.hours_of_autonomy GUARD_OFF e40d56fc": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if rate <= 1e-6:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/comfort_band.py:_pair_violations CMP_BOUND fff830d9": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "    if pair_day < minimum or pair_day > maximum:",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/comfort_learning.py:<module> CONST 2158f928": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "LEARNING_RATE = 0.06",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/comfort_learning.py:ComfortLearner.record_quiet_period CMP_BOUND ce78ab5f": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "        if comfort_band <= 0 or days <= 0:",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/comfort_learning.py:OverrideEvent.evidence CMP_BOUND 5a8356c3": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if abs(self.delta_c) < MIN_OVERRIDE_DELTA:",
@@ -64,6 +79,11 @@
     "old": "            if entry.entry_id == entry_id:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._building_wood_flag GUARD_OFF 6cb8c31e": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "        if wood_furnace_on(merged):",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/config_flow.py:_same_setting BOOLOP 8bcd0660": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if isinstance(stored, str) and isinstance(posted, (int, float)):",
@@ -74,6 +94,11 @@
     "old": "            return \"cannot_connect\"",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/const.py:buffer_cooling_rate_bounds GUARD_OFF b75bc590": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "    if area <= 0.0 or capacity <= 0.0:",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/const.py:default_buffer_cooling_rate GUARD_OFF b75bc590": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if area <= 0.0 or capacity <= 0.0:",
@@ -119,11 +144,21 @@
     "old": "COMFORT_MARGIN_C = 0.3",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/curve_learning.py:<module> CONST 71200086": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "MAX_DOWN_PER_WEEK = 0.5",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/curve_learning.py:CurveLearner.record_day CMP_BOUND 4946f2fc": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if worst_margin_c <= 0.0:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/defrost.py:<module> CONST 589096c2": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "DEFROST_DUTY_MAX = 0.30",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/defrost.py:_interp_position CMP_BOUND 7b9d8278": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if value <= centers[0]:",
@@ -139,6 +174,11 @@
     "old": "        if not params.dhw_enabled:",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_cooling CMP_BOUND 2f352e84": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "            if observed < self.cooling_rate",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/dhw_learning.py:DhwProfileLearner.async_learn_usage GUARD_OFF be57bd74": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if weekend:",
@@ -169,6 +209,11 @@
     "old": "                need = (need + drawn - gain - rise) / max(decay, 1e-6)",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._dhw_legionella_due CMP_BOUND dfc0f176": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "            and n_steps > 0",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/dhw_planner.py:DhwPlanner._plan_dhw_cheapest_first CMP_BOUND 2befee09": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "                if 0.0 < plan[j] < min_run_power:",
@@ -184,6 +229,11 @@
     "old": "                    if runnable > plan[j] + room_kw + 1e-9:",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/dhw_schedule.py:_normalize CMP_BOUND c73643dc": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "    if len(merged) == 1 and merged[0][0] <= 0.0 and merged[0][1] >= 24.0:",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/dhw_schedule.py:_normalize GUARD_OFF c73643dc": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    if len(merged) == 1 and merged[0][0] <= 0.0 and merged[0][1] >= 24.0:",
@@ -194,6 +244,16 @@
     "old": "            if isinstance(item, (list, tuple)) and len(item) == 2:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/dhw_schedule.py:overlap_fraction GUARD_OFF 2d0b59e7": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "    if not windows:",
+    "run": "47590023953"
+  },
+  "custom_components/heatpump_optimizer/dhw_schedule.py:parse_weekly_windows GUARD_OFF 958f0853": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "    if spec is None:",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/diagnosis.py:diagnose_record GUARD_OFF 6f3e5c55": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if not record:",
@@ -229,11 +289,21 @@
     "old": "            if step_kwh > budget:",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap._evidenced GUARD_OFF b109dcc7": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "            if int(entry[1]) < FREQ_MIN_SAMPLES:",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.from_dict CMP_BOUND 06fe69d6": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            if not np.isfinite(ratio) or not 0 < ratio <= FREQ_MAX_KW_PER_HZ or count < 0:",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe CLAMP_DROP 9ffc3787": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "        if hz < max(1.0, float(hz_min)) or hz > float(hz_max) * 1.05:",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe GUARD_OFF 092728a1": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if span <= 0 or not np.isfinite(hz) or not np.isfinite(kw):",
@@ -244,11 +314,6 @@
     "old": "                if span > 0",
     "run": "47457229117"
   },
-  "custom_components/heatpump_optimizer/frontend.py:_www_dir RETURN_DEL d3737df2": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "    return os.path.join(os.path.dirname(__file__), \"www\")",
-    "run": "47454846151"
-  },
   "custom_components/heatpump_optimizer/inputs.py:InputReader._age_gate CMP_BOUND 52401ac6": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "        if self.enabled and limit is not None and age is not None and age > limit:",
@@ -269,6 +334,11 @@
     "old": "    if price_ratio is not None and price_ratio > 0.9:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/name_match.py:_device_words CLAMP_DROP 4979b537": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "        while keep < min(len(common), len(run)) and common[keep] == run[keep]:",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/name_match.py:score_name GUARD_OFF 9f3c78a6": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    if not wanted or not name:",
@@ -309,6 +379,11 @@
     "old": "        if n == 0 or len(prices) != n:",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._optimize_with_dhw CMP_BOUND ac159d7b": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "                    for idx in np.where(optimal_dhw > 0.1)[0][:48].tolist()",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/optimizer.py:HeatPumpOptimizer._power_to_displace_schedule CMP_BOUND 36d40b7b": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "            out_t = outdoor_temps[i] if i < len(outdoor_temps) else outdoor_temps[-1]",
@@ -389,16 +464,16 @@
     "old": "        updated = updated / np.maximum(updated.mean(axis=1, keepdims=True), 1e-6)",
     "run": "47454846151"
   },
-  "custom_components/heatpump_optimizer/pump_arbiter.py:hold CMP_BOUND 7549b59b": {
-    "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
-    "old": "        if observed is None or utc_elapsed_seconds(now, at) < ECHO_GRACE_S:",
-    "run": "47454846151"
-  },
   "custom_components/heatpump_optimizer/pump_schedule.py:plan_commands_heat CLAMP_DROP 9a1b3407": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    idx = max(0, min(int(step_index), n - 1))",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/pump_signals.py:read_electric_heat GUARD_OFF 7401de12": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "    if started:",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/pv.py:forecast_production_kw CLAMP_DROP a09ef794": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    irradiance = np.clip(np.asarray(irradiance_w_m2, dtype=float), 0.0, None)",
@@ -409,6 +484,11 @@
     "old": "        if entity_id and value is not None:",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/sensor.py:ContractComparisonSensor._waiting_for RETURN_DEL d7923b87": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "        return None",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/sensor.py:CurrentCOPSensor.native_value RETURN_DEL d7923b87": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        return None",
@@ -444,6 +524,11 @@
     "old": "RING_SIZE = 8",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/snapshots.py:SnapshotRing.observe_bias RETURN_DEL 96c9f042": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "        return False",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/sysid.py:SystemIdentification.identify CLAMP_DROP 79ab3a2f": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        x1_spread2 = float(np.var(a[:, 0])) * n_rows / max(n_rows - 1.0, 1.0)",
@@ -464,11 +549,21 @@
     "old": "        if not accepted or float(np.max(np.abs(delta))) < 1e-10:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/sysid.py:_predict_step_excursion CLAMP_DROP f55b7c97": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "    peak = max(abs(after_step - baseline), abs(after_relax - baseline))",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/sysid.py:_slab_refusal CMP_BOUND f262c256": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    if ua <= 1e-6 or room_cap <= 1e-6:",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/tariff.py:_smooth_topk_sum_batch CMP_BOUND ba43bf7e": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "    positive = np.flatnonzero(np.any(values > 0, axis=1))",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/tariff.py:metering_windows GUARD_OFF c58ef9ab": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if per_window <= 1:",
@@ -479,6 +574,11 @@
     "old": "        if solar_radiation <= 0:",
     "run": "47454846151"
   },
+  "custom_components/heatpump_optimizer/thermal_model.py:ThermalModel.simulate_trajectory_batch CLAMP_DROP 90b95b5b": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "                            ) / max(dt, 1e-6)",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/thermal_model.py:ThermalParameters.seasonal_inlet_temp CMP_BOUND 855229b8": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "        if swing <= 0.0:",
@@ -509,6 +609,11 @@
     "old": "        if not entity_id:",
     "run": "47242562693"
   },
+  "custom_components/heatpump_optimizer/wood_fuel.py:_scan_wood_night CMP_BOUND 2e10144a": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "        if (hour >= 18.0 or hour < 6.0) and margin > best_margin:",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/wood_fuel.py:_wood_slots_error GUARD_OFF 27cbab5f": {
     "head": "2747609a02559596d4f494996e26a029c49b7190",
     "old": "    if not isinstance(slots, list):",
@@ -524,6 +629,11 @@
     "old": "    if len(timestamps) >= 2:",
     "run": "47457229117"
   },
+  "custom_components/heatpump_optimizer/wood_fuel.py:night_advice CMP_BOUND a02b3552": {
+    "head": "3f27f27d600a4427b574d282377658979ecb700f",
+    "old": "    if n <= 0:",
+    "run": "47590023953"
+  },
   "custom_components/heatpump_optimizer/wood_fuel.py:night_advice CMP_BOUND e30209ab": {
     "head": "d0f1058f4fecaafce4090025eaaf76dec26daf62",
     "old": "    if tank_soc > 0.8 and expensive_next:",
diff --git a/tests/plants.py b/tests/plants.py
index 7a6bebf2d8..e4cf0d8457 100644
--- a/tests/plants.py
+++ b/tests/plants.py
@@ -363,7 +363,8 @@ def _sh_inputs(minute, *, dhw=False, cold=False, disinfecting=False, state="off"
         action={"heat_pump_on": True}, measured_power_kw=None, disinfecting=disinfecting)
 
 
-_sh_none = SimpleNamespace(active=lambda _c, _n: False)
+# boost.BoostState with nothing pressed: no boost live, no full block.
+_sh_none = SimpleNamespace(active=lambda _c, _n: False, full_block=lambda _n=None: False)
 
 
 # A hot water -> heating mode write while the compressor runs stops it on some
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 27c278827e..05e96f6035 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16972,
+ "class_excess_loc": 16965,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -10,15 +10,15 @@
  "functions_cc_over_15": 25,
  "functions_cc_over_25": 6,
  "import_cycle_modules": 0,
- "in_function_copies": 11,
+ "in_function_copies": 10,
  "max_cc": 44,
- "max_class_loc": 7627,
+ "max_class_loc": 7626,
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21493,
+ "module_excess_loc": 21492,
  "name_kept_members": 38,
- "recorded_at": "3d17024009b483b193bb7418f2eb9c3c14dcc109",
+ "recorded_at": "3f27f27d600a4427b574d282377658979ecb700f",
  "seam_cut_total": 414,
  "unloaded_package_imports": 0
 }
diff --git a/tools/audit/seat/bus.sh b/tools/audit/seat/bus.sh
index a114d582bd..e94783948c 100755
--- a/tools/audit/seat/bus.sh
+++ b/tools/audit/seat/bus.sh
@@ -2628,11 +2628,13 @@ B
   # nothing to land and the dispatch goes on; with the sentinel gone `${raw%x}` cuts it to `R10-LIVE_`,
   # read as `R10-LIVE`, which holds no carry (lroster '[]'), and the dispatch is refused CARRY-MISSING.
   # The premise is read from roster_lib.GROUP_NAME itself, so a widened group-id shape that turns the
-  # sentinel token into a destination fails here, not as an unexplained CARRY-MISSING below.
+  # sentinel token into a destination fails here, not as an unexplained CARRY-MISSING below. The
+  # premise and the fixture read one variable, so neither can be respelled alone.
+  sentinel_tok=R10-LIVE_x
   python3 -I -c 'import re, sys; sys.path.insert(0, sys.argv[1]); import roster_lib as r
-sys.exit(0 if not re.fullmatch(r.GROUP_NAME, "R10-LIVE_x") and re.fullmatch(r.GROUP_NAME, "R10-LIVE") else 1)' "$ROOT/tools/audit/seat"
+sys.exit(0 if not re.fullmatch(r.GROUP_NAME, sys.argv[2]) and re.fullmatch(r.GROUP_NAME, "R10-LIVE") else 1)' "$ROOT/tools/audit/seat" "$sentinel_tok"
   expect "the sentinel fixture's token is no group id under roster_lib.GROUP_NAME, and its cut form is one (CARRY-LANDED-SENTINEL premise)" $?
-  printf '## Forward-carry\n\n- The census misses the store seam. Carry: R10-LIVE_x\n' > "$W/body31"
+  printf '## Forward-carry\n\n- The census misses the store seam. Carry: %s\n' "$sentinel_tok" > "$W/body31"
   lroster '[]'
   out=$(HEADREF=fix/unrelated-x BUS_GH="bash $W/ghstub2" run dispatch 7 "$h1" cmsg_L6 2>&1); rc=$?
   [ $rc = 0 ] && ! outhas -q 'CARRY-MISSING' && outhas -q '^bus-nonce: '
diff --git a/tools/audit/seat/cloud_relay.sh b/tools/audit/seat/cloud_relay.sh
index f85d0799e6..58175794fc 100644
--- a/tools/audit/seat/cloud_relay.sh
+++ b/tools/audit/seat/cloud_relay.sh
@@ -347,6 +347,11 @@ dispose() { # dispose <ref> <sha>: a probe or handoff ref at that sha is handled
   case $1 in refs/heads/probe/?*|refs/heads/handoff/?*|refs/heads/handoff-body/?*|refs/heads/review/?*) ;; *) die "'$1' is not a refs/heads/probe/, handoff/, handoff-body/ or review/ ref"; return;; esac
   printf '%s' "$2" | grep -Eq '^[0-9a-f]{40}$' || { die "sha must be 40 lowercase hex"; return; }
   ledger dispose "$1" "$2" relay-dispose >/dev/null || return $?
+  # A handoff refusal disposed at its tip is recorded by key, so the handoff arm neither reruns nor re-owes it (P750 sweep,
+  # 2026-11-13T12:44Z: disposed body-only refusals came back); only keys refused before the dispose, never a later one.
+  case $1 in refs/heads/handoff/?*)
+    local hf=$state/cloud-handoff-failed
+    { cat "$hf" 2>/dev/null; cut -f1 "$hf.tries" "$hf.conflict" 2>/dev/null; } | awk -v p="${1#refs/heads/handoff/} $2 " 'index($0, p) == 1' | sort -u >> "$hf.disposed";; esac  # mut:disposerecord
   local lv; lv=$(relay_log).level   # owed no longer: off the level now, not at the next pass
   if [ -f "$lv" ]; then awk -v r="$1" -v s="$2" '!($4 == r && $5 == s)' "$lv" > "$lv.$$" && mv -f "$lv.$$" "$lv"; fi
   echo "cloud_relay: disposed $1 $2"
@@ -357,7 +362,7 @@ probe_arm() { # one pass over every probe/* ref: rev-* relays each unseen ref+sh
   led=$state/cloud-relayed; bus=${HPO_BUS_STATE:-$HOME/.zcode/bus}
   # a failed listing leaves the level as it was: unknown is not "nothing owed"
   git ls-remote origin 'refs/heads/probe/*' > "${TMPDIR:-/tmp}/cloud_relay_ls.$$" || { echo "cloud_relay: ls-remote failed; will retry" >&2; rm -f "${TMPDIR:-/tmp}/cloud_relay_ls.$$"; return 0; }
-  mkdir -p "$state"; : > "$state/cloud-level-probe.$$"; : > "$state/cloud-level-refused.$$"; : > "$state/cloud-torelay.$$"; : > "$state/cloud-level-vheld.$$"
+  mkdir -p "$state"; : > "$state/cloud-level-probe.$$"; : > "$state/cloud-level-refused.$$"; : > "$state/cloud-torelay.$$"; : > "$state/cloud-level-vheld.$$"; : > "$state/cloud-level-fixer.$$"
   # The levels are published before the serial relay loop, which is slow (a fetch and a push per ref):
   # written only at its end they were missing for a whole pass (2026-10-22, R10-RELAY-SWEEP carry 2).
   while read -r sha ref; do
@@ -369,13 +374,13 @@ probe_arm() { # one pass over every probe/* ref: rev-* relays each unseen ref+sh
     if [ -f "$led.refused" ] && grep -qxF "$ref $sha" "$led.refused"; then
       # a refusal is owed until disposed; one recorded before reasons were kept stays silent
       why=$(awk -v r="$ref" -v s="$sha" '$1 == r && $2 == s { $1 = $2 = ""; w = substr($0, 3) } END { print w }' "$led.refused-why" 2>/dev/null)
-      [ -z "$why" ] || disposed "$ref" "$sha" || level_line probe-refused "$ref" "$sha" "$why" >> "$state/cloud-level-refused.$$"
+      [ -z "$why" ] || disposed "$ref" "$sha" || { level_line probe-refused "$ref" "$sha" "$why" >> "$state/cloud-level-refused.$$"; stale_fixer "$ref" "$sha" "$why"; }
       continue
     fi
     echo "$sha $ref" >> "$state/cloud-torelay.$$"
   done < "${TMPDIR:-/tmp}/cloud_relay_ls.$$"
-  cp "$state/cloud-level-probe.$$" "$state/cloud-level-probe.$$.k"; cp "$state/cloud-level-refused.$$" "$state/cloud-level-refused.$$.k"
-  level_set probe-ref "$state/cloud-level-probe.$$.k"; level_set probe-refused "$state/cloud-level-refused.$$.k"
+  cp "$state/cloud-level-probe.$$" "$state/cloud-level-probe.$$.k"; cp "$state/cloud-level-refused.$$" "$state/cloud-level-refused.$$.k"; cp "$state/cloud-level-fixer.$$" "$state/cloud-level-fixer.$$.k"
+  level_set probe-ref "$state/cloud-level-probe.$$.k"; level_set probe-refused "$state/cloud-level-refused.$$.k"; level_set fixer-round "$state/cloud-level-fixer.$$.k"
   while read -r sha ref; do
     [ -n "$ref" ] || continue
     case $ref in refs/heads/probe/revt-*)
@@ -402,7 +407,7 @@ probe_arm() { # one pass over every probe/* ref: rev-* relays each unseen ref+sh
   done < "$state/cloud-torelay.$$"
   rm -f "${TMPDIR:-/tmp}/cloud_relay_ls.$$" "$state/cloud-relay-err.$$" "$state/cloud-torelay.$$"
   level_set probe-ref "$state/cloud-level-probe.$$"; level_set probe-refused "$state/cloud-level-refused.$$"
-  level_set handoff-verdict-held "$state/cloud-level-vheld.$$"
+  level_set handoff-verdict-held "$state/cloud-level-vheld.$$"; level_set fixer-round "$state/cloud-level-fixer.$$"
 }
 
 # A verdict returned at the handoff (Carry 0; bus.sh dispatch-handoff). Three outcomes, none a post unless the
@@ -413,8 +418,12 @@ probe_arm() { # one pass over every probe/* ref: rev-* relays each unseen ref+sh
 # it names. STALE: the PR head holds a commit of the branch's own (a conflict resolution, a code edit), so the
 # verdict is not posted, the ref is refused with the reason (owed until disposed), and the PR is re-dispatched at
 # its head by the ordinary `bus.sh dispatch <pr> <head>`. An unreadable PR head or range retries next pass.
+stale_fixer() { # <ref> <sha> <refusal why>: a blocked verdict held stale is the fixer's next round, `fixer-round` on the level
+  case $3 in "stale-verdict blocked "*) ;; *) return 0;; esac  # mut:stalefixer
+  level_line fixer-round "$1" "$2" "blocked ${3#stale-verdict blocked }" >> "${HPO_STATE_DIR:-$HOME/.local/state/hpo}/cloud-level-fixer.$$"
+}
 topic_verdict() { # <sha> <ref> <held-level-file> <refused-level-file>
-  local sha=$1 ref=$2 vheld=$3 vref=$4 k topic n8 rec head nonce pr prhead rc why out
+  local sha=$1 ref=$2 vheld=$3 vref=$4 k topic n8 rec head nonce pr prhead rc why out vk
   local state=${HPO_STATE_DIR:-$HOME/.local/state/hpo} led bus=${HPO_BUS_STATE:-$HOME/.zcode/bus}
   led=$state/cloud-relayed
   k=${ref#refs/heads/probe/revt-}; n8=${k##*-}; topic=${k%-*}
@@ -433,9 +442,13 @@ topic_verdict() { # <sha> <ref> <held-level-file> <refused-level-file>
   out=$(${HPO_RELAY_CARRY:-python3 -I "$HERE/review_carry.py"} "$head" "$prhead" --verdict-only 2>&1); rc=$?
   if [ "$rc" = 2 ]; then echo "cloud_relay: $ref $sha: cannot read $head..$prhead ($(last_line "$out")); retries next pass" >&2; return 0; fi
   if [ "$rc" != 0 ]; then  # mut:topiccarry
-    why="stale-verdict verdict at handoff head ${head:0:12} is stale against #$pr's head ${prhead:0:12} (review_carry: FRESH-REVIEW); re-dispatch: bus.sh dispatch $pr $prhead <reviewer>"  # refused class
+    # The verdict's kind (verdict.md's first line, `Fix review: merge|blocked <head>`) leads the reason, so a blocked one
+    # reaches the fixer queue (stale_fixer) rather than sitting in the refusal unread (P750 sweep, 2026-11-13T10:28Z).
+    git fetch -q origin "$ref" 2>/dev/null || :
+    vk=$(git show "$sha:verdict.md" 2>/dev/null | awk 'NR == 1 { if ($1 == "Fix" && $2 == "review:" && ($3 == "merge" || $3 == "blocked")) print $3; exit }')
+    why="stale-verdict ${vk:-unread} verdict at handoff head ${head:0:12} is stale against #$pr's head ${prhead:0:12} (review_carry: FRESH-REVIEW); re-dispatch: bus.sh dispatch $pr $prhead <reviewer>"  # refused class
     echo "$ref $sha" >> "$led.refused"; echo "$ref $sha $why" >> "$led.refused-why"
-    level_line probe-refused "$ref" "$sha" "$why" >> "$vref"; echo "cloud_relay: HELD-STALE $ref $sha $why"
+    level_line probe-refused "$ref" "$sha" "$why" >> "$vref"; echo "cloud_relay: HELD-STALE $ref $sha $why"; stale_fixer "$ref" "$sha" "$why"
     return 0
   fi
   echo "$(date -u +%FT%TZ) cloud_relay: relaying $ref $sha at #$pr (handoff head carries to ${prhead:0:12})"
@@ -643,7 +656,7 @@ job_live() { # <job dir>: rc 0 while the job has no status and its wrapper lives
 job_locks() { # the branch-lock names of the live relay jobs, as each job recorded it (never rebuilt from a branch)
   local jd; for jd in "${HPO_STATE_DIR:-$HOME/.local/state/hpo}"/relay-jobs/*/; do job_live "${jd%/}" && sed -n 8p "${jd%/}/fields"; done; return 0; }
 job_tail() { # <job dir> <rc>: one ended update's tail -- BUSY skip, content/retry record, the applied body, approve-held-runs, the reviewer dispatch
-  local jd=$1 urc=$2 pr br head topic hs bs bonly key tries n cls why nh nonce
+  local jd=$1 urc=$2 pr br head topic hs bs bonly key tries n cls why nh nonce cm
   { read -r pr; read -r br; read -r head; read -r topic; read -r hs; read -r bs; read -r bonly; } < "$jd/fields"
   [ "$bonly" != - ] || bonly=; key="$topic $hs $bs"
   tries=$(awk -F'\t' -v k="$key" '$1 == k { n = $2; t = $3 } END { print (n == "" ? "0 0" : n " " t) }' "$f.tries" 2>/dev/null)
@@ -651,6 +664,16 @@ job_tail() { # <job dir> <rc>: one ended update's tail -- BUSY skip, content/ret
   # 75 is update_pr.sh's BUSY: another run (the orchestrator's) holds this branch's worktree. Not
   # a failure, so it is not recorded and the next pass retries once that run has ended.
   if [ "$urc" = 75 ]; then skip_owed "$pr" "$topic" "$hs" "BUSY: update_pr: $(last_line "$(cat "$jd/update.out")")"; return 0; fi  # mut:skipbusy
+  # 76 is update_pr.sh's CONFLICT (pr_args.sh's PR_CONFLICT_RC): a merge of the code head or main stopped on
+  # conflicting paths. A fixer's reconcile, not a relay retry: kept with main's sha in $f.conflict, never counted
+  # as a try, and not relaunched until the handoff tip, its body or main moves (R11-RELAY-UPDATE-CONFLICT).
+  cm=$(sed -n 's/^.*: CONFLICT main=\([0-9a-f]\{40\}\) merging .*$/\1/p' "$jd/update.out" | tail -n 1)
+  if [ "$urc" = 76 ] && [ -n "$cm" ]; then  # mut:conflictexit
+    why=$(sed -n 's/^.*: CONFLICT main=[0-9a-f]\{40\} merging //p' "$jd/update.out" | tail -n 1)
+    why="CONFLICT main=${cm:0:12}: fixer reconcile, merging $why"
+    printf '%s\t%s\n' "$key" "$cm" >> "$f.conflict"; printf '%s\t%s\n' "$key" "$why" >> "$f.why"
+    level_line handoff-update "refs/heads/handoff/$topic" "$hs" "$why" >> "$state/cloud-level-update.$$"; return 0
+  fi
   if [ "$urc" != 0 ]; then
     why=$(grep REFUSE "$jd/update.out" | tail -n 1); [ -n "$why" ] || why=$(last_line "$(cat "$jd/update.out")")
     # A refusal of a body-content step (unpinned sites, carry, figures, the body contract) clears only when the body
@@ -696,7 +719,7 @@ job_on() { # <branch>: the unreaped job dir updating <branch>, if any (after job
   local jd; for jd in "$state"/relay-jobs/*/; do jd=${jd%/}; [ -f "$jd/fields" ] && [ "$(sed -n 2p "$jd/fields")" = "$1" ] && { echo "$jd"; return 0; }; done; return 1; }
 handoff_arm() { # one pass over open PRs: reaps the ended updates, then launches one for each PR whose handoff is ahead of its head
   local state=${HPO_STATE_DIR:-$HOME/.local/state/hpo} repo=${HPO_RELAY_REPO:-tvofi/heatpump_optimizer} f pr br head topic hs bs bd body iss urc held_prs released upd why code
-  local bf bonly key seed="" tries ht reaped="" jd slots=${HPO_RELAY_UPDATE_SLOTS:-1} k sl live
+  local bf bonly key seed="" tries ht reaped="" jd slots=${HPO_RELAY_UPDATE_SLOTS:-1} k sl live cm mainnow=""
   case $slots in ''|*[!0-9]*|0) echo "cloud_relay: HPO_RELAY_UPDATE_SLOTS must be a positive count; the handoff arm does not run" >&2; return 2;; esac
   f=$state/cloud-handoff-failed; mkdir -p "$state"
   # BODY-ONLY (R10-FLOW-BODY-ONLY part (c)): `<topic> <body sha>` per body this relay has applied, by an
@@ -757,6 +780,20 @@ handoff_arm() { # one pass over open PRs: reaps the ended updates, then launches
     # A failed run is keyed on the body sha too (P22, carry 8): a new body re-triggers it, and the reason stays.
     key="$topic $hs $bs"
     grep -qxF "$key" <<< "$reaped" && continue  # reaped this pass: its tail owed what it owes, and the listing predates its push
+    # A refusal the orchestrator disposed (dispose on handoff/<topic> at this tip records its refused keys): handled, so
+    # neither rerun nor owed again; a new body or tip is a new key (P750 sweep, 2026-11-13T12:44Z).
+    [ -f "$f.disposed" ] && grep -qxF "$key" "$f.disposed" && continue  # mut:disposedkey
+    # A conflict (76) waits for its handoff tip, body (both in the key) or main to move, owed meanwhile as the fixer's.
+    cm=$(awk -F'\t' -v k="$key" '$1 == k { m = $2 } END { print m }' "$f.conflict" 2>/dev/null)
+    if [ -n "$cm" ]; then
+      [ -n "$mainnow" ] || mainnow=$(git ls-remote origin refs/heads/main 2>/dev/null | awk 'NR == 1 { print $1 }')
+      if [ -z "$mainnow" ] || [ "$mainnow" = "$cm" ]; then  # mut:conflictmain -- unread main is not a moved main
+        why=$(awk -F'\t' -v k="$key" '$1 == k { w = $2 } END { print w }' "$f.why" 2>/dev/null)
+        level_line handoff-update "refs/heads/handoff/$topic" "$hs" "$why" >> "$state/cloud-level-update.$$"; continue
+      fi
+      awk -F'\t' -v k="$key" '$1 != k' "$f.conflict" > "$f.conflict.$$"; mv -f "$f.conflict.$$" "$f.conflict"
+      echo "cloud_relay: main moved past ${cm:0:12} (now ${mainnow:0:12}): #$pr's conflicted update runs again" >&2
+    fi
     if [ -f "$f" ] && grep -qxF "$key" "$f"; then
       why=$(awk -F'\t' -v k="$key" '$1 == k { w = $2 } END { print w }' "$f.why" 2>/dev/null)
       level_line handoff-update "refs/heads/handoff/$topic" "$hs" "$why" >> "$state/cloud-level-update.$$"; continue
@@ -1455,9 +1492,9 @@ EOF
   LOG=$t/topicv.log; LV=$LOG.level; : > "$LOG"; rm -f "$LV" "$t/state/cloud-relayed" "$t/state/cloud-relayed.refused" "$t/state/cloud-relayed.refused-why" "$t/state/cloud-relayed.tries"
   th=1111111111111111111111111111111111111111; tn=fedcba9876543210fedcba9876543210; PH=2222222222222222222222222222222222222222
   rm -f "$t/bus/dispatched" "$t/bus/rekeyed"; printf 'topic:tp-1 %s cthread %s 2026-11-08T00:00:00Z sonnet\n' "$th" "$tn" > "$t/bus/dispatched"
-  mkt() { # mkt <topic> <head>: the reviewer's probe/revt-<topic>-<n8> ref
+  mkt() { # mkt <topic> <head> [merge|blocked]: the reviewer's probe/revt-<topic>-<n8> ref
     rm -rf "$t/pr"; throwaway_git_init "$t/pr" -q; mkdir "$t/pr/ev"; echo "$((c=c+1)) $2" > "$t/pr/ev/e"
-    printf 'Fix review: merge %s\n\nbus-nonce: %s\n' "$2" "$tn" > "$t/pr/verdict.md"
+    printf 'Fix review: %s %s\n\nbus-nonce: %s\n' "${3:-merge}" "$2" "$tn" > "$t/pr/verdict.md"
     git -C "$t/pr" add -A; git -C "$t/pr" commit -qm "verdict $1 $2"
     git -C "$t/o.git" fetch -qf "$t/pr" "HEAD:refs/heads/probe/revt-$1-${tn:0:8}"; }
   mkt tp-1 $th; : > "$t/pushed"
@@ -1476,6 +1513,19 @@ EOF
   chk "the stale verdict is posted nowhere: nothing pushed" 0 test ! -s "$t/pushed"
   chk "and is refused with its reason in the level until disposed" 0 grep -q "^OWED .* probe-refused refs/heads/probe/revt-tp-1-${tn:0:8} [0-9a-f]* stale-verdict .*FRESH-REVIEW" "$LV"
   chk "the held level line is gone once the PR opened (a level is rewritten)" 1 grep -q "handoff-verdict-held" "$LV"
+  # P750 sweep (2026-11-13T10:28Z, #3520): a blocked handoff-time verdict held stale reaches the fixer queue, `fixer-round`
+  # on the level with the PR and both heads, every pass until disposed; a merge verdict held stale does not (null control).
+  chk "the stale reason names the verdict's kind (merge)" 0 grep -q "^OWED .* probe-refused refs/heads/probe/revt-tp-1-${tn:0:8} [0-9a-f]* stale-verdict merge verdict at handoff head" "$LV"
+  chk "  null control: a stale merge verdict is not the fixer's (no fixer-round line)" 1 grep -q " fixer-round " "$LV"
+  RB=refs/heads/probe/revt-tp-1-${tn:0:8}; rm -f "$t/state/cloud-relayed.refused" "$t/state/cloud-relayed.refused-why"; mkt tp-1 $th blocked; PB=$(git -C "$t/o.git" rev-parse "$RB"); out=$(probe_arm 2>&1)
+  chk "a stale blocked verdict is refused naming blocked" 0 grep -q "^OWED .* probe-refused $RB $PB stale-verdict blocked verdict at handoff head ${th:0:12} is stale against #71's head ${PH:0:12}" "$LV"
+  chk "  and reaches the fixer queue: fixer-round at the ref, naming #71 and both heads (mut:stalefixer)" 0 \
+    test "$(grep -c "^OWED [^ ]* fixer-round $RB $PB blocked verdict at handoff head ${th:0:12} is stale against #71's head ${PH:0:12} .*re-dispatch: bus.sh dispatch 71 $PH" "$LV")" = 1
+  probe_arm >/dev/null 2>&1
+  chk "  and stays there on the next pass, from the recorded refusal, once" 0 test "$(grep -c "^OWED [^ ]* fixer-round $RB $PB " "$LV")" = 1
+  dispose "$RB" "$PB" >/dev/null; probe_arm >/dev/null 2>&1
+  chk "  until disposed at its sha: neither line owed" 1 grep -q "$RB $PB" "$LV"
+  mkt tp-1 $th
   rm -f "$t/state/cloud-relayed.refused" "$t/state/cloud-relayed.refused-why" "$LV"; export HPO_RELAY_CARRY=$cstubun; out=$(probe_arm 2>&1)
   chk "an undecidable range retries next pass: not relayed, not refused" 0 test ! -s "$t/pushed" -a ! -e "$t/state/cloud-relayed.refused"
   export HPO_RELAY_CARRY=$cstubok; out=$(probe_arm 2>&1)
@@ -1809,7 +1859,7 @@ EOF
   bodyc() { git -C "$t/b" -c user.name=t -c user.email=t@t commit -q --allow-empty -m body ${1:+-m "Code: $1"}; mkref2; }
   # Carry 12: a refusal that clears with no ref moving is rerun after a backoff, three runs at most; a body-content refusal waits for the body.
   rt=$t/rt.sh; printf '#!/bin/sh\nn=$(cat "%s/rtn" 2>/dev/null || echo 0); echo $((n + 1)) > "%s/rtn"\ncase "$RT_MODE" in\n prepr) echo "  REFUSE   ci predict            r"; echo "  skip     unpinned sites        the diff adds no unpinned mutation site"; exit 1;;\n ok1) [ "$n" = 0 ] && { echo "update_pr: REFUSE: ancestry reds: r"; exit 1; }; exit 0;;\n *) echo "update_pr: REFUSE: $RT_MODE: r"; exit 1;;\nesac\n' "$t" "$t" > "$rt"; chmod +x "$rt"; HPO_RELAY_UPDATE=$rt
-  rtreset() { rm -f "$t/rtn" "$t/state/cloud-handoff-failed" "$t/state/cloud-handoff-failed.why" "$t/state/cloud-handoff-failed.tries"; : > "$LOG"; rm -f "$LOG.level"; }
+  rtreset() { rm -f "$t/rtn" "$t/state/cloud-handoff-failed" "$t/state/cloud-handoff-failed.why" "$t/state/cloud-handoff-failed.tries" "$t/state/cloud-handoff-failed.conflict" "$t/state/cloud-handoff-failed.disposed"; : > "$LOG"; rm -f "$LOG.level"; }
   rtcalls() { cat "$t/rtn" 2>/dev/null || echo 0; }
   export HPO_RELAY_RETRY_BACKOFF=0
   rtreset; RT_MODE=ok1; export RT_MODE; handoff_arm >/dev/null 2>&1; handoff_arm >/dev/null 2>&1
@@ -1829,6 +1879,48 @@ EOF
   chk "the backoff holds a retryable refusal back: one run in two passes" 0 test "$(rtcalls)" = 1
   chk "  and owes it meanwhile with its reason" 0 grep -q "handoff-update refs/heads/handoff/topic-a $HS2 update_pr: REFUSE: ancestry reds: r\$" "$LOG.level"
   export HPO_RELAY_RETRY_BACKOFF=0; rtreset; RT_MODE="ancestry reds"; handoff_arm >/dev/null 2>&1; handoff_arm >/dev/null 2>&1; handoff_arm >/dev/null 2>&1; handoff_arm >/dev/null 2>&1
+  # R11-RELAY-UPDATE-CONFLICT (design 3c, row iii): update_pr.sh's CONFLICT exit (76) is the fixer's reconcile, not a retry:
+  # with no backoff, two passes run it once, owed `CONFLICT main=<sha12>: fixer reconcile`; once main moves it runs again.
+  M0=$(git -C "$t/o.git" rev-parse refs/heads/main)
+  printf '#!/bin/sh
+n=$(cat "%s/rtn" 2>/dev/null || echo 0); echo $((n + 1)) > "%s/rtn"
+echo "update_pr: CONFLICT main=$(git --git-dir="%s/o.git" rev-parse refs/heads/main) merging origin/main: tests/features.py"
+exit 76
+' "$t" "$t" "$t" > "$t/cf.sh"; chmod +x "$t/cf.sh"
+  rtreset; HPO_RELAY_UPDATE=$t/cf.sh; handoff_arm >/dev/null 2>&1; handoff_arm >/dev/null 2>&1
+  chk "a CONFLICT exit is not rerun with its tip, body and main unmoved: one run in two passes (mut:conflictexit, mut:conflictmain)" 0 test "$(rtcalls)" = 1
+  chk "  and is owed as the fixer's reconcile, naming main and the paths" 0 grep -q "^OWED .* handoff-update refs/heads/handoff/topic-a $HS2 CONFLICT main=${M0:0:12}: fixer reconcile, merging origin/main: tests/features.py\$" "$LOG.level"
+  chk "  and spends no retry" 0 test ! -s "$t/state/cloud-handoff-failed.tries" -a ! -s "$t/state/cloud-handoff-failed"
+  git -C "$t/o.git" update-ref refs/heads/main "$HS2"; handoff_arm >/dev/null 2>&1
+  chk "  once main moves it runs again" 0 test "$(rtcalls)" = 2
+  chk "  and is owed at the new main" 0 grep -q "handoff-update refs/heads/handoff/topic-a $HS2 CONFLICT main=${HS2:0:12}: fixer reconcile" "$LOG.level"
+  chk "  and .conflict holds that key once, at the new main: the stale entry is dropped (mut:conflictclear)" 0 \
+    test "$(grep -F "topic-a $HS2 " "$t/state/cloud-handoff-failed.conflict" | cut -f2)" = "$HS2"
+  git -C "$t/o.git" update-ref refs/heads/main "$M0"
+  # A CONFLICT (76) key is held in .conflict alone, never in cloud-handoff-failed: a dispose at its tip records it there too.
+  rtreset; handoff_arm >/dev/null 2>&1; dispose refs/heads/handoff/topic-a "$HS2" >/dev/null; handoff_arm >/dev/null 2>&1
+  chk "a disposed CONFLICT is not owed again with main unmoved (mut:disposerecord's .conflict arm)" 1 grep -q "handoff-update refs/heads/handoff/topic-a" "$LOG.level"
+  git -C "$t/o.git" update-ref refs/heads/main "$HS2"; handoff_arm >/dev/null 2>&1
+  chk "  nor rerun once main moves: one run in three passes" 0 test "$(rtcalls)" = 1
+  chk "  nor owed at the new main" 1 grep -q "handoff-update refs/heads/handoff/topic-a" "$LOG.level"
+  git -C "$t/o.git" update-ref refs/heads/main "$M0"
+  # P750 sweep (2026-11-13T12:44Z, design row v): a handoff refusal disposed at its tip is neither rerun nor owed again;
+  # a refusal after the dispose, or at a new body, is (null controls).
+  HPO_RELAY_UPDATE=$rt; rtreset; RT_MODE="ancestry reds"; handoff_arm >/dev/null 2>&1; dispose refs/heads/handoff/topic-a "$HS2" >/dev/null; handoff_arm >/dev/null 2>&1
+  chk "a disposed retryable refusal is not rerun: one run in two passes, no backoff (mut:disposedkey, mut:disposerecord)" 0 test "$(rtcalls)" = 1
+  chk "  nor owed again" 1 grep -q "handoff-update refs/heads/handoff/topic-a" "$LOG.level"
+  rtreset; RT_MODE="unpinned sites"; handoff_arm >/dev/null 2>&1
+  chk "  null control: a refusal after the dispose is owed" 0 grep -q "handoff-update refs/heads/handoff/topic-a $HS2 update_pr: REFUSE: unpinned sites: r\$" "$LOG.level"
+  dispose refs/heads/handoff/topic-a "$HS2" >/dev/null; handoff_arm >/dev/null 2>&1
+  chk "  a disposed content refusal is not owed again either" 1 grep -q "handoff-update refs/heads/handoff/topic-a" "$LOG.level"
+  bodyc "$HS2"; handoff_arm >/dev/null 2>&1
+  chk "  a new body reruns it (a new key)" 0 test "$(rtcalls)" = 2
+  # A dispose takes only the keys of the tip it names: a refusal at another tip of the topic stays owed (mut:disposeanykey).
+  rtreset; RT_MODE="unpinned sites"; handoff_arm >/dev/null 2>&1; hc next-tip; mkref handoff/topic-a; HS3=$(git -C "$t/pr" rev-parse HEAD); bodyc "$HS3"
+  handoff_arm >/dev/null 2>&1; dispose refs/heads/handoff/topic-a "$HS2" >/dev/null; handoff_arm >/dev/null 2>&1
+  chk "a dispose at one tip leaves another tip's refusal owed (mut:disposeanykey)" 0 grep -q "handoff-update refs/heads/handoff/topic-a $HS3 update_pr: REFUSE: unpinned sites: r\$" "$LOG.level"
+  chk "  and records only the disposed tip's key" 0 test "$(cut -d' ' -f2 "$t/state/cloud-handoff-failed.disposed")" = "$HS2"
+  git -C "$t/pr" reset -q --hard "$HS2"; mkref handoff/topic-a; bodyc "$HS2"
   unset HPO_RELAY_RETRY_BACKOFF; rtreset; HPO_RELAY_UPDATE=$hu; unset RT_MODE
   # V147: a failed update records why; a body updates only the code head its Code: trailer names
   rm -f "$t/state/cloud-handoff-failed" "$t/state/cloud-handoff-failed.why"; : > "$LOG"; rm -f "$t/state/cloud-handoff-failed.tries"
diff --git a/tools/audit/seat/head_ready.py b/tools/audit/seat/head_ready.py
index 1c6634ecc6..53f3e36bb4 100644
--- a/tools/audit/seat/head_ready.py
+++ b/tools/audit/seat/head_ready.py
@@ -21,6 +21,7 @@ section 3): either answer is one edit of its two cells.
 """
 from __future__ import annotations
 
+import re
 import sys
 from dataclasses import dataclass, field
 
@@ -63,6 +64,13 @@ def class_red(name: str, head: str, main: "dict | None", pr_only=()) -> str:
     return INHERITED if main[name] == "red" else INTRODUCED
 
 
+def named_in(body: str, names) -> frozenset:
+    """The names among <names> that <body>'s `## Red checks` section mentions:
+    row R's "named in the body" (Facts.named)."""
+    m = re.search(r"^## Red checks[ \t]*\n(.*?)(?=^## |\Z)", body or "", re.M | re.S)
+    return frozenset(n for n in names if m and n in m.group(1))
+
+
 @dataclass(frozen=True)
 class Facts:
     asked: str
@@ -180,6 +188,10 @@ def _self_test() -> int:
     check("conflict: DIRTY is not ready: conflict at every stage; green and clean is ready",
           all(decide(Facts(H, H, merge_state="DIRTY"), s).cause == "conflict" for s in STAGES)
           and all(decide(Facts(H, H, merge_state="CLEAN"), s).answer == READY for s in STAGES))
+    body = "## Head\n\nfast\n\n## Red checks\n\n- tests: main's own\n\n## Figures\n\nlint\n"
+    check("named_in: a name under `## Red checks` is named; one only under another heading, or with no such "
+          "section, is not (null)",
+          named_in(body, ["tests", "lint", "fast"]) == {"tests"} and named_in("tests", ["tests"]) == frozenset())
     try:
         decide(Facts(H, H), "land")
         check("an unknown stage raises", False)
diff --git a/tools/audit/seat/instruments/cloud_relay.sh.md b/tools/audit/seat/instruments/cloud_relay.sh.md
index 88c11c00f2..2e4e205db8 100644
--- a/tools/audit/seat/instruments/cloud_relay.sh.md
+++ b/tools/audit/seat/instruments/cloud_relay.sh.md
@@ -184,7 +184,14 @@
   exits 75 is BUSY (another `open_pr.sh` or `update_pr.sh` run holds the branch's
   `upd-<branch>.lock`, typically the orchestrator's own update of that PR, or an `open_pr.sh` between its two pushes): it is
   not recorded, is owed `handoff-skipped ... BUSY: update_pr: <last line>` for
-  that pass, and the next pass retries it. The update runs in a process
+  that pass, and the next pass retries it. An update that exits 76 (`update_pr: CONFLICT main=<sha> ...`) is a
+  fixer's reconcile, not a retry: kept with main's sha in `cloud-handoff-failed.conflict`, spending no try, owed
+  `handoff-update ... CONFLICT main=<sha12>: fixer reconcile, merging <what>: <paths>`, and not run again until
+  its handoff tip, its body or origin/main moves. `dispose refs/heads/handoff/<topic> <sha>` records that tip's
+  refused keys in `cloud-handoff-failed.disposed`, so a disposed refusal is neither rerun nor owed again; a later
+  refusal, or a new body, is. A handoff-time verdict held stale is refused as `stale-verdict <merge|blocked|unread>
+  ...`, its kind read from the verdict's first line; a blocked one is also `fixer-round <ref> <sha> blocked ...` on
+  the level, the fixer's queue, until disposed. The update runs in a process
   group of its own, so a signal to the loop's whole group reaches it only
   through the loop's reap, and a KILL to that group leaves it to finish. The
   `handoff-no-pr` lines in `<log>.level` are `ledger.py level`'s fold of
diff --git a/tools/audit/seat/instruments/head_ready.py.md b/tools/audit/seat/instruments/head_ready.py.md
index 74a6cc7f07..6313215c30 100644
--- a/tools/audit/seat/instruments/head_ready.py.md
+++ b/tools/audit/seat/instruments/head_ready.py.md
@@ -9,8 +9,9 @@
   not ready with one cause (`moved`, `conflict`, `red-introduced`,
   `red-inherited`, `unread`). When: never run directly; ask
   `merge_train.py classify <head> --pr N --stage <stage>`, whose
-  `Train.readiness` gathers the facts (main's tip read only when the head is
-  red) and appends `stage: <stage> <answer> cause: <cause> reds: <name>=<class>`
+  `Train.readiness` gathers the facts (`Train.readiness_facts`; main's tip
+  read only when the head is red; `orchestrator_tick.py` and `proof_watch.py`
+  call it in-process) and appends `stage: <stage> <answer> cause: <cause> reds: <name>=<class>`
   to its usual line, exit codes unchanged in meaning (GREEN 0, RED 1, WAIT 3,
   APPROVAL-OWED 4, REFUSE 2). Row `inherited-named` is the owner's open
   ruling on an inherited red named in the body; it refuses at every stage
diff --git a/tools/audit/seat/instruments/orchestrator_tick.py.md b/tools/audit/seat/instruments/orchestrator_tick.py.md
index d41a50c702..b6ba6e0014 100644
--- a/tools/audit/seat/instruments/orchestrator_tick.py.md
+++ b/tools/audit/seat/instruments/orchestrator_tick.py.md
@@ -7,8 +7,10 @@
   BLOCKED, DIRTY with the conflicted files `git merge-tree` names under
   GitHub's merge, no local driver run (the
   claimnotes repair only when all are claim files; a content conflict goes
-  back to its fixer), NOT REVIEWABLE at a head whose required context
-  concluded red -- except RAISE APPROVAL OWED (review it, then approve under
+  back to its fixer), NOT REVIEWABLE (its cause appended) at a head whose
+  required red `head_ready.py`'s review stage reads not ready, over
+  `Train.readiness_facts` gathered once per head per pass (`ledger.review_level`
+  picks the line) -- except RAISE APPROVAL OWED (review it, then approve under
   the owner or the mandate, never its fixer) where `merge_train.approval_owed`
   reads the red as a budget raise's owed approval alone (P345), zero-run heads, absent required contexts, twin heads, claim
   stamps, staleness behind main; worker seats judged from the work they were
@@ -44,7 +46,8 @@
   each open PR (the identity off `app_approve.sh`, the grammar `bus.sh`'s;
   the round-10 orchestrator, 2026-10-18), each decided by `ledger.verdict_levels`:
   `MERGE-READY: #N <head8>` for a
-  merge verdict at the current head on a CLEAN or UNSTABLE PR (`... carried from
+  merge verdict at the current head on a CLEAN or UNSTABLE PR whose merge stage
+  (`head_ready.py`, over one_pr's one gathering) reads ready (`... carried from
   <verdict8>` when the verdict is at an older head that `app_approve.sh --carry`,
   the train's predicate, carries to the head; APPROVAL-OWED and UNLEVELLED alike), and
   `BLOCKED-UNFIXED: #N <head8>` for a blocked verdict at the current head with
diff --git a/tools/audit/seat/instruments/proof_watch.py.md b/tools/audit/seat/instruments/proof_watch.py.md
index df77d3061f..8b065055d4 100644
--- a/tools/audit/seat/instruments/proof_watch.py.md
+++ b/tools/audit/seat/instruments/proof_watch.py.md
@@ -6,10 +6,12 @@
   When: a long validating run whose green-to-merge window would otherwise sit
   unattended (the 4.5 h proof misread as failed, P8). Refusals: a head that
   moved off the pin, a named check that completed not-success, an exceeded
-  `--budget`, a red required context (the ruleset's list, read through
-  `merge_train.required`, judged by `Train.classify_at`, so an edit run's
-  gate deferral while gate.py's `busy` names a code run, or inside the
-  gate-sweep settle beside a green `gate` suite, is pending), an unmergeable pull request and a head
+  `--budget`, a head `head_ready.py`'s merge stage reads not ready (the
+  ruleset's list read through `merge_train.required`, the answer through
+  `Train.readiness`; the abort names each red's class and the cause; an edit
+  run's gate deferral while gate.py's `busy` names a code run, or inside the
+  gate-sweep settle beside a green `gate` suite, and an owed raise approval
+  are pending), an unmergeable pull request and a head
   `app_approve --dry-run` does not verdict — each aborts with a logged report
   and no merge; one instance per pinned head (flock), and `--dry-run` passes
   every guard and touches nothing. `--mode owner` hands `merge_pr.sh` its
diff --git a/tools/audit/seat/instruments/update_pr.sh.md b/tools/audit/seat/instruments/update_pr.sh.md
index 52ac828c37..5d087a2be6 100644
--- a/tools/audit/seat/instruments/update_pr.sh.md
+++ b/tools/audit/seat/instruments/update_pr.sh.md
@@ -20,7 +20,8 @@
   A body carrying a stored figure block (one written before `pr-contract` rendered the registered figures) has it cut (`figure_block.py strip`, as `open_pr.sh` does) before app_push.sh or body_patch.sh, on both paths; a failed strip refuses, pushing and patching nothing; a body with no block is untouched.
   When: updating a PR after review prep or a main merge, or re-bodying it.
   Refusal: as `remerge_main.sh` — a conflict stops, it is never resolved
-  silently; no open PR at the branch stops before any push. Up front, each an
+  silently: a merge of the code head or of origin/main stopped on conflicting paths is aborted and exits 76
+  (`pr_args.sh`'s `merge_or_conflict`), printing `update_pr: CONFLICT main=<sha> merging <what>: <paths>`; no open PR at the branch stops before any push. Up front, each an
   `update_pr: REFUSE:` line (`pr_args.sh`): fewer than three arguments; a
   code sha other than `-` that is not 40-hex, names no commit, or is not an
   ancestor of `origin/handoff/<topic>` (the topic `HANDOFF_TOPIC`, else the
diff --git a/tools/audit/seat/ledger.py b/tools/audit/seat/ledger.py
index 7b2f141e46..aece28251c 100644
--- a/tools/audit/seat/ledger.py
+++ b/tools/audit/seat/ledger.py
@@ -804,16 +804,44 @@ def record_owed(prs: list, now: datetime.datetime, record_prefix: str = "record/
 STALL_MINUTES = 90  # P328: p95 dispatch-to-verdict is 70 min; 90 fires on ~2.6% of reviews
 
 
+#: The contexts an early-gate race reddens (review_level's gate race).
+GATE_CONTEXTS = frozenset({"gate", "pr-contract"})
+
+
+def review_level(n: int, head: str, facts, answer, red: list, run: list) -> "str | None":
+    """The review level of a head carrying a red (R11-INSTR-head-readiness part E): head_ready's
+    stage-review <answer> over <facts> (merge_train's Train.readiness_facts), or both None when
+    the gathering failed, then <red> (the raw required reds) decides, never ready. <run> names
+    the lanes still running. One line or None:
+      RAISE APPROVAL OWED  red only on a budget raise's owed approval (K15 (d), P345);
+      gate race            the required reds are all gate contexts and a lane still runs (P82);
+      NOT REVIEWABLE       not ready on a required red, its cause appended."""
+    names = sorted(facts.required_reds) if facts is not None else list(red)
+    if answer is not None and answer.cause == "approval":
+        return (f"#{n}: RAISE APPROVAL OWED at {head[:8]}: review it, then approve under the owner or the "
+                f"mandate (0013) -- not its fixer (K15 (d)): {facts.approval}")
+    if answer is not None and answer.answer != "not-ready" or not names:
+        return None
+    if run and set(names) <= GATE_CONTEXTS:
+        return (f"#{n}: gate race at {head[:8]}: {', '.join(names)} red while {', '.join(run)} still run -- "
+                "a deferral red the gate sweep (gate-sweep.yml) re-runs once they settle: no hand re-run")
+    return (f"#{n}: NOT REVIEWABLE at {head[:8]}: required {', '.join(names)} concluded red -- back to its "
+            f"fixer, never a reviewer (K15 (d)) (cause: {answer.cause if answer is not None else 'unread'})")
+
+
 def verdict_levels(prs: list, readback: dict, newest: dict, dispatch: dict, parse, stall_age, probe, newer,
-                   carries=None, unsettled=frozenset()) -> "list[tuple[str, str, str]]":
+                   carries=None, unsettled=frozenset(), merge_word=None) -> "list[tuple[str, str, str]]":
     """A PR's verdict level, every pass (the round-10 orchestrator, 2026-10-18): state, not
     events. readback {pr: [approver verdict first lines]}, newest {pr: (newest verdict's first
     line, its created_at)}, dispatch {(pr, head): nonce} (bus.sh's record, the newest row per
     pair), parse = proof_watch.parse_verdict, stall_age(n) -> minutes since dispatch/reviewer-rev-<n>
     or None, probe(n, nonce8) -> the probe/rev-<n>-<nonce8> tip, '' or None, newer(branch, at)
     -> a handoff tip committed after `at`, or None; carries(verdict, head) is the train's
-    predicate (app_approve_carries). Rows ("flag" | "line", text, "") or ("unreadable", what, why):
-      MERGE-READY: #N <head8>[ carried from <v8>]  merge at (or carried to) the head, CLEAN or UNSTABLE;
+    predicate (app_approve_carries); merge_word {pr: head_ready's merge-stage answer at the
+    live head} (R11-INSTR-head-readiness part E), a pr it does not name read on its merge state
+    alone. Rows ("flag" | "line", text, "") or ("unreadable", what, why):
+      MERGE-READY: #N <head8>[ carried from <v8>]  merge at (or carried to) the head, CLEAN or UNSTABLE,
+                                                and its merge-stage answer ready (merge_pr.sh proceeds);
       APPROVAL-OWED: #N <head8>[ ...]           the same, BLOCKED under REVIEW_REQUIRED;
       UNLEVELLED: #N <head8> <ms>/<rd>[ ...]     the same, any other settled state;
       BLOCKED-UNFIXED: #N <head8>               blocked at the head, no handoff tip after it;
@@ -849,7 +877,8 @@ def verdict_levels(prs: list, readback: dict, newest: dict, dispatch: dict, pars
         tail = ""
         if kind == "merge" and at and at != head and carries and carries(at, head):  # mut:carriedlevel
             tail, at = f" carried from {at[:8]}", head
-        if kind == "merge" and at == head and ms in ("CLEAN", "UNSTABLE"):
+        if kind == "merge" and at == head and ms in ("CLEAN", "UNSTABLE") \
+                and (merge_word or {}).get(n, "ready") == "ready":  # mut:mergeword
             out.append(("flag", f"MERGE-READY: #{n} {head[:8]}{tail}", ""))
         elif kind == "merge" and at == head:
             if pr.get("isDraft") or ms in ("DIRTY", "BEHIND", "UNKNOWN") or n in unsettled:
@@ -1339,6 +1368,33 @@ def self_test() -> int:
         check("null control: a hand-resolved conflict merge the predicate refuses prints no MERGE-READY",
               mr(conf_head, cvh, carrier) == [])
         check("null control: without the predicate the re-cut head prints no MERGE-READY", mr(recut, vh, None) == [])
+        # R11-INSTR-head-readiness part E: review_level picks one_pr's line from the review answer.
+        ns_ = lambda **kw: type("NS", (), kw)
+        rf_, ra_ = (lambda reds, appr=None: ns_(required_reds=reds, approval=appr)), (lambda a, c=None: ns_(answer=a, cause=c))
+        rl = lambda *a: review_level(1, C, *a)
+        check("part E review_level: not ready names the required reds and appends the cause; all-gate reds beside "
+              "a running lane are a gate race; approval is RAISE APPROVAL OWED with its reason; no Facts reads the raw "
+              "reds, cause unread; ready or pending prints nothing (null)",
+              rl(rf_({"tests": "inherited"}), ra_("not-ready", "red-inherited"), ["tests"], []).endswith(
+                  f"NOT REVIEWABLE at {C[:8]}: required tests concluded red -- back to its fixer, never a reviewer "
+                  "(K15 (d)) (cause: red-inherited)")
+              and rl(rf_({"gate": "unread"}), ra_("not-ready", "unread"), ["gate"], ["coverage"]).startswith("#1: gate race")
+              and rl(rf_({"gate": "unread", "pr-contract": "unread"}), ra_("not-ready", "unread"), [], ["coverage"])
+              .startswith("#1: gate race")
+              and rl(rf_({"gate": "unread"}), ra_("not-ready", "unread"), ["gate"], []).startswith("#1: NOT REVIEWABLE")
+              and rl(rf_({}, "m: 3 -> 4"), ra_("ready", "approval"), ["gate"], []).endswith("(K15 (d)): m: 3 -> 4")
+              and rl(None, None, ["tests"], []).endswith("(cause: unread)")
+              and rl(rf_({}), ra_("pending", "checks"), [], []) is None and rl(rf_({"t": "x"}), ra_("ready"), ["t"], []) is None)
+        # R11-INSTR-head-readiness part E: MERGE-READY reads the merge stage's word beside the merge
+        # state; null: a ready word (and a pr the word names not) prints it as the merge state alone did.
+        wl = lambda ms, word: [t for _, t, _ in verdict_levels(
+            [{"number": 9, "headRefOid": C, "mergeStateStatus": ms}], {"9": [f"Fix review: merge {C}"]},
+            {"9": (f"Fix review: merge {C}", "t")}, {}, pw_parse, lambda n: 0, lambda n, x: "",
+            lambda b, a: False, None, frozenset(), word)]
+        check("part E: an UNSTABLE merge-verdicted head whose merge stage is not ready (or pending) prints no "
+              "MERGE-READY; ready, or no word for the pr, prints it",
+              not any(x.startswith("MERGE-READY") for x in wl("UNSTABLE", {9: "not-ready"}) + wl("CLEAN", {9: "pending"}))
+              and wl("UNSTABLE", {9: "ready"}) == wl("UNSTABLE", {8: "not-ready"}) == [f"MERGE-READY: #9 {C[:8]}"])
         lvl_of = lambda ms, rd="", v=C, draft=False: [t for _, t, _ in verdict_levels(
             [{"number": 9, "headRefOid": C, "mergeStateStatus": ms, "reviewDecision": rd, "isDraft": draft}],
             {"9": [f"Fix review: merge {v}"]}, {"9": (f"Fix review: merge {v}", "t")}, {}, pw_parse,
diff --git a/tools/audit/seat/merge_train.py b/tools/audit/seat/merge_train.py
index a053d95f79..07b9e2d81b 100644
--- a/tools/audit/seat/merge_train.py
+++ b/tools/audit/seat/merge_train.py
@@ -798,6 +798,13 @@ CODE_RUN_DEADLINE_SECONDS = 30 * 60
 STAGE_WORDS = {"ready": ("GREEN", 0), "pending": ("WAIT", 3), "not-ready": ("RED", 1)}
 
 
+def stage_answer(facts, stage: str):
+    """head_ready's answer over <facts> (Train.readiness_facts) for <stage>: a
+    caller holding one gathering asks several stages without a second read."""
+    import head_ready as hr
+    return hr.decide(facts, stage)
+
+
 def classify_cmd(t: "Train", sha: str, pr, on_main: bool, stage: "str | None" = None) -> "tuple[int, str]":
     """The `classify` subcommand's one read at <sha>, as (exit code, line):
     GREEN 0, RED 1, WAIT 3, APPROVAL-OWED 4. A Stop is the caller's REFUSE.
@@ -2689,14 +2696,35 @@ class Train:
                 or (Busy(["sweep"]) if sweep_settling(runs, self.wall()) else None))
         return classify(last, required, busy) if busy else state
 
-    def readiness(self, sha: str, pr: int, stage: str, runs=None, req=None):
-        """THE gathering of head_ready's facts at <sha>, the head of <pr>, and its
-        answer for <stage> (R11-INSTR-head-readiness): the head's runs through
-        `classify_at` and `introduced`, `approval_owed`, the pull request's live
-        head and merge state, and main's tip's runs read only when the head
-        carries a red, so a green head costs no extra call. <runs> and <req>
-        spare reads a caller already made. Returns (head_ready.Answer, legacy
-        classify state, pending, red); an unreadable head is a Stop."""
+    def main_reading(self, mruns=None) -> "dict[str, str] | None":
+        """main's tip's latest completed run per context, as head_ready.class_red
+        reads it ({name: "green" | "red" | "cancelled"}), over <mruns> when a
+        caller already read them, else read here; None when unreadable."""
+        if mruns is None:
+            tip = self.out("gh", "api", f"repos/{self.repo}/commits/{self.base}", "--jq", ".sha")
+            mruns = self._check_runs(tip) if is_sha(tip) else None
+        if mruns is None:
+            return None
+        done = latest_runs([c for c in mruns if c.get("status") == "completed"])
+        return {n: "cancelled" if c.get("conclusion") == "cancelled" else run_state(c) for n, c in done.items()}
+
+    def pr_body(self, pr: int) -> "str | None":
+        """#<pr>'s body; None when unreadable."""
+        code, body = self.run(["gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "body", "--jq", ".body"])
+        return None if code else body
+
+    def readiness_facts(self, sha: str, pr: int, runs=None, req=None, row=None, main=None, body=None):
+        """THE gathering of head_ready's facts at <sha>, the head of <pr>
+        (R11-INSTR-head-readiness): the head's runs through `classify_at` and
+        `introduced`, `approval_owed`, the pull request's live head and merge
+        state, and main's tip's reading taken only when the head carries a red,
+        so a green head costs no extra call. A caller's reads are spared:
+        <runs>, <req>, <row> (a list row holding headRefOid and
+        mergeStateStatus), <main> (a zero-argument reader of `main_reading`'s
+        shape, which a per-pass caller memoises) and <body> (`pr_body`'s shape),
+        read only when a required red is inherited, to name it (head_ready.named_in). Returns
+        (head_ready.Facts, legacy classify state, pending, red); an unreadable
+        head is a Stop."""
         import head_ready as hr
         runs = self._check_runs(sha) if runs is None else runs
         if runs is None:
@@ -2707,34 +2735,35 @@ class Train:
         why = approval_owed(self, pr, sha, runs, req) if state == "red" else None
         last = latest_runs(runs)
         reds = sorted(n for n, c in last.items() if run_state(c) == "red")
-        main = None
-        if reds or intro:
-            tip = self.out("gh", "api", f"repos/{self.repo}/commits/{self.base}", "--jq", ".sha")
-            mruns = self._check_runs(tip) if is_sha(tip) else None
-            if mruns is not None:
-                done = latest_runs([c for c in mruns if c.get("status") == "completed"])
-                main = {n: "cancelled" if c.get("conclusion") == "cancelled" else run_state(c)
-                        for n, c in done.items()}
+        main_at = (main or self.main_reading)() if reds or intro else None
         concl = {n: last[n].get("conclusion") or "" for n in reds}
-        required_reds = {} if why else {n: hr.class_red(n, concl[n], main, PR_ONLY) for n in red}
+        required_reds = {} if why else {n: hr.class_red(n, concl[n], main_at, PR_ONLY) for n in red}
         if intro:
             required_reds[SELFTESTS] = hr.INTRODUCED
+        named = hr.named_in((body or self.pr_body)(pr), required_reds) if hr.INHERITED in required_reds.values() else ()
         judged_req = set(judged(req))
-        other = {n: hr.class_red(n, concl[n], main, PR_ONLY) for n in reds
+        other = {n: hr.class_red(n, concl[n], main_at, PR_ONLY) for n in reds
                  if n not in judged_req and n not in required_reds}
-        row = {}
-        raw = self.out("gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "headRefOid,mergeStateStatus")
-        try:
-            row = json.loads(raw) if raw else {}
-        except ValueError:
-            row = {}
-        live = str(row.get("headRefOid") or "")
+        raw = ""
+        if row is None:
+            raw = self.out("gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "headRefOid,mergeStateStatus")
+            try:
+                row = json.loads(raw) if raw else {}
+            except ValueError:
+                row = {}
+        live = str(row.get("headRefOid") or "") if isinstance(row, dict) else ""
         if not is_sha(live):
             raise Stop("head", f"could not read #{pr}'s live head: {raw[:120]}")
         facts = hr.Facts(asked=sha, live=live, merge_state=str(row.get("mergeStateStatus") or ""),
-                         required_reds=required_reds, other_reds=other,
+                         required_reds=required_reds, other_reds=other, named=frozenset(named),
                          pending=tuple(pending) + ((SELFTESTS,) if intro is None else ()), approval=why)
-        return hr.decide(facts, stage), state, pending, red
+        return facts, state, pending, red
+
+    def readiness(self, sha: str, pr: int, stage: str, runs=None, req=None, row=None, main=None, body=None):
+        """`readiness_facts` at <sha> answered for <stage>: (head_ready.Answer,
+        legacy classify state, pending, red)."""
+        facts, state, pending, red = self.readiness_facts(sha, pr, runs, req, row, main, body)
+        return stage_answer(facts, stage), state, pending, red
 
     def wait_ci(self, h: str, only: "list[str] | None" = None,
                 beat: "str | None" = None) -> list[str]:
@@ -10243,7 +10272,7 @@ def _state_self_test(check, go, merged, throwaway_git_init) -> None:
           cli([cr("fast", "in_progress"), cr("pr-contract")])[0] == 3 and cli(red_pc, "")[0] == 2)
     # R11-INSTR-head-readiness part A: `classify --stage` asks head_ready's table
     # through `Train.readiness`; main's tip runs are read only when the head is red.
-    def stage_cli(head_runs, main_runs, stage, ms="CLEAN", live="a" * 40, steps=None) -> "tuple[int, str, list]":
+    def stage_cli(head_runs, main_runs, stage, ms="CLEAN", live="a" * 40, steps=None, body="") -> "tuple[int, str, list]":
         calls = []
 
         def fake_run(argv, cwd=ROOT, stdin=None):
@@ -10259,7 +10288,7 @@ def _state_self_test(check, go, merged, throwaway_git_init) -> None:
             if "/rulesets" in a:
                 return gh_read.fake_ruleset(argv, "7", "fast\npr-contract\n")
             if argv[:3] == ["gh", "pr", "view"]:
-                return 0, json.dumps({"headRefOid": live, "mergeStateStatus": ms})
+                return 0, body if "body" in argv else json.dumps({"headRefOid": live, "mergeStateStatus": ms})
             return 1, "unexpected"
         saved, buf = Train._run, io.StringIO()
         Train._run = staticmethod(fake_run)
@@ -10293,6 +10322,16 @@ def _state_self_test(check, go, merged, throwaway_git_init) -> None:
           "at UNSTABLE is GREEN at merge, named with its class",
           rc_m == 1 and "cause: moved" in out_m and rc_d == 1 and "cause: conflict" in out_d
           and rc_g == 0 and "reds: composed=inherited" in out_g)
+    import head_ready as hr  # part E: Facts.named from the body, through a copy of the table admitting row R at verdict
+    _dec, rowr = hr.decide, tuple((c, {**v, "verdict": (hr.READY, None)}) if c == "inherited-named" else (c, v) for c, v in hr.TABLE)
+    hr.decide = lambda f, s, table=rowr: _dec(f, s, table)
+    try:
+        named = [stage_cli(red_fast, [cr("fast", conclusion="failure")], "verdict", body=b)[0]
+                 for b in ("## Red checks\n\nfast: main's own\n", "## Red checks\n\nnone\n")]
+    finally:
+        hr.decide = _dec
+    check("part E classify --stage: an inherited red the body's ## Red checks names is Facts.named (row R admitted in "
+          "a copy of the table: GREEN rc 0); null: the body naming none stays RED rc 1", named == [0, 1])
     check("A classify without --stage prints exactly today's line (no stage suffix)",
           "stage:" not in cli(red_pc)[1] and cli(red_pc)[1].startswith("RED "))
     # The Train.readiness paths fix review 4027 named, each by a mutant the checks above miss.
diff --git a/tools/audit/seat/open_driver.py b/tools/audit/seat/open_driver.py
index 4a4ef28bf2..97cb4a1e81 100644
--- a/tools/audit/seat/open_driver.py
+++ b/tools/audit/seat/open_driver.py
@@ -222,8 +222,10 @@ class World:
         rc = d / f"t-{stem(topic)}.rc"
         rc.unlink(missing_ok=True)
         # Paths and the topic travel as arguments, never as shell text: a ref name may hold `$(...)`.
-        cmd = 'o=$0; l=$1; r=$2; shift 2; bash "$o" "$@" > "$l" 2>&1; echo $? > "$r"'
-        argv = ["bash", "-c", cmd, str(self.opener), str(d / f"t-{stem(topic)}.log"), str(rc), topic, sha, title, group]
+        # Errexit, as countermeasure B requires of every `bash -c` outside INERT; the opener's
+        # status is caught by `||`, so a failed open still writes its rc rather than none.
+        cmd = 'o=$0; l=$1; r=$2; shift 2; s=0; bash "$o" "$@" > "$l" 2>&1 || s=$?; echo $s > "$r"'
+        argv = ["bash", "-e", "-c", cmd, str(self.opener), str(d / f"t-{stem(topic)}.log"), str(rc), topic, sha, title, group]
         return subprocess.Popen(argv, cwd=self.repo, start_new_session=True, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).pid
 
diff --git a/tools/audit/seat/open_driver_selftest.py b/tools/audit/seat/open_driver_selftest.py
index 7d60e7be51..e51463e2d7 100644
--- a/tools/audit/seat/open_driver_selftest.py
+++ b/tools/audit/seat/open_driver_selftest.py
@@ -543,6 +543,16 @@ def run():
             check(f"launch {topic!r}: topic arrives as one argument", argsf.exists() and argsf.read_text() == f"{topic}|{sha('1')}|T x|G|")
             check(f"launch {topic!r}: log written", rd(sd / "open-driver" / f"t-{od.stem(topic)}.log") == "ran\n")
         check("launch: no topic executed as shell code", not marker.exists() and not list(Path(tmp).rglob("INJECTED")))
+        # a failing opener: its status reaches the rc file under the launcher's errexit, not a missing file (-1)
+        opener.write_text("echo refused; exit 3\n")
+        rcf = sd / "open-driver" / f"t-{od.stem('r10-fails')}.rc"
+        wl.launch("r10-fails", sha("1"), "T", "G")
+        for _ in range(100):
+            if rcf.exists() and rcf.read_text().strip():
+                break
+            time.sleep(0.1)
+        check("launch: a failing opener's rc file reads its status 3", rcf.exists() and rcf.read_text().strip() == "3")
+        check("launch: a failing opener's log written", rd(sd / "open-driver" / "t-r10-fails.log") == "refused\n")
 
     # a slash topic end to end: run_pass launches it through the real World.launch, a later pass reaps its result
     class Slash(Fake):
diff --git a/tools/audit/seat/orchestrator_tick.py b/tools/audit/seat/orchestrator_tick.py
index 89c382e557..730107b69a 100644
--- a/tools/audit/seat/orchestrator_tick.py
+++ b/tools/audit/seat/orchestrator_tick.py
@@ -110,6 +110,7 @@ from __future__ import annotations
 import argparse
 import datetime
 import fnmatch
+import functools
 import hashlib
 import importlib.util
 import json
@@ -128,7 +129,6 @@ ROOT = Path(__file__).resolve().parents[3]
 RULESET = "main-protect-checks"
 STUCK_FACTOR = 2  # a lane pending past this many critical-path medians is stuck (ETA and WAITING share it)
 RECUT_BLOCKED = 3          # the owner's three-round rule: the third blocked verdict owes a re-cut
-GATE_CONTEXTS = {"gate", "pr-contract"}  # the contexts an early-gate race reddens
 #: Per merge_train.py (its self-test pins the two equal): under the umbrella
 #: the one required context, `gate`, is written by a dispatch too, so nothing
 #: is PR-only (R10-CI-LAYOUT P2b).
@@ -758,7 +758,9 @@ class Tick:
             for kind, a, b in lg.verdict_levels(
                     [p for p in prs if str(p["number"]) in self._readback], self._readback, newest, dispatched or {},
                     pw.parse_verdict, self._reviewer_ref_age, self._probe_ref, self._handoff_newer, self._carries,
-                    {n for n, u in getattr(self, "_unsettled", {}).items() if u}):
+                    {n for n, u in getattr(self, "_unsettled", {}).items() if u},
+                    {n: mt.stage_answer(got[0], "merge").answer for (n, hd), got in getattr(self, "_ready", {}).items()
+                     if got[0] is not None and any(p["number"] == n and p.get("headRefOid") == hd for p in prs)}):
                 if kind == "unreadable":
                     self.unreadable(S, a, b)
                 else:
@@ -1216,51 +1218,57 @@ class Tick:
             self.line(S, "obligations ledger: closed this pass "
                       + " ".join(f"{k}={v}" for k, v in sorted(closed.items())))
 
-    def _approval_owed(self, n: int, head: str, runs: list, req: list) -> "str | None":
-        """merge_train.approval_owed over this head's check runs and required
-        list, its reads (the gate logs included, #3073) routed through this
-        tick's own gh and git (P345): the one owner
-        of K15 (d)'s raise exception, asked, never restated. A head that
-        cannot be fetched, or any failed read, is None: not reviewable."""
-        if self.git(["fetch", "-q", "origin", head])[0]:
-            return None
-
-        def run(argv, cwd=None, stdin=None):
-            if argv[:1] == ["gh"]:
-                return self.gh(argv[1:])
-            return self.git(argv[1:]) if argv[:1] == ["git"] else (1, "the tick runs gh and git only")
-        try:
-            t = mt.Train(self.repo, Path("."), None, "", (), 0, run=run, log=lambda _m: None)
-            return mt.approval_owed(t, n, head, runs, req)
-        except (mt.Stop, OSError, ValueError):  # fail closed: an unread raise is not reviewable
-            return None
-
-    def _classify_red(self, head: str, runs: list, req: list) -> bool:
-        """True unless merge_train's own classify reads this head as other than RED
-        (a deferral red beside a busy run is WAIT there; carry 9, P455). Fail
-        closed to the tick's gate-conclusion reading: an unread classify is RED."""
-        return self._classify_reading(head, runs, req)[0] == "red"
+    def _train(self):
+        """merge_train's Train over this tick's gh and git, one per pass, main's tip read once (`_main_at`)."""
+        if "_mt" not in self.__dict__:
+            def run(argv, cwd=None, stdin=None):
+                if argv[:1] == ["gh"]:
+                    return self.gh(argv[1:])
+                return self.git(argv[1:]) if argv[:1] == ["git"] else (1, "the tick runs gh and git only")
+            self._mt = mt.Train(self.repo, Path("."), None, "", (), 0, run=run, log=lambda _m: None)
+            tip = getattr(self, "_main_sha", "")  # the pass's own read; MAIN re-reads these runs as a 304
+            self._main_at = functools.cache(lambda: self._mt.main_reading(self.check_runs(tip) if mt.is_sha(tip) else None))
+        return self._mt
 
     def _classify_reading(self, head: str, runs: list, req: list) -> tuple:
-        """merge_train's `classify_at` at <head> (the deferral-aware reading: a
-        gate red beside a busy run or a settling sweep is WAIT), the only read of
-        a required conclusion in this module (P436's barrier). An unread classify
-        falls to the raw `classify`: a red stays red."""
-        def run(argv, cwd=None, stdin=None):
-            if argv[:1] == ["gh"]:
-                return self.gh(argv[1:])
-            return self.git(argv[1:]) if argv[:1] == ["git"] else (1, "the tick runs gh and git only")
+        """merge_train's `classify_at` where no stage is judged (main's tip, the stall listing); unread: raw `classify`."""
         try:
-            t = mt.Train(self.repo, Path("."), None, "", (), 0, run=run, log=lambda _m: None)
-            return t.classify_at(head, runs, req)
+            return self._train().classify_at(head, runs, req)
         except (mt.Stop, OSError, ValueError):
             return mt.classify(self.latest(runs or []), req, mt.FINAL)
 
+    def _readiness(self, pr: dict, runs: list, req: list) -> tuple:
+        """`Train.readiness_facts` at <pr>'s head over one_pr's runs and list row (R11-INSTR-head-readiness
+        part E), the review and merge readers' one gathering, memoised per (pull request, head) apart from
+        `_carries`': (head_ready.Facts | None, classify state, pending, red), the body read through this pass's
+        memo; an unfetched head or a failed read is no Facts, `_classify_reading`'s state."""
+        key, memo = (pr["number"], pr.get("headRefOid") or ""), self.__dict__.setdefault("_ready", {})
+        if key in memo:
+            return memo[key]
+        red = any(mt.run_state(c) == "red" for c in self.latest(runs).values())
+        try:
+            got = None if red and self.git(["fetch", "-q", "origin", key[1]])[0] else \
+                self._train().readiness_facts(key[1], key[0], runs, req, pr, self._main_at, lambda n: self._body(n)[0])
+        except (mt.Stop, OSError, ValueError):
+            got = None
+        memo[key] = got or (None, *self._classify_reading(key[1], runs, req))
+        return memo[key]
+
+    def _body(self, n: int) -> tuple:
+        """#<n>'s body, read once per pass: (body, "") or (None, why) unreadable."""
+        memo = self.__dict__.setdefault("_bodies", {})
+        if n not in memo:
+            code, o = self.gh(["pr", "view", str(n), "--repo", self.repo, "--json", "body", "--jq", ".body"])
+            memo[n] = (None, o.strip()[-100:]) if code else (o, "")
+        return memo[n]
+
     def one_pr(self, S: str, pr: dict, verdict: "str | None",
                required: "list[str] | None") -> None:
         n, head = pr["number"], pr.get("headRefOid") or ""
         runs = self.check_runs(head)
         self._unsettled = getattr(self, "_unsettled", {})
+        req = (getattr(self, "_req_pr", None) or required) if required is not None else None
+        got = self._readiness(pr, runs, req) if runs and req is not None else None  # the one gathering
         if runs is None:
             self.unreadable(S, f"check runs at #{n}", "api read failed")
             run, red = [], []
@@ -1269,10 +1277,7 @@ class Tick:
             latest = self.latest(runs)
             _, run, red = self.judge(latest)
             self._unsettled[n] = bool(run or red or not runs)
-            self._red = getattr(self, "_red", {})
-            self._red[n] = list(red)
-            if red and required is not None and not self._classify_red(head, runs, required):
-                self._red[n] = []
+            self.__dict__.setdefault("_red", {})[n] = [] if got and got[1] != "red" else list(red)  # classify keeps
             if not runs:
                 self.line(S, f"#{n}: ZERO check runs at head (the bot-push "
                              "shape: run approve_held_runs.sh, not a fixer)",
@@ -1290,31 +1295,15 @@ class Tick:
                                  f"{', '.join(absent)} (settled? re-dispatch)",
                               flag=True)
         if run and runs:
-            pend = getattr(self, "_pending", None)
-            if pend is None:
-                pend = self._pending = {}
             lat = self.latest(runs)
-            for nm in run:
-                pend[(n, nm)] = (lat[nm].get("started_at"), head)
-        if red and required is not None:
-            req = getattr(self, "_req_pr", None) or required
-            req_red = self._classify_reading(head, runs or [], req)[2]
-            owed = self._approval_owed(n, head, runs or [], req) if req_red else None
-            if owed:
-                self.line(S, f"#{n}: RAISE APPROVAL OWED at {head[:8]}: review it, then approve "
-                             "under the owner or the mandate (0013) -- not its fixer (K15 (d)): "
-                             f"{owed}", flag=True)
-            elif req_red and run and set(req_red) <= GATE_CONTEXTS:
-                self.line(S, f"#{n}: gate race at {head[:8]}: {', '.join(req_red)} red while "
-                             f"{', '.join(run)} still run -- a deferral red the gate sweep "
-                             "(gate-sweep.yml) re-runs once they settle: no hand re-run",
-                          flag=True)
-            elif req_red:
-                self.line(S, f"#{n}: NOT REVIEWABLE at {head[:8]}: required "
-                             f"{', '.join(req_red)} concluded red -- back to its "
-                             "fixer, never a reviewer (K15 (d))", flag=True)
-        if red:
-            latest = self.latest(runs or [])
+            self.__dict__.setdefault("_pending", {}).update({(n, nm): (lat[nm].get("started_at"), head) for nm in run})
+        ans = mt.stage_answer(got[0], "review") if got and got[0] else None
+        if red and got:
+            lg = _module("ledger_tick", "tools/audit/seat/ledger.py")
+            text = lg.review_level(n, head, got[0], ans, got[3], run) if lg else None
+            if text or lg is None:
+                self.line(S, text or "UNREADABLE: review level (tools/audit/seat/ledger.py absent)", flag=True)
+        if red:  # judged from `latest`, read above
             for name in red:
                 if (latest.get(name, {}).get("conclusion") or "") in NONSTANDARD:
                     self.line(S, f"#{n}: rerun {name} on PR #{n} "
@@ -1323,29 +1312,26 @@ class Tick:
                                  "invisibly", flag=True)
         # GREEN is `classify_at`'s reading over the required contexts (P436's barrier;
         # carry 2): every lane concluded green also reads WAIT while a required one has no run.
-        reading = (self._classify_reading(head, runs, getattr(self, "_req_pr", None) or required)
-                   if not run and not red and runs and required is not None else None)
+        reading = got if not run and not red else None
+        waits = ans.waits if ans is not None and ans.answer == "pending" else reading[2] if reading else ()
         # RED names only the reds classify keeps (`_red`); a gate red it defers
         # (WAIT beside a busy run) reads RUN, never RED (carry 1 (i)).
         kept = self._red.get(n, red) if runs is not None else red
         busy = run + [r for r in red if r not in kept]
         state = (f"RUN:{','.join(busy)}" if busy else f"RED:{','.join(kept)}" if kept else
-                 "GREEN" if reading is not None and reading[0] == "green" else
-                 f"WAIT:{','.join(reading[1])}" if reading is not None else "UNJUDGED")
+                 "GREEN" if reading is not None and reading[1] == "green" and not waits else
+                 f"WAIT:{','.join(waits)}" if reading is not None else "UNJUDGED")
         self.line(S, f"#{n} [{pr.get('headRefName')}] {state}")
         # Only a red in the set `merge_train.py owed-reds` prints is owed an
         # answer (defect-root-cause.md); an unreadable set keeps every red.
-        req = (getattr(self, "_req_pr", None) or required) if required is not None else None
         owed = mt.judged(mt.gating_names(req)) if req is not None else red
         owed_red = [r for r in red if r in owed]
         if owed_red:
-            code, o = self.gh(["pr", "view", str(n), "--repo", self.repo,
-                               "--json", "body", "--jq", ".body"])
-            if code:
-                self.unreadable(S, f"body of #{n}", o.strip()[-100:])
+            body, why = self._body(n)
+            if body is None:
+                self.unreadable(S, f"body of #{n}", why)
             else:
-                missing = [r for r in owed_red
-                           if r not in self.body_section(o, "Red checks")]
+                missing = [r for r in owed_red if r not in self.body_section(body, "Red checks")]
                 if missing:
                     self.line(S, f"#{n}: RED unanswered in ## Red checks: "
                                  f"{', '.join(missing)}", flag=True)
@@ -1908,8 +1894,8 @@ class Tick:
 
     # ---------------------------------------------------------------- MAIN
     def main(self) -> None:
-        S = "MAIN"
-        code, o = self.gh(["api", f"repos/{self.repo}/commits/main", "--jq", ".sha"])
+        S = "MAIN"  # the pass's own read of the tip when run() made one (the PRS gathering's too)
+        code, o = (0, self._main_sha) if getattr(self, "_main_sha", "") else self.gh(["api", f"repos/{self.repo}/commits/main", "--jq", ".sha"])
         tip = o.strip() if code == 0 else ""
         if not tip:
             self.unreadable(S, "main's tip", o.strip()[-120:] or "api read failed")
@@ -2858,8 +2844,8 @@ class Tick:
             self.sections.setdefault(s, [])
         req = None
         if "MAIN" in todo and "PRS" in todo:
-            code, o = self.gh(["api", f"repos/{self.repo}/commits/main",
-                               "--jq", ".sha"])
+            code, o = self.gh(["api", f"repos/{self.repo}/commits/main", "--jq", ".sha"])
+            self._main_sha = o.strip() if code == 0 else ""
             if code == 0 and o.strip():
                 req = self.required("MAIN")
             # the mandate read lands before PRS: the stale-review and
@@ -3130,13 +3116,6 @@ def self_test() -> int:
         git.on(("--first-parent", f"-{UNRECORDED_SCAN}"), out=fp_log(merges))
         git.on(("--merges", "--format=%H %s"), out=two)
         git.on(("--first-parent",), out=fp_log(rows))
-        git.on(("grep",), rc=0 if grep_rows else 1, out=grep_rows or "")
-        git.on(f"origin/main:{PLAN}", out=plan_text)
-        git.on(("show", "-s"), out=head_commit_at or iso(NOW - datetime.timedelta(hours=2)))
-        git.on(("--format=%H %ct %s",),
-               out=f"{policy_now or 'f' * 40} {int(NOW.timestamp())} the policy subject")
-        git.on(("rev-list", "--count", f"{handover}..origin/main"),
-               out=str(behind_handover))
         git.on(("cat-file", "-e"), rc=1)  # rows missing unless a stub says otherwise
         kw.setdefault("relay_log", os.devnull)  # hermetic: never the host's relay log
         if "state_dir" not in kw:  # nor its opener's state: a present, empty open-driver dir
@@ -4411,9 +4390,8 @@ def self_test() -> int:
                 (f"NOT REVIEWABLE {'names pr-contract' if want else 'absent'}",
                  (len(nr) == 1 and "pr-contract" in nr[0]) if want else not nr)])
             total, failed = total + a, failed + f
-        # carry 9 at the level that prints it: one_pr clears _red[n] when merge_train's
-        # classify reads WAIT; red stands on a RED read (null control) and on an
-        # unread classify (mt.Stop: fail closed).
+        # carry 9 and P436 through one_pr's one gathering: a classify_at WAIT clears _red[n] and raises no NOT REVIEWABLE
+        # or race line; a RED read (null control) and an unread classify (mt.Stop: fail closed) keep and raise it.
         def _stop(self, h, runs, req):
             raise mt.Stop("classify", "unread")
         _was9 = mt.Train.classify_at
@@ -4422,14 +4400,17 @@ def self_test() -> int:
                                       ("RED keeps it (null control)", lambda self, h, runs, req: ("red", [], ["gate"]), ["gate"]),
                                       ("an unread classify keeps it", _stop, ["gate"])):
                 mt.Train.classify_at = stub
-                t = tick(prs=[pr_obj(77, H1)], runs_at={H1: [run_obj("gate", conclusion="failure")]})
+                t = tick(prs=[pr_obj(77, H1)], runs_at={H1: [run_obj("gate", conclusion="failure")]},
+                         bodies={77: "## Red checks\n\ngate: x\n"})
                 t.one_pr("PRS", pr_obj(77, H1), None, ["gate"])
                 line = [l["text"] for l in t.sections["PRS"] if l["text"].startswith("#77 [")]
+                raised = [x["text"] for x in t.findings if x["text"].startswith(("#77: NOT REVIEWABLE", "#77: gate race"))]
                 state = "RED:gate" if want else "RUN:gate"
-                a, f = check(f"carry 9 one_pr: {label}", [
+                a, f = check(f"carry 9 / P436 one_pr: {label}", [
                     (f"_red[77] is {want}", t._red.get(77) == want),
                     (f"the state line reads {state} (carry 1 (i): RED names only the reds classify keeps)",
-                     [x.split("] ", 1)[-1] for x in line] == [state])])
+                     [x.split("] ", 1)[-1] for x in line] == [state]),
+                    ("the required red is " + ("raised" if want else "not raised"), bool(raised) == bool(want))])
                 total, failed = total + a, failed + f
         finally:
             mt.Train.classify_at = _was9
@@ -4489,31 +4470,43 @@ def self_test() -> int:
                  (len(gr) == 1 and "gate-sweep.yml" in gr[0] and "GATE_WAIT_MAX_S" not in gr[0]) if want else not gr),
                 ("NOT REVIEWABLE " + ("absent" if want else "present"), bool(nr) != want)])
             total, failed = total + a_, failed + f_
-        # P436 barrier: the required-red line reads the deferral-aware classify_at, so a gate red
-        # that merge_train reads WAIT (a busy run at the head) raises no NOT REVIEWABLE or race line.
-        _was_ca = mt.Train.classify_at
+        # R11-INSTR-head-readiness part E: one_pr's review line is head_ready's review answer. #79's red, also
+        # red at main's tip and named, is NOT REVIEWABLE under today's row R, reviewable with its review cell
+        # flipped; null: #80's red only at the head is NOT REVIEWABLE under both. e1/e2: main's tip read once.
+        import head_ready as hr
+        _dec, r_ = hr.decide, (lambda x, c="success": run_obj(x, conclusion=c))
+        flip = tuple((c, {**v, "review": (hr.READY, None)}) if c == "inherited-named" else (c, v) for c, v in hr.TABLE)
         try:
-            for label, got, want_quiet in (("WAIT", ("wait", ["gate"], []), True),
-                                           ("null: RED", ("red", [], ["gate"]), False)):
-                mt.Train.classify_at = lambda self, h, runs, req, got=got: got
-                t = tick(prs=[pr_obj(77, H1)], required_names=("gate",),
-                         runs_at={H1: [run_obj("gate", conclusion="failure")]},
-                         bodies={77: "## Red checks\n\ngate: x\n"})
-                t.one_pr("PRS", pr_obj(77, H1), None, t.required("PRS"))
-                txt = [x["text"] for x in t.findings if x["text"].startswith("#77:")]
-                quiet = not any("NOT REVIEWABLE" in x or "gate race" in x for x in txt)
-                a_, f_ = check(f"P436 one_pr reads classify_at: {label}", [
-                    ("required red " + ("not raised" if want_quiet else "raised"), quiet == want_quiet)])
+            for label, table, want79 in (("row R today", None, ["red-inherited)"]), ("row R flipped", flip, [])):
+                hr.decide = _dec if table is None else (lambda f, s, table=table: _dec(f, s, table))
+                t = tick(prs=[pr_obj(79, H2), pr_obj(80, V)], runs_at={H2: [r_("tests", "failure"), r_("closures")],
+                         V: [r_("tests"), r_("closures", "failure")], H1: [r_("tests", "failure"), r_("closures")]},
+                         bodies={79: "## Red checks\n\ntests: x\n", 80: "## Red checks\n\nclosures: x\n"})
+                t.run(only=["PRS", "MAIN"])  # PRS runs before MAIN: the gathering reads run()'s own read of main's tip
+                t.one_pr("PRS", pr_obj(79, H2), None, t.required("PRS"))  # #79 again: the memo answers
+                nr = lambda n: sorted({x["text"].rsplit(" (cause: ", 1)[-1] for x in t.findings
+                                       if x["text"].startswith(f"#{n}: NOT REVIEWABLE")})
+                reads = [c for c in t._gh.calls if any(a.endswith("/commits/main") or f"commits/{H1}/" in a for a in c)]
+                reads += [c for c in t._git.calls if c == ["fetch", "-q", "origin", H2]]  # the gathering's own fetch
+                a_, f_ = check(f"part E one_pr reads head_ready's review answer: {label}", [
+                    (f"#79 NOT REVIEWABLE causes {want79}", nr(79) == want79),
+                    ("null: #80 NOT REVIEWABLE with cause red-introduced", nr(80) == ["red-introduced)"]),
+                    ("one commits/main read a pass; main's tip runs read once by the gathering, once by MAIN; #79 fetched "
+                     "and gathered once; the memo keyed (pull request, head), apart from _carries'", len(reads) == 4 and sorted(getattr(t, "_ready", {})) ==
+                     [(79, H2), (80, V)] and getattr(t, "_ready", None) is not getattr(t, "_carry_memo", None))])
                 total, failed = total + a_, failed + f_
         finally:
-            mt.Train.classify_at = _was_ca
+            hr.decide = _dec
         # Carry 2 (P436 residual a): GREEN on the board and in the throughput stall is classify_at's
         # reading over the required contexts, never the per-lane run_state alone: every lane at the
         # head concluded green while a required context has no run yet is WAIT, not GREEN.
         both = [run_obj("tests"), run_obj("closures")]
-        for label, runs, want in (("a required context with no run reads WAIT", [run_obj("tests")], "WAIT:closures"),
-                                  ("null: every required context green reads GREEN", both, "GREEN")):
+        for label, runs, want, unread in (("a required context with no run reads WAIT", [run_obj("tests")], "WAIT:closures", 0),
+                                          ("null: every required context green reads GREEN", both, "GREEN", 0),
+                                          ("part E, the gathering unread: classify's pending", [run_obj("tests")], "WAIT:closures", 1)):
             t = tick(prs=[pr_obj(78, H1)], runs_at={H1: runs})
+            if unread:  # a failed gathering falls to `_classify_reading`: WAIT names its pending, never its reds
+                t._train().readiness_facts = lambda *a, **k: (_ for _ in ()).throw(mt.Stop("head", "unread"))
             t.one_pr("PRS", pr_obj(78, H1), None, t.required("PRS"))
             got = [l["text"] for l in t.sections["PRS"] if l["text"].startswith("#78 [fix/78] ")]
             a_, f_ = check(f"carry 2 one_pr state line: {label}", [
@@ -4621,15 +4614,6 @@ def self_test() -> int:
                          refs=[("handoff-wip/82", "e" * 40)], cts={"e" * 40: 5})
         t_c, o_c = oboard2([(82, "BLOCKED", [], 0)], red={82: ["gate"]},
                            fired=f"{iso(NOW - timedelta(hours=9))} FIRED payload-fix-82-r5.json\n")
-        # carry 9 (P455): the red-unowned level reads merge_train's classify, not the gate conclusion
-        _was = mt.Train.classify_at
-        try:
-            mt.Train.classify_at = lambda self, h, runs, req: ("wait", ["gate"], [])
-            c9_wait = t_c._classify_red("a" * 40, [], ["gate"])
-            mt.Train.classify_at = lambda self, h, runs, req: ("red", [], ["gate"])
-            c9_red = t_c._classify_red("a" * 40, [], ["gate"])
-        finally:
-            mt.Train.classify_at = _was
         # P279: PARK lines after the last STARTED; P265 train bucket; card 8 re-cut
         pk = "STARTED train.sh pid 1 over #83\nPARK #83 preflight: policy\nTRAIN DONE\n"
         _, o_pk = oboard2([(83, "CLEAN", [f"Fix review: merge {h(83)}"], 5)], queue_v={83: h(83)}, train=pk)
@@ -4749,8 +4733,6 @@ def self_test() -> int:
              ("null: blocked at head for 1 h (inside the round) prints nothing", o_null == []),
             ("every open PR has exactly one bucket (count line sums to the PRs read)",
              bk.startswith("buckets: ") and sum(int(x.rsplit(" ", 1)[1]) for x in bk[9:].split(", ")) == 3),
-            ("carry 9: a deferral red classify reads WAIT is not red-unowned; a real RED still is (null control)",
-             c9_wait is False and c9_red is True),
             ("carry 6 arm (a): a payload-file FIRED line inside the window is a seat on it", o_a == []),
             ("carry 6 arm (b): handoff-wip moved inside the window is a seat on it", o_b == []),
             ("carry 6 null (c): neither, or a fire outside the window, is RED-UNOWNED",
@@ -5331,6 +5313,19 @@ def self_test() -> int:
         ], unsettled=(68, 69))
         otx = [l["text"] for l in owed]
         lvl = lambda n: [x for x in otx if x.startswith(("APPROVAL-OWED", "UNLEVELLED", "MERGE-READY")) and f"#{n} " in x]
+        # Part E level: the tick passes one_pr's merge-stage word beside the merge state. An UNSTABLE merge-verdicted
+        # head whose required red main's tip cannot class (unread) prints no MERGE-READY; null: green prints it.
+        for label, concl, want in (("a required red, main unread", "failure", False), ("null: green", "success", True)):
+            b81 = [pr_obj(81, h(81), ms="UNSTABLE")]
+            t = tick(prs=b81, runs_at={h(81): [run_obj("tests", conclusion=concl), run_obj("closures")]},
+                     gh_extra=[("commits/main", 1, "HTTP 502"), (("issues/81/comments?per_page=100",), 0,
+                                                                 json.dumps([vc(181, f"Fix review: merge {h(81)}")]))])
+            t.one_pr("PRS", b81[0], None, t.required("PRS"))
+            t._unsettled = {}  # the level's word decides, not one_pr's unsettled skip
+            t.verdict_levels("PRS", b81)
+            a_, f_ = check(f"part E level: {label}", [("MERGE-READY " + ("printed" if want else "absent"), want == any(
+                l["text"].startswith("MERGE-READY: #81 ") for l in t.sections.get("PRS", [])))])
+            total, failed = total + a_, failed + f_
         # P328: REVIEW STALLED, git only. {pr: minutes since the dispatch ref's tip}
         (tmp / "bus-st").mkdir()
         st_ages = {70: 100, 71: 30, 72: 100, 73: 100, 74: 100, 75: 100}
@@ -5984,6 +5979,8 @@ def self_test() -> int:
             ("all eight sections measured",
              set(rep["sections"]) == {"TRAIN", "PRS", "ETA", "WORKERS",
                                       "PLAN", "MAIN", "STATE", "REPLAN"}),
+            ("part E (e1): one read of main's tip a pass, MAIN reusing run()'s",
+             sum("repos/o/r/commits/main" in c for c in t._gh.calls) == 1),
         ])
         total, failed = total + a, failed + f
 
diff --git a/tools/audit/seat/pr_args.sh b/tools/audit/seat/pr_args.sh
index 6345725ec2..50bda54153 100644
--- a/tools/audit/seat/pr_args.sh
+++ b/tools/audit/seat/pr_args.sh
@@ -64,6 +64,18 @@ merge_main_with_drivers() { # <worktree> <ref> [git merge args]: install the cla
   ( cd "$w" && python3 tests/env_drift.py --install-merge-driver >/dev/null && python3 tools/merge/ledger_merge.py --install >/dev/null ) || return 1  # mut:mdinstall
   git -c user.name=tvofi -c user.email=70032254+tvofi@users.noreply.github.com -C "$w" merge --no-edit "$@" "$r"
 }
+PR_CONFLICT_RC=76  # a merge stopped on a conflict: neither BUSY (75) nor a refusal (1); cloud_relay.sh holds that update until its handoff, body or main moves
+merge_or_conflict() { # <worktree> <ref> <what> [git merge args]: merge_main_with_drivers; a merge stopped on conflicting paths prints
+  # `<PR_NAME>: CONFLICT main=<origin/main sha> merging <what>: <paths>` and exits PR_CONFLICT_RC, the merge left for the lock's
+  # holder to abort (pr_branch_lock's detach, P276); any other failure returns its status (errexit's stop)
+  local w=$1 r=$2 what=$3 rc=0 u; shift 3
+  merge_main_with_drivers "$w" "$r" "$@" || rc=$?
+  [ "$rc" != 0 ] || return 0
+  u=$(git -C "$w" diff --name-only --diff-filter=U 2>/dev/null | tr '\n' ' ')
+  [ -n "$u" ] || return "$rc"  # mut:conflictpaths
+  printf '%s: CONFLICT main=%s merging %s: %s\n' "${PR_NAME:-pr}" "$(git -C "$w" rev-parse -q --verify origin/main 2>/dev/null || echo unread)" "$what" "${u% }" >&2
+  exit "$PR_CONFLICT_RC"
+}
 pr_opened_by_run() { # <pr> <repo> <branch> <start epoch>: 0 for a PR this run opened (head ref, origin repo, App author, created since the start); else says why
   local why
   why=$(gh pr view "$1" -R "$2" --json headRefName,headRepository,headRepositoryOwner,author,createdAt 2>/dev/null | python3 -c '
@@ -1680,9 +1692,9 @@ STUBF
   rm -f "$wsd/dirty"; printf 'main side\n' > "$o/v" && git -C "$o" add v && git -C "$o" commit -q -m "main: v conflicts"
   for g in CLEAN msfail; do
     [ "$g" = CLEAN ] || touch "$wsd/msfail"; upd - -
-    [ "$(cat "$t/rc")" = 1 ] && grep -q "update_pr: STOPPED: .* merge --no-edit " "$t/out" \
+    [ "$(cat "$t/rc")" = 76 ] && grep -q "^update_pr: CONFLICT main=$(git -C "$o" rev-parse main) merging origin/main: v$" "$t/out" \
       && [ "$(pushes)" = 3 ] && [ "$(bpcalls)" = 4 ] && [ "$(cat "$t/vbefore")" = "$(cat "$t/vafter")" ]
-    ck "update_pr: main conflicting with the head while gh answers ${g/msfail/an error} is merged: the run stops, patching and pushing nothing" $?
+    ck "update_pr: main conflicting with the head while gh answers ${g/msfail/an error} is merged: the run stops CONFLICT (76) naming main and the path, patching and pushing nothing (was: STOPPED, 1)" $?
   done
   rm -f "$wsd/msfail"; git -C "$o" reset -q --hard HEAD~1
   printf '#!/bin/sh\n[ -e "%s/gh.fail" ] && { echo "HTTP 403" >&2; exit 1; }\ncase "$*" in *--head*) echo 5 ;; "pr list"*) cat "%s/prs.json" ;; "pr view"*) echo "a title" ;; "pr edit"*|"pr ready"*) exit 0 ;; *) exit 99 ;; esac\n' "$t" "$t" > "$t/bin/gh"
@@ -2067,6 +2079,27 @@ STUB
       && printf '#!/bin/bash\necho "$*" > "%s/argv"; exit 1\n' "$t" > "$o/tools/pr/app_push.sh" \
       && git -C "$o" add tools/pr/app_push.sh && git -C "$o" commit -q -m stub && git -C "$o" checkout -q main && touch "$t/fixw"
   fi
+  # R11-RELAY-UPDATE-CONFLICT: update_pr.sh's two merges exit 76 on conflicting paths, naming main and the paths, never 1
+  # (errexit's STOPPED, which the relay retried as any refusal). fix/cf and handoff/cf each rewrite `a` from base; main's
+  # row moves origin/main to a commit rewriting `a` too, for that row only.
+  if [ ! -e "$t/fixcf" ]; then
+    { git -C "$o" checkout -q -b handoff/cf "$base" && printf 'cf\n' > "$o/a" && git -C "$o" commit -qam cf \
+      && git -C "$o" checkout -q -b fix/cf "$base" && printf 'fx\n' > "$o/a" && git -C "$o" commit -qam fx \
+      && git -C "$o" checkout -q -b mainx "$base" && printf 'mx\n' > "$o/a" && git -C "$o" commit -qam mx \
+      && git -C "$o" checkout -q main && touch "$t/fixcf"; } >/dev/null 2>&1
+  fi
+  cfcode=$(git -C "$o" rev-parse handoff/cf); cfmain=$(git -C "$o" rev-parse main)
+  cfrun() { cp "$t/body.md" "$t/b.md"; HANDOFF_TOPIC=cf run "$1" update_pr.sh fix/cf "$2" "$t/b.md"; }
+  cfrun - "$cfcode"; [ "$(cat "$t/rc")" = 76 ] && grep -qxF "update_pr: CONFLICT main=$cfmain merging the authored code head $cfcode: a" "$t/out"
+  ck "update_pr: a code head conflicting with the branch exits 76, naming main and the path" $?
+  cfrun updcodeconflict "$cfcode"; [ "$(cat "$t/rc")" != 76 ]
+  ck "  mutant mut:updcodeconflict (its line deleted): no 76" $?
+  git -C "$o" update-ref refs/heads/main "$(git -C "$o" rev-parse mainx)"
+  cfrun - -; [ "$(cat "$t/rc")" = 76 ] && grep -qxF "update_pr: CONFLICT main=$(git -C "$o" rev-parse mainx) merging origin/main: a" "$t/out"
+  ck "update_pr: an origin/main conflicting with the branch exits 76, naming main and the path" $?
+  cfrun updconflict -; [ "$(cat "$t/rc")" != 76 ]
+  ck "  mutant mut:updconflict (its line deleted): no 76" $?
+  git -C "$o" update-ref refs/heads/main "$cfmain"; git -C "$m" update-ref refs/remotes/origin/main "$cfmain"
   rowrun() { # <mutant> <code-sha|->: update_pr.sh on fix/w; the stub's arguments in $t/argv
     rm -f "$t/argv"; cp "$t/body.md" "$t/b.md"; HANDOFF_TOPIC=x run "$1" update_pr.sh fix/w "$2" "$t/b.md"; }
   rowrun - -; [[ $(cat "$t/argv" 2>/dev/null) == "--row-only tvofi/heatpump_optimizer "* ]]
@@ -2188,6 +2221,26 @@ STUB
   ck "merge_main_with_drivers: a failing driver installer stops the merge, which does not run" $?
   ( . "$t/pa-mut.sh"; merge_main_with_drivers "$t/md" side -q ) >/dev/null 2>&1; [ "$(git -C "$t/md" rev-parse HEAD)" != "$mdhead" ]
   ck "  mutant mut:mdinstall (its line deleted): the merge runs with no driver installed" $?
+  # R11-RELAY-UPDATE-CONFLICT: a merge stopped on conflicting paths exits PR_CONFLICT_RC naming main and the paths, its merge
+  # aborted; a clean merge returns 0 (null control); a failure with no conflicting path (the installer) keeps its own status.
+  { throwaway_git_init "$t/mc" -q -b main && mkdir -p "$t/mc/tests" "$t/mc/tools/merge" && printf 'import sys\n' > "$t/mc/tests/env_drift.py" \
+    && cp "$t/mc/tests/env_drift.py" "$t/mc/tools/merge/ledger_merge.py" && printf 'a\n' > "$t/mc/f" && git -C "$t/mc" add -A && git -C "$t/mc" commit -qm base \
+    && git -C "$t/mc" checkout -q -b side && printf 's\n' > "$t/mc/f" && git -C "$t/mc" commit -qam side && git -C "$t/mc" checkout -q -b clean main \
+    && printf 'c\n' > "$t/mc/c" && git -C "$t/mc" add c && git -C "$t/mc" commit -qm clean && git -C "$t/mc" checkout -q main \
+    && printf 'm\n' > "$t/mc/f" && git -C "$t/mc" commit -qam main && git -C "$t/mc" update-ref refs/remotes/origin/main main; } >/dev/null 2>&1
+  mchead=$(git -C "$t/mc" rev-parse HEAD); grep -v '# mut:conflictpaths$' "$seat/pr_args.sh" > "$t/pa-mc.sh"
+  mco=$( ( . "$seat/pr_args.sh"; PR_NAME=update_pr; merge_or_conflict "$t/mc" side origin/main -q ) 2>&1 >/dev/null ); mcr=$?
+  [ "$mcr" = 76 ] && [ "$(printf '%s\n' "$mco" | tail -n 1)" = "update_pr: CONFLICT main=$mchead merging origin/main: f" ] \
+    && [ "$(git -C "$t/mc" rev-parse HEAD)" = "$mchead" ]
+  ck "merge_or_conflict: a conflicting merge exits 76 naming origin/main's sha and the path, the head unmoved" $?
+  git -C "$t/mc" merge --abort 2>/dev/null
+  ( . "$seat/pr_args.sh"; merge_or_conflict "$t/mc" clean origin/main -q ) >/dev/null 2>&1; [ $? = 0 ] && [ "$(git -C "$t/mc" rev-parse HEAD^2)" = "$(git -C "$t/mc" rev-parse clean)" ]
+  ck "  null control: a clean merge returns 0 and merges" $?
+  git -C "$t/mc" reset -q --hard "$mchead"; printf 'import sys\nsys.exit(1)\n' > "$t/mc/tests/env_drift.py"
+  ( . "$seat/pr_args.sh"; merge_or_conflict "$t/mc" side origin/main -q ) >/dev/null 2>&1; mcr=$?; [ "$mcr" != 0 ] && [ "$mcr" != 76 ]
+  ck "  a failure with no conflicting path (a failing driver installer) keeps its own status, never 76" $?
+  ( . "$t/pa-mc.sh"; merge_or_conflict "$t/mc" side origin/main -q ) >/dev/null 2>&1; [ $? = 76 ]
+  ck "  mutant mut:conflictpaths (its line deleted): the installer's failure reads as a conflict" $?
   # R10-TRAIN-MERGE-LOOP-2: the recarry's fetch rides git's transient stderr out on gh_read.py's rule;
   # unretried, one 502 printed MERGE CONFLICT and the train stopped on a merge that was clean.
   printf '%s\n' "fatal: unable to access 'https://github.com/o/r/': The requested URL returned error: 502" > "$t/rmgitfail"
diff --git a/tools/audit/seat/proof_watch.py b/tools/audit/seat/proof_watch.py
index c65dce5056..710dc6f8ac 100644
--- a/tools/audit/seat/proof_watch.py
+++ b/tools/audit/seat/proof_watch.py
@@ -232,7 +232,12 @@ class Watcher:
         """merge_train's Train over this watch's runner: its readers, never copies."""
         return _train().Train(self.repo, state=self.state, mandate=None,
                               role="proof-watch", ignore=(), min_runs=0,
-                              run=self.run, sleep=self.sleep, log=self.say, wall=self.wall)
+                              run=self._train_run, sleep=self.sleep, log=self.say, wall=self.wall)
+
+    def _train_run(self, argv: list[str], cwd: Path | None = None, stdin: str | None = None) -> tuple[int, str]:
+        """This watch's runner under the Train's signature (`Train.out` passes stdin);
+        the watch feeds no command input, so a stdin is refused, never dropped."""
+        return (1, "proof_watch: no command input") if stdin is not None else self.run(argv, cwd)
 
     def required_names(self) -> list[str]:
         """The ruleset's required contexts, through merge_train's own reader."""
@@ -244,11 +249,19 @@ class Watcher:
             raise Abort(f"required contexts unreadable, no merge is judged "
                         f"against a guessed list: {e.step}: {e.why}") from e
 
-    def required_state(self) -> tuple[list[str], list[str]]:
-        # A red gate that is an edit run's deferral, while gate.py's `busy`
-        # names a code run at the head, is pending (merge_train.classify_at).
-        _, pending, red = self.train().classify_at(self.sha, self.check_runs(), self.required_names())
-        return red, pending
+    def required_state(self, live: str):
+        """The merge stage's answer at the pinned head (R11-INSTR-head-readiness part E):
+        `Train.readiness` over this watch's runs, the ruleset's list and <live>, the head
+        this poll read, so head_ready's table decides red and pending (a deferral red
+        beside a busy code run is pending there, merge_train.classify_at). The merge
+        state is this watch's own `mergeable` read, after the green."""
+        merge_train = _train()
+        try:
+            return self.train().readiness(self.sha, self.pr, "merge", runs=self.check_runs(),
+                                          req=self.required_names(), row={"headRefOid": live})[0]
+        except merge_train.Stop as e:
+            raise Abort(f"the merge stage is unreadable at {self.sha[:12]}: {e.step}: {e.why}; "
+                        f"nothing merged") from e
 
     # -- the verdict -------------------------------------------------------
 
@@ -367,11 +380,12 @@ class Watcher:
                 if conc != "success":
                     raise Abort(f"named check '{self.check}' did not succeed at "
                                 f"{self.sha[:12]}: conclusion {conc}; nothing merged")
-                red, pending = self.required_state()
-                if red:
-                    raise Abort(f"REQUIRED RED at {self.sha[:12]}: {', '.join(red)}; "
+                ans = self.required_state(live)
+                if ans.answer == "not-ready":
+                    reds = ", ".join(f"{n}={c}" for n, c in sorted(ans.reds.items())) or "none"
+                    raise Abort(f"REQUIRED RED at {self.sha[:12]}: {reds} (cause: {ans.cause}); "
                                 f"nothing merged")
-                if not pending:
+                if ans.answer == "ready":
                     break
             if self.clock() - start > deadline:
                 raise Abort(f"BUDGET EXCEEDED after {self.budget_h}h: '{self.check}' "
@@ -507,6 +521,7 @@ def self_test() -> int:
             self.required = "gate"
             self.ci_runs: list[dict] = []  # the head's ci.yml runs (merge_train's deferral read)
             self.mergeable = "MERGEABLE"
+            self.main_sha, self.main_checks = "", []  # main's tip and its runs (the merge stage's class read)
             self.now = [0.0]
             self.epoch = 0.0  # the wall clock's origin; now[0] advances it
             self.evidence = self.root / "evidence"
@@ -534,6 +549,10 @@ def self_test() -> int:
                 return gh_read.fake_ruleset(argv, "23698884", self.required)
             if any("actions/workflows/ci.yml/runs" in a for a in argv):
                 return 0, "".join(json.dumps(r) + "\n" for r in self.ci_runs)
+            if f"repos/{REPO}/commits/main" in argv:
+                return (0, self.main_sha + "\n") if self.main_sha else (9, "stub: main's tip unread\n")
+            if self.main_sha and any(f"commits/{self.main_sha}/check-runs" in a for a in argv):
+                return 0, "".join(json.dumps(c) + "\n" for c in self.main_checks)
             if any(a.startswith("repos/") and "/check-runs" in a for a in argv):
                 return 0, "".join(json.dumps(c) + "\n" for c in self.checks)
             if "mergeable" in argv:
@@ -688,6 +707,42 @@ def self_test() -> int:
         st("REQUIRED RED" in str(e) and "gate" in str(e), True, "(g) the red context is named")
         st(f.merge_calls, [], "(g) no merge on red")
 
+    # (g5) R11-INSTR-head-readiness part E: the watch's required reading is the merge stage's
+    # answer (head_ready's table through Train.readiness), not a classify of its own. A required
+    # red also red at main's tip aborts under today's table and merges under a copy of the table
+    # that admits an inherited red at merge; null: the same red only at the head (introduced)
+    # aborts under both, naming its cause.
+    import head_ready as hr
+    _dec = hr.decide
+    admit = tuple((c, {**cells, "merge": (hr.READY, None)}) if c in ("inherited-named", "inherited")
+                  else (c, cells) for c, cells in hr.TABLE)
+    try:
+        for what, at_main, table, cause in (("inherited, today's table", "failure", None, "red-inherited"),
+                                            ("inherited, the merge cell admitted", "failure", admit, None),
+                                            ("null: introduced, today's table", "success", None, "red-introduced"),
+                                            ("null: introduced, the merge cell admitted", "success", admit,
+                                             "red-introduced")):
+            hr.decide = _dec if table is None else (lambda fa, sg, table=table: _dec(fa, sg, table))
+            f = Fixture(); cases.append(f); f.set_verdict()
+            f.checks.append({"name": "gate", "status": "completed", "conclusion": "failure",
+                             "started_at": "2026-10-12T00:02:00Z", "check_suite": {"id": 2}})
+            f.main_sha = "d" * 40
+            f.main_checks = [{"name": "gate", "status": "completed", "conclusion": at_main,
+                              "started_at": "2026-10-11T00:00:00Z", "check_suite": {"id": 3}}]
+            try:
+                f.watcher(out=[]).watch()
+                got = "merged"
+            except Abort as e:
+                got = str(e)
+            st(("REQUIRED RED" in got and f"gate={cause[4:]}" in got and f"cause: {cause}" in got) if cause
+               else got == "merged", True, f"(g5) part E {what}: " + (f"aborts, cause {cause}" if cause else "merges"))
+    finally:
+        hr.decide = _dec
+
+    f = Fixture(); cases.append(f)
+    st(f.watcher()._train_run(["gh", "api", "x"], stdin="body")[0], 1,
+       "(g5) the Train's runner refuses command input the watch never feeds, never dropping it")
+
     # (g2) A5: an OLDER red gate suite beside a newer green one is red too --
     # GitHub refuses the merge while any suite's gate is red (#2009) -- and a
     # RATE-LIMITED gate (a failed job) is never a pass.
diff --git a/tools/audit/seat/update_pr.sh b/tools/audit/seat/update_pr.sh
index 9b64966c59..f335de5545 100755
--- a/tools/audit/seat/update_pr.sh
+++ b/tools/audit/seat/update_pr.sh
@@ -31,6 +31,9 @@
 # (pass it as the code sha); HPO_UPDATE_BODY_ONLY=1 (the relay's) refuses any run that would move the
 # head, pushing nothing. pr-contract re-runs on the `edited` event. HPO_BODY_PATCH replaces
 # body_patch.sh (the self-test's stub).
+# CONFLICT (R11-RELAY-UPDATE-CONFLICT): a merge of the code head or of origin/main stopped on conflicting paths is
+# aborted and exits 76 (pr_args.sh's merge_or_conflict, PR_CONFLICT_RC), printing `update_pr: CONFLICT main=<sha>
+# merging <what>: <paths>`: a fixer's reconcile, which cloud_relay.sh does not rerun until the handoff, its body or main moves.
 # --self-test runs delivery_row.sh's self-test, then pr_args.sh's, under pr_args.sh's self-test bound.
 . "$(dirname -- "$0")/delivery_row.sh"; . "$(dirname -- "$0")/pr_args.sh"
 [ "${1:-}" = --self-test ] && { [ -n "${PR_BOUND:-}" ] || pr_bounded update_pr bash "$0" --self-test  # pr_args.sh's bound
@@ -86,7 +89,7 @@ N=${PR_N:-$(gh pr list -R $R --head "$BR" --state open --json number -q '.[0].nu
 [ -n "$N" ] || { echo "no open pull request at $BR, so no row to check"; exit 1; }
 pr_not_merged "$N" $R
 NOTE=""
-if [ "$C" != "-" ]; then merge_main_with_drivers . $C -q; NOTE="merges the authored code head \`$C\`"; fi
+if [ "$C" != "-" ]; then merge_or_conflict . $C "the authored code head $C" -q; NOTE="merges the authored code head \`$C\`"; fi  # mut:updcodeconflict
 OLD=$(git rev-parse HEAD)
 # Ruling R4 (Lean flow K12): origin/main is merged only when the pull request is DIRTY or the merge
 # would conflict; a clean head is not moved to absorb main (fixer.md step 6, orchestrator.md section 6). An
@@ -95,7 +98,7 @@ ST=$(gh pr view "$N" -R $R --json mergeStateStatus -q .mergeStateStatus 2>/dev/n
 MAIN=""
 git merge-tree --write-tree origin/main HEAD >/dev/null 2>&1 || MAIN=1
 [ "$ST" != DIRTY ] || MAIN=1
-[ -z "$MAIN" ] || merge_main_with_drivers . origin/main -q
+[ -z "$MAIN" ] || merge_or_conflict . origin/main origin/main -q  # mut:updconflict
 # Keys taken at the code sha, or at the previous head when none was given, re-keyed where the merges
 # only shifted their lines (ci_predict.py --rekey-body; open_pr.sh's why).
 python3 "$PRT/ci_predict.py" --rekey-body "$B" --from "$([ "$C" = - ] && echo "$OLD" || echo "$C")" || echo "update_pr: the unpinned-site re-key did not run; prepr reads the body as written" >&2
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 984ef0b7cd..1d81c1bf2a 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -8613,6 +8613,7 @@
     "tools/audit/machinery_ratchet.py",
     "tools/audit/seat/ci_priority.py",
     "tools/audit/seat/gh_read.py",
+    "tools/audit/seat/head_ready.py",
     "tools/audit/seat/ledger.py",
     "tools/audit/seat/merge_train.py",
     "tools/audit/seat/open_driver.py",
@@ -11922,12 +11923,14 @@
    "run_sha": "015c72cf518e118b335fc365aae0b198358f3c7e7ff14d3f4ceeef2d07f01271",
    "files": [
     "tools/audit/seat/gh_read.py",
+    "tools/audit/seat/head_ready.py",
     "tools/audit/seat/merge_train.py",
     "tools/audit/seat/proof_watch.py",
     "tools/ci/gate.py",
     "tools/ci/ghapi.py",
     "tools/ci/prelude.py",
-    "tools/ci/shards.py"
+    "tools/ci/shards.py",
+    "tools/policy/fixtures/required-contexts.json"
    ],
    "probes": [
     ".",
diff --git a/tools/pr/ci_predict.py b/tools/pr/ci_predict.py
index 5cf860ac5c..c2d140bea8 100644
--- a/tools/pr/ci_predict.py
+++ b/tools/pr/ci_predict.py
@@ -131,6 +131,14 @@ def imported_paths(src: str, path: str, tracked: set[str]) -> set[str]:
     except SyntaxError:
         return set()
     here = Path(path).parent
+    # A script run directly has its own directory on sys.path, and a tool puts
+    # its own there before a bare-name sibling import (roster_sync.py's
+    # `import topic_grammar`, #3345): a root, searched after SEARCH so no edge
+    # SEARCH resolves moves. A package's directory is on no sys.path: its
+    # `from datetime import` is the standard library's, not its datetime.py.
+    own = "" if str(here) == "." else str(here)
+    pkg = f"{own}/__init__.py" if own else "__init__.py"
+    search = SEARCH if own in SEARCH or pkg in tracked else (*SEARCH, own)
     found: set[str] = set()
 
     def resolve(parts: list[str], roots) -> None:
@@ -144,7 +152,7 @@ def imported_paths(src: str, path: str, tracked: set[str]) -> set[str]:
     for node in ast.walk(tree):
         if isinstance(node, ast.Import):
             for a in node.names:
-                resolve(a.name.split("."), SEARCH)
+                resolve(a.name.split("."), search)
         elif isinstance(node, ast.ImportFrom):
             if node.level:
                 pkg = here
@@ -157,9 +165,9 @@ def imported_paths(src: str, path: str, tracked: set[str]) -> set[str]:
                     resolve([a.name], roots)
             elif node.module:
                 parts = node.module.split(".")
-                resolve(parts, SEARCH)
+                resolve(parts, search)
                 for a in node.names:
-                    resolve(parts + [a.name], SEARCH)
+                    resolve(parts + [a.name], search)
     found.discard(path)
     return found
 
@@ -184,16 +192,16 @@ def top_imports(src: str, path: str, tracked: set[str]) -> set[str]:
     return imported_paths(ast.unparse(top), path, tracked)
 
 
-def under_scoped(root, base, changed, tracked, closures, inert_reads, closure,
-                 pairs=None, scripts=None):
-    """New import edges from a file a closure lists to a file it does not.
+def executed_new_imports(root, base, changed, tracked, closures):
+    """(script, b, a): each file `b` a top-level import edge the diff ADDS to
+    a changed file `a` reaches, for each script whose closure executes `a`.
 
-    Only edges this diff ADDS: an edge already present at the base and still
+    Only edges this diff adds: an edge already present at the base and still
     absent from a recorded closure is a lazy import the recording never
     executed, which the committed table already reflects. A new edge's target
     is followed through ITS top-level imports, which importing it executes.
     """
-    hits: dict[tuple[str, str], tuple[set[str], set[str]]] = {}
+    out = []
     for a in sorted(changed):
         if not a.endswith(".py") or a not in tracked:
             continue
@@ -226,29 +234,45 @@ def under_scoped(root, base, changed, tracked, closures, inert_reads, closure,
             continue
         for script, files in closures.items():
             listed = set(files)
-            if a not in listed or not ran <= listed:
-                continue
-            for b in sorted(reach):
-                if b.startswith("tests/hastub/"):
-                    # The stub is every importer's, already listed by any
-                    # script that imports the package; a reader that lists
-                    # the package as text and not the stub executes neither.
-                    continue
-                if closure.is_inert(b):
-                    if b in set(inert_reads.get(script, [])):
-                        continue
-                    kind = "INERT READS"
-                    if pairs is not None:
-                        pairs.add((script, b))
-                elif b not in listed:
-                    kind = "UNDER-SCOPED"
-                    if scripts is not None:
-                        scripts.add(script)
-                else:
-                    continue
-                scripts, froms = hits.setdefault((kind, b), (set(), set()))
-                scripts.add(script)
-                froms.add(a)
+            if a in listed and ran <= listed:
+                # The stub is every importer's, already listed by any script
+                # that imports the package; a reader that lists the package as
+                # text and not the stub executes neither.
+                out += [(script, b, a) for b in sorted(reach) if not b.startswith("tests/hastub/")]
+    return out
+
+
+def inert_imports(root, base, changed, tracked, closures, closure) -> set:
+    """The (script, INERT file) pairs `executed_new_imports` reaches."""
+    return {(s, b) for s, b, _ in executed_new_imports(root, base, changed, tracked, closures)
+            if closure.is_inert(b)}
+
+
+def under_scoped(root, base, changed, tracked, closures, inert_reads, closure,
+                 pairs=None, scripts=None):
+    """New import edges from a file a closure executes to a file it does not list.
+
+    An INERT target is UNDER-SCOPED INERT, never INERT READS: the import runs
+    in the recording's process, so `sys.modules` files the module in the
+    closure, where CI's `check` names it UNDER-SCOPED and closures-autofix
+    refuses the merge as INERT and read (#357; #3345's topic_grammar.py, job
+    128825445404). It is no `--apply-inert` pair. A child process's read of an
+    INERT file is `inert_siblings`' and the SELF-TEST READS arm's. `inert_reads`
+    is unread: an INERT file listed there is still missing from the closure.
+    """
+    hits: dict[tuple[str, str], tuple[set[str], set[str]]] = {}
+    for script, b, a in executed_new_imports(root, base, changed, tracked, closures):
+        if closure.is_inert(b):
+            kind = "UNDER-SCOPED INERT"
+        elif b not in set(closures[script]):
+            kind = "UNDER-SCOPED"
+        else:
+            continue
+        if scripts is not None:
+            scripts.add(script)
+        sc, fr = hits.setdefault((kind, b), (set(), set()))
+        sc.add(script)
+        fr.add(a)
     return [("closures", f"{kind} {b}: read by {len(sc)} script(s) whose "
              f"closure omits it ({', '.join(sorted(sc)[:3])}"
              f"{', ...' if len(sc) > 3 else ''}), a new import from "
@@ -256,7 +280,7 @@ def under_scoped(root, base, changed, tracked, closures, inert_reads, closure,
             for (kind, b), (sc, fr) in sorted(hits.items())]
 
 
-def inert_siblings(changed, inert_reads, closure, pairs=None):
+def inert_siblings(changed, inert_reads, closure, pairs=None, imported=frozenset()):
     """A new INERT file beside files a script's INERT-read list names.
 
     A script that reads a directory by glob (`harness_headers.py` over
@@ -264,7 +288,8 @@ def inert_siblings(changed, inert_reads, closure, pairs=None):
     `inert_reads` lists them one by one, so a new sibling it does not list is
     CI's `INERT READS UNDER-APPROXIMATED`. Keyed on directory and suffix: three
     listed siblings of the same suffix, so the one file `entities.py` names
-    in `tools/audit/seat/` is not mistaken for a glob. A sibling counts only
+    in `tools/audit/seat/` is not mistaken for a glob. A pair in `imported`
+    (`inert_imports`) is the import arm's UNDER-SCOPED INERT, not a glob's read. A sibling counts only
     while it is INERT: a glob files nothing else under `inert_reads`, and an
     entry whose file later left the list stays listed -- `entities.py`'s five
     in `tools/audit/seat/` (R10-CI-LAYOUT-P1: CI's FULL closures run was green
@@ -276,7 +301,7 @@ def inert_siblings(changed, inert_reads, closure, pairs=None):
             continue
         d, suf = str(Path(f).parent), Path(f).suffix
         for script, files in inert_reads.items():
-            if f in files:
+            if f in files or (script, f) in imported:
                 continue
             sib = [g for g in files if str(Path(g).parent) == d and Path(g).suffix == suf
                    and closure.is_inert(g)]
@@ -1489,7 +1514,9 @@ def predict(root: Path, base_ref: str, pairs: set | None = None,
         ("no-recording", lambda: no_recording(root, base, changed, closure)),
         ("under-scoped", lambda: under_scoped(root, base, changed, tracked, closures,
                                               inert_reads, closure, pairs, scripts)),
-        ("inert-siblings", lambda: inert_siblings(changed, inert_reads, closure, pairs)),
+        ("inert-siblings", lambda: inert_siblings(
+            changed, inert_reads, closure, pairs,
+            inert_imports(root, base, changed, tracked, closures, closure))),
         ("left-inert", lambda: left_inert(changed, closures, inert_reads, closure, scripts)),
         ("mutation", lambda: unpinned(base)),
         ("self-test-reads", lambda: self_test_reads(root, changed, closures, inert_reads,
@@ -1546,6 +1573,10 @@ def repairs(root: Path, preds, scripts: set) -> list[str]:
                    f"(CI's last recordings of the {len(scripts)} took {secs:.0f} s in all)"
                    + ("; that many is the orchestrator's to record on Linux, asked for before the handoff"
                       if many else ""))
+    if any(j == "closures" and l.startswith("UNDER-SCOPED INERT") for j, l in preds):
+        out.append("an UNDER-SCOPED INERT module is one a closure's process imports, so `--apply-inert` "
+                   "cannot clear it: it leaves INERT through INERT_EXCEPT in tests/closure.py and joins "
+                   "the closure by the --single above, the route #3345's topic_grammar.py took")
     if any(j == "closures" and l.startswith("SELF-TEST READS INERT") for j, l in preds):
         out.append("a SELF-TEST READS INERT file is one the host really records, so `--apply-inert` "
                    "cannot clear it: it leaves INERT through INERT_EXCEPT in tests/closure.py and "
@@ -1837,27 +1868,37 @@ def mutant_self_test(root: Path) -> int:
 
 
 def null_control_self_test(root: Path) -> int:
-    """`null_control_preds` over a comment-free pool, a commented one and a mix."""
+    """`null_control_preds` over a comment-free pool, a commented one and a mix.
+
+    Both files are planted under a scratch `mutation_table.ROOT`: a production
+    module named here is a fixture any edit adding a comment to it breaks, as
+    #4108's flow_meter.py did, though the predicate never changed.
+    """
+    import tempfile
     sys.path[:0] = [str(root / "tests"), str(root / "tests" / "hastub")]
     import mutation_table as m
-    base = "custom_components/heatpump_optimizer"
-    bare, commented = f"{base}/flow_meter.py", f"{base}/button.py"
+    bare, commented = "pool/bare.py", "pool/commented.py"
     bad = 0
-    for label, files, want in (
-            ("a pool of only a comment-free file is predicted red", [bare], 1),
-            ("null control: a pool holding a commented file predicts nothing", [commented], 0),
-            ("a mixed pool still has a null control", [bare, commented], 0),
-            ("an empty pool predicts nothing", [], 0)):
-        got = len(null_control_preds(m, files))
-        print(f"  {'ok  ' if got == want else 'FAIL'} {label}")
-        bad += got != want
-    # The real path: predict(only="mutation") over a diff adding one unpinned
-    # site, so `unpinned()`'s call site and `is_red` are driven, not only the
-    # predicate (review of #3042 round 1: both survived). Only site discovery
-    # is stubbed; `null_for` reads the real file.
-    keep = {n: getattr(m, n) for n in ("load_budgets", "inventory", "unpinned_sites",
+    keep = {n: getattr(m, n) for n in ("ROOT", "load_budgets", "inventory", "unpinned_sites",
             "completeness_problems", "base_unpinned_sites", "added_unpinned", "diff_sides")}
+    scratch = tempfile.TemporaryDirectory()
     try:
+        m.ROOT = Path(scratch.name)
+        (m.ROOT / "pool").mkdir()
+        (m.ROOT / bare).write_text("x = 1\n")
+        (m.ROOT / commented).write_text("# a whole-line comment\nx = 1\n")
+        for label, files, want in (
+                ("a pool of only a comment-free file is predicted red", [bare], 1),
+                ("null control: a pool holding a commented file predicts nothing", [commented], 0),
+                ("a mixed pool still has a null control", [bare, commented], 0),
+                ("an empty pool predicts nothing", [], 0)):
+            got = len(null_control_preds(m, files))
+            print(f"  {'ok  ' if got == want else 'FAIL'} {label}")
+            bad += got != want
+        # The real path: predict(only="mutation") over a diff adding one unpinned
+        # site, so `unpinned()`'s call site and `is_red` are driven, not only the
+        # predicate (review of #3042 round 1: both survived). Only site discovery
+        # is stubbed; `null_for` reads the planted file.
         for label, f, want in (
                 ("an unpinned site in a comment-free file is refused, rc=1", bare, 1),
                 ("null control: the same site in a commented file is no refusal, rc=0", commented, 0)):
@@ -1875,6 +1916,7 @@ def null_control_self_test(root: Path) -> int:
     finally:
         for n, v in keep.items():
             setattr(m, n, v)
+        scratch.cleanup()
     return bad
 
 
@@ -1910,6 +1952,7 @@ def self_test() -> int:
     bad += gated_arms_self_test()
     bad += roundref_self_test(root)
     bad += stackbase_self_test(root)
+    bad += import_arm_self_test()
     gate = root / "tools" / "ci" / "gate.py"
     if gate.exists():
         sys.path.insert(0, str(root / "tools" / "ci"))
@@ -1924,6 +1967,107 @@ def self_test() -> int:
     return 1 if bad else 0
 
 
+def import_arm_self_test() -> int:
+    """`under_scoped` and `inert_siblings` over a throwaway repository: an
+    INERT module newly imported, by bare name from its own directory, by a
+    file a closure executes (#3345's `import topic_grammar` from roster_sync.py,
+    loaded in process by tests/entities.py; and the `from m import n` and
+    `from d import m` spellings) is UNDER-SCOPED INERT and never an
+    `--apply-inert` pair, under either arm (fail-before: unresolved, the
+    sibling arm read it INERT READS); a new INERT sibling nothing imports
+    stays INERT READS and paired (null control), as does a non-INERT target's
+    UNDER-SCOPED (the arm's prior shape)."""
+    import shutil
+    import tempfile
+    from types import SimpleNamespace
+    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tests"))
+    try:
+        from throwaway_git import throwaway_git_init
+    finally:
+        sys.path.pop(0)
+    tmp = Path(tempfile.mkdtemp(prefix="hpo-ci-predict-import-"))
+    stub = SimpleNamespace(is_inert=lambda f: f.startswith("seat/") and f != "seat/host.py")
+    bad = 0
+
+    def check(label, ok):
+        nonlocal bad
+        print(f"  {'ok  ' if ok else 'FAIL'} {label}")
+        bad += not ok
+    try:
+        env = throwaway_git_init(tmp, "-q", "-b", "main")
+
+        def g(*a):
+            return subprocess.run(("git",) + a, cwd=tmp, env=env, capture_output=True, text=True,
+                                  check=True).stdout.strip()
+        (tmp / "seat").mkdir()
+        (tmp / "tests").mkdir()
+        (tmp / "tests" / "s.py").write_text("import importlib.util\n")
+        (tmp / "seat" / "dep.py").write_text("X = 1\n")
+        (tmp / "seat" / "host.py").write_text("import sys\nimport dep\n")
+        for i in range(3):
+            (tmp / "seat" / f"sib{i}.py").write_text("")
+        g("add", "-A")
+        g("commit", "-qm", "base")
+        base = g("rev-parse", "HEAD")
+        (tmp / "seat" / "host.py").write_text("import sys\nimport dep\nimport grammar\n"
+                                              "from spelled import X\nfrom sub import leaf\n")
+        (tmp / "seat" / "grammar.py").write_text("import nested\n")
+        (tmp / "seat" / "nested.py").write_text("")
+        (tmp / "seat" / "spelled.py").write_text("X = 1\n")
+        (tmp / "seat" / "sub").mkdir()
+        (tmp / "seat" / "sub" / "leaf.py").write_text("")
+        (tmp / "seat" / "loose.py").write_text("")
+        g("add", "-A")
+        g("commit", "-qm", "head")
+        tracked = set(g("ls-files").split())
+        changed = set(g("diff", "--no-renames", "--name-only", f"{base}...HEAD").split())
+        closures = {"tests/s.py": ["seat/dep.py", "seat/host.py", "tests/s.py"]}
+        inert_reads = {"tests/s.py": [f"seat/sib{i}.py" for i in range(3)]}
+        pairs, scripts = set(), set()
+        us = under_scoped(tmp, base, changed, tracked, closures, inert_reads, stub, pairs, scripts)
+        sib = inert_siblings(changed, inert_reads, stub, pairs,
+                             imported=inert_imports(tmp, base, changed, tracked, closures, stub))
+        lines = [ln for _, ln in us + sib]
+        for f in ("seat/grammar.py", "seat/nested.py", "seat/spelled.py", "seat/sub/leaf.py"):
+            check(f"a bare-name import executed in process makes {f} UNDER-SCOPED INERT (fail-before)",
+                  f"UNDER-SCOPED INERT {f}: read by 1 script(s) whose closure omits it (tests/s.py), "
+                  "a new import from seat/host.py" in lines)
+            check(f"and neither arm reads {f} as INERT READS or pairs it for --apply-inert",
+                  not any(ln.startswith("INERT READS") and f in ln for ln in lines)
+                  and ("tests/s.py", f) not in pairs)
+        check("the executing script is named for its --single re-record", scripts == {"tests/s.py"})
+        fix = "an UNDER-SCOPED INERT module is one a closure's process imports, so `--apply-inert` cannot"
+        check("its repair line names INERT_EXCEPT, not --apply-inert",
+              any(ln.startswith(fix) and "INERT_EXCEPT" in ln for ln in repairs(tmp, us + sib, set())))
+        check("null control: no UNDER-SCOPED INERT line, no such repair line",
+              not any(ln.startswith(fix) for ln in repairs(tmp, sib, set())))
+        check("null control: a new INERT sibling nothing imports stays INERT READS and paired",
+              any(ln.startswith("INERT READS tests/s.py: seat/loose.py") for ln in lines)
+              and ("tests/s.py", "seat/loose.py") in pairs)
+        stub.is_inert = lambda f: False
+        pairs = set()
+        us = under_scoped(tmp, base, changed, tracked, closures, {}, stub, pairs, set())
+        check("null control: the same edge to a non-INERT target is plain UNDER-SCOPED, unpaired",
+              any(ln.startswith("UNDER-SCOPED seat/grammar.py: ") for _, ln in us) and not pairs)
+        # The own-directory root's two guards: a package directory is on no
+        # sys.path, and SEARCH is searched before the own directory.
+        pkg = {"pkg/__init__.py", "pkg/datetime.py", "pkg/m.py"}
+        check("a package's `from datetime import x` draws no edge to its own datetime.py",
+              imported_paths("from datetime import x\n", "pkg/m.py", pkg) == set())
+        check("null control: the same directory with no __init__.py is a script's own root",
+              imported_paths("from datetime import x\n", "pkg/m.py", pkg - {"pkg/__init__.py"})
+              == {"pkg/datetime.py"})
+        both = {"tools/x/s.py", "tools/x/helper.py", "tests/helper.py"}
+        check("a name both a SEARCH root and the own directory resolve takes the SEARCH root's",
+              imported_paths("import helper\n", "tools/x/s.py", both) == {"tests/helper.py"})
+        check("null control: with no SEARCH candidate the own directory resolves it",
+              imported_paths("import helper\n", "tools/x/s.py", both - {"tests/helper.py"})
+              == {"tools/x/helper.py"})
+    finally:
+        shutil.rmtree(tmp, ignore_errors=True)
+    return bad
+
+
 def gated_arms_self_test() -> int:
     """`run_arms`, `predict`'s loop, over a stub per arm that records it ran: a
     default call (body_push.sh's seconds budget) runs no gated arm, `precheck`'s
diff --git a/tools/pr/prepr.sh b/tools/pr/prepr.sh
index aaee8c1062..4e884ae846 100755
--- a/tools/pr/prepr.sh
+++ b/tools/pr/prepr.sh
@@ -748,16 +748,19 @@ unpinned_line() { # body, site-key file; rc 0 disposed, 1 refused, 3 none owed
 # on "check `mutation` is red and `## Red checks` does not name it", a median
 # 49 min each. The red is derived exactly, so it is written, not asked for:
 # one line, only when a site is listed and the section lacks the name
-# (policy_lint's own test, a substring). Nothing else is ever written.
+# (policy_lint's own test, a substring). The line names the check's full
+# name, `tests / mutation`: pr-contract matches the red it reads in the head's
+# history by that name, so a bare `mutation` passes prepr and is refused there
+# (#4116 at e80285823c). Nothing else is ever written.
 fill_red() { # body file, site-key file, head sha; rc 0 wrote the line, 3 nothing written, 1 failed
   local n sec t
   n=$(grep -c . "$2" 2>/dev/null); n=${n:-0}
   [ "$n" -gt 0 ] || { echo "the diff adds no unpinned mutation site; nothing written"; return 3; }
   grep -q '^## Red checks[[:space:]]*$' "$1" || { echo "no \`## Red checks\` section; nothing written"; return 3; }
   sec=$(awk '/^## /{on=($0 ~ /^## Red checks[[:space:]]*$/); next} on' "$1")
-  case "$sec" in *mutation*) echo "\`## Red checks\` already names mutation; nothing written"; return 3 ;; esac
+  case "$sec" in *'tests / mutation'*) echo "\`## Red checks\` already names tests / mutation; nothing written"; return 3 ;; esac
   t=$(mktemp)
-  awk -v L="- \`mutation\` at ${3:0:12}: red by construction on the $n site(s) under \`## Unpinned sites\`; mutation-autofix pins killed sites after the push." '
+  awk -v L="- \`tests / mutation\` at ${3:0:12}: red by construction on the $n site(s) under \`## Unpinned sites\`; mutation-autofix pins killed sites after the push." '
     function out(  i, last, w) {
       for (i = 1; i <= k; i++) if (b[i] ~ /[^[:space:]]/) { last = i; w = w b[i] }
       gsub(/[`.[:space:]]/, "", w)
@@ -771,7 +774,7 @@ fill_red() { # body file, site-key file, head sha; rc 0 wrote the line, 3 nothin
     { print }
     END { if (on) out() }' "$1" > "$t" && mv -f "$t" "$1" \
     || { rm -f "$t"; echo "the body could not be rewritten; nothing written"; return 1; }
-  echo "wrote \`mutation\` under \`## Red checks\` for $n unpinned site(s)"
+  echo "wrote \`tests / mutation\` under \`## Red checks\` for $n unpinned site(s)"
 }
 
 # Steps 6a and 6b whole, as the lines the step prints: the step is `step
@@ -1473,8 +1476,12 @@ REDS_JQ='(.total_count | "T \(.)"),
 # a just-pushed commit), is never kept: a red may still land. Nor is one whose runs completed inside
 # the settle window (R11-CARRY-PREDICT carry 9): a workflow held or chained behind another creates
 # its run after every earlier one completed -- on fc11b95d8a `tests / nightly-status`, a failure,
-# started 47 s after the last earlier run completed; the widest such gap over the 4 commits of
-# PR 4025 and 6 of main's first parents was 2225 s.
+# started 47 s after the last earlier run completed. Nor, whatever its age, is the read of a sha a
+# remote ref points at (R11-PREDICT-RESIDUE carry 3): an event's runs attach to the sha its ref
+# then points at, so a tip gains runs whenever its pull request opens or is re-triggered -- 4637 s
+# after the last completion on fc11b95d8a, 26980 s on a pull request head, no bound a window can
+# take -- while a commit a later push superseded gained none
+# (dev/audit/harnesses/ancestry_tip_runs.py, which prints both).
 gh_credential() { # gh binary -> the token on stdout, rc 1 when none
   case "${GITHUB_TOKEN:-}" in ?*) printf '%s' "$GITHUB_TOKEN"; return 0 ;; esac
   case "${GH_TOKEN:-}" in ?*) printf '%s' "$GH_TOKEN"; return 0 ;; esac
@@ -1518,8 +1525,9 @@ ancestry_reds() { # the branch's own remote head ref
   base=$(git merge-base origin/main HEAD 2>/dev/null) || { echo "no merge base with origin/main, so no ancestry could be enumerated"; return 3; }
   shas=$(git rev-list "$base..$1" 2>/dev/null) || { echo "$1 could not be read, so no ancestry was enumerated"; return 3; }
   [ -n "$shas" ] || { echo "no commit of this branch is on $1 yet -- the first push has no ancestry to read"; return 3; }
-  local cdir f fresh runs ttl=${PREPR_ANCESTRY_TTL_S:-3600} settle=${PREPR_ANCESTRY_SETTLE_S:-3600} cutoff newest
+  local cdir f fresh runs ttl=${PREPR_ANCESTRY_TTL_S:-3600} settle=${PREPR_ANCESTRY_SETTLE_S:-3600} cutoff newest tips
   cdir=${HPO_STATE_DIR:-$HOME/.local/state/hpo}/prepr-ancestry
+  tips=$(git for-each-ref --format='%(objectname)' refs/remotes 2>/dev/null)
   # the newest completion a kept read may hold; unset (no date can say it), nothing is kept
   cutoff=$(( $(date +%s) - settle ))
   cutoff=$(date -u -d "@$cutoff" +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -r "$cutoff" +%Y-%m-%dT%H:%M:%SZ 2>/dev/null) || cutoff=""
@@ -1539,10 +1547,12 @@ ancestry_reds() { # the branch's own remote head ref
     fi
     n=$(printf '%s\n' "$out" | sed -n 's/^T //p' | sort -n | tail -1)
     [ "${n:-0}" -gt 0 ] 2>/dev/null && runs=1
-    # a fresh read is kept only when the commit carries a run, none is still going, and the
-    # newest completed before the settle cutoff (ISO-8601 UTC orders as text; `null` sorts last)
+    # a fresh read is kept only when the commit carries a run, none is still going, the newest
+    # completed before the settle cutoff (ISO-8601 UTC orders as text; `null` sorts last), and no
+    # remote ref points at it
     newest=$(sed -n 's/^C //p' <<<"$out" | sort | tail -1)
     if [ -n "$fresh" ] && [ "${n:-0}" -gt 0 ] 2>/dev/null && ! grep -qx P <<<"$out" \
+       && ! grep -qxF "$sha" <<<"$tips" \
        && [ -n "$cutoff" ] && [[ "$newest" < "$cutoff" ]] && mkdir -p "$cdir" 2>/dev/null; then
       printf '%s\n' "$out" >"$f.$$" 2>/dev/null && mv -f "$f.$$" "$f" 2>/dev/null || rm -f "$f.$$"
     fi
@@ -2375,20 +2385,20 @@ EOS
   got=$(lreds 0)
   st "$got" "0::520" "an all-green 520-commit branch reads each commit once: 520 calls, the total_count read with it (the merge base made 520 and then one more for the total)"
   got=$(lreds 3600); got2=$(lreds 3600)
-  st "$got2" "0::0" "a second run in the hour reads nothing: every commit's runs were final and are kept"
+  st "$got2" "0::1" "a second run in the hour reads the branch tip alone: every other commit's runs were final and are kept"
   oldest=$(printf '%s\n' $long_shas | sed -n 100p)
   printf '{"total_count":2,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"2020-01-01T00:00:00Z"},{"name":"closures","status":"completed","conclusion":"failure","completed_at":"2020-01-01T00:00:00Z"}]}' >"$LFIX/$oldest.json"
   rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
   got=$(lreds 3600); got2=$(lreds 3600)
   st "$got" "0:closures:520" "a red on an ancestor commit is named on the cold read"
-  st "$got2" "0:closures:0" "and on the warm read, from the kept lines (no answered red lost)"
+  st "$got2" "0:closures:1" "and on the warm read, from the kept lines (no answered red lost)"
   pending=$(printf '%s\n' $long_shas | sed -n 7p)
   printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"in_progress","conclusion":null}]}' >"$LFIX/$pending.json"
   rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
   lreds 3600 >/dev/null; got2=$(lreds 3600)
-  st "$got2" "0:closures:1" "a commit with a run still pending is read again each time (never kept), the other 519 are kept"
+  st "$got2" "0:closures:2" "a commit with a run still pending is read again each time (never kept), as is the tip; the other 518 are kept"
   got=$(lreds 0)
-  st "$got" "0:closures:520" "null control: with the keeping off (TTL 0) every commit is read, so the zero above is the cache's"
+  st "$got" "0:closures:520" "null control: with the keeping off (TTL 0) every commit is read, so the 2 above is the cache's"
   # The kept reads' age is set, not waited for: main's run 47443200354 read 520 calls here when the
   # TTL-0 pass above took over 30 s on a loaded runner, so every file it wrote was too old by the
   # time this pass read it. Each kept file is stamped 5 s before a clock `date +%s` answers from.
@@ -2402,7 +2412,7 @@ for p in glob.glob(os.path.join(sys.argv[1], "prepr-ancestry", "*")): os.utime(p
   }
   FAKE_NOW=$(date +%s); export FAKE_NOW
   lage 5; got=$(PATH="$LCLOCK:$PATH" lreds 30)
-  st "$got" "0:closures:1" "a bound under a minute keeps a read made seconds ago: the age is whole seconds (find -mmin's whole minutes made 30 s a bound of 0)"
+  st "$got" "0:closures:2" "a bound under a minute keeps a read made seconds ago: the age is whole seconds (find -mmin's whole minutes made 30 s a bound of 0)"
   lage 40; got=$(PATH="$LCLOCK:$PATH" lreds 30)
   st "$got" "0:closures:520" "and a read 40 s old is read again under the same bound and clock (null control: the bound bites)"
   unset FAKE_NOW
@@ -2411,38 +2421,57 @@ for p in glob.glob(os.path.join(sys.argv[1], "prepr-ancestry", "*")): os.utime(p
   for sha in "$oldest" "$pending"; do
     printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"2020-01-01T00:00:00Z"}]}' >"$LFIX/$sha.json"
   done
-  zero=$(printf '%s\n' $long_shas | sed -n 1p)
+  tip=$(printf '%s\n' $long_shas | sed -n 1p) zero=$(printf '%s\n' $long_shas | sed -n 2p)
   printf '{"total_count":0,"check_runs":[]}' >"$LFIX/$zero.json"
   rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
   got=$(lreds 3600)
   st "$got" "0::520" "a commit with no check run yet is read cold with the other 519 (no red stands)"
   printf '{"total_count":1,"check_runs":[{"name":"closures","status":"completed","conclusion":"failure","completed_at":"2020-01-01T00:00:00Z"}]}' >"$LFIX/$zero.json"
   got2=$(lreds 3600)
-  st "$got2" "0:closures:1" "a red landing on that commit in the hour is named on the warm read: it alone is read again, never kept"
+  st "$got2" "0:closures:2" "a red landing on that commit in the hour is named on the warm read: it and the tip alone are read again, never kept"
   # R11-CARRY-PREDICT carry 9: a commit whose runs all completed inside the settle window may still
   # gain one (a workflow held or chained behind another), so its read is not kept either.
   printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"%s"}]}' \
     "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >"$LFIX/$zero.json"
   rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
   lreds 3600 >/dev/null; got2=$(lreds 3600)
-  st "$got2" "0::1" "a commit whose runs completed inside the settle window is read again, never kept"
+  st "$got2" "0::2" "a commit whose runs completed inside the settle window is read again, never kept"
   printf '{"total_count":2,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"2020-01-01T00:00:00Z"},{"name":"late","status":"completed","conclusion":"failure","completed_at":"%s"}]}' \
     "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >"$LFIX/$zero.json"
   got2=$(lreds 3600)
-  st "$got2" "0:late:1" "so the run created after the others completed is named on the warm read"
+  st "$got2" "0:late:2" "so the run created after the others completed is named on the warm read"
   printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":null}]}' >"$LFIX/$zero.json"
   rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
   lreds 3600 >/dev/null; got2=$(lreds 3600)
-  st "$got2" "0::1" "a completed run with no completion time is never kept (no time, no settle)"
+  st "$got2" "0::2" "a completed run with no completion time is never kept (no time, no settle)"
   t=$(( $(date +%s) - 120 ))
   printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"%s"}]}' \
     "$(date -u -d "@$t" +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -r "$t" +%Y-%m-%dT%H:%M:%SZ)" >"$LFIX/$zero.json"
   rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
   lreds 3600 >/dev/null; got2=$(lreds 3600)
-  st "$got2" "0::1" "a run completed 120 s ago is inside the default window: read again"
+  st "$got2" "0::2" "a run completed 120 s ago is inside the default window: read again"
   rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
   PREPR_ANCESTRY_SETTLE_S=60 lreds 3600 >/dev/null; got2=$(PREPR_ANCESTRY_SETTLE_S=60 lreds 3600)
-  st "$got2" "0::0" "null control: past a 60 s window the same read is kept, so the 1 above is the window's"
+  st "$got2" "0::1" "null control: past a 60 s window the same read is kept, so the 2 above is the window's"
+  # R11-PREDICT-RESIDUE carry 3: a remote ref's tip gains runs whenever its pull request's events
+  # fire (4637 s after the last completion on fc11b95d8a), past any settle window, so its read is
+  # never kept; the same read on a commit no ref points at is (null control).
+  t=$(( $(date +%s) - 4637 ))
+  t=$(date -u -d "@$t" +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || date -u -r "$t" +%Y-%m-%dT%H:%M:%SZ)
+  printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"%s"}]}' \
+    "$t" >"$LFIX/$zero.json"
+  cp "$LFIX/$zero.json" "$LFIX/$tip.json"
+  rm -rf "$LSTATE"; LSTATE=$(mktemp -d)
+  lreds 3600 >/dev/null
+  printf '{"total_count":2,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"%s"},{"name":"late","status":"completed","conclusion":"failure","completed_at":"%s"}]}' \
+    "$t" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" >"$LFIX/$tip.json"
+  got2=$(lreds 3600)
+  st "$got2" "0:late:1" "a run created on the branch tip 4637 s after its others completed is named on the warm read: a tip is never kept"
+  cp "$LFIX/$tip.json" "$LFIX/$zero.json"
+  printf '{"total_count":1,"check_runs":[{"name":"fast (3.14)","status":"completed","conclusion":"success","completed_at":"%s"}]}' \
+    "$t" >"$LFIX/$tip.json"
+  got2=$(lreds 3600)
+  st "$got2" "0::1" "null control: the same late run on a commit no ref points at is not read, its read 4637 s settled is kept"
   : >"$LCALLS"
   GIT_DIR="$RA/.git" REDFIX="$RAFIX/green" CALLS="$LCALLS" GITHUB_TOKEN=selftest PREPR_GH="$RA/gh" \
     PREPR_ANCESTRY_TTL_S=0 HPO_STATE_DIR="$(mktemp -d)" ancestry_reds origin/fix >/dev/null
@@ -3374,14 +3403,14 @@ EOF
   st $? 0 "6d predicts UNDER-SCOPED for a file an INERT edit takes out while the table lists it under inert_reads alone (r10-rca-inert-closure-recording)"
   got=$(predict_at pleftrec); grep -q 'leaves INERT' <<<"$got"
   st $? 1 "and is quiet once the closure lists it, the INERT edit otherwise the same (null control)"
-  got=$(predict_at pedge); grep -q 'PREDICT tests / closures .*INERT READS tools/audit/seat/moved_paths.py: read by .*a new import from tests/wood_advisor.py' <<<"$got" \
-    && grep -q '^rc=1$' <<<"$got"
-  st $? 0 "6d refuses an INERT READS a new top-level import adds (the import-edge arm)"
+  got=$(predict_at pedge); grep -q 'PREDICT tests / closures .*UNDER-SCOPED INERT tools/audit/seat/moved_paths.py: read by .*a new import from tests/wood_advisor.py' <<<"$got" \
+    && ! grep -q 'INERT READS tools/audit/seat/moved_paths.py' <<<"$got" && grep -q '^rc=1$' <<<"$got"
+  st $? 0 "6d refuses an UNDER-SCOPED INERT a new top-level import adds: the module runs in the recording's process (the import-edge arm, #3345)"
   got=$(cd "$PDX/r" && git checkout -q pedge \
     && PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main --apply-inert 2>&1; echo "rc=$?")
-  grep -q '^APPLIED inert_reads tests/wood_advisor.py: tools/audit/seat/moved_paths.py$' <<<"$got" \
-    && grep -q '^rc=0$' <<<"$got"
-  st $? 0 "--apply-inert writes the import-edge arm's entry too, and the prediction then clears"
+  ! grep -q '^APPLIED inert_reads tests/wood_advisor.py: tools/audit/seat/moved_paths.py$' <<<"$got" \
+    && grep -q 'UNDER-SCOPED INERT module is one a closure.s process imports.*INERT_EXCEPT' <<<"$got" && grep -q '^rc=1$' <<<"$got"
+  st $? 0 "--apply-inert writes no entry for the import-edge arm's INERT module, which it cannot clear: the prediction stands, its INERT_EXCEPT repair named"
   (cd "$PDX/r" && git checkout -q -f pnull)
   # R10-HANDOFF-PREPR-BOUNCE M3: each refusing arm prints its own repair, since
   # before a PR exists no bot runs to wait for.
@@ -3583,8 +3612,11 @@ https://claude.ai/code/session_011aqzm4YL9jLhU4jLvbkLYE'; got=$(lpush)
   st $? 3 "a body already naming mutation is left alone"; cmp -s "$PDX/gn.md" "$PDX/gn1.md"; st $? 0 "byte-identical"
   printf '## Red checks\n\n- `fast (3.14)`: answered.\n\n## Friction\n\nnone\n' > "$PDX/fr.md"
   fill_red "$PDX/fr.md" "$PDX/sites" "$ZERO" >/dev/null
-  awk '/^## Red checks/{f=1} f' "$PDX/fr.md" | head -5 | grep -c -e 'fast (3.14)' -e '^- `mutation` at 000000000000: red by construction on the 3 site' >"$PDX/n"
-  st "$(cat "$PDX/n")" 2 "a section with an answer keeps it and gains the line below it"
+  awk '/^## Red checks/{f=1} f && n++ < 5' "$PDX/fr.md" | grep -c -e 'fast (3.14)' -e '^- `tests / mutation` at 000000000000: red by construction on the 3 site' >"$PDX/n"
+  st "$(cat "$PDX/n")" 2 "a section with an answer keeps it and gains the line below it, naming the check \`tests / mutation\` as pr-contract does"
+  printf '## Red checks\n\n- `mutation` at 000000000000: answered.\n\n## Friction\n\nnone\n' > "$PDX/fm.md"
+  fill_red "$PDX/fm.md" "$PDX/sites" "$ZERO" >/dev/null; st $? 0 "a section naming only the job \`mutation\` gains the full-name line: pr-contract refuses the short name"
+  grep -c '^- `tests / mutation` at 000000000000' "$PDX/fm.md" >"$PDX/n"; st "$(cat "$PDX/n")" 1 "and writes it once"
   printf '## Red checks\n\nnone\n' > "$PDX/fr0.md"
   got=$(cd "$PDX/r" && git checkout -q -f pmut && bash "$OLDPWD/tools/pr/prepr.sh" --fill-red "$PDX/fr0.md"; grep -c 'mutation' "$PDX/fr0.md")
   st "$(tail -1 <<<"$got")" 1 "--fill-red at the pmut head predicts its sites and writes the line"

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
