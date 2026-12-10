# Review packet #4233
head: 1becd12853fab29a3861abaa8b0d94a049e9e6c0
base: 3fe682eb283976047bcb9c9900f2a87886bb389a

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: pending
cancel-superseded id=149524766894 queued
prelude id=149524766035 queued

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4233's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
unverified python3 -c
             python3 runs an inline script rather than a file
  ok         python3 tests/mutation_table.py --pin-killed --base origin/main
             `tests/mutation_table.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff a5dbe3d3a034ea81adbedcbfd967bed407465dd1
             `tools/audit/archscore/score.py` is in the tree at this head
  ok         GOLDEN_MODE=drift GOLDEN_REF=a5dbe3d3a034ea81adbedcbfd967bed407465dd1 python3 tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/config_flow_steps.py
             `tools/audit/seat/cloud-setup.sh` is in the tree at this head

FIGURES: 5 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/@module.BOOLOP.b667e3db.json b/tests/mutation_ledger/killed_by/config_flow.py/@module.BOOLOP.b667e3db.json
new file mode 100644
index 0000000000..a89b98d106
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/@module.BOOLOP.b667e3db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:<module> BOOLOP b667e3db",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if fallback is not _STORED and key not in _ABSENT_IS_NOT_DEFAULT",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for BOOLOP (`if fallback is not _STORED or key not in _ABSENT_IS_NOT_DEFAULT`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._async_save_reconfigure.GUARD_OFF.ea9339f0.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._async_save_reconfigure.GUARD_OFF.ea9339f0.json
new file mode 100644
index 0000000000..bc5f334793
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._async_save_reconfigure.GUARD_OFF.ea9339f0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow._async_save_reconfigure GUARD_OFF ea9339f0",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            if key in user_input:",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._entry_from_context.GUARD_OFF.3978d04b.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._entry_from_context.GUARD_OFF.3978d04b.json
new file mode 100644
index 0000000000..89c04c5b09
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._entry_from_context.GUARD_OFF.3978d04b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow._entry_from_context GUARD_OFF 3978d04b",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            if entry.entry_id == entry_id:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`if False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._entry_from_context.RETURN_DEL.96b49b32.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._entry_from_context.RETURN_DEL.96b49b32.json
new file mode 100644
index 0000000000..d378ca32cf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._entry_from_context.RETURN_DEL.96b49b32.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow._entry_from_context RETURN_DEL 96b49b32",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        return entries[0] if entries else None",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills RETURN_DEL (`pass`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_get_options_flow.RETURN_DEL.cadb5e46.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_get_options_flow.RETURN_DEL.cadb5e46.json
new file mode 100644
index 0000000000..436a87cd3c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_get_options_flow.RETURN_DEL.cadb5e46.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_get_options_flow RETURN_DEL cadb5e46",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        return HeatPumpOptimizerOptionsFlow(config_entry)",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_device_prefill.GUARD_OFF.cd75ae1c.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_device_prefill.GUARD_OFF.cd75ae1c.json
new file mode 100644
index 0000000000..192fe83dd9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_device_prefill.GUARD_OFF.cd75ae1c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_device_prefill GUARD_OFF cd75ae1c",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if errors:",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_dhw.GUARD_OFF.b75e92ec.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_dhw.GUARD_OFF.b75e92ec.json
new file mode 100644
index 0000000000..9feb0c54b7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_dhw.GUARD_OFF.b75e92ec.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_dhw GUARD_OFF b75e92ec",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if user_input is not None:",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_reauth_confirm.GUARD_OFF.ed62e636.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_reauth_confirm.GUARD_OFF.ed62e636.json
new file mode 100644
index 0000000000..1357bcec7b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_reauth_confirm.GUARD_OFF.ed62e636.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_reauth_confirm GUARD_OFF ed62e636",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            if verdict == \"ok\":",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.3a5c75bf.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.3a5c75bf.json
new file mode 100644
index 0000000000..fdf1f117bb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.3a5c75bf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_user GUARD_OFF 3a5c75bf",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "                if not user_input.get(CONF_PRICE_ENTITY):",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.4c8a7930.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.4c8a7930.json
new file mode 100644
index 0000000000..e3db63cd32
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.4c8a7930.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_user GUARD_OFF 4c8a7930",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            if source == PRICE_SOURCE_ENTITY:",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.760201a6.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.760201a6.json
new file mode 100644
index 0000000000..16a3a38fca
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.760201a6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_user GUARD_OFF 760201a6",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "                    if verdict == \"invalid_auth\":",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_zones.RETURN_DEL.9019b387.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_zones.RETURN_DEL.9019b387.json
new file mode 100644
index 0000000000..d81b580295
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_zones.RETURN_DEL.9019b387.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_zones RETURN_DEL 9019b387",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            return await self.async_step_dhw()",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_wood_flag.GUARD_OFF.6cb8c31e.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_wood_flag.GUARD_OFF.6cb8c31e.json
new file mode 100644
index 0000000000..05b42b85b1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_wood_flag.GUARD_OFF.6cb8c31e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._building_wood_flag GUARD_OFF 6cb8c31e",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if wood_furnace_on(merged):",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`if False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_wood_flag.GUARD_OFF.b44e795b.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_wood_flag.GUARD_OFF.b44e795b.json
new file mode 100644
index 0000000000..89f78b63ab
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_wood_flag.GUARD_OFF.b44e795b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._building_wood_flag GUARD_OFF b44e795b",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        elif CONF_WOOD_FURNACE_ENABLED in cleaned:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`elif False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_clear_absent.RETURN_DEL.0ff10d02.json b/tests/mutation_ledger/killed_by/config_flow.py/_clear_absent.RETURN_DEL.0ff10d02.json
new file mode 100644
index 0000000000..d25930efea
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_clear_absent.RETURN_DEL.0ff10d02.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_clear_absent RETURN_DEL 0ff10d02",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return cleaned",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_dhw_legionella_warning.GUARD_OFF.9930e3d0.json b/tests/mutation_ledger/killed_by/config_flow.py/_dhw_legionella_warning.GUARD_OFF.9930e3d0.json
new file mode 100644
index 0000000000..f3b0fbe24d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_dhw_legionella_warning.GUARD_OFF.9930e3d0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_dhw_legionella_warning GUARD_OFF 9930e3d0",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if not bool(enabled):",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`if False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_display_names.BOOLOP.369b210b.json b/tests/mutation_ledger/killed_by/config_flow.py/_display_names.BOOLOP.369b210b.json
new file mode 100644
index 0000000000..de7b4585c3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_display_names.BOOLOP.369b210b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_display_names BOOLOP 369b210b",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if friendly and friendly != record.entity_id:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills BOOLOP (`if friendly or friendly != record.entity_id:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.RETURN_DEL.384ba4e5.json b/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.RETURN_DEL.384ba4e5.json
new file mode 100644
index 0000000000..9411bbca3c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.RETURN_DEL.384ba4e5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_field_marker RETURN_DEL 384ba4e5",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return (vol.Required if row.required else vol.Optional)(row.key, default=value)",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_fit_stored_values.GUARD_OFF.967343aa.json b/tests/mutation_ledger/killed_by/config_flow.py/_fit_stored_values.GUARD_OFF.967343aa.json
new file mode 100644
index 0000000000..e41d91d8ff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_fit_stored_values.GUARD_OFF.967343aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_fit_stored_values GUARD_OFF 967343aa",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if not widened:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`if False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_fit_stored_values.RETURN_DEL.600644b0.json b/tests/mutation_ledger/killed_by/config_flow.py/_fit_stored_values.RETURN_DEL.600644b0.json
new file mode 100644
index 0000000000..23ed51c0df
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_fit_stored_values.RETURN_DEL.600644b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_fit_stored_values RETURN_DEL 600644b0",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return vol.Schema(fitted), widened",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_house_power_candidates.GUARD_OFF.9ebc2cb3.json b/tests/mutation_ledger/killed_by/config_flow.py/_house_power_candidates.GUARD_OFF.9ebc2cb3.json
new file mode 100644
index 0000000000..5b817e7ad5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_house_power_candidates.GUARD_OFF.9ebc2cb3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_house_power_candidates GUARD_OFF 9ebc2cb3",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if state is None:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`if False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_prefill_fits.CMP_BOUND.4f9bb701.json b/tests/mutation_ledger/killed_by/config_flow.py/_prefill_fits.CMP_BOUND.4f9bb701.json
new file mode 100644
index 0000000000..be50c51b1a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_prefill_fits.CMP_BOUND.4f9bb701.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_prefill_fits CMP_BOUND 4f9bb701",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return bool(widget.config[\"min\"] <= value <= widget.config[\"max\"])",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills CMP_BOUND (`return bool(widget.config[\"min\"] < value <= widget.config[\"max\"])`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_prefilled_values.BOOLOP.5cbfba7a.json b/tests/mutation_ledger/killed_by/config_flow.py/_prefilled_values.BOOLOP.5cbfba7a.json
new file mode 100644
index 0000000000..b80fbd8e9b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_prefilled_values.BOOLOP.5cbfba7a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_prefilled_values BOOLOP 5cbfba7a",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if isinstance(description, dict) and \"suggested_value\" in description:",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for BOOLOP (`if isinstance(description, dict) or \"suggested_value\" in description:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_records_by_device.RETURN_DEL.a84b352f.json b/tests/mutation_ledger/killed_by/config_flow.py/_records_by_device.RETURN_DEL.a84b352f.json
new file mode 100644
index 0000000000..14dd80b2ad
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_records_by_device.RETURN_DEL.a84b352f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_records_by_device RETURN_DEL a84b352f",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return grouped",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.BOOLOP.8bcd0660.json b/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.BOOLOP.8bcd0660.json
new file mode 100644
index 0000000000..fae038cbf6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.BOOLOP.8bcd0660.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_same_setting BOOLOP 8bcd0660",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if isinstance(stored, str) and isinstance(posted, (int, float)):",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills BOOLOP (`if isinstance(stored, str) or isinstance(posted, (int, float)):`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.BOOLOP.b6c2a0a2.json b/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.BOOLOP.b6c2a0a2.json
new file mode 100644
index 0000000000..0b598d51cd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.BOOLOP.b6c2a0a2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_same_setting BOOLOP b6c2a0a2",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if isinstance(posted, str) and isinstance(stored, (int, float)):",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills BOOLOP (`if isinstance(posted, str) or isinstance(stored, (int, float)):`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.RETURN_DEL.4b4b35b0.json b/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.RETURN_DEL.4b4b35b0.json
new file mode 100644
index 0000000000..fd5176a985
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.RETURN_DEL.4b4b35b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_same_setting RETURN_DEL 4b4b35b0",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return False",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills RETURN_DEL (`pass`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.BOOLOP.26d4c6be.json b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.BOOLOP.26d4c6be.json
new file mode 100644
index 0000000000..dc15a9c0ee
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.BOOLOP.26d4c6be.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit BOOLOP 26d4c6be",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if low is None and high is None:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills BOOLOP (`if low is None or high is None:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.CMP_BOUND.23bef3e8.json b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.CMP_BOUND.23bef3e8.json
new file mode 100644
index 0000000000..2c762a82b0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.CMP_BOUND.23bef3e8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit CMP_BOUND 23bef3e8",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if fitted_high is not None and number_value > fitted_high:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills CMP_BOUND (`if fitted_high is not None and number_value >= fitted_high:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.CMP_BOUND.994e9389.json b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.CMP_BOUND.994e9389.json
new file mode 100644
index 0000000000..3eebba5944
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.CMP_BOUND.994e9389.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit CMP_BOUND 994e9389",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if fitted_low is not None and number_value < fitted_low:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills CMP_BOUND (`if fitted_low is not None and number_value <= fitted_low:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.GUARD_OFF.26d4c6be.json b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.GUARD_OFF.26d4c6be.json
new file mode 100644
index 0000000000..2ce56924a7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.GUARD_OFF.26d4c6be.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit GUARD_OFF 26d4c6be",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if low is None and high is None:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`if False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/validate_tibber_token.RETURN_DEL.9a821185.json b/tests/mutation_ledger/killed_by/config_flow.py/validate_tibber_token.RETURN_DEL.9a821185.json
new file mode 100644
index 0000000000..508a0a2ed2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/validate_tibber_token.RETURN_DEL.9a821185.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:validate_tibber_token RETURN_DEL 9a821185",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "                return \"ok\" if \"errors\" not in data else \"invalid_auth\"",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/validate_tibber_token.RETURN_DEL.ccab1713.json b/tests/mutation_ledger/killed_by/config_flow.py/validate_tibber_token.RETURN_DEL.ccab1713.json
new file mode 100644
index 0000000000..f2ae9a7cbd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/validate_tibber_token.RETURN_DEL.ccab1713.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:validate_tibber_token RETURN_DEL ccab1713",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            return \"cannot_connect\"",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills RETURN_DEL (`pass`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index de18a99f5a..1af9902552 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -3417,11 +3417,6 @@ class HeatPumpOptimizerOptionsFlow(_StoredValuesAlwaysFit, config_entries.Option
     _OPTIONAL_ENTITY_KEYS = tuple(
         dict.fromkeys(row.key for row in _OPTION_FIELDS if row.default is _STORED)
     )
-    _ENTITIES_PUMP_KEYS = tuple(
-        row.key
-        for row in _OPTION_FIELDS
-        if row.step == "entities_pump" and row.default is _STORED
-    )
 
     _ADVANCED_LABEL = "Advanced settings"
 
diff --git a/dev/programme/delivery/4233.md b/dev/programme/delivery/4233.md
new file mode 100644
index 0000000000..98e9d7b5e3
--- /dev/null
+++ b/dev/programme/delivery/4233.md
@@ -0,0 +1 @@
+- [#4233](https://github.com/tvofi/heatpump_optimizer/pull/4233) — **open**, R11-MUTPIN-config-flow: mutation test debt for config_flow.py (R11-MUTPIN-config-flow)
diff --git a/tests/config_flow_steps.py b/tests/config_flow_steps.py
index 3b302734ae..331212f5b4 100644
--- a/tests/config_flow_steps.py
+++ b/tests/config_flow_steps.py
@@ -9106,6 +9106,139 @@ def stored_options_of_the_wrong_type() -> None:
             ceiling_kw(2.0) == 3.5, f"{ceiling_kw(2.0)!r}")
 
 
+class _RacingStates:
+    """A state machine whose key list still names an entity that is gone."""
+
+    def __init__(self, states):
+        self._states = states
+
+    def keys(self):
+        return ["sensor.removed_meanwhile", *self._states]
+
+    def get(self, entity_id):
+        return self._states.get(entity_id)
+
+
+async def helper_boundaries():
+    """The edge each config_flow helper decides, pinned at the edge itself.
+
+    Each check sits on an input where the helper's own predicate alone
+    separates two answers, with a control beside it.
+    """
+    R.section("config_flow helpers: the boundary each one decides")
+    from heatpump_optimizer import device_prefill
+
+    # A Tibber answer that is neither 200 nor 401/403 is a connectivity
+    # answer: the user must not be sent to retype a correct token.
+    real = install_session(config_flow, FakeSession([(503, None)]))
+    try:
+        verdict = await config_flow.validate_tibber_token(FakeHass(), "tok")
+    finally:
+        config_flow.async_get_clientsession = real
+    check("_helpers", "error", "a Tibber 503 reads as cannot_connect, not as a bad token",
+          verdict == "cannot_connect", repr(verdict))
+
+    # Half-bounded number fields still widen on the bound they have.
+    box = selector.NumberSelectorMode.BOX
+    min_only = selector.NumberSelector(selector.NumberSelectorConfig(min=0, step=1, mode=box))
+    max_only = selector.NumberSelector(selector.NumberSelectorConfig(max=10, step=1, mode=box))
+    low = config_flow._widen_to_fit(min_only, [-5])
+    high = config_flow._widen_to_fit(max_only, [25])
+    check("_helpers", "happy", "a min-only field widens its min to a stored -5",
+          low is not None and low.config["min"] <= -5, repr(low and low.config))
+    check("_helpers", "happy", "a max-only field widens its max to a stored 25",
+          high is not None and high.config["max"] >= 25, repr(high and high.config))
+    # An unbounded field returns before converting any value: this stored
+    # integer overflows float(), so converting it would raise.
+    unbounded = selector.NumberSelector(selector.NumberSelectorConfig(mode=box))
+    try:
+        outcome = repr(config_flow._widen_to_fit(unbounded, [10**400]))
+    except OverflowError as err:
+        outcome = f"OverflowError: {err}"
+    check("_helpers", "error", "an unbounded field never converts a stored value",
+          outcome == "None", outcome)
+
+    # A value exactly on one bound leaves that bound as declared, type
+    # included, while the other bound widens: the golden fingerprint
+    # records the config verbatim, so 0 turning into 0.0 is a change.
+    bounded = selector.NumberSelector(selector.NumberSelectorConfig(min=0, max=10, step=1, mode=box))
+    on_min = config_flow._widen_to_fit(bounded, [0, 20]).config
+    on_max = config_flow._widen_to_fit(bounded, [-5, 10]).config
+    check("_helpers", "error", "a stored value on a bound leaves that bound exactly as declared",
+          repr(on_min["min"]) == "0" and repr(on_max["max"]) == "10", f"{on_min} {on_max}")
+
+    # A page with nothing to widen keeps the very schema object it declared.
+    untouched = vol.Schema({vol.Optional("n", default=5): bounded})
+    fitted, widened = config_flow._fit_stored_values(untouched)
+    check("_helpers", "happy", "an in-range page keeps its own schema object",
+          fitted is untouched and widened == [], f"same={fitted is untouched} widened={widened}")
+
+    # A disinfection cycle that is switched off warns about nothing, even
+    # when its temperature sits above the charge limit.
+    temps = {const.CONF_DHW_SETPOINT: 52, const.CONF_DHW_LEGIONELLA_TEMP: 60}
+    off = config_flow._dhw_legionella_warning({**temps, const.CONF_DHW_LEGIONELLA_ENABLED: False}, {})
+    on = config_flow._dhw_legionella_warning({**temps, const.CONF_DHW_LEGIONELLA_ENABLED: True}, {})
+    check("_helpers", "error", "a disabled legionella cycle above the limit gives no warning",
+          off is None and on is not None, f"off={off!r} on={on!r}")
+
+    # An id the state machine lists but no longer holds is not a candidate.
+    racing = FakeHass()
+    racing.states = _RacingStates({"sensor.house_power": FakeState("120", attributes={"friendly_name": "House"})})
+    ids = [c["entity_id"] for c in config_flow._house_power_candidates(racing)]
+    check("_helpers", "error", "a listed entity with no state is not a house-power candidate",
+          ids == ["sensor.house_power"], repr(ids))
+
+    # A suggestion exactly on its field's bound fits the field.
+    widget = config_flow._prefill_row(const.CONF_DHW_MIN_TEMP).widget
+    lo, hi = widget.config["min"], widget.config["max"]
+    fits = [config_flow._prefill_fits(const.CONF_DHW_MIN_TEMP, v) for v in (lo - 1, lo, hi, hi + 1)]
+    check("_helpers", "error", "a prefill on its field's min or max fits; one past either does not",
+          fits == [False, True, True, False], f"{lo}-1,{lo},{hi},{hi}+1 -> {fits}")
+
+    # A record with no name of its own, or only its id for a name, is
+    # absent from the map, so the page prints the bare id once.
+    hass = FakeHass({"sensor.named": FakeState("1", attributes={"friendly_name": "Flow temperature"})})
+    records = [
+        device_prefill.EntityRecord(platform="p", unique_id="a", entity_id="sensor.named"),
+        device_prefill.EntityRecord(platform="p", unique_id="b", entity_id="sensor.bare"),
+        device_prefill.EntityRecord(platform="p", unique_id="c", entity_id="sensor.echo",
+                                    original_name="sensor.echo"),
+    ]
+    names = config_flow._display_names(hass, records)
+    check("_helpers", "error", "only a real friendly name enters the display map",
+          names == {"sensor.named": "Flow temperature"}, repr(names))
+
+    # A number posted over a number of the other type is a change unless
+    # the two are equal: int(1.5) == 1 must not read as "only its type".
+    same = [config_flow._same_setting(s, p) for s, p in ((1.5, 1), (1, 1.5), (1, 1.0), (None, "sensor.x"))]
+    check("_helpers", "error", "1.5 vs 1 differ both ways, 1 vs 1.0 is the same, the miss is False",
+          same[:3] == [False, False, True] and same[3] is False, repr(same))
+
+    # A sourced flow changes the entry its context names, not the first
+    # one; with no id to go by, the first entry is the fallback.
+    hass = FakeHass()
+    first, second = FakeEntry(entry_id="first"), FakeEntry(entry_id="second")
+    hass.config_entries.entries.extend([first, second])
+    flow = fresh_flow(hass)
+    flow.context = {"entry_id": "second"}
+    named = flow._entry_from_context()
+    flow.context = {}
+    unnamed = flow._entry_from_context()
+    check("_helpers", "error", "the context's entry id picks its entry; no id falls back to the first",
+          named is second and unnamed is first,
+          f"named={getattr(named, 'entry_id', named)} unnamed={getattr(unnamed, 'entry_id', unnamed)}")
+
+    # The building page's wood flag: a furnace on in the merged config is
+    # written as True even when this page did not post it; a posted falsy
+    # value that is not a bool is saved as the bool False.
+    wood = const.CONF_WOOD_FURNACE_ENABLED
+    flag = config_flow.HeatPumpOptimizerOptionsFlow._building_wood_flag
+    kept_on = flag({}, {wood: True})
+    cleared = flag({wood: None}, {wood: None})
+    check("_helpers", "error", "a furnace on stays True unposted; a posted None saves as False",
+          kept_on.get(wood) is True and cleared.get(wood) is False, f"on={kept_on} cleared={cleared}")
+
+
 async def main() -> int:
     if "--self-check" in sys.argv:
         return await self_check()
@@ -9162,6 +9295,7 @@ async def main() -> int:
     await options_room_list()
     await options_fault_text_list()
     stored_options_of_the_wrong_type()
+    await helper_boundaries()
 
     rendered, recovered = LEDGER.error_triples()
     residual = sorted(f"{k}/{s}/{c}" for k, s, c in rendered - recovered)
diff --git a/tests/entities.py b/tests/entities.py
index 0a8b780c5d..19a1bdccd4 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -8245,7 +8245,7 @@ for _key in _PUMP_PAGE_KEYS:
     )
     R.check(
         f"{_key} can be cleared again once set",
-        _key in options._ENTITIES_PUMP_KEYS,
+        config_flow._clear_absent({}, "entities_pump", {_key: "sensor.stored"}).get(_key, "kept") is None,
         "options merge over setup data, so an absent key restores the old value",
     )
 # The card-slot subset: these four have a row in ``topology._SLOTS``, so the
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/@module.BOOLOP.b667e3db.json b/tests/mutation_ledger/killed_by/config_flow.py/@module.BOOLOP.b667e3db.json
new file mode 100644
index 0000000000..a89b98d106
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/@module.BOOLOP.b667e3db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:<module> BOOLOP b667e3db",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if fallback is not _STORED and key not in _ABSENT_IS_NOT_DEFAULT",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for BOOLOP (`if fallback is not _STORED or key not in _ABSENT_IS_NOT_DEFAULT`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._async_save_reconfigure.GUARD_OFF.ea9339f0.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._async_save_reconfigure.GUARD_OFF.ea9339f0.json
new file mode 100644
index 0000000000..bc5f334793
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._async_save_reconfigure.GUARD_OFF.ea9339f0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow._async_save_reconfigure GUARD_OFF ea9339f0",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            if key in user_input:",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._entry_from_context.GUARD_OFF.3978d04b.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._entry_from_context.GUARD_OFF.3978d04b.json
new file mode 100644
index 0000000000..89c04c5b09
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._entry_from_context.GUARD_OFF.3978d04b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow._entry_from_context GUARD_OFF 3978d04b",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            if entry.entry_id == entry_id:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`if False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._entry_from_context.RETURN_DEL.96b49b32.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._entry_from_context.RETURN_DEL.96b49b32.json
new file mode 100644
index 0000000000..d378ca32cf
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow._entry_from_context.RETURN_DEL.96b49b32.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow._entry_from_context RETURN_DEL 96b49b32",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        return entries[0] if entries else None",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills RETURN_DEL (`pass`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_get_options_flow.RETURN_DEL.cadb5e46.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_get_options_flow.RETURN_DEL.cadb5e46.json
new file mode 100644
index 0000000000..436a87cd3c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_get_options_flow.RETURN_DEL.cadb5e46.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_get_options_flow RETURN_DEL cadb5e46",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        return HeatPumpOptimizerOptionsFlow(config_entry)",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_device_prefill.GUARD_OFF.cd75ae1c.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_device_prefill.GUARD_OFF.cd75ae1c.json
new file mode 100644
index 0000000000..192fe83dd9
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_device_prefill.GUARD_OFF.cd75ae1c.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_device_prefill GUARD_OFF cd75ae1c",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if errors:",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_dhw.GUARD_OFF.b75e92ec.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_dhw.GUARD_OFF.b75e92ec.json
new file mode 100644
index 0000000000..9feb0c54b7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_dhw.GUARD_OFF.b75e92ec.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_dhw GUARD_OFF b75e92ec",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if user_input is not None:",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_reauth_confirm.GUARD_OFF.ed62e636.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_reauth_confirm.GUARD_OFF.ed62e636.json
new file mode 100644
index 0000000000..1357bcec7b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_reauth_confirm.GUARD_OFF.ed62e636.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_reauth_confirm GUARD_OFF ed62e636",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            if verdict == \"ok\":",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.3a5c75bf.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.3a5c75bf.json
new file mode 100644
index 0000000000..fdf1f117bb
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.3a5c75bf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_user GUARD_OFF 3a5c75bf",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "                if not user_input.get(CONF_PRICE_ENTITY):",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.4c8a7930.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.4c8a7930.json
new file mode 100644
index 0000000000..e3db63cd32
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.4c8a7930.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_user GUARD_OFF 4c8a7930",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            if source == PRICE_SOURCE_ENTITY:",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.760201a6.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.760201a6.json
new file mode 100644
index 0000000000..16a3a38fca
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_user.GUARD_OFF.760201a6.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_user GUARD_OFF 760201a6",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "                    if verdict == \"invalid_auth\":",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for GUARD_OFF (`if False:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_zones.RETURN_DEL.9019b387.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_zones.RETURN_DEL.9019b387.json
new file mode 100644
index 0000000000..d81b580295
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerConfigFlow.async_step_zones.RETURN_DEL.9019b387.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerConfigFlow.async_step_zones RETURN_DEL 9019b387",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            return await self.async_step_dhw()",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_wood_flag.GUARD_OFF.6cb8c31e.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_wood_flag.GUARD_OFF.6cb8c31e.json
new file mode 100644
index 0000000000..05b42b85b1
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_wood_flag.GUARD_OFF.6cb8c31e.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._building_wood_flag GUARD_OFF 6cb8c31e",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if wood_furnace_on(merged):",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`if False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_wood_flag.GUARD_OFF.b44e795b.json b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_wood_flag.GUARD_OFF.b44e795b.json
new file mode 100644
index 0000000000..89f78b63ab
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/HeatPumpOptimizerOptionsFlow._building_wood_flag.GUARD_OFF.b44e795b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:HeatPumpOptimizerOptionsFlow._building_wood_flag GUARD_OFF b44e795b",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        elif CONF_WOOD_FURNACE_ENABLED in cleaned:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`elif False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_clear_absent.RETURN_DEL.0ff10d02.json b/tests/mutation_ledger/killed_by/config_flow.py/_clear_absent.RETURN_DEL.0ff10d02.json
new file mode 100644
index 0000000000..d25930efea
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_clear_absent.RETURN_DEL.0ff10d02.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_clear_absent RETURN_DEL 0ff10d02",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return cleaned",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_dhw_legionella_warning.GUARD_OFF.9930e3d0.json b/tests/mutation_ledger/killed_by/config_flow.py/_dhw_legionella_warning.GUARD_OFF.9930e3d0.json
new file mode 100644
index 0000000000..f3b0fbe24d
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_dhw_legionella_warning.GUARD_OFF.9930e3d0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_dhw_legionella_warning GUARD_OFF 9930e3d0",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if not bool(enabled):",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`if False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_display_names.BOOLOP.369b210b.json b/tests/mutation_ledger/killed_by/config_flow.py/_display_names.BOOLOP.369b210b.json
new file mode 100644
index 0000000000..de7b4585c3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_display_names.BOOLOP.369b210b.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_display_names BOOLOP 369b210b",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if friendly and friendly != record.entity_id:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills BOOLOP (`if friendly or friendly != record.entity_id:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.RETURN_DEL.384ba4e5.json b/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.RETURN_DEL.384ba4e5.json
new file mode 100644
index 0000000000..9411bbca3c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_field_marker.RETURN_DEL.384ba4e5.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_field_marker RETURN_DEL 384ba4e5",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return (vol.Required if row.required else vol.Optional)(row.key, default=value)",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_fit_stored_values.GUARD_OFF.967343aa.json b/tests/mutation_ledger/killed_by/config_flow.py/_fit_stored_values.GUARD_OFF.967343aa.json
new file mode 100644
index 0000000000..e41d91d8ff
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_fit_stored_values.GUARD_OFF.967343aa.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_fit_stored_values GUARD_OFF 967343aa",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if not widened:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`if False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_fit_stored_values.RETURN_DEL.600644b0.json b/tests/mutation_ledger/killed_by/config_flow.py/_fit_stored_values.RETURN_DEL.600644b0.json
new file mode 100644
index 0000000000..23ed51c0df
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_fit_stored_values.RETURN_DEL.600644b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_fit_stored_values RETURN_DEL 600644b0",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return vol.Schema(fitted), widened",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_house_power_candidates.GUARD_OFF.9ebc2cb3.json b/tests/mutation_ledger/killed_by/config_flow.py/_house_power_candidates.GUARD_OFF.9ebc2cb3.json
new file mode 100644
index 0000000000..5b817e7ad5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_house_power_candidates.GUARD_OFF.9ebc2cb3.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_house_power_candidates GUARD_OFF 9ebc2cb3",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if state is None:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`if False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_prefill_fits.CMP_BOUND.4f9bb701.json b/tests/mutation_ledger/killed_by/config_flow.py/_prefill_fits.CMP_BOUND.4f9bb701.json
new file mode 100644
index 0000000000..be50c51b1a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_prefill_fits.CMP_BOUND.4f9bb701.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_prefill_fits CMP_BOUND 4f9bb701",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return bool(widget.config[\"min\"] <= value <= widget.config[\"max\"])",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills CMP_BOUND (`return bool(widget.config[\"min\"] < value <= widget.config[\"max\"])`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_prefilled_values.BOOLOP.5cbfba7a.json b/tests/mutation_ledger/killed_by/config_flow.py/_prefilled_values.BOOLOP.5cbfba7a.json
new file mode 100644
index 0000000000..b80fbd8e9b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_prefilled_values.BOOLOP.5cbfba7a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_prefilled_values BOOLOP 5cbfba7a",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if isinstance(description, dict) and \"suggested_value\" in description:",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for BOOLOP (`if isinstance(description, dict) or \"suggested_value\" in description:`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_records_by_device.RETURN_DEL.a84b352f.json b/tests/mutation_ledger/killed_by/config_flow.py/_records_by_device.RETURN_DEL.a84b352f.json
new file mode 100644
index 0000000000..14dd80b2ad
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_records_by_device.RETURN_DEL.a84b352f.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_records_by_device RETURN_DEL a84b352f",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return grouped",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.BOOLOP.8bcd0660.json b/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.BOOLOP.8bcd0660.json
new file mode 100644
index 0000000000..fae038cbf6
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.BOOLOP.8bcd0660.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_same_setting BOOLOP 8bcd0660",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if isinstance(stored, str) and isinstance(posted, (int, float)):",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills BOOLOP (`if isinstance(stored, str) or isinstance(posted, (int, float)):`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.BOOLOP.b6c2a0a2.json b/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.BOOLOP.b6c2a0a2.json
new file mode 100644
index 0000000000..0b598d51cd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.BOOLOP.b6c2a0a2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_same_setting BOOLOP b6c2a0a2",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if isinstance(posted, str) and isinstance(stored, (int, float)):",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills BOOLOP (`if isinstance(posted, str) or isinstance(stored, (int, float)):`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.RETURN_DEL.4b4b35b0.json b/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.RETURN_DEL.4b4b35b0.json
new file mode 100644
index 0000000000..fd5176a985
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_same_setting.RETURN_DEL.4b4b35b0.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_same_setting RETURN_DEL 4b4b35b0",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    return False",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills RETURN_DEL (`pass`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.BOOLOP.26d4c6be.json b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.BOOLOP.26d4c6be.json
new file mode 100644
index 0000000000..dc15a9c0ee
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.BOOLOP.26d4c6be.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit BOOLOP 26d4c6be",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if low is None and high is None:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills BOOLOP (`if low is None or high is None:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.CMP_BOUND.23bef3e8.json b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.CMP_BOUND.23bef3e8.json
new file mode 100644
index 0000000000..2c762a82b0
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.CMP_BOUND.23bef3e8.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit CMP_BOUND 23bef3e8",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if fitted_high is not None and number_value > fitted_high:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills CMP_BOUND (`if fitted_high is not None and number_value >= fitted_high:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.CMP_BOUND.994e9389.json b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.CMP_BOUND.994e9389.json
new file mode 100644
index 0000000000..3eebba5944
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.CMP_BOUND.994e9389.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit CMP_BOUND 994e9389",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "        if fitted_low is not None and number_value < fitted_low:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills CMP_BOUND (`if fitted_low is not None and number_value <= fitted_low:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.GUARD_OFF.26d4c6be.json b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.GUARD_OFF.26d4c6be.json
new file mode 100644
index 0000000000..2ce56924a7
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/_widen_to_fit.GUARD_OFF.26d4c6be.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:_widen_to_fit GUARD_OFF 26d4c6be",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "    if low is None and high is None:",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills GUARD_OFF (`if False:`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/validate_tibber_token.RETURN_DEL.9a821185.json b/tests/mutation_ledger/killed_by/config_flow.py/validate_tibber_token.RETURN_DEL.9a821185.json
new file mode 100644
index 0000000000..508a0a2ed2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/validate_tibber_token.RETURN_DEL.9a821185.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:validate_tibber_token RETURN_DEL 9a821185",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "                return \"ok\" if \"errors\" not in data else \"invalid_auth\"",
+  "reason": "Recorded by R11-MUTPIN-config-flow: `mutation_table.py --anchor '<this anchor>' --scripts tests/config_flow_steps.py` at a5dbe3d3a0 printed killed by tests/config_flow_steps.py for RETURN_DEL (`pass`), beside its comment-only null control surviving."
+}
diff --git a/tests/mutation_ledger/killed_by/config_flow.py/validate_tibber_token.RETURN_DEL.ccab1713.json b/tests/mutation_ledger/killed_by/config_flow.py/validate_tibber_token.RETURN_DEL.ccab1713.json
new file mode 100644
index 0000000000..f2ae9a7cbd
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/config_flow.py/validate_tibber_token.RETURN_DEL.ccab1713.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/config_flow.py:validate_tibber_token RETURN_DEL ccab1713",
+  "killed_by": "tests/config_flow_steps.py",
+  "old": "            return \"cannot_connect\"",
+  "reason": "Pinned by R11-MUTPIN-config-flow: tests/config_flow_steps.py helper_boundaries() kills RETURN_DEL (`pass`); tools/audit/seat/mutant_run.py --spec --cmd 'python3 tests/config_flow_steps.py' printed KILLED at the fix head and SURVIVED at a5dbe3d3a0, with its NULL mutant surviving at both."
+}
diff --git a/tests/structure_budgets.json b/tests/structure_budgets.json
index 9605f234f7..e98ab9e14b 100644
--- a/tests/structure_budgets.json
+++ b/tests/structure_budgets.json
@@ -1,5 +1,5 @@
 {
- "class_excess_loc": 16983,
+ "class_excess_loc": 16978,
  "const_modules_over_50": 4,
  "coordinator_attrs": 133,
  "coordinator_multiassigned_attrs": 100,
@@ -16,9 +16,9 @@
  "max_method_loc": 373,
  "methods_over_150": 14,
  "methods_over_200": 6,
- "module_excess_loc": 21557,
+ "module_excess_loc": 21552,
  "name_kept_members": 38,
- "recorded_at": "9a08a4a37fcdd532f353a47dbd260915ccba0f92",
+ "recorded_at": "a5dbe3d3a034ea81adbedcbfd967bed407465dd1",
  "seam_cut_total": 415,
  "unloaded_package_imports": 0
 }

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
