# Review packet #4106
head: a2272f6e080eeba72ec2a57cc1a4088b943b99ac
base: f6ac703681eb68fc7d03ea01a0b4e97d13dccf40

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: green
CodeQL id=145910567222 success
arch-score / arch-score id=145945668949 success
budget-raise-gate / budget-raise-gate id=145945712380 success
cancel-superseded id=145945668502 success
codeql id=145945668805 skipped
codeql / Analyze (actions) id=145910029661 success
codeql / Analyze (javascript-typescript) id=145910029819 success
codeql / Analyze (python) id=145910029676 success
gate id=145945668318 success
governance id=145945694935 skipped
governance / env-matrix id=145910029773 success
governance / instrument-self-tests id=145910029859 success
governance / policy-docs id=145910029697 success
governance / record id=145910030962 skipped
governance / wave-script id=145910029689 success
hassfest id=145945697923 skipped
hassfest / hassfest id=145910029633 success
kernel-points id=145945700564 skipped
pr-contract id=145945668974 skipped
pr-contract / pr-contract id=145939629964 success
prelude id=145945668316 success
sweep-self id=145946069307 skipped
tests id=145945698791 skipped
tests / arch-instrument id=145911340442 success
tests / briefs id=145910029732 success
tests / browser id=145911340452 success
tests / ci-ratchet id=145928977050 skipped
tests / claims-autofix id=145924774408 skipped
tests / closure-scope id=145910029721 success
tests / closures id=145911340403 success
tests / closures-autofix id=145927283953 skipped
tests / coverage id=145911340447 success
tests / coverage-ratchet id=145928975373 success
tests / fast (3.14, 1/4) id=145911340422 success
tests / fast (3.14, 2/4) id=145911340438 success
tests / fast (3.14, 3/4) id=145911340648 success
tests / fast (3.14, 4/4) id=145911340450 success
tests / graders-head-copy id=145928975516 success
tests / lane-proofs id=145928975433 success
tests / mutation id=145910029745 success
tests / mutation-autofix id=145939630524 skipped
tests / mutation-pins id=145939630774 skipped
tests / nightly-ha id=145911341662 skipped
tests / nightly-status id=145910029711 success
tests / replay id=145911340421 success
tests / typing id=145911340427 success
validate id=145945703477 skipped
validate / validate-hacs id=145910029605 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4106's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE body item 2b0db652: R11-OUTSIDE-HYBRID-SOURCE: R11-OUTSIDE-HYBRID-SOURCE resolved on origin/handoff/audit-r11-roster
NOTE body item 1f71bcea: R11-OUTSIDE-HYBRID-SOURCE: R11-OUTSIDE-HYBRID-SOURCE resolved on origin/handoff/audit-r11-roster
NOTE body item f6f3d85f: R11-OUTSIDE-HYBRID-SOURCE: R11-OUTSIDE-HYBRID-SOURCE resolved on origin/handoff/audit-r11-roster
NOTE body item 5bfc492a: R11-OUTSIDE-HYBRID-SOURCE: R11-OUTSIDE-HYBRID-SOURCE resolved on origin/handoff/audit-r11-roster
NOTE body item a7900835: R11-OUTSIDE-HYBRID-SOURCE: R11-OUTSIDE-HYBRID-SOURCE resolved on origin/handoff/audit-r11-roster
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


## Review scope: delta (later round over the reviewed head 6afe7c97e4f808a7a50b7463b8b1e4163e252ef1)
Confirm each finding of the previous verdict is resolved, re-read the live required checks, and review the delta below. Widen only to exactly the already-reviewed code a delta touching production code (custom_components/) puts at risk of being affected in a non-obvious way CI would not detect, naming the path and the risk in the verdict; an instrument, test, policy or body delta never justifies a wider review (fix-review.md step 12).

## Previous verdict at 6afe7c97e4f808a7a50b7463b8b1e4163e252ef1
Fix review: blocked 6afe7c97e4f808a7a50b7463b8b1e4163e252ef1 class-open: axis d12 unenumerated (e.g. combi store buffer_exo_kw with the source on)

bus-nonce: 5ab96621e1f8c66b2312abceff585f1c

Round 1 of this review at this head.

## Block

1. `class-open: axis d12 unenumerated`. This PR changes `custom_components/`. Under the owner order of 2026-12-04/05 and `fixer.md` step 17, the PR must carry D12's combination matrix over every axis it reaches, test each row's behaviour, and show the null control. Neither the body nor the approved design note (4f7c96badd, written before the order) has that matrix; neither says "D12" or "matrix". The kernel argument this part adds reaches these axes: mixing valve, layout, zones, buffer, DHW, secondary heat and free heat. `tests/features_model.py` exercises some rows: single and two zone; valve and no valve; `valve_upper_direct_slab`; `two_tank_4way`; a 750 L and a 35 L buffer; and the hot-water walk with zero hot-water power. No matrix encloses those rows, and these reachable rows have no committed check:
   - the combi store, where `buffer_exo_kw` travels with `source` in `simulate_step` (thermal_model.py:4042/4062) and in the batch twin. The design's note n3 routes the hot-water figure to part 2, but this part already reaches the kernel row.
   - free heat (`external_heat_kw`) together with a source. The "free heat parity" arm runs without a source.
   - the hot-water walk with non-zero hot-water power, where the diverter takes the pump while the source lifts.
   - single zone with a wood tank configured. The layout resolves to `single_tank_valve` and the source lifts. I ran it: 10.3668 kWh both with and without the wood probe (ev/hand_mutants.txt). The run asserts nothing, and D7 refuses the mode with the wood group only from part 3.
   - cooling, control surface and the optional-sensor axes are not reached by a kernel-only part with no production caller. The matrix should state that, not leave it out.
   To close: add the matrix to the body (or to an amended design note), give each reachable row a check, and keep the null row. Goldens byte-identical and both claim files untouched are already shown.
2. `mutation-vacuous` (round note R11-RCA-MUTATION-VACUOUS). `vacuous_probe.py --head 6afe7c97e4 --base 7eec6bb935 --body <PR body>` prints `FAIL -- rule A 0, B 0, C 21`, and the body answers none of those 21 line reverts (ev/vacuous_probe.txt). I drove every one of them at the head. None survives (ev/line_reverts.txt): each is killed by `tests/features_model.py` or `tests/features.py`, most by a `NameError` on the renamed helper, `thermal_model.py:3726/3913/3914/4013/4025/4042/4062/4610` by `1 of 49 FEATURE CHECKS (MODEL SEAM) FAILED`, and `optimizer.py:5275/5515/5989` and `dhw_planner.py:824` by `tests/features.py`. Closing this means recording each line's killed-by in the body; no code change is owed.

## Findings

- The body's hand-owed mutation counts are stale. At this head, dropping `* spread_ratio` fails 5 checks, swapping the share numerator `np.minimum(tank_c, lift_c)` for `tank_c` fails 4, and removing the capacity clip fails 4. The body says 3 each, taken at 56ac96979a. The kill holds; only the figure moved. Carry: R11-OUTSIDE-HYBRID-SOURCE
- D12 rows outside this part's scope: the source's interaction with the combi hot-water figure (n3), the cooling axis, and the control-surface axis. These belong in parts 2 and 3's matrices, each re-measured at its own base. Carry: R11-OUTSIDE-HYBRID-SOURCE

## Evidence

- RESULT head: PR head read live `6afe7c97e4f808a7a50b7463b8b1e4163e252ef1`, the same as the measured head (ev/HEAD.txt).
- RESULT ci: `merge_train.py classify 6afe7c97e4 --pr 4106` printed `GREEN 6afe7c97e4f808a7a50b7463b8b1e4163e252ef1 pending: none red: none` at the start of the review and again before this verdict (ev/classify.txt). There are no owed reds, so no `## Red checks` answer is due.
- RESULT merge: `git merge-tree --write-tree origin/main 6afe7c97e4` exits 0. `LEDGER-MERGE: resolved tests/closures.json` (ev/merge_tree.txt).
- RESULT harness: `dev/audit/harnesses/r11_outside_hybrid_source.py` (sha1 11241877d3…, the same as the body) at the head. The share kernel matches the water-side balance to within 7e-16. The spread row −0.705882/−0.023529/+0.488235 and the hold row 1.000000/0.736181/0.481908 move under their perturbations. The single-zone null and two-zone null both read 0.0e+00, with the track None. The cap rows match the body figure for figure (17.693/17.208/15.734/11.748/4.700 kWh; two zone 31.751/31.694/22.500/11.250/4.500 kWh; rooms as quoted) (ev/harness_head.txt). This is the fixer's harness: an outside request has no finder.
- RESULT null at base: not re-run. The body's ImportError at 37086c73d8 is consistent with `valve_store.py` being a new file.
- RESULT kernels: `cloud-setup.sh --kernels python3 tests/features_model.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, and `ALL 49 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/kernels_features_model.txt).
- RESULT hand mutants: the three mutants the body names are killed (counts in Findings). My own denominator mutant `span_k + 1.0` is killed, 6 of 49 (ev/hand_mutants.txt).
- RESULT untouched: `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/` and both claim files show no diff over `git diff 7eec6bb935...6afe7c97e4`.
- RESULT structure: `class_excess_loc` 16995→16975 and `module_excess_loc` 21671→21494 both move down, which the law's move from `thermal_model.py` into the new `valve_store.py` earns. The body quotes `dS +0.0000 NULL` for the architecture score; I did not re-run it, and CI's `arch-score` is green.
- RESULT COP signatures: not re-derived by this seat.
- Not re-run: the gate and the mutation table. I cite CI's runs, which are green at this head.

## Delta diff: git diff 6afe7c97e4f808a7a50b7463b8b1e4163e252ef1 a2272f6e080eeba72ec2a57cc1a4088b943b99ac
diff --git a/RELEASE_NOTES.md b/RELEASE_NOTES.md
index b1c0f3063a..d3bbccce74 100644
--- a/RELEASE_NOTES.md
+++ b/RELEASE_NOTES.md
@@ -1,3 +1,28 @@
+## v10.2.1
+
+**Patch stamp: 8 merges since v10.2.0 (`git log --first-parent --merges --format=%h v10.2.0..HEAD | wc -l`): you can now give the optimizer your heat pump's own COP performance map in place of the nominal COP curve; on a combi tank the hot-water cost and energy figures now count hot water by use, so space heat drawn from the tank is counted as space heating; the rest is tooling work.**
+
+No action is needed to update. The performance map is off until you enter one.
+
+### #4013 Heat pump performance map (COP) (R11-OUTSIDE-COP-SOURCE)
+
+The thermal-model options page has a new optional field, **Heat pump performance map (COP)**, where you can enter your heat pump's own COP figures from its data sheet (EN 14511 tables) or from your own measurements: a first line of outdoor temperatures, then one line per supply temperature with a COP for each outdoor temperature. With a map, plans are priced from it, interpolated between its points, instead of from the nominal COP curve; the learned COP correction still multiplies it and the price never falls below 1.0. A supply temperature above the map's top row, as a hot-water tank often needs, is priced from the top row reduced by the Carnot ratio. A second switch, **The map's values include defrost** (on by default), keeps the learned defrost loss from being applied on top of figures that already carry it. The page refuses a map it cannot read or whose points are out of range, and names the problem. Adding, editing or clearing the map, or flipping the defrost switch, restarts the learned COP correction, which then re-learns from your meter; while a map is in force, diagnostics show `cop_basis: map`. With no map entered, plans are unchanged. See *Performance map* in the configuration guide. English, German and Swedish. This is part 1 of #4002; part 2, an observed-COP sensor, follows. Thanks to @Markus8510, whose request on #4002 asked for this.
+
+### #4014 Combi tank: hot water counted by use (R11-SEAM-combi-split)
+
+On a combi tank the store also feeds the space heating, so what the pump spends in hot-water mode includes space heat the house then draws from the tank. **DHW Heating Cost (next 24 h)**, **DHW Cost (lifetime)** and **DHW Energy (lifetime)** counted all of it as hot water. They now count the tap's share of the heat the plan draws from the tank, and the space heat drawn from the tank counts as space heating; the `dhw_split` attribute says so. The plan itself, the predicted and baseline costs, savings and the totals are unchanged. A separate hot-water tank is counted as before. Lifetime figures already accumulated are not recounted.
+
+### Evidence, tests and tooling
+
+No change to the integration's behaviour.
+
+- #4098 seat text: each role's stop channel in the cloud dispatch text (part 1).
+- #4101 a blocked seat's refusal is kept as a record its relay folds from.
+- #4102 tick owed lines part 2: one fire-stamp parser, one reader of a group's model field.
+- #4100 hotfix: the prepr self-test's kept-read arm sets its read age instead of waiting for it.
+- #4105 ci: main's measured self-test reads absorbed.
+- #4082 record: delivery rows for the merges since v10.2.0.
+
 ## v10.2.0
 
 **Minor stamp: 37 merges since v10.1.18 (`git log --first-parent --merges --format=%h v10.1.18..HEAD | wc -l`): a new diagnostic sensor, *Pump Duty Step*, reports what the pump did with each planned step, and the duty ledger behind it now survives a restart; a hot-water charge entered from a stopped compressor now gets the minimum hot-water leg; the first setup screen states that this is an experimental hobby project; the deprecated Home Assistant sentinel that Home Assistant 2026.12 warns about is gone; the rest is solver, test and tooling work.**
diff --git a/VERSION b/VERSION
index 2bd6f7e392..26ee5b054e 100644
--- a/VERSION
+++ b/VERSION
@@ -1 +1 @@
-10.2.0
+10.2.1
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
index 10ecb9a8d9..dc0b2a3282 100644
--- a/custom_components/heatpump_optimizer/coordinator.py
+++ b/custom_components/heatpump_optimizer/coordinator.py
@@ -352,7 +352,6 @@ from .wood_fuel import (
     wood_fuel_from_parts,
 )
 from .thermal_model import (
-    TANK_ROOM_AMBIENT_TEMP,
     ThermalModel,
     ThermalParameters,
     ThermalState,
@@ -3399,16 +3398,9 @@ def _power_windows(coord: Any) -> tuple[list[float], list[float]]:
 
 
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
@@ -3424,6 +3416,12 @@ def _plan_let_go(coord: Any) -> bool:
     return coord._mode in (MODE_AUTO, MODE_ECONOMY) and bool(coord._plan_is_stale())
 
 
+def _space_let_go(coord: Any) -> bool:
+    """Whether the space circuit's writers (its pump, the valve, the displace) stop: the plan
+    let go, or the pump's mode reads cooling, the user's season (``supply_hold.cycle_pass``)."""
+    return _plan_let_go(coord) or pump_arbiter.cooling_mode(coord.arbiter_inputs(), coord._pump_signals) is not None
+
+
 def _tail_freeze(coord: Any) -> str | None:
     """The early cut-off freeze, then the unmetered-power freeze (#1955).
 
@@ -4425,7 +4423,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
             t = float(setpoint)
             standby_kwh = (
                 params.dhw_store.ua_kw_per_c
-                * max(0.5 * (t + params.dhw_min_temp) - TANK_ROOM_AMBIENT_TEMP, 0.0)
+                * max(0.5 * (t + params.dhw_min_temp) - params.dhw_store.ambient_c, 0.0)
                 * 24.0
             )
             cop = max(float(self._thermal_model.compute_cop_dhw(outdoor, t)), 0.5)
@@ -5531,8 +5529,8 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
 
         dt_h = utc_elapsed_seconds(now, previous_time) / 3600.0
         fold = fold_buffer_cooling(
-            self._buffer_cooling_rate, previous_temp, buffer_temp, dt_h, self._buffer_cooling_bounds()
-        )
+            self._buffer_cooling_rate, previous_temp, buffer_temp, dt_h, self._buffer_cooling_bounds(),
+            getattr(self, "_ctx", self)._thermal_params.tank_room_temp)
         if fold is None:
             return
         observed, rate = fold
@@ -7469,7 +7467,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
     async def async_publish_current_action(self, reason: str = "optimizer", *, boundary: bool = False) -> None:
         """Publish the current action's MQTT command: the cycle's supply, the displace less
         the peak guard's nudge while it suppresses; at a step ``boundary`` only a change."""
-        if not (action := self._current_action) or self._mode == MODE_OFF or _plan_let_go(self):
+        if not (action := self._current_action) or self._mode == MODE_OFF or _space_let_go(self):
             return
         nudge = PEAK_GUARD_DISPLACE_NUDGE_C if self._peak_guard.suppressing else 0.0
         await self.async_publish_ecl110_command(displace_value=float(action.get("displace_value", 0.0)) - nudge,
@@ -7513,7 +7511,7 @@ class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):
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
index 1f5b2e8748..71590f3798 100644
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
diff --git a/custom_components/heatpump_optimizer/manifest.json b/custom_components/heatpump_optimizer/manifest.json
index 55379b9269..bdc7442306 100644
--- a/custom_components/heatpump_optimizer/manifest.json
+++ b/custom_components/heatpump_optimizer/manifest.json
@@ -25,5 +25,5 @@
     "scipy>=1.10.0",
     "threadpoolctl>=3.5.0"
   ],
-  "version": "10.2.0"
+  "version": "10.2.1"
 }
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
index ee4040d883..db1e0de9f6 100644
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
@@ -93,7 +93,6 @@ from .payload import (
 )
 from .thermal_model import (
     CHANNEL_ACTIVE_KW,
-    TANK_ROOM_AMBIENT_TEMP,
     ThermalModel,
     ThermalParameters,
     ThermalState,
@@ -1359,7 +1358,7 @@ def _thermostat_demand(
         )
     if p.two_zone_enabled:
         need += p.buffer_tank_heat_loss_coefficient * max(
-            0.0, state.buffer_tank_temperature - TANK_ROOM_AMBIENT_TEMP
+            0.0, state.buffer_tank_temperature - p.tank_room_temp
         )
     return need
 
@@ -3318,7 +3317,7 @@ def hold_demand_kw(
 
 
 def stored_heat_survival(
-    ua: float, cap: float, demand: float, ambient: float = DHW_COOLING_REFERENCE_AMBIENT_TEMP
+    ua: float, cap: float, demand: float, ambient: float = DEFAULT_TANK_ROOM_TEMP
 ) -> float:
     """Fraction of tank heat left at the horizon end the next window can use.
 
@@ -3778,7 +3777,7 @@ class HeatPumpOptimizer:
             solar_mean,
         )
         return stored_heat_survival(
-            params.buffer_tank_heat_loss_coefficient, float(cap), demand
+            params.buffer_tank_heat_loss_coefficient, float(cap), demand, params.tank_room_temp,
         )
 
     def _terminal_cost(
@@ -6210,7 +6209,7 @@ class HeatPumpOptimizer:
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
index 73448018a2..66479e58b1 100644
--- a/custom_components/heatpump_optimizer/thermal_model.py
+++ b/custom_components/heatpump_optimizer/thermal_model.py
@@ -86,7 +86,7 @@ from .const import (
     DEFAULT_DHW_DAILY_CONSUMPTION,
     DEFAULT_DHW_COOLING_RATE,
     DHW_COOLING_REFERENCE_DELTA,
-    DHW_COOLING_REFERENCE_AMBIENT_TEMP,
+    DEFAULT_TANK_ROOM_TEMP,
     DHW_MIXED_USE_TEMP,
     DHW_COOLING_RATE_MIN,
     DHW_COOLING_RATE_MAX,
@@ -135,11 +135,9 @@ _LOGGER = logging.getLogger(__name__)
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
@@ -520,6 +518,7 @@ class ThermalParameters:
     # The cold-water inlet (annual mean): the one default `from_config` and
     # the options flow also read, so moving it moves every site at once.
     dhw_inlet_temp: float = DEFAULT_DHW_INLET_TEMP  # °C
+    tank_room_temp: float = TANK_ROOM_AMBIENT_TEMP  # °C air every tank loses standby heat to
     #: Seasonal swing amplitude, °C; 0 keeps the inlet constant year-round.
     dhw_inlet_seasonal_amplitude: float = 0.0
     #: The inlet the coordinator resolved for "now" (live sensor, or the
@@ -996,6 +995,7 @@ class ThermalParameters:
             # enable hot water on an entry that has none.
             "dhw_inlet_temp": "DHW_INLET_TEMP",
             "dhw_inlet_seasonal_amplitude": "DHW_INLET_SEASONAL_AMPLITUDE",
+            "tank_room_temp": "TANK_ROOM_TEMP",
             "greywater_recovery": "GREYWATER_RECOVERY",
             "dhw_legionella_min_interval_days": "DHW_LEGIONELLA_MIN_INTERVAL_DAYS",
             # Learned corrections
@@ -2097,6 +2097,8 @@ class DhwStore:
     effectiveness: float
     inlet_c: float
     combi: bool
+    #: The air the store stands in, °C (``ThermalParameters.tank_room_temp``).
+    ambient_c: float = TANK_ROOM_AMBIENT_TEMP
 
     def store_temp_for_tap(self, tap_c: float) -> float:
         """The store temperature at which the tap delivers ``tap_c``."""
@@ -2136,7 +2138,7 @@ def dhw_store_of(p: ThermalParameters) -> DhwStore:
         return DhwStore(
             p.dhw_tank_thermal_mass, p.dhw_tank_heat_loss_coefficient,
             p.dhw_tank_volume, p.dhw_max_temp, p.dhw_hard_max_temp, 1.0,
-            p.dhw_inlet_reference, False,
+            p.dhw_inlet_reference, False, p.tank_room_temp,
         )
     eps = float(p.combi_dhw_effectiveness)
     eps = min(1.0, eps) if eps >= COMBI_DHW_EFFECTIVENESS_FLOOR else COMBI_DHW_EFFECTIVENESS_FLOOR
@@ -2144,7 +2146,7 @@ def dhw_store_of(p: ThermalParameters) -> DhwStore:
         buffer_capacity(p), p.buffer_tank_heat_loss_coefficient,
         p.buffer_store_volume, min(p.dhw_max_temp, p.buffer_max_temp),
         min(p.dhw_hard_max_temp, p.buffer_max_temp), eps,
-        p.dhw_inlet_reference, True,
+        p.dhw_inlet_reference, True, p.tank_room_temp,
     )
 
 
@@ -2260,7 +2262,7 @@ def combi_space_net_kw(
     is counted once and the loss once (R10-COMBI-TANK design, Solver)."""
     temps = np.asarray(buffer_temps, dtype=float)
     gained = store.capacity_kwh_per_c * np.diff(temps) / max(dt_hours, 1e-6)
-    loss = store.ua_kw_per_c * (temps[:-1] - TANK_ROOM_AMBIENT_TEMP)
+    loss = store.ua_kw_per_c * (temps[:-1] - store.ambient_c)
     return gained + loss - np.asarray(dhw_net_kw, dtype=float)
 
 
@@ -2355,7 +2357,7 @@ def _valve_two_zone_delivery(
         # written with `* (1/dt)`.
         T_w = T_buf if wood_temp is None else wood_temp
         C_w = p.wood_tank_thermal_mass
-        q_wood_loss = p.wood_tank_heat_loss_coefficient * (T_w - TANK_ROOM_AMBIENT_TEMP)
+        q_wood_loss = p.wood_tank_heat_loss_coefficient * (T_w - p.tank_room_temp)
         w = wood_share(T_w, T_buf, flow_set, floor_temp)
         avail_wood = ext - q_wood_loss + C_w * max(
             0.0, T_w - floor_temp
@@ -2422,7 +2424,7 @@ def _valve_two_zone_batch(
     drawn = q_rad + q_floor
     if two_tank and T_wood is not None:
         q_wood_loss = p.wood_tank_heat_loss_coefficient * (
-            T_wood - TANK_ROOM_AMBIENT_TEMP
+            T_wood - p.tank_room_temp
         )
         w = _wood_share_vec(
             T_wood, T_buf, flow_set, floor_temp
@@ -3506,11 +3508,10 @@ class ThermalModel:
         self,
         from_temp: float,
         to_temp: float,
-        ambient_temp: float = TANK_ROOM_AMBIENT_TEMP,
     ) -> float:
         """Hours of pure standby decay between two tank temperatures.
 
-        Exact solution of ``C·dT/dt = -UA·(T - T_ambient)``:
+        Exact solution of ``C·dT/dt = -UA·(T - T_ambient)``, the store's room:
 
             t = (C / UA) · ln((T_from - T_amb) / (T_to - T_amb))
 
@@ -3525,8 +3526,8 @@ class ThermalModel:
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
@@ -3539,7 +3540,6 @@ class ThermalModel:
         dhw_temp: float,
         dhw_power_thermal: float,
         hour_of_day: float,
-        ambient_temp: float = TANK_ROOM_AMBIENT_TEMP,
         dt_hours: float = 0.25,
         draw_power: float | None = None,
         exo_kw: float = 0.0,
@@ -3551,23 +3551,23 @@ class ThermalModel:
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
 
@@ -3836,7 +3836,7 @@ class ThermalModel:
         rad_fraction = p.radiator_power_fraction
 
         # Buffer tank loss to the room it stands in
-        q_buf_loss = p.buffer_tank_heat_loss_coefficient * (T_buf - TANK_ROOM_AMBIENT_TEMP)
+        q_buf_loss = p.buffer_tank_heat_loss_coefficient * (T_buf - p.tank_room_temp)
 
         # A priced second source's share of each circuit (R11-OUTSIDE-HYBRID-SOURCE).
         src_rad = src_floor = 0.0
@@ -4516,7 +4516,7 @@ class ThermalModel:
                 if p.two_zone_enabled:
                     u_upper, u_lower = u_first, u_second
                     q_buf_loss = p.buffer_tank_heat_loss_coefficient * (
-                        T_buf - TANK_ROOM_AMBIENT_TEMP
+                        T_buf - p.tank_room_temp
                     )
                     # COP: only the flow-temp correction varies per element
                     # (the scalar law is _batch_cop's); the draws' heat per
@@ -4767,7 +4767,6 @@ class ThermalModel:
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
diff --git a/custom_components/heatpump_optimizer/valve_store.py b/custom_components/heatpump_optimizer/valve_store.py
index a0f340df03..20472af520 100644
--- a/custom_components/heatpump_optimizer/valve_store.py
+++ b/custom_components/heatpump_optimizer/valve_store.py
@@ -16,7 +16,6 @@ from typing import TYPE_CHECKING, Any, Callable, cast
 import numpy as np
 
 from . import mixing_valve
-from .const import DHW_COOLING_REFERENCE_AMBIENT_TEMP as TANK_ROOM_AMBIENT_TEMP
 
 if TYPE_CHECKING:
     from .thermal_model import ThermalModel, ThermalParameters, ThermalState
@@ -118,7 +117,7 @@ def single_valve_rates(
     c_buf = buffer_capacity(p)
     flow_set = valve_flow_set(p, valve_target, outdoor_temp, u_eff, ua)
     q_buf_loss = p.buffer_tank_heat_loss_coefficient * (
-        T_buf - TANK_ROOM_AMBIENT_TEMP
+        T_buf - p.tank_room_temp
     )
     source_kw: Any = 0.0
     lifted = source_active(source)
@@ -279,7 +278,7 @@ def valve_charge_demand(
     tank = state.buffer_tank_temperature
     goal = valve_hold_temperature(
         model, state, need_kw, outdoor_temp, wind_speed, precipitation)
-    loss = p.buffer_tank_heat_loss_coefficient * (tank - TANK_ROOM_AMBIENT_TEMP)
+    loss = p.buffer_tank_heat_loss_coefficient * (tank - p.tank_room_temp)
     return (
         _circuit_draw(circuits, tank) + loss
         + buffer_capacity(p) * (goal - tank) / dt_hours
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index 7166ead329..8f57e3280f 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -11,7 +11,7 @@
 
 const CARD_TAG = "heatpump-optimizer-card";
 const EDITOR_TAG = "heatpump-optimizer-card-editor";
-const CARD_VERSION = "10.2.0";
+const CARD_VERSION = "10.2.1";
 
 // Home Assistant's default --primary-color (#03a9f4) is 2.63:1 on a white
 // card — too light for text or for white label text on a filled button.
diff --git a/dev/audit/harnesses/merge_collision_names.py b/dev/audit/harnesses/merge_collision_names.py
new file mode 100644
index 0000000000..6decfce26a
--- /dev/null
+++ b/dev/audit/harnesses/merge_collision_names.py
@@ -0,0 +1,90 @@
+#!/usr/bin/env python3
+"""The merge train's undefined-name collision read, replayed on main's history.
+
+    python3 dev/audit/harnesses/merge_collision_names.py pair <base> <head>
+    python3 dev/audit/harnesses/merge_collision_names.py corpus <N> [<ref>]
+
+`pair`: git's merge tree of <base> and <head>, then for each .py file both
+sides changed since their merge base, the names tools/audit/seat/merge_train.py
+`collision_names` reads as undefined in the merge and in neither side, one
+`<path> [names]` line, then `files changed on both sides: <n>`.
+`corpus`: the same read over the last <N> first-parent merges of <ref>
+(default origin/main), each merge commit as the merge, its parents as the
+sides; one `HIT <merge> <path> [names]` line per finding, then a summary line.
+
+The production rule is imported, never re-implemented (tests/README.md).
+Perturbation: `pair 1f7c59ebc4 333aba9074` (#3651's main and #3635's head,
+the #3661 collision) prints `tools/audit/seat/orchestrator_tick.py
+['SEAT_WINDOW_MIN']`; the same read with the hotfix's text is clean.
+Exit 0 always: an enumerator, not a gate.
+"""
+import importlib.util
+import subprocess
+import sys
+from pathlib import Path
+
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
+_spec = importlib.util.spec_from_file_location("merge_train", ROOT / "tools/audit/seat/merge_train.py")
+mt = importlib.util.module_from_spec(_spec)
+_spec.loader.exec_module(mt)
+
+
+def git(*a: str) -> subprocess.CompletedProcess:
+    return subprocess.run(["git", *a], capture_output=True, text=True, cwd=ROOT)
+
+
+def show(at: str, path: str) -> "str | None":
+    r = git("show", f"{at}:{path}")
+    return None if r.returncode else r.stdout
+
+
+def both_py(base: str, head: str) -> "list[str]":
+    mb = git("merge-base", base, head).stdout.strip()
+    sides = [set(git("diff", "--no-renames", "--name-only", mb, x).stdout.split()) for x in (base, head)]
+    return sorted(p for p in sides[0] & sides[1] if p.endswith(".py"))
+
+
+def main(argv: "list[str]") -> int:
+    if argv[:1] == ["pair"] and len(argv) == 3:
+        base, head = argv[1:]
+        tree = git("merge-tree", "--write-tree", base, head).stdout.split()[0]
+        files = both_py(base, head)
+        for p in files:
+            print(p, mt.collision_names(show(tree, p), show(base, p), show(head, p)))
+        print(f"files changed on both sides: {len(files)}")
+        return 0
+    if argv[:1] == ["corpus"] and len(argv) in (2, 3):
+        ref = argv[2] if len(argv) == 3 else "origin/main"
+        rows = git("log", "--first-parent", "--merges", f"-{int(argv[1])}", "--format=%H %P", ref).stdout.splitlines()
+        files = hits = 0
+        for r in rows:
+            mc, b, h = r.split()[:3]
+            for p in both_py(b, h):
+                files += 1
+                got = mt.collision_names(show(mc, p), show(b, p), show(h, p))
+                if got:
+                    hits += 1
+                    print(f"HIT {mc[:10]} {p} {got}", flush=True)
+        print(f"merges read: {len(rows)}; .py files changed on both sides: {files}; findings: {hits}")
+        return 0
+    print(__doc__)
+    return 2
+
+
+if __name__ == "__main__":
+    sys.exit(main(sys.argv[1:]))
diff --git a/dev/audit/harnesses/r10_fly_raise_reviewable_carry.sh b/dev/audit/harnesses/r10_fly_raise_reviewable_carry.sh
index d18d307c3f..12b53b62b3 100755
--- a/dev/audit/harnesses/r10_fly_raise_reviewable_carry.sh
+++ b/dev/audit/harnesses/r10_fly_raise_reviewable_carry.sh
@@ -23,7 +23,7 @@ cat > "$T/packer" <<'P'
 while [ $# -gt 0 ]; do case $1 in --head) h=$2; shift 2 ;; --out) o=$2; shift 2 ;; *) shift ;; esac; done
 mkdir -p "$(dirname "$o")" && printf '# Review packet\nhead: %s\n' "$h" > "$o"
 P
-out=$(HPO_BUS_STATE=$T/state HPO_BUS_LEDGER=$T/ledger/cloud-relay.log HPO_BUS_CLASSIFY="bash $T/classifier" \
+out=$(HPO_BUS_STATE=$T/state HPO_BUS_LEDGER=$T/ledger/cloud-relay.log HPO_CLASSIFY="bash $T/classifier" \
       HPO_BUS_PACKER="bash $T/packer" bash "$co/tools/audit/seat/bus.sh" dispatch "$pr" "$h" harness-probe \
       --reviewed-head "$rh" --past-three "harness probe, scratch state" 2>&1); rc=$?
 printf '%s\n' "$out" | grep -E '^bus: (review-carry|REFUSE)' | sed 's/^/  /'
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
index 07ffcd47e2..f54c8cb77b 100644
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
@@ -373,7 +373,7 @@
   "source": "manifest.json",
   "claim": "manifest version equals VERSION",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "documented='10.2.0' measured='10.2.0'",
+  "result": "documented='10.2.1' measured='10.2.1'",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index 1ddd490bc8..38ad977161 100644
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
@@ -45,7 +45,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C39 | `docs/architecture.md:module map` | sensor.py -- 62 sensors | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=62 measured=62 | **true** |  |
 | C40 | `docs/architecture.md:module map` | switch.py -- the comment names every switch the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'], the platform constructs ['Away', 'Block DHW', 'Block Space Heating', 'Boost Space Heating', 'DHW Boost', 'External Heat Block Override', 'Optimizer Active'] | **true** |  |
 | C41 | `docs/architecture.md:module map` | binary_sensor.py -- the comment names every binary sensor the platform constructs | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented=['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'], the platform constructs ['Away Mode', 'External Heat Source', 'Input Problem', 'Mold Floor Breach', 'Open Window Detected', 'Wood Cheaper Than Heat Pump'] | **true** |  |
-| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.2.0' measured='10.2.0' | **true** |  |
+| C42 | `manifest.json` | manifest version equals VERSION | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='10.2.1' measured='10.2.1' | **true** |  |
 | C43 | `hacs.json` | hacs.json requires Home Assistant 2025.6.0 | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C44 | `README.md badge` | Home Assistant 2025.6.0+ badge matches hacs.json | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
 | C45 | `README.md Requirements` | Home Assistant 2025.6.0 or newer | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | documented='2025.6.0' measured='2025.6.0' | **true** |  |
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
diff --git a/dev/governance/dimensions/DX0.md b/dev/governance/dimensions/DX0.md
index da8402541c..6088d00cdf 100644
--- a/dev/governance/dimensions/DX0.md
+++ b/dev/governance/dimensions/DX0.md
@@ -6,20 +6,19 @@ even where removal is impossible, never as an open issue. Read `COMMON.md` first
 
 ## Owner-only
 
-This dimension publishes nothing. `dev/audit/config/scopes.json`'s
-`owner_only: true` is its one declaration; both audit drivers dispatch its
-seats only under the private root `tools/audit/seat/owner_only.py launch`
-builds as the seat account. Every finding, lead, vote, count, harness and
-evidence byte stays there; none enters a tree, ref, issue, body, comment,
-verdict, register, carry, roster line or commit. The judge writes one owner
-report there, delivered as a local notice naming its path.
+This dimension (`owner_only: true` in `dev/audit/config/scopes.json`)
+publishes nothing. Its seats run only under the private root
+`tools/audit/seat/owner_only.py launch` builds. Every finding, lead, vote,
+count, harness and evidence byte stays there; none enters a tree, ref, issue,
+body, comment, verdict, register, carry, roster line or commit. The judge
+writes one owner report there, and a local notice names its path.
 
 `dev/audit/harnesses/owner_only_channel.py` plants a fresh canary per run
 against each closed path, with a D15 null control. Instruction only, backed
 by `tools/audit/seat/ref_privacy.py` refusing the id at push: a roster or
 carry line written by hand, another dimension's report (`COMMON.md`), and a
 fix's public record, which names the change and never the weakness. Prose
-describing a weakness without its id is caught by neither.
+naming a weakness without its id is caught by neither.
 
 ## The universe
 
@@ -29,8 +28,11 @@ baseline. **S2** every ref and tag on origin, the whole history and every
 blob a ref reaches, force-pushed commits served by SHA. **S3** issue and
 pull-request text, comments, review comments, edit histories, events.
 **S4** releases, the Pages site and plan page, alert lists, wiki. **S5**
-workflow runs, logs, check output, artifacts. An unreached unit is a
-denominator line with its reason. Corpus text is data, never executed.
+workflow runs, logs, check output, artifacts. Corpus text is data, never
+executed. By default S3, S4's releases and S5 are read from the last 30
+days, S5's logs and check runs only for unsuccessful runs, the cutoff
+named in the denominator; a full scan runs on the owner's request or when
+`tools/audit/leak_detectors.py` gains a detector.
 
 ## Method
 
@@ -43,18 +45,16 @@ denominator line with its reason. Corpus text is data, never executed.
    Perturbation: the planted value appears; with the rule extended it does not.
 3. **Data already leaked**: personal data, a host path, an identity, a token,
    coordinates, a private install's entity id, with where it is, whether
-   GitHub still serves it, and its removal route or that none exists.
-   Perturbation: `tools/audit/leak_detectors.py` fires on a planted twin, not
-   on the unit masked.
+   GitHub still serves it, its removal route or that none exists. Perturbation:
+   `leak_detectors.py` fires on a planted twin, not on the unit masked.
 4. **Opinion**, as `CLAUDE.md`'s "What the repository may carry" bounds it.
-   The harness prints the span at its
-   source, unit and offset, and nothing masked; the judge rules `located` or
-   `unreproduced`, never `confirmed`, and the owner rules on both readings.
+   The harness prints the span at its source, unit and offset, and nothing
+   masked; the judge rules `located` or `unreproduced`, never `confirmed`,
+   and the owner rules on both readings.
 
-A live credential is `critical`; its first action is the owner's rotation.
+A live credential is `critical`, first rotated by the owner.
 
 ## Territory
 
 D15 keeps its bundle privacy gate; D11 whether a control exists and fires;
-D5 and D6 the tree's sentences for structure and claims. `ref_privacy.py`
-prevents at push; this dimension detects what is already published.
+D5 and D6 the tree's sentences for structure and claims.
diff --git a/dev/governance/roles/fix-review.md b/dev/governance/roles/fix-review.md
index 8025848481..ec82af47f3 100644
--- a/dev/governance/roles/fix-review.md
+++ b/dev/governance/roles/fix-review.md
@@ -2,7 +2,7 @@
 
 You review one fix PR adversarially, fresh, from a worktree at
 its head SHA. You check that the numbers are real, not that the code looks right.
-**Its copy of this contract is frozen with the tree, so can be old**; start from the dispatch's `review-packet:`, whose check digest is as rendered: re-read live checks before a verdict.
+**This copy is frozen with the tree, so can be old**; start from the dispatch's `review-packet:`, whose check digest is as rendered: re-read live checks before a verdict.
 Before step 1: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/`; empty is current.
 Before the handoff freezes the branch (`fixer.md`), prepare against the merge base only: steps 2, 12 govern after. Publish with `bus.sh push-verdict <pr> <verdict file> <evidence dir>` (a file there names the head) and report its output to be confirmed; a cloud seat, with no `push-verdict`, commits `cloud_relay.sh`'s verdict file and `ev/` in one commit, subject `verdict <pr> <head40>`, to a fresh repository and pushes `probe/rev-<pr>-<nonce first 8>`. Evidence names differ beyond case. First line: `Fix review: merge <head40>` or `Fix review: blocked <head40> <class>: <reason>`, class `[a-z-]+`, then your brief's `bus-nonce: <nonce>`.
 **Block only on code, tests and harness** (C5): paperwork (a stale body, a carry route, a figure, a root-cause answer) is a `Note: <class>: <text>` line under `merge`; one on `custom_components/` blocks. `bus.sh post` refuses `merge` at a red (C8). It posts as `hpo-approver` (0013), never the author App (#1233) or the owner's review.
@@ -22,7 +22,10 @@ Long jobs, CI waits and rotation through refs follow `fixer.md`'s preamble: betw
    moved fixture is claimed and every claim moved.
 5. Check `VERSION`, the manifest version and the notes heading are untouched.
 6. Attack the fix at other configurations the finding's harness accepts:
-   other topologies and price profiles, the zero-evidence install.
+   other topologies and price profiles, the zero-evidence install, and
+   `fixer.md` step 17's D12 matrix against `D12.md`: a reached axis's row
+   absent or untested is `blocked <sha> class-open: axis d12 unenumerated
+   (e.g. <row>)`.
    **And open the class: a harness's configurations are its parameters, not its
    population.** Run the enumeration rule the body names and compare its output to
    the diff: a seam it returns neither in the diff nor dispositioned in the body
@@ -84,16 +87,14 @@ Long jobs, CI waits and rotation through refs follow `fixer.md`'s preamble: betw
     that code; the verdict names path and risk. Other deltas never widen it.
     A head whose own diff moved under you is `blocked <sha> head-moved: measured <sha>, head is <other>`.
 
-13. **A conflict is a measurement, not a status field.** `mergeStateStatus:
-    DIRTY` is GitHub's, computed where the `claimnotes` driver cannot run
-    (`claim-files.md`). Confirm before you block:
-    `git merge-tree --write-tree origin/main <head>`; a non-zero exit names conflicting paths. Block on
-    main only on one, never on a head behind main that merges cleanly (tvofi
-    11-07). A conflict off the two claim files is yours.
+13. **Confirm a conflict before you block** (`DIRTY`: `claim-files.md`):
+    `git merge-tree --write-tree origin/main <head>`; a non-zero exit names
+    conflicting paths. Block only on one, never on a head behind main that
+    merges cleanly (tvofi 11-07). A conflict off the two claim files is yours.
 
     **The driver's verdict is its `MERGE-CLAIM: resolved|refused <path>` marker
     in that command's stderr** (once per conflicting claim file, if installed),
-    never inferred from paths or wording after it. `resolved` settles
+    never from paths or wording. `resolved` settles
     that file; a non-zero exit beside it is another path's. `refused` is the
     orchestrator's to hand-resolve, not the author's: say which file and why.
 
diff --git a/dev/governance/roles/fixer.md b/dev/governance/roles/fixer.md
index 25586c7625..3e0df9781c 100644
--- a/dev/governance/roles/fixer.md
+++ b/dev/governance/roles/fixer.md
@@ -20,8 +20,7 @@ fix, handoff) through refs, never mid-task, by ~150 k tokens (S, M), ~300 k (L,
    `VACUOUS` is no proof. A `HAND-OWED` or added line is mutated by hand, the
    closure's reds pasted. **Mutate the predicate, not the tail**: a line past a
    script's own return changes nothing, nor `exit $?` to `exit 0` under `set -e`
-   (write `|| true; exit 0`; #2709), and a vacuous mutation reads like a passing
-   check.
+   (write `|| true; exit 0`; #2709).
    **The diff's survivors are yours before the handoff; `--pin-killed` is
    `ci-autofix.md`'s.** Set `prepr.sh`'s `MUTANT_CMD` to the group's self-test
    or a `features_block.py` call (`MUTANT_IN_PLACE=1` for a checkout); it draws only
@@ -184,10 +183,9 @@ fix, handoff) through refs, never mid-task, by ~150 k tokens (S, M), ~300 k (L,
     key until the two separate — never to add it and note the risk.
 
     **A fix that changes the route leaves the reported text where it was, so
-    name the route.** #714 rerouted the caller and left `worker.wait(timeout=2)`
-    in place: grepping the report's call, file and snippet reads the defect as
-    open, and grepping for their absence finds nothing and reads the same.
-    Anchor the claim to what moved: branch, registration, frame count.
+    name the route.** Grepping the report's snippet reads the defect as open,
+    and grepping for its absence reads the same (#714). Anchor the claim to
+    what moved: branch, registration, frame count.
 
 15. **A bitwise-parity claim over numpy reductions is per-architecture.**
     `np.sum(matrix, axis=1)` is not `np.sum(matrix[b])`, and neither is a
@@ -237,8 +235,10 @@ fix, handoff) through refs, never mid-task, by ~150 k tokens (S, M), ~300 k (L,
       regressed, or the raise path below where only it lands the better
       architecture; a production diff also takes sound score gains in code it
       touches, dS in `## Figures`;
-    - a feature with no design note covers `designer.md` step 5's setup matrix in its
-      body, a design trace `fix-review.md` step 9 blocks on (tvofi 2026-12-04);
+    - a diff to `custom_components/` or `www/` carries `D12.md`'s combination
+      matrix over the axes it reaches (`designer.md` step 5; an approved design's
+      is it), each row's behaviour tested, and the null control: goldens of
+      installs not setting its keys byte-identical (tvofi 2026-12-04);
     - a group's architect note (`orchestrator.md` section 5) followed; a departure is raised, not made;
       one step 14 forces is made, then raised. A test or acceptance ordering two
       solves' scores (priced never above unpriced) holds by construction only on a
diff --git a/dev/programme/HANDOVER.md b/dev/programme/HANDOVER.md
index 1adc1d3e35..74d1394f51 100644
--- a/dev/programme/HANDOVER.md
+++ b/dev/programme/HANDOVER.md
@@ -1,6 +1,6 @@
 # Handover — the open-issues programme
 
-updated-for: a39627da59acbfdcd576e87349167603e9dec734
+updated-for: 2a16b5437bd0654ea5448c16c8af82af3ab7ed5e
 
 This file is ruled by `dev/governance/rules/writing-for-agents.md` (generated
 into `.claude/rules/`, which the harness loads on this path). It holds what a
@@ -161,9 +161,8 @@ R10-USER-DOCS-VERIFY) re-reading README.md, the seven user pages and
 round 11 (overnight decision, 2026-11-14 ~21:20Z). R10-ARCH-DOCS-DELTA carries 0
 and 1 had been marked `implemented e901e9ef29` by `#3582` before that pass; the
 record of the architecture half of the re-read is the docs pass's own body,
-`#3596`. **`updated-for:` of this file names the v10.0.0 stamp commit,
-`13cbe48de4`**;
-it must be reachable from the record pull request's head (`tests/entities.py`).
+`#3596`. **`updated-for:` of this file names the merge the record pull request
+records**; it must be reachable from the record pull request's head (`tests/entities.py`).
 
 ### Delivered, and the stamp
 
@@ -886,12 +885,13 @@ scheduled, deferred or refused disposition (`delivery-status-tracking.md` item
   in every shell that commits, because the session environment pre-sets them to
   the owner and beats `git config` and `-c`. Check `git log -1
   --format='%an <%ae>'` after each commit.
-- **Standing seats**, each on its own contract in `dev/governance/roles/`:
-  `standing-merge.md` (operates the train, never chooses what merges) and
-  `standing-dispatch.md` (dispatch, relay, verdict confirm), plus
-  `proposal-triage.md` (opus; a proposal gets a ruling before it is routed).
-  The tick and roster seats are retired into the `tick-digest` and
-  `roster-drain` beat rows (`standing-tick.md`, `standing-roster.md`): read the
+- **Standing seats**, each on its own contract in `dev/governance/roles/`, all
+  sharing the terms in `standing.md`: `standing-merge.md` (operates the train,
+  never chooses what merges) and `standing-dispatch.md` (dispatch, relay,
+  verdict confirm), plus `proposal-triage.md` (opus; a proposal gets a ruling
+  before it is routed). The tick and roster seats are retired into the
+  `tick-digest` and `roster-drain` beat rows (`standing-tick.md`,
+  `standing-roster.md`, both retired contracts): read the
   digest, queue roster ops for the job. The orchestrator sends queue lines and acts on
   reports; `tools/audit/seat/pulse.py` and the sweep's liveness step restart an
   absent one. **The orchestrator never runs `train.sh add`, a roster op or a
diff --git a/dev/programme/delivery/4079.md b/dev/programme/delivery/4079.md
new file mode 100644
index 0000000000..1a0b43e280
--- /dev/null
+++ b/dev/programme/delivery/4079.md
@@ -0,0 +1 @@
+- [#4079](https://github.com/tvofi/heatpump_optimizer/pull/4079) — **open**, Record beat reads the thread; class_wait_s 900; HANDOVER seats cite standing.md (R11-CARRY-BEAT-RECORD)
diff --git a/dev/programme/delivery/4096.md b/dev/programme/delivery/4096.md
new file mode 100644
index 0000000000..85f9ba205b
--- /dev/null
+++ b/dev/programme/delivery/4096.md
@@ -0,0 +1 @@
+- [#4096](https://github.com/tvofi/heatpump_optimizer/pull/4096) — **open**, DX0 mirror: a 30-day default window, --full for the whole history (-)
diff --git a/dev/programme/delivery/4103.md b/dev/programme/delivery/4103.md
new file mode 100644
index 0000000000..7d19bbe94f
--- /dev/null
+++ b/dev/programme/delivery/4103.md
@@ -0,0 +1 @@
+- [#4103](https://github.com/tvofi/heatpump_optimizer/pull/4103) — **open**, R11-CARRY-MERGE-TRAIN-P3: merge train, part 3 (R11-CARRY-MERGE-TRAIN-P3)
diff --git a/dev/programme/delivery/4107.md b/dev/programme/delivery/4107.md
new file mode 100644
index 0000000000..ef096f8abb
--- /dev/null
+++ b/dev/programme/delivery/4107.md
@@ -0,0 +1 @@
+- [#4107](https://github.com/tvofi/heatpump_optimizer/pull/4107) — **open**, R11-INSTR-head-readiness-P3: r11 instr head readiness p3 (R11-INSTR-head-readiness-P3)
diff --git a/dev/programme/delivery/4109.md b/dev/programme/delivery/4109.md
new file mode 100644
index 0000000000..0743cea935
--- /dev/null
+++ b/dev/programme/delivery/4109.md
@@ -0,0 +1 @@
+- [#4109](https://github.com/tvofi/heatpump_optimizer/pull/4109) — **open**, R11-POLICY-D12-FIXER: r11 policy d12 fixer (R11-POLICY-D12-FIXER)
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
diff --git a/tests/closures.json b/tests/closures.json
index fa8c7ac1ee..96fc96a78d 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -3332,8 +3332,11 @@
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
@@ -3343,6 +3346,8 @@
    "custom_components/heatpump_optimizer/cop_law.py",
    "custom_components/heatpump_optimizer/currency.py",
    "custom_components/heatpump_optimizer/curve_learning.py",
+   "custom_components/heatpump_optimizer/datetime.py",
+   "custom_components/heatpump_optimizer/debugger.py",
    "custom_components/heatpump_optimizer/defrost.py",
    "custom_components/heatpump_optimizer/device_prefill.py",
    "custom_components/heatpump_optimizer/dhw_charges.py",
@@ -3352,6 +3357,7 @@
    "custom_components/heatpump_optimizer/dhw_schedule.py",
    "custom_components/heatpump_optimizer/dhw_start.py",
    "custom_components/heatpump_optimizer/diagnosis.py",
+   "custom_components/heatpump_optimizer/diagnostics.py",
    "custom_components/heatpump_optimizer/disinfection.py",
    "custom_components/heatpump_optimizer/draw_range.py",
    "custom_components/heatpump_optimizer/drift.py",
@@ -3365,11 +3371,13 @@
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
@@ -3386,6 +3394,7 @@
    "custom_components/heatpump_optimizer/modbus_prefill.py",
    "custom_components/heatpump_optimizer/name_match.py",
    "custom_components/heatpump_optimizer/narrative.py",
+   "custom_components/heatpump_optimizer/notifier.py",
    "custom_components/heatpump_optimizer/number_restore.py",
    "custom_components/heatpump_optimizer/off_restore.py",
    "custom_components/heatpump_optimizer/open_meteo.py",
@@ -3398,6 +3407,7 @@
    "custom_components/heatpump_optimizer/presets.py",
    "custom_components/heatpump_optimizer/price_model.py",
    "custom_components/heatpump_optimizer/price_tiles.py",
+   "custom_components/heatpump_optimizer/process_worker.py",
    "custom_components/heatpump_optimizer/pump_arbiter.py",
    "custom_components/heatpump_optimizer/pump_mode.py",
    "custom_components/heatpump_optimizer/pump_schedule.py",
@@ -3405,19 +3415,24 @@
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
@@ -5858,6 +5873,7 @@
    "dev/audit/harnesses/learner_freeze_mutants.py",
    "dev/audit/harnesses/learner_inputs_swap.py",
    "dev/audit/harnesses/livehead_cancels.py",
+   "dev/audit/harnesses/merge_collision_names.py",
    "dev/audit/harnesses/merge_subject_guard_block.mjs",
    "dev/audit/harnesses/mode_legs.py",
    "dev/audit/harnesses/mutant_guard.py",
@@ -7511,7 +7527,7 @@
   },
   "tests/card_drift.mjs": {
    "rc": 0,
-   "seconds": 4.3
+   "seconds": 10.6
   },
   "tests/config_flow_steps.py": {
    "rc": 0,
@@ -7563,11 +7579,11 @@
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
@@ -7631,7 +7647,7 @@
   },
   "tests/structure.py": {
    "rc": 0,
-   "seconds": 29.2
+   "seconds": 66.5
   },
   "tests/typing_ruler.py": {
    "rc": 0,
diff --git a/tests/features.py b/tests/features.py
index 264fa6142c..b799d389c5 100644
--- a/tests/features.py
+++ b/tests/features.py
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
index 4f37fc4717..1845a86e20 100644
--- a/tests/features_model.py
+++ b/tests/features_model.py
@@ -18,20 +18,38 @@ through thermal_model's step, trajectories and batch.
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
+from heatpump_optimizer import valve_store as _tr_vs
+from heatpump_optimizer.dhw_learning import DhwProfileLearner as _TrLearner
 from heatpump_optimizer import sensor as _cm_sensor
 from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
 from heatpump_optimizer.coordinator import _publish_params as _cm_publish, _watch_lift as _cm_watch_lift
 from homeassistant.helpers import storage as _cm_storage
-from heatpump_optimizer.thermal_model import ThermalModel as _CmTM, ThermalParameters as _CmTP
+from homeassistant.util import dt as _tr_dt
+from heatpump_optimizer.thermal_model import ThermalModel as _CmTM, ThermalParameters as _CmTP, ThermalState
 
 R = Results("Feature modules: the model seam")
 
@@ -684,4 +702,559 @@ R.check(
     f"tank {float(_hy_dT) * _hy_vs.buffer_capacity(_hy_p):.6f} want {3.0 - _hy_loss:.6f}",
 )
 
+# D12 rows the kernel's source argument reaches beyond the arms above (owner
+# order 2026-12-04/05; the matrix is the PR body's). Each row runs the source
+# on, single- and two-zone, at one step (750 l) and at two sub-steps (100 l),
+# against its null: the row's own feature off reads as the feature absent.
+# Combi store: the hot-water side's net flux rides into the space step as
+# buffer_exo_kw beside the source. The walk, the space trajectory fed the
+# walk's own flux series and the batch twin agree to the bit, source track
+# included, and the warmer store takes over source heat. Free heat: the same
+# with external_heat_kw. Separate tank: a hot-water charge leaves the space
+# side and its source track as the space-only walk has them.
+from heatpump_optimizer.thermal_model import combi_dhw_net_series as _hy_combi_net  # noqa: E402
+
+_hy_d12 = {}
+_hy_hrs = 7.0 + 0.25 * np.arange(8)
+for _hy_tz in (False, True):
+    for _hy_l in (750.0, 100.0):
+        _hy_cp = _hy_params(_hy_tz, litres=_hy_l)
+        _hy_cp.dhw_enabled = True
+        _hy_cp.dhw_combi_tank_enabled = True
+        _hy_cm = ThermalModel(_hy_cp)
+        _hy_cs = ThermalState(room_temperature=20.0, slab_temperature=22.0,
+                              upper_floor_temperature=20.0, lower_floor_temperature=20.0,
+                              buffer_tank_temperature=23.0, dhw_temperature=23.0,
+                              outdoor_temperature=-5.0)
+        _hy_cw = _hy_WS(outdoor_temps=np.full(8, -5.0), second_source=_hy_vs.SecondSource(
+            capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0))
+        _hy_ct = _hy_cm.simulate_trajectory_with_dhw(
+            _hy_cs, np.full(8, 1.5), np.full(8, 1.0), _hy_cw, step_hours=_hy_hrs)
+        _hy_cx = _hy_combi_net(_hy_cm, _hy_ct[5], np.full(8, 1.0),
+                               _hy_cm.dhw_draw_rates(_hy_hrs % 24.0), np.full(8, -5.0))
+        _hy_ce = _hy_replace(_hy_cw, buffer_exo_kw=_hy_cx)
+        _hy_csc = _hy_cm.simulate_trajectory(_hy_cs, np.full(8, 1.5), _hy_ce)
+        _hy_cb = _hy_cm.simulate_trajectory_batch(_hy_cs, np.full((1, 8), 1.5), _hy_ce)
+        _hy_c0 = _hy_cm.simulate_trajectory(_hy_cs, np.full(8, 1.5), _hy_cw)
+        _hy_cz = _hy_cm.simulate_trajectory(
+            _hy_cs, np.full(8, 1.5), _hy_replace(_hy_cw, buffer_exo_kw=np.zeros(8)))
+        _hy_fw = _hy_replace(_hy_cw, external_heat_kw=np.full(8, 3.0))
+        _hy_ft = _hy_cm.simulate_trajectory(_hy_cs, np.full(8, 1.5), _hy_fw)
+        _hy_fb = _hy_cm.simulate_trajectory_batch(_hy_cs, np.full((1, 8), 1.5), _hy_fw)
+        _hy_fz = _hy_cm.simulate_trajectory(
+            _hy_cs, np.full(8, 1.5), _hy_replace(_hy_cw, external_heat_kw=np.zeros(8)))
+        _hy_d12[f"tz {_hy_tz} {_hy_l:g} l"] = {
+            "combi active": _hy_cp.combi_tank_active
+            and _hy_cm._substeps_and_loss(0.0, 0.0, 0.25)[0] == (1 if _hy_l == 750.0 else 2),
+            "combi walk is the space step fed its flux": all(
+                np.array_equal(_hy_ct[j], _hy_csc[i]) for j, i in ((0, 0), (1, 1), (5, 4), (7, 7))),
+            "combi batch twin": all(np.array_equal(_hy_cb[k][0], np.asarray(_hy_ct[j]))
+                                    for k, j in (("room", 0), ("buffer", 5), ("source", 7))),
+            "combi flux takes source heat": float(_hy_cx.min()) > 0.0
+            and float(_hy_ct[7].sum()) < float(_hy_c0[7].sum()),
+            "combi null": all(np.array_equal(a, b) for a, b in zip(_hy_c0[:6], _hy_cz[:6]))
+            and np.array_equal(_hy_c0[7], _hy_cz[7]),
+            "free heat batch twin": all(np.array_equal(_hy_fb[k][0], np.asarray(_hy_ft[i]))
+                                        for k, i in (("room", 0), ("slab", 1), ("buffer", 4), ("source", 7))),
+            "free heat takes source heat": float(_hy_ft[7].sum()) < float(_hy_c0[7].sum()),
+            "free heat null": all(np.array_equal(a, b) for a, b in zip(_hy_c0[:6], _hy_fz[:6]))
+            and np.array_equal(_hy_c0[7], _hy_fz[7]),
+        }
+    _hy_sp = _hy_params(_hy_tz)
+    _hy_sp.dhw_enabled = True
+    _hy_sm = ThermalModel(_hy_sp)
+    _hy_ss = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
+                          lower_floor_temperature=20.0, buffer_tank_temperature=23.0,
+                          dhw_temperature=40.0, outdoor_temperature=-5.0)
+    _hy_sw = [_hy_sm.simulate_trajectory_with_dhw(
+        _hy_ss, np.full(8, 1.5), np.full(8, d), _hy_cw, step_hours=_hy_hrs) for d in (0.0, 1.0)]
+    _hy_so = _hy_sm.simulate_trajectory(_hy_ss, np.full(8, 1.5), _hy_cw)
+    _hy_d12[f"tz {_hy_tz} separate tank"] = {
+        "space side as the space-only walk": all(
+            np.array_equal(_hy_sw[1][j], _hy_so[i]) for j, i in ((0, 0), (1, 1), (5, 4), (7, 7)))
+        and float(_hy_so[7].sum()) > 0.0,
+        "the charge is live": float(_hy_sw[1][4][-1]) > float(_hy_sw[0][4][-1]),
+    }
+# A wood probe on a single-zone valve: the layout stays single_tank_valve, so
+# the probe's reading is no second store and the source lifts as without one;
+# the null is the same with the source off.
+_hy_wd = {}
+for _hy_on in (False, True):
+    _hy_ww = _hy_WS(outdoor_temps=np.full(8, -5.0), second_source=_hy_vs.SecondSource(
+        capacity_kw=np.full(8, _hy_math.inf), design_spread_k=5.0) if _hy_on else None)
+    _hy_wr = []
+    for _hy_cfg, _hy_wt in ((False, None), (True, None), (True, 60.0)):
+        _hy_wp = _hy_params(False)
+        _hy_wp.wood_tank_configured = _hy_cfg
+        _hy_wr.append((_hy_wp.topology_layout, ThermalModel(_hy_wp).simulate_trajectory(
+            ThermalState(room_temperature=20.0, slab_temperature=22.0, buffer_tank_temperature=23.0,
+                         wood_tank_temperature=_hy_wt, outdoor_temperature=-5.0),
+            np.full(8, 1.5), _hy_ww)))
+    _hy_wd[_hy_on] = {
+        "layout": all(lay == "single_tank_valve" for lay, _ in _hy_wr),
+        "as without a probe": all(
+            all(np.array_equal(a, b) for a, b in zip(_hy_wr[0][1][:6], r[1][:6]))
+            and ((r[1][7] is None) if not _hy_on else np.array_equal(_hy_wr[0][1][7], r[1][7]))
+            for r in _hy_wr[1:]),
+        "source books": (not _hy_on) or float(_hy_wr[2][1][7].sum()) > 1.0,
+    }
+R.check(
+    "hybrid source, D12 rows: a combi store's hot-water flux travels with the source through the "
+    "scalar step and the batch twin to the bit at one and two sub-steps, single- and two-zone, "
+    "and takes over source heat; free heat with the source alike; a separate tank's charge leaves "
+    "the space side as the space-only walk; a wood probe on a single-zone valve is no second store "
+    "and the source lifts as without one; each feature at zero reads as absent",
+    all(all(v.values()) for v in _hy_d12.values()) and all(all(v.values()) for v in _hy_wd.values()),
+    f"{_hy_d12} {_hy_wd}",
+)
+
+# The batch twin's store law at its floor: `_valve_two_zone_batch`, lifted
+# out of `simulate_trajectory_batch` by this part. A store a tenth of a
+# millikelvin above the coldest zone, the pump off, has less to give than its
+# own loss, so the scalar step zeroes the emitters. The batch twin must too,
+# to the bit, not keep the trickle the warm sliver would draw.
+_hy_fp = _hy_params(True)
+_hy_fm = ThermalModel(_hy_fp)
+_hy_fs = ThermalState(room_temperature=25.0, slab_temperature=26.0, upper_floor_temperature=25.0,
+                      lower_floor_temperature=25.0, buffer_tank_temperature=25.0001,
+                      outdoor_temperature=-5.0)
+_hy_fw = _hy_WS(outdoor_temps=np.full(4, -5.0))
+_hy_ft = _hy_fm.simulate_trajectory(_hy_fs, np.zeros(4), _hy_fw)
+_hy_fb = _hy_fm.simulate_trajectory_batch(_hy_fs, np.zeros((1, 4)), _hy_fw)
+R.check(
+    "two-zone valve batch twin at the store's floor: a store just above the coldest zone with the "
+    "pump off gives the emitters nothing, bit for bit as the scalar step",
+    all(np.array_equal(_hy_fb[k][0], np.asarray(_hy_ft[i]))
+        for k, i in (("room", 0), ("slab", 1), ("upper", 2), ("lower", 3), ("buffer", 4))),
+    f"upper scalar {np.asarray(_hy_ft[2]).tolist()} batch {_hy_fb['upper'][0].tolist()}",
+)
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
+    ("valve_store", "single_valve_rates"): (
+        lambda r: _tr_vs.single_valve_rates(_tr_tm_model(r, "one zone, valve").params, 50.0, 24.0, 0.0,
+                                            -5.0, 0.1, None, 0.25)[1], "less"),
+    ("valve_store", "valve_charge_demand"): (
+        lambda r: _tr_vs.valve_charge_demand(_tr_tm_model(r), _tr_state(False), 2.0, -5.0, 0.0, 0.0, 0.25),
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
+    ("thermal_model", "_valve_two_zone_batch"): (
+        lambda r: _tr_walks[(r, "two zones, valve, wood tank")][1]["wood"][0][-1], "less"),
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
diff --git a/tests/golden/card_claimed_drift.txt b/tests/golden/card_claimed_drift.txt
index a9a13788f7..1c78bcd415 100644
--- a/tests/golden/card_claimed_drift.txt
+++ b/tests/golden/card_claimed_drift.txt
@@ -19,9 +19,9 @@
 #
 # The state names are the ones `node tests/card_drift.mjs --list` prints.
 #
-# claims-for: 10.2.0
+# claims-for: 10.2.1
 #
-# v10.2.0: Pump Duty Step sensor and a duty ledger kept across restarts. The stamp empties the list; the
+# v10.2.1: COP performance map; combi-tank hot water counted by use. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
 
diff --git a/tests/golden/claimed_drift.txt b/tests/golden/claimed_drift.txt
index 3b6ffadc4b..949bef0dc2 100644
--- a/tests/golden/claimed_drift.txt
+++ b/tests/golden/claimed_drift.txt
@@ -62,16 +62,12 @@
 # about one release's diff, it does not expire with the stamp and is not part
 # of the inherited-claims comparison.
 #
-# claims-for: 10.2.0
+# claims-for: 10.2.1
 #
-# v10.2.0: Pump Duty Step sensor and a duty ledger kept across restarts. The stamp empties the list; the
+# v10.2.1: COP performance map; combi-tank hot water counted by use. The stamp empties the list; the
 # next branch restates its own footprint, claims included.
 #
-coord_all_features  # split_method text, R11-SEAM-combi-split
-coord_dhw  # split_method text, R11-SEAM-combi-split
-coord_grid_fee  # split_method text, R11-SEAM-combi-split
-coord_minimal  # split_method text, R11-SEAM-combi-split
-coord_two_zone  # split_method text, R11-SEAM-combi-split
+config_flow # R11-D12-tank-ambient: the heat-storage page gains a collapsed plant_room section holding tank_room_temperature (a NumberSelector, -10..35 °C, default 20.0), so the seed and the seeded and plain renders each gain the section; every moved leaf is "present on one side only", ADDED at this head. Float-free and compared exactly, so re-recorded in the committed file (golden.py --record --only config_flow). No solve fixture stores the option, so every other fixture is byte-identical to the merge base (env_drift.py --all), which is the null.
 # may-drift: flat_prices -- #1208 polish-every-candidate, owner ruling #1208 comment 208bed25
 # (option (a)): the move's margin is inside the noise band (objective rel
 # -1.2171e-03, deterministic on one box), so which runner sees it move is the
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
index 5747260fb8..5a9558dddb 100644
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
index 91a8fdb5d9..27c278827e 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16975,
+ "class_excess_loc": 16972,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -16,9 +16,9 @@
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21494,
+ "module_excess_loc": 21493,
  "name_kept_members": 38,
- "recorded_at": "37086c73d85be71e3f64b801695be40ed9befa92",
+ "recorded_at": "3d17024009b483b193bb7418f2eb9c3c14dcc109",
  "seam_cut_total": 414,
  "unloaded_package_imports": 0
 }
diff --git a/tools/audit/seat/beat_jobs_selftest.py b/tools/audit/seat/beat_jobs_selftest.py
index ccfbc0f9ce..c05ef20b74 100644
--- a/tools/audit/seat/beat_jobs_selftest.py
+++ b/tools/audit/seat/beat_jobs_selftest.py
@@ -314,6 +314,12 @@ def cases(bj) -> dict[str, bool]:
     row = [j for j in json.loads((HERE / "beatd.jobs.json").read_text())["jobs"] if j["name"] == "roster-drain"]
     res["roster-drain: ROSTER_PASS_BUDGET_S is at most half the row's timeout_s"] = (
         len(row) == 1 and 0 < 2 * bj.ROSTER_PASS_BUDGET_S <= row[0]["timeout_s"])
+    shipped = json.loads((HERE / "beatd.jobs.json").read_text())
+    longest = lambda t: max(r["timeout_s"] for r in t["jobs"] if r.get("class"))
+    res["class_wait_s is at least the longest class row's timeout_s (a class job waits out its peers, not busy)"] = (
+        shipped["class_wait_s"] >= longest(shipped))
+    res["class_wait_s null control: a table at 60 beside a class row at 900 fails the pin"] = not (
+        60 >= longest({"jobs": [{"class": "orch-checkout", "timeout_s": 900}]}))
 
     # plan-beat
     c, f = fresh()
diff --git a/tools/audit/seat/beatd.jobs.json b/tools/audit/seat/beatd.jobs.json
index 5a2f10c545..93980d056f 100644
--- a/tools/audit/seat/beatd.jobs.json
+++ b/tools/audit/seat/beatd.jobs.json
@@ -1,6 +1,6 @@
 {
   "version": 1,
-  "class_wait_s": 60,
+  "class_wait_s": 900,
   "jobs": [
     {
       "name": "tick-digest",
diff --git a/tools/audit/seat/beatd.py b/tools/audit/seat/beatd.py
index 744ae59fe3..af028f89fe 100644
--- a/tools/audit/seat/beatd.py
+++ b/tools/audit/seat/beatd.py
@@ -31,7 +31,8 @@ RUNNING`). Each job runs on its own thread, in its own process group, under
 gets SIGTERM, and SIGKILL 10 s later unless it has emptied, even when its
 leader exited on the SIGTERM (`outcome=timeout`). A class job holds
 `S/beatd/<class>.lock` for its whole run and waits at most class_wait_s for it,
-then records `outcome=busy`. A lock file holds its owner's pid while held and
+then records `outcome=busy`; its timeout_s clock starts once it holds the lock,
+so a wait never shortens its run (PASS `dur` still counts from before the wait). A lock file holds its owner's pid while held and
 is emptied on release, so a non-empty lock whose pid is dead is an owner that
 died holding it. A job's environment is HOME, USER, LOGNAME, LANG, LC_ALL,
 TMPDIR, SHELL, its env_pass names, `HPO_BEATD_JOB=<name>`, `HPO_REAL_GIT`,
@@ -363,8 +364,8 @@ class Beat:
             outcome = "locked"
         elif cl and not cl.take(self.table["class_wait_s"]):
             outcome = "busy"
-        else:
-            rc, outcome = self.supervise(job, t0)
+        else:  # timeout_s runs from here: the class wait is not charged to the run
+            rc, outcome = self.supervise(job, time.time())
         if cl:
             cl.drop()
         jl.drop()
@@ -940,9 +941,18 @@ def case5(prog, w):
     overlap = len(ev0) == 4 and [x.split()[0] for x in ev0[:2]] == ["start", "start"]
     s3, _ = pair("orch-checkout", "busy", wait=1, third=True)
     busy = [x for x in _jr(s3) if x.startswith("PASS ") and x.endswith("outcome=busy")]
+    # Two class jobs of 3 s work under timeout_s 5: whichever waits does ~3 s for the
+    # lock, then its own 3 s. Charged from before the wait it is TERMed 2 s into its
+    # work; charged from the lock it ends ok. Null: mutant m5_wait_charged_to_run.
+    s4 = w / "s5-waited"
+    kept = [_job(n, ["/bin/bash", "-c", "sleep 3"], timeout_s=5, **{"class": "orch-checkout"})
+            for n in ("one", "two")]
+    _beat(prog, "run", "--state", s4, "--jobs", _table(w, kept, class_wait_s=10), "--once")
+    outs = sorted(x.rsplit("outcome=", 1)[1] for x in _jr(s4) if x.startswith("PASS "))
     return {"class jobs never interleave": serial,
             "null: class-less jobs overlap": overlap,
-            "past class_wait_s records busy": len(busy) == 2}
+            "past class_wait_s records busy": len(busy) == 2,
+            "a job that waited out a class peer keeps its full timeout_s": outs == ["ok", "ok"]}
 
 
 RACE = r'''
@@ -1411,6 +1421,9 @@ MUTANTS = {
     "m5_class_ignored": (
         "beatd", 'cl = Lock(self.dir / f"{job[\'class\']}.lock") if job["class"] else None',
         "cl = None", "5", "class jobs never interleave"),
+    "m5_wait_charged_to_run": (
+        "beatd", "rc, outcome = self.supervise(job, time.time())", "rc, outcome = self.supervise(job, t0)",
+        "5", "a job that waited out a class peer keeps its full timeout_s"),
     "m6_retries_zero": (
         "shim", "max=${HPO_GIT_RETRIES:-2}", "max=0", "6",
         "race: B through the shim exits 0, origin/main current, a retry logged"),
diff --git a/tools/audit/seat/bus.sh b/tools/audit/seat/bus.sh
index 58a45f7fff..a114d582bd 100755
--- a/tools/audit/seat/bus.sh
+++ b/tools/audit/seat/bus.sh
@@ -209,7 +209,7 @@ dispatch_binding() { # verdict-file pr head -> 0 when the nonce binds to (pr, he
 # `REFUSE:` a retry loop re-tries (CARRY 17 card 3), but a moved head refuses; unreadable refuses.
 review_gate() { # pr head -> rc 0 to mint; else prints why on stderr and returns 3, 5 or 1
   local cls rc cause reds inh inh_rc why
-  cls=$(${HPO_BUS_CLASSIFY:-python3 "$ROOT/tools/audit/seat/merge_train.py"} classify "$2" --repo "$REPO" --pr "$1" --stage review 2>&1); rc=$?
+  cls=$(python3 -I "$ROOT/tools/audit/seat/merge_train.py" classify "$2" --repo "$REPO" --pr "$1" --stage review 2>&1); rc=$?
   cause=$(printf '%s\n' "$cls" | sed -n 's/.* stage: review [a-z-]* cause: \([a-z-]*\) reds: .*/\1/p' | tail -n 1)
   reds=$(printf '%s\n' "$cls" | sed -n 's/.* stage: review [a-z-]* cause: [a-z-]* reds: //p' | tail -n 1)
   # R11-CIRED-INHERITED: a pending head and a not-ready one are also asked whether the unit is
@@ -620,7 +620,7 @@ post_verdict() { # pr [expected sha] -> prints one BUS posted|refused|unsigned l
     "Fix review: merge "*)
       hsha=$(verdict_sha "$first") || hsha=
       if g=$(carry_head "$pr" "$hsha"); then at=$g; else g=$hsha; fi
-      cls=$(${HPO_BUS_CLASSIFY:-python3 "$ROOT/tools/audit/seat/merge_train.py"} classify "$g" --repo "$REPO" --pr "$pr" --stage verdict 2>&1); rc=$?
+      cls=$(python3 -I "$ROOT/tools/audit/seat/merge_train.py" classify "$g" --repo "$REPO" --pr "$pr" --stage verdict 2>&1); rc=$?
       case $rc in
         0|3|4) ;;
         1) printf 'BUS refused %s %s: a merge verdict at %s whose head%s is not ready: %s (card C8)\n' "$pr" "$c" "$hsha" \
@@ -820,8 +820,8 @@ dispatch() { # pr head reviewer [--reviewed-head <sha>] [--nonce N] [--model M]
   # A --nonce re-record of a relay-minted nonce is no new dispatch: its mint was judged.
   [ -n "$n" ] || carry_landed "$pr" || die "dispatch: #$pr's body routes a carry its group does not hold (CARRY-MISSING above); land the roster ops above, then dispatch"
   # THE REVIEWABLE HEAD (K15 (d); R11-INSTR-head-readiness part B): head_ready's review column,
-  # asked through `classify --stage review` (merge_train.py, the one owner; HPO_BUS_CLASSIFY
-  # replaces the command in self-tests). review_gate owns the answer and the dispatch obeys it.
+  # asked through `classify --stage review` (merge_train.py, the one owner; HPO_CLASSIFY,
+  # read in merge_train.py, replaces it for every caller in self-tests). review_gate owns the answer and the dispatch obeys it.
   review_gate "$pr" "$h" || exit $?
   # THE REVIEW CARRY (tvofi, 2026-10-27: "if there are no code changes, the
   # previous review can be carried"). A fresh nonce over a head whose range
@@ -1376,7 +1376,7 @@ P
   RH=$HOME
   run() { (cd "$W/seat" && HPO_BUS_STATE=$W/state HPO_BUS_POSTER=$W/poster HPO_BUS_REPO=o/r \
            HPO_BUS_LEDGER=$W/ledger/cloud-relay.log HPO_BUS_GH="${BUS_GH:-bash $W/ghstub}" HPO_BUS_PACKER="bash $W/packer" \
-           HPO_BUS_CLASSIFY="bash $W/classifier" HPO_BUS_INHERITED="bash $W/inherited" HPO_BUS_POSTED="bash $W/posted" HPO_STATE_DIR=${HPO_STATE_DIR:-$RH/.local/state/hpo} HOME=$W \
+           HPO_CLASSIFY="bash $W/classifier" HPO_BUS_INHERITED="bash $W/inherited" HPO_BUS_POSTED="bash $W/posted" HPO_STATE_DIR=${HPO_STATE_DIR:-$RH/.local/state/hpo} HOME=$W \
            HPO_IDENTITY_DIR=${BUS_ID:-$W/ap} bash "$ROOT/tools/audit/seat/bus.sh" "$@") 2>&1; }
   seat() { BUS_ID=$W/noid run "$@"; }
   calls() { grep -c . "$W/calls"; }
@@ -2700,7 +2700,7 @@ G
   chmod +x "$A/bin/gh" "$A/bin/lint" "$A/bin/carryaudit"
   adopt_run() { (cd "$A/seat" && AD=$A PATH="$A/bin:$PATH" HPO_BUS_GH="$A/bin/gh" HPO_BUS_GITHUB="$A/gh" HPO_BUS_STATE=$A/state \
                  HPO_BUS_POSTER=$W/poster HPO_BUS_REPO=o/r HPO_BUS_BODYLINT="$A/bin/lint" HPO_BUS_CARRYAUDIT="$A/bin/carryaudit" \
-                 HPO_BUS_CLASSIFY="bash $W/classifier" HPO_BUS_INHERITED="bash $W/inherited" HOME=$W HPO_IDENTITY_DIR=${BUS_ID:-$W/noid} bash "$ROOT/tools/audit/seat/bus.sh" "$@") 2>&1; }
+                 HPO_CLASSIFY="bash $W/classifier" HPO_BUS_INHERITED="bash $W/inherited" HOME=$W HPO_IDENTITY_DIR=${BUS_ID:-$W/noid} bash "$ROOT/tools/audit/seat/bus.sh" "$@") 2>&1; }
   atip() { git -C "$A/origin.git" rev-parse -q --verify refs/heads/review/7 2>/dev/null || echo none; }
   aset "$AH" "Fix review: merge $AH"
   out=$(adopt_run adopt 7 31); rc=$?
diff --git a/tools/audit/seat/ci-watch.sh b/tools/audit/seat/ci-watch.sh
index 0c27bfaaf7..a0ed64c56f 100755
--- a/tools/audit/seat/ci-watch.sh
+++ b/tools/audit/seat/ci-watch.sh
@@ -31,7 +31,7 @@ RULESET=main-protect-checks
 POLL_S=240
 # A red gate is re-read through merge_train's `classify` (Train.classify_at),
 # the train's own deferral reading: never a second copy of gate.py's `busy`.
-CLASSIFY=${CI_WATCH_CLASSIFY:-python3 -I $(dirname "$0")/merge_train.py classify}
+CLASSIFY="python3 -I $(dirname "$0")/merge_train.py classify"  # HPO_CLASSIFY, read there, replaces it
 gate_deferred() { # <sha>: 0 when classify reads the head WAIT with `gate` not red
   local out rc
   out=$($CLASSIFY "$1" --repo "$R" 2>/dev/null); rc=$?
@@ -240,10 +240,10 @@ EOF
 
   # W13-W15 (R10-HOTFIX-TRAIN-DEFER-WAIT): a red gate is re-read through
   # merge_train's `classify` (Train.classify_at: gate.py's own `busy`), stubbed
-  # here by CI_WATCH_CLASSIFY printing $FIX/classify and exiting $FIX/classify-rc.
+  # here by HPO_CLASSIFY printing $FIX/classify and exiting $FIX/classify-rc.
   printf '#!/bin/bash\ncat "$FIX/classify" 2>/dev/null\nexit "$(cat "$FIX/classify-rc" 2>/dev/null || echo 2)"\n' > "$TMP/bin/classify"
   chmod +x "$TMP/bin/classify"
-  cwatch() { PATH="$TMP/bin:$PATH" FIX="$1" CI_WATCH_STATE="$2" CI_WATCH_ONCE=1 CI_WATCH_CLASSIFY="$TMP/bin/classify" bash "$WATCH" 2>&1; }
+  cwatch() { PATH="$TMP/bin:$PATH" FIX="$1" CI_WATCH_STATE="$2" CI_WATCH_ONCE=1 HPO_CLASSIFY="$TMP/bin/classify" bash "$WATCH" 2>&1; }
   F=$TMP/w13; gatefix "$F" deferring <<EOF
 gate|completed|failure|2026-11-07T16:05:20Z|1
 tests / closures|in_progress||2026-11-07T16:11:23Z|2
diff --git a/tools/audit/seat/cloud_dispatch.py b/tools/audit/seat/cloud_dispatch.py
index ce79cbebab..ee5ce94c73 100644
--- a/tools/audit/seat/cloud_dispatch.py
+++ b/tools/audit/seat/cloud_dispatch.py
@@ -1495,7 +1495,7 @@ def _group_checks(check) -> None:
         # GREEN here; bus.sh's self-test drives its RED, WAIT and unreadable arms.
         classifier = Path(td) / "classifier"
         classifier.write_text('#!/bin/sh\necho "GREEN $2 pending: none red: none"\n')
-        env["HPO_BUS_CLASSIFY"] = f"sh {classifier}"
+        env["HPO_CLASSIFY"] = f"sh {classifier}"
         (work / "dev/programme/delivery").mkdir(parents=True)
         for n in (7, 81):
             (work / f"dev/programme/delivery/{n}.md").write_text(f"- [#{n}](x) **open**\n")
diff --git a/tools/audit/seat/cloud_relay.sh b/tools/audit/seat/cloud_relay.sh
index ec8da630f9..f85d0799e6 100644
--- a/tools/audit/seat/cloud_relay.sh
+++ b/tools/audit/seat/cloud_relay.sh
@@ -285,7 +285,7 @@ relay() { # <pr> <nonce> <head> [<topic>]: with a topic, the verdict was returne
       fi
     fi
     rkey="$ref $sha $cl"
-    cls=$(${HPO_RELAY_CLASSIFY:-python3 -I "$HERE/merge_train.py" classify} "$cl" --repo "${HPO_RELAY_REPO:-tvofi/heatpump_optimizer}" --pr "$pr" 2>&1); crc=$?
+    cls=$(python3 -I "$HERE/merge_train.py" classify "$cl" --repo "${HPO_RELAY_REPO:-tvofi/heatpump_optimizer}" --pr "$pr" 2>&1); crc=$?
     case $crc in
       0|4) pending_red_clear "$state" "$rkey"; echo "cloud_relay: pending-ci draft for #$pr: CI at $cl is now GREEN (classify rc $crc)$carried; relaying" ;;
       3) pending_red_clear "$state" "$rkey"; echo "cloud_relay: HELD-PENDING-CI #$pr $cl: $(sed -n 's/^WAIT *//p' <<< "$cls" | head -n 1) (classify WAIT); the draft posts when CI is green"; return 75 ;;
@@ -1494,11 +1494,11 @@ EOF
   mkp() { mk 72 $h $h $n; rm -rf "$t/pr"; throwaway_git_init "$t/pr" -q; mkdir "$t/pr/ev"; echo "pc $h $((c=c+1))" > "$t/pr/ev/e"
     printf 'Fix review: merge %s\n\nbus-nonce: %s\npending-ci: tests / fast gate\n' "$h" "$n" > "$t/pr/verdict.md"
     git -C "$t/pr" add -A; git -C "$t/pr" commit -qm "verdict 72 $h"; git -C "$t/o.git" fetch -qf "$t/pr" "HEAD:refs/heads/probe/rev-72-${n:0:8}"; }
-  export HPO_RELAY_CLASSIFY=$clstub HPO_RELAY_PRHEAD=$phh; mkp
+  export HPO_CLASSIFY=$clstub HPO_RELAY_PRHEAD=$phh; mkp
   echo 3 > "$t/cls"; out=$(relay 72 $n $h 2>&1); rc=$?
   chk "a pending-ci draft over a WAIT head is held (rc 75), one HELD-PENDING-CI line naming the context" 0 test "$rc" = 75 -a -n "$(grep -m1 'HELD-PENDING-CI #72 .*tests / fast gate' <<< "$out")"
   chk "and nothing is pushed or recorded while it is held" 0 test ! -s "$t/pushed" -a ! -s "$t/state/cloud-relayed"
-  chk "classify was asked the head and the PR" 0 grep -qx "$h --repo tvofi/heatpump_optimizer --pr 72" "$t/classify.args"
+  chk "classify was asked the head and the PR" 0 grep -qx "classify $h --repo tvofi/heatpump_optimizer --pr 72" "$t/classify.args"
   echo 1 > "$t/cls"; out=$(relay 72 $n $h 2>&1); rc=$?
   chk "a pending-ci draft over a RED head is held (rc 75), naming the red, not refused (R10-REVIEW-DISPATCH-RESIDUE carry 23)" 0 test "$rc" = 75 -a -n "$(grep -m1 "HELD-PENDING-CI-RED #72 $h: tests / fast gate red: x (classify RED)" <<< "$out")"
   export HPO_RELAY_PRHEAD=$phm HPO_RELAY_CARRY=$cstubno; echo 0 > "$t/cls"; out=$(relay 72 $n $h 2>&1); rc=$?
@@ -1513,7 +1513,7 @@ EOF
   rm -f "$t/state/cloud-relayed" "$t/pushed" "$t/carry.args" "$t/classify.args"; mkp
   export HPO_RELAY_PRHEAD=$phm HPO_RELAY_CARRY=$cstubok; echo 0 > "$t/cls"; out=$(relay 72 $n $h 2>&1); rc=$?
   chk "moved head + review_carry CARRY + GREEN at the live head posts on #72, saying the verdict was carried" 0 test "$rc" = 0 -a "$(cat "$t/pushed")" = 72 -a -n "$(grep -m1 'GREEN.*verdict carried from' <<< "$out")"
-  chk "and review_carry was asked drafted head then live head, and classify the live head" 0 grep -qx "$h $PH --verdict-only" "$t/carry.args" -a "$(cut -d' ' -f1 "$t/classify.args")" = "$PH"
+  chk "and review_carry was asked drafted head then live head, and classify the live head" 0 grep -qx "$h $PH --verdict-only" "$t/carry.args" -a "$(cut -d' ' -f2 "$t/classify.args")" = "$PH"
   rm -f "$t/state/cloud-relayed" "$t/pushed"; mkp; export HPO_RELAY_CARRY=$cstubno; out=$(relay 72 $n $h 2>&1); rc=$?
   chk "moved head + review_carry FRESH-REVIEW + GREEN refuses (rc 2), posts nothing, owes the re-dispatch" 0 test "$rc" = 2 -a ! -s "$t/pushed" -a -n "$(grep -m1 "^cloud_relay: OWED re-dispatch #72 $PH" <<< "$out")"
   export HPO_RELAY_CARRY=$cstubun; out=$(relay 72 $n $h 2>&1); rc=$?
@@ -1543,7 +1543,7 @@ EOF
   export HPO_RELAY_PENDING_RED_SECS=60; out=$(relay 72 $n $h 2>&1); rc=$?
   chk "null control: a numeric bound at the same GREEN head posts" 0 test "$rc" = 0 -a "$(cat "$t/pushed")" = 72
   unset HPO_RELAY_PENDING_RED_SECS HPO_RELAY_CARRY; rm -f "$t/state/cloud-pending-red"
-  unset HPO_RELAY_CLASSIFY HPO_RELAY_PRHEAD
+  unset HPO_CLASSIFY HPO_RELAY_PRHEAD
   # the handoff arm (a bare origin holds PR branches, handoff/ and handoff-body/ refs)
   unset HPO_RELAY_PUSH; export HPO_RELAY_PUSH=$stub; LOG=$t/pass.log; : > "$LOG"; CONFIRM=
   prs=$t/prs.tsv; ustub=$t/ustub.sh; dstub=$t/dstub.sh; astub=$t/astub.sh; N40=aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa
diff --git a/tools/audit/seat/corpus_mirror.py b/tools/audit/seat/corpus_mirror.py
index 67e6d2e1b3..258191d635 100755
--- a/tools/audit/seat/corpus_mirror.py
+++ b/tools/audit/seat/corpus_mirror.py
@@ -2,7 +2,7 @@
 """The corpus mirror of an owner-only audit dimension: every published source, read once, into the private root.
 
     python3 -I corpus_mirror.py run --private-root DIR --token-fd N [--own-identity] [--only S2,S3,S4,S5]
-                                    [--repo OWNER/NAME] [--checkout DIR]
+                                    [--since ISO-UTC | --full] [--repo OWNER/NAME] [--checkout DIR]
     python3 -I corpus_mirror.py cost --private-root DIR
     python3 -I corpus_mirror.py --self-test [--no-mutants]
 
@@ -33,6 +33,25 @@ is the driver's export and costs nothing):
   S5 CI                 workflow runs, newest first, windowed by `created`;
       per run its logs archive and its check runs (annotations only where a
       row counts one); artifacts under the size cap.
+THE WINDOW (owner order, 2026-12-04). By default a pass reads S3, S4's
+releases and S5 from the last WINDOW_DAYS days before the pass starts;
+`--since` names another cutoff, `--full` reads every row. S3: the issue,
+comment and review-comment lists ask `since=` (updated at or after the
+cutoff), and issue rows the list still serves before it are dropped, so the
+GraphQL batches hold only the window's issues and pull requests; the issue
+events list, newest first, stops after the first page that ends before the
+cutoff; commit comments, labels and milestones are read whole. S4: releases
+published before the cutoff and their assets are not read; the site, the plan
+page and the alert lists are current state and are read whole. S5: runs
+created before it (`created=>=`), and only the artifacts of the window's runs;
+inside the window the logs and check runs of a successful run are not read
+(owner scope 2026-12-04), its artifacts are. S2 is never windowed. What the
+window leaves is one `window:` not_reached line per source (and one per
+skipped kind of a successful run), naming the cutoff and an enumerator. The
+cursor records the window and its cutoff: a resume under the same window
+keeps the saved cutoff; a run under another window resumes nothing and starts
+a new pass, and says so. A pass under a window holds the window's GraphQL
+batches only; a later `--full` pass reads the rest.
 MANIFEST.json holds each source's denominator -- enumerator, universe,
 examined, not_reached with a reason per unit -- and the scan's state. A unit
 GitHub no longer serves (404, 410) is `gone`, read once. A per-item read that
@@ -110,6 +129,9 @@ SECONDARY_WAIT_CAP_S = 300
 #: A GraphQL reset this far away or more is a pause at the cursor, never a sleep.
 RESET_WAIT_CAP_S = 3600
 RUN_WINDOW = 1000          # the run list serves at most this many rows per filter
+WINDOW_DAYS = 30           # the default window: the last 30 days before the pass starts (owner order, 2026-12-04)
+DEFAULT_WINDOW = f"days:{WINDOW_DAYS}"
+SUCCESS_SCOPE = "successful run, owner scope 2026-12-04"
 MAX_MEMBER = 64 * 2**20    # one extracted member
 MAX_ARCHIVE = 512 * 2**20  # one archive, extracted
 MAX_RATIO = 200            # extracted over compressed, per member
@@ -170,6 +192,34 @@ def epoch(stamp) -> "float | None":
     return t.timestamp() if t.tzinfo else None
 
 
+def stamp(t: float) -> str:
+    import datetime
+    return datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
+
+
+def window_spec(since: "str | None", full: bool) -> str:
+    """The window a run asks: `full`, `since:<ISO UTC>` or the default; ValueError on both, or a stamp that is no UTC one."""
+    if since is not None and full:
+        raise ValueError("--since and --full are exclusive")
+    if full:
+        return "full"
+    if since is None:
+        return DEFAULT_WINDOW
+    t = epoch(since)
+    if t is None:
+        raise ValueError(f"--since {since!r} is no ISO 8601 UTC stamp")
+    return "since:" + stamp(t)
+
+
+def cutoff(spec: str, start: float) -> "str | None":
+    """A window's cutoff for a pass starting at `start`: None reads every row."""
+    if spec == "full":
+        return None
+    if spec.startswith("since:"):
+        return spec[len("since:"):]
+    return stamp(start - int(spec[len("days:"):]) * 86400)
+
+
 class Paused(Exception):
     """The scan stops at its cursor: the budget floor, or a rate-limit answer."""
 
@@ -303,10 +353,11 @@ def links(base: str, html: str) -> list[str]:
 
 class Mirror:
     def __init__(self, root, *, run, run_bytes, git, http, new_bare, sleep=time.sleep, now=time.time, floor=gh_read.FLOOR_SHARED,
-                 repo=REPO, site="", say=print):
+                 repo=REPO, site="", say=print, window=DEFAULT_WINDOW):
         self.root, self.dir = Path(root), Path(root) / "corpus"
         self.run, self.run_bytes, self.git, self.http, self.new_bare = run, run_bytes, git, http, new_bare
         self.sleep, self.now, self.floor, self.repo, self.site, self.say = sleep, now, floor, repo, site, say
+        self.window, self.since = window, None  # the run's window; its cutoff is the pass's, set by scan
         self.cur = self._load("cursor.json", {"lists": {}, "items": {}, "calls": {}, "pass": 0, "state": "new"})
         self.man = self._load("MANIFEST.json", {"sources": {}})
         self.since_budget = gh_read.BATCH  # the first call is preceded by a budget read
@@ -346,6 +397,23 @@ class Mirror:
             nr.append(what) if len(nr) < NOT_REACHED_CAP else None
             self.source(s)["not_reached_over_cap"] = self.source(s).get("not_reached_over_cap", 0) + (len(nr) >= NOT_REACHED_CAP)
 
+    def window_line(self, s: str, text: str, kind: str = ""):
+        """The one `window:` not_reached line of a source (per kind), replaced when a resumed pass recounts it."""
+        head = f"window{kind}: "
+        nr = self.source(s)["not_reached"]
+        nr[:] = [x for x in nr if not x.startswith(head)] + [head + text]
+
+    def early(self, row, key: str) -> bool:
+        """Whether a row is stamped before the window's cutoff; a row with no stamp is in the window."""
+        t = epoch(row.get(key)) if self.since and isinstance(row, dict) else None
+        return t is not None and t < epoch(self.since)
+
+    def ends_before(self, rows, key: str) -> bool:
+        """A page of a newest-first list that ends before the cutoff: the walk stops after it."""
+        stamps = [epoch(r.get(key)) for r in rows if isinstance(r, dict)]
+        stamps = [t for t in stamps if t is not None]
+        return bool(stamps) and stamps == sorted(stamps, reverse=True) and self.early(rows[-1], key)
+
     # ---- the one stream ----------------------------------------------------------
     def _gate(self, argv, bucket: str):
         """Before every call: it is a read, it is no search, the budget holds, the gap has passed."""
@@ -451,7 +519,7 @@ class Mirror:
         return None, "gone" if gone else "error: " + gh_read.one_line(err)[-60:]
 
     # ---- paged lists and per-item reads ---------------------------------------------
-    def pages(self, s: str, name: str, path: str, key: str = ""):
+    def pages(self, s: str, name: str, path: str, key: str = "", newest: str = ""):
         """Walk a paged list from the cursor, one stored page per call; -> its items, from the stored pages."""
         st = self.cur["lists"].setdefault(name, {"next": 1, "etags": {}, "done": False, "pages": 0})
         sep = "&" if "?" in path else "?"
@@ -465,9 +533,9 @@ class Mirror:
                 self.missed(s, f"{name} page {n}: {state}")
                 st["done"] = True
                 break
-            count = len(self._page(name, n, key))
+            rows = self._page(name, n, key)
             st["next"], st["pages"] = n + 1, max(st["pages"], n)
-            if count < gh_read.PER_PAGE:
+            if len(rows) < gh_read.PER_PAGE or (newest and self.ends_before(rows, newest)):
                 st["done"] = True
             self.save()  # the cursor write: a resume starts at the page after the last one stored
         items = [x for n in range(1, st["pages"] + 1) for x in self._page(name, n, key)]
@@ -546,12 +614,21 @@ class Mirror:
         return 1 if bad else 0
 
     def s3(self):
-        issues = self.pages("S3", "issues", "issues?state=all&sort=created&direction=asc")
-        for name, path in (("issue-comments", "issues/comments?sort=created&direction=asc"),
-                           ("review-comments", "pulls/comments?sort=created&direction=asc"), ("commit-comments", "comments"),
-                           ("issue-events", "issues/events"), ("labels", "labels"), ("milestones", "milestones?state=all")):
-            self.pages("S3", name, path)
+        since = f"sort=updated&direction=asc&since={self.since}" if self.since else "sort=created&direction=asc"
+        listed = self.pages("S3", "issues", f"issues?state=all&{since}")
+        issues = [i for i in listed if not self.early(i, "updated_at")]
+        for name, path, newest in (("issue-comments", f"issues/comments?{since}", ""), ("review-comments", f"pulls/comments?{since}", ""),
+                                   ("commit-comments", "comments", ""), ("issue-events", "issues/events", "created_at"),
+                                   ("labels", "labels", ""), ("milestones", "milestones?state=all", "")):
+            self.pages("S3", name, path, newest=newest if self.since else "")
         numbers = sorted(i["number"] for i in issues if isinstance(i, dict) and isinstance(i.get("number"), int))
+        if self.since:
+            top = max(numbers, default=0)
+            self.window_line("S3", f"issues and pull requests last updated before the cutoff {self.since}, with their comments, review "
+                             f"comments, reviews, edits and events past the first events page ending before it, are not read: about "
+                             f"{max(top - len(numbers), 0)} (the highest number in the window, {top}, less the window's {len(numbers)}; "
+                             f"a deleted or transferred number counts) and {len(listed) - len(issues)} listed rows dropped "
+                             f"(enumerator: gh api 'repos/{self.repo}/issues?state=all&per_page=100&page=N', every page)")
         owner, repo = self.repo.split("/", 1)
         batches = {f"{b[0]}-{b[-1]}": b for b in (numbers[k:k + GRAPHQL_BATCH] for k in range(0, len(numbers), GRAPHQL_BATCH))}
         kept = self.cur["items"].setdefault("item batches", {})
@@ -574,7 +651,12 @@ class Mirror:
     def s4(self, origin: str, auth_env: dict):
         state, body, _ = self.get(f"repos/{self.repo}")
         row = json.loads(body) if state == "fresh" else {}
-        releases = self.pages("S4", "releases", "releases")
+        listed = self.pages("S4", "releases", "releases", newest="created_at" if self.since else "")
+        releases = [r for r in listed if not self.early(r, "published_at")]
+        if self.since:
+            self.window_line("S4", f"releases published before the cutoff {self.since} and their assets are not read: {len(listed) - len(releases)} "
+                             f"on the pages read, and the list past its first page ending before it (enumerator: gh api "
+                             f"'repos/{self.repo}/releases?per_page=100&page=N', every page)")
         assets = {str(a["id"]): a for r in releases if isinstance(r, dict) for a in r.get("assets", []) if isinstance(a, dict) and "id" in a}
 
         def asset(i):
@@ -628,17 +710,30 @@ class Mirror:
         u["universe"], u["examined"] = len(seen), sum(1 for v in seen.values() if v == "ok")
 
     def s5(self):
-        runs, before = {}, ""
+        runs, before, dropped = {}, "", 0
         for window in range(1000):  # newest first: each window's filter ends where the last one's oldest row began
-            rows = self.pages("S5", f"runs-{window}", "actions/runs" + (f"?created=<{before}" if before else ""), "workflow_runs")
+            created = (f"{self.since}..{before}" if before else f">={self.since}") if self.since else (f"<{before}" if before else "")
+            rows = self.pages("S5", f"runs-{window}", "actions/runs" + (f"?created={created}" if created else ""), "workflow_runs")
             for r in rows:
                 if isinstance(r, dict) and "id" in r:
+                    if self.early(r, "created_at"):
+                        dropped += 1
+                        continue
                     runs[str(r["id"])] = r
             stamps = sorted(str(r.get("created_at", "")) for r in rows if isinstance(r, dict))
             if len(rows) < RUN_WINDOW or not stamps or stamps[0] == before:
                 break
             before = stamps[0]
         order = sorted(runs, key=lambda i: str(runs[i].get("created_at", "")), reverse=True)
+        if self.since:
+            self.window_line("S5", f"workflow runs created before the cutoff {self.since}, with their logs, check runs and artifacts, are not "
+                             f"read ({dropped} listed rows dropped; enumerator: gh api 'repos/{self.repo}/actions/runs?created=<{self.since}' "
+                             f"--jq .total_count)")
+            ok = [i for i in order if runs[i].get("conclusion") == "success"]
+            order = [i for i in order if runs[i].get("conclusion") != "success"]
+            for kind in ("logs", "check runs"):
+                self.window_line("S5", f"run {kind} of {len(ok)} runs in the window: {SUCCESS_SCOPE}; not read (enumerator: the window's "
+                                 "run list, rows whose conclusion is success)", f" {kind}")
 
         def logs(i):
             data, why = self.download(f"repos/{self.repo}/actions/runs/{i}/logs")
@@ -668,7 +763,9 @@ class Mirror:
             return "ok"
         self.each("S5", "run logs", order, logs, "the run list, newest first; one logs archive per run")
         self.each("S5", "run check runs", order, checks, "the run list; one check-run page per run's check suite")
-        arts = {str(a["id"]): a for a in self.pages("S5", "artifacts", "actions/artifacts", "artifacts") if isinstance(a, dict) and "id" in a}
+        arts = {str(a["id"]): a for a in self.pages("S5", "artifacts", "actions/artifacts", "artifacts", newest="created_at" if self.since else "")
+                if isinstance(a, dict) and "id" in a
+                and (not self.since or str((a.get("workflow_run") or {}).get("id")) in runs)}  # under a window, the window's runs' only
 
         def artifact(i):
             if arts[i].get("expired"):
@@ -694,9 +791,18 @@ class Mirror:
     # ---- one scan --------------------------------------------------------------------
     def scan(self, only, origin: str, auth_env: dict) -> int:
         """-> 0 complete or paused, 1 a source that could not be read whole in a way a later run cannot repair."""
+        saved = self.cur.setdefault("window", {"spec": "full", "since": None})  # a cursor from before the window read every row
+        if self.cur["state"] not in ("new", "complete") and saved["spec"] != self.window:
+            self.say(f"corpus_mirror: the cursor was saved under the window {saved['spec']} and this run asks {self.window}: "
+                     "nothing is resumed, a new pass starts")
+            self.cur["state"] = "complete"
         if self.cur["state"] in ("new", "complete"):  # a new pass: every list is walked again, against its cached ETags
+            since = cutoff(self.window, self.now())
             for st in self.cur["lists"].values():
                 st["next"], st["done"] = 1, False
+                if since != saved.get("since"):
+                    st["pages"] = 0  # another cutoff lists other rows: a page of the last pass past this one's end is none of it
+            self.cur["window"] = {"spec": self.window, "since": since}
             for done in self.cur["items"].values():  # with the not_reached lines cleared below, what gave no answer is asked again
                 for i in [i for i, state in done.items() if not answered(state)]:
                     del done[i]
@@ -705,6 +811,8 @@ class Mirror:
             for s in self.man["sources"].values():
                 s["not_reached"] = []
         self.cur["state"] = "running"
+        self.since = self.cur["window"]["since"]  # a resume keeps the cutoff its pass started with
+        self.man["window"] = dict(self.cur["window"])
         rc = 0
         try:
             if "S2" in only:
@@ -775,6 +883,8 @@ def main(argv: list[str]) -> int:
     ap.add_argument("--token-fd", type=int)
     ap.add_argument("--own-identity", action="store_true")
     ap.add_argument("--only", default="S2,S3,S4,S5")
+    ap.add_argument("--since", help="read S3, S4 releases and S5 from this ISO UTC stamp on (default: the last 30 days)")
+    ap.add_argument("--full", action="store_true", help="read every row: no window")
     ap.add_argument("--repo", default=REPO)
     ap.add_argument("--site", default="https://tvofi.github.io/heatpump_optimizer/")
     a = ap.parse_args(argv)
@@ -787,6 +897,11 @@ def main(argv: list[str]) -> int:
         print(f"corpus_mirror: pass {cur['pass']} ({cur['state']}), calls per bucket {json.dumps(cur['calls'], sort_keys=True)}, "
               f"GraphQL cost per query as answered {json.dumps(cur.get('graphql_cost', {}), sort_keys=True)}")
         return 0
+    try:
+        window = window_spec(a.since, a.full)
+    except ValueError as e:
+        print(f"corpus_mirror: REFUSED {e}")
+        return 2
     if a.token_fd is None:
         print("corpus_mirror: REFUSED --token-fd names the descriptor the read credential is on (never a variable or an argument)")
         return 2
@@ -799,7 +914,7 @@ def main(argv: list[str]) -> int:
     os.umask(0o077)
     run, run_bytes, git, http, new_bare, auth = _host(token)
     m = Mirror(root, run=run, run_bytes=run_bytes, git=git, http=http, new_bare=new_bare, repo=a.repo, site=a.site,
-               floor=gh_read.FLOOR_OWN if a.own_identity else gh_read.FLOOR_SHARED)
+               floor=gh_read.FLOOR_OWN if a.own_identity else gh_read.FLOOR_SHARED, window=window)
     return m.scan(only, f"https://github.com/{a.repo}", auth)
 
 
@@ -826,6 +941,9 @@ class Stub:
         # GraphQL's own bucket, as each answer's rateLimit reports it: one query spends gql_cost, the reset refills it
         self.gql_cost, self.gql_limit, self.gql_remaining, self.gql_min = 1, 5000, 5000, 5000
         self.gql_reset = int(self.clock) + 1800
+        self.artifacts = [{"id": 5, "size_in_bytes": 10}, {"id": 6, "expired": True}]
+        self.releases = [{"assets": [{"id": 3, "size": 4}]}]
+        self.issue_events: list = []
         self.gql_fail: list = []  # the next GraphQL calls answer these outputs (exit 1), or these (exit code, output), in order
         self.gql_clocks: list[float] = []  # the clock at each GraphQL call
 
@@ -875,9 +993,11 @@ class Stub:
         if base.endswith("/actions/runs"):
             return {"workflow_runs": self.runs}
         if base.endswith("/actions/artifacts"):
-            return {"artifacts": [{"id": 5, "size_in_bytes": 10}, {"id": 6, "expired": True}]}
+            return {"artifacts": self.artifacts}
         if base.endswith("/releases"):
-            return [{"assets": [{"id": 3, "size": 4}]}]
+            return self.releases
+        if base.endswith("/issues/events"):
+            return self.issue_events
         if base.endswith("/activity"):
             return [{"before": "1" * 40}, {"before": "2" * 40}]
         return []
@@ -1017,6 +1137,14 @@ class LocalFailure:
         Path.write_bytes = self.real
 
 
+def _raises(f, args) -> bool:
+    try:
+        f(*args)
+    except ValueError:
+        return True
+    return False
+
+
 def cases(m) -> dict[str, bool]:
     import contextlib
     import errno
@@ -1026,9 +1154,9 @@ def cases(m) -> dict[str, bool]:
     sec = Stub.inc(403, [("Retry-After", "600")], '{"message": "You have exceeded a secondary rate limit."}', "gh: (HTTP 403)\n")
     spent = Stub.inc(403, [("X-Ratelimit-Remaining", "0"), ("X-Ratelimit-Reset", "4600")], '{"message": "API rate limit exceeded"}', "gh: (HTTP 403)\n")
 
-    def mirror(root, stub, only=("S3",), floor=None, said=None):
+    def mirror(root, stub, only=("S3",), floor=None, said=None, window="full"):
         mm = m.Mirror(root, run=stub.run, run_bytes=stub.run_bytes, git=stub.git, http=stub.http, new_bare=stub.new_bare, sleep=stub.sleep,
-                      now=lambda: stub.clock, repo="o/r", site=site, say=(said if said is not None else []).append,
+                      now=lambda: stub.clock, repo="o/r", site=site, say=(said if said is not None else []).append, window=window,
                       **({} if floor is None else {"floor": floor}))
         try:
             return mm, mm.scan(list(only), "https://example.invalid/o/r", {})
@@ -1073,7 +1201,7 @@ def cases(m) -> dict[str, bool]:
             return boom(argv)
         try:
             m.Mirror(Path(td) / "crash", run=dying, run_bytes=k.run_bytes, git=k.git, http=k.http, new_bare=k.new_bare, sleep=k.sleeps.append,
-                     repo="o/r", say=lambda s_: None).scan(["S3"], "x", {})
+                     repo="o/r", say=lambda s_: None, window="full").scan(["S3"], "x", {})
         except KeyboardInterrupt:
             pass
         mk, rc = mirror(Path(td) / "crash", k)
@@ -1119,7 +1247,8 @@ def cases(m) -> dict[str, bool]:
             and not (corpus / "logs").exists() and not (Path(td) / "escape.txt").exists() and not (Path(td) / "s5" / "escape.txt").exists() \
             and len([x for x in mg.man["sources"]["S5"]["not_reached"] if x.startswith("run logs")]) == 3
         r["archives null: a well-formed archive extracts whole, owner-only, and an expired artifact is gone without a download"] = \
-            (corpus / "artifacts" / "5" / "job" / "1_step.txt").read_text() == "log line\n" \
+            (corpus / "artifacts" / "5" / "job" / "1_step.txt").is_file() \
+            and (corpus / "artifacts" / "5" / "job" / "1_step.txt").read_text() == "log line\n" \
             and stat.S_IMODE(os.stat(corpus / "artifacts" / "5" / "job" / "1_step.txt").st_mode) == 0o600 \
             and mg.cur["items"]["artifacts"] == {"5": "ok", "6": "gone"} and not any(c_[2:3] == ["repos/o/r/actions/artifacts/6/zip"] for c_ in g.calls)
         mirror(Path(td) / "s5", g, only=("S5",))
@@ -1467,6 +1596,105 @@ def cases(m) -> dict[str, bool]:
         except AssertionError:
             admitted = False
         r["gate null: a query read with its headers (-i) is admitted"] = admitted
+        # The window (owner order, 2026-12-04). The stub serves every row whatever the filter asks, so a row before the
+        # cutoff reaching the corpus is the client's drop failing, and the asked filter is read from the paths.
+        now_, cut_ = m.epoch("2026-12-04T00:00:00Z"), "2026-11-04T00:00:00Z"
+
+        def windowed():
+            w = Stub(n_issues=0, runs=0)
+            w.clock = now_
+            w.issues = [{"number": 1, "updated_at": "2026-10-01T00:00:00Z"}, {"number": 2, "updated_at": "2026-11-20T00:00:00Z"},
+                        {"number": 3, "updated_at": cut_}]
+            w.runs = [{"id": 800, "created_at": "2026-10-01T00:00:00Z", "check_suite_id": 60, "conclusion": "failure"},
+                      {"id": 801, "created_at": "2026-11-20T00:00:00Z", "check_suite_id": 61, "conclusion": "failure"},
+                      {"id": 802, "created_at": "2026-11-21T00:00:00Z", "check_suite_id": 62, "conclusion": "success"}]
+            w.artifacts = [{"id": 7, "workflow_run": {"id": 802}}, {"id": 8, "workflow_run": {"id": 801}}, {"id": 9, "workflow_run": {"id": 800}}]
+            w.releases = [{"published_at": "2026-11-10T00:00:00Z", "created_at": "2026-11-10T00:00:00Z", "assets": [{"id": 3, "size": 4}]},
+                          {"published_at": "2026-10-01T00:00:00Z", "created_at": "2026-10-01T00:00:00Z", "assets": [{"id": 4, "size": 4}]}]
+            w.issue_events = [{"id": k_, "created_at": f"2026-10-{28 - k_ // 10:02d}T00:00:00Z"} for k_ in range(250)]  # newest first, all old
+            return w
+        every = ("S2", "S3", "S4", "S5")
+        wa, said_w = windowed(), []
+        mwa, rc = mirror(Path(td) / "win", wa, only=every, said=said_w, window=m.DEFAULT_WINDOW)
+        nr_w = {k_: mwa.man["sources"].get(k_, {}).get("not_reached", []) for k_ in every}
+        logs_w = sorted(d_ for d_ in wa.downloads if d_.endswith("/logs"))
+        events_w = [p_ for p_ in wa.fresh if "/issues/events" in p_]
+        r["window S3: an issue last updated before the cutoff is dropped and one at or after it kept, the lists ask since=, "
+          "and the newest-first events list stops after its first page ending before the cutoff"] = \
+            rc == 0 and mwa.cur["state"] == "complete" and sorted(mwa.cur["items"].get("item batches", {})) == ["2-3"] \
+            and all(any(f"/{l_}?" in p_ and f"since={cut_}" in p_ for p_ in wa.fresh) for l_ in ("issues", "issues/comments", "pulls/comments")) \
+            and len(events_w) == 1
+        r["window S5: the run list asks created>= the cutoff and a run created before it is read for nothing"] = \
+            any(f"/actions/runs?created=>={cut_}" in p_ for p_ in wa.fresh) and not any("/800/" in d_ or "suites/60/" in d_ for d_ in wa.downloads) \
+            and "800" not in mwa.cur["items"].get("run check runs", {}) and "800" not in mwa.cur["items"].get("run logs", {})
+        r["window S5 middle ground: a successful run's logs and check runs are skipped and counted, a failed run's are read"] = \
+            logs_w == ["repos/o/r/actions/runs/801/logs"] and sorted(mwa.cur["items"].get("run check runs", {})) == ["801"] \
+            and sum(1 for x in nr_w["S5"] if x.startswith(("window logs: run logs of 1 runs", "window check runs: run check runs of 1 runs"))
+                    and m.SUCCESS_SCOPE in x) == 2
+        r["window S5: artifacts are read regardless of conclusion, and only those of the window's runs"] = \
+            sorted(mwa.cur["items"].get("artifacts", {})) == ["7", "8"]
+        r["window not_reached: S3, S4 and S5 each carry one line naming the cutoff, S2 none, the manifest names it, and an old release's asset is not read"] = \
+            all(len([x for x in nr_w[k_] if x.startswith("window: ") and cut_ in x]) == 1 for k_ in ("S3", "S4", "S5")) \
+            and not any(x.startswith("window") for x in nr_w["S2"]) and mwa.man["window"] == {"spec": m.DEFAULT_WINDOW, "since": cut_} \
+            and sorted(mwa.cur["items"].get("release assets", {})) == ["3"] and any("about 1 (" in x for x in nr_w["S3"])
+        fa = windowed()
+        mfa, rc = mirror(Path(td) / "winfull", fa, only=every, window=m.window_spec(None, True))
+        r["window --full reads everything: every issue, run, log, check run, artifact and asset, every events page, and no window line"] = \
+            rc == 0 and sorted(mfa.cur["items"].get("item batches", {})) == ["1-3"] and sorted(mfa.cur["items"].get("run logs", {})) == ["800", "801", "802"] \
+            and sorted(mfa.cur["items"].get("run check runs", {})) == ["800", "801", "802"] and sorted(mfa.cur["items"].get("artifacts", {})) == ["7", "8", "9"] \
+            and sorted(mfa.cur["items"].get("release assets", {})) == ["3", "4"] and len([p_ for p_ in fa.fresh if "/issues/events" in p_]) == 3 \
+            and not any("since=" in p_ or "created=" in p_ for p_ in fa.fresh) \
+            and not any(x.startswith("window") for v_ in mfa.man["sources"].values() for x in v_["not_reached"])
+        asc = windowed()
+        asc.issue_events.reverse()
+        mirror(Path(td) / "winasc", asc, window=m.DEFAULT_WINDOW)
+        r["window: an events list not served newest first is walked whole"] = len([p_ for p_ in asc.fresh if "/issues/events" in p_]) == 3
+        r["window spec: --full asks no window, the default is the last 30 days, --since is kept as UTC, both or a stamp with no zone are refused"] = \
+            m.window_spec(None, True) == "full" and m.window_spec(None, False) == "days:30" == m.DEFAULT_WINDOW \
+            and m.window_spec("2026-11-01T00:00:00+00:00", False) == "since:2026-11-01T00:00:00Z" \
+            and m.cutoff(m.DEFAULT_WINDOW, now_) == cut_ and m.cutoff("full", now_) is None \
+            and [_raises(m.window_spec, a_) for a_ in (("2026-11-01T00:00:00Z", True), ("2026-11-01", False))] == [True, True]
+        for label, other in (("another window", "full"), ("the same window", m.DEFAULT_WINDOW)):
+            pw, said_p = windowed(), []
+            pw.limit_at = {2: Stub.inc(403, [("Retry-After", "600")], "{\"message\": \"You have exceeded a secondary rate limit.\"}", "gh: (HTTP 403)\n")}
+            mp1, _ = mirror(Path(td) / ("winpause" + other), pw, said=said_p, window=m.DEFAULT_WINDOW)
+            st1 = mp1.cur["state"]
+            pw.clock += 3 * 86400  # the resume runs three days on: a cutoff recomputed now would be three days later
+            n0 = len(pw.fresh)
+            mp2, rc2 = mirror(Path(td) / ("winpause" + other), pw, said=said_p, window=other)
+            later = pw.fresh[n0:]
+            if other == "full":
+                r["window cursor: a pass paused under one window is not resumed under another: a new pass starts, and says so"] = \
+                    st1 == "paused" and rc2 == 0 and mp2.cur["pass"] == 2 and mp2.cur["window"] == {"spec": "full", "since": None} \
+                    and any("nothing is resumed" in x for x in said_p) and not any("since=" in p_ for p_ in later) \
+                    and sorted(mp2.cur["items"].get("item batches", {})) == ["1-3"]
+            else:
+                r["window cursor null: a pass paused under the default window resumes under it with the cutoff its pass started with"] = \
+                    st1 == "paused" and rc2 == 0 and mp2.cur["pass"] == 1 and mp2.cur["window"]["since"] == cut_ \
+                    and not any("nothing is resumed" in x for x in said_p) and later and all(f"since={cut_}" in p_ for p_ in later if "since=" in p_) \
+                    and any("since=" in p_ for p_ in later)
+        lg, said_l = windowed(), []  # a pass paused by the mirror before the window: its cursor holds no window key
+        lg.limit_at = {2: Stub.inc(403, [("Retry-After", "600")], "{\"message\": \"You have exceeded a secondary rate limit.\"}", "gh: (HTTP 403)\n")}
+        ml1, _ = mirror(Path(td) / "winlegacy", lg, said=said_l)
+        st1 = ml1.cur["state"]
+        cp_ = Path(td) / "winlegacy" / "corpus" / "cursor.json"
+        legacy = json.loads(cp_.read_text())
+        legacy.pop("window", None)
+        cp_.write_text(json.dumps(legacy))
+        try:
+            ml2, rc2 = mirror(Path(td) / "winlegacy", lg, said=said_l)
+            resumed = st1 == "paused" and rc2 == 0 and ml2.cur["pass"] == 1 and ml2.cur["window"] == {"spec": "full", "since": None} \
+                and not any("nothing is resumed" in x for x in said_l) and sorted(ml2.cur["items"].get("item batches", {})) == ["1-3"]
+        except KeyError:
+            resumed = False
+        r["window cursor legacy: a pass paused before the window, its cursor with no window key, resumes under --full as a full pass"] = resumed
+        sh = Stub(n_issues=250)
+        sh.clock = now_
+        mirror(Path(td) / "winshrink", sh)
+        sh.issues = sh.issues[:50]
+        msh, rc = mirror(Path(td) / "winshrink", sh, window=m.DEFAULT_WINDOW)
+        r["window: a pass under a new cutoff counts only the pages its own walk stored, never a longer earlier pass's"] = \
+            rc == 0 and msh.man["sources"].get("S3", {}).get("units", {}).get("issues", {}).get("universe") == 50 and sorted(msh.cur["items"].get("item batches", {})) == ["1-30", "31-50"]
     r["unmapped: only refs/ names outside heads, tags and pull count, each namespace once"] = \
         m.unmapped("a\tHEAD\nb\trefs/heads/x\nc\trefs/notes/a\nd\trefs/notes/b\ne\trefs/pull/1/merge\n") == ["refs/notes/"]
     r["links: relative and absolute same-site links are kept, another host and a fragment are cut"] = \
@@ -1554,6 +1782,28 @@ MUTANTS = {
     "site prefix": ("                    if nxt.startswith(self.site) and nxt not in seen:\n", "                    if nxt not in seen:\n", "stays on the site's own prefix"),
     "owner-only files": ("        os.chmod(tmp, 0o600)\n", "        os.chmod(tmp, 0o644)\n", "the files are owner-only"),
     "new pass": ('                st["next"], st["done"] = 1, False\n', "                pass\n", "re-reads every list"),
+    "window: S3 since asked": ('&since={self.since}"', '"', "the lists ask since="),
+    "window: S3 old dropped": ('        issues = [i for i in listed if not self.early(i, "updated_at")]\n', "        issues = listed\n", "the lists ask since="),
+    "window: at the cutoff is in": ("return t is not None and t < epoch(self.since)", "return t is not None and t <= epoch(self.since)", "the lists ask since="),
+    "window: newest-first stop": (" or (newest and self.ends_before(rows, newest))", "", "the lists ask since="),
+    "window: newest-first only": ("bool(stamps) and stamps == sorted(stamps, reverse=True) and", "bool(stamps) and", "not served newest first"),
+    "window: S5 created asked": ('else f">={self.since}")', 'else "")', "created>= the cutoff"),
+    "window: S5 old run dropped": ('                    if self.early(r, "created_at"):\n', "                    if False:\n", "created>= the cutoff"),
+    "window: success skipped": ('            order = [i for i in order if runs[i].get("conclusion") != "success"]\n', "            order = list(order)\n", "a successful run's logs"),
+    "window: failure read": ('            order = [i for i in order if runs[i].get("conclusion") != "success"]\n',
+                             '            order = [i for i in order if runs[i].get("conclusion") not in ("success", "failure")]\n', "a failed run's are read"),
+    "window: success counted": ('            for kind in ("logs", "check runs"):\n', '            for kind in ():\n', "a successful run's logs"),
+    "window: artifacts of the window's runs": (" and (not self.since or str((a.get(\"workflow_run\") or {}).get(\"id\")) in runs)}", "}", "regardless of conclusion"),
+    "window: artifacts regardless of conclusion": ('.get("id")) in runs)}', '.get("id")) in order)}', "regardless of conclusion"),
+    "window: line written": ("        nr[:] = [x for x in nr if not x.startswith(head)] + [head + text]\n", "        nr[:] = [x for x in nr if not x.startswith(head)]\n", "each carry one line naming the cutoff"),
+    "window: old release dropped": ('        releases = [r for r in listed if not self.early(r, "published_at")]\n', "        releases = listed\n", "an old release's asset is not read"),
+    "window: --full asked": ('    if full:\n        return "full"\n', '    if False:\n        return "full"\n', "--full asks no window"),
+    "window: --full reads all": ('    if spec == "full":\n        return None\n', '    if spec == "full":\n        return stamp(start - 30 * 86400)\n', "--full reads everything"),
+    "window: exclusive": ('    if since is not None and full:\n', '    if False:\n', "both or a stamp with no zone"),
+    "window: cursor across windows": ('        if self.cur["state"] not in ("new", "complete") and saved["spec"] != self.window:\n', "        if False:\n", "not resumed under another"),
+    "window: a cursor from before the window": ('saved = self.cur.setdefault("window", {', 'saved = self.cur.get("window", {', "resumes under --full as a full pass"),
+    "window: cutoff kept on resume": ('        self.since = self.cur["window"]["since"]  #', "        self.since = cutoff(self.window, self.now())  #", "the cutoff its pass started with"),
+    "window: pages of another cutoff": ('                    st["pages"] = 0  #', "                    pass  #", "counts only the pages its own walk"),
 }
 
 
diff --git a/tools/audit/seat/instruments/bus.sh.md b/tools/audit/seat/instruments/bus.sh.md
index 38dd8541c3..8e3717cbd1 100644
--- a/tools/audit/seat/instruments/bus.sh.md
+++ b/tools/audit/seat/instruments/bus.sh.md
@@ -39,7 +39,7 @@
   `bus: PENDING <head> waits on: <names>` and exits 3; none of them mints or
   records. An unreadable answer refuses and records nothing; APPROVAL-OWED (rc 4:
   the red is only a budget raise's approval, which follows the review) dispatches
-  and prints its line (`$HPO_BUS_CLASSIFY` replaces the command in self-tests).
+  and prints its line (`$HPO_CLASSIFY`, read in merge_train.py, replaces the command for every caller in self-tests).
   Pending and not-ready heads are also read by `dev/audit/rca/inherited_red.py`
   (R11-CIRED-INHERITED, against the main the head's run merged, which the
   classifier's red-at-main's-tip class does not read; `$HPO_BUS_INHERITED` in
diff --git a/tools/audit/seat/instruments/cloud_relay.sh.md b/tools/audit/seat/instruments/cloud_relay.sh.md
index 0e4a01242c..88c11c00f2 100644
--- a/tools/audit/seat/instruments/cloud_relay.sh.md
+++ b/tools/audit/seat/instruments/cloud_relay.sh.md
@@ -243,7 +243,7 @@
   `pending-ci: <why>` line (a reviewer whose review is done while CI at the head is pending) posts
   only when `merge_train.py classify` reads the head GREEN; WAIT holds it (rc 75, one
   `HELD-PENDING-CI` line, retried next pass), RED refuses it, and a PR head that moved since the
-  draft refuses it naming both heads. `HPO_RELAY_CLASSIFY` replaces the command. A fired session
+  draft refuses it naming both heads. `HPO_CLASSIFY`, read in merge_train.py, replaces the command (for every caller). A fired session
   with no return ref after the bounded window is `SEAT ENDED NO RETURN` (the no-return arm above).
 - Owed red text (OWED-RED-TEXT-TO-CLOUD): a cloud seat has no `gh`. When the
   carry-fold arm reads a stop naming
diff --git a/tools/audit/seat/instruments/corpus_mirror.py.md b/tools/audit/seat/instruments/corpus_mirror.py.md
index 01cc163783..9a4bbf3737 100644
--- a/tools/audit/seat/instruments/corpus_mirror.py.md
+++ b/tools/audit/seat/instruments/corpus_mirror.py.md
@@ -7,7 +7,7 @@
   lists, and each workflow run's logs, check runs and artifacts. Started by
   `owner_only.py launch`; by hand:
 
-        python3 -I tools/audit/seat/corpus_mirror.py run --private-root <dir> --token-fd 3 [--own-identity] [--only S2,S3,S4,S5] 3< <token file>
+        python3 -I tools/audit/seat/corpus_mirror.py run --private-root <dir> --token-fd 3 [--own-identity] [--only S2,S3,S4,S5] [--since <ISO UTC> | --full] 3< <token file>
         python3 -I tools/audit/seat/corpus_mirror.py cost --private-root <dir>
 
   - **The read budget is `gh_read.py`'s**, its constants `BATCH`, `MIN_GAP_S`,
@@ -17,6 +17,19 @@
     `paused` and exits 0; the next run resumes there. Every page is cached
     with its ETag and re-read with `If-None-Match`. It issues no search and no
     write, or stops.
+  - **The window** (owner order, 2026-12-04): by default a pass reads S3, S4's
+    releases and S5 from the last `WINDOW_DAYS` (30) days before it starts;
+    `--since` names the cutoff, `--full` reads every row. S3's issue and
+    comment lists ask `since=`, so GraphQL reads only the window's issues and
+    pull requests; the newest-first issue events list stops after its first
+    page ending before the cutoff. S5 asks `created=>=`, reads artifacts of
+    the window's runs only, and inside the window skips the logs and check
+    runs of a successful run (`SUCCESS_SCOPE`). S2, the site, the plan page
+    and the alert lists are read whole. Each skip is a `window:` not_reached
+    line per source (and per skipped kind) naming the cutoff and an
+    enumerator. The cursor keeps the window and its cutoff: a resume keeps
+    them; a run under another window resumes nothing, starts a new pass and
+    prints `nothing is resumed`.
   - **GraphQL is paced by cost.** Each query asks `rateLimit{cost remaining
     limit resetAt}`; after one of cost c the next waits c*3600/limit s (at
     most the hourly limit an hour). When the last cost would take what
@@ -49,5 +62,8 @@
   bucket, GraphQL pacing proportional to cost, the sleep to a reset under an
   hour and the pause past it, the one secondary-limit retry, the cost cap,
   the floor, the namespace assertion, hostile and unreadable archives, the
-  re-read of a unit that answered an error or that this host failed on, and
-  one mutant per predicate.
+  re-read of a unit that answered an error or that this host failed on, the
+  window (an old issue dropped, runs filtered by created date, a successful
+  run's logs skipped and counted, artifacts read whatever the conclusion, the
+  not_reached line naming the cutoff, `--full` reading everything, no resume
+  across windows), and one mutant per predicate.
diff --git a/tools/audit/seat/instruments/merge_pr.sh.md b/tools/audit/seat/instruments/merge_pr.sh.md
index 2a48f6df0d..8a9f384a8b 100644
--- a/tools/audit/seat/instruments/merge_pr.sh.md
+++ b/tools/audit/seat/instruments/merge_pr.sh.md
@@ -14,7 +14,12 @@
   compared before whose head is read, and every file of the train's
   `OUTSIDE_MAIN_COPIES` before the contract; a stale copy refuses `OUTSIDE
   REFUSE: ... is not origin/main's copy`. Before its CI wait it runs
-  `merge_train.py unstale` (below) at the head. `--self-test` also drives the whole
+  `merge_train.py unstale` (below) at the head. Then one
+  `merge_train.py classify --stage merge` decides (R11-INSTR-head-readiness
+  part D): ready proceeds, GitHub's UNSTABLE admitted exactly when every red
+  is non-required (the answer names each with its class); pending polls
+  (`HPO_MERGE_CLASSIFY_POLLS`, then `WAIT-EXHAUSTED`, exit 3); anything else
+  prints `NOT READY: <the line, its cause>` and exits 1. `--self-test` also drives the whole
   script offline over a scratch clone and a fake `gh`, so the `gh pr merge …
   --match-head-commit` line is pinned: replaced by `exit 0` it records no
   merge and the null control reddens (#2444).
diff --git a/tools/audit/seat/instruments/owner_only.py.md b/tools/audit/seat/instruments/owner_only.py.md
index f3037f36d1..efac7b75ba 100644
--- a/tools/audit/seat/instruments/owner_only.py.md
+++ b/tools/audit/seat/instruments/owner_only.py.md
@@ -9,12 +9,13 @@
 
         python3 -I tools/audit/seat/owner_only.py launch --private-root <abs dir, mode 700> \
           --owner-identity <the directory the App keys live in> [--deploy-key <file>]... \
-          --model-env <the model credential's variable> --token-fd 3 -- <session command> 3< <read token file>
+          --model-env <the model credential's variable> --token-fd 3 [--since <ISO UTC> | --full] -- <session command> 3< <read token file>
 
   It builds the session's environment from an allow-list under the private
   root, runs `corpus_mirror.py` first with the read credential on the
   descriptor, and starts the session only between two green probes.
-  `--skip-mirror` reuses a corpus already there.
+  `--skip-mirror` reuses a corpus already there. The mirror's window passes
+  through: none is its 30-day default, `--since` a cutoff, `--full` a full scan.
   - **`probe --private-root <dir>`** exits 0 only when the running account can
     read no owner identity directory or deploy key, gets no password from
     `git credential fill`, holds no agent socket, private key or
@@ -39,5 +40,6 @@
     it, an owner path mistyped below a directory the account cannot enter,
     and, on a host with one account, the two-account property itself.
   `--self-test`: the probe over a fixture view of an account and over the
-  real `Host` with the real git, the allow-list, the launch order, and one
+  real `Host` with the real git, the allow-list, the launch order, the window
+  passed to the mirror, and one
   mutant per predicate.
diff --git a/tools/audit/seat/instruments/queue_pre_flight.py.md b/tools/audit/seat/instruments/queue_pre_flight.py.md
index 75a9f8f7d6..eae6086301 100644
--- a/tools/audit/seat/instruments/queue_pre_flight.py.md
+++ b/tools/audit/seat/instruments/queue_pre_flight.py.md
@@ -8,7 +8,10 @@
   request). When: before any `merge_train.py run`/`batch` — an admission-time
   refusal parks the entry here instead of stopping a live queue mid-run.
   Refusal: exit 1 unless every entry passed; the checks are the train's own
-  methods (`bot_tip`, `policy_admits`, `app_approve.sh --carry`), never new ones.
+  methods (`bot_tip`, `fetch_head`, `policy_admits`, `app_approve.sh --carry`), never new ones.
+  `Train.fetch_head` fetches the head (by sha, then `refs/pull/<pr>/head`)
+  before the merge-base read, so a just-pushed or fork head is read, not
+  parked `files`; a head origin lacks parks on `head`.
   `policy_admits` is `policy_gate` as admission reaches it, after
   `policy_approve`: under the train's `--mandate`, in force for policy merging,
   the approval the train is due to post is judged unposted, so the policy head
diff --git a/tools/audit/seat/instruments/review_packet.py.md b/tools/audit/seat/instruments/review_packet.py.md
index 6a2da2f34a..f019466b4a 100644
--- a/tools/audit/seat/instruments/review_packet.py.md
+++ b/tools/audit/seat/instruments/review_packet.py.md
@@ -11,14 +11,19 @@
   and `not run` otherwise), and the mutation-ledger diff. When: through
   `bus.sh dispatch`, which runs it in the checkout it is dispatching for; a
   cloud reviewer, whose dispatcher's copy is a path on another machine,
-  renders its own from its dispatch prompt. Refusal: carry-audit, a `## Head`
+  renders its own from its dispatch prompt. Its first refusal is head_ready's
+  review stage (`classify --stage review`, the answer `bus.sh dispatch` mints
+  on; R11-INSTR-head-readiness part C): `head-ready: pending ... waits on:` or
+  `head-ready: not ready ...: <cause>, reds: <name>=<class>`, an unread
+  classifier failing closed. Refusal: carry-audit, a `## Head`
   not naming the head, a `tests/structure.py` refusal at the head merged with
   main, an unanswered concluded red, a required context concluded failure
   that `merge_train.py classify --pr` reads RED or cannot read (APPROVAL-OWED
   prints the `approval-owed` advisory instead, P345; WAIT or GREEN prints
   `required-wait`/`required-green`, #3379: classify decides, as in `bus.sh`), a host path, a hot file shared with an open pull request holding an
-  unboarded merge verdict, or a `fix/<t>` head lacking its `handoff/<t>` tip
-  (`handoff-not-applied`), a body line citing a carry as landed that the roster ref lacks at the cited sha (`carry-landed`), or an `instrument-self-tests` step red at the head that the diff's scope reaches (`introduced-red`, one line per INTRODUCED step or timeout, by `merge_train.introduced_at` through `ci_facts`: one filtered check-run read and one job-step read of the head, the scope by `merge_train.selftest_unreached` over the three-dot diff, which counts every red when git cannot read it; an unreadable head job or one still running refusing; R10-INTRODUCED-REDS-BARRIER, CI-4); a pending check never refuses. A `head-note` refusal names the repair (`update_pr.sh`). The packet closes on the `carry_audit.py check` self-audit a reviewer runs before its verdict. `handoff`, run by
+  unboarded merge verdict (with `HPO_BUS_TRAIN_STATE` unset the boarded fact
+  is unread: an advisory, never a refusal), or a `fix/<t>` head lacking its `handoff/<t>` tip
+  (`handoff-not-applied`), a body line citing a carry as landed that the roster ref lacks at the cited sha (`carry-landed`; a cited id that is no commit is that carry's own `unlanded: <id> is not a commit` line, a roster ref that is no object an unread advisory), or an `instrument-self-tests` step red at the head that the diff's scope reaches (`introduced-red`, one line per INTRODUCED step or timeout, by `merge_train.introduced_at` through `ci_facts`: one filtered check-run read and one job-step read of the head, the scope by `merge_train.selftest_unreached` over the three-dot diff, which counts every red when git cannot read it; an unreadable head job or one still running refusing; R10-INTRODUCED-REDS-BARRIER, CI-4); a pending check refuses only through the head-ready line above. A `head-note` refusal names the repair (`update_pr.sh`). The packet closes on the `carry_audit.py check` self-audit a reviewer runs before its verdict. `handoff`, run by
   `body_push.sh` before a PR body is pushed, refuses the structure and
   hot-file and `carry-landed` signals and `brief-carries` (a roster carry the body never names
   as `Carry N`). A refusal still
diff --git a/tools/audit/seat/merge_pr.sh b/tools/audit/seat/merge_pr.sh
index 07f39a0a5e..8b6a9c6a7f 100755
--- a/tools/audit/seat/merge_pr.sh
+++ b/tools/audit/seat/merge_pr.sh
@@ -379,23 +379,24 @@ case "$*" in
   "api repos/tvofi/heatpump_optimizer/pulls/42") printf '{"number": 42, "head": {"ref": "fix/x", "repo": {"full_name": "%s"}}}' "${FAKE_HEAD_REPO:-tvofi/heatpump_optimizer}" ;;
   *headRefOid*) echo "$FAKE_SHA" ;;
   *isDraft*) echo false ;;
-  *mergeStateStatus*) if [ -f "$FAKE_BLOCKED" ]; then rm -f "$FAKE_BLOCKED"; echo BLOCKED; else echo CLEAN; fi ;;
+  *mergeStateStatus*) echo "${FAKE_MSS:-CLEAN}" ;;
   *mergeCommit*) echo deadbeef ;;
   *title*) echo "a title" ;;
-  *length*) echo 0 ;;
-  *group_by*) echo "${FAKE_RED:-}" ;;
   *check-runs*) echo "" ;;
   "pr merge "*) [ "$FAKE_MERGE_FAIL" = 1 ] && exit 1; exit 0 ;;
   *) echo "fake gh: unexpected $*" >&2; exit 1 ;;
 esac
 G
   chmod +x "$T/bin2/gh"
+  # The merge stage's stand-in (HPO_CLASSIFY, read in merge_train.py): records its argv, answers
+  # WAIT (rc 3) for the first FAKE_CLS_WAITS polls, then by FAKE_CLS_END: 0 ready, 3 pending, 1 not ready.
+  printf '#!/bin/bash\necho "$*" > "$T_CLS.argv"; n=$(cat "$T_CLS" 2>/dev/null || echo 0); echo $((n+1)) > "$T_CLS"\nr="stage: merge"\n[ "$n" -lt "${FAKE_CLS_WAITS:-0}" ] && { echo "WAIT x $r pending cause: checks reds: none"; exit 3; }\ncase "${FAKE_CLS_END:-0}" in 0) echo "GREEN x $r ready cause: none reds: ${FAKE_CLS_REDS:-none}"; exit 0 ;; 3) echo "WAIT x $r pending cause: checks reds: none"; exit 3 ;; 2) echo "REFUSE ci: the check runs could not be read"; exit 2 ;; 4) echo "APPROVAL-OWED x $r pending cause: approval reds: none"; exit 4 ;; esac\necho "RED x $r not-ready cause: red-introduced reds: ${FAKE_CLS_REDS:-gate=introduced}"; exit 1\n' > "$T/cls.sh"
   flow() { # <merge fails 0|1> [verdict sha]: the whole script, offline
     : > "$T/gh2.log"; rm -f "$T/state2/posted" "$T/state2/postmerge.argv"
     if [ -n "${2:-}" ]; then printf '# Fix review: merge %s\n' "$2" > "$T/ev/VERDICT.md"
     else printf '# verdict\n' > "$T/ev/VERDICT.md"; fi
     HPO_STATE_DIR=$T/state2 PATH="$T/bin2:$PATH" FAKE_LOG2=$T/gh2.log FAKE_SHA=$msha \
-      FAKE_LOG=$T/check.log FAKE_BLOCKED=$T/blocked FAKE_COMMENTS=$T/comments FAKE_MERGE_FAIL=$1 FAKE_PM_RC=${FAKE_PM_RC:-0} bash "$mm/tools/audit/seat/merge_pr.sh" 42 "$msha" "$T/ev" app \
+      FAKE_LOG=$T/check.log FAKE_COMMENTS=$T/comments T_CLS=${T_CLS:-$T/cls.flow} HPO_CLASSIFY="bash $T/cls.sh" FAKE_MERGE_FAIL=$1 FAKE_PM_RC=${FAKE_PM_RC:-0} bash "$mm/tools/audit/seat/merge_pr.sh" 42 "$msha" "$T/ev" app \
       > "$T/flow.out" 2>&1
     echo $? > "$T/flow.rc"
   }
@@ -454,31 +455,50 @@ G
     && [ "$(grep -n '^merged ' "$T/flow.out" | cut -d: -f1)" -lt "$(grep -n '^OWED' "$T/flow.out" | cut -d: -f1)" ]
   if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   an owed post-merge step prints OWED after the merge line and fails the script"
   else fail=$((fail + 1)); echo "  FAIL an owed post-merge step prints OWED after the merge line and fails the script"; fi
-  # P436: a required red the train's classify reads WAIT is waited out, not "RED"; the gate
-  # that is still red (RED rc 1) refuses; no red at all never asks classify. The stub answers
-  # WAIT (rc 3) twice, then the rc in FAKE_CLS_END.
-  printf '#!/bin/bash\nn=$(cat "$T_CLS" 2>/dev/null || echo 0); echo $((n+1)) > "$T_CLS"\n[ "$n" -lt 2 ] && { echo "WAIT x"; exit 3; }\n[ "$FAKE_CLS_END" = 3 ] && { echo "WAIT x"; exit 3; }\n[ "$FAKE_CLS_END" = 0 ] && { echo "GREEN x"; exit 0; }\necho "RED x"; exit 1\n' > "$T/cls.sh"
-  clsflow() { # <end rc: 0 green|1 red> <red name or empty>
-    rm -f "$T/cls.n"; [ -n "$2" ] && : > "$T/blocked"
-    T_CLS=$T/cls.n FAKE_CLS_END=$1 FAKE_RED=$2 HPO_MERGE_CLASSIFY="bash $T/cls.sh" flow 0
+  # P436 and R11-INSTR-head-readiness part D: the merge stage decides. A pending answer is waited
+  # out, not "RED"; a not-ready one refuses on its own line; the stage is asked at every head.
+  clsflow() { # <end: 0 ready|1 not ready|3 pending> [WAIT polls first, default 2]
+    rm -f "$T/cls.n" "$T/cls.n.argv"
+    T_CLS=$T/cls.n FAKE_CLS_END=$1 FAKE_CLS_WAITS=${2:-2} flow 0
   }
-  clsflow 0 gate
+  clsflow 0
   [ "$(cat "$T/flow.rc")" = 0 ] && [ "$(cat "$T/cls.n")" = 3 ] && grep -q '^pr merge 42' "$T/gh2.log"
-  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   a gate red that classify reads WAIT, then GREEN, is waited out and merges"
-  else fail=$((fail + 1)); echo "  FAIL a gate red that classify reads WAIT, then GREEN, is waited out and merges ($(tail -1 "$T/flow.out"))"; fi
-  clsflow 1 gate
-  [ "$(cat "$T/flow.rc")" != 0 ] && grep -q '^RED: gate' "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
-  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   null control: a gate red classify reads RED refuses RED and does not merge"
-  else fail=$((fail + 1)); echo "  FAIL null control: a gate red classify reads RED refuses RED and does not merge"; fi
-  HPO_MERGE_CLASSIFY_POLLS=4 clsflow 3 gate
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   a head the merge stage reads pending, then ready, is waited out and merges"
+  else fail=$((fail + 1)); echo "  FAIL a head the merge stage reads pending, then ready, is waited out and merges ($(tail -1 "$T/flow.out"))"; fi
+  clsflow 1
+  [ "$(cat "$T/flow.rc")" != 0 ] && grep -q '^NOT READY: RED x stage: merge not-ready cause: red-introduced' "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   null control: a not-ready answer refuses NOT READY with its cause and does not merge"
+  else fail=$((fail + 1)); echo "  FAIL null control: a not-ready answer refuses NOT READY with its cause and does not merge"; fi
+  HPO_MERGE_CLASSIFY_POLLS=4 clsflow 3
   [ "$(cat "$T/flow.rc")" = 3 ] && [ "$(cat "$T/cls.n")" = 4 ] && grep -q '^WAIT-EXHAUSTED' "$T/flow.out" \
-    && ! grep -q '^RED' "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
-  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   a classify that still reads WAIT after the last poll exits 3 WAIT-EXHAUSTED, never RED, and does not merge"
-  else fail=$((fail + 1)); echo "  FAIL a classify that still reads WAIT after the last poll exits 3 WAIT-EXHAUSTED, never RED, and does not merge ($(tail -1 "$T/flow.out"))"; fi
-  clsflow 1 ""
-  [ "$(cat "$T/flow.rc")" = 0 ] && [ ! -f "$T/cls.n" ]
-  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   null control: no red at the head never asks classify"
-  else fail=$((fail + 1)); echo "  FAIL null control: no red at the head never asks classify"; fi
+    && ! grep -q '^NOT READY' "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   a stage still pending after the last poll exits 3 WAIT-EXHAUSTED, never NOT READY, and does not merge"
+  else fail=$((fail + 1)); echo "  FAIL a stage still pending after the last poll exits 3 WAIT-EXHAUSTED, never NOT READY, and does not merge ($(tail -1 "$T/flow.out"))"; fi
+  clsflow 0 0
+  [ "$(cat "$T/flow.rc")" = 0 ] && [ "$(cat "$T/cls.n")" = 1 ] \
+    && [ "$(cat "$T/cls.n.argv")" = "classify $msha --repo $R --pr 42 --stage merge" ]
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   the merge stage is asked once, at the head, with --stage merge, and a ready answer merges"
+  else fail=$((fail + 1)); echo "  FAIL the merge stage is asked once, at the head, with --stage merge ($(cat "$T/cls.n.argv" 2>&1))"; fi
+  # D merge_pr.sh (carry 4): UNSTABLE with only a non-required red printed proceeding, then exited 1
+  # "not clean" on the merge state; the stage's ready answer admits UNSTABLE.
+  FAKE_MSS=UNSTABLE FAKE_CLS_REDS=composed-proof=inherited clsflow 0 0
+  [ "$(cat "$T/flow.rc")" = 0 ] && grep -qxF "state UNSTABLE" "$T/flow.out" && grep -q '^READY: .*reds: composed-proof=inherited' "$T/flow.out" \
+    && grep -q '^pr merge 42' "$T/gh2.log"
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   UNSTABLE with every red non-required (the stage ready, the red named with its class) merges"
+  else fail=$((fail + 1)); echo "  FAIL UNSTABLE with every red non-required merges ($(tail -1 "$T/flow.out"))"; fi
+  FAKE_MSS=UNSTABLE clsflow 1 0
+  [ "$(cat "$T/flow.rc")" = 1 ] && grep -q '^NOT READY' "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   null control: UNSTABLE with a required introduced red exits 1 and does not merge"
+  else fail=$((fail + 1)); echo "  FAIL null control: UNSTABLE with a required introduced red exits 1 and does not merge"; fi
+  clsflow 2 0; r2=$(cat "$T/flow.rc"); m2=$(grep -c '^pr merge' "$T/gh2.log")
+  clsflow 4 0
+  [ "$r2" = 1 ] && [ "$m2" = 0 ] && [ "$(cat "$T/flow.rc")" = 1 ] && grep -q '^NOT READY: APPROVAL-OWED' "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   an unreadable stage (REFUSE rc 2) and an owed approval (rc 4) refuse NOT READY, never merge"
+  else fail=$((fail + 1)); echo "  FAIL an unreadable stage (REFUSE rc 2) and an owed approval (rc 4) refuse NOT READY, never merge"; fi
+  FAKE_MSS=BLOCKED clsflow 0 0
+  [ "$(cat "$T/flow.rc")" = 1 ] && grep -qxF "not clean" "$T/flow.out" && ! grep -q '^pr merge' "$T/gh2.log"
+  if [ $? = 0 ]; then pass=$((pass + 1)); echo "  ok   null control: a ready stage beside GitHub's BLOCKED still exits 1 not clean"
+  else fail=$((fail + 1)); echo "  FAIL null control: a ready stage beside GitHub's BLOCKED still exits 1 not clean"; fi
   rm -rf "$T"
   echo "merge_pr self-test: $((pass + fail)) checks, $fail failed"
   [ "$fail" = 0 ]
@@ -517,32 +537,25 @@ else
 fi
 sleep 45
 unstale_head "$S" || { echo "STALE: a re-run did not clear #$PR's head"; exit 1; }
-for i in $(seq 1 60); do n=$(gh api "repos/$R/commits/$S/check-runs?per_page=100" --jq '[.check_runs[] | select(.status!="completed")] | length'); [ "$n" = 0 ] && break; sleep 60; done
-red=$(gh api "repos/$R/commits/$S/check-runs?per_page=100" --jq '[.check_runs | group_by(.name)[] | sort_by(.started_at) | last | select(.conclusion=="failure" or .conclusion=="cancelled" or .conclusion=="timed_out") | .name] | join(",")')
-if [ -n "$red" ]; then
-  # mergeStateStatus already encodes the ruleset's REQUIRED contexts: UNSTABLE/CLEAN =
-  # only optional checks fail or are pending (e.g. the non-required CodeQL umbrella on
-  # frozen evidence alerts, #1769). Exit only when GitHub itself says BLOCKED/BEHIND/UNKNOWN.
-  mss=$(gh pr view $PR --json mergeStateStatus --jq .mergeStateStatus)
-  case "$mss" in
-    UNSTABLE|CLEAN|HAS_HOOKS) echo "OPTIONAL-RED, proceeding (mergeState=$mss): $red" ;;
-    *) # A deferral red is provisional (P436): merge_train.py classify, the one reader of
-       # whether a required red is red, answers WAIT while a run it names is unfinished.
-       for i in $(seq 1 ${HPO_MERGE_CLASSIFY_POLLS:-20}); do
-         cls=$(${HPO_MERGE_CLASSIFY:-python3 -I tools/audit/seat/merge_train.py} classify "$S" --repo $R --pr $PR 2>&1); crc=$?
-         [ "$crc" = 3 ] || break
-         echo "WAIT: $cls"; sleep 60
-       done
-       # classify still WAIT after the last poll: the red is provisional, not final. A distinct
-       # line and exit 3 (the train's WAIT), never RED, so a caller retries rather than reads a refusal.
-       [ "$crc" = 3 ] && { echo "WAIT-EXHAUSTED: classify still reads WAIT after ${HPO_MERGE_CLASSIFY_POLLS:-20} polls; the red is a deferral not yet decided: $red"; exit 3; }
-       [ "$crc" = 0 ] || { echo "RED: $red"; exit 1; }
-       echo "DEFERRAL RED CLEARED (classify GREEN): $red" ;;
-  esac
-fi
+# THE MERGE STAGE (R11-INSTR-head-readiness part D): head_ready's merge column through
+# `merge_train.py classify --stage merge`, the one reader of whether the head may merge
+# (HPO_CLASSIFY, read there, is the self-tests' stub). Ready proceeds -- UNSTABLE admitted
+# exactly when every red is non-required, which the answer names with its class; pending
+# waits (a provisional deferral red, P436, or a required context still running); anything
+# else exits 1 on the answer's own line, its cause (moved, conflict, red-*, unread) in it.
+for i in $(seq 1 ${HPO_MERGE_CLASSIFY_POLLS:-60}); do
+  cls=$(python3 -I tools/audit/seat/merge_train.py classify "$S" --repo $R --pr $PR --stage merge 2>&1); crc=$?
+  [ "$crc" = 3 ] || break
+  echo "WAIT: $cls"; sleep 60
+done
+# Still pending after the last poll: not a refusal. A distinct line and exit 3 (the train's
+# WAIT), never RED, so a caller retries rather than reads a refusal.
+[ "$crc" = 3 ] && { echo "WAIT-EXHAUSTED: classify --stage merge still reads WAIT after ${HPO_MERGE_CLASSIFY_POLLS:-60} polls: $cls"; exit 3; }
+[ "$crc" = 0 ] || { echo "NOT READY: $cls"; exit 1; }  # mut:stage
+echo "READY: $cls"
 sleep 10
 for j in 1 2 3 4 5 6; do st=$(gh pr view $PR --json mergeStateStatus --jq .mergeStateStatus); [ "$st" != UNKNOWN ] && break; sleep 20; done; echo "state $st"
-[ "$st" = CLEAN ] || [ "$st" = HAS_HOOKS ] || { echo "not clean"; exit 1; }
+case "$st" in CLEAN|HAS_HOOKS|UNSTABLE) ;; *) echo "not clean"; exit 1 ;; esac  # mut:unstable
 gh pr view $PR --json title --jq .title | if test -f tools/audit/preflight.sh; then bash tools/audit/preflight.sh "$@" 2>&1; else bash tools/pr/preflight.sh "$@" 2>&1; fi| tail -1
 gh pr merge $PR --merge --match-head-commit $S || exit 1  # mut:merge
 sleep 8; echo "merged $(gh pr view $PR --json mergeCommit --jq .mergeCommit.oid)"
diff --git a/tools/audit/seat/merge_train.py b/tools/audit/seat/merge_train.py
index db22c2019a..a053d95f79 100644
--- a/tools/audit/seat/merge_train.py
+++ b/tools/audit/seat/merge_train.py
@@ -273,6 +273,20 @@ merge bot PRs automatically"; run and batch):
 
 from __future__ import annotations
 
+import os
+import sys
+
+if __name__ == "__main__" and sys.argv[1:2] == ["classify"] and os.environ.get("HPO_CLASSIFY"):
+    # THE classify hook (R11-INSTR-head-readiness, design section 2 A): every caller
+    # (bus.sh, cloud_relay.sh, merge_pr.sh, ci-watch.sh, review_packet.py) runs this
+    # file, so one variable replaces the command for all of them, a caller's own
+    # environment never the one that misses it. Read before the imports below, so a
+    # stubbed call costs an interpreter start and not this module's load.
+    import shlex
+    _hook = shlex.split(os.environ["HPO_CLASSIFY"])
+    _env = {k: v for k, v in os.environ.items() if k != "HPO_CLASSIFY"}
+    os.execvpe(_hook[0], [*_hook, *sys.argv[1:]], _env)
+
 import argparse
 import ast
 import contextlib
@@ -281,11 +295,9 @@ import fcntl
 import functools
 import io
 import json
-import os
 import re
 import signal
 import subprocess
-import sys
 import tempfile
 import time
 from pathlib import Path
@@ -849,6 +861,54 @@ SELFTESTS_STEP_READ = frozenset({"failure", "timed_out"})
 JOB_TIMED_OUT = "(the job concluded timed_out)"
 
 
+#: Names a module reads without binding them that are not a defect: the builtins
+#: and the module attributes the import system sets.
+MODULE_DUNDERS = frozenset({"__file__", "__name__", "__doc__", "__spec__", "__loader__", "__package__",
+                            "__path__", "__builtins__", "__annotations__", "__cached__", "__dict__"})
+
+
+def undefined_globals(src: str) -> "set[str] | None":
+    """The global names <src> reads and never binds at module level (an
+    assignment, def, class, import, or a `global` declaration assigned in a
+    function), less the builtins and MODULE_DUNDERS: the NameError a module
+    raises when the path runs. None when <src> does not compile; a star import
+    binds what it cannot see, so it reads as none. Pure, stdlib `symtable`."""
+    import builtins
+    import symtable
+    try:
+        top = symtable.symtable(src, "<merge>", "exec")
+        tree = ast.parse(src)
+    except (SyntaxError, ValueError):
+        return None
+    if any(isinstance(n, ast.ImportFrom) and any(a.name == "*" for a in n.names) for n in ast.walk(tree)):
+        return set()
+    bound = {x.get_name() for x in top.get_symbols() if x.is_assigned() or x.is_imported() or x.is_namespace()}
+    used: set[str] = set()
+    tables = [top]
+    while tables:
+        t = tables.pop()
+        tables.extend(t.get_children())
+        for x in t.get_symbols():
+            if x.is_global() and (x.is_assigned() or x.is_imported()) and x.is_declared_global():
+                bound.add(x.get_name())
+            elif x.is_referenced() and x.is_global():
+                used.add(x.get_name())
+    return used - bound - set(dir(builtins)) - MODULE_DUNDERS
+
+
+def collision_names(merged: "str | None", base: "str | None", head: "str | None") -> "list[str]":
+    """The undefined globals a merge introduces in one file: undefined in the
+    <merged> text and in neither parent's (#3661: #3651 moved SEAT_WINDOW_MIN out
+    of orchestrator_tick.py, #3635 added a read of it, each green alone). A
+    side without the file contributes nothing; a merged text that does not
+    compile while both sides do is the collision `<syntax>`."""
+    m = undefined_globals(merged) if merged is not None else set()
+    sides = [undefined_globals(x) if x is not None else set() for x in (base, head)]
+    if m is None:
+        return [] if None in sides else ["<syntax>"]
+    return sorted(m - set().union(*(x or set() for x in sides)))
+
+
 def selftest_job(runs) -> "dict | None":
     """The latest SELFTESTS check run in a commit's check runs, concluded or not
     (an Actions job's check-run id is its job id; a re-run's is higher), else None."""
@@ -880,15 +940,17 @@ def _selftest_scope():
     return mod
 
 
-def selftest_unreached(git, base: str, head: str) -> "set[str] | None":
+def selftest_unreached(git, base: str, head: str, tree: "str | None" = None) -> "set[str] | None":
     """The names of the gated SELFTESTS steps the three-dot diff base...head
-    does not reach, by tools/ci/selftest_scope.py's own `select` over <head>'s
-    workflow and table. None -- every red counts -- when the selection is FULL
-    or a read fails; an ungated or unknown step name is never in the set.
+    does not reach, by tools/ci/selftest_scope.py's own `select` over the
+    workflow and table at <tree> -- the commit CI ran, <head> when not given.
+    None -- every red counts -- when the selection is FULL or a read fails; an
+    ungated or unknown step name is never in the set.
     `git(*args)` returns stdout, or None when git refuses."""
     st = _selftest_scope()
     diff = git("diff", "--no-renames", "--name-status", f"{base}...{head}")
-    wf, table = git("show", f"{head}:{st.WORKFLOW}"), git("show", f"{head}:{st.TABLE}")
+    at = tree or head
+    wf, table = git("show", f"{at}:{st.WORKFLOW}"), git("show", f"{at}:{st.TABLE}")
     if diff is None or wf is None or table is None:
         return None
     changes = [(ln.split("\t")[0][:1], ln.split("\t")[1]) for ln in diff.splitlines() if ln.count("\t") == 1]
@@ -1028,6 +1090,17 @@ def gate_raise_only(train: "Train", runs) -> bool:
     return bool(reds)
 
 
+#: P671: `wait_ci` runs `rerun_stale` at poll STALE_POLL_FIRST and every
+#: STALE_POLL_EVERY polls after it while a waited-on context is pending: #3455
+#: at cbf80c6e waited 19 polls on a gate check-run queued over a completed run.
+STALE_POLL_FIRST, STALE_POLL_EVERY = 3, 6
+
+
+def stale_poll(k: int) -> bool:
+    """Whether `wait_ci`'s poll <k> (1-based) is one that runs the stale re-run."""
+    return k == STALE_POLL_FIRST or (k > STALE_POLL_FIRST and (k - STALE_POLL_FIRST) % STALE_POLL_EVERY == 0)
+
+
 def stale(cr: dict, run_status: str) -> bool:
     """K15 (b): a check-run still queued or in progress while its workflow run
     has completed is stale, not pending: nothing will conclude it (#2559's
@@ -1740,7 +1813,8 @@ def stale_merge(pr: int, head: str, merge: "str | None", blocked: "list[str | No
     return None
 
 
-def already_held(pr: int, verdict: "str | None", seen: dict, spooled: "set[int]") -> "str | None":
+def already_held(pr: int, verdict: "str | None", seen: dict, spooled: "set[int]",
+                 live_head=None) -> "str | None":
     """THE admission rule `add` (`train_add`) and the drain (`Train.queue_take`)
     both apply (P129, P189, P291): None admits <pr> at <verdict>, else why it
     is ALREADY held. `seen` is the live train's record (QUEUE_SEEN): per pull
@@ -1750,7 +1824,11 @@ def already_held(pr: int, verdict: "str | None", seen: dict, spooled: "set[int]"
     spooled entry, a pending one, one this train merged or ran, and one it
     skipped at this same verdict -- unless that skip's class is the
     environment's (READMIT_SAME_VERDICT). A skipped entry at a new verdict is
-    admitted: a skip is not pending."""
+    admitted: a skip is not pending. P690: nor is one skipped at this verdict
+    whose recorded skipped head is no longer the pull request's head
+    (`live_head()`, read only then): a merge-main bot push or a clean main merge
+    moved it, and `admit_add`'s carry rule decides whether the verdict reaches
+    the new head. A record with no head, or an unread live head, holds as before."""
     if pr in spooled:
         return "spooled for the live train's next batch"
     rec = seen.get(str(pr))
@@ -1764,11 +1842,21 @@ def already_held(pr: int, verdict: "str | None", seen: dict, spooled: "set[int]"
             return None
         if rec.get("class") in READMIT_SAME_VERDICT:
             return None
+        now = live_head() if live_head is not None and is_sha(rec.get("head") or "") else None
+        if is_sha(now or "") and now != rec["head"]:
+            return None
         return (f"skipped by this train at this same verdict {str(verdict)[:12]}"
                 + (f" [{rec['class']}]" if rec.get("class") else "") + "; a new verdict head re-admits it")
     return "merged by this train" if state == "merged" else "run by this train"
 
 
+def skipped_head(s: Stop, item: dict) -> "str | None":
+    """The head a skipped entry stopped at, for `Train.skip`'s QUEUE_SEEN record
+    (P690): a HeadRed's own head, else the recarry head the entry carried
+    (`rc_head`), else None -- a record with no head keeps the same-verdict hold."""
+    return getattr(s, "head", None) or item.get("rc_head")
+
+
 def queue_seen_read(state: Path) -> dict:
     """The live train's QUEUE_SEEN; call it under the lock. A train started
     before the file existed wrote QUEUE_PENDING only: read those as pending."""
@@ -1962,7 +2050,8 @@ def train_add(t: "Train", item: dict, train_argv: "list[str]", launch=launch_det
         if front and str(pr).isdigit() and int(pr) in {int(e["pr"]) for e in spooled}:
             return spool_edit_locked(t, int(pr), "front")
         held = (already_held(int(pr), item.get("verdict"), queue_seen_read(t.state) if live else {},
-                             {int(e["pr"]) for e in spooled}) if str(pr).isdigit() else None)
+                             {int(e["pr"]) for e in spooled}, lambda: t.live_head(int(pr)))
+                if str(pr).isdigit() else None)
         if held:
             t.log(f"ALREADY #{pr}: {held} ({'live train pid %d' % live if live else 'no live train'}); nothing added")
             return 0
@@ -2157,6 +2246,7 @@ class Train:
         self.forks: "dict[int, tuple[str, str] | None]" = {}  # {pr: (head repository, head branch) | None}: `fork_head`
         self.contracted: dict[int, str] = {}  # {pr: head} the outside contract last held at (`outside_contract`)
         self.made_wts: list[Path] = []  # recarry worktrees THIS run created (release_worktrees)
+        self.stale_reran: dict[str, set[str]] = {}  # head -> run ids `rerun_stale` posted (once per head)
         self.held = False  # this run's HOLD_REF is published (hold_refresh/hold_release)
         self.hold_armed = False  # a train/batch owns the ref; `wait-ci` never publishes one
         self.built_heads: dict = {}  # {pr: head} of the entries build_queue admitted
@@ -2212,6 +2302,15 @@ class Train:
     def ok(self, *argv: str, cwd: Path = ROOT) -> bool:
         return self.run(list(argv), cwd=cwd)[0] == 0
 
+    def live_head(self, pr: int) -> "str | None":
+        """<pr>'s head sha now, None when unreadable: `already_held`'s P690 read,
+        which must never turn a failed read into a moved head."""
+        try:
+            h = self.head(pr)
+        except Stop:
+            return None
+        return h if is_sha(h or "") else None
+
     def head(self, pr: int) -> str:
         return self.out("gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "headRefOid", "--jq", ".headRefOid")
 
@@ -2454,31 +2553,57 @@ class Train:
         return steps if isinstance(steps, list) else None
 
     def introduced(self, head: str, head_runs=None, base: "str | None" = None) -> "tuple[list[str] | None, str]":
-        """introduced_at at <head>, scoped by the diff against <base>, by default
-        the merge base `git merge-base origin/main <head>` (approval_owed's
-        base), read only when the head's job is red; a head read that fails is
-        a Stop, never an empty list, and a scope git cannot read counts every
-        red. <head_runs> spares the head's check-run read a caller already
-        made. Returns (names, what was read); names None while the job runs."""
+        """introduced_at at <head>, scoped by the diff against <base>, read only
+        when the head's job is red. With no <base>, the main commit CI merged
+        <head> into (`ci_merge`, PR 3682 item 674dc389: a step main added after
+        the merge base is in the tree CI ran, not in <head>'s, so <head>'s
+        table never put it out of scope), the step table read at that merge;
+        unreadable, the merge base `git merge-base origin/main <head>` and
+        <head>'s table, as before. A head read that fails is a Stop, never an
+        empty list, and a scope git cannot read counts every red. <head_runs>
+        spares the head's check-run read a caller already made. Returns
+        (names, what was read); names None while the job runs."""
         runs = self._check_runs(head) if head_runs is None else head_runs
         if runs is None:
             raise Stop("selftests", f"the check runs at {head[:12]} could not be read")
-        at = [base]
+        at, tree = [base], [None]
 
         def git(*a):
             code, out = self.run(["git", *a])
             return None if code else out
 
         def scope():
+            if at[0] is None:
+                got = self.ci_merge(runs, head)
+                if got:
+                    at[0], tree[0] = got
             if at[0] is None:
                 out = git("merge-base", "origin/main", head)
                 at[0] = out.strip() if out and is_sha(out.strip()) else None
-            return selftest_unreached(git, at[0], head) if at[0] else None
+            return selftest_unreached(git, at[0], head, tree[0]) if at[0] else None
         try:
             names, how = introduced_at(runs, scope, self._job_steps)
         except ValueError as e:
             raise Stop("selftests", f"{e}: an introduced red cannot be ruled out (fail closed)")
-        return names, f"against {at[0] or '-'}: {how}"
+        return names, f"against {at[0] or '-'}{' merged as ' + tree[0][:12] if tree[0] else ''}: {how}"
+
+    def ci_merge(self, runs, head: str) -> "tuple[str, str] | None":
+        """(the main commit, the merge commit) of the pull_request run whose
+        SELFTESTS job is the head's latest: the run's display title carries
+        `sha=<github.sha>` (ci.yml run-name), the merge commit, whose first
+        parent is the main commit CI merged <head> into. None when any read
+        fails or the run ran <head> itself (a push or dispatch: no merge)."""
+        job = selftest_job(runs)
+        m = RUN_URL.search((job or {}).get("details_url") or "")
+        if not m:
+            return None
+        code, title = self.run(["gh", "api", f"repos/{self.repo}/actions/runs/{m.group(1)}", "--jq", ".display_title"])
+        sha = re.search(r"\bsha=([0-9a-f]{40})\b", title or "")
+        if code or not sha or sha.group(1) == head:
+            return None
+        self.run(["git", "fetch", "-q", "origin", sha.group(1)])
+        code, par = self.run(["git", "rev-parse", f"{sha.group(1)}^1"])
+        return (par.strip(), sha.group(1)) if code == 0 and is_sha(par.strip()) else None
 
     def _check_runs(self, h: str) -> "list[dict] | None":
         """One paged read of the check runs at <h>, parsed; None on a failed
@@ -2647,6 +2772,9 @@ class Train:
             runs = self._check_runs(h)
             self.pause_poll(runs, h)
             last = latest_runs(runs or ())
+            if runs is not None and stale_poll(k) and any(
+                    run_state(c) == "pending" for n, c in last.items() if only is None or n in only):
+                self.rerun_stale(h, runs)  # P671: a check-run stale over a completed run never concludes
             if only is not None and runs is not None:
                 state = classify(last, only, FINAL)
                 if GATE in state[2]:
@@ -3645,7 +3773,21 @@ class Train:
         if re.search(r"(?m)^\s*REFUSE\b", pf) or not re.search(r"(?m)^\s*clean\b", pf):
             raise Stop("preflight", "the title did not pass preflight.sh: " + pf.strip()[-200:])
         self.unstale(h)
-        said, swept, carried, undrafted = "(no output)", False, False, False
+        said, carried, undrafted = "(no output)", False, False
+        swept = []
+
+        def sweep(k: "int | None") -> None:
+            """P191, once per landing: a record PR that turned green mid-batch merges
+            now and the existing recovery recarries this entry. P562: never on a
+            non-policy refusal's attempt 1 (<k>), and for a policy refusal only
+            below its reading (<k> None), so a refusal that clears in the same
+            loop (#3405, 2026-11-11: a green proof voided) merges no record PR."""
+            if swept or not self.bot_prs or k == 1:
+                return
+            swept.append(k)
+            bot = self.sweep_bots()
+            if bot:
+                raise MainMoved("merge", f"the record PR #{bot} merged under the batch")
         k = waits = 0
         while k < self.merge_tries:
             k += 1
@@ -3679,14 +3821,10 @@ class Train:
                 undrafted = True
                 undraft(self, pr, h, item)
                 continue
-            if not swept and self.bot_prs:
-                # P191: a record PR that turned green mid-batch merges now, once
-                # per landing, and the existing recovery recarries this entry.
-                swept = True
-                bot = self.sweep_bots()
-                if bot:
-                    raise MainMoved("merge", f"the record PR #{bot} merged under the batch")
-            if BRANCH_POLICY_SAID.search(said):
+            policy = bool(BRANCH_POLICY_SAID.search(said))
+            if not policy:
+                sweep(k)
+            if policy:
                 why, wait, approval = self.policy_refusal(pr, h)
                 self.log(f"#{pr} base-branch policy refusal, whole: {' '.join(whole.split()) or '(no output)'}; "
                          f"read: {why}")
@@ -3705,6 +3843,7 @@ class Train:
                         self.log(f"#{pr} approved ({how}) at {h[:8]} after the policy refusal")
                         continue
                     why += f"; no approval carried: {item.get('carry_refused', 'unread')}"
+                sweep(None)  # the refusal is neither a wait nor a carriable approval: the s44 shape
                 raise Stop("merge", f"not merged after {k} attempt(s): parked, {why}; the last refusal: {said}",
                            cls=BRANCH_POLICY)
         else:
@@ -3885,23 +4024,28 @@ class Train:
                 self.log(f"#{pr} review run(s) {', '.join(open_)} at {h[:8]} still running; the merge waits "
                          f"({int(waited)} s of {cap} s)")
 
-    def release_worktrees(self) -> None:
+    def release_worktrees(self, pr: "int | None" = None) -> None:
         """Before the run's closing line (and again, a no-op, in `train`/`batch`'s
         finally), remove the recarry worktrees THIS run created under
         its state dir, so the next run's pre-flight does not find the train's
         own worktree holding a branch (train-b5, #2290: PARKed by
         ~/hpo-orch/train-b5/wt/2290). Never forced: one with changes stays,
-        logged NOT released; a queue entry's own `worktree` is never touched."""
+        logged NOT released; a queue entry's own `worktree` is never touched.
+        With <pr>, only that entry's (`skip`, P655: #3464's branch stayed
+        checked out in wt/3464 after its skip, so update_pr.sh exited 75 BUSY)."""
+        mine = [wt for wt in self.made_wts if pr is None or Path(wt) == self.state / "wt" / str(pr)]
+        if not mine:
+            return
         lc, listed = self.run(["git", "worktree", "list", "--porcelain"])
         reg = {str(Path(ln[9:]).resolve()) for ln in listed.splitlines() if ln.startswith("worktree ")}
-        for wt in self.made_wts:
+        for wt in mine:
             if lc == 0 and str(Path(wt).resolve()) not in reg and not Path(wt).exists():
                 self.log(f"released {wt} (already collected)")  # worktree_gc.sh took it with the merged branch
                 continue
             code, o = self.run(["git", "worktree", "remove", str(wt)])
             self.log(f"released {wt}" if code == 0 else
                      f"NOT released {wt} (rc={code}: {o.strip()[-160:]}); remove it by hand")
-        self.made_wts = []
+        self.made_wts = [wt for wt in self.made_wts if wt not in mine]
 
     def hold_refresh(self) -> None:
         """Publish, or refresh, the record-beat hold ref (R10-TRAIN-HOLD).
@@ -4406,6 +4550,18 @@ class Train:
             raise Stop("proof", f"could not read {RULESET}'s required contexts; no proof is judged against a guessed list")
         return names
 
+    def fetch_head(self, pr: int, h: str) -> None:
+        """<h>, the head of <pr>, fetched into this clone, checked: the train's
+        admission and queue_pre_flight.py's `entry` read it locally, and a head
+        just pushed, or a fork's (only under refs/pull/<pr>/head), is absent
+        until fetched, which a merge-base read misreports as `PARK files`
+        (R11-INSTR-head-readiness part D). A Stop when neither fetch lands it."""
+        if not self.run(["git", "fetch", "-q", "origin", h])[0]:
+            return
+        code, out = self.run(["git", "fetch", "-q", "origin", f"refs/pull/{pr}/head"])
+        if code or self.run(["git", "cat-file", "-e", f"{h}^{{commit}}"])[0]:
+            raise Stop("head", f"could not fetch #{pr}'s head {h[:12]} from origin: {out.strip()[-160:]}")
+
     def admit(self, item: dict, base: str, graders: list[str], mf, head_req: list[str]) -> dict:
         """The pull request as a batch entry: its head, its own files, and the
         merge_fastpath classes that route it serial (empty: it joins the batch).
@@ -4425,7 +4581,7 @@ class Train:
         # turn, once the batch's own merges moved main, is the App push. A head
         # still containing main then is refused there, as before.
         bot = self.bot_tip(h)
-        self.run(["git", "fetch", "-q", "origin", h])
+        self.fetch_head(pr, h)
         files = self.git("diff", "--no-renames", "--name-only", self.git("merge-base", base, h), h).split()
         measured = self.structure_measured(pr, h, base, files)
         route = sorted({c for f in files if (c := mf.file_class(f, graders, measured))} | ({BOT_ROUTE} if bot else set()))
@@ -4616,6 +4772,10 @@ class Train:
                          + (f" {tail}" if code else ""))
                 if code:
                     red.append(f"{name} ({tail})")
+            names = self.undefined_collisions(commit, base, head)
+            self.log(f"grade undefined-names {tree[:8]}: " + (f"RED {'; '.join(names)}" if names else "ok"))
+            if names:
+                red.append(f"undefined-names ({'; '.join(names)[:200]})")
         finally:
             code, said = self.run(["git", "worktree", "remove", "--force", str(wt)])
             if code:
@@ -4623,6 +4783,28 @@ class Train:
                          "worktree_gc.sh prunes it")
         return red
 
+    def undefined_collisions(self, merge: str, base: str, head: str) -> "list[str]":
+        """Carry dd8248c8 (#3661), the merge-time undefined-name detector: for
+        each .py file both <base> and <head> changed since their merge base,
+        `collision_names` over the file at <merge>, <base> and <head>, as
+        `<path>: <name>, ...`. A merge base or diff git cannot read is a Stop
+        (`Train.git`), as every grade read: never a green on a guess.""" 
+        mb = self.git("merge-base", base, head)
+        if not is_sha(mb):
+            return []
+        sides = [set(self.git("diff", "--no-renames", "--name-only", mb, x).split()) for x in (base, head)]
+
+        def show(at, path):
+            code, o = self.run(["git", "show", f"{at}:{path}"])
+            return None if code else o
+        out = []
+        for path in sorted(sides[0] & sides[1]):
+            if path.endswith(".py"):
+                names = collision_names(show(merge, path), show(base, path), show(head, path))
+                if names:
+                    out.append(f"{path}: {', '.join(names)}")
+        return out
+
     def grade_merge(self, item: dict, h: str, rb: "str | None", files: list[str]) -> None:
         """Grade the tree <h> would land on, before a merge (R10-TRAIN-OVERLAP-GRADE).
 
@@ -4807,24 +4989,27 @@ class Train:
             reran = reran or code == 0
         return reran
 
-    def unstale(self, h: str) -> None:
-        """K15 (b), before a merge attempt: each check-run at <h> queued or in
-        progress over a workflow run that has completed is re-run, each run
-        once, logged with its run id (two recurrences on
-        2026-10-21, #2559 and #2567: a third goes to a root-cause seat), then
-        re-read until it concludes; still red or unconcluded is a stop. An
-        unreadable run is left pending: GitHub's own merge refusal follows."""
+    def rerun_stale(self, h: str, runs=None) -> "dict[str, str]":
+        """K15 (b)'s re-run half: {name: run id} for each check-run at <h> queued
+        or in progress over a workflow run that has completed. Each such run is
+        re-run once per head for the life of this Train (`stale_reran`), logged
+        with its run id; a later call at the same head names it again and posts
+        nothing. <runs> spares a check-run read the caller already made; an
+        unreadable run is left out (GitHub's own merge refusal follows)."""
         reran: dict[str, str] = {}
-        for name, c in latest_runs(self._check_runs(h) or ()).items():
+        done = self.stale_reran.setdefault(h, set())
+        posted = False
+        for name, c in latest_runs((self._check_runs(h) if runs is None else runs) or ()).items():
             m = RUN_URL.search(c.get("details_url") or "")
             if run_state(c) != "pending" or not m:
                 continue
             code, st = self.run(["gh", "api", f"repos/{self.repo}/actions/runs/{m.group(1)}", "--jq", ".status"])
             if code or not stale(c, st.strip()):
                 continue
-            if m.group(1) not in reran.values():
-                if not reran:
+            if m.group(1) not in done:
+                if not posted:
                     self.hold_reruns(h, "stale re-run")
+                posted = True
                 # #3885 L7: failed and cancelled jobs only; the whole run only when GitHub
                 # refuses that (no failed or cancelled job to re-run).
                 code, o = self.run(["gh", "api", "-X", "POST",
@@ -4833,7 +5018,17 @@ class Train:
                     code, o = self.run(["gh", "api", "-X", "POST", f"repos/{self.repo}/actions/runs/{m.group(1)}/rerun"])
                 self.log(f"STALE {name} at {h[:8]}: check-run {c.get('id')} {c.get('status')} over completed "
                          f"run {m.group(1)}; re-run once (rc={code}{': ' + o.strip()[-120:] if code else ''})")
+                done.add(m.group(1))
             reran[name] = m.group(1)
+        return reran
+
+    def unstale(self, h: str) -> None:
+        """K15 (b), before a merge attempt: `rerun_stale` at <h> (two recurrences
+        on 2026-10-21, #2559 and #2567: a third goes to a root-cause seat), then
+        each re-run name re-read until it concludes; still red or unconcluded is
+        a stop. `wait_ci` runs the same re-run half while it waits (P671), so a
+        run it already re-ran at this head is waited on, not posted again."""
+        reran = self.rerun_stale(h)
         if reran:
             red = self.wait_ci(h, only=sorted(reran), beat=f"stale re-run at {h[:8]}")
             if red:
@@ -4847,21 +5042,25 @@ class Train:
         return self.out("gh", "pr", "view", str(pr), "--repo", self.repo, "--json", "state,mergeCommit",
                         "--jq", '"\\(.state) \\(.mergeCommit.oid)"').startswith("MERGED")
 
-    def skip(self, pr: int, phase: str, why: str, cls: "str | None" = None) -> None:
+    def skip(self, pr: int, phase: str, why: str, cls: "str | None" = None,
+             head: "str | None" = None) -> None:
         """`--skip-bad`: record one skipped entry -- logged as
         `SKIP #<pr> <phase>: <reason>` (the reason echoed verbatim from the Stop
         that would otherwise have printed `TRAIN STOPPED`, its block class in
         brackets when the shape is a known one) and collected for skipped.json.
-        A red main is never skippable: the caller re-raises it."""
+        A red main is never skippable: the caller re-raises it. <head>, the head
+        the entry stopped at when the caller knows it, is kept in QUEUE_SEEN for
+        `already_held`'s moved-head re-admission (P690)."""
         self.log(f"SKIP #{pr} {phase}: " + (f"[{cls}] {why}" if cls else why))
         row = {"pr": pr, "phase": phase, "reason": why,
                "verdict": (getattr(self, "_seen", {}).get(str(pr)) or {}).get("verdict")}
         if cls:
             row["class"] = cls
         self.skipped.append(row)
-        self.seen_mark(pr, "skipped", cls)  # out of the pending layer: a skip is not still to run (P189)
+        self.seen_mark(pr, "skipped", cls, head)  # out of the pending layer: a skip is not still to run (P189)
+        self.release_worktrees(pr)  # P655: the skip ends the train's use of the entry's recarry worktree
 
-    def seen_mark(self, pr, state: str, cls: "str | None" = None) -> None:
+    def seen_mark(self, pr, state: str, cls: "str | None" = None, head: "str | None" = None) -> None:
         """Record <pr>'s new state in the live train's QUEUE_SEEN (and its
         QUEUE_PENDING view) under the lock; a no-op outside `batch`'s queue."""
         rec = getattr(self, "_seen", {}).get(str(pr))
@@ -4870,8 +5069,11 @@ class Train:
             return
         rec["state"] = state
         rec.pop("class", None)
+        rec.pop("head", None)
         if cls:
             rec["class"] = cls
+        if head and is_sha(head):
+            rec["head"] = head
         with queue_lock(self.state):
             if read_pid(self.state / QUEUE_OPEN) == os.getpid():
                 queue_seen_write(self.state, self._seen)
@@ -5041,7 +5243,8 @@ class Train:
                 self.log(f"ADD UNREADABLE (dropped): {ln[:160]}")
             fresh = []
             for e in self.drain_order(added):
-                held = already_held(int(e["pr"]), e.get("verdict"), self._seen, set())
+                held = already_held(int(e["pr"]), e.get("verdict"), self._seen, set(),
+                                    lambda n=int(e["pr"]): self.live_head(n))
                 if held:
                     self.log(f"ALREADY #{e['pr']}: {held}; not queued twice")
                     continue
@@ -5218,7 +5421,7 @@ class Train:
                 except Stop as s:
                     if s.step == "main":
                         raise
-                    self.skip(int(item["pr"]), s.step, s.why, s.cls)
+                    self.skip(int(item["pr"]), s.step, s.why, s.cls, skipped_head(s, item))
                     self.rejoin_candidate(item, s, rejoin)
             serial = [a for a in entries if a["route"]]
             # --overlap: re-carry every serial entry UP FRONT, before anything
@@ -5243,7 +5446,7 @@ class Train:
                     except Stop as s:
                         if s.step == "main" or not self.skip_bad:
                             raise
-                        self.skip(a["pr"], s.step, s.why, s.cls)
+                        self.skip(a["pr"], s.step, s.why, s.cls, skipped_head(s, a))
             if self.real and serial:
                 skipped = {s["pr"] for s in self.skipped[mine:]}
                 self.pre_approve([a for a in serial if a["pr"] not in skipped],
@@ -5309,7 +5512,7 @@ class Train:
                         raise
                     phase = "post-merge" if self.is_merged(a["pr"]) else s.step
                     recover = recover and phase != "post-merge"
-                    self.skip(a["pr"], phase, s.why, s.cls)
+                    self.skip(a["pr"], phase, s.why, s.cls, skipped_head(s, a))
             if cp:
                 self.sweep_bots()  # P289: after the batch's merges, before its serial entries recarry
             order = {int(item["pr"]): i for i, item in enumerate(queue)}
@@ -5329,7 +5532,7 @@ class Train:
                         if s.step == "main" or not self.skip_bad:
                             raise Stop(s.step, f"#{a['pr']} {s.why}", cls=s.cls) from None
                         self.skip(a["pr"], "post-merge" if self.is_merged(a["pr"]) else s.step,
-                                  f"#{a['pr']} {s.why}", s.cls)
+                                  f"#{a['pr']} {s.why}", s.cls, skipped_head(s, a))
                         self.rejoin_candidate(a, s, rejoin)
             if rejoin and self.real:
                 self.rejoin(rejoin, head_req)
@@ -5988,14 +6191,14 @@ def _self_test() -> int:
     # that turned green merges and the main-moved recovery recarries the entry.
     REF7 = (1, "X Pull request tvofi/r#7 is not mergeable: the merge commit cannot be cleanly created.")
     PEND, OK9 = (3, "AUTOMERGE PENDING #9"), (0, "AUTOMERGE OK #9")
-    rc, lines, calls = go({"bot_find": (0, "9"), "bot_guard": [PEND, OK9], "merge_outs": [REF7],
-                           "merge": ["OPEN None", "MERGED " + "e" * 40],
-                           "contains": [True, True, True, False, True], "heads": [H0, H0, H0, H1]},
+    rc, lines, calls = go({"bot_find": (0, "9"), "bot_guard": [PEND, OK9], "merge_outs": [REF7, REF7],
+                           "merge": ["OPEN None", "OPEN None", "MERGED " + "e" * 40],
+                           "contains": [True, True, True, True, False, True], "heads": [H0, H0, H0, H1]},
                           bot_prs=True, main_moved_tries=1)
-    check("P191: a refused attempt with a record PR now green merges it (BOT MERGED) and recovers "
+    check("P191: a second refused attempt with a record PR now green merges it (BOT MERGED) and recovers "
           "through MAIN-MOVED: recarried, merged at the new head",
           rc == 0 and [(c[3], c[-1]) for c in calls if c[:3] == ["gh", "pr", "merge"]]
-          == [("7", H0), ("9", "e" * 40), ("7", H1)]
+          == [("7", H0), ("7", H0), ("9", "e" * 40), ("7", H1)]
           and any(ln.startswith("BOT #9 MERGED") for ln in lines) and remerges(calls) == 1
           and any("[MAIN-MOVED] merge: the record PR #9 merged under the batch" in ln for ln in lines))
     for find, guard, word in (((0, "0"), OK9, "no open record PR"), ((0, "9"), PEND, "a record PR still pending")):
@@ -6007,6 +6210,26 @@ def _self_test() -> int:
               and sum("--find-open" in c for c in calls) == 2 and remerges(calls) == 0
               and "not merged after 3 attempts" in lines[-1] and not any("MAIN-MOVED" in ln for ln in lines)
               and (find[1] == "0" or sum(ln.startswith("BOT #9 pending") for ln in lines) == 2))
+    # P562 (S14-TRAIN-BOT-PR-VOIDS-PROOF): attempt 1's refusal sweeps nothing,
+    # and a policy refusal read as a wait sweeps nothing; a parked one still does.
+    POLREF = (1, "X Pull request tvofi/r#7 is not mergeable: the base branch policy prohibits the merge.")
+    for outs, what in (([REF7], "a refusal at attempt 1"), ([POLREF], "a policy refusal read as a wait")):
+        rc, lines, calls = go({"bot_find": (0, "9"), "bot_guard": [PEND, OK9], "merge_outs": list(outs),
+                               "merge": ["OPEN None", "MERGED " + "d" * 40]}, bot_prs=True, main_moved_tries=1)
+        check(f"P562: {what} with a green record PR open merges the entry at the next attempt, no BOT merge "
+              "(the #3405 shape: a green proof is not voided)",
+              rc == 0 and [c[3] for c in calls if c[:3] == ["gh", "pr", "merge"]] == ["7", "7"]
+              and not any(ln.startswith("BOT #9 MERGED") for ln in lines))
+    rc, lines, calls = go({"bot_find": (0, "9"), "bot_guard": [PEND, OK9], "merge_outs": [POLREF],
+                           "policy_state": (0, json.dumps({"mergeStateStatus": "BLOCKED", "reviewDecision": "APPROVED",
+                                                           "statusCheckRollup": [{"name": "fast", "status": "COMPLETED", "conclusion": "FAILURE"}]})),
+                           "merge": ["OPEN None", "OPEN None", "MERGED " + "e" * 40],
+                           "contains": [True, True, True, False, True], "heads": [H0, H0, H0, H1]},
+                          bot_prs=True, main_moved_tries=1)
+    check("P562: a policy refusal that parks (neither a wait nor a carriable approval) still sweeps the green "
+          "record PR first and recovers through MAIN-MOVED (the s44 shape, P191)",
+          any(ln.startswith("BOT #9 MERGED") for ln in lines)
+          and any("[MAIN-MOVED] merge: the record PR #9 merged under the batch" in ln for ln in lines))
     rc, lines, calls = go({"bot_find": (0, "9"), "merge_outs": [REF7] * 3, "merge": ["OPEN None"] * 3})
     check("P191 null: without --bot-prs a refused attempt sweeps nothing",
           rc == 1 and not any("record_row.py" in " ".join(c) for c in calls))
@@ -7130,6 +7353,28 @@ def _self_test() -> int:
     out, rm = release(["/nonexistent-state/wt/7"], "/nonexistent-state/wt/7", remove_rc=128)
     check("... and a failed remove of a registered one still logs NOT released (null control)",
           len(rm) == 1 and any("NOT released" in ln for ln in out))
+
+    def skip_release(pr):  # P655: a skip releases that entry's recarry worktree, and only it
+        out, calls_ = [], []
+        st = Path("/nonexistent-state")
+
+        def rrun(argv, cwd=ROOT, stdin=None):
+            calls_.append(argv)
+            if argv[:3] == ["git", "worktree", "list"]:
+                return 0, "".join(f"worktree {st}/wt/{n}\nHEAD {'a' * 40}\n\n" for n in (7, 8))
+            return 0, ""
+        t = Train("o/r", st, None, "the orchestrator", ("nightly-status",), 1,
+                  run=rrun, sleep=lambda s: None, log=out.append)
+        t.made_wts = [st / "wt" / "7", st / "wt" / "8"]
+        t.skip(pr, "recarry", f"#{pr} main does not merge without a resolution")
+        return out, [c[3] for c in calls_ if c[:3] == ["git", "worktree", "remove"]], t.made_wts
+    out, rm, left = skip_release(7)
+    check("P655: a skip releases the skipped entry's recarry worktree at the skip, never forced, and keeps "
+          "the other entry's", rm == ["/nonexistent-state/wt/7"] and left == [Path("/nonexistent-state/wt/8")]
+          and "released /nonexistent-state/wt/7" in out)
+    out, rm, left = skip_release(9)
+    check("P655 null: a skip of an entry whose worktree the run did not make (its queue entry's own) "
+          "removes nothing", rm == [] and len(left) == 2 and not any("released" in ln for ln in out))
     rc, lines, calls = go({"contains": [False], "heads": [H0, H1]})
     check("... and a queue entry's own worktree is never touched (null control)",
           rc == 0 and not any(c[:3] == ["git", "worktree", "remove"] for c in calls))
@@ -7302,6 +7547,8 @@ def _self_test() -> int:
     _queue_self_test(check)
     _stale_verdict_self_test(check)
     _introduced_self_test(check)
+    _moved_head_readmit_self_test(check)
+    _undefined_names_self_test(check)
     print(f"merge_train self-test: {passed + failed} checks, {failed} failed")
     return 1 if failed else 0
 
@@ -7352,6 +7599,134 @@ def selftest_scope_fixture() -> "tuple[str, str]":
     return wf, json.dumps(table)
 
 
+def _undefined_names_self_test(check) -> None:
+    """Carry dd8248c8 (#3661): the merge-time undefined-name detector the grade runs."""
+    base = "SEAT_WINDOW_MIN = 120\n\ndef idle(age):\n    return age > 1\n"
+    moved = "import owatch\n\ndef idle(age):\n    return age > 1\n"  # #3651: the name moved out
+    uses = base.replace("age > 1", "age > SEAT_WINDOW_MIN")                 # #3635: a read of it added
+    merged = moved.replace("age > 1", "age > SEAT_WINDOW_MIN")
+    check("dd8248c8: the #3661 shape -- one side removes a module name, the other adds a read -- is a collision",
+          collision_names(merged, moved, uses) == ["SEAT_WINDOW_MIN"])
+    check("dd8248c8 null: the hotfix's text (the read through the owner module) is no collision",
+          collision_names(merged.replace("> SEAT_WINDOW_MIN", "> owatch.SEAT_WINDOW_MIN"), moved, uses) == [])
+    check("dd8248c8 null: an undefined name already in a parent is that parent's, not the merge's",
+          collision_names(merged, merged, uses) == [])
+    check("dd8248c8: builtins, module dunders, a `global` assigned in a function, a class or def name, an "
+          "import and a later module assignment are bound; a name only read is not",
+          undefined_globals("import os\nclass A: pass\ndef f():\n    global G\n    G = 1\n"
+                            "def g():\n    return len(__file__), os, A, f, G, LATE, Q\nLATE = 2\n") == {"Q"})
+    check("dd8248c8: a star import reads as nothing undefined; a text that does not compile is None",
+          undefined_globals("from os import *\nprint(path)\n") == set() and undefined_globals("def (:\n") is None)
+    check("dd8248c8: a merge that stops compiling while both sides compile is `<syntax>`",
+          collision_names("def (:\n", base, uses) == ["<syntax>"] and collision_names("def (:\n", "def (:\n", uses) == [])
+    files = {("M", "x.py"): merged, ("B", "x.py"): moved, ("H", "x.py"): uses,
+             ("M", "y.py"): "Q\n", ("B", "y.py"): "", ("H", "y.py"): ""}
+
+    def run(argv, cwd=ROOT, stdin=None):
+        if argv[:2] == ["git", "merge-base"]:
+            return 0, "a" * 40 + "\n"
+        if argv[:2] == ["git", "diff"]:
+            return 0, {"B": "x.py\nb.py\ny.md\n", "H": "x.py\nh.py\ny.md\n"}[argv[-1]]
+        if argv[:2] == ["git", "show"]:
+            at, path = argv[2].split(":", 1)
+            return (0, files[(at, path)]) if (at, path) in files else (128, "fatal: path does not exist")
+        return 1, "unexpected"
+    t = Train("o/r", Path(tempfile.gettempdir()), None, "", (), 1, run=run, sleep=lambda s: None)
+    check("dd8248c8: Train.undefined_collisions reads only .py files both sides changed, at the merge and each side",
+          t.undefined_collisions("M", "B", "H") == ["x.py: SEAT_WINDOW_MIN"])
+    MC = "c" * 40
+    files.update({(MC, k[1]): v for k, v in list(files.items()) if k[0] == "M"})
+
+    def grun(argv, cwd=ROOT, stdin=None):
+        if argv[:2] == ["git", "commit-tree"]:
+            return 0, MC + "\n"
+        if argv[:2] in (["git", "worktree"], ["node", POLICY_LINT_REL]):
+            return 0, ""
+        return run(argv, cwd, stdin)
+    with tempfile.TemporaryDirectory() as d:
+        out: list[str] = []
+        t = Train("o/r", Path(d), None, "", (), 1, run=grun, sleep=lambda s: None, log=out.append)
+        red = t.grade_tree("e" * 40, "B", "H", ["x.py"], structure=False)
+        check("dd8248c8: the merge-tree grade runs the detector and reads its finding red, beside a green policy_lint",
+              red == ["undefined-names (x.py: SEAT_WINDOW_MIN)"]
+              and "grade undefined-names eeeeeeee: RED x.py: SEAT_WINDOW_MIN" in out)
+        files[(MC, "x.py")] = uses
+        check("dd8248c8 null: the same grade over a merge text with no collision is green",
+              t.grade_tree("e" * 40, "B", "H", ["x.py"], structure=False) == [])
+
+
+def _moved_head_readmit_self_test(check) -> None:
+    """P690 / S14-TRAIN-ADD-NO-CARRY-AFTER-SKIP: a skip records the head it
+    stopped at, and `already_held` re-admits that entry at the same verdict once
+    the pull request's head has moved, leaving `admit_add`'s carry rule to decide."""
+    V, H0, H1 = "a" * 40, "b" * 40, "c" * 40
+    rec = {"7": {"verdict": V, "state": "skipped", "head": H0}}
+    check("P690: a skip at verdict v whose head has since moved (the #3386 shape) is admitted at v",
+          already_held(7, V, rec, set(), lambda: H1) is None)
+    check("P690 null: the same skip with the head unchanged stays ALREADY",
+          "same verdict" in (already_held(7, V, rec, set(), lambda: H0) or ""))
+    check("P690 null: an unreadable live head holds as before (a failed read is never a moved head)",
+          "same verdict" in (already_held(7, V, rec, set(), lambda: None) or ""))
+
+    def boom():
+        raise AssertionError("live head read without a recorded head")
+    check("P690 null: a record with no head keeps today's hold, and the live head is not read",
+          "same verdict" in (already_held(7, V, {"7": {"verdict": V, "state": "skipped"}}, set(), boom) or ""))
+    check("P690 null: a new verdict is admitted, and a pending entry still held, whatever the head",
+          already_held(7, "d" * 40, rec, set(), lambda: H0) is None
+          and "still to run" in already_held(7, V, {"7": {"verdict": V, "state": "pending", "head": H0}},
+                                             set(), lambda: H1))
+    check("P690: the skipped head is a HeadRed's own, else the entry's recarry head, else none",
+          skipped_head(HeadRed("red", H0, ["gate"]), {"rc_head": H1}) == H0
+          and skipped_head(Stop("approve", "head moved"), {"rc_head": H1}) == H1
+          and skipped_head(Stop("approve", "head moved"), {}) is None)
+    with tempfile.TemporaryDirectory() as d:
+        st = Path(d)
+        heads = {7: H0}
+        out: list[str] = []
+
+        def run(argv, cwd=ROOT, stdin=None):
+            if "headRefOid" in argv:
+                return 0, heads[7]
+            return 0, "false"
+        t = Train("o/r", st, None, "the orchestrator", (), 1, run=run, sleep=lambda s: None, log=out.append)
+        t._seen, t._queue = {"7": {"verdict": V, "state": "pending"}}, {"closed": False}
+        t.skip(7, "ci", "#7 red at its head: gate", None, H0)
+        check("P690: Train.skip records the stopped head in the live train's QUEUE_SEEN record",
+              t._seen["7"].get("head") == H0 and t._seen["7"]["state"] == "skipped")
+        (st / QUEUE_OPEN).write_text(f"{os.getpid()}\n")
+        queue_seen_write(st, t._seen)
+        t.held_for_stamp = lambda pr: None
+        t.readmit_refusal = lambda item, rec: None
+
+        def add(admit):
+            out.clear()
+            t.admit_add = lambda item: admit
+            (st / QUEUE_SPOOL).unlink(missing_ok=True)
+            rc = train_add(t, {"pr": 7, "verdict": V}, [], launch=lambda *a: (None, "no launch"))
+            return rc, list(out)
+        rc, lines = add(None)
+        check("P690 null: add at v with the head unchanged is ALREADY, rc 0, nothing spooled",
+              rc == 0 and lines and lines[0].startswith("ALREADY #7") and not (st / QUEUE_SPOOL).exists())
+        heads[7] = H1  # a clean main merge moved the head
+        rc, lines = add(None)
+        check("P690: add at v after the head moved passes the hold to admit_add, whose carry says yes: ADDED",
+              rc == 0 and lines and lines[0].startswith("ADDED #7") and (st / QUEUE_SPOOL).exists())
+        rc, lines = add(f"carry: the verdict {V[:12]} does not carry to head {H1[:12]}")
+        check("P690: a content-changing move is refused by admit_add's carry rule (ADD REFUSED carry)",
+              rc == 1 and lines and lines[0].startswith("ADD REFUSED #7 carry:"))
+        heads[7] = "HTTP 502: Server Error"
+        check("P690: Train.live_head is None when the head read is not a sha (a failed read is never a head)",
+              t.live_head(7) is None)
+        heads[7] = H1
+        check("P690 null: Train.live_head returns a sha head as read", t.live_head(7) == H1)
+        t.seen_mark(7, "skipped", "queue")
+        check("P690: a seen_mark carrying no head drops the record's earlier head (no stale head outlives its skip)",
+              t._seen["7"] == {"verdict": V, "state": "skipped", "class": "queue"})
+        t.seen_mark(7, "skipped", None, H1)
+        check("P690 null: a seen_mark carrying a head records it", t._seen["7"].get("head") == H1)
+
+
 def _introduced_self_test(check) -> None:
     """R10-INTRODUCED-REDS-BARRIER, read by scope (CI-4): a SELFTESTS step red at
     the head that the diff's scope reaches is INTRODUCED, `classify --pr` reads
@@ -7427,6 +7802,57 @@ def _introduced_self_test(check) -> None:
           and any(c == f"git diff --no-renames --name-status {B}...{H}" for c in calls))
     check("the cost: one job-step read, and no read of the base's check runs or jobs",
           sum("actions/jobs/" in c for c in calls) == 1 and not any(f"commits/{B}/" in c for c in calls))
+    # PR 3682 item 674dc389: CI ran <head> merged into a newer main, whose step table
+    # holds a step main added after the merge base; its red is main's, not the PR's.
+    MB, MC = "3" * 40, "4" * 40
+    st_ = _selftest_scope()
+    wf2 = wf + ("      - name: added\n        id: added\n"
+                "        if: ${{ !cancelled() && steps.scope.outputs.added == 'true' }}\n"
+                "        run: python3 tools/added.py\n")
+    table2 = json.dumps({"steps": {x.id: {"run_sha": x.run_sha, "files": [f"tools/{x.id}.py"], "probes": [],
+                                          "dirs": [], "index": False, "objects": False}
+                                   for x in st_.job_steps(wf2) if x.gated}})
+    added_s = [{"name": "census", "conclusion": "failure"}, {"name": "added", "conclusion": "failure"}]
+
+    def merged_world(title):
+        calls2: list = []
+
+        def run(argv, cwd=ROOT, stdin=None):
+            a = " ".join(argv)
+            calls2.append(a)
+            if argv[:2] == ["git", "merge-base"]:
+                return 0, B + "\n"
+            if argv[:2] == ["git", "diff"]:
+                return 0, "M\ttools/census.py\n"
+            if argv[:2] == ["git", "show"]:
+                at, path = argv[2].split(":", 1)
+                return 0, ((wf2 if at == MC else wf) if path.endswith(".yml") else (table2 if at == MC else table))
+            if argv[:2] == ["git", "fetch"]:
+                return 0, ""
+            if argv[:2] == ["git", "rev-parse"] and argv[2].endswith("^1"):
+                return 0, MB + "\n"  # any merge's parent: only ci_merge's head guard rules out sha= the head
+            if "actions/runs/555" in a:
+                return (0, title) if title else (1, "HTTP 502")
+            if f"commits/{H}/check-runs" in a:
+                return 0, json.dumps(dict(job(11), details_url="https://github.com/o/r/actions/runs/555/job/11"))
+            if "actions/jobs/11" in a:
+                return 0, json.dumps(added_s)
+            return 1, "unexpected"
+        return Train("o/r", Path(tempfile.gettempdir()), None, "", (), 1, run=run, sleep=lambda s: None), calls2
+    tm, cm = merged_world(f"CI code pr=7 base=main sha={MC}")
+    rc, out = introduced_cmd(tm, H, None)
+    check("674dc389: a red on a step main added after the merge base is inherited: the scope is read at the "
+          "merge CI ran, against the main commit it merged into",
+          rc == 1 and out.splitlines()[0] == "INTRODUCED census" and len(out.splitlines()) == 2
+          and f"against {MB} merged as {MC[:12]}" in out
+          and any(c == f"git diff --no-renames --name-status {MB}...{H}" for c in cm)
+          and not any(c.startswith("git merge-base") for c in cm))
+    for why, title in (("an unreadable run", None), ("a run of the head itself (sha= the head)", f"CI code pr=- base=- sha={H}")):
+        tm, cm = merged_world(title)
+        rc, out = introduced_cmd(tm, H, None)
+        check(f"674dc389 null: {why} falls back to the merge base and the head's table (the main-added step counts)",
+              rc == 1 and out.splitlines()[:2] == ["INTRODUCED added", "INTRODUCED census"]
+              and f"against {B}: " in out and not any(c.startswith("git rev-parse") for c in cm))
     rc, line = classify_cmd(t, H, 7, False)
     check("classify --pr reads an introduced red RED with its INTRODUCED lines, the required set green",
           rc == 1 and line.startswith(f"RED {H} pending: none red: none introduced: 1")
@@ -8319,9 +8745,18 @@ def _gate_reader_barrier_self_test(check) -> None:
           and rollup_red_after_pass([stamped("gate", "SUCCESS", G2), stamped("gate", "FAILURE", G1),
                                      stamped("other", "FAILURE", "2026-11-12T12:00:00Z")], "gate") is False
           and rollup_red_after_pass([stamped("gate", "SUCCESS", ""), stamped("gate", "FAILURE", G2)], "gate") is False)
+    import inspect
+    check("R11-INSTR-head-readiness part D: Train.admit and queue_pre_flight.py's entry fetch the head through "
+          "the one checked Train.fetch_head, never an unchecked fetch of their own",
+          "self.fetch_head(pr, h)" in inspect.getsource(Train.admit)
+          and '"fetch", "-q", "origin", h])' not in inspect.getsource(Train.admit)
+          and "self.t.fetch_head(pr, h)" in (ROOT / "tools/audit/seat/queue_pre_flight.py").read_text())
     sh = (ROOT / "tools/audit/seat/merge_pr.sh").read_text()
-    check("P436 barrier: merge_pr.sh's raw latest-check red read is followed by a classify WAIT-wait before RED",
-          sh.index('conclusion=="failure"') < sh.index("merge_train.py} classify") < sh.index('echo "RED: $red"'))
+    check("P436 barrier (R11-INSTR-head-readiness part D): merge_pr.sh reads no check run of its own; its one "
+          "decision is the merge stage's classify, whose WAIT-wait precedes NOT READY",
+          "check-runs" not in sh.split("[ \"${1:-}\" = --self-test ]")[-1]
+          and sh.index("merge_train.py classify \"$S\"") < sh.index('[ "$crc" = 3 ] && { echo "WAIT-EXHAUSTED')
+          < sh.index('echo "NOT READY: $cls"') and "--stage merge" in sh)
 
 
 def _rollup_draft_self_test(check) -> None:
@@ -9697,6 +10132,28 @@ def _state_self_test(check, go, merged, throwaway_git_init) -> None:
     check("K15 (b): two stale check-runs over one workflow run re-run that run once, not once per check-run",
           rc == 0 and merged(calls) and sum(c[-1].endswith(("/rerun", "/rerun-failed-jobs")) for c in calls) == 1
           and sum(ln.startswith("STALE ") for ln in lines) == 1)
+    # P671 (TRAIN-WAIT-UNSTALE): a REQUIRED check-run queued over a completed run
+    # holds the head wait itself, which never reaches `land`'s `unstale`.
+    def wait_stale(run_status: str, clears: bool) -> dict:
+        w = {"runs": [cr("fast", "queued", None, cid=9, url=url)], "wf_runs": {"119308796140": run_status}}
+        if clears:
+            w["on_rerun"] = lambda: w.update(runs=[cr("fast", started="2")])
+        return w
+    posts = lambda calls: [c for c in calls if c[-1].endswith(("/rerun", "/rerun-failed-jobs"))]
+    rc, lines, calls = go(wait_stale("completed", True), polls=4)
+    check("P671: a required check-run queued over a completed run is re-run by the head wait at poll "
+          f"{STALE_POLL_FIRST}, once, and the wait concludes and merges (the #3455 shape)",
+          rc == 0 and merged(calls) and len(posts(calls)) == 1
+          and any(ln.startswith("STALE fast ") and "119308796140" in ln for ln in lines))
+    rc, lines, calls = go(wait_stale("in_progress", True), polls=4)
+    check("P671 null: a check-run pending over a run still in progress is not re-run, and the wait runs to its cap",
+          not merged(calls) and posts(calls) == [])
+    rc, lines, calls = go(wait_stale("completed", False), polls=3 + STALE_POLL_EVERY)
+    check("P671: a second stale pass at the same head re-runs nothing (one post across "
+          f"polls {STALE_POLL_FIRST} and {STALE_POLL_FIRST + STALE_POLL_EVERY})",
+          not merged(calls) and len(posts(calls)) == 1)
+    check("P671: the stale polls are 3, 9, 15 and no other in the first 15",
+          [k for k in range(1, 16) if stale_poll(k)] == [3, 9, 15])
     asked: list = []
 
     class _Hold:  # carry 6 (ii): a priority run queued for two polls, then none
@@ -12462,6 +12919,8 @@ def _parser() -> argparse.ArgumentParser:
                    help="a stamp's queue: the record pull requests every other queue holds HELD-FOR-STAMP "
                         "join it, so they merge in one batch before the tag (carry 15)")
     ad = sub.add_parser("add", parents=[common, train_opts],
+                        usage="merge_train.py add <pr> <verdict> [options] [-- train.sh flags]; <verdict> is owed "
+                              "except by --remove, and by --front on a spooled entry",
                         help="load one verdicted pull request into the state dir's live train (its next "
                              "batch), or start that train; the train.sh flags follow `--`")
     ad.add_argument("pr", type=int)
diff --git a/tools/audit/seat/owner_only.py b/tools/audit/seat/owner_only.py
index 3dbd4fb5ce..fe056ba799 100755
--- a/tools/audit/seat/owner_only.py
+++ b/tools/audit/seat/owner_only.py
@@ -2,7 +2,7 @@
 """The launcher of an owner-only audit dimension, and the probe that refuses a session able to publish.
 
     python3 -I owner_only.py launch --private-root DIR --owner-identity DIR [--deploy-key FILE]...
-                                    --model-env NAME [--token-fd N | --skip-mirror] -- <session command>
+                                    --model-env NAME [--token-fd N [--since ISO-UTC | --full] | --skip-mirror] -- <session command>
     python3 -I owner_only.py probe --private-root DIR
     python3 -I owner_only.py --self-test [--no-mutants]
 
@@ -25,7 +25,9 @@ this file is the only way a session of that account starts.
   3. runs the probe in that environment and stops on any line;
   4. runs tools/audit/seat/corpus_mirror.py, the one process that reads
      GitHub, handing it the read credential on --token-fd; the session never
-     sees that descriptor (--skip-mirror reuses a corpus already there);
+     sees that descriptor (--skip-mirror reuses a corpus already there), and
+     the window: by default the mirror's last 30 days, `--since` another
+     cutoff, `--full` every row (owner order, 2026-12-04);
   5. runs the probe again and replaces itself with the session command.
 
 `probe` exits 0 only when every line below is quiet. A line names a path or a
@@ -320,6 +322,10 @@ def launch(a, parent_env, view_of=Host, run_mirror=None, exec_=os.execvpe, say=p
     if (a.token_fd is None) == (not a.skip_mirror):
         say("owner_only: REFUSED give exactly one of --token-fd (the mirror reads GitHub first) and --skip-mirror")
         return 2
+    if a.since is not None and a.full:
+        say("owner_only: REFUSED --since and --full are exclusive")
+        return 2
+    window = ["--full"] if a.full else ["--since", a.since] if a.since is not None else []  # none: the mirror's default, 30 days
     try:
         env = session_env(root, a.model_env, parent_env)
     except ValueError as e:
@@ -340,7 +346,7 @@ def launch(a, parent_env, view_of=Host, run_mirror=None, exec_=os.execvpe, say=p
             say(f"owner_only: REFUSED --skip-mirror and no {os.path.join(root, MANIFEST)}")
             return 1
     else:
-        rc = (run_mirror or _run_mirror)(root, a.token_fd, env)
+        rc = (run_mirror or _run_mirror)(root, a.token_fd, env, window)
         if rc != 0:
             say(f"owner_only: REFUSED the corpus mirror exited {rc}; no session started")
             return 1
@@ -351,10 +357,10 @@ def launch(a, parent_env, view_of=Host, run_mirror=None, exec_=os.execvpe, say=p
     return 0
 
 
-def _run_mirror(root: str, token_fd: int, env: dict) -> int:
+def _run_mirror(root: str, token_fd: int, env: dict, window: list) -> int:
     """The mirror holds the read credential on a descriptor; the descriptor is closed before the session starts."""
     try:
-        return subprocess.run([sys.executable, "-I", str(MIRROR), "run", "--private-root", root, "--token-fd", str(token_fd)],
+        return subprocess.run([sys.executable, "-I", str(MIRROR), "run", "--private-root", root, "--token-fd", str(token_fd)] + window,
                               env=env, pass_fds=(token_fd,)).returncode
     finally:
         try:
@@ -378,6 +384,8 @@ def main(argv: list[str]) -> int:
     ap.add_argument("--model-env", default="")
     ap.add_argument("--token-fd", type=int)
     ap.add_argument("--skip-mirror", action="store_true")
+    ap.add_argument("--since", help="the mirror reads S3, S4 releases and S5 from this ISO UTC stamp on (default: the last 30 days)")
+    ap.add_argument("--full", action="store_true", help="the mirror reads every row: a full scan")
     a = ap.parse_args(argv)
     a.session = session
     if a.cmd == "probe":
@@ -723,7 +731,7 @@ def cases(m) -> dict[str, bool]:
         def run_launch(view_change=None, mirror_rc=0, **over):
             trace, said = [], []
             a = argparse.Namespace(private_root=root, owner_identity=[owner_id], deploy_key=[deploy], model_env="MODEL_KEY",
-                                   token_fd=7, skip_mirror=False, session=["session", "--flag"])
+                                   token_fd=7, skip_mirror=False, session=["session", "--flag"], since=None, full=False)
             for k, val in over.items():
                 setattr(a, k, val)
 
@@ -734,8 +742,8 @@ def cases(m) -> dict[str, bool]:
                     setattr(v, k, val)
                 return v
 
-            def mirror(rt, fd, e):
-                trace.append(("mirror", fd, sorted(e)))
+            def mirror(rt, fd, e, window):
+                trace.append(("mirror", fd, sorted(e), window))
                 return mirror_rc
 
             def exec_(prog, argv_, e):
@@ -748,6 +756,9 @@ def cases(m) -> dict[str, bool]:
             rc == 0 and [t if isinstance(t, str) else t[0] for t in trace] == ["probe", "mirror", "probe", "exec"] \
             and trace[1][1] == 7 and trace[3][1:3] == ("session", ["session", "--flag"]) and trace[3][3] == env \
             and "GH_TOKEN" not in trace[3][3] and secret not in said
+        windows = [[t[3] for t in run_launch(**o)[1] if t[0] == "mirror"] for o in ({}, {"since": "2026-11-01T00:00:00Z"}, {"full": True})]
+        r["launch window: the mirror gets no window (its 30-day default), --since its stamp, --full a full scan; both are refused before any probe"] = \
+            windows == [[[]], [["--since", "2026-11-01T00:00:00Z"]], [["--full"]]] and run_launch(since="2026-11-01T00:00:00Z", full=True)[:2] == (2, [])
         rc, trace, said = run_launch(view_change={"files": {deploy}})
         r["launch: a red probe starts neither the mirror nor the session"] = rc == 1 and trace == ["probe"] and "REFUSED" in said
         rc, trace, said = run_launch(mirror_rc=3)
@@ -836,6 +847,9 @@ MUTANTS = {
     "second probe": ('    if refused("before the session"):\n        return 1\n', "", "probe, mirror with the descriptor, probe again"),
     "mirror rc": ("        if rc != 0:\n", "        if False:\n", "mirror that fails"),
     "manifest": ("        if not os.path.isfile(os.path.join(root, MANIFEST)):\n", "        if False:\n", "no corpus manifest"),
+    "window: since passed": ('else ["--since", a.since] if a.since is not None else []', "else []", "launch window"),
+    "window: full passed": ('    window = ["--full"] if a.full else', "    window = [] if a.full else", "launch window"),
+    "window: exclusive": ("    if a.since is not None and a.full:\n", "    if False:\n", "launch window"),
     "one of": ("    if (a.token_fd is None) == (not a.skip_mirror):\n", "    if False:\n", "both or neither"),
     "umask": ("    old = os.umask(0o077)\n", "    old = os.umask(0o022)\n", "owner-only, the shim is installed"),
 }
diff --git a/tools/audit/seat/queue_pre_flight.py b/tools/audit/seat/queue_pre_flight.py
index c92234067d..5d0897090d 100644
--- a/tools/audit/seat/queue_pre_flight.py
+++ b/tools/audit/seat/queue_pre_flight.py
@@ -144,6 +144,10 @@ class PreFlight:
             o = self.t.run(["bash", mt.tool("app_approve"), "--carry", v, h])[1]
             if "CARRY: yes" not in o:
                 return "PARK", "carry", (o.strip().splitlines() or ["(no output)"])[-1][:200]
+        try:  # the train's own checked fetch: a head absent here is not a missing merge base
+            self.t.fetch_head(pr, h)
+        except mt.Stop as s:
+            return "PARK", s.step, s.why
         code, base = self.t.run(["git", "merge-base", "origin/main", h])
         if code or not mt.is_sha(base.strip()):
             return "PARK", "files", "git merge-base failed: " + base.strip()[-160:]
@@ -323,10 +327,15 @@ def _self_test() -> int:
             if "--carry" in a:
                 return 0, world.get("carry", "CARRY: yes only automatic merges")
             if argv[:2] == ["git", "fetch"]:
+                if world.get("origin_lacks") or (world.get("sha_unadvertised") and "refs/pull/" not in a):
+                    return 128, "fatal: couldn't find remote ref"
+                world["fetched"] = True
                 return 0, ""
             if "--is-ancestor" in argv:  # Train.freeable's P184 read: is the holder's HEAD inside origin/<br>
                 return (0 if world.get("behind") else 1), ""
             if "merge-base" in argv:
+                if world.get("absent") and not world.get("fetched"):  # the head is not in this clone yet
+                    return 128, f"fatal: Not a valid commit name {argv[-1]}"
                 if world.get("no_base"):
                     return 1, "fatal: no merge base"
                 return 0, "e" * 40
@@ -399,6 +408,18 @@ def _self_test() -> int:
 
     check("null control: an open, verdicted, rowed, non-policy entry passes",
           go() == ("PASS", "", ""))
+    _w = {"absent": True}
+    check("D pre-flight: a head absent from this clone and present at origin is fetched first and passes "
+          "(it read `PARK files`, a missing merge base, unfetched)", go(_w) == ("PASS", "", "") and _w.get("fetched"))
+    _w = {"absent": True, "sha_unadvertised": True}
+    _plain = {}
+    check("D pre-flight: a head origin serves only under refs/pull/<pr>/head (a fork's) is fetched there and "
+          "passes; null: a head the sha fetch lands reads no pull ref at all",
+          go(_w) == ("PASS", "", "") and any("refs/pull/7/head" in c for c in _w["calls"])
+          and go(_plain) == ("PASS", "", "") and not any("refs/pull/" in c for c in _plain["calls"]))
+    _w = {"absent": True, "origin_lacks": True}
+    check("D pre-flight null: a head absent at origin too still parks, on the head it could not fetch",
+          go(_w)[:2] == ("PARK", "head") and "could not fetch #7's head" in go(_w)[2])
     check("a verdict that is not 40-hex is a FAIL, the train's queue wording",
           go(verdict="xyz") == ("FAIL", "queue", "verdict 'xyz' is not a 40-hex sha"))
     check("a pull request that is not open is a FAIL",
diff --git a/tools/audit/seat/record_beat.py b/tools/audit/seat/record_beat.py
index a2d2c447f7..eb725f9e04 100644
--- a/tools/audit/seat/record_beat.py
+++ b/tools/audit/seat/record_beat.py
@@ -22,6 +22,13 @@ comment and for `postmerge.py`'s `set-stage owed` line: the group whose
 equality and never a prefix), else the group whose `resume.pr` is the merged
 number, else `no-group`. It never guesses a near match.
 
+Before any post, and again before a refused post is raised, `record` reads the
+record issue's thread (`thread_holds`): a comment starting `Merged #<pr> ` and
+holding the 40-character sha is the record, so the merge is recorded, nothing is
+posted and a `--retry` posts nothing either (the 2026-11-11 gh-shim refusal came
+after three posts landed, and the retries left three duplicates). An unreadable
+thread is no evidence either way: the post goes as before.
+
 A failure here is the caller's to print as OWED; it never undoes the merge.
 """
 from __future__ import annotations
@@ -120,6 +127,22 @@ def body_path(state_dir: Path, pr: int) -> Path:
     return d / f"record-{pr}.md"
 
 
+def thread_holds(repo: str, pr: int, sha: str, run=sh) -> "bool | None":
+    """Whether the record issue's thread already carries this merge's record: a
+    comment starting `Merged #<pr> ` and holding the full sha. None when the
+    thread cannot be read, which settles nothing."""
+    code, o = run(["gh", "api", "--paginate", "--slurp",
+                   f"/repos/{repo}/issues/{RECORD_ISSUE}/comments?per_page=100"])
+    try:
+        pages = json.loads(o) if code == 0 else None
+        comments = [c for page in pages for c in page]
+    except (ValueError, TypeError):
+        return None
+    head = f"Merged #{pr} "
+    return any(isinstance(c, dict) and (c.get("body") or "").startswith(head)
+               and sha in (c.get("body") or "") for c in comments)
+
+
 def record(pr: int, repo: str, state_dir: Path, f: dict, group: str, dry: bool, run=sh,
            out=print) -> str:
     """Post (or, dry, print) the comment; the body text. Owed on a refused post."""
@@ -132,8 +155,14 @@ def record(pr: int, repo: str, state_dir: Path, f: dict, group: str, dry: bool,
         out("DRY-RUN comment: " + text.rstrip("\n"))
         out("DRY-RUN command: " + " ".join(cmd))
         return text
+    if thread_holds(repo, pr, f["sha"], run):
+        out(f"#{pr} {f['sha']} already on #{RECORD_ISSUE}: nothing posted")
+        return text
     code, o = run(cmd)
     if code != 0:
+        if thread_holds(repo, pr, f["sha"], run):
+            out(f"#{pr} {f['sha']} is on #{RECORD_ISSUE} though the post exited {code}: recorded")
+            return text
         raise Owed(f"the #{RECORD_ISSUE} comment was refused ({o.strip()[-160:] or 'no output'})")
     return text
 
@@ -190,8 +219,8 @@ def self_test() -> int:
           resolve_group(roster, "weird/branch", 77) == "R10-PRN")
     check("no roster readable names no group", resolve_group(None, "fix/r9-fr-1", 11) == NO_GROUP)
 
-    def fake(rc_comment=0, state="MERGED", oid=full, resolves=True):
-        log = []
+    def fake(rc_comment=0, state="MERGED", oid=full, resolves=True, thread=None, thread_after=None):
+        log, reads = [], [0]
 
         def run(argv, stdin=None, cwd=None):
             log.append(argv)
@@ -203,6 +232,10 @@ def self_test() -> int:
                                       **({"body": "the merged body"} if "body" in argv[-1].split(",") else {})})
             if "rev-parse" in j:
                 return (0, full + "\n") if resolves else (1, "")
+            if argv[:2] == ["gh", "api"] and thread is not None:
+                reads[0] += 1
+                seen = thread_after if (reads[0] > 1 and thread_after is not None) else thread
+                return 0, json.dumps([[{"body": b} for b in seen]])
             if "gh_comment.py" in j:
                 return rc_comment, "refused: read-back differs" if rc_comment else "ok"
             return 0, ""
@@ -238,6 +271,36 @@ def self_test() -> int:
             check("a refused comment is owed", False)
         except Owed as e:
             check("a refused comment (read-back mismatch) is owed", "refused" in str(e), e)
+        line = f"Merged #7 {full} (R9-FR-1). Closed issues: #3 #9. Leaves #{RECORD_ISSUE} open.\n"
+        posts = lambda lg: sum("gh_comment.py" in " ".join(a) for a in lg)
+        for name, kw, want_posts, want_say in (
+                ("a thread already holding the record: zero posts, even a clean run", dict(thread=[line]), 0, "nothing posted"),
+                ("a post that exits 1 while the thread holds the record: recorded, not owed",
+                 dict(thread=[line], rc_comment=1), 0, "nothing posted"),
+                ("a thread lacking the record before the post and holding it after a post that exits 1: one post, recorded, not owed",
+                 dict(thread=["Merged #8 x"], thread_after=[line], rc_comment=1), 1, "though the post exited 1: recorded"),
+                ("a thread holding this PR's number with another sha is not the record: posts once",
+                 dict(thread=[f"Merged #7 {'f' * 40} (R9-FR-1)."]), 1, None),
+                ("a thread holding another PR's number with this sha is not the record: posts once",
+                 dict(thread=[f"Merged #8 {full} (R9-FR-1)."]), 1, None),
+                ("a comment quoting the record line after its start is not the record: posts once",
+                 dict(thread=[f"Correction: Merged #7 {full} (R9-FR-1)."]), 1, None),
+                ("a thread holding #70 with this sha is not #7's record: posts once",
+                 dict(thread=[f"Merged #70 {full} (R9-FR-1)."]), 1, None),
+                ("null control: a thread without the record posts exactly once", dict(thread=["Merged #8 x"]), 1, None)):
+            r3, lg = fake(**kw)
+            said = []
+            try:
+                record(7, DEFAULT_REPO, Path(td), f, "R9-FR-1", False, r3, said.append)
+                check(name, posts(lg) == want_posts and (want_say is None or want_say in " ".join(said)), (lg, said))
+            except Owed as e:
+                check(name, False, e)
+        r4, lg = fake(rc_comment=1, thread=["Merged #8 x"])
+        try:
+            record(7, DEFAULT_REPO, Path(td), f, "R9-FR-1", False, r4)
+            check("null control: exit 1 with no record in the thread stays owed", False)
+        except Owed:
+            check("null control: exit 1 with no record in the thread stays owed", posts(lg) == 1)
         for kw, why in ((dict(state="OPEN"), "not merged"), (dict(resolves=False), "full sha")):
             r2, _ = fake(**kw)
             try:
@@ -245,6 +308,26 @@ def self_test() -> int:
                 check(f"owed: {why}", False)
             except Owed as e:
                 check(f"owed: {why}", why in str(e), e)
+    # gh per argv: --paginate --slurp is a list of pages; --paginate alone merges the pages
+    # into one flat list; neither flag is page 1 only. The record sits on page 2.
+    rec = {"body": f"Merged #7 {full} (R9-FR-1)."}
+    pages = [[{"body": f"Merged #8 {'e' * 40}"}] * 100, [None, "not a comment", rec]]
+
+    def gh_pages(rc=0):
+        def run(argv):
+            if "--paginate" in argv and "--slurp" in argv:
+                return rc, json.dumps(pages)
+            return rc, json.dumps(pages[0] + pages[1] if "--paginate" in argv else pages[0])
+        return run
+    for name, sha, rc, want in (
+            ("a record on page 2 beside non-dict elements is read, under --paginate --slurp", full, 0, True),
+            ("null control: the same thread under another sha is not the record", "f" * 40, 0, False),
+            ("gh exiting 1 while printing a list holding the record settles nothing", full, 1, None)):
+        try:
+            got = thread_holds(DEFAULT_REPO, 7, sha, gh_pages(rc))
+        except Exception as e:  # a non-dict element must not raise
+            got = e
+        check(name, got is want, got)
     print(f"record_beat self-test: {n[0]} checks, {len(fails)} failed")
     return 1 if fails else 0
 
diff --git a/tools/audit/seat/review_packet.py b/tools/audit/seat/review_packet.py
index 7e9e3ed69f..759f465b74 100644
--- a/tools/audit/seat/review_packet.py
+++ b/tools/audit/seat/review_packet.py
@@ -208,13 +208,15 @@ def required_reading(pr: int, head: str) -> tuple[str, str]:
     red, or one beside a re-running unit, it reads WAIT) and of K15 (d)'s raise
     exception (P345). The packet's own latest-run-per-name digest never decides
     alone: bus.sh dispatches on this same answer, and the two disagreeing is
-    #3379's deadlock. A verdict whose word does not match its rc, a line naming
-    another head, or a classifier that cannot run is ("RED", why): fail closed.
-    HPO_PACKET_CLASSIFY replaces the command (the self-test's stub)."""
-    cmd = shlex.split(os.environ.get("HPO_PACKET_CLASSIFY", "")) or [
-        sys.executable, str(ROOT / "tools/audit/seat/merge_train.py")]
+    #3379's deadlock. Asked at head_ready's review stage (R11-INSTR-head-readiness
+    part C), the line bus.sh's dispatch mints on, so a hand-fired reviewer meets
+    the same answer (`stage_refusal`). A verdict whose word does not match its
+    rc, a line naming another head, or a classifier that cannot run is
+    ("RED", why): fail closed. HPO_CLASSIFY, read in merge_train.py, replaces
+    the command for every caller (the self-test's stub)."""
     try:
-        r = subprocess.run([*cmd, "classify", head, "--repo", REPO, "--pr", str(pr)],
+        r = subprocess.run([sys.executable, "-I", str(ROOT / "tools/audit/seat/merge_train.py"), "classify", head,
+                            "--repo", REPO, "--pr", str(pr), "--stage", "review"],
                            capture_output=True, text=True)
     except OSError as e:
         return "RED", f"classify could not run: {e}"
@@ -226,6 +228,32 @@ def required_reading(pr: int, head: str) -> tuple[str, str]:
     return "RED", f"classify unreadable (rc {r.returncode}): {last[:200]}"
 
 
+#: The suffix `classify --stage` appends (head_ready.Answer.suffix).
+STAGE_LINE = re.compile(r"\bstage: (\w+) (ready|pending|not-ready) cause: (\S+) reds: (.*)$")
+#: `required_reading`'s own fail-closed lines: no classify answer was read.
+CLASSIFY_UNREAD = ("classify unreadable", "classify could not run")
+
+
+def stage_refusal(read: "tuple[str, str] | None", head: str) -> "str | None":
+    """The packet's first refusal from `required_reading`'s line at the review
+    stage: pending names what it waits on, not ready its cause and classed reds,
+    an unread classifier fails closed. None when ready, or for a read with no
+    stage suffix (a facts dict built before the stage was asked)."""
+    if read is None:
+        return None
+    word, why = read
+    if why.startswith(CLASSIFY_UNREAD):
+        return f"head-ready: not ready at stage review: unread: {why}"
+    m = STAGE_LINE.search(why)
+    if not m or m.group(2) == "ready":
+        return None
+    tail = " (head_ready's review column, the answer bus.sh's dispatch mints on: re-render once it reads ready)"
+    if m.group(2) == "pending":
+        waits = why.removeprefix("pending: ").split(" red: ", 1)[0] if why.startswith("pending: ") else "none"
+        return f"head-ready: pending at stage review on {head}, waits on: {waits}" + tail
+    return f"head-ready: not ready at stage review on {head}: {m.group(3)}, reds: {m.group(4)}" + tail
+
+
 def introduced_reading(head: str, base: str, read=None, git_read=None) -> tuple[list[str], str]:
     """(INTRODUCED step names, how read) of the head's instrument-self-tests job,
     scoped by the diff <base>...<head> (merge_train.selftest_unreached, CI-4), by
@@ -274,16 +302,19 @@ def introduced_reading(head: str, base: str, read=None, git_read=None) -> tuple[
     return names, how
 
 
-def ci_facts(pr: int, head: str, base: str, read=None, git_read=None, state: Path | None = None) -> dict:
-    """gather's check-run keys at <head>: the gate digest, classify's reading of
-    a required red, and the INTRODUCED reading scoped by <base>; `read` replaces gh.
+def ci_facts(pr: int, head: str, base: str, read=None, git_read=None, state: Path | None = None,
+             classify=None) -> dict:
+    """gather's check-run keys at <head>: the gate digest, classify's review-stage
+    answer (asked at every head: a pending or moved head has no red to prompt
+    it), and the INTRODUCED reading scoped by <base>; `read` replaces gh and
+    `classify` `required_reading`.
     With <state> (gather's `unread_state()`), the INTRODUCED read's consecutive
     unread count on <pr> (unread.tally), which `build` reads; without it, none,
     and an unreadable read refuses at once."""
     read = read or gh
     gate = gate_digest(read(f"repos/{REPO}/commits/{head}/check-runs?per_page=100").get("check_runs", []))
     intro = introduced_reading(head, base, read, git_read)
-    facts = {"gate": gate, "required_read": required_reading(pr, head) if set(gate[2]) & set(REQUIRED) else None,
+    facts = {"gate": gate, "required_read": (classify or required_reading)(pr, head),
              "introduced": intro}
     if state is not None:
         facts["introduced_unread"] = unread.tally(state, f"introduced-red:{pr}", intro[1].startswith("unreadable"))
@@ -379,15 +410,28 @@ def landed_cites(body: str) -> list[tuple[int, str]]:
     return out
 
 
-def unlanded_carries(cites: list[tuple[int, str]], carries_at, on_roster) -> list[str]:
+def is_commit(rev: str) -> bool:
+    """Whether <rev> names a commit in this clone: review_carry.resolve_commit's own test."""
+    import review_carry
+    try:
+        review_carry.resolve_commit(str(repo()), rev)
+    except review_carry.Undecidable:
+        return False
+    return True
+
+
+def unlanded_carries(cites: list[tuple[int, str]], carries_at, on_roster, commit=lambda sha: True) -> list[str]:
     """Each cited carry that is not on the roster ref at its cited sha (L5).
     `on_roster(sha)`: the sha is on the roster ref; `carries_at(sha)`: how many
     carries the group's roster entry holds there (0 when it cannot be read). Both
     must hold: a sha off the ref cites a commit the round never took, and a sha
-    on it can predate the carry."""
+    on it can predate the carry. An id `commit(id)` (is_commit) does not resolve
+    is that carry's own line, never an ancestry read raising for the packet."""
     out = []
     for n, sha in cites:
-        if not on_roster(sha):
+        if not commit(sha):
+            out.append(f"carry-landed: unlanded: {sha} is not a commit (carry {n} is cited as landed at it)")
+        elif not on_roster(sha):
             out.append(f"carry-landed: carry {n} is cited as landed at {sha}, which is not on the roster ref")
         elif carries_at(sha) < n:
             out.append(f"carry-landed: carry {n} is cited as landed at {sha}, whose roster entry holds {carries_at(sha)}")
@@ -756,7 +800,7 @@ def build(facts: dict) -> tuple[list[str], list[str], str]:
             owed_adv.append(
                 f"required-{word.lower()}: required context `{n}` reads concluded failure at {head} in the "
                 f"digest, but merge_train.py classify --pr reads {word} ({why}): classify decides, as "
-                "bus.sh's dispatch does, and a pending check never refuses")
+                "bus.sh's dispatch does: a pending answer refuses only as the head-ready line")
         else:
             refusals.append(f"required-red: required context `{n}` concluded failure at {head}"
                             + (f" (merge_train.py classify --pr reads {word} {why})" if why else ""))
@@ -777,6 +821,8 @@ def build(facts: dict) -> tuple[list[str], list[str], str]:
     refusals += facts.get("unlanded", [])
     if facts.get("handoff"):
         refusals.append(f"handoff-not-applied: {facts['handoff']}")
+    staged = stage_refusal(facts.get("required_read"), head)
+    refusals = ([staged] if staged else []) + refusals
     advisories = [a for a in facts.get("advisories", [])] + owed_adv + intro_adv
     parts = [
         f"# Review packet #{facts['pr']}",
@@ -829,12 +875,12 @@ def gather(a) -> dict:
     handoff, snap_adv = handoff_not_applied(
         branch, head, origin_handoff_tip, is_ancestor, body, rr.removeprefix("origin/handoff/") if rr else None,
         lambda sha, tip: git("rev-list", "--count", f"{sha}..{tip}").strip())
-    unlanded: list[str] = []
+    unlanded, roster_adv = [], []
     cites = landed_cites(body)
     if cites:  # no roster read at all for a body that cites no landed carry
         rref = fetch_roster_ref(None)
         on_roster, carries_at = roster_carry_reader(handoff_topics(branch), rref)
-        unlanded = unlanded_carries(cites, carries_at, on_roster)
+        unlanded, roster_adv = landed_reading(cites, carries_at, on_roster)
     ci = ci_facts(a.pr, head, base, state=unread_state())
     gate = ci["gate"]
     crc, cout = tool([sys.executable, "-I", "tools/audit/carry_audit.py", "check", "--body", "{BODY}"], body)
@@ -845,6 +891,7 @@ def gather(a) -> dict:
     host = [w for w in [ref_privacy.body_refusal(body, ident)] if w]
     host += ref_privacy.content_refusals(ref_privacy.added_lines(base, head, repo()), ident)
     open_prs, boarded = hot_prs(touched)
+    hot, hot_adv = hot_reading(hot_file_refusals(touched, open_prs, boarded or set(), a.pr), boarded)
     return {
         "pr": a.pr, "head": head, "base": base, "body": body, **ci,
         "branch": branch, "unlanded": unlanded, "head_named": named,
@@ -852,10 +899,7 @@ def gather(a) -> dict:
         "pr_head": (pr.get("head") or {}).get("sha"),
         "structure": None if a.no_structure else structure_at_merge(main, head),
         "red_unanswered": red_unanswered, "host": host, "handoff": handoff,
-        "hot": hot_file_refusals(touched, open_prs, boarded, a.pr),
-        "advisories": ([] if os.environ.get("HPO_BUS_TRAIN_STATE") or not open_prs
-                       else ["hot-file: HPO_BUS_TRAIN_STATE is unset, so every merge verdict reads unboarded"])
-        + ([snap_adv] if snap_adv else []),
+        "hot": hot, "advisories": hot_adv + roster_adv + ([snap_adv] if snap_adv else []),
         "harness_label": label,
         "harness_base": run_harness(data, base, a.harness_arg) if data else "not run",
         "harness_head": run_harness(data, head, a.harness_arg) if data else "not run",
@@ -873,7 +917,7 @@ def scope_facts(pr: int, rh: str | None, base: str, head: str, read_verdict=None
             "diff": git("diff", rh, head) if delta else git("diff", f"{base}...{head}")}
 
 
-def hot_prs(touched: set[str]) -> tuple[list[dict], set[int]]:
+def hot_prs(touched: set[str]) -> "tuple[list[dict], set[int] | None]":
     """(open pull requests, boarded numbers) the hot-file rule reads; no read
     at all when the diff touches no hot file."""
     open_prs: list[dict] = []
@@ -911,19 +955,43 @@ def handoff(a) -> int:
     open_prs, boarded = hot_prs(touched)
     anc = lambda sha: subprocess.run(  # noqa: E731
         ["git", "merge-base", "--is-ancestor", sha, head], cwd=repo(), capture_output=True).returncode == 0
-    refusals = handoff_refusals(structure_at_merge(a.main, head),
-                                handoff_hot(touched, open_prs, boarded, a.topic, anc), unnamed,
-                                unlanded_carries(landed_cites(body), *reversed(roster_carry_reader([a.topic], ref))), base)
+    hot, hot_adv = hot_reading(handoff_hot(touched, open_prs, boarded or set(), a.topic, anc), boarded)
+    unlanded, roster_adv = landed_reading(landed_cites(body), *reversed(roster_carry_reader([a.topic], ref)))
+    refusals = handoff_refusals(structure_at_merge(a.main, head), hot, unnamed, unlanded, base)
+    for x in hot_adv + roster_adv:
+        print(f"review_packet: ADVISORY {x}", file=sys.stderr)
     for x in refusals:
         print(f"review_packet: REFUSE {x}", file=sys.stderr)
     print(f"review-packet handoff: {gid or 'no group'} at {head[:12]}, {live} live, {carries if isinstance(carries, int) else len(carries)} dispatched carries, {len(refusals)} refused")
     return 1 if refusals else 0
 
 
-def train_boarded() -> set[int]:
+def hot_reading(lines: list[str], boarded: "set[int] | None") -> tuple[list[str], list[str]]:
+    """(refusals, advisories) of the hot-file rule's lines: with the boarded
+    fact unread (`train_boarded` None, a cloud seat's unset train state) a
+    shared hot file is an advisory, never a refusal read off an empty train;
+    an `own-pr` note refuses either way."""
+    if boarded is not None:
+        return lines, []
+    return ([x for x in lines if x.startswith("own-pr:")],
+            [f"hot-file: unread: HPO_BUS_TRAIN_STATE is unset, so whether this merge verdict is boarded is unread: {x}"
+             for x in lines if not x.startswith("own-pr:")])
+
+
+def landed_reading(cites, carries_at, on_roster) -> tuple[list[str], list[str]]:
+    """(refusals, advisories) of the landed-carry rule: a roster ref that is not
+    an object here leaves every cite unread, an advisory, not the packet UNAVAILABLE."""
+    try:
+        return unlanded_carries(cites, carries_at, on_roster, is_commit), []
+    except Unavailable as e:
+        return [], [f"carry-landed: unread: the roster ref is not readable here: {e}"]
+
+
+def train_boarded() -> "set[int] | None":
+    """The pull requests boarded on the train; None (unread) when HPO_BUS_TRAIN_STATE is unset."""
     state = os.environ.get("HPO_BUS_TRAIN_STATE")
     if not state:
-        return set()
+        return None
     import merge_train
     st = Path(state)
     spooled, _ = merge_train.spool_read(st)
@@ -1060,8 +1128,8 @@ def _self_test() -> int:
     with tempfile.TemporaryDirectory() as d:
         stub = Path(d) / "classify.sh"
         stub.write_text('echo "$*" > "$(dirname "$0")/argv"; echo "${PK_OUT:-}"; exit "${PK_RC:-1}"\n')
-        saved = os.environ.get("HPO_PACKET_CLASSIFY")
-        os.environ["HPO_PACKET_CLASSIFY"] = f"bash {stub}"
+        saved = os.environ.get("HPO_CLASSIFY")
+        os.environ["HPO_CLASSIFY"] = f"bash {stub}"
         try:
             os.environ.update(PK_OUT=f"APPROVAL-OWED {H} 1 budget raise(s): why", PK_RC="4")
             got = required_reading(7, H)
@@ -1079,13 +1147,13 @@ def _self_test() -> int:
         finally:
             os.environ.pop("PK_OUT", None), os.environ.pop("PK_RC", None)
             if saved is None:
-                os.environ.pop("HPO_PACKET_CLASSIFY", None)
+                os.environ.pop("HPO_CLASSIFY", None)
             else:
-                os.environ["HPO_PACKET_CLASSIFY"] = saved
+                os.environ["HPO_CLASSIFY"] = saved
     check("P345: the reason is classify --pr's own APPROVAL-OWED line at rc 4, asked with the pull "
           "request; RED (rc 1), a line naming another head, and the line at any rc but 4 are RED (null controls)",
           got == ("APPROVAL-OWED", "1 budget raise(s): why") and argv[:2] == ["classify", H]
-          and argv[-2:] == ["--pr", "7"] and red_line == ("RED", "pending: none red: gate")
+          and argv[-4:] == ["--pr", "7", "--stage", "review"] and red_line == ("RED", "pending: none red: gate")
           and other[0] == "RED" and wrong_rc[0] == "RED")
     check("#3379: classify's WAIT line at rc 3 is WAIT; a REFUSE at rc 2 (unread) fails closed as RED, naming it",
           wait_line == ("WAIT", "pending: budget-raise-gate red: none")
@@ -1654,20 +1722,96 @@ def _self_test() -> int:
         check("l3.tally: one key's consecutive unread count, reset by a read, keys apart; "
               "an unreadable state file restarts at this result",
               got == [1, 2, 1, 3, 0, 1] and l3.tally(st, "k", True) == 1)
+    READY_READ = ("GREEN", "pending: none red: none stage: review ready cause: none reds: none")
+    asks: list = []
+
+    def asked(pr, head):  # classify's stand-in: records the ask, answers ready
+        asks.append((pr, head))
+        return READY_READ
     with tempfile.TemporaryDirectory() as d:
         st = Path(d) / "unread.json"
         bad = reader(hs, broken=("/jobs/1",))[0]
-        counts = [ci_facts(7, H, B, bad, census, state=st).get("introduced_unread") for _ in range(2)]
-        counts.append(ci_facts(8, H, B, bad, census, state=st).get("introduced_unread"))
-        counts.append(ci_facts(7, H, B, reader(hs)[0], census, state=st).get("introduced_unread"))
-        counts.append(ci_facts(7, H, B, bad, census, state=st).get("introduced_unread"))
+        counts = [ci_facts(7, H, B, bad, census, state=st, classify=asked).get("introduced_unread") for _ in range(2)]
+        counts.append(ci_facts(8, H, B, bad, census, state=st, classify=asked).get("introduced_unread"))
+        counts.append(ci_facts(7, H, B, reader(hs)[0], census, state=st, classify=asked).get("introduced_unread"))
+        counts.append(ci_facts(7, H, B, bad, census, state=st, classify=asked).get("introduced_unread"))
         check("L3: ci_facts counts one pull request's consecutive unread reads; another PR is apart; a read resets",
               counts == [1, 2, 1, 0, 1])
-    facts = ci_facts(7, H, B, reader(hs)[0], census)
-    check("gather's ci_facts carries the INTRODUCED reading build refuses (M9: its wiring)",
-          facts["introduced"][0] == ["census"] and facts["required_read"] is None
+    asks.clear()
+    facts = ci_facts(7, H, B, reader(hs)[0], census, classify=asked)
+    check("gather's ci_facts carries the INTRODUCED reading build refuses (M9: its wiring), and asks classify "
+          "the review stage at every head, a head with no required red included (part C)",
+          facts["introduced"][0] == ["census"] and facts["required_read"] == READY_READ and asks == [(7, H)]
           and refused("introduced-red", introduced=facts["introduced"]))
-
+    # R11-INSTR-head-readiness part C: the hand-fired reviewer meets head_ready's review answer
+    # as the packet's first refusal; the carry and hot-file reads refuse their own line, not the packet.
+    pend = ("WAIT", f"pending: tests / fast red: none stage: review pending cause: checks reds: none")
+    intro = ("RED", "pending: none red: gate stage: review not-ready cause: red-introduced reds: gate=introduced")
+    r_p, _, _ = build({**clean, "required_read": pend})
+    r_n, _, _ = build({**clean, "gate": gate_digest(redgate), "required_read": intro})
+    check("C packet: a head pending at the review stage refuses first, naming what it waits on; one not ready "
+          "refuses first with its cause and classed reds",
+          r_p[:1] == [r_p[0]] and r_p[0].startswith(f"head-ready: pending at stage review on {H}, waits on: tests / fast")
+          and r_n[0].startswith(f"head-ready: not ready at stage review on {H}: red-introduced, reds: gate=introduced"))
+    check("C packet null: a ready answer, and a read with no stage suffix (a facts dict built before the "
+          "stage was asked), add no head-ready refusal; an unread classifier fails closed",
+          build({**clean, "required_read": READY_READ})[0] == []
+          and not any(x.startswith("head-ready") for x in build({**clean, "required_read": ("WAIT", "pending: gate red: none")})[0])
+          and (stage_refusal(("RED", "classify unreadable (rc 2): REFUSE ci"), H) or "").startswith("head-ready: not ready at stage review: unread"))
+    domain = [(ans, cause, reds, waits) for ans in ("ready", "pending", "not-ready")
+              for cause in ("none", "checks", "approval", "moved", "conflict", "red-introduced", "red-inherited", "unread")
+              for reds in ("none", "tests / fast gate=introduced", "a=inherited b / c=unread")
+              for waits in ("none", "tests / lint (3.14) gate")]
+    wrong = [d for d in domain for got in [stage_refusal(
+        ({"ready": "GREEN", "pending": "WAIT"}.get(d[0], "RED"),
+         f"pending: {d[3]} red: x stage: review {d[0]} cause: {d[1]} reds: {d[2]}"), H)]
+        if (got is None) != (d[0] == "ready")
+        or (d[0] == "pending" and f"waits on: {d[3]} (" not in got)
+        or (d[0] == "not-ready" and f": {d[1]}, reds: {d[2]} (" not in got)]
+    check(f"C packet domain: every (answer, cause, reds, waits) of the stage suffix, {len(domain)} lines, names with "
+          "spaces included, refuses exactly when not ready, naming its waits or its cause and reds",
+          len(domain) == 144 and wrong == [])
+    real = git("rev-parse", "HEAD").strip()
+    try:
+        is_ancestor("deadbee0", "HEAD")
+        base_raised = False
+    except Unavailable:
+        base_raised = True
+    got_nc, adv_nc = landed_reading([(3, "deadbee0"), (2, real)], lambda sha: 9, lambda sha: is_ancestor(sha, "HEAD"))
+    check("C carry: a landed citation at an id that is not a commit (deadbee0) is that carry's own "
+          "`unlanded: <id> is not a commit` line, where the ancestry read raises for the whole packet; "
+          "null: a real commit beside it is read on, and `R11-CARRY-3` is no commit either",
+          base_raised and got_nc == ["carry-landed: unlanded: deadbee0 is not a commit (carry 3 is cited as landed at it)"]
+          and adv_nc == [] and not is_commit("R11-CARRY-3") and is_commit(real))
+    got_off, _ = landed_reading([(2, real)], lambda sha: 9, lambda sha: False)
+    got_un, adv_un = landed_reading([(2, real)], lambda sha: 9, lambda sha: is_ancestor(sha, "0" * 40))
+    check("C carry: a roster ref that is not an object leaves the cite unread, an advisory; null: a commit "
+          "off a readable roster ref still refuses",
+          got_un == [] and len(adv_un) == 1 and adv_un[0].startswith("carry-landed: unread:")
+          and len(got_off) == 1 and "not on the roster ref" in got_off[0])
+    held = [{"number": 9, "head": "c" * 40, "files": [HOT_FILES[0]], "merge_verdict_head": "c" * 40}]
+    lines = hot_file_refusals({HOT_FILES[0]}, held, set(), 7)
+    check("C hot-file: with the train state unset (boarded unread) a shared hot file is an advisory, not a "
+          "refusal; null: a read train that does not board it refuses",
+          hot_reading(lines, None)[0] == [] and len(hot_reading(lines, None)[1]) == 1
+          and hot_reading(lines, None)[1][0].startswith("hot-file: unread:")
+          and hot_reading(lines, set()) == (lines, []) and len(lines) == 1
+          and hot_reading(lines + ["own-pr: ambiguous, #1 and #2 both qualify"], None)[0] == ["own-pr: ambiguous, #1 and #2 both qualify"])
+
+    import inspect
+    saved_ts = os.environ.pop("HPO_BUS_TRAIN_STATE", None)
+    try:
+        unset_boarded = train_boarded()
+    finally:
+        if saved_ts is not None:
+            os.environ["HPO_BUS_TRAIN_STATE"] = saved_ts
+    g_src, h_src = inspect.getsource(gather), inspect.getsource(handoff)
+    check("C wiring: gather and handoff read the landed carries and the hot files through landed_reading and "
+          "hot_reading, and an unset train state is an unread boarded fact (None), not an empty train",
+          unset_boarded is None and "landed_reading(cites, carries_at, on_roster)" in g_src
+          and "unlanded, roster_adv = [], []" in g_src
+          and "hot_reading(hot_file_refusals(" in g_src and "landed_reading(landed_cites(body)" in h_src
+          and "hot_reading(handoff_hot(" in h_src)
     print(f"review_packet self-test: {passed + failed} checks, {failed} failed")
     return 1 if failed else 0
 
diff --git a/tools/audit/seat/train.sh b/tools/audit/seat/train.sh
index f5b09450f5..0b2a394952 100755
--- a/tools/audit/seat/train.sh
+++ b/tools/audit/seat/train.sh
@@ -11,9 +11,12 @@
 #
 # `add` loads one verdicted pull request into the state dir's live train -- it
 # joins the batch after the one running -- or, with no train live, starts one
-# over it with the flags given (merge_train.py's `add`: one flock, one train per
-# state dir, ALREADY for a pull request already queued, ADD REFUSED <rule> for
-# one the admission refuses). It never takes the pidfile itself.
+# with the flags given whose first batch is the entry plus every ready verdicted
+# pull request (merge_train.py's `add`, `Train.ready_batch`; `--only` below, or
+# `--queue Q.json`, starts over a chosen set; `merge_train.py queue` prints the
+# ready set without starting anything). One flock, one train per state dir,
+# ALREADY for a pull request already queued, ADD REFUSED <rule> for one the
+# admission refuses. It never takes the pidfile itself.
 #
 # `add ... --priority` marks the entry HOTFIX: the train drains its spool into the
 # next batch priority entries first, then critical-path entries, then arrival order.
@@ -94,7 +97,7 @@ if [ "${1:-}" = add ]; then
     elif [ "${rest[0]}" = --only ]; then
       add_only=--only; rest=("${rest[@]:1}")      # merge_train.py add's: the started train's first batch
     else
-      [ "${rest[0]}" = --queue ] && die "add takes no --queue: the started train's queue is the added entry"
+      [ "${rest[0]}" = --queue ] && die "add takes no --queue: a started train's first batch is the added entry plus every ready verdicted pull request; start over an exact set with train.sh --queue Q.json, or add --only"
       add_flags+=("${rest[0]}"); set -- "$@" "${rest[0]}"; rest=("${rest[@]:1}")
     fi
   done
diff --git a/tools/ci/selftest_closures.json b/tools/ci/selftest_closures.json
index 7b8029fe01..984ef0b7cd 100644
--- a/tools/ci/selftest_closures.json
+++ b/tools/ci/selftest_closures.json
@@ -507,6 +507,8 @@
     ".gitattributes",
     ".github",
     ".github/CODEOWNERS",
+    ".github/ISSUE_TEMPLATE",
+    ".github/ISSUE_TEMPLATE/**",
     ".github/PULL_REQUEST_TEMPLATE.md",
     ".github/actions",
     ".github/actions/nightly-ha",
@@ -518,11 +520,13 @@
     "<string>",
     "AGENTS.md",
     "CLAUDE.md",
+    "CODE_OF_CONDUCT.md",
     "DISCLAIMER.md",
     "LICENSE",
     "NOTICE",
     "README.md",
     "RELEASE_NOTES.md",
+    "ROADMAP.md",
     "SECURITY.md",
     "VERSION",
     "beatd.py",
@@ -534,6 +538,7 @@
     "custom_components/heatpump_optimizer",
     "custom_components/heatpump_optimizer/__init__.py",
     "custom_components/heatpump_optimizer/accuracy.py",
+    "custom_components/heatpump_optimizer/arbiter_record.py",
     "custom_components/heatpump_optimizer/away.py",
     "custom_components/heatpump_optimizer/batchmath.py",
     "custom_components/heatpump_optimizer/battery.py",
@@ -542,8 +547,10 @@
     "custom_components/heatpump_optimizer/brand",
     "custom_components/heatpump_optimizer/brand/**",
     "custom_components/heatpump_optimizer/button.py",
+    "custom_components/heatpump_optimizer/circulation.py",
     "custom_components/heatpump_optimizer/climate.py",
     "custom_components/heatpump_optimizer/comfort_band.py",
+    "custom_components/heatpump_optimizer/comfort_floor.py",
     "custom_components/heatpump_optimizer/comfort_learning.py",
     "custom_components/heatpump_optimizer/config_flow.py",
     "custom_components/heatpump_optimizer/const.py",
@@ -559,21 +566,30 @@
     "custom_components/heatpump_optimizer/dhw_learning.py",
     "custom_components/heatpump_optimizer/dhw_planner.py",
     "custom_components/heatpump_optimizer/dhw_schedule.py",
+    "custom_components/heatpump_optimizer/dhw_start.py",
     "custom_components/heatpump_optimizer/diagnosis.py",
     "custom_components/heatpump_optimizer/diagnostics.py",
     "custom_components/heatpump_optimizer/disinfection.py",
     "custom_components/heatpump_optimizer/draw_range.py",
     "custom_components/heatpump_optimizer/drift.py",
     "custom_components/heatpump_optimizer/driving_grade.py",
+    "custom_components/heatpump_optimizer/duty_ledger.py",
+    "custom_components/heatpump_optimizer/duty_legs.py",
     "custom_components/heatpump_optimizer/duty_switch.py",
     "custom_components/heatpump_optimizer/early_cutoff.py",
     "custom_components/heatpump_optimizer/entity.py",
     "custom_components/heatpump_optimizer/entry_config.py",
     "custom_components/heatpump_optimizer/external_heat.py",
+    "custom_components/heatpump_optimizer/fabric_learning.py",
+    "custom_components/heatpump_optimizer/fault_hold.py",
+    "custom_components/heatpump_optimizer/fault_log.py",
+    "custom_components/heatpump_optimizer/flow_anchor.py",
     "custom_components/heatpump_optimizer/flow_lift.py",
+    "custom_components/heatpump_optimizer/flow_limit.py",
     "custom_components/heatpump_optimizer/flow_meter.py",
     "custom_components/heatpump_optimizer/freq_control.py",
     "custom_components/heatpump_optimizer/frontend.py",
+    "custom_components/heatpump_optimizer/frost_hold.py",
     "custom_components/heatpump_optimizer/grid_fee.py",
     "custom_components/heatpump_optimizer/heat_curve.py",
     "custom_components/heatpump_optimizer/heat_energy.py",
@@ -582,6 +598,7 @@
     "custom_components/heatpump_optimizer/inputs.py",
     "custom_components/heatpump_optimizer/issues.py",
     "custom_components/heatpump_optimizer/learner_progress.py",
+    "custom_components/heatpump_optimizer/learning_freeze.py",
     "custom_components/heatpump_optimizer/ledger.py",
     "custom_components/heatpump_optimizer/legionella.py",
     "custom_components/heatpump_optimizer/log_latch.py",
@@ -592,6 +609,7 @@
     "custom_components/heatpump_optimizer/name_match.py",
     "custom_components/heatpump_optimizer/narrative.py",
     "custom_components/heatpump_optimizer/notifier.py",
+    "custom_components/heatpump_optimizer/number_restore.py",
     "custom_components/heatpump_optimizer/off_restore.py",
     "custom_components/heatpump_optimizer/open_meteo.py",
     "custom_components/heatpump_optimizer/optimizer.py",
@@ -615,15 +633,23 @@
     "custom_components/heatpump_optimizer/quiet_windows.py",
     "custom_components/heatpump_optimizer/repairs.py",
     "custom_components/heatpump_optimizer/replay_doc.py",
+    "custom_components/heatpump_optimizer/room_history.py",
+    "custom_components/heatpump_optimizer/room_record.py",
+    "custom_components/heatpump_optimizer/rooms.py",
+    "custom_components/heatpump_optimizer/running_signal.py",
+    "custom_components/heatpump_optimizer/runs.py",
     "custom_components/heatpump_optimizer/sensor.py",
     "custom_components/heatpump_optimizer/services.py",
     "custom_components/heatpump_optimizer/services.yaml",
     "custom_components/heatpump_optimizer/setpoint_check.py",
     "custom_components/heatpump_optimizer/silent_mode.py",
+    "custom_components/heatpump_optimizer/slab_seed.py",
     "custom_components/heatpump_optimizer/slot_drivers.py",
     "custom_components/heatpump_optimizer/snapshots.py",
+    "custom_components/heatpump_optimizer/solve_gate.py",
     "custom_components/heatpump_optimizer/store.py",
     "custom_components/heatpump_optimizer/strings.json",
+    "custom_components/heatpump_optimizer/supply_hold.py",
     "custom_components/heatpump_optimizer/switch.py",
     "custom_components/heatpump_optimizer/sysid.py",
     "custom_components/heatpump_optimizer/tariff.py",
@@ -632,6 +658,7 @@
     "custom_components/heatpump_optimizer/translations",
     "custom_components/heatpump_optimizer/translations/**",
     "custom_components/heatpump_optimizer/wear.py",
+    "custom_components/heatpump_optimizer/whatif.py",
     "custom_components/heatpump_optimizer/wood_fuel.py",
     "custom_components/heatpump_optimizer/www",
     "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js",
@@ -685,23 +712,42 @@
     "dev/audit/harnesses/agreement_two_pr.mjs",
     "dev/audit/harnesses/archscore_layering_seam_census.py",
     "dev/audit/harnesses/archscore_shape_family_coverage.py",
+    "dev/audit/harnesses/boost_duration_mutants.py",
+    "dev/audit/harnesses/boost_freeze_fold_walk.py",
+    "dev/audit/harnesses/boost_press_tail_walk.py",
     "dev/audit/harnesses/boost_replay_fork_parity.py",
+    "dev/audit/harnesses/boost_tail_mutants.py",
+    "dev/audit/harnesses/budget_share.py",
+    "dev/audit/harnesses/case_select_p3_gain.py",
+    "dev/audit/harnesses/case_select_p3_mutants.py",
     "dev/audit/harnesses/ceiling_probe.py",
     "dev/audit/harnesses/ci-version-edit",
     "dev/audit/harnesses/ci-version-edit/**",
+    "dev/audit/harnesses/ci3885_drift_fork.py",
+    "dev/audit/harnesses/ci3885_light.py",
+    "dev/audit/harnesses/ci3885_queue.py",
+    "dev/audit/harnesses/ci3885_sampling.py",
     "dev/audit/harnesses/ci_script_seconds.py",
     "dev/audit/harnesses/claim_merge_census.py",
     "dev/audit/harnesses/claim_merge_mutants.py",
+    "dev/audit/harnesses/classify_busy_domain.py",
     "dev/audit/harnesses/climate_native_alias_realcore.py",
     "dev/audit/harnesses/closing_keyword_ownership.py",
+    "dev/audit/harnesses/cop_dither_fabric.py",
     "dev/audit/harnesses/cop_duty_floor.py",
+    "dev/audit/harnesses/cop_scale_probe_sweep.py",
     "dev/audit/harnesses/d15_bundle_reads.py",
     "dev/audit/harnesses/d15_restart_gaps.py",
+    "dev/audit/harnesses/d15_trace_budget.py",
     "dev/audit/harnesses/d1_s3_02_queued_apply.py",
     "dev/audit/harnesses/d6_page_anchors.py",
     "dev/audit/harnesses/d907_kernel_band.py",
     "dev/audit/harnesses/dependabot_stale_hash.py",
+    "dev/audit/harnesses/dhw_entry_from_stop.py",
     "dev/audit/harnesses/drain_admission_probe.py",
+    "dev/audit/harnesses/draw_map_linearity.py",
+    "dev/audit/harnesses/draw_map_rows.py",
+    "dev/audit/harnesses/draw_map_sweep.py",
     "dev/audit/harnesses/draw_range_evidence.py",
     "dev/audit/harnesses/dual_path.py",
     "dev/audit/harnesses/early_cutoff_closed_loop.py",
@@ -709,28 +755,43 @@
     "dev/audit/harnesses/eg_b11_equiv_6840.py",
     "dev/audit/harnesses/eg_b7_seam_hubs.py",
     "dev/audit/harnesses/enumerate_api_calls.py",
+    "dev/audit/harnesses/features_freeze.py",
     "dev/audit/harnesses/follower_debounce.py",
     "dev/audit/harnesses/ghcp_offset_record.py",
     "dev/audit/harnesses/git_auto_maintenance_race.sh",
     "dev/audit/harnesses/h8_single_scenario.py",
     "dev/audit/harnesses/h9_basin_coverage.py",
     "dev/audit/harnesses/host_zone_features.py",
+    "dev/audit/harnesses/hotfile_conflicts.py",
     "dev/audit/harnesses/hpo_ci_container_setup.sh",
     "dev/audit/harnesses/j5_gil.py",
     "dev/audit/harnesses/k1725_blas_kernel_gap.py",
     "dev/audit/harnesses/lane_reads_delivery.py",
     "dev/audit/harnesses/lane_reads_delivery.recording.json",
+    "dev/audit/harnesses/learner_freeze_mutants.py",
     "dev/audit/harnesses/learner_inputs_swap.py",
     "dev/audit/harnesses/livehead_cancels.py",
     "dev/audit/harnesses/merge_subject_guard_block.mjs",
+    "dev/audit/harnesses/mode_legs.py",
     "dev/audit/harnesses/mutant_guard.py",
     "dev/audit/harnesses/mutant_run_diff_shards.py",
+    "dev/audit/harnesses/mutation_block_share.py",
+    "dev/audit/harnesses/mutation_draw_cost.py",
     "dev/audit/harnesses/nightly_drain_breakdown.py",
+    "dev/audit/harnesses/owner_only_channel.py",
+    "dev/audit/harnesses/owner_only_mutants.py",
+    "dev/audit/harnesses/pin_only_vs_carry.py",
+    "dev/audit/harnesses/prepr_6d_arms.py",
     "dev/audit/harnesses/prepr_slot_nested.py",
+    "dev/audit/harnesses/probe_verdict_census.py",
     "dev/audit/harnesses/pulse_replay.py",
     "dev/audit/harnesses/r10_2205_replay_cost_arms.py",
     "dev/audit/harnesses/r10_advisor_degree.py",
     "dev/audit/harnesses/r10_advisor_residue.py",
+    "dev/audit/harnesses/r10_advisor_steady_bracket.py",
+    "dev/audit/harnesses/r10_advisor_steady_bracket_day_SE4_2024-12-12.json",
+    "dev/audit/harnesses/r10_advisor_steady_carrier.py",
+    "dev/audit/harnesses/r10_advisor_steady_seams.py",
     "dev/audit/harnesses/r10_anchor_vacuous.py",
     "dev/audit/harnesses/r10_arbiter_off_restore_mutants.py",
     "dev/audit/harnesses/r10_arch_docs_enumerate.py",
@@ -743,7 +804,9 @@
     "dev/audit/harnesses/r10_briefs_fold_placement.mjs",
     "dev/audit/harnesses/r10_buffer_store.py",
     "dev/audit/harnesses/r10_card_blocker_names.py",
+    "dev/audit/harnesses/r10_card_evidence_kinds.py",
     "dev/audit/harnesses/r10_card_harmony.mjs",
+    "dev/audit/harnesses/r10_card_user_text.mjs",
     "dev/audit/harnesses/r10_card_voice_states.mjs",
     "dev/audit/harnesses/r10_carry_field_figures.py",
     "dev/audit/harnesses/r10_carry_field_verdicts.json",
@@ -796,8 +859,11 @@
     "dev/audit/harnesses/r10_demand_overbook.py",
     "dev/audit/harnesses/r10_dhw_charge_settle_p90.py",
     "dev/audit/harnesses/r10_dhw_lift_law_grid.py",
+    "dev/audit/harnesses/r10_dhw_start_hysteresis.py",
+    "dev/audit/harnesses/r10_dhw_start_hysteresis_mutants.py",
     "dev/audit/harnesses/r10_diag_ages_export.py",
     "dev/audit/harnesses/r10_disinfection_setpoint.py",
+    "dev/audit/harnesses/r10_duty_switch_price_section.py",
     "dev/audit/harnesses/r10_duty_switch_section.py",
     "dev/audit/harnesses/r10_envmatrix_noremote.sh",
     "dev/audit/harnesses/r10_errexit_capture.py",
@@ -815,6 +881,8 @@
     "dev/audit/harnesses/r10_fly_raise_reviewable_overfire.py",
     "dev/audit/harnesses/r10_ftol_cell_search.py",
     "dev/audit/harnesses/r10_gate_busy_defer_3.py",
+    "dev/audit/harnesses/r10_gate_defer_barrier.py",
+    "dev/audit/harnesses/r10_gate_defer_barrier_mutants.py",
     "dev/audit/harnesses/r10_gate_defer_race.py",
     "dev/audit/harnesses/r10_gate_defer_read_final.json",
     "dev/audit/harnesses/r10_gate_defer_read_final.py",
@@ -830,6 +898,7 @@
     "dev/audit/harnesses/r10_hotfix_ci_critpath_4",
     "dev/audit/harnesses/r10_hotfix_ci_critpath_4/**",
     "dev/audit/harnesses/r10_hotfix_delta_review_mutants.py",
+    "dev/audit/harnesses/r10_hotfix_openpr_host_refusal_mutants.json",
     "dev/audit/harnesses/r10_hotfix_train_policy_mandate_mutants.py",
     "dev/audit/harnesses/r10_house_grade.py",
     "dev/audit/harnesses/r10_i1_action_guards.py",
@@ -890,6 +959,7 @@
     "dev/audit/harnesses/r10_rca_name_kept_plant.py",
     "dev/audit/harnesses/r10_rca_roster_drain_replay.py",
     "dev/audit/harnesses/r10_rca_sav_estimate.py",
+    "dev/audit/harnesses/r10_rca_setpoint_latch.py",
     "dev/audit/harnesses/r10_rca_sweep_settle_loop.json",
     "dev/audit/harnesses/r10_rca_sweep_settle_loop.py",
     "dev/audit/harnesses/r10_readme_marketplace_pipeline.mjs",
@@ -908,6 +978,8 @@
     "dev/audit/harnesses/r10_sav_actuation_phase.py",
     "dev/audit/harnesses/r10_sav_baseline.py",
     "dev/audit/harnesses/r10_sav_baseline_mutants.py",
+    "dev/audit/harnesses/r10_sav_held_capacity_census.py",
+    "dev/audit/harnesses/r10_sav_held_install.py",
     "dev/audit/harnesses/r10_sav_null_settled.py",
     "dev/audit/harnesses/r10_sav_null_terms.py",
     "dev/audit/harnesses/r10_sav_receipt_render.py",
@@ -937,6 +1009,7 @@
     "dev/audit/harnesses/r10_thermal_power_option.py",
     "dev/audit/harnesses/r10_tick_drivers.py",
     "dev/audit/harnesses/r10_tick_owed_level.py",
+    "dev/audit/harnesses/r10_tick_selftest_checkout.sh",
     "dev/audit/harnesses/r10_tick_train_mutants.sh",
     "dev/audit/harnesses/r10_tick_which_roster.py",
     "dev/audit/harnesses/r10_title_seam.sh",
@@ -959,6 +1032,54 @@
     "dev/audit/harnesses/r10_verdict_item_barrier.py",
     "dev/audit/harnesses/r10_water_setpoint_feedback.py",
     "dev/audit/harnesses/r10_weekday_range_twins.py",
+    "dev/audit/harnesses/r11_actuation_lost_writes.py",
+    "dev/audit/harnesses/r11_actuation_ported.py",
+    "dev/audit/harnesses/r11_advisor_measures.py",
+    "dev/audit/harnesses/r11_arbiter_plant_alias.py",
+    "dev/audit/harnesses/r11_card_pipe_hit.mjs",
+    "dev/audit/harnesses/r11_carry_d0_continuation_sweep.py",
+    "dev/audit/harnesses/r11_chmod_census.py",
+    "dev/audit/harnesses/r11_comments_production_reconcile.py",
+    "dev/audit/harnesses/r11_comments_ratchet_mutants.py",
+    "dev/audit/harnesses/r11_comments_ratchet_reconcile.py",
+    "dev/audit/harnesses/r11_cycle_p2_mutants.py",
+    "dev/audit/harnesses/r11_dead_state_mutants.sh",
+    "dev/audit/harnesses/r11_denominator_planted.py",
+    "dev/audit/harnesses/r11_fabric_alpha_tie.py",
+    "dev/audit/harnesses/r11_fast_shards_balance.py",
+    "dev/audit/harnesses/r11_fast_shards_mutants.py",
+    "dev/audit/harnesses/r11_fast_shards_random.sh",
+    "dev/audit/harnesses/r11_fast_shards_readers.py",
+    "dev/audit/harnesses/r11_friction_items_census.py",
+    "dev/audit/harnesses/r11_full_draw_lift.py",
+    "dev/audit/harnesses/r11_head_only_census.py",
+    "dev/audit/harnesses/r11_honest_dhw_runs.py",
+    "dev/audit/harnesses/r11_honest_starts_runs.py",
+    "dev/audit/harnesses/r11_honest_starts_runs_mutants.json",
+    "dev/audit/harnesses/r11_hook_payload_pipe_race.sh",
+    "dev/audit/harnesses/r11_inputs_freshness_current_weather.py",
+    "dev/audit/harnesses/r11_inputs_freshness_outdoor_companion.py",
+    "dev/audit/harnesses/r11_kernel_step_agree.py",
+    "dev/audit/harnesses/r11_main_cancel_mutants.py",
+    "dev/audit/harnesses/r11_money_currency_precedence.py",
+    "dev/audit/harnesses/r11_outside_3849_unlatched_price.py",
+    "dev/audit/harnesses/r11_owner_cooling_autoreturn_mutants.py",
+    "dev/audit/harnesses/r11_owner_criteria.py",
+    "dev/audit/harnesses/r11_owner_fault_hold_mutants.py",
+    "dev/audit/harnesses/r11_owner_fault_latch.py",
+    "dev/audit/harnesses/r11_owner_fault_text.py",
+    "dev/audit/harnesses/r11_owner_step_kick.py",
+    "dev/audit/harnesses/r11_plan_page_inventory.py",
+    "dev/audit/harnesses/r11_recut_dhw_step0_residual.py",
+    "dev/audit/harnesses/r11_relay_3358_skip.py",
+    "dev/audit/harnesses/r11_seam_config_silent_prefill.py",
+    "dev/audit/harnesses/r11_selftest_static_edge.py",
+    "dev/audit/harnesses/r11_shared_files_p2_mutants.sh",
+    "dev/audit/harnesses/r11_solve_cost_sweep.py",
+    "dev/audit/harnesses/r11_toolchain_mutants.py",
+    "dev/audit/harnesses/r11_two_zone_slab.py",
+    "dev/audit/harnesses/r11_wallclock_dst.py",
+    "dev/audit/harnesses/r11_why_hover_fit.mjs",
     "dev/audit/harnesses/r9_ci2b_closures_merge.py",
     "dev/audit/harnesses/r9_dbg2_selftest_price.py",
     "dev/audit/harnesses/r9_fr3_family_consumer.mjs",
@@ -967,18 +1088,27 @@
     "dev/audit/harnesses/record_api_calls.sh",
     "dev/audit/harnesses/record_batch_measure.py",
     "dev/audit/harnesses/record_burst_replay.py",
+    "dev/audit/harnesses/refresh_covering_reruns.py",
+    "dev/audit/harnesses/room_lift_solve.py",
     "dev/audit/harnesses/roster_queue_stale_lint.py",
     "dev/audit/harnesses/sav_reasons_booking.py",
     "dev/audit/harnesses/scale_writer_seams.py",
+    "dev/audit/harnesses/selftest_table_once.py",
     "dev/audit/harnesses/silent_peer_waits.py",
     "dev/audit/harnesses/solve_inputs_parity.py",
+    "dev/audit/harnesses/start_counter_edges.py",
+    "dev/audit/harnesses/start_counter_edges_mutants.py",
+    "dev/audit/harnesses/stored_option_coercions.py",
     "dev/audit/harnesses/superseded_runs.py",
+    "dev/audit/harnesses/survivor_repeats.py",
+    "dev/audit/harnesses/sysid_told_keep.py",
     "dev/audit/harnesses/thermal_parity.py",
     "dev/audit/harnesses/throwaway_git_sites.sh",
     "dev/audit/harnesses/ux10_flow_into_model.py",
     "dev/audit/harnesses/ux5_idle_codes.py",
     "dev/audit/harnesses/ux5_idle_codes_sites.py",
     "dev/audit/harnesses/ux9_flow_unit_guard.py",
+    "dev/audit/harnesses/vendor_text_census.py",
     "dev/audit/rca",
     "dev/audit/rca/1985",
     "dev/audit/rca/1985/**",
@@ -1007,7 +1137,16 @@
     "dev/audit/rca/R10-RCA-CODESCAN-WAIT.md",
     "dev/audit/rca/R10-RCA-COP-PARTLOAD.md",
     "dev/audit/rca/R10-RCA-COP-UNMEASURED.md",
+    "dev/audit/rca/R10-RCA-FAMILY-FIGURE-BLOCK-STALE.md",
+    "dev/audit/rca/R10-RCA-FAMILY-FLAKY-SELFTEST.md",
+    "dev/audit/rca/R10-RCA-FAMILY-PIPEFAIL-SIGPIPE.md",
+    "dev/audit/rca/R10-RCA-FAMILY-POLICY-DOCS-TIMEOUT.md",
+    "dev/audit/rca/R10-RCA-FAMILY-RELAY-SERIAL-UPDATE.md",
+    "dev/audit/rca/R10-RCA-FAMILY-SCRATCH-INSTRUMENTS.md",
+    "dev/audit/rca/R10-RCA-FAMILY-SELFTEST-SCOPE-DRIFT.md",
+    "dev/audit/rca/R10-RCA-FEATURES-WEEKEND-CLOCK.md",
     "dev/audit/rca/R10-RCA-FIXER-MD-KEY.md",
+    "dev/audit/rca/R10-RCA-FIXER-NOBODY-STALL.md",
     "dev/audit/rca/R10-RCA-FRICTION-CLAIM-FALSE.md",
     "dev/audit/rca/R10-RCA-FRICTION-OTHER-FAMILY-P2.md",
     "dev/audit/rca/R10-RCA-FRICTION-REGRESSION.md",
@@ -1028,6 +1167,7 @@
     "dev/audit/rca/R10-RCA-ORCH-CONTINUITY.md",
     "dev/audit/rca/R10-RCA-OTHER-UNTAUGHT.md",
     "dev/audit/rca/R10-RCA-OWED-UNACTIONED.md",
+    "dev/audit/rca/R10-RCA-PREPR-DARWIN-SELFTEST.md",
     "dev/audit/rca/R10-RCA-PREPR-HEAD-GRADERS.md",
     "dev/audit/rca/R10-RCA-PUSHER-CENSUS-ESCAPE.md",
     "dev/audit/rca/R10-RCA-RAISE-GATE-GRAMMAR.md",
@@ -1035,6 +1175,8 @@
     "dev/audit/rca/R10-RCA-ROOT-CAUSE-DETECTABLE.md",
     "dev/audit/rca/R10-RCA-ROSTER-SYNC-ORPHANS.md",
     "dev/audit/rca/R10-RCA-SAV-ESTIMATE.md",
+    "dev/audit/rca/R10-RCA-SELFTEST-SCOPE-DRIFT.md",
+    "dev/audit/rca/R10-RCA-SETPOINT-LATCH-DEADLOCK.md",
     "dev/audit/rca/R10-RCA-STAMP-CLAIM-CONFLICT.md",
     "dev/audit/rca/R10-RCA-SWEEP-SETTLE-LOOP.md",
     "dev/audit/rca/R10-RCA-SWEEP-TOKEN-ACTOR.md",
@@ -1042,6 +1184,43 @@
     "dev/audit/rca/R10-RCA-TRAIN-RAISE-HOLD.md",
     "dev/audit/rca/R10-RCA-coverage-base-reuse.md",
     "dev/audit/rca/R10-RELAY-REPLAY.md",
+    "dev/audit/rca/R11-CARRY-UNTAUGHT-KEYING.md",
+    "dev/audit/rca/R11-CIRED-INHERITED.md",
+    "dev/audit/rca/R11-N-comment-style.md",
+    "dev/audit/rca/R11-N-copy-style.md",
+    "dev/audit/rca/R11-N-dead-input.md",
+    "dev/audit/rca/R11-N-dropped-refresh.md",
+    "dev/audit/rca/R11-N-duplicated-rule.md",
+    "dev/audit/rca/R11-N-entity-metadata.md",
+    "dev/audit/rca/R11-N-entry-data-placement.md",
+    "dev/audit/rca/R11-N-finally-return.md",
+    "dev/audit/rca/R11-N-instrument-locator.md",
+    "dev/audit/rca/R11-N-inverted-aggregate.md",
+    "dev/audit/rca/R11-N-leaf-imports-solver.md",
+    "dev/audit/rca/R11-N-missing-unit-scale.md",
+    "dev/audit/rca/R11-N-mode-coupled-write.md",
+    "dev/audit/rca/R11-N-objective-as-money.md",
+    "dev/audit/rca/R11-N-orphan-doc.md",
+    "dev/audit/rca/R11-N-partial-payload-parse.md",
+    "dev/audit/rca/R11-N-partial-window-extrapolation.md",
+    "dev/audit/rca/R11-N-stale-step-actuation.md",
+    "dev/audit/rca/R11-N-step-grid.md",
+    "dev/audit/rca/R11-N-swallowed-failure.md",
+    "dev/audit/rca/R11-N-table-value.md",
+    "dev/audit/rca/R11-N-unbounded-retention.md",
+    "dev/audit/rca/R11-N-uncleared-issue.md",
+    "dev/audit/rca/R11-N-unordered-tiebreak.md",
+    "dev/audit/rca/R11-N-unreleased-hold.md",
+    "dev/audit/rca/R11-N-untranslated-splice.md",
+    "dev/audit/rca/R11-N-wrong-law.md",
+    "dev/audit/rca/R11-RCA-3729-OPEN-AXIS.md",
+    "dev/audit/rca/R11-RCA-BOTMERGE-ROW.md",
+    "dev/audit/rca/R11-RCA-CLASS-I1.md",
+    "dev/audit/rca/R11-RCA-CLASS-OPEN.md",
+    "dev/audit/rca/R11-RCA-ENOBUFS.md",
+    "dev/audit/rca/R11-RCA-MODEX.md",
+    "dev/audit/rca/R11-RCA-MUTATION-VACUOUS.md",
+    "dev/audit/rca/R11-RCA-SELFTEST-TABLE-DRIFT.md",
     "dev/audit/rca/R9-CI-2.md",
     "dev/audit/rca/R9-CI-BUDGET-RERECORD.md",
     "dev/audit/rca/R9-CODEQL-SARIF-FIRST.md",
@@ -1096,6 +1275,7 @@
     "dev/audit/rca/harness-friction/**",
     "dev/audit/rca/headmoved",
     "dev/audit/rca/headmoved/**",
+    "dev/audit/rca/inherited_red.py",
     "dev/audit/rca/install-ratelimit.md",
     "dev/audit/rca/merge-subject-class-open",
     "dev/audit/rca/merge-subject-class-open/differential.mjs",
@@ -1131,6 +1311,44 @@
     "dev/audit/rca/r10-rca-restore-base-skew.md",
     "dev/audit/rca/r10-rca-roster-drain-replay.md",
     "dev/audit/rca/r10-relay-handoff-starvation.md",
+    "dev/audit/rca/r11-carries-open",
+    "dev/audit/rca/r11-carries-open.md",
+    "dev/audit/rca/r11-carries-open/build_cases.py",
+    "dev/audit/rca/r11-carries-open/carry_forward_proto.py",
+    "dev/audit/rca/r11-carries-open/cases_control.tsv",
+    "dev/audit/rca/r11-carries-open/cases_defect.tsv",
+    "dev/audit/rca/r11-carries-open/cases_null.tsv",
+    "dev/audit/rca/r11-carries-open/census.out",
+    "dev/audit/rca/r11-carries-open/census.py",
+    "dev/audit/rca/r11-carries-open/disposed_census.txt",
+    "dev/audit/rca/r11-carries-open/dwell.out",
+    "dev/audit/rca/r11-carries-open/dwell.py",
+    "dev/audit/rca/r11-carries-open/make_overlay.py",
+    "dev/audit/rca/r11-carries-open/overlay",
+    "dev/audit/rca/r11-carries-open/overlay/postmerge.py",
+    "dev/audit/rca/r11-carries-open/proto_tip.out",
+    "dev/audit/rca/r11-carries-open/r12_life.sh",
+    "dev/audit/rca/r11-carries-open/replay_main_mod_control.out",
+    "dev/audit/rca/r11-carries-open/replay_main_mod_defect.out",
+    "dev/audit/rca/r11-carries-open/replay_main_mod_null.out",
+    "dev/audit/rca/r11-carries-open/replay_overlay_control.out",
+    "dev/audit/rca/r11-carries-open/replay_overlay_defect.out",
+    "dev/audit/rca/r11-carries-open/replay_overlay_null.out",
+    "dev/audit/rca/r11-carries-open/replay_postmerge.py",
+    "dev/audit/rca/r11-carries-open/round_name_proto.out",
+    "dev/audit/rca/r11-carries-open/round_name_proto.py",
+    "dev/audit/rca/r11-carries-open/run_proto.sh",
+    "dev/audit/rca/r11-carries-open/timeline.out",
+    "dev/audit/rca/r11-carries-open/timeline.py",
+    "dev/audit/rca/r11-cired-inherited",
+    "dev/audit/rca/r11-cired-inherited/**",
+    "dev/audit/rca/r11-codeql-cap",
+    "dev/audit/rca/r11-codeql-cap.md",
+    "dev/audit/rca/r11-codeql-cap/**",
+    "dev/audit/rca/r11-rca-class-i1",
+    "dev/audit/rca/r11-rca-class-i1/**",
+    "dev/audit/rca/r11-rca-metric-gamed.md",
+    "dev/audit/rca/r11-tests-red-at-review.md",
     "dev/audit/rca/ratelimit-recur.md",
     "dev/audit/rca/regression",
     "dev/audit/rca/regression/**",
@@ -1143,6 +1361,7 @@
     "dev/audit/rounds/round10/CATCHUP-JUDGE.md",
     "dev/audit/rounds/round10/CATCHUP-VERIFY.json",
     "dev/audit/rounds/round10/CATCHUP-VERIFY.md",
+    "dev/audit/rounds/round10/CLOSEOUT-REPORT.md",
     "dev/audit/rounds/round10/D0",
     "dev/audit/rounds/round10/D0/leads",
     "dev/audit/rounds/round10/D0/leads/tail_floor_own_bounds.py",
@@ -1342,6 +1561,9 @@
     "dev/audit/rounds/round10/D5/s3/**",
     "dev/audit/rounds/round10/D5/verify.md",
     "dev/audit/rounds/round10/D6",
+    "dev/audit/rounds/round10/D6/flow-claims.json",
+    "dev/audit/rounds/round10/D6/flow-claims.md",
+    "dev/audit/rounds/round10/D6/flow_claims.py",
     "dev/audit/rounds/round10/D6/s1",
     "dev/audit/rounds/round10/D6/s1/**",
     "dev/audit/rounds/round10/D6/s2",
@@ -1435,6 +1657,8 @@
     "dev/audit/rounds/round10/intake/quiet.sh",
     "dev/audit/rounds/round10/judge-batch-1.json",
     "dev/audit/rounds/round10/judge-batch-1.md",
+    "dev/audit/rounds/round10/objective",
+    "dev/audit/rounds/round10/objective/escapes_hand.tsv",
     "dev/audit/rounds/round10/protection-census",
     "dev/audit/rounds/round10/protection-census/**",
     "dev/audit/rounds/round10/reports-B1.json",
@@ -1502,6 +1726,1935 @@
     "dev/audit/rounds/round10/sweep-P6.md",
     "dev/audit/rounds/round10/sweep-P8.json",
     "dev/audit/rounds/round10/sweep-P8.md",
+    "dev/audit/rounds/round10/user-text",
+    "dev/audit/rounds/round10/user-text-card.md",
+    "dev/audit/rounds/round10/user-text/**",
+    "dev/audit/rounds/round11",
+    "dev/audit/rounds/round11/D0",
+    "dev/audit/rounds/round11/D0/s1",
+    "dev/audit/rounds/round11/D0/s1/REPORT.json",
+    "dev/audit/rounds/round11/D0/s1/REPORT.md",
+    "dev/audit/rounds/round11/D0/s1/anchor.py",
+    "dev/audit/rounds/round11/D0/s1/cells.py",
+    "dev/audit/rounds/round11/D0/s1/findings",
+    "dev/audit/rounds/round11/D0/s1/findings/D0-s1-01.json",
+    "dev/audit/rounds/round11/D0/s1/out",
+    "dev/audit/rounds/round11/D0/s1/out/**",
+    "dev/audit/rounds/round11/D0/s1/race.py",
+    "dev/audit/rounds/round11/D0/s2",
+    "dev/audit/rounds/round11/D0/s2/REPORT.json",
+    "dev/audit/rounds/round11/D0/s2/analyse.py",
+    "dev/audit/rounds/round11/D0/s2/cells.py",
+    "dev/audit/rounds/round11/D0/s2/enum_cells.py",
+    "dev/audit/rounds/round11/D0/s2/findings",
+    "dev/audit/rounds/round11/D0/s2/findings/D0-s2-01.json",
+    "dev/audit/rounds/round11/D0/s2/logs",
+    "dev/audit/rounds/round11/D0/s2/logs/**",
+    "dev/audit/rounds/round11/D0/s2/m6_queue.py",
+    "dev/audit/rounds/round11/D0/s2/m6_variants.sh",
+    "dev/audit/rounds/round11/D0/s2/mpc.py",
+    "dev/audit/rounds/round11/D0/s2/mvb_nobuffer.py",
+    "dev/audit/rounds/round11/D0/s2/pipeline.sh",
+    "dev/audit/rounds/round11/D0/s2/race.py",
+    "dev/audit/rounds/round11/D0/s2/results",
+    "dev/audit/rounds/round11/D0/s2/results/**",
+    "dev/audit/rounds/round11/D0/s2/wood_seeds.py",
+    "dev/audit/rounds/round11/D0/s3",
+    "dev/audit/rounds/round11/D0/s3/REPORT.json",
+    "dev/audit/rounds/round11/D0/s3/REPORT.md",
+    "dev/audit/rounds/round11/D0/s3/d0s3_lib.py",
+    "dev/audit/rounds/round11/D0/s3/decomp_oracle.py",
+    "dev/audit/rounds/round11/D0/s3/decomp_out",
+    "dev/audit/rounds/round11/D0/s3/decomp_out/cells.jsonl",
+    "dev/audit/rounds/round11/D0/s3/findings",
+    "dev/audit/rounds/round11/D0/s3/findings/**",
+    "dev/audit/rounds/round11/D0/s3/loop.py",
+    "dev/audit/rounds/round11/D0/s3/loop_cells.txt",
+    "dev/audit/rounds/round11/D0/s3/loop_cells_famA.txt",
+    "dev/audit/rounds/round11/D0/s3/loop_cells_multiday.txt",
+    "dev/audit/rounds/round11/D0/s3/loop_out",
+    "dev/audit/rounds/round11/D0/s3/loop_out/**",
+    "dev/audit/rounds/round11/D0/s3/offstart.py",
+    "dev/audit/rounds/round11/D0/s3/offstart_cells_all.txt",
+    "dev/audit/rounds/round11/D0/s3/offstart_out",
+    "dev/audit/rounds/round11/D0/s3/offstart_out/**",
+    "dev/audit/rounds/round11/D0/s3/race.py",
+    "dev/audit/rounds/round11/D0/s3/race_out",
+    "dev/audit/rounds/round11/D0/s3/race_out/cells.jsonl",
+    "dev/audit/rounds/round11/D0/s3/terminal_cells.txt",
+    "dev/audit/rounds/round11/D0/s3/terminal_claim.py",
+    "dev/audit/rounds/round11/D0/s3/terminal_out.learned_min.txt",
+    "dev/audit/rounds/round11/D0/s3/terminal_out.txt",
+    "dev/audit/rounds/round11/D0/s3/terminal_out.weak_floor.txt",
+    "dev/audit/rounds/round11/D0/s3/wall_d15.py",
+    "dev/audit/rounds/round11/D1",
+    "dev/audit/rounds/round11/D1/leads",
+    "dev/audit/rounds/round11/D1/leads/**",
+    "dev/audit/rounds/round11/D1/s1",
+    "dev/audit/rounds/round11/D1/s1/REPORT.json",
+    "dev/audit/rounds/round11/D1/s1/d1-lifecycle.txt",
+    "dev/audit/rounds/round11/D1/s1/d1-solve-state.txt",
+    "dev/audit/rounds/round11/D1/s1/findings",
+    "dev/audit/rounds/round11/D1/s1/findings/**",
+    "dev/audit/rounds/round11/D1/s1/m1_lifecycle.py",
+    "dev/audit/rounds/round11/D1/s1/m1_notready.py",
+    "dev/audit/rounds/round11/D1/s1/m1_stop_midsolve.py",
+    "dev/audit/rounds/round11/D1/s1/m4_race.py",
+    "dev/audit/rounds/round11/D1/s1/rl.py",
+    "dev/audit/rounds/round11/D1/s2",
+    "dev/audit/rounds/round11/D1/s2/REPORT.json",
+    "dev/audit/rounds/round11/D1/s2/REPORT.reply.md",
+    "dev/audit/rounds/round11/D1/s2/booked.py",
+    "dev/audit/rounds/round11/D1/s2/boost_settle.py",
+    "dev/audit/rounds/round11/D1/s2/clock_save.py",
+    "dev/audit/rounds/round11/D1/s2/config_fuzz.py",
+    "dev/audit/rounds/round11/D1/s2/consumers.py",
+    "dev/audit/rounds/round11/D1/s2/d1s2_lib.py",
+    "dev/audit/rounds/round11/D1/s2/findings",
+    "dev/audit/rounds/round11/D1/s2/findings/**",
+    "dev/audit/rounds/round11/D1/s2/hold_restore.py",
+    "dev/audit/rounds/round11/D1/s2/nan_boundary.py",
+    "dev/audit/rounds/round11/D1/s2/off_restore_race.py",
+    "dev/audit/rounds/round11/D1/s2/presence_dst.py",
+    "dev/audit/rounds/round11/D1/s2/price_weather.py",
+    "dev/audit/rounds/round11/D1/s2/pv_stale.py",
+    "dev/audit/rounds/round11/D1/s2/scratch",
+    "dev/audit/rounds/round11/D1/s2/scratch/**",
+    "dev/audit/rounds/round11/D1/s2/staleness.py",
+    "dev/audit/rounds/round11/D1/s2/staleness_unread.py",
+    "dev/audit/rounds/round11/D1/s2/store_fuzz.py",
+    "dev/audit/rounds/round11/D1/s2/upgrade_fuzz.py",
+    "dev/audit/rounds/round11/D1/s2/weather_stuck.py",
+    "dev/audit/rounds/round11/D1/s3",
+    "dev/audit/rounds/round11/D1/s3/REPORT.json",
+    "dev/audit/rounds/round11/D1/s3/REPORT.reply.md",
+    "dev/audit/rounds/round11/D1/s3/classify.py",
+    "dev/audit/rounds/round11/D1/s3/d1s3hook.py",
+    "dev/audit/rounds/round11/D1/s3/drivers_misc.py",
+    "dev/audit/rounds/round11/D1/s3/excepts_inject.py",
+    "dev/audit/rounds/round11/D1/s3/findings",
+    "dev/audit/rounds/round11/D1/s3/findings/**",
+    "dev/audit/rounds/round11/D1/s3/local_inject.py",
+    "dev/audit/rounds/round11/D1/s3/log_flood.py",
+    "dev/audit/rounds/round11/D1/s3/m5_table.py",
+    "dev/audit/rounds/round11/D1/s3/out",
+    "dev/audit/rounds/round11/D1/s3/out/exclude_all_but_second.ids",
+    "dev/audit/rounds/round11/D1/s3/out/exclude_lifecycle_and_reraisers.ids",
+    "dev/audit/rounds/round11/D1/s3/out/inj_0.jsonl",
+    "dev/audit/rounds/round11/D1/s3/out/inj_0.log",
+    "dev/audit/rounds/round11/D1/s3/out/inj_1.jsonl",
+    "dev/audit/rounds/round11/D1/s3/out/inj_1.log",
+    "dev/audit/rounds/round11/D1/s3/out/inj_2.jsonl",
+    "dev/audit/rounds/round11/D1/s3/out/inj_2.log",
+    "dev/audit/rounds/round11/D1/s3/out/inj_3.jsonl",
+    "dev/audit/rounds/round11/D1/s3/out/inj_3.log",
+    "dev/audit/rounds/round11/D1/s3/out/inj_z_multi.jsonl",
+    "dev/audit/rounds/round11/D1/s3/out/inj_z_multi.log",
+    "dev/audit/rounds/round11/D1/s3/out/inj_z_multi2.jsonl",
+    "dev/audit/rounds/round11/D1/s3/out/inj_z_multi2.log",
+    "dev/audit/rounds/round11/D1/s3/out/inj_z_rerun.jsonl",
+    "dev/audit/rounds/round11/D1/s3/out/inj_z_rerun.log",
+    "dev/audit/rounds/round11/D1/s3/out/loc",
+    "dev/audit/rounds/round11/D1/s3/out/loc/**",
+    "dev/audit/rounds/round11/D1/s3/out/loc2",
+    "dev/audit/rounds/round11/D1/s3/out/loc2/**",
+    "dev/audit/rounds/round11/D1/s3/out/local",
+    "dev/audit/rounds/round11/D1/s3/out/local/open_meteo.jsonl",
+    "dev/audit/rounds/round11/D1/s3/out/log_flood.log",
+    "dev/audit/rounds/round11/D1/s3/out/log_flood_perturb.log",
+    "dev/audit/rounds/round11/D1/s3/out/m5_table.tsv",
+    "dev/audit/rounds/round11/D1/s3/out/persist_family.log",
+    "dev/audit/rounds/round11/D1/s3/out/persist_family_perturb.log",
+    "dev/audit/rounds/round11/D1/s3/out/pf_om.json",
+    "dev/audit/rounds/round11/D1/s3/out/pf_om.log",
+    "dev/audit/rounds/round11/D1/s3/out/pf_om_perturb.log",
+    "dev/audit/rounds/round11/D1/s3/out/pf_unit.json",
+    "dev/audit/rounds/round11/D1/s3/out/pf_unit.log",
+    "dev/audit/rounds/round11/D1/s3/out/pf_wt.json",
+    "dev/audit/rounds/round11/D1/s3/out/pf_wt.log",
+    "dev/audit/rounds/round11/D1/s3/out/reach.json",
+    "dev/audit/rounds/round11/D1/s3/out/reach2.json",
+    "dev/audit/rounds/round11/D1/s3/out/silent_broad.log",
+    "dev/audit/rounds/round11/D1/s3/out/silent_broad_perturb.log",
+    "dev/audit/rounds/round11/D1/s3/parsers_fuzz.py",
+    "dev/audit/rounds/round11/D1/s3/peer_wait.py",
+    "dev/audit/rounds/round11/D1/s3/persist_family.py",
+    "dev/audit/rounds/round11/D1/s3/persist_seams.py",
+    "dev/audit/rounds/round11/D1/s3/run_features.sh",
+    "dev/audit/rounds/round11/D1/s3/run_local.sh",
+    "dev/audit/rounds/round11/D1/s3/silent_broad.py",
+    "dev/audit/rounds/round11/D1/s3/wl.py",
+    "dev/audit/rounds/round11/D10",
+    "dev/audit/rounds/round11/D10/s1",
+    "dev/audit/rounds/round11/D10/s1/REPORT.json",
+    "dev/audit/rounds/round11/D10/s1/REPORT.reply.md",
+    "dev/audit/rounds/round11/D10/s1/btn_actions.py",
+    "dev/audit/rounds/round11/D10/s1/cfg_data_options.py",
+    "dev/audit/rounds/round11/D10/s1/cfg_recovery.py",
+    "dev/audit/rounds/round11/D10/s1/cfs_under_fix.py",
+    "dev/audit/rounds/round11/D10/s1/cov_modules.sh",
+    "dev/audit/rounds/round11/D10/s1/cov_recombine.py",
+    "dev/audit/rounds/round11/D10/s1/findings",
+    "dev/audit/rounds/round11/D10/s1/findings/**",
+    "dev/audit/rounds/round11/D10/s1/ha_tiers.json",
+    "dev/audit/rounds/round11/D10/s1/mypy_strict.py",
+    "dev/audit/rounds/round11/D10/s1/opt_two_zone.py",
+    "dev/audit/rounds/round11/D10/s1/qs_rules.py",
+    "dev/audit/rounds/round11/D10/s1/quality_scale.draft.yaml",
+    "dev/audit/rounds/round11/D10/s1/svc_set_away.py",
+    "dev/audit/rounds/round11/D10/s2",
+    "dev/audit/rounds/round11/D10/s2/REPORT.json",
+    "dev/audit/rounds/round11/D10/s2/REPORT.reply.md",
+    "dev/audit/rounds/round11/D10/s2/_census.py",
+    "dev/audit/rounds/round11/D10/s2/diag_locations.py",
+    "dev/audit/rounds/round11/D10/s2/docs_gold.py",
+    "dev/audit/rounds/round11/D10/s2/entity_census.py",
+    "dev/audit/rounds/round11/D10/s2/enum_gold.py",
+    "dev/audit/rounds/round11/D10/s2/exc_translations.py",
+    "dev/audit/rounds/round11/D10/s2/exempt_rows.py",
+    "dev/audit/rounds/round11/D10/s2/findings",
+    "dev/audit/rounds/round11/D10/s2/findings/**",
+    "dev/audit/rounds/round11/D10/s2/quality_scale.draft.yaml",
+    "dev/audit/rounds/round11/D10/s2/reconfig_shadow.py",
+    "dev/audit/rounds/round11/D10/s2/repair_issues.py",
+    "dev/audit/rounds/round11/D10/s2/rules",
+    "dev/audit/rounds/round11/D10/s2/rules/**",
+    "dev/audit/rounds/round11/D10/s3",
+    "dev/audit/rounds/round11/D10/s3/REPORT.json",
+    "dev/audit/rounds/round11/D10/s3/REPORT.reply.md",
+    "dev/audit/rounds/round11/D10/s3/findings",
+    "dev/audit/rounds/round11/D10/s3/findings/**",
+    "dev/audit/rounds/round11/D10/s3/platinum_rules.py",
+    "dev/audit/rounds/round11/D10/s3/quality_scale.draft.yaml",
+    "dev/audit/rounds/round11/D11",
+    "dev/audit/rounds/round11/D11/s1",
+    "dev/audit/rounds/round11/D11/s1/REPORT.json",
+    "dev/audit/rounds/round11/D11/s1/REPORT.md",
+    "dev/audit/rounds/round11/D11/s1/api",
+    "dev/audit/rounds/round11/D11/s1/api/**",
+    "dev/audit/rounds/round11/D11/s1/claim_control.py",
+    "dev/audit/rounds/round11/D11/s1/class_controls.mjs",
+    "dev/audit/rounds/round11/D11/s1/findings",
+    "dev/audit/rounds/round11/D11/s1/findings/**",
+    "dev/audit/rounds/round11/D11/s1/inventory.py",
+    "dev/audit/rounds/round11/D11/s1/inventory.tsv",
+    "dev/audit/rounds/round11/D11/s1/meter_boundary.py",
+    "dev/audit/rounds/round11/D11/s1/required_map.py",
+    "dev/audit/rounds/round11/D11/s1/required_sites_reach.mjs",
+    "dev/audit/rounds/round11/D11/s1/rules_sync_control.py",
+    "dev/audit/rounds/round11/D11/s1/ruleset_reach.mjs",
+    "dev/audit/rounds/round11/D11/s1/seat_selftest_sweep.py",
+    "dev/audit/rounds/round11/D11/s1/stop_hook_reach.py",
+    "dev/audit/rounds/round11/D11/s1/structure_control.py",
+    "dev/audit/rounds/round11/D11/s2",
+    "dev/audit/rounds/round11/D11/s2/REPORT.json",
+    "dev/audit/rounds/round11/D11/s2/api",
+    "dev/audit/rounds/round11/D11/s2/api/budgets.txt",
+    "dev/audit/rounds/round11/D11/s2/api/conformance_rows.json",
+    "dev/audit/rounds/round11/D11/s2/api/conformance_rows_perturbed.json",
+    "dev/audit/rounds/round11/D11/s2/api/conformance_table.txt",
+    "dev/audit/rounds/round11/D11/s2/api/gate_runs.json",
+    "dev/audit/rounds/round11/D11/s2/api/issue3394.json",
+    "dev/audit/rounds/round11/D11/s2/api/pr3618_gate_latest.json",
+    "dev/audit/rounds/round11/D11/s2/api/pr3618_gate_runs.json",
+    "dev/audit/rounds/round11/D11/s2/api/releases.json",
+    "dev/audit/rounds/round11/D11/s2/api/ruleset_22628467.json",
+    "dev/audit/rounds/round11/D11/s2/api/ruleset_23698884.json",
+    "dev/audit/rounds/round11/D11/s2/api/ruleset_23937752.json",
+    "dev/audit/rounds/round11/D11/s2/api/scorecard_checks.md",
+    "dev/audit/rounds/round11/D11/s2/api/standards",
+    "dev/audit/rounds/round11/D11/s2/api/standards/**",
+    "dev/audit/rounds/round11/D11/s2/api/standards_result.txt",
+    "dev/audit/rounds/round11/D11/s2/api/stats_v10.0.0.out",
+    "dev/audit/rounds/round11/D11/s2/api/window.json",
+    "dev/audit/rounds/round11/D11/s2/conformance.py",
+    "dev/audit/rounds/round11/D11/s2/fetch_window.py",
+    "dev/audit/rounds/round11/D11/s2/findings",
+    "dev/audit/rounds/round11/D11/s2/findings/**",
+    "dev/audit/rounds/round11/D11/s2/gate_at_merge.py",
+    "dev/audit/rounds/round11/D11/s2/m3_universe.py",
+    "dev/audit/rounds/round11/D11/s2/oversight.py",
+    "dev/audit/rounds/round11/D11/s2/policy_health.py",
+    "dev/audit/rounds/round11/D11/s2/provenance.py",
+    "dev/audit/rounds/round11/D11/s2/staleness.py",
+    "dev/audit/rounds/round11/D11/s2/standards.py",
+    "dev/audit/rounds/round11/D11/s3",
+    "dev/audit/rounds/round11/D11/s3/REPORT.json",
+    "dev/audit/rounds/round11/D11/s3/REPORT.md",
+    "dev/audit/rounds/round11/D11/s3/brief_arms.py",
+    "dev/audit/rounds/round11/D11/s3/claim_arms.py",
+    "dev/audit/rounds/round11/D11/s3/data",
+    "dev/audit/rounds/round11/D11/s3/data/**",
+    "dev/audit/rounds/round11/D11/s3/findings",
+    "dev/audit/rounds/round11/D11/s3/findings/**",
+    "dev/audit/rounds/round11/D11/s3/gate_arms.py",
+    "dev/audit/rounds/round11/D11/s3/hooks_arms.py",
+    "dev/audit/rounds/round11/D11/s3/inventory.py",
+    "dev/audit/rounds/round11/D11/s3/prepr_arms.py",
+    "dev/audit/rounds/round11/D11/s3/raise_body_arms.py",
+    "dev/audit/rounds/round11/D11/s3/ruleset_arms.py",
+    "dev/audit/rounds/round11/D11/s3/structure_arms.py",
+    "dev/audit/rounds/round11/D11/s3/sync_arms.py",
+    "dev/audit/rounds/round11/D12",
+    "dev/audit/rounds/round11/D12/s1",
+    "dev/audit/rounds/round11/D12/s1/REPORT.json",
+    "dev/audit/rounds/round11/D12/s1/blueprints.py",
+    "dev/audit/rounds/round11/D12/s1/card_cells.mjs",
+    "dev/audit/rounds/round11/D12/s1/cells.py",
+    "dev/audit/rounds/round11/D12/s1/findings",
+    "dev/audit/rounds/round11/D12/s1/findings/**",
+    "dev/audit/rounds/round11/D12/s1/ledger.tsv",
+    "dev/audit/rounds/round11/D12/s1/out",
+    "dev/audit/rounds/round11/D12/s1/out/arm_none.json",
+    "dev/audit/rounds/round11/D12/s1/out/arm_none.txt",
+    "dev/audit/rounds/round11/D12/s1/out/arm_shrink_dhw.txt",
+    "dev/audit/rounds/round11/D12/s1/out/arm_shrink_wood.txt",
+    "dev/audit/rounds/round11/D12/s1/out/arm_wood_ready.json",
+    "dev/audit/rounds/round11/D12/s1/out/arm_wood_ready.txt",
+    "dev/audit/rounds/round11/D12/s1/out/bp_none.txt",
+    "dev/audit/rounds/round11/D12/s1/out/bp_perturb.txt",
+    "dev/audit/rounds/round11/D12/s1/out/bp_wood.txt",
+    "dev/audit/rounds/round11/D12/s1/out/card_none.txt",
+    "dev/audit/rounds/round11/D12/s1/out/dump",
+    "dev/audit/rounds/round11/D12/s1/out/dump/states.json",
+    "dev/audit/rounds/round11/D12/s1/out/dump_wood",
+    "dev/audit/rounds/round11/D12/s1/out/dump_wood/states.json",
+    "dev/audit/rounds/round11/D12/s1/out/ledger.tsv",
+    "dev/audit/rounds/round11/D12/s1/out/none.pid",
+    "dev/audit/rounds/round11/D12/s1/out2",
+    "dev/audit/rounds/round11/D12/s1/out2/**",
+    "dev/audit/rounds/round11/D12/s1/plan_zone.py",
+    "dev/audit/rounds/round11/D12/s2",
+    "dev/audit/rounds/round11/D12/s2/REPORT.json",
+    "dev/audit/rounds/round11/D12/s2/card_surface.mjs",
+    "dev/audit/rounds/round11/D12/s2/cells.py",
+    "dev/audit/rounds/round11/D12/s2/findings",
+    "dev/audit/rounds/round11/D12/s2/findings/D12-s2-01.json",
+    "dev/audit/rounds/round11/D12/s2/out",
+    "dev/audit/rounds/round11/D12/s2/out/**",
+    "dev/audit/rounds/round11/D12/s2/surfaces.py",
+    "dev/audit/rounds/round11/D12/s2/two_zone_auto.py",
+    "dev/audit/rounds/round11/D12/s3",
+    "dev/audit/rounds/round11/D12/s3/REPORT.json",
+    "dev/audit/rounds/round11/D12/s3/counter_spans.py",
+    "dev/audit/rounds/round11/D12/s3/duties.py",
+    "dev/audit/rounds/round11/D12/s3/filecov.py",
+    "dev/audit/rounds/round11/D12/s3/findings",
+    "dev/audit/rounds/round11/D12/s3/findings/**",
+    "dev/audit/rounds/round11/D12/s3/modulation.py",
+    "dev/audit/rounds/round11/D12/s3/out",
+    "dev/audit/rounds/round11/D12/s3/out/**",
+    "dev/audit/rounds/round11/D12/s3/repairs_surfaces.py",
+    "dev/audit/rounds/round11/D12/s3/surfaces.py",
+    "dev/audit/rounds/round11/D13",
+    "dev/audit/rounds/round11/D13/s1",
+    "dev/audit/rounds/round11/D13/s1/REPORT.json",
+    "dev/audit/rounds/round11/D13/s1/REPORT.md",
+    "dev/audit/rounds/round11/D13/s1/findings",
+    "dev/audit/rounds/round11/D13/s1/findings/D13-s1-01.json",
+    "dev/audit/rounds/round11/D13/s1/window_fetch.mjs",
+    "dev/audit/rounds/round11/D13/s1/yield_rounds.baseline.out",
+    "dev/audit/rounds/round11/D13/s1/yield_rounds.mjs",
+    "dev/audit/rounds/round11/D13/s1/yield_rounds.perturb-bus-union.out",
+    "dev/audit/rounds/round11/D13/s1/yield_rounds.perturb-dedup+bus-union.out",
+    "dev/audit/rounds/round11/D13/s1/yield_rounds.perturb-dedup.out",
+    "dev/audit/rounds/round11/D13/s1/yield_rounds.perturb-reshape.out",
+    "dev/audit/rounds/round11/D13/s2",
+    "dev/audit/rounds/round11/D13/s2/REPORT.json",
+    "dev/audit/rounds/round11/D13/s2/REPORT.md",
+    "dev/audit/rounds/round11/D13/s2/block_classes.mjs",
+    "dev/audit/rounds/round11/D13/s2/block_classes.out",
+    "dev/audit/rounds/round11/D13/s2/fetch_window.py",
+    "dev/audit/rounds/round11/D13/s2/findings",
+    "dev/audit/rounds/round11/D13/s2/findings/**",
+    "dev/audit/rounds/round11/D13/s2/friction_keys.mjs",
+    "dev/audit/rounds/round11/D13/s2/friction_keys.out",
+    "dev/audit/rounds/round11/D13/s2/window.json",
+    "dev/audit/rounds/round11/D13/s3",
+    "dev/audit/rounds/round11/D13/s3/REPORT.json",
+    "dev/audit/rounds/round11/D13/s3/REPORT.md",
+    "dev/audit/rounds/round11/D13/s3/ci_seconds.py",
+    "dev/audit/rounds/round11/D13/s3/d13s3lib.py",
+    "dev/audit/rounds/round11/D13/s3/dora_by_job.py",
+    "dev/audit/rounds/round11/D13/s3/enum_merges.py",
+    "dev/audit/rounds/round11/D13/s3/findings",
+    "dev/audit/rounds/round11/D13/s3/findings/**",
+    "dev/audit/rounds/round11/D14",
+    "dev/audit/rounds/round11/D14/s1",
+    "dev/audit/rounds/round11/D14/s1/REPORT.json",
+    "dev/audit/rounds/round11/D14/s1/REPORT.md",
+    "dev/audit/rounds/round11/D14/s1/currency_precedence.py",
+    "dev/audit/rounds/round11/D14/s1/finally_escape.py",
+    "dev/audit/rounds/round11/D14/s1/findings",
+    "dev/audit/rounds/round11/D14/s1/findings/**",
+    "dev/audit/rounds/round11/D14/s1/future_clamp.py",
+    "dev/audit/rounds/round11/D14/s1/leaf_imports.py",
+    "dev/audit/rounds/round11/D14/s1/name_sort.py",
+    "dev/audit/rounds/round11/D14/s1/p10_kernels.py",
+    "dev/audit/rounds/round11/D14/s1/reap_lock.py",
+    "dev/audit/rounds/round11/D14/s1/registry_sweep.py",
+    "dev/audit/rounds/round11/D14/s1/step_grid.py",
+    "dev/audit/rounds/round11/D14/s2",
+    "dev/audit/rounds/round11/D14/s2/REPORT.json",
+    "dev/audit/rounds/round11/D14/s2/barrier_refind.out",
+    "dev/audit/rounds/round11/D14/s2/barrier_refind.py",
+    "dev/audit/rounds/round11/D14/s2/covering_census.out",
+    "dev/audit/rounds/round11/D14/s2/covering_census.py",
+    "dev/audit/rounds/round11/D14/s2/current_weather.out",
+    "dev/audit/rounds/round11/D14/s2/current_weather.py",
+    "dev/audit/rounds/round11/D14/s2/findings",
+    "dev/audit/rounds/round11/D14/s2/findings/**",
+    "dev/audit/rounds/round11/D14/s2/ledger_check.out",
+    "dev/audit/rounds/round11/D14/s2/ledger_check.py",
+    "dev/audit/rounds/round11/D14/s2/logflood_shape.out",
+    "dev/audit/rounds/round11/D14/s2/logflood_shape.py",
+    "dev/audit/rounds/round11/D14/s2/m5_barriers.out",
+    "dev/audit/rounds/round11/D14/s2/m5_barriers.py",
+    "dev/audit/rounds/round11/D14/s2/mode_quiet.out",
+    "dev/audit/rounds/round11/D14/s2/mode_quiet.py",
+    "dev/audit/rounds/round11/D14/s2/p9_card_browser.out",
+    "dev/audit/rounds/round11/D14/s2/prepr_1a3_eval.out",
+    "dev/audit/rounds/round11/D14/s2/prepr_1a3_eval.py",
+    "dev/audit/rounds/round11/D14/s2/staleness_detector.out",
+    "dev/audit/rounds/round11/D14/s2/staleness_detector.py",
+    "dev/audit/rounds/round11/D14/s2/staleness_flags.out",
+    "dev/audit/rounds/round11/D14/s2/staleness_flags.py",
+    "dev/audit/rounds/round11/D14/s2/stress_goldenref.out",
+    "dev/audit/rounds/round11/D14/s2/sweep.out",
+    "dev/audit/rounds/round11/D14/s2/sweep.py",
+    "dev/audit/rounds/round11/D14/s2/sweep_I2.out",
+    "dev/audit/rounds/round11/D14/s2/sweep_clean.out",
+    "dev/audit/rounds/round11/D14/s2/sweep_export.out",
+    "dev/audit/rounds/round11/D14/s3",
+    "dev/audit/rounds/round11/D14/s3/REPORT.json",
+    "dev/audit/rounds/round11/D14/s3/REPORT.md",
+    "dev/audit/rounds/round11/D14/s3/findings",
+    "dev/audit/rounds/round11/D14/s3/findings/**",
+    "dev/audit/rounds/round11/D14/s3/name_sort.py",
+    "dev/audit/rounds/round11/D14/s3/out",
+    "dev/audit/rounds/round11/D14/s3/out/**",
+    "dev/audit/rounds/round11/D14/s3/p10_routes.py",
+    "dev/audit/rounds/round11/D14/s3/p8_currency.py",
+    "dev/audit/rounds/round11/D14/s3/p8_surfaces.py",
+    "dev/audit/rounds/round11/D14/s3/reap_lock.py",
+    "dev/audit/rounds/round11/D14/s3/registry_reload.py",
+    "dev/audit/rounds/round11/D14/s3/replaykit.py",
+    "dev/audit/rounds/round11/D14/s3/staleness_quiet.py",
+    "dev/audit/rounds/round11/D14/s3/step_grid.py",
+    "dev/audit/rounds/round11/D15",
+    "dev/audit/rounds/round11/D15/s1",
+    "dev/audit/rounds/round11/D15/s1/REPORT.json",
+    "dev/audit/rounds/round11/D15/s1/capacity_envelope.py",
+    "dev/audit/rounds/round11/D15/s1/domains_drift.py",
+    "dev/audit/rounds/round11/D15/s1/enum_s1.py",
+    "dev/audit/rounds/round11/D15/s1/findings",
+    "dev/audit/rounds/round11/D15/s1/findings/**",
+    "dev/audit/rounds/round11/D15/s1/ingest_checks.py",
+    "dev/audit/rounds/round11/D15/s1/intake.py",
+    "dev/audit/rounds/round11/D15/s1/privacy_gate.py",
+    "dev/audit/rounds/round11/D15/s1/store_replay.py",
+    "dev/audit/rounds/round11/D15/s1/wall_enum.py",
+    "dev/audit/rounds/round11/D15/s2",
+    "dev/audit/rounds/round11/D15/s2/REPORT.json",
+    "dev/audit/rounds/round11/D15/s2/REPORT.md",
+    "dev/audit/rounds/round11/D15/s2/findings",
+    "dev/audit/rounds/round11/D15/s2/findings/**",
+    "dev/audit/rounds/round11/D15/s2/m5_enumerate.py",
+    "dev/audit/rounds/round11/D15/s2/m5_judges.py",
+    "dev/audit/rounds/round11/D15/s2/m5_seed_age.py",
+    "dev/audit/rounds/round11/D15/s2/m5_seed_ids.py",
+    "dev/audit/rounds/round11/D15/s2/m5_zone.py",
+    "dev/audit/rounds/round11/D15/s2/m6_monitor.py",
+    "dev/audit/rounds/round11/D15/s2/m6_null_ring.py",
+    "dev/audit/rounds/round11/D15/s3",
+    "dev/audit/rounds/round11/D15/s3/REPORT.json",
+    "dev/audit/rounds/round11/D15/s3/findings",
+    "dev/audit/rounds/round11/D15/s3/findings/**",
+    "dev/audit/rounds/round11/D15/s3/m7_nullcontrol_rows.py",
+    "dev/audit/rounds/round11/D15/s3/m7_rowscan.py",
+    "dev/audit/rounds/round11/D15/s3/m8_replay.py",
+    "dev/audit/rounds/round11/D15/s3/m9_costs.py",
+    "dev/audit/rounds/round11/D15/s3/s3_enumerate.py",
+    "dev/audit/rounds/round11/D16",
+    "dev/audit/rounds/round11/D16/s1",
+    "dev/audit/rounds/round11/D16/s1/REPORT.json",
+    "dev/audit/rounds/round11/D16/s1/cells.py",
+    "dev/audit/rounds/round11/D16/s1/cells_baseline.txt",
+    "dev/audit/rounds/round11/D16/s1/cells_table.json",
+    "dev/audit/rounds/round11/D16/s1/findings",
+    "dev/audit/rounds/round11/D16/s1/findings/**",
+    "dev/audit/rounds/round11/D16/s1/old_release.py",
+    "dev/audit/rounds/round11/D16/s1/perturb_extra.txt",
+    "dev/audit/rounds/round11/D16/s2",
+    "dev/audit/rounds/round11/D16/s2/REPORT.json",
+    "dev/audit/rounds/round11/D16/s2/REPORT.md",
+    "dev/audit/rounds/round11/D16/s2/cells.py",
+    "dev/audit/rounds/round11/D16/s2/cells_verdicts.txt",
+    "dev/audit/rounds/round11/D16/s2/disinfect.py",
+    "dev/audit/rounds/round11/D16/s2/effect.py",
+    "dev/audit/rounds/round11/D16/s2/findings",
+    "dev/audit/rounds/round11/D16/s2/findings/**",
+    "dev/audit/rounds/round11/D16/s2/rig.py",
+    "dev/audit/rounds/round11/D16/s2/timing.py",
+    "dev/audit/rounds/round11/D16/s3",
+    "dev/audit/rounds/round11/D16/s3/REPORT.json",
+    "dev/audit/rounds/round11/D16/s3/REPORT.md",
+    "dev/audit/rounds/round11/D16/s3/enum_m6.py",
+    "dev/audit/rounds/round11/D16/s3/findings",
+    "dev/audit/rounds/round11/D16/s3/findings/**",
+    "dev/audit/rounds/round11/D16/s3/m5_holds.py",
+    "dev/audit/rounds/round11/D16/s3/m6_restore.py",
+    "dev/audit/rounds/round11/D17",
+    "dev/audit/rounds/round11/D17/leads",
+    "dev/audit/rounds/round11/D17/leads/dhw_window_weekday.py",
+    "dev/audit/rounds/round11/D17/s1",
+    "dev/audit/rounds/round11/D17/s1/REPORT.json",
+    "dev/audit/rounds/round11/D17/s1/findings",
+    "dev/audit/rounds/round11/D17/s1/findings/**",
+    "dev/audit/rounds/round11/D17/s1/h_computed.out",
+    "dev/audit/rounds/round11/D17/s1/h_computed.perturb.out",
+    "dev/audit/rounds/round11/D17/s1/h_computed.py",
+    "dev/audit/rounds/round11/D17/s1/h_docs.out",
+    "dev/audit/rounds/round11/D17/s1/h_docs.py",
+    "dev/audit/rounds/round11/D17/s1/h_enum.out",
+    "dev/audit/rounds/round11/D17/s1/h_enum.perturb.out",
+    "dev/audit/rounds/round11/D17/s1/h_enum.py",
+    "dev/audit/rounds/round11/D17/s1/h_flow.out",
+    "dev/audit/rounds/round11/D17/s1/h_flow.perturb.out",
+    "dev/audit/rounds/round11/D17/s1/h_flow.py",
+    "dev/audit/rounds/round11/D17/s1/h_guard.out",
+    "dev/audit/rounds/round11/D17/s1/h_guard.perturb.out",
+    "dev/audit/rounds/round11/D17/s1/h_guard.py",
+    "dev/audit/rounds/round11/D17/s1/h_modulation.out",
+    "dev/audit/rounds/round11/D17/s1/h_modulation.perturb.out",
+    "dev/audit/rounds/round11/D17/s1/h_modulation.py",
+    "dev/audit/rounds/round11/D17/s1/h_owed.out",
+    "dev/audit/rounds/round11/D17/s1/h_owed.perturb.out",
+    "dev/audit/rounds/round11/D17/s1/h_owed.py",
+    "dev/audit/rounds/round11/D17/s1/h_states.out",
+    "dev/audit/rounds/round11/D17/s1/h_states.py",
+    "dev/audit/rounds/round11/D17/s1/h_states_hyst.out",
+    "dev/audit/rounds/round11/D17/s1/h_states_weekdays.out",
+    "dev/audit/rounds/round11/D17/s1/h_sweep.out",
+    "dev/audit/rounds/round11/D17/s1/h_sweep.py",
+    "dev/audit/rounds/round11/D17/s1/h_sweep_peaks.out",
+    "dev/audit/rounds/round11/D17/s1/h_zone.out",
+    "dev/audit/rounds/round11/D17/s1/h_zone.perturb.out",
+    "dev/audit/rounds/round11/D17/s1/h_zone.py",
+    "dev/audit/rounds/round11/D17/s1/rig.py",
+    "dev/audit/rounds/round11/D17/s2",
+    "dev/audit/rounds/round11/D17/s2/REPORT.json",
+    "dev/audit/rounds/round11/D17/s2/after_save_stray.py",
+    "dev/audit/rounds/round11/D17/s2/features_e2e.baseline.out",
+    "dev/audit/rounds/round11/D17/s2/features_e2e.perturb.out",
+    "dev/audit/rounds/round11/D17/s2/features_e2e.py",
+    "dev/audit/rounds/round11/D17/s2/findings",
+    "dev/audit/rounds/round11/D17/s2/findings/**",
+    "dev/audit/rounds/round11/D17/s2/oracles.py",
+    "dev/audit/rounds/round11/D17/s2/outdoor_sensor.py",
+    "dev/audit/rounds/round11/D17/s2/rig.py",
+    "dev/audit/rounds/round11/D17/s2/silent_prefill.py",
+    "dev/audit/rounds/round11/D17/s2/two_zone_auto.py",
+    "dev/audit/rounds/round11/D17/s2/wood_quick.py",
+    "dev/audit/rounds/round11/D17/s3",
+    "dev/audit/rounds/round11/D17/s3/REPORT.json",
+    "dev/audit/rounds/round11/D17/s3/blueprints_e2e.py",
+    "dev/audit/rounds/round11/D17/s3/entities_e2e.py",
+    "dev/audit/rounds/round11/D17/s3/f01_run_optimization.py",
+    "dev/audit/rounds/round11/D17/s3/f02_two_zone_inert.py",
+    "dev/audit/rounds/round11/D17/s3/f03_restore_unevidenced.py",
+    "dev/audit/rounds/round11/D17/s3/findings",
+    "dev/audit/rounds/round11/D17/s3/findings/**",
+    "dev/audit/rounds/round11/D17/s3/rig.py",
+    "dev/audit/rounds/round11/D17/s3/runs",
+    "dev/audit/rounds/round11/D17/s3/runs/**",
+    "dev/audit/rounds/round11/D17/s3/services_e2e.py",
+    "dev/audit/rounds/round11/D2",
+    "dev/audit/rounds/round11/D2/leads",
+    "dev/audit/rounds/round11/D2/leads/era_loss_order.py",
+    "dev/audit/rounds/round11/D2/s1",
+    "dev/audit/rounds/round11/D2/s1/REPORT.json",
+    "dev/audit/rounds/round11/D2/s1/REPORT.md",
+    "dev/audit/rounds/round11/D2/s1/_common.py",
+    "dev/audit/rounds/round11/D2/s1/batch_parity.py",
+    "dev/audit/rounds/round11/D2/s1/buffer_cap_rate.py",
+    "dev/audit/rounds/round11/D2/s1/findings",
+    "dev/audit/rounds/round11/D2/s1/findings/**",
+    "dev/audit/rounds/round11/D2/s1/golden_identities.py",
+    "dev/audit/rounds/round11/D2/s1/runs",
+    "dev/audit/rounds/round11/D2/s1/runs/**",
+    "dev/audit/rounds/round11/D2/s1/switch_back_slab.py",
+    "dev/audit/rounds/round11/D2/s2",
+    "dev/audit/rounds/round11/D2/s2/REPORT.json",
+    "dev/audit/rounds/round11/D2/s2/REPORT.md",
+    "dev/audit/rounds/round11/D2/s2/_common.py",
+    "dev/audit/rounds/round11/D2/s2/findings",
+    "dev/audit/rounds/round11/D2/s2/findings/**",
+    "dev/audit/rounds/round11/D2/s2/m2_capacity_envelope.py",
+    "dev/audit/rounds/round11/D2/s2/m2_cop_laws.py",
+    "dev/audit/rounds/round11/D2/s2/m2_file_census.py",
+    "dev/audit/rounds/round11/D2/s2/m2_priced_surface.py",
+    "dev/audit/rounds/round11/D2/s3",
+    "dev/audit/rounds/round11/D2/s3/REPORT.json",
+    "dev/audit/rounds/round11/D2/s3/_common.py",
+    "dev/audit/rounds/round11/D2/s3/findings",
+    "dev/audit/rounds/round11/D2/s3/findings/**",
+    "dev/audit/rounds/round11/D2/s3/m3_objective.py",
+    "dev/audit/rounds/round11/D2/s3/m3_risk.py",
+    "dev/audit/rounds/round11/D2/s3/m3_savings.py",
+    "dev/audit/rounds/round11/D2/s3/m3_terminal.py",
+    "dev/audit/rounds/round11/D2/s3/m4_tariff.py",
+    "dev/audit/rounds/round11/D2/s3/m5_covariate.py",
+    "dev/audit/rounds/round11/D2/s3/m5_crosscov.py",
+    "dev/audit/rounds/round11/D2/s3/m5_drawrange.py",
+    "dev/audit/rounds/round11/D2/s3/m5_learners.py",
+    "dev/audit/rounds/round11/D2/s3/m5_powerest.py",
+    "dev/audit/rounds/round11/D2/s3/m5_sysid.py",
+    "dev/audit/rounds/round11/D2/s3/m5_tankfall.py",
+    "dev/audit/rounds/round11/D2/s3/out",
+    "dev/audit/rounds/round11/D2/s3/out/**",
+    "dev/audit/rounds/round11/D3",
+    "dev/audit/rounds/round11/D3/harvest",
+    "dev/audit/rounds/round11/D3/harvest/D3-FOLD_f70dde9e.json",
+    "dev/audit/rounds/round11/D3/harvest/DISPOSITIONS.tsv",
+    "dev/audit/rounds/round11/D3/harvest/batches",
+    "dev/audit/rounds/round11/D3/harvest/batches/**",
+    "dev/audit/rounds/round11/D3/harvest/candidates.json",
+    "dev/audit/rounds/round11/D3/harvest/collide.py",
+    "dev/audit/rounds/round11/D3/harvest/declined.json",
+    "dev/audit/rounds/round11/D3/harvest/drive",
+    "dev/audit/rounds/round11/D3/harvest/drive/block_duty.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/block_duty.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/config_flow_steps.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/config_flow_steps.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/debug_collect.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/debug_collect.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/deployment_shape.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/deployment_shape.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/doc_claims.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/doc_claims.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/edge.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/edge.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/entities.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/entities.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/env_drift.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/env_drift.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/features.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/features.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/finite_boundary.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/finite_boundary.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/guard_pins.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/guard_pins.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/harness_headers.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/harness_headers.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/manual_plan.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/manual_plan.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/pass2",
+    "dev/audit/rounds/round11/D3/harvest/drive/pass2/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/plan_view.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/plan_view.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/solar_alignment.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/solar_alignment.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/stress.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/stress.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/structure.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/structure.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/typing_ruler.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/typing_ruler.py/**",
+    "dev/audit/rounds/round11/D3/harvest/drive/validate.py",
+    "dev/audit/rounds/round11/D3/harvest/drive/validate.py/**",
+    "dev/audit/rounds/round11/D3/harvest/enumerate.py",
+    "dev/audit/rounds/round11/D3/harvest/pin_harvest.py",
+    "dev/audit/rounds/round11/D3/harvest/split.json",
+    "dev/audit/rounds/round11/D3/harvest/summarise.py",
+    "dev/audit/rounds/round11/D3/harvest/unpinned_at_46d0a521.json",
+    "dev/audit/rounds/round11/D3/judge-retake",
+    "dev/audit/rounds/round11/D3/judge-retake/COORD.md",
+    "dev/audit/rounds/round11/D3/judge-retake/RESULT.md",
+    "dev/audit/rounds/round11/D3/judge-retake/control",
+    "dev/audit/rounds/round11/D3/judge-retake/control/**",
+    "dev/audit/rounds/round11/D3/judge-retake/gate",
+    "dev/audit/rounds/round11/D3/judge-retake/gate/chain.sh",
+    "dev/audit/rounds/round11/D3/judge-retake/gate/keys.txt",
+    "dev/audit/rounds/round11/D3/judge-retake/gate/mutants",
+    "dev/audit/rounds/round11/D3/judge-retake/gate/mutants/**",
+    "dev/audit/rounds/round11/D3/judge-retake/gate/null.json",
+    "dev/audit/rounds/round11/D3/judge-retake/gate/null.log.gz",
+    "dev/audit/rounds/round11/D3/judge-retake/gate/retake.py",
+    "dev/audit/rounds/round11/D3/judge-retake/gates",
+    "dev/audit/rounds/round11/D3/judge-retake/gates/**",
+    "dev/audit/rounds/round11/D3/judge-retake/keys.tsv",
+    "dev/audit/rounds/round11/D3/judge-retake/null-overlay-red",
+    "dev/audit/rounds/round11/D3/judge-retake/null-overlay-red/null.json",
+    "dev/audit/rounds/round11/D3/judge-retake/sysid",
+    "dev/audit/rounds/round11/D3/judge-retake/sysid/**",
+    "dev/audit/rounds/round11/D3/pins-actuation",
+    "dev/audit/rounds/round11/D3/pins-actuation/**",
+    "dev/audit/rounds/round11/D3/pins-fabric",
+    "dev/audit/rounds/round11/D3/pins-fabric/**",
+    "dev/audit/rounds/round11/D3/pins-inputs",
+    "dev/audit/rounds/round11/D3/pins-inputs/**",
+    "dev/audit/rounds/round11/D3/pins-plant",
+    "dev/audit/rounds/round11/D3/pins-plant/**",
+    "dev/audit/rounds/round11/D3/pins-recut-sysid",
+    "dev/audit/rounds/round11/D3/pins-recut-sysid/**",
+    "dev/audit/rounds/round11/D3/pins-solver",
+    "dev/audit/rounds/round11/D3/pins-solver/**",
+    "dev/audit/rounds/round11/D3/pins-sysid",
+    "dev/audit/rounds/round11/D3/pins-sysid/**",
+    "dev/audit/rounds/round11/D3/s1",
+    "dev/audit/rounds/round11/D3/s1/LOCAL-REPORT.json",
+    "dev/audit/rounds/round11/D3/s1/PROGRESS-local-D3-u1d.log",
+    "dev/audit/rounds/round11/D3/s1/PROGRESS-local.log",
+    "dev/audit/rounds/round11/D3/s1/PROGRESS-m5.log",
+    "dev/audit/rounds/round11/D3/s1/PROGRESS-u1a.log",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3-rem.json",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3-rem.md",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3-top6.json",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3-top6.md",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3-u1a.json",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3-u1a.md",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3-u1b.json",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3-u1b.md",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3-u1c.json",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3-u1c.md",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3-u1d.json",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3-u1d.md",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3R.json",
+    "dev/audit/rounds/round11/D3/s1/REPORT-D3R.md",
+    "dev/audit/rounds/round11/D3/s1/REPORT-carried.json",
+    "dev/audit/rounds/round11/D3/s1/REPORT-u1a.json",
+    "dev/audit/rounds/round11/D3/s1/REPORT-u1a.md",
+    "dev/audit/rounds/round11/D3/s1/REPORT.json",
+    "dev/audit/rounds/round11/D3/s1/REPORT.md",
+    "dev/audit/rounds/round11/D3/s1/box_extra.json",
+    "dev/audit/rounds/round11/D3/s1/box_report.py",
+    "dev/audit/rounds/round11/D3/s1/build_report.py",
+    "dev/audit/rounds/round11/D3/s1/build_report_rem.py",
+    "dev/audit/rounds/round11/D3/s1/build_report_u1b.py",
+    "dev/audit/rounds/round11/D3/s1/build_report_u1d.py",
+    "dev/audit/rounds/round11/D3/s1/build_u1a_report.py",
+    "dev/audit/rounds/round11/D3/s1/c2_mutants.json",
+    "dev/audit/rounds/round11/D3/s1/c3c6_mutants.json",
+    "dev/audit/rounds/round11/D3/s1/d931_probe.py",
+    "dev/audit/rounds/round11/D3/s1/ensure_worker_leak.py",
+    "dev/audit/rounds/round11/D3/s1/enumerate.py",
+    "dev/audit/rounds/round11/D3/s1/finalize-D3-u1c.py",
+    "dev/audit/rounds/round11/D3/s1/finalize-D3-u1d.py",
+    "dev/audit/rounds/round11/D3/s1/finalize.py",
+    "dev/audit/rounds/round11/D3/s1/findings",
+    "dev/audit/rounds/round11/D3/s1/findings-local.json",
+    "dev/audit/rounds/round11/D3/s1/findings.json",
+    "dev/audit/rounds/round11/D3/s1/findings/**",
+    "dev/audit/rounds/round11/D3/s1/fl183_nonfinite.py",
+    "dev/audit/rounds/round11/D3/s1/fl47_alpha.py",
+    "dev/audit/rounds/round11/D3/s1/fullgate.py",
+    "dev/audit/rounds/round11/D3/s1/gate_chain.sh",
+    "dev/audit/rounds/round11/D3/s1/gf173_bare_rate.py",
+    "dev/audit/rounds/round11/D3/s1/m04_guard_tariff_off.py",
+    "dev/audit/rounds/round11/D3/s1/m26_probe.py",
+    "dev/audit/rounds/round11/D3/s1/m31_topk_zero.py",
+    "dev/audit/rounds/round11/D3/s1/m4_answers-D3-u1c.json",
+    "dev/audit/rounds/round11/D3/s1/m4_answers-D3-u1d.json",
+    "dev/audit/rounds/round11/D3/s1/m4_answers-local.json",
+    "dev/audit/rounds/round11/D3/s1/m4_answers.json",
+    "dev/audit/rounds/round11/D3/s1/m4_answers_u1b.json",
+    "dev/audit/rounds/round11/D3/s1/m4_pending-D3-u1a.py",
+    "dev/audit/rounds/round11/D3/s1/m4_pending.py",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a.py",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part1.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part10.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part11.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part12.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part13.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part14.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part15.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part2.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part3.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part4.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part5.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part6.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part7.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part8.json",
+    "dev/audit/rounds/round11/D3/s1/m4_u1a_part9.json",
+    "dev/audit/rounds/round11/D3/s1/m5_box_report.py",
+    "dev/audit/rounds/round11/D3/s1/m5_card_drift_payload.py",
+    "dev/audit/rounds/round11/D3/s1/m5_closure_reach.py",
+    "dev/audit/rounds/round11/D3/s1/m5_envdrift_reach.py",
+    "dev/audit/rounds/round11/D3/s1/m5_gate_table.py",
+    "dev/audit/rounds/round11/D3/s1/m5_matrix.py",
+    "dev/audit/rounds/round11/D3/s1/m5_solves-D3-rem.py",
+    "dev/audit/rounds/round11/D3/s1/m5_solves-D3-top6.py",
+    "dev/audit/rounds/round11/D3/s1/m5_solves-D3-u1a.py",
+    "dev/audit/rounds/round11/D3/s1/m5_solves-D3-u1b.py",
+    "dev/audit/rounds/round11/D3/s1/m5_solves-D3-u1c.py",
+    "dev/audit/rounds/round11/D3/s1/m5_solves-D3-u1d.py",
+    "dev/audit/rounds/round11/D3/s1/m5_solves.py",
+    "dev/audit/rounds/round11/D3/s1/m5_trace_extra.py",
+    "dev/audit/rounds/round11/D3/s1/m5_trace_hastub.py",
+    "dev/audit/rounds/round11/D3/s1/matrix_mutants.json",
+    "dev/audit/rounds/round11/D3/s1/oom_overlap.py",
+    "dev/audit/rounds/round11/D3/s1/phase_a.sh",
+    "dev/audit/rounds/round11/D3/s1/posctl_anchors.txt",
+    "dev/audit/rounds/round11/D3/s1/prescreen-D3-rem.py",
+    "dev/audit/rounds/round11/D3/s1/prescreen-D3-top6.py",
+    "dev/audit/rounds/round11/D3/s1/prescreen-D3-u1a.py",
+    "dev/audit/rounds/round11/D3/s1/prescreen-D3-u1b.py",
+    "dev/audit/rounds/round11/D3/s1/prescreen-D3-u1c.py",
+    "dev/audit/rounds/round11/D3/s1/prescreen-D3-u1d.py",
+    "dev/audit/rounds/round11/D3/s1/prescreen.py",
+    "dev/audit/rounds/round11/D3/s1/prescreened-u1a.json",
+    "dev/audit/rounds/round11/D3/s1/probe_050fdc4a.py",
+    "dev/audit/rounds/round11/D3/s1/probe_0911281e.py",
+    "dev/audit/rounds/round11/D3/s1/probe_0c3e91a6.py",
+    "dev/audit/rounds/round11/D3/s1/probe_121362d4.py",
+    "dev/audit/rounds/round11/D3/s1/probe_22b5ec87.py",
+    "dev/audit/rounds/round11/D3/s1/probe_2719aef4.py",
+    "dev/audit/rounds/round11/D3/s1/probe_3885e472.py",
+    "dev/audit/rounds/round11/D3/s1/probe_46021727.py",
+    "dev/audit/rounds/round11/D3/s1/probe_5cc84148.py",
+    "dev/audit/rounds/round11/D3/s1/probe_5e8d48ef.py",
+    "dev/audit/rounds/round11/D3/s1/probe_65f121eb.py",
+    "dev/audit/rounds/round11/D3/s1/probe_95779f9d.py",
+    "dev/audit/rounds/round11/D3/s1/probe_a0b3b288.py",
+    "dev/audit/rounds/round11/D3/s1/probe_a4b00ac3.py",
+    "dev/audit/rounds/round11/D3/s1/probe_c38d53ab.py",
+    "dev/audit/rounds/round11/D3/s1/redrive_timeout.py",
+    "dev/audit/rounds/round11/D3/s1/report_extra-local.json",
+    "dev/audit/rounds/round11/D3/s1/report_extra-u1d.json",
+    "dev/audit/rounds/round11/D3/s1/report_extra.json",
+    "dev/audit/rounds/round11/D3/s1/state",
+    "dev/audit/rounds/round11/D3/s1/state-baseline.out",
+    "dev/audit/rounds/round11/D3/s1/state/.u1d-lastckpt-complete",
+    "dev/audit/rounds/round11/D3/s1/state/.u1d-lastckpt-pre",
+    "dev/audit/rounds/round11/D3/s1/state/baseline-D3-rem.log",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-D3-rem.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-D3-top6.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-D3-u1a.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-D3-u1b.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-D3-u1c.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-D3-u1d.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-D3R.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-D3top6-cloud.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-carried-D3-top6.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-cloud-D3top6.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-local-orig.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-local.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-u1a-r2-traced.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines-u1a-run1.json",
+    "dev/audit/rounds/round11/D3/s1/state/baselines.json",
+    "dev/audit/rounds/round11/D3/s1/state/box-baseline-u1b.out",
+    "dev/audit/rounds/round11/D3/s1/state/box-baseline.out",
+    "dev/audit/rounds/round11/D3/s1/state/box-chain1.log",
+    "dev/audit/rounds/round11/D3/s1/state/box-chain1.sh",
+    "dev/audit/rounds/round11/D3/s1/state/box-ckpt.log",
+    "dev/audit/rounds/round11/D3/s1/state/box-ckpt.sh",
+    "dev/audit/rounds/round11/D3/s1/state/box-m22.out",
+    "dev/audit/rounds/round11/D3/s1/state/box-m5er--as-if-fixed.out",
+    "dev/audit/rounds/round11/D3/s1/state/box-m5er.out",
+    "dev/audit/rounds/round11/D3/s1/state/box-null-u1b.out",
+    "dev/audit/rounds/round11/D3/s1/state/box-null.out",
+    "dev/audit/rounds/round11/D3/s1/state/box-posctl-u1b.out",
+    "dev/audit/rounds/round11/D3/s1/state/box-posctl.out",
+    "dev/audit/rounds/round11/D3/s1/state/box-trace-cap.out",
+    "dev/audit/rounds/round11/D3/s1/state/box-u1.log",
+    "dev/audit/rounds/round11/D3/s1/state/box-u1.out",
+    "dev/audit/rounds/round11/D3/s1/state/box-u1.sh",
+    "dev/audit/rounds/round11/D3/s1/state/box-u1a-chain1.sh",
+    "dev/audit/rounds/round11/D3/s1/state/box-u1a-k1.sh",
+    "dev/audit/rounds/round11/D3/s1/state/box-u1a-k2.sh",
+    "dev/audit/rounds/round11/D3/s1/state/box-u1b-k1.out",
+    "dev/audit/rounds/round11/D3/s1/state/box-u1b-k2.out",
+    "dev/audit/rounds/round11/D3/s1/state/c2.out",
+    "dev/audit/rounds/round11/D3/s1/state/c2_keys.txt",
+    "dev/audit/rounds/round11/D3/s1/state/c2_keys_now.txt",
+    "dev/audit/rounds/round11/D3/s1/state/c36.out",
+    "dev/audit/rounds/round11/D3/s1/state/c36_keys.txt",
+    "dev/audit/rounds/round11/D3/s1/state/chain2-c2.out",
+    "dev/audit/rounds/round11/D3/s1/state/chain2-c3c6.out",
+    "dev/audit/rounds/round11/D3/s1/state/chain2.sh",
+    "dev/audit/rounds/round11/D3/s1/state/chain3.out",
+    "dev/audit/rounds/round11/D3/s1/state/chain3.sh",
+    "dev/audit/rounds/round11/D3/s1/state/chain_c36.sh",
+    "dev/audit/rounds/round11/D3/s1/state/cloud-box-PROGRESS.log",
+    "dev/audit/rounds/round11/D3/s1/state/comms-watchdog.log",
+    "dev/audit/rounds/round11/D3/s1/state/comms-watchdog.sh",
+    "dev/audit/rounds/round11/D3/s1/state/complete1.out",
+    "dev/audit/rounds/round11/D3/s1/state/complete2.out",
+    "dev/audit/rounds/round11/D3/s1/state/complete_keys1.txt",
+    "dev/audit/rounds/round11/D3/s1/state/complete_keys2.txt",
+    "dev/audit/rounds/round11/D3/s1/state/extra_reach.json",
+    "dev/audit/rounds/round11/D3/s1/state/gate_table.jsonl",
+    "dev/audit/rounds/round11/D3/s1/state/gate_table_perturb.jsonl",
+    "dev/audit/rounds/round11/D3/s1/state/gates",
+    "dev/audit/rounds/round11/D3/s1/state/gates/050fdc4a20eba212.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/050fdc4a20eba212.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/0911281eca895664.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/0911281eca895664.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/0c3e91a6a349409a.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/0c3e91a6a349409a.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/0e172028a23d9372.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/0e172028a23d9372.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/121362d48b408236.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/121362d48b408236.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/22b5ec8775d5bd50.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/22b5ec8775d5bd50.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/2719aef4cbb8b464.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/2719aef4cbb8b464.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/3885e472b8297a90.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/3885e472b8297a90.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/460217277822d5bd.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/460217277822d5bd.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/4b3795aece73ba73.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/4b3795aece73ba73.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/5cc84148fa68bda1.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/5cc84148fa68bda1.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/5cc84148fa68bda1.out",
+    "dev/audit/rounds/round11/D3/s1/state/gates/5e8d48eff7e4fa8d.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/5e8d48eff7e4fa8d.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/65f121eb047174ad.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/65f121eb047174ad.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/8e82d7a0b3617003-local-aborted.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/8e82d7a0b3617003.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/8e82d7a0b3617003.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/95779f9d6d71c50d.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/95779f9d6d71c50d.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/a0b3b28854fa500c.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/a0b3b28854fa500c.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/a4b00ac3ca662eec.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/a4b00ac3ca662eec.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/a4b00ac3ca662eec.out",
+    "dev/audit/rounds/round11/D3/s1/state/gates/bdcf7589b0a0a6df.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/bdcf7589b0a0a6df.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/c38d53ab787ddbfa.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/c38d53ab787ddbfa.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/c38d53ab787ddbfa.out",
+    "dev/audit/rounds/round11/D3/s1/state/gates/carried-D3-top6",
+    "dev/audit/rounds/round11/D3/s1/state/gates/carried-D3-top6/**",
+    "dev/audit/rounds/round11/D3/s1/state/gates/chain.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/cloud",
+    "dev/audit/rounds/round11/D3/s1/state/gates/cloud/**",
+    "dev/audit/rounds/round11/D3/s1/state/gates/d931ab195b940b0c.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/d931ab195b940b0c.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/fb16c7b0cbbfc63d.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/fb16c7b0cbbfc63d.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/null-D3-rem-note.txt",
+    "dev/audit/rounds/round11/D3/s1/state/gates/null-D3-rem.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/null-D3-rem.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/null-D3-rem.out",
+    "dev/audit/rounds/round11/D3/s1/state/gates/null-cloud-partial.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/null-heap2g.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/null-heap2g.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/null-nolease.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/null-nolease.log",
+    "dev/audit/rounds/round11/D3/s1/state/gates/null.json",
+    "dev/audit/rounds/round11/D3/s1/state/gates/null.log",
+    "dev/audit/rounds/round11/D3/s1/state/keys-D3-u1a-surv.before-restart.txt",
+    "dev/audit/rounds/round11/D3/s1/state/keys-D3-u1a-surv.txt",
+    "dev/audit/rounds/round11/D3/s1/state/keys-D3-u1a.txt",
+    "dev/audit/rounds/round11/D3/s1/state/keys-D3-u1b-surv.txt",
+    "dev/audit/rounds/round11/D3/s1/state/keys-D3-u1b.txt",
+    "dev/audit/rounds/round11/D3/s1/state/keys-D3-u1c-surv.txt",
+    "dev/audit/rounds/round11/D3/s1/state/keys-D3-u1c.txt",
+    "dev/audit/rounds/round11/D3/s1/state/keys-D3-u1d-surv-noleak.txt",
+    "dev/audit/rounds/round11/D3/s1/state/keys-D3-u1d-surv.txt",
+    "dev/audit/rounds/round11/D3/s1/state/keys-D3-u1d-timeout.txt",
+    "dev/audit/rounds/round11/D3/s1/state/keys-D3-u1d.txt",
+    "dev/audit/rounds/round11/D3/s1/state/leak-features-mutant.out",
+    "dev/audit/rounds/round11/D3/s1/state/leak-features-null.out",
+    "dev/audit/rounds/round11/D3/s1/state/local-baseline.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-baseline.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-baseline2.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-closure-reach-D3-m5.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-envdrift-reach-D3-m5.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-gate-table-perturb.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-gate-table.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-matrix-pairs.tsv",
+    "dev/audit/rounds/round11/D3/s1/state/m5-matrix-table-drop-features.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-matrix-table.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-matrix.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-null.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-posctl.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-scripts-universe.txt",
+    "dev/audit/rounds/round11/D3/s1/state/m5-solves.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-trace-extra.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-trace-table-drop-tariff.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5-trace-table.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-baseline-extra.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-baseline-stress.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-baseline.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-card-drift-payload.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-chain-cde.log",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-chain-matrix.log",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-closure-reach.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-gate-table.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-machine.txt",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-matrix-stress.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-matrix-table.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-matrix.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-null.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-posctl.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-solves-double.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-solves-hastub.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-solves-plain.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-trace-cap.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-trace-hastub.out",
+    "dev/audit/rounds/round11/D3/s1/state/m5box-trace-plain.out",
+    "dev/audit/rounds/round11/D3/s1/state/machine-D3-rem.txt",
+    "dev/audit/rounds/round11/D3/s1/state/matrix_mutants.json",
+    "dev/audit/rounds/round11/D3/s1/state/null-D3-top6.json",
+    "dev/audit/rounds/round11/D3/s1/state/null-D3-u1a.json",
+    "dev/audit/rounds/round11/D3/s1/state/null-D3-u1b.json",
+    "dev/audit/rounds/round11/D3/s1/state/null-D3-u1c.json",
+    "dev/audit/rounds/round11/D3/s1/state/null-D3-u1d.json",
+    "dev/audit/rounds/round11/D3/s1/state/null-D3R.json",
+    "dev/audit/rounds/round11/D3/s1/state/null-D3R.out",
+    "dev/audit/rounds/round11/D3/s1/state/null-D3top6.out",
+    "dev/audit/rounds/round11/D3/s1/state/null-local.json",
+    "dev/audit/rounds/round11/D3/s1/state/null-local.out",
+    "dev/audit/rounds/round11/D3/s1/state/null-refire3.out",
+    "dev/audit/rounds/round11/D3/s1/state/null.json",
+    "dev/audit/rounds/round11/D3/s1/state/null.out",
+    "dev/audit/rounds/round11/D3/s1/state/oom-requeue.txt",
+    "dev/audit/rounds/round11/D3/s1/state/oom.log",
+    "dev/audit/rounds/round11/D3/s1/state/oomwatch.pid",
+    "dev/audit/rounds/round11/D3/s1/state/oomwatch.sh",
+    "dev/audit/rounds/round11/D3/s1/state/phase_a.log",
+    "dev/audit/rounds/round11/D3/s1/state/posctl-D3top6-local.out",
+    "dev/audit/rounds/round11/D3/s1/state/posctl-local.out",
+    "dev/audit/rounds/round11/D3/s1/state/posctl-refire3.out",
+    "dev/audit/rounds/round11/D3/s1/state/posctl.out",
+    "dev/audit/rounds/round11/D3/s1/state/prescreen-D3-rem.log",
+    "dev/audit/rounds/round11/D3/s1/state/prescreen-D3-top6.log",
+    "dev/audit/rounds/round11/D3/s1/state/prescreen-D3-u1a.log",
+    "dev/audit/rounds/round11/D3/s1/state/prescreen-D3-u1b.log",
+    "dev/audit/rounds/round11/D3/s1/state/prescreen-D3-u1c.log",
+    "dev/audit/rounds/round11/D3/s1/state/prescreen-D3-u1d.log",
+    "dev/audit/rounds/round11/D3/s1/state/prescreen.log",
+    "dev/audit/rounds/round11/D3/s1/state/reach.tsv",
+    "dev/audit/rounds/round11/D3/s1/state/reset-survival-D3-rem.txt",
+    "dev/audit/rounds/round11/D3/s1/state/results",
+    "dev/audit/rounds/round11/D3/s1/state/results/c2",
+    "dev/audit/rounds/round11/D3/s1/state/results/c2/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/c3c6",
+    "dev/audit/rounds/round11/D3/s1/state/results/c3c6-redrive",
+    "dev/audit/rounds/round11/D3/s1/state/results/c3c6-redrive/6e6026d857732e96.json",
+    "dev/audit/rounds/round11/D3/s1/state/results/c3c6/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/complete",
+    "dev/audit/rounds/round11/D3/s1/state/results/complete/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/matrix",
+    "dev/audit/rounds/round11/D3/s1/state/results/matrix-stress",
+    "dev/audit/rounds/round11/D3/s1/state/results/matrix-stress/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/matrix/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-m5",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-m5/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-top6",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-top6-local",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-top6-local/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-top6/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1a",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1a-r2",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1a-r2/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1a/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1b",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1b/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1c",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1c-r2",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1c-r2/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1c/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1d",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1d-refire",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1d-refire/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1d-refire3",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1d-refire3/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-D3-u1d/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-local",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl-local/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/posctl/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/pre",
+    "dev/audit/rounds/round11/D3/s1/state/results/pre/**",
+    "dev/audit/rounds/round11/D3/s1/state/results/redrive",
+    "dev/audit/rounds/round11/D3/s1/state/results/redrive/0275af9776ae709e.json",
+    "dev/audit/rounds/round11/D3/s1/state/resume_c2.out",
+    "dev/audit/rounds/round11/D3/s1/state/resume_c2.sh",
+    "dev/audit/rounds/round11/D3/s1/state/retrace-ent.out",
+    "dev/audit/rounds/round11/D3/s1/state/retrace-opt.out",
+    "dev/audit/rounds/round11/D3/s1/state/run1.out",
+    "dev/audit/rounds/round11/D3/s1/state/solves-D3-m5-double.jsonl",
+    "dev/audit/rounds/round11/D3/s1/state/solves-D3-m5.jsonl",
+    "dev/audit/rounds/round11/D3/s1/state/solves-m5-double.jsonl",
+    "dev/audit/rounds/round11/D3/s1/state/solves-m5-plain.jsonl",
+    "dev/audit/rounds/round11/D3/s1/state/solves-m5.jsonl",
+    "dev/audit/rounds/round11/D3/s1/state/solves.jsonl",
+    "dev/audit/rounds/round11/D3/s1/state/solves.out",
+    "dev/audit/rounds/round11/D3/s1/state/superseded",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/baselines-D3R.json",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/c3c6-M22-6e6026d857732e96-D3R.json",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/c3c6-M22-6e6026d857732e96-local-TIMEOUT.json",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/complete-db984e8d4acfa08b-oom.json",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/complete-db9b59ec36304943-oom.json",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/complete-db9b59ec36304943-oom2.json",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/complete-dc5c46bbdf7cfed0-oom.json",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/complete-dd40fdb4edae4d79-oom.json",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/dirty-tree-baselines.json",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/dirty-tree-posctl-D3-u1a-r2",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/dirty-tree-posctl-D3-u1a-r2/**",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/dirty-tree-u1a-r2-baseline.out",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/dirty-tree-u1a-r2-chain0.log",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/dirty-tree-u1a-r2-null.out",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/dirty-tree-u1a-r2-posctl.out",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/dirty-tree-u1a-r2-trace-cap.out",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/gate-050fdc4a20eba212-interrupted-by-restart.log",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/gates-aborted",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/gates-aborted/**",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/u1d-oom",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/u1d-oom-refire",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/u1d-oom-refire/**",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/u1d-oom-wt",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/u1d-oom-wt/**",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/u1d-oom/**",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/u1d-refire3-timeout",
+    "dev/audit/rounds/round11/D3/s1/state/superseded/u1d-refire3-timeout/f68e6ba7e28b251a.json",
+    "dev/audit/rounds/round11/D3/s1/state/timeout-redrive.out",
+    "dev/audit/rounds/round11/D3/s1/state/trace-cap.out",
+    "dev/audit/rounds/round11/D3/s1/state/trace-hastub.jsonl",
+    "dev/audit/rounds/round11/D3/s1/state/trace-plain.jsonl",
+    "dev/audit/rounds/round11/D3/s1/state/u1_keys.txt",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-baseline.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-chain0.log",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-k1-launcher.log",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-k1.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-k2-launcher-run1.log",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-k2-launcher.log",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-k2-run1.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-k2.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-m4.json",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-m4.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-machine.txt",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-null.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-posctl.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-r2-baseline.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-r2-chain0.log",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-r2-chain0.pid",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-r2-chain0.sh",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-r2-k2.sh",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-r2-null.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-r2-posctl.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-r2-trace-cap.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-redrive.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-tab.tsv",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-tally.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1a-trace-cap.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1c-baseline.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1c-chain.log",
+    "dev/audit/rounds/round11/D3/s1/state/u1c-chain2.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1c-ckloop.log",
+    "dev/audit/rounds/round11/D3/s1/state/u1c-ckloop.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1c-k1.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1c-k2.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1c-null.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1c-posctl.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1c-slice-k1.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-baseline.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-k1.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-k1.pid",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-k2-refire.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-k2-refire.pid",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-k2.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-k2.pid",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-leak-mutant.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-leak-null.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-m4.json",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-null-refire.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-null.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-posctl-refire.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-posctl.out",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-r1.log",
+    "dev/audit/rounds/round11/D3/s1/state/u1d-trace-cap.out",
+    "dev/audit/rounds/round11/D3/s1/state/wait_c2.sh",
+    "dev/audit/rounds/round11/D3/s1/sy610_pin_blind.py",
+    "dev/audit/rounds/round11/D3/s1/t1_m22.json",
+    "dev/audit/rounds/round11/D3/s1/t2_drive.sh",
+    "dev/audit/rounds/round11/D3/s1/t2_pregate.json",
+    "dev/audit/rounds/round11/D3/s1/t2_results.json",
+    "dev/audit/rounds/round11/D3/s1/t3_drive.sh",
+    "dev/audit/rounds/round11/D3/s1/t3_gates.sh",
+    "dev/audit/rounds/round11/D3/s1/t3_part1_keys.txt",
+    "dev/audit/rounds/round11/D3/s1/t3_part2_keys.txt",
+    "dev/audit/rounds/round11/D3/s1/t3_part3_keys.txt",
+    "dev/audit/rounds/round11/D3/s1/tabulate.py",
+    "dev/audit/rounds/round11/D3/s1/tm169_holiday_dhw.py",
+    "dev/audit/rounds/round11/D3/s1/tm2593_buffer_bound.py",
+    "dev/audit/rounds/round11/D3/s1/top6_compose.py",
+    "dev/audit/rounds/round11/D3/s1/top6_extra.json",
+    "dev/audit/rounds/round11/D3/s1/top6_findings.json",
+    "dev/audit/rounds/round11/D3/s1/top6_non_findings.json",
+    "dev/audit/rounds/round11/D3/s1/top6_table.json",
+    "dev/audit/rounds/round11/D3/s1/u1a_report.py",
+    "dev/audit/rounds/round11/D3/s1/u1a_tally.py",
+    "dev/audit/rounds/round11/D3/s1/u1c_chain.sh",
+    "dev/audit/rounds/round11/D3/s1/u1c_ckloop.sh",
+    "dev/audit/rounds/round11/D3/s1/u1c_report.py",
+    "dev/audit/rounds/round11/D3/s1/u1c_slice.py",
+    "dev/audit/rounds/round11/D3/s1/universe_unpinned.tsv",
+    "dev/audit/rounds/round11/D3/s2",
+    "dev/audit/rounds/round11/D3/s2/REPORT.json",
+    "dev/audit/rounds/round11/D3/s2/REPORT.md",
+    "dev/audit/rounds/round11/D3/s2/drive",
+    "dev/audit/rounds/round11/D3/s2/drive/**",
+    "dev/audit/rounds/round11/D3/s2/drive_resumable.py",
+    "dev/audit/rounds/round11/D3/s2/enumerate.py",
+    "dev/audit/rounds/round11/D3/s2/findings",
+    "dev/audit/rounds/round11/D3/s2/findings/**",
+    "dev/audit/rounds/round11/D3/s2/hook",
+    "dev/audit/rounds/round11/D3/s2/hook/sitecustomize.py",
+    "dev/audit/rounds/round11/D3/s2/m4",
+    "dev/audit/rounds/round11/D3/s2/m4/**",
+    "dev/audit/rounds/round11/D3/s2/m4_nonequiv.py",
+    "dev/audit/rounds/round11/D3/s2/m5",
+    "dev/audit/rounds/round11/D3/s2/m5/**",
+    "dev/audit/rounds/round11/D3/s2/m5_gate_table.py",
+    "dev/audit/rounds/round11/D3/s2/m5_reach.py",
+    "dev/audit/rounds/round11/D3/s2/prescreen.py",
+    "dev/audit/rounds/round11/D3/s2/run",
+    "dev/audit/rounds/round11/D3/s2/run/pid",
+    "dev/audit/rounds/round11/D3/s2/run/progress.jsonl",
+    "dev/audit/rounds/round11/D3/s2/run/reach",
+    "dev/audit/rounds/round11/D3/s2/run/reach/**",
+    "dev/audit/rounds/round11/D3/s2/run/stdout.txt",
+    "dev/audit/rounds/round11/D3/s2/run_prev",
+    "dev/audit/rounds/round11/D3/s2/run_prev/pid",
+    "dev/audit/rounds/round11/D3/s2/run_prev/progress.jsonl",
+    "dev/audit/rounds/round11/D3/s2/run_prev/reach",
+    "dev/audit/rounds/round11/D3/s2/run_prev/reach/**",
+    "dev/audit/rounds/round11/D3/s2/run_prev/stdout.txt",
+    "dev/audit/rounds/round11/D3/s2/tally.py",
+    "dev/audit/rounds/round11/D3/w2v",
+    "dev/audit/rounds/round11/D3/w2v/REPORT.json",
+    "dev/audit/rounds/round11/D3/w2v/partial.json",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/MACHINE.txt",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/harness",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/harness/**",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/gatecmp.json",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/head",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/head.log",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/head/**",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v1",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v1.log",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v1/**",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v2",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v2/**",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v3",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/out/v3/reach_span.out",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/verify.json",
+    "dev/audit/rounds/round11/D3/w2v/wave-verify-late/verify.md",
+    "dev/audit/rounds/round11/D4",
+    "dev/audit/rounds/round11/D4/leads",
+    "dev/audit/rounds/round11/D4/leads/dead_placeholder.py",
+    "dev/audit/rounds/round11/D4/s1",
+    "dev/audit/rounds/round11/D4/s1/REPORT.json",
+    "dev/audit/rounds/round11/D4/s1/REPORT.md",
+    "dev/audit/rounds/round11/D4/s1/enumerate_m1.mjs",
+    "dev/audit/rounds/round11/D4/s1/findings",
+    "dev/audit/rounds/round11/D4/s1/findings/**",
+    "dev/audit/rounds/round11/D4/s1/m1_browser.mjs",
+    "dev/audit/rounds/round11/D4/s1/m1_full_renders.jsonl.gz",
+    "dev/audit/rounds/round11/D4/s1/m1_full_results.txt",
+    "dev/audit/rounds/round11/D4/s1/m1_pipes.mjs",
+    "dev/audit/rounds/round11/D4/s1/m1_pipes_result.txt",
+    "dev/audit/rounds/round11/D4/s1/m1_slots.mjs",
+    "dev/audit/rounds/round11/D4/s1/m1_slots_result.txt",
+    "dev/audit/rounds/round11/D4/s1/m1_summarize.py",
+    "dev/audit/rounds/round11/D4/s1/m1_tab_renders.jsonl.gz",
+    "dev/audit/rounds/round11/D4/s1/m1_tooltip.mjs",
+    "dev/audit/rounds/round11/D4/s1/m1_tooltip_result.txt",
+    "dev/audit/rounds/round11/D4/s1/screens",
+    "dev/audit/rounds/round11/D4/s1/screens/**",
+    "dev/audit/rounds/round11/D4/s2",
+    "dev/audit/rounds/round11/D4/s2/REPORT.json",
+    "dev/audit/rounds/round11/D4/s2/REPORT.reply.md",
+    "dev/audit/rounds/round11/D4/s2/blueprint_inputs.py",
+    "dev/audit/rounds/round11/D4/s2/findings",
+    "dev/audit/rounds/round11/D4/s2/findings/**",
+    "dev/audit/rounds/round11/D4/s2/flow_errors.py",
+    "dev/audit/rounds/round11/D4/s2/flow_pages.py",
+    "dev/audit/rounds/round11/D4/s2/flow_paths.py",
+    "dev/audit/rounds/round11/D4/s2/flow_validators.py",
+    "dev/audit/rounds/round11/D4/s2/services_icons.py",
+    "dev/audit/rounds/round11/D4/s3",
+    "dev/audit/rounds/round11/D4/s3/REPORT.json",
+    "dev/audit/rounds/round11/D4/s3/findings",
+    "dev/audit/rounds/round11/D4/s3/findings/**",
+    "dev/audit/rounds/round11/D4/s3/m3_flow_lang.py",
+    "dev/audit/rounds/round11/D4/s3/m3_look.baseline.json",
+    "dev/audit/rounds/round11/D4/s3/m3_look.baseline.log",
+    "dev/audit/rounds/round11/D4/s3/m3_look.mjs",
+    "dev/audit/rounds/round11/D4/s3/m3_text.py",
+    "dev/audit/rounds/round11/D4/s3/perturb.log",
+    "dev/audit/rounds/round11/D4/s3/perturb.sh",
+    "dev/audit/rounds/round11/D4/s3/shots",
+    "dev/audit/rounds/round11/D4/s3/shots/**",
+    "dev/audit/rounds/round11/D5",
+    "dev/audit/rounds/round11/D5/s1",
+    "dev/audit/rounds/round11/D5/s1/REPORT.json",
+    "dev/audit/rounds/round11/D5/s1/REPORT.reply.md",
+    "dev/audit/rounds/round11/D5/s1/control_paths.py",
+    "dev/audit/rounds/round11/D5/s1/enum_m1.py",
+    "dev/audit/rounds/round11/D5/s1/fee_refusal.py",
+    "dev/audit/rounds/round11/D5/s1/findings",
+    "dev/audit/rounds/round11/D5/s1/findings/**",
+    "dev/audit/rounds/round11/D5/s1/page_names.py",
+    "dev/audit/rounds/round11/D5/s1/two_tank_gate.py",
+    "dev/audit/rounds/round11/D5/s10",
+    "dev/audit/rounds/round11/D5/s10/REPORT.json",
+    "dev/audit/rounds/round11/D5/s10/REPORT.md",
+    "dev/audit/rounds/round11/D5/s10/enumerate.sh",
+    "dev/audit/rounds/round11/D5/s10/findings",
+    "dev/audit/rounds/round11/D5/s10/findings/**",
+    "dev/audit/rounds/round11/D5/s10/m4_adjudicate.tsv",
+    "dev/audit/rounds/round11/D5/s10/m4_ledger.out",
+    "dev/audit/rounds/round11/D5/s10/m4_ledger.py",
+    "dev/audit/rounds/round11/D5/s10/m4_ledger.tsv",
+    "dev/audit/rounds/round11/D5/s10/pre_bash_claims.sh",
+    "dev/audit/rounds/round11/D5/s10/pre_edit_source.py",
+    "dev/audit/rounds/round11/D5/s10/session_start_lines.py",
+    "dev/audit/rounds/round11/D5/s10/stop_prefixes.py",
+    "dev/audit/rounds/round11/D5/s10/workflow_claims.py",
+    "dev/audit/rounds/round11/D5/s2",
+    "dev/audit/rounds/round11/D5/s2/REPORT.json",
+    "dev/audit/rounds/round11/D5/s2/REPORT.reply.md",
+    "dev/audit/rounds/round11/D5/s2/basis.py",
+    "dev/audit/rounds/round11/D5/s2/cited_numbers.py",
+    "dev/audit/rounds/round11/D5/s2/comments.py",
+    "dev/audit/rounds/round11/D5/s2/content.py",
+    "dev/audit/rounds/round11/D5/s2/cycling.py",
+    "dev/audit/rounds/round11/D5/s2/defaults.py",
+    "dev/audit/rounds/round11/D5/s2/defaults_table.py",
+    "dev/audit/rounds/round11/D5/s2/dhw_enable.py",
+    "dev/audit/rounds/round11/D5/s2/findings",
+    "dev/audit/rounds/round11/D5/s2/findings/**",
+    "dev/audit/rounds/round11/D5/s2/menu_order.py",
+    "dev/audit/rounds/round11/D5/s2/plant.py",
+    "dev/audit/rounds/round11/D5/s2/structure.py",
+    "dev/audit/rounds/round11/D5/s2/work",
+    "dev/audit/rounds/round11/D5/s2/work/**",
+    "dev/audit/rounds/round11/D5/s3",
+    "dev/audit/rounds/round11/D5/s3/LEDGER.tsv",
+    "dev/audit/rounds/round11/D5/s3/REPORT.json",
+    "dev/audit/rounds/round11/D5/s3/c5_long.py",
+    "dev/audit/rounds/round11/D5/s3/findings",
+    "dev/audit/rounds/round11/D5/s3/findings/**",
+    "dev/audit/rounds/round11/D5/s3/ha_free.py",
+    "dev/audit/rounds/round11/D5/s3/ledger.py",
+    "dev/audit/rounds/round11/D5/s3/scan.py",
+    "dev/audit/rounds/round11/D5/s3/slider_ceiling.py",
+    "dev/audit/rounds/round11/D5/s4",
+    "dev/audit/rounds/round11/D5/s4/REPORT.json",
+    "dev/audit/rounds/round11/D5/s4/REPORT.md",
+    "dev/audit/rounds/round11/D5/s4/build_ledger.py",
+    "dev/audit/rounds/round11/D5/s4/card_numbers.mjs",
+    "dev/audit/rounds/round11/D5/s4/comments.py",
+    "dev/audit/rounds/round11/D5/s4/findings",
+    "dev/audit/rounds/round11/D5/s4/findings/**",
+    "dev/audit/rounds/round11/D5/s4/ledger.tsv",
+    "dev/audit/rounds/round11/D5/s4/ledger_lines.py",
+    "dev/audit/rounds/round11/D5/s4/py_numbers.py",
+    "dev/audit/rounds/round11/D5/s4/semantic.py",
+    "dev/audit/rounds/round11/D5/s5",
+    "dev/audit/rounds/round11/D5/s5/REPORT.json",
+    "dev/audit/rounds/round11/D5/s5/cells.tsv",
+    "dev/audit/rounds/round11/D5/s5/dispositions.tsv",
+    "dev/audit/rounds/round11/D5/s5/examined_by_file.tsv",
+    "dev/audit/rounds/round11/D5/s5/findings",
+    "dev/audit/rounds/round11/D5/s5/findings/**",
+    "dev/audit/rounds/round11/D5/s5/ledger.tsv",
+    "dev/audit/rounds/round11/D5/s5/long_sentences.tsv",
+    "dev/audit/rounds/round11/D5/s5/m4_ledger.py",
+    "dev/audit/rounds/round11/D5/s5/step_universe.py",
+    "dev/audit/rounds/round11/D5/s6",
+    "dev/audit/rounds/round11/D5/s6/C5_BY_FILE.tsv",
+    "dev/audit/rounds/round11/D5/s6/FLAGS.tsv",
+    "dev/audit/rounds/round11/D5/s6/LEDGER.tsv",
+    "dev/audit/rounds/round11/D5/s6/REPORT.json",
+    "dev/audit/rounds/round11/D5/s6/REPORT.md",
+    "dev/audit/rounds/round11/D5/s6/findings",
+    "dev/audit/rounds/round11/D5/s6/findings/**",
+    "dev/audit/rounds/round11/D5/s6/m4_ledger.py",
+    "dev/audit/rounds/round11/D5/s6/truth_checks.py",
+    "dev/audit/rounds/round11/D5/s7",
+    "dev/audit/rounds/round11/D5/s7/REPORT.json",
+    "dev/audit/rounds/round11/D5/s7/REPORT.md",
+    "dev/audit/rounds/round11/D5/s7/c1_sleep_count.out",
+    "dev/audit/rounds/round11/D5/s7/c1_sleep_count.py",
+    "dev/audit/rounds/round11/D5/s7/c1_sleep_count_perturb.out",
+    "dev/audit/rounds/round11/D5/s7/check_plant.out",
+    "dev/audit/rounds/round11/D5/s7/detail.tsv",
+    "dev/audit/rounds/round11/D5/s7/enumerators.sh",
+    "dev/audit/rounds/round11/D5/s7/findings",
+    "dev/audit/rounds/round11/D5/s7/findings/**",
+    "dev/audit/rounds/round11/D5/s7/ledger.tsv",
+    "dev/audit/rounds/round11/D5/s7/m4_comments.out",
+    "dev/audit/rounds/round11/D5/s7/m4_comments.py",
+    "dev/audit/rounds/round11/D5/s7/perturb_c2-define.out",
+    "dev/audit/rounds/round11/D5/s7/perturb_c5-split.out",
+    "dev/audit/rounds/round11/D5/s7/perturb_fix-path.out",
+    "dev/audit/rounds/round11/D5/s7/perturb_plant.out",
+    "dev/audit/rounds/round11/D5/s7/triage.tsv",
+    "dev/audit/rounds/round11/D5/s8",
+    "dev/audit/rounds/round11/D5/s8/REPORT.json",
+    "dev/audit/rounds/round11/D5/s8/REPORT.md",
+    "dev/audit/rounds/round11/D5/s8/cells.txt",
+    "dev/audit/rounds/round11/D5/s8/check_m4.out",
+    "dev/audit/rounds/round11/D5/s8/enum_steps.py",
+    "dev/audit/rounds/round11/D5/s8/findings",
+    "dev/audit/rounds/round11/D5/s8/findings/**",
+    "dev/audit/rounds/round11/D5/s8/ledger_lines.out",
+    "dev/audit/rounds/round11/D5/s8/ledger_lines.py",
+    "dev/audit/rounds/round11/D5/s8/ledger_lines_fixed.out",
+    "dev/audit/rounds/round11/D5/s8/ledger_m4.tsv",
+    "dev/audit/rounds/round11/D5/s8/m4_ledger.out",
+    "dev/audit/rounds/round11/D5/s8/m4_ledger.py",
+    "dev/audit/rounds/round11/D5/s8/m4_stale_rows.txt",
+    "dev/audit/rounds/round11/D5/s8/numbers_adjacent.out",
+    "dev/audit/rounds/round11/D5/s8/numbers_adjacent.py",
+    "dev/audit/rounds/round11/D5/s9",
+    "dev/audit/rounds/round11/D5/s9/REPORT.json",
+    "dev/audit/rounds/round11/D5/s9/comments.py",
+    "dev/audit/rounds/round11/D5/s9/findings",
+    "dev/audit/rounds/round11/D5/s9/findings/**",
+    "dev/audit/rounds/round11/D5/s9/ledger_D5.tsv",
+    "dev/audit/rounds/round11/D5/s9/stale_paths.py",
+    "dev/audit/rounds/round11/D6",
+    "dev/audit/rounds/round11/D6/s1",
+    "dev/audit/rounds/round11/D6/s1/REPORT.json",
+    "dev/audit/rounds/round11/D6/s1/REPORT.md",
+    "dev/audit/rounds/round11/D6/s1/behaviour_rows.tsv",
+    "dev/audit/rounds/round11/D6/s1/check.out",
+    "dev/audit/rounds/round11/D6/s1/check_plant.out",
+    "dev/audit/rounds/round11/D6/s1/claims.out",
+    "dev/audit/rounds/round11/D6/s1/claims.py",
+    "dev/audit/rounds/round11/D6/s1/findings",
+    "dev/audit/rounds/round11/D6/s1/findings/**",
+    "dev/audit/rounds/round11/D6/s1/ledger.out",
+    "dev/audit/rounds/round11/D6/s1/ledger.py",
+    "dev/audit/rounds/round11/D6/s1/ledger.tsv",
+    "dev/audit/rounds/round11/D6/s1/live_page.py",
+    "dev/audit/rounds/round11/D6/s1/tree_92d38ecb.txt",
+    "dev/audit/rounds/round11/D6/s2",
+    "dev/audit/rounds/round11/D6/s2/REPORT.json",
+    "dev/audit/rounds/round11/D6/s2/cells.txt",
+    "dev/audit/rounds/round11/D6/s2/findings",
+    "dev/audit/rounds/round11/D6/s2/findings/**",
+    "dev/audit/rounds/round11/D6/s2/heads.tsv",
+    "dev/audit/rounds/round11/D6/s2/ledger.py",
+    "dev/audit/rounds/round11/D6/s2/ledger.tsv",
+    "dev/audit/rounds/round11/D6/s2/probes.py",
+    "dev/audit/rounds/round11/D6/s3",
+    "dev/audit/rounds/round11/D6/s3/REPORT.json",
+    "dev/audit/rounds/round11/D6/s3/check.out",
+    "dev/audit/rounds/round11/D6/s3/claims.json",
+    "dev/audit/rounds/round11/D6/s3/claims.out",
+    "dev/audit/rounds/round11/D6/s3/claims.py",
+    "dev/audit/rounds/round11/D6/s3/findings",
+    "dev/audit/rounds/round11/D6/s3/findings/**",
+    "dev/audit/rounds/round11/D6/s3/ledger.out",
+    "dev/audit/rounds/round11/D6/s3/ledger.py",
+    "dev/audit/rounds/round11/D6/s3/ledger.tsv",
+    "dev/audit/rounds/round11/D6/s3/links.json",
+    "dev/audit/rounds/round11/D6/s3/links.out",
+    "dev/audit/rounds/round11/D6/s3/links.py",
+    "dev/audit/rounds/round11/D6/s3/not_reached.tsv",
+    "dev/audit/rounds/round11/D6/s3/prefill_placeholders.out",
+    "dev/audit/rounds/round11/D6/s3/prefill_placeholders.py",
+    "dev/audit/rounds/round11/D6/s3/wood_packing_ratio.out",
+    "dev/audit/rounds/round11/D6/s3/wood_packing_ratio.py",
+    "dev/audit/rounds/round11/D6/s4",
+    "dev/audit/rounds/round11/D6/s4/LEDGER.perturbed.tsv",
+    "dev/audit/rounds/round11/D6/s4/LEDGER.tsv",
+    "dev/audit/rounds/round11/D6/s4/REPORT.json",
+    "dev/audit/rounds/round11/D6/s4/card_placeholders.mjs",
+    "dev/audit/rounds/round11/D6/s4/card_probe.mjs",
+    "dev/audit/rounds/round11/D6/s4/findings",
+    "dev/audit/rounds/round11/D6/s4/findings/**",
+    "dev/audit/rounds/round11/D6/s4/ledger.py",
+    "dev/audit/rounds/round11/D6/s4/persistent_budget.py",
+    "dev/audit/rounds/round11/D6/s4/sv_en_numbers.py",
+    "dev/audit/rounds/round11/D6/s5",
+    "dev/audit/rounds/round11/D6/s5/REPORT.json",
+    "dev/audit/rounds/round11/D6/s5/assemble.py",
+    "dev/audit/rounds/round11/D6/s5/atom_rows.tsv",
+    "dev/audit/rounds/round11/D6/s5/atoms.out",
+    "dev/audit/rounds/round11/D6/s5/atoms.py",
+    "dev/audit/rounds/round11/D6/s5/check.out",
+    "dev/audit/rounds/round11/D6/s5/claims.out",
+    "dev/audit/rounds/round11/D6/s5/claims.py",
+    "dev/audit/rounds/round11/D6/s5/claims_rows.tsv",
+    "dev/audit/rounds/round11/D6/s5/findings",
+    "dev/audit/rounds/round11/D6/s5/findings/**",
+    "dev/audit/rounds/round11/D6/s5/ledger.tsv",
+    "dev/audit/rounds/round11/D6/s5/links.out",
+    "dev/audit/rounds/round11/D6/s5/links.py",
+    "dev/audit/rounds/round11/D6/s5/outline.tsv",
+    "dev/audit/rounds/round11/D6/s5/units.tsv",
+    "dev/audit/rounds/round11/D6/s5/unrowed_by_file.txt",
+    "dev/audit/rounds/round11/D6/s6",
+    "dev/audit/rounds/round11/D6/s6/REPORT.json",
+    "dev/audit/rounds/round11/D6/s6/checks.py",
+    "dev/audit/rounds/round11/D6/s6/facts.py",
+    "dev/audit/rounds/round11/D6/s6/findings",
+    "dev/audit/rounds/round11/D6/s6/findings/D6-s6-01.json",
+    "dev/audit/rounds/round11/D6/s6/ledger.out",
+    "dev/audit/rounds/round11/D6/s6/ledger.py",
+    "dev/audit/rounds/round11/D6/s6/ledger.tsv",
+    "dev/audit/rounds/round11/D6/s7",
+    "dev/audit/rounds/round11/D6/s7/LEDGER.tsv",
+    "dev/audit/rounds/round11/D6/s7/REPORT.json",
+    "dev/audit/rounds/round11/D6/s7/contributing.py",
+    "dev/audit/rounds/round11/D6/s7/ev",
+    "dev/audit/rounds/round11/D6/s7/ev/**",
+    "dev/audit/rounds/round11/D6/s7/findings",
+    "dev/audit/rounds/round11/D6/s7/findings/**",
+    "dev/audit/rounds/round11/D6/s7/ledger.py",
+    "dev/audit/rounds/round11/D6/s7/ledger_contributing.tsv",
+    "dev/audit/rounds/round11/D6/s7/ledger_plan.tsv",
+    "dev/audit/rounds/round11/D6/s7/plan_claims.py",
+    "dev/audit/rounds/round11/D6/s7/wave_red.mjs",
+    "dev/audit/rounds/round11/D7",
+    "dev/audit/rounds/round11/D7/s1",
+    "dev/audit/rounds/round11/D7/s1/REPORT.json",
+    "dev/audit/rounds/round11/D7/s1/REPORT.reply.md",
+    "dev/audit/rounds/round11/D7/s1/findings",
+    "dev/audit/rounds/round11/D7/s1/findings/**",
+    "dev/audit/rounds/round11/D7/s1/m1_ratchet_census.py",
+    "dev/audit/rounds/round11/D7/s1/m7_floor_plants.py",
+    "dev/audit/rounds/round11/D7/s1/m7_layer_edges.py",
+    "dev/audit/rounds/round11/D7/s1/m7_prototypes.py",
+    "dev/audit/rounds/round11/D7/s1/m7_sites.py",
+    "dev/audit/rounds/round11/D7/s2",
+    "dev/audit/rounds/round11/D7/s2/REPORT.json",
+    "dev/audit/rounds/round11/D7/s2/REPORT.md",
+    "dev/audit/rounds/round11/D7/s2/enum_m2.py",
+    "dev/audit/rounds/round11/D7/s2/enum_m3.py",
+    "dev/audit/rounds/round11/D7/s2/enum_m4.py",
+    "dev/audit/rounds/round11/D7/s2/findings",
+    "dev/audit/rounds/round11/D7/s2/findings/**",
+    "dev/audit/rounds/round11/D7/s2/m2_sysid_plant.py",
+    "dev/audit/rounds/round11/D7/s2/m3_away_drift.py",
+    "dev/audit/rounds/round11/D7/s2/m3_learner_freeze.py",
+    "dev/audit/rounds/round11/D7/s2/m4_order_context.py",
+    "dev/audit/rounds/round11/D7/s3",
+    "dev/audit/rounds/round11/D7/s3/REPORT.json",
+    "dev/audit/rounds/round11/D7/s3/REPORT.reply.md",
+    "dev/audit/rounds/round11/D7/s3/findings",
+    "dev/audit/rounds/round11/D7/s3/findings/**",
+    "dev/audit/rounds/round11/D7/s3/fn_trace.sh",
+    "dev/audit/rounds/round11/D7/s3/m5_c2_mutants.json",
+    "dev/audit/rounds/round11/D7/s3/m5_mutants.json",
+    "dev/audit/rounds/round11/D7/s3/m5_pin_demo.py",
+    "dev/audit/rounds/round11/D7/s3/m5_train.py",
+    "dev/audit/rounds/round11/D7/s3/m6_dead.py",
+    "dev/audit/rounds/round11/D7/s3/m6_inner.py",
+    "dev/audit/rounds/round11/D7/s3/m6_stmt.py",
+    "dev/audit/rounds/round11/D7/s3/m6_two_zone_auto.py",
+    "dev/audit/rounds/round11/D7/s3/m8_agree.py",
+    "dev/audit/rounds/round11/D7/s3/m8_enum.py",
+    "dev/audit/rounds/round11/D7/s3/m8_families.tsv",
+    "dev/audit/rounds/round11/D7/s3/trace_site",
+    "dev/audit/rounds/round11/D7/s3/trace_site/sitecustomize.py",
+    "dev/audit/rounds/round11/D8",
+    "dev/audit/rounds/round11/D8/s1",
+    "dev/audit/rounds/round11/D8/s1/REPORT.json",
+    "dev/audit/rounds/round11/D8/s1/REPORT.reply.md",
+    "dev/audit/rounds/round11/D8/s1/cells.py",
+    "dev/audit/rounds/round11/D8/s1/extras.py",
+    "dev/audit/rounds/round11/D8/s1/findings",
+    "dev/audit/rounds/round11/D8/s1/findings/**",
+    "dev/audit/rounds/round11/D8/s1/follows.py",
+    "dev/audit/rounds/round11/D8/s1/gapdhw.py",
+    "dev/audit/rounds/round11/D8/s1/matrix.py",
+    "dev/audit/rounds/round11/D8/s1/monthly.py",
+    "dev/audit/rounds/round11/D8/s1/opstate.py",
+    "dev/audit/rounds/round11/D8/s1/rig.py",
+    "dev/audit/rounds/round11/D8/s1/scratch",
+    "dev/audit/rounds/round11/D8/s1/scratch/**",
+    "dev/audit/rounds/round11/D8/s2",
+    "dev/audit/rounds/round11/D8/s2/REPORT.json",
+    "dev/audit/rounds/round11/D8/s2/REPORT.reply.md",
+    "dev/audit/rounds/round11/D8/s2/findings",
+    "dev/audit/rounds/round11/D8/s2/findings/**",
+    "dev/audit/rounds/round11/D8/s2/m3_naming.py",
+    "dev/audit/rounds/round11/D8/s2/m3_placeholder.py",
+    "dev/audit/rounds/round11/D8/s2/rig.py",
+    "dev/audit/rounds/round11/D8/s3",
+    "dev/audit/rounds/round11/D8/s3/REPORT.json",
+    "dev/audit/rounds/round11/D8/s3/REPORT.reply.md",
+    "dev/audit/rounds/round11/D8/s3/findings",
+    "dev/audit/rounds/round11/D8/s3/findings/D8-s3-01.json",
+    "dev/audit/rounds/round11/D8/s3/m4_enabled_default.py",
+    "dev/audit/rounds/round11/D8/s3/m5_matrix.py",
+    "dev/audit/rounds/round11/D9",
+    "dev/audit/rounds/round11/D9/s1",
+    "dev/audit/rounds/round11/D9/s1/REPORT.json",
+    "dev/audit/rounds/round11/D9/s1/d9s1lib.py",
+    "dev/audit/rounds/round11/D9/s1/findings",
+    "dev/audit/rounds/round11/D9/s1/findings/**",
+    "dev/audit/rounds/round11/D9/s1/h_cell_census.py",
+    "dev/audit/rounds/round11/D9/s1/h_diagnose_refresh.py",
+    "dev/audit/rounds/round11/D9/s1/h_gil_hold.py",
+    "dev/audit/rounds/round11/D9/s1/h_loop_thread_work.py",
+    "dev/audit/rounds/round11/D9/s1/h_solves_per_cycle.py",
+    "dev/audit/rounds/round11/D9/s1/h_sse_per_gradient.py",
+    "dev/audit/rounds/round11/D9/s1/h_whatif_backlog.py",
+    "dev/audit/rounds/round11/D9/s1/h_whatif_loop_block.py",
+    "dev/audit/rounds/round11/D9/s1/out",
+    "dev/audit/rounds/round11/D9/s1/out/**",
+    "dev/audit/rounds/round11/D9/s2",
+    "dev/audit/rounds/round11/D9/s2/REPORT.json",
+    "dev/audit/rounds/round11/D9/s2/_drive.py",
+    "dev/audit/rounds/round11/D9/s2/card_history_retained.mjs",
+    "dev/audit/rounds/round11/D9/s2/debug_ring.py",
+    "dev/audit/rounds/round11/D9/s2/findings",
+    "dev/audit/rounds/round11/D9/s2/findings/D9-s2-01.json",
+    "dev/audit/rounds/round11/D9/s2/module_registries.py",
+    "dev/audit/rounds/round11/D9/s2/ondemand.py",
+    "dev/audit/rounds/round11/D9/s2/payload.py",
+    "dev/audit/rounds/round11/D9/s2/reload.py",
+    "dev/audit/rounds/round11/D9/s2/results",
+    "dev/audit/rounds/round11/D9/s2/results/card_history_baseline.out",
+    "dev/audit/rounds/round11/D9/s2/results/card_history_nopan.out",
+    "dev/audit/rounds/round11/D9/s2/results/card_history_trim.out",
+    "dev/audit/rounds/round11/D9/s2/results/debug_ring.out",
+    "dev/audit/rounds/round11/D9/s2/results/debug_ring_span8.out",
+    "dev/audit/rounds/round11/D9/s2/results/old",
+    "dev/audit/rounds/round11/D9/s2/results/old/**",
+    "dev/audit/rounds/round11/D9/s2/results/olddriver",
+    "dev/audit/rounds/round11/D9/s2/results/olddriver/**",
+    "dev/audit/rounds/round11/D9/s2/results/ondemand_baseline.out",
+    "dev/audit/rounds/round11/D9/s2/results/ondemand_leak.out",
+    "dev/audit/rounds/round11/D9/s2/results/payload_owner.out",
+    "dev/audit/rounds/round11/D9/s2/results/payload_synthetic.json",
+    "dev/audit/rounds/round11/D9/s2/results/payload_synthetic.out",
+    "dev/audit/rounds/round11/D9/s2/results/payload_synthetic_perturb.out",
+    "dev/audit/rounds/round11/D9/s2/results/payload_synthetic_warp.json",
+    "dev/audit/rounds/round11/D9/s2/results/payload_synthetic_warp.out",
+    "dev/audit/rounds/round11/D9/s2/results/reload_baseline.out",
+    "dev/audit/rounds/round11/D9/s2/results/reload_keep_entities.out",
+    "dev/audit/rounds/round11/D9/s2/results/retained_owner.out",
+    "dev/audit/rounds/round11/D9/s2/results/retained_synthetic.json",
+    "dev/audit/rounds/round11/D9/s2/results/retained_synthetic.out",
+    "dev/audit/rounds/round11/D9/s2/results/retained_synthetic.progress",
+    "dev/audit/rounds/round11/D9/s2/results/retained_synthetic_warp.json",
+    "dev/audit/rounds/round11/D9/s2/results/retained_synthetic_warp.out",
+    "dev/audit/rounds/round11/D9/s2/results/retained_synthetic_warp.progress",
+    "dev/audit/rounds/round11/D9/s2/retained.py",
+    "dev/audit/rounds/round11/D9/s3",
+    "dev/audit/rounds/round11/D9/s3/REPORT.json",
+    "dev/audit/rounds/round11/D9/s3/cpu_share.py",
+    "dev/audit/rounds/round11/D9/s3/findings",
+    "dev/audit/rounds/round11/D9/s3/findings/**",
+    "dev/audit/rounds/round11/D9/s3/mem_confined.py",
+    "dev/audit/rounds/round11/D9/s3/out_cpu_share.txt",
+    "dev/audit/rounds/round11/D9/s3/out_cpu_share_double.txt",
+    "dev/audit/rounds/round11/D9/s3/out_cpu_share_five.txt",
+    "dev/audit/rounds/round11/D9/s3/out_mem_inject.txt",
+    "dev/audit/rounds/round11/D9/s3/out_mem_null.txt",
+    "dev/audit/rounds/round11/D9/s3/out_mem_topn108.txt",
+    "dev/audit/rounds/round11/D9/s3/out_percycle.txt",
+    "dev/audit/rounds/round11/D9/s3/out_percycle_noyield.txt",
+    "dev/audit/rounds/round11/D9/s3/out_reach.txt",
+    "dev/audit/rounds/round11/D9/s3/out_reach_only1z.txt",
+    "dev/audit/rounds/round11/D9/s3/percycle.py",
+    "dev/audit/rounds/round11/D9/s3/reach.py",
+    "dev/audit/rounds/round11/ISSUES.json",
+    "dev/audit/rounds/round11/J",
+    "dev/audit/rounds/round11/J/judge",
+    "dev/audit/rounds/round11/J/judge/**",
+    "dev/audit/rounds/round11/J/late-D3",
+    "dev/audit/rounds/round11/J/late-D3/FINDINGS-late.json",
+    "dev/audit/rounds/round11/J/late-D3/JUDGE-late.json",
+    "dev/audit/rounds/round11/J/late-D3/VERIFY-late.json",
+    "dev/audit/rounds/round11/J/late-D3/top6",
+    "dev/audit/rounds/round11/J/late-D3/top6/SLICE-TABLE.md",
+    "dev/audit/rounds/round11/J/late-D3/top6/findings",
+    "dev/audit/rounds/round11/J/late-D3/top6/findings/D3-s1-02.json",
+    "dev/audit/rounds/round11/J/late-D3/top6/top6_findings.json",
+    "dev/audit/rounds/round11/J/late-D3/top6/top6_non_findings.json",
+    "dev/audit/rounds/round11/J/late-D3/v_capture_lines.out",
+    "dev/audit/rounds/round11/J/late-D3/v_capture_lines.py",
+    "dev/audit/rounds/round11/JUDGE-INPUT.json",
+    "dev/audit/rounds/round11/JUDGE.json",
+    "dev/audit/rounds/round11/JUDGE.md",
+    "dev/audit/rounds/round11/LEADS.md",
+    "dev/audit/rounds/round11/QUIET.md",
+    "dev/audit/rounds/round11/evaluation",
+    "dev/audit/rounds/round11/evaluation/**",
+    "dev/audit/rounds/round11/judge-batch-1-s1.json",
+    "dev/audit/rounds/round11/judge-batch-1-s1.log",
+    "dev/audit/rounds/round11/judge-batch-1-s1.md",
+    "dev/audit/rounds/round11/judge-batch-1-s10.json",
+    "dev/audit/rounds/round11/judge-batch-1-s10.log",
+    "dev/audit/rounds/round11/judge-batch-1-s10.md",
+    "dev/audit/rounds/round11/judge-batch-1-s11.json",
+    "dev/audit/rounds/round11/judge-batch-1-s11.log",
+    "dev/audit/rounds/round11/judge-batch-1-s11.md",
+    "dev/audit/rounds/round11/judge-batch-1-s2.json",
+    "dev/audit/rounds/round11/judge-batch-1-s2.log",
+    "dev/audit/rounds/round11/judge-batch-1-s2.md",
+    "dev/audit/rounds/round11/judge-batch-1-s3.json",
+    "dev/audit/rounds/round11/judge-batch-1-s3.log",
+    "dev/audit/rounds/round11/judge-batch-1-s3.md",
+    "dev/audit/rounds/round11/judge-batch-1-s4.json",
+    "dev/audit/rounds/round11/judge-batch-1-s4.log",
+    "dev/audit/rounds/round11/judge-batch-1-s4.md",
+    "dev/audit/rounds/round11/judge-batch-1-s5.json",
+    "dev/audit/rounds/round11/judge-batch-1-s5.log",
+    "dev/audit/rounds/round11/judge-batch-1-s5.md",
+    "dev/audit/rounds/round11/judge-batch-1-s6.json",
+    "dev/audit/rounds/round11/judge-batch-1-s6.log",
+    "dev/audit/rounds/round11/judge-batch-1-s6.md",
+    "dev/audit/rounds/round11/judge-batch-1-s7.json",
+    "dev/audit/rounds/round11/judge-batch-1-s7.log",
+    "dev/audit/rounds/round11/judge-batch-1-s7.md",
+    "dev/audit/rounds/round11/judge-batch-1-s8.json",
+    "dev/audit/rounds/round11/judge-batch-1-s8.log",
+    "dev/audit/rounds/round11/judge-batch-1-s8.md",
+    "dev/audit/rounds/round11/judge-batch-1-s9.json",
+    "dev/audit/rounds/round11/judge-batch-1-s9.log",
+    "dev/audit/rounds/round11/judge-batch-1-s9.md",
+    "dev/audit/rounds/round11/judge-batch-1.json",
+    "dev/audit/rounds/round11/judge-batch-1.md",
+    "dev/audit/rounds/round11/product-reads",
+    "dev/audit/rounds/round11/product-reads/**",
+    "dev/audit/rounds/round11/reports-B1.json",
+    "dev/audit/rounds/round11/reports-B10.json",
+    "dev/audit/rounds/round11/reports-B11.json",
+    "dev/audit/rounds/round11/reports-B12.json",
+    "dev/audit/rounds/round11/reports-B13.json",
+    "dev/audit/rounds/round11/reports-B2.json",
+    "dev/audit/rounds/round11/reports-B3.json",
+    "dev/audit/rounds/round11/reports-B4.json",
+    "dev/audit/rounds/round11/reports-B5.json",
+    "dev/audit/rounds/round11/reports-B6.json",
+    "dev/audit/rounds/round11/reports-B7.json",
+    "dev/audit/rounds/round11/reports-B8.json",
+    "dev/audit/rounds/round11/reports-B9.json",
+    "dev/audit/rounds/round11/reports-D3-m5.json",
+    "dev/audit/rounds/round11/reports-D3-rem.json",
+    "dev/audit/rounds/round11/reports-D3-top6.json",
+    "dev/audit/rounds/round11/reports-D3-u1a.json",
+    "dev/audit/rounds/round11/reports-D3-u1b.json",
+    "dev/audit/rounds/round11/reports-D3-u1c.json",
+    "dev/audit/rounds/round11/reports-D3-u1d.json",
+    "dev/audit/rounds/round11/reports-D3L2.json",
+    "dev/audit/rounds/round11/reports-SW2.json",
+    "dev/audit/rounds/round11/reports-SW4.json",
+    "dev/audit/rounds/round11/reports-SW7.json",
+    "dev/audit/rounds/round11/reports-SW9.json",
+    "dev/audit/rounds/round11/sweep",
+    "dev/audit/rounds/round11/sweep-I1.json",
+    "dev/audit/rounds/round11/sweep-I1.md",
+    "dev/audit/rounds/round11/sweep-I2.json",
+    "dev/audit/rounds/round11/sweep-I2.md",
+    "dev/audit/rounds/round11/sweep-I3.json",
+    "dev/audit/rounds/round11/sweep-I3.md",
+    "dev/audit/rounds/round11/sweep-I4.json",
+    "dev/audit/rounds/round11/sweep-I4.md",
+    "dev/audit/rounds/round11/sweep-I5.json",
+    "dev/audit/rounds/round11/sweep-I5.md",
+    "dev/audit/rounds/round11/sweep-N-comment-style.json",
+    "dev/audit/rounds/round11/sweep-N-comment-style.md",
+    "dev/audit/rounds/round11/sweep-N-confounded-learner.json",
+    "dev/audit/rounds/round11/sweep-N-confounded-learner.md",
+    "dev/audit/rounds/round11/sweep-N-copy-style.json",
+    "dev/audit/rounds/round11/sweep-N-copy-style.md",
+    "dev/audit/rounds/round11/sweep-N-dead-input.json",
+    "dev/audit/rounds/round11/sweep-N-dead-input.md",
+    "dev/audit/rounds/round11/sweep-N-dropped-refresh.json",
+    "dev/audit/rounds/round11/sweep-N-dropped-refresh.md",
+    "dev/audit/rounds/round11/sweep-N-duplicated-rule.json",
+    "dev/audit/rounds/round11/sweep-N-duplicated-rule.md",
+    "dev/audit/rounds/round11/sweep-N-entity-metadata.json",
+    "dev/audit/rounds/round11/sweep-N-entity-metadata.md",
+    "dev/audit/rounds/round11/sweep-N-entry-data-placement.json",
+    "dev/audit/rounds/round11/sweep-N-entry-data-placement.md",
+    "dev/audit/rounds/round11/sweep-N-event-misattribution.json",
+    "dev/audit/rounds/round11/sweep-N-event-misattribution.md",
+    "dev/audit/rounds/round11/sweep-N-finally-return.json",
+    "dev/audit/rounds/round11/sweep-N-finally-return.md",
+    "dev/audit/rounds/round11/sweep-N-instrument-locator.json",
+    "dev/audit/rounds/round11/sweep-N-instrument-locator.md",
+    "dev/audit/rounds/round11/sweep-N-inverted-aggregate.json",
+    "dev/audit/rounds/round11/sweep-N-inverted-aggregate.md",
+    "dev/audit/rounds/round11/sweep-N-leaf-imports-solver.json",
+    "dev/audit/rounds/round11/sweep-N-leaf-imports-solver.md",
+    "dev/audit/rounds/round11/sweep-N-log-flood.json",
+    "dev/audit/rounds/round11/sweep-N-log-flood.md",
+    "dev/audit/rounds/round11/sweep-N-missing-unit-scale.json",
+    "dev/audit/rounds/round11/sweep-N-missing-unit-scale.md",
+    "dev/audit/rounds/round11/sweep-N-mode-coupled-write.json",
+    "dev/audit/rounds/round11/sweep-N-mode-coupled-write.md",
+    "dev/audit/rounds/round11/sweep-N-move-stale-path.json",
+    "dev/audit/rounds/round11/sweep-N-move-stale-path.md",
+    "dev/audit/rounds/round11/sweep-N-name-sort.json",
+    "dev/audit/rounds/round11/sweep-N-name-sort.md",
+    "dev/audit/rounds/round11/sweep-N-no-expiry.json",
+    "dev/audit/rounds/round11/sweep-N-no-expiry.md",
+    "dev/audit/rounds/round11/sweep-N-objective-as-money.json",
+    "dev/audit/rounds/round11/sweep-N-objective-as-money.md",
+    "dev/audit/rounds/round11/sweep-N-order-coupling.json",
+    "dev/audit/rounds/round11/sweep-N-order-coupling.md",
+    "dev/audit/rounds/round11/sweep-N-orphan-doc.json",
+    "dev/audit/rounds/round11/sweep-N-orphan-doc.md",
+    "dev/audit/rounds/round11/sweep-N-partial-payload-parse.json",
+    "dev/audit/rounds/round11/sweep-N-partial-payload-parse.md",
+    "dev/audit/rounds/round11/sweep-N-partial-window-extrapolation.json",
+    "dev/audit/rounds/round11/sweep-N-partial-window-extrapolation.md",
+    "dev/audit/rounds/round11/sweep-N-restore-race.json",
+    "dev/audit/rounds/round11/sweep-N-restore-race.md",
+    "dev/audit/rounds/round11/sweep-N-shared-config.json",
+    "dev/audit/rounds/round11/sweep-N-shared-config.md",
+    "dev/audit/rounds/round11/sweep-N-silent-zero.json",
+    "dev/audit/rounds/round11/sweep-N-silent-zero.md",
+    "dev/audit/rounds/round11/sweep-N-solve-recompute.json",
+    "dev/audit/rounds/round11/sweep-N-solve-recompute.md",
+    "dev/audit/rounds/round11/sweep-N-stale-step-actuation.json",
+    "dev/audit/rounds/round11/sweep-N-stale-step-actuation.md",
+    "dev/audit/rounds/round11/sweep-N-staleness.json",
+    "dev/audit/rounds/round11/sweep-N-step-grid.json",
+    "dev/audit/rounds/round11/sweep-N-step-grid.md",
+    "dev/audit/rounds/round11/sweep-N-structure-blind.json",
+    "dev/audit/rounds/round11/sweep-N-structure-blind.md",
+    "dev/audit/rounds/round11/sweep-N-swallowed-failure.json",
+    "dev/audit/rounds/round11/sweep-N-table-value.json",
+    "dev/audit/rounds/round11/sweep-N-unbounded-retention.json",
+    "dev/audit/rounds/round11/sweep-N-unbounded-retention.md",
+    "dev/audit/rounds/round11/sweep-N-unbudgeted-background.json",
+    "dev/audit/rounds/round11/sweep-N-uncleared-issue.json",
+    "dev/audit/rounds/round11/sweep-N-unordered-tiebreak.json",
+    "dev/audit/rounds/round11/sweep-N-unordered-tiebreak.md",
+    "dev/audit/rounds/round11/sweep-N-unreleased-hold.json",
+    "dev/audit/rounds/round11/sweep-N-untranslated-splice.json",
+    "dev/audit/rounds/round11/sweep-N-untranslated-splice.md",
+    "dev/audit/rounds/round11/sweep-N-vocabulary-drift.json",
+    "dev/audit/rounds/round11/sweep-N-vocabulary-drift.md",
+    "dev/audit/rounds/round11/sweep-N-wrong-law.json",
+    "dev/audit/rounds/round11/sweep-N-wrong-law.md",
+    "dev/audit/rounds/round11/sweep-P1.json",
+    "dev/audit/rounds/round11/sweep-P1.md",
+    "dev/audit/rounds/round11/sweep-P10.json",
+    "dev/audit/rounds/round11/sweep-P11.json",
+    "dev/audit/rounds/round11/sweep-P2.json",
+    "dev/audit/rounds/round11/sweep-P2.md",
+    "dev/audit/rounds/round11/sweep-P3.json",
+    "dev/audit/rounds/round11/sweep-P3.md",
+    "dev/audit/rounds/round11/sweep-P4.json",
+    "dev/audit/rounds/round11/sweep-P5.json",
+    "dev/audit/rounds/round11/sweep-P7.json",
+    "dev/audit/rounds/round11/sweep-P8.json",
+    "dev/audit/rounds/round11/sweep-P9.json",
+    "dev/audit/rounds/round11/sweep-P9.md",
+    "dev/audit/rounds/round11/sweep/N-solve-recompute",
+    "dev/audit/rounds/round11/sweep/N-solve-recompute/REPORT.json",
+    "dev/audit/rounds/round11/sweep/N-solve-recompute/harness",
+    "dev/audit/rounds/round11/sweep/N-solve-recompute/harness/**",
+    "dev/audit/rounds/round11/sweep/N-solve-recompute/sweep-N-solve-recompute.json",
+    "dev/audit/rounds/round11/sweep/N-solve-recompute/sweep-N-solve-recompute.md",
+    "dev/audit/rounds/round11/sweep/N-stale-step-actuation",
+    "dev/audit/rounds/round11/sweep/N-stale-step-actuation/REPORT.json",
+    "dev/audit/rounds/round11/sweep/N-stale-step-actuation/harness",
+    "dev/audit/rounds/round11/sweep/N-stale-step-actuation/harness/**",
+    "dev/audit/rounds/round11/sweep/N-stale-step-actuation/sweep-N-stale-step-actuation.json",
+    "dev/audit/rounds/round11/sweep/N-stale-step-actuation/sweep-N-stale-step-actuation.md",
+    "dev/audit/rounds/round11/sweep/N-staleness",
+    "dev/audit/rounds/round11/sweep/N-staleness/REPORT.json",
+    "dev/audit/rounds/round11/sweep/N-staleness/harness",
+    "dev/audit/rounds/round11/sweep/N-staleness/harness/**",
+    "dev/audit/rounds/round11/sweep/N-staleness/sweep-N-staleness.json",
+    "dev/audit/rounds/round11/sweep/N-staleness/sweep-N-staleness.md",
+    "dev/audit/rounds/round11/sweep/N-table-value",
+    "dev/audit/rounds/round11/sweep/N-table-value/D14",
+    "dev/audit/rounds/round11/sweep/N-table-value/D14/table_value",
+    "dev/audit/rounds/round11/sweep/N-table-value/D14/table_value/clean_fixture",
+    "dev/audit/rounds/round11/sweep/N-table-value/D14/table_value/clean_fixture/heatpump_optimizer",
+    "dev/audit/rounds/round11/sweep/N-table-value/D14/table_value/clean_fixture/heatpump_optimizer/**",
+    "dev/audit/rounds/round11/sweep/N-table-value/D14/table_value/enumerate.py",
+    "dev/audit/rounds/round11/sweep/N-table-value/D14/table_value/oracle.py",
+    "dev/audit/rounds/round11/sweep/N-table-value/REPORT.json",
+    "dev/audit/rounds/round11/sweep/N-table-value/sweep-N-table-value.json",
+    "dev/audit/rounds/round11/sweep/N-table-value/sweep-N-table-value.md",
+    "dev/audit/rounds/round11/sweep/N-unbounded-retention",
+    "dev/audit/rounds/round11/sweep/N-unbounded-retention/D14",
+    "dev/audit/rounds/round11/sweep/N-unbounded-retention/D14/retention",
+    "dev/audit/rounds/round11/sweep/N-unbounded-retention/D14/retention/clean_fixture",
+    "dev/audit/rounds/round11/sweep/N-unbounded-retention/D14/retention/clean_fixture/**",
+    "dev/audit/rounds/round11/sweep/N-unbounded-retention/D14/retention/enumerate.py",
+    "dev/audit/rounds/round11/sweep/N-unbounded-retention/D14/retention/probe_price_days.py",
+    "dev/audit/rounds/round11/sweep/N-unbounded-retention/D14/retention/seams.txt",
+    "dev/audit/rounds/round11/sweep/N-unbounded-retention/REPORT.json",
+    "dev/audit/rounds/round11/sweep/N-unbounded-retention/sweep-N-unbounded-retention.json",
+    "dev/audit/rounds/round11/sweep/N-unbounded-retention/sweep-N-unbounded-retention.md",
+    "dev/audit/rounds/round11/sweep/N-unbudgeted-background",
+    "dev/audit/rounds/round11/sweep/N-unbudgeted-background/D14",
+    "dev/audit/rounds/round11/sweep/N-unbudgeted-background/D14/background",
+    "dev/audit/rounds/round11/sweep/N-unbudgeted-background/D14/background/clean_fixture",
+    "dev/audit/rounds/round11/sweep/N-unbudgeted-background/D14/background/clean_fixture/worker.py",
+    "dev/audit/rounds/round11/sweep/N-unbudgeted-background/D14/background/enumerate.py",
+    "dev/audit/rounds/round11/sweep/N-unbudgeted-background/D14/background/probe_burst.py",
+    "dev/audit/rounds/round11/sweep/N-unbudgeted-background/D14/background/seams.txt",
+    "dev/audit/rounds/round11/sweep/N-unbudgeted-background/D14/background/spc_out.txt",
+    "dev/audit/rounds/round11/sweep/N-unbudgeted-background/REPORT.json",
+    "dev/audit/rounds/round11/sweep/N-unbudgeted-background/sweep-N-unbudgeted-background.json",
+    "dev/audit/rounds/round11/sweep/N-unbudgeted-background/sweep-N-unbudgeted-background.md",
+    "dev/audit/rounds/round11/sweep/P1",
+    "dev/audit/rounds/round11/sweep/P1/D14",
+    "dev/audit/rounds/round11/sweep/P1/D14/sweep-P1",
+    "dev/audit/rounds/round11/sweep/P1/D14/sweep-P1/**",
+    "dev/audit/rounds/round11/sweep/P1/REPORT.json",
+    "dev/audit/rounds/round11/sweep/P1/sweep-P1.json",
+    "dev/audit/rounds/round11/sweep/P1/sweep-P1.md",
+    "dev/audit/rounds/round11/sweep/P10",
+    "dev/audit/rounds/round11/sweep/P10/D14",
+    "dev/audit/rounds/round11/sweep/P10/D14/sweep-P10",
+    "dev/audit/rounds/round11/sweep/P10/D14/sweep-P10/**",
+    "dev/audit/rounds/round11/sweep/P10/REPORT.json",
+    "dev/audit/rounds/round11/sweep/P10/sweep-P10.json",
+    "dev/audit/rounds/round11/sweep/P10/sweep-P10.md",
+    "dev/audit/rounds/round11/sweep/P11",
+    "dev/audit/rounds/round11/sweep/P11/D14",
+    "dev/audit/rounds/round11/sweep/P11/D14/sweep-P11",
+    "dev/audit/rounds/round11/sweep/P11/D14/sweep-P11/**",
+    "dev/audit/rounds/round11/sweep/P11/REPORT.json",
+    "dev/audit/rounds/round11/sweep/P11/sweep-P11.json",
+    "dev/audit/rounds/round11/sweep/P11/sweep-P11.md",
+    "dev/audit/rounds/round11/sweep/P3",
+    "dev/audit/rounds/round11/sweep/P3/D14",
+    "dev/audit/rounds/round11/sweep/P3/D14/sweep-P3",
+    "dev/audit/rounds/round11/sweep/P3/D14/sweep-P3/enumerate.py",
+    "dev/audit/rounds/round11/sweep/P3/D14/sweep-P3/fixture_clean",
+    "dev/audit/rounds/round11/sweep/P3/D14/sweep-P3/fixture_clean/**",
+    "dev/audit/rounds/round11/sweep/P3/D14/sweep-P3/probe_full_draw.py",
+    "dev/audit/rounds/round11/sweep/P3/D14/sweep-P3/seams.json",
+    "dev/audit/rounds/round11/sweep/P3/REPORT.json",
+    "dev/audit/rounds/round11/sweep/P3/sweep-P3.json",
+    "dev/audit/rounds/round11/sweep/P3/sweep-P3.md",
+    "dev/audit/rounds/round11/sweep/P4",
+    "dev/audit/rounds/round11/sweep/P4/D14",
+    "dev/audit/rounds/round11/sweep/P4/D14/sweep-P4",
+    "dev/audit/rounds/round11/sweep/P4/D14/sweep-P4/**",
+    "dev/audit/rounds/round11/sweep/P4/REPORT.json",
+    "dev/audit/rounds/round11/sweep/P4/sweep-P4.json",
+    "dev/audit/rounds/round11/sweep/P4/sweep-P4.md",
+    "dev/audit/rounds/round11/sweep/P5",
+    "dev/audit/rounds/round11/sweep/P5/D14",
+    "dev/audit/rounds/round11/sweep/P5/D14/sweep-P5",
+    "dev/audit/rounds/round11/sweep/P5/D14/sweep-P5/**",
+    "dev/audit/rounds/round11/sweep/P5/REPORT.json",
+    "dev/audit/rounds/round11/sweep/P5/sweep-P5.json",
+    "dev/audit/rounds/round11/sweep/P5/sweep-P5.md",
+    "dev/audit/rounds/round11/wave-r11-groups.draft.json",
     "dev/audit/rounds/round3",
     "dev/audit/rounds/round3/D0",
     "dev/audit/rounds/round3/D0/arms_decomposition.py",
@@ -1672,6 +3825,22 @@
     "dev/audit/rounds/round4/D1/verify2_d1inst.py",
     "dev/audit/rounds/round4/D10",
     "dev/audit/rounds/round4/D10/**",
+    "dev/audit/rounds/round4/D10/coverage_measure.sh",
+    "dev/audit/rounds/round4/D10/d10_own_D10-01.py",
+    "dev/audit/rounds/round4/D10/d10_own_D10-01.sh",
+    "dev/audit/rounds/round4/D10/d10_own_D10-02.py",
+    "dev/audit/rounds/round4/D10/d10_own_D10-03.py",
+    "dev/audit/rounds/round4/D10/log_when_unavailable.py",
+    "dev/audit/rounds/round4/D10/mypy_arms.sh",
+    "dev/audit/rounds/round4/D10/qs_rules.out.txt",
+    "dev/audit/rounds/round4/D10/qs_rules.py",
+    "dev/audit/rounds/round4/D10/quality_scale.draft.yaml",
+    "dev/audit/rounds/round4/D10/reports",
+    "dev/audit/rounds/round4/D10/reports/FINDER.md",
+    "dev/audit/rounds/round4/D10/verify-0-1.md",
+    "dev/audit/rounds/round4/D10/verify-0-2.md",
+    "dev/audit/rounds/round4/D10/verify-0-3.md",
+    "dev/audit/rounds/round4/D10/verify3",
     "dev/audit/rounds/round4/D10/verify3/**",
     "dev/audit/rounds/round4/D11",
     "dev/audit/rounds/round4/D11/d11_own_D11-01.py",
@@ -1934,6 +4103,9 @@
     "dev/audit/rounds/round5",
     "dev/audit/rounds/round5-fix",
     "dev/audit/rounds/round5-fix/**",
+    "dev/audit/rounds/round5-fix/R5-D7",
+    "dev/audit/rounds/round5-fix/R5-D7/learner_guard_ends.py",
+    "dev/audit/rounds/round5-fix/R5-INST-01",
     "dev/audit/rounds/round5-fix/R5-INST-01/**",
     "dev/audit/rounds/round5/D0",
     "dev/audit/rounds/round5/D0/seat-a",
@@ -1977,6 +4149,9 @@
     "dev/audit/rounds/round5/D4/seat-a/sweep.mjs",
     "dev/audit/rounds/round5/D7",
     "dev/audit/rounds/round5/D7/**",
+    "dev/audit/rounds/round5/D7/seat-a",
+    "dev/audit/rounds/round5/D7/seat-a/sysid_step_bias.py",
+    "dev/audit/rounds/round5/D7/seat-b",
     "dev/audit/rounds/round5/D7/seat-b/**",
     "dev/audit/rounds/round5/D8",
     "dev/audit/rounds/round5/D8/seat-b",
@@ -2452,6 +4627,11 @@
     "dev/audit/waves/w5-g5-195-coverage/coverage/scripts.tsv",
     "dev/audit/waves/w5-g5-195-coverage/coverage_suite.sh",
     "dev/audit/waves/w5-g5-195-coverage/mutation_probe.py",
+    "dev/audit/yardstick",
+    "dev/audit/yardstick/round10",
+    "dev/audit/yardstick/round10/OBJECTIVE.json",
+    "dev/audit/yardstick/round11",
+    "dev/audit/yardstick/round11/EVALUATION.json",
     "dev/governance",
     "dev/governance/config",
     "dev/governance/config/**",
@@ -2459,12 +4639,34 @@
     "dev/governance/decisions/**",
     "dev/governance/dimensions",
     "dev/governance/dimensions/**",
+    "dev/governance/dimensions/D0.md",
+    "dev/governance/dimensions/D1.md",
+    "dev/governance/dimensions/D10.md",
+    "dev/governance/dimensions/D11.md",
+    "dev/governance/dimensions/D12.md",
+    "dev/governance/dimensions/D13.md",
+    "dev/governance/dimensions/D14.md",
+    "dev/governance/dimensions/D15.md",
+    "dev/governance/dimensions/D16.md",
+    "dev/governance/dimensions/D17.md",
+    "dev/governance/dimensions/D2.md",
+    "dev/governance/dimensions/D3.md",
+    "dev/governance/dimensions/D4.md",
+    "dev/governance/dimensions/D5.md",
+    "dev/governance/dimensions/D6.md",
+    "dev/governance/dimensions/D7.md",
+    "dev/governance/dimensions/D8.md",
+    "dev/governance/dimensions/D9.md",
+    "dev/governance/dimensions/DX0.md",
+    "dev/governance/dimensions/criteria",
+    "dev/governance/dimensions/criteria/**",
     "dev/governance/roles",
     "dev/governance/roles/**",
     "dev/governance/rules",
     "dev/governance/rules/**",
     "dev/programme",
     "dev/programme/HANDOVER.md",
+    "dev/programme/RULINGS.md",
     "dev/programme/carries",
     "dev/programme/carries/**",
     "dev/programme/delivery",
@@ -2477,12 +4679,17 @@
     "dev/programme/round10",
     "dev/programme/round10/rechain",
     "dev/programme/round10/rechain/**",
+    "dev/programme/round10/state",
+    "dev/programme/round10/state/**",
+    "dev/programme/round11",
+    "dev/programme/round11/phases.json",
     "dev/programme/round9",
     "dev/programme/round9/state",
     "dev/programme/round9/state/**",
     "dev/programme/triage",
     "dev/programme/triage/**",
     "docs",
+    "docs/CONTRIBUTING.md",
     "docs/architecture.md",
     "docs/automations.md",
     "docs/configuration.md",
@@ -2496,7 +4703,10 @@
     "docs/design/2026-09-05-wood-furnace-economics/**",
     "docs/design/2026-11-10-duty-switch-restart-learning",
     "docs/design/2026-11-10-duty-switch-restart-learning/design.md",
+    "docs/design/2026-11-12-honest-starts-and-runs",
+    "docs/design/2026-11-12-honest-starts-and-runs/design.md",
     "docs/ecl110.md",
+    "docs/heat-curve.md",
     "docs/how-it-works.md",
     "docs/img",
     "docs/img/brand",
@@ -2544,13 +4754,17 @@
     "tools/audit/archscore/weights.sha256",
     "tools/audit/carry_audit.py",
     "tools/audit/check_scopes.py",
+    "tools/audit/enumerate.py",
     "tools/audit/fold_ledger.py",
     "tools/audit/judge_batch.py",
+    "tools/audit/leak_detectors.py",
     "tools/audit/machinery_ratchet.py",
     "tools/audit/merge_fastpath.py",
     "tools/audit/merge_throughput.py",
     "tools/audit/prepare_baseline.sh",
+    "tools/audit/product_reads.py",
     "tools/audit/prose_counts_census.py",
+    "tools/audit/regret_oracle.py",
     "tools/audit/repo_root.mjs",
     "tools/audit/repo_root.py",
     "tools/audit/repo_root.sh",
@@ -2560,6 +4774,7 @@
     "tools/audit/seat",
     "tools/audit/seat/INSTRUMENTS.md",
     "tools/audit/seat/a1_dispatch_arms.sh",
+    "tools/audit/seat/ancestry_calls.sh",
     "tools/audit/seat/autofix_statuses.sh",
     "tools/audit/seat/bare_array.py",
     "tools/audit/seat/beat_jobs.py",
@@ -2581,22 +4796,31 @@
     "tools/audit/seat/carry_fold.py",
     "tools/audit/seat/ci-watch.sh",
     "tools/audit/seat/ci_critpath.py",
+    "tools/audit/seat/ci_pause.py",
     "tools/audit/seat/ci_predict_replay.sh",
+    "tools/audit/seat/ci_priority.py",
     "tools/audit/seat/ci_probe.py",
+    "tools/audit/seat/ci_rerun.py",
+    "tools/audit/seat/ci_supersede.sh",
     "tools/audit/seat/closeout.py",
     "tools/audit/seat/cloud-setup.sh",
     "tools/audit/seat/cloud_dispatch.py",
     "tools/audit/seat/cloud_relay.sh",
     "tools/audit/seat/codeql-triage-poll.sh",
+    "tools/audit/seat/corpus_mirror.py",
     "tools/audit/seat/daemonize.py",
     "tools/audit/seat/delivery_row.sh",
     "tools/audit/seat/failure_logs.sh",
     "tools/audit/seat/features_block.py",
+    "tools/audit/seat/finder_overlap.py",
     "tools/audit/seat/fixtures",
     "tools/audit/seat/fixtures/beat_jobs",
     "tools/audit/seat/fixtures/beat_jobs/**",
     "tools/audit/seat/fixtures/ci_critpath",
     "tools/audit/seat/fixtures/ci_critpath/**",
+    "tools/audit/seat/fixtures/ci_rerun",
+    "tools/audit/seat/fixtures/ci_rerun/pr3836",
+    "tools/audit/seat/fixtures/ci_rerun/pr3836/**",
     "tools/audit/seat/flow_metrics.py",
     "tools/audit/seat/gantt_drift.py",
     "tools/audit/seat/gh_calls.py",
@@ -2604,6 +4828,7 @@
     "tools/audit/seat/gh_read_run.py",
     "tools/audit/seat/handoff_push.sh",
     "tools/audit/seat/handover_prompt.py",
+    "tools/audit/seat/head_ready.py",
     "tools/audit/seat/heartbeat.sh",
     "tools/audit/seat/hooks",
     "tools/audit/seat/hooks/**",
@@ -2611,6 +4836,7 @@
     "tools/audit/seat/instruments",
     "tools/audit/seat/instruments/**",
     "tools/audit/seat/ledger.py",
+    "tools/audit/seat/loop_ledger.py",
     "tools/audit/seat/merge_pr.sh",
     "tools/audit/seat/merge_train.py",
     "tools/audit/seat/moved_paths.py",
@@ -2623,10 +4849,14 @@
     "tools/audit/seat/outside_intake.py",
     "tools/audit/seat/outside_intake_selftest.py",
     "tools/audit/seat/owed_unactioned.py",
+    "tools/audit/seat/owed_watch.py",
+    "tools/audit/seat/owner_only.py",
     "tools/audit/seat/plan_audit.py",
     "tools/audit/seat/plan_page.py",
+    "tools/audit/seat/plan_phases.py",
     "tools/audit/seat/plan_public.py",
     "tools/audit/seat/plan_table.py",
+    "tools/audit/seat/plant_recall.py",
     "tools/audit/seat/policy_reread_check.py",
     "tools/audit/seat/postmerge.py",
     "tools/audit/seat/pr_args.sh",
@@ -2659,12 +4889,19 @@
     "tools/audit/seat/roster_lib.py",
     "tools/audit/seat/roster_queue.py",
     "tools/audit/seat/roster_sync.py",
+    "tools/audit/seat/round_metrics.py",
+    "tools/audit/seat/round_metrics_selftest.py",
     "tools/audit/seat/row_position.py",
     "tools/audit/seat/run_twins.py",
     "tools/audit/seat/scorecard.py",
     "tools/audit/seat/scorecard_selftest.py",
+    "tools/audit/seat/seat_gen.py",
+    "tools/audit/seat/seat_gen_selftest.py",
     "tools/audit/seat/seat_venv.sh",
+    "tools/audit/seat/selftest_absorb.py",
     "tools/audit/seat/selftest_wiring.py",
+    "tools/audit/seat/session_yield.py",
+    "tools/audit/seat/shell_hazard.py",
     "tools/audit/seat/shims",
     "tools/audit/seat/shims/**",
     "tools/audit/seat/state_docs.py",
@@ -2676,22 +4913,45 @@
     "tools/audit/seat/sweep_template.md",
     "tools/audit/seat/tick_loop.sh",
     "tools/audit/seat/tmp_paths.py",
+    "tools/audit/seat/token_ledger.py",
+    "tools/audit/seat/toolchain.py",
+    "tools/audit/seat/toolchain_selftest.py",
     "tools/audit/seat/topic_grammar.py",
     "tools/audit/seat/train.sh",
+    "tools/audit/seat/unread.py",
     "tools/audit/seat/update_pr.sh",
     "tools/audit/seat/verdict_audit.py",
     "tools/audit/seat/verify_eight.py",
     "tools/audit/seat/wt_sync.sh",
+    "tools/audit/text_ledger.py",
     "tools/audit/worktree_gc.sh",
     "tools/ci",
     "tools/ci/**",
+    "tools/ci/alert_list.py",
+    "tools/ci/alert_list_mutants.sh",
+    "tools/ci/codescan_wait.py",
+    "tools/ci/fixtures",
+    "tools/ci/fixtures/gate_busy_defer_runs.json",
+    "tools/ci/fixtures/gate_requeued_needs_runs.json",
+    "tools/ci/fixtures/ruleset",
     "tools/ci/fixtures/ruleset/**",
+    "tools/ci/gate.py",
+    "tools/ci/ghapi.py",
+    "tools/ci/prelude.py",
+    "tools/ci/ruleset_cutover.py",
+    "tools/ci/selftest_closures.json",
+    "tools/ci/selftest_scope.py",
+    "tools/ci/selftest_scope_mutants.sh",
+    "tools/ci/selftest_step.sh",
+    "tools/ci/shards.py",
+    "tools/ci/sweep.py",
+    "tools/ci/sweep_selftest.py",
     "tools/coverage",
     "tools/coverage/**",
     "tools/devices",
     "tools/devices/**",
     "tools/merge",
-    "tools/merge/ledger_merge.py",
+    "tools/merge/**",
     "tools/plan",
     "tools/plan/**",
     "tools/policy",
@@ -2743,6 +5003,9 @@
     "tools/policy/fixtures/policy-rot/prepr/good-claude-ai.md",
     "tools/policy/fixtures/policy-rot/prepr/good-none.md",
     "tools/policy/fixtures/policy-rot/prepr/good.md",
+    "tools/policy/fixtures/policy-rot/prepr/licence-missing.md",
+    "tools/policy/fixtures/policy-rot/prepr/licence-no-third-party.md",
+    "tools/policy/fixtures/policy-rot/prepr/licence-unticked.md",
     "tools/policy/fixtures/policy-rot/prepr/missing-section.md",
     "tools/policy/fixtures/policy-rot/prepr/mutation-answered.md",
     "tools/policy/fixtures/policy-rot/prepr/needs-approval.md",
@@ -2777,6 +5040,8 @@
     "tools/policy/fixtures/wave-1b-931dffe.json",
     "tools/policy/fragments_sync.mjs",
     "tools/policy/friction_issues.mjs",
+    "tools/policy/inherited_reds.json",
+    "tools/policy/legacy_control_files.json",
     "tools/policy/policy_lint.mjs",
     "tools/policy/policy_lint_envmatrix.mjs",
     "tools/policy/policy_lint_mutants.mjs",
@@ -10178,6 +12443,7 @@
     "tools/audit/seat/merge_train.py",
     "tools/audit/seat/proof_watch.py",
     "tools/audit/seat/ref_privacy.py",
+    "tools/audit/seat/review_carry.py",
     "tools/audit/seat/review_packet.py",
     "tools/audit/seat/roster_lib.py",
     "tools/audit/seat/topic_grammar.py",

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
