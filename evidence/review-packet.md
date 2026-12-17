# Review packet #4325
head: e6ac29cea64ae971b31832f403510e8bc637a3c8
base: 870a610b01925eacfc0f9cba97b60791ba08c83c

Start here (fix-review.md). Re-read the live check state before a verdict: the digest is as read at render.

## Gate digest: red
CodeQL id=154194659112 success
arch-score / arch-score id=154253963667 success
budget-raise-gate / budget-raise-gate id=154254009460 success
cancel-superseded id=154254051190 success
codeql id=154253963605 skipped
codeql / Analyze (actions) id=154194101231 success
codeql / Analyze (javascript-typescript) id=154194100949 success
codeql / Analyze (python) id=154194100998 success
gate id=154253964824 success
governance id=154254053195 skipped
governance / env-matrix id=154194101157 success
governance / instrument-self-tests id=154194101180 success
governance / policy-docs id=154194101254 success
governance / record id=154194104060 skipped
governance / wave-script id=154194101193 success
hassfest id=154253963607 skipped
hassfest / hassfest id=154194100830 success
kernel-points id=154254020605 skipped
pr-contract id=154253966650 skipped
pr-contract / pr-contract id=154251619083 success
prelude id=154253961692 success
sweep-self id=154254887963 skipped
tests id=154253964834 skipped
tests / arch-instrument id=154194687848 success
tests / briefs id=154194101304 success
tests / browser id=154194687728 success
tests / ci-ratchet id=154251621059 skipped
tests / claims-autofix id=154214788997 skipped
tests / closure-scope id=154194101083 success
tests / closures id=154194687834 success
tests / closures-autofix id=154251620577 skipped
tests / coverage id=154194687867 success
tests / coverage-ratchet id=154237285979 success
tests / fast (3.14, 1/4) id=154194687909 success
tests / fast (3.14, 2/4) id=154194687865 success
tests / fast (3.14, 3/4) id=154194687793 success
tests / fast (3.14, 4/4) id=154194687808 success
tests / graders-head-copy id=154237286180 success
tests / lane-proofs id=154237286174 success
tests / mutation id=154194101073 success
tests / mutation-autofix id=154206746301 skipped
tests / mutation-pins id=154206744501 skipped
tests / nightly-ha (floor) id=154194687802 success
tests / nightly-ha (stable) id=154194687945 success
tests / nightly-status id=154194101012 failure
tests / replay id=154194691836 skipped
tests / typing id=154194687830 success
validate id=154254052819 skipped
validate / validate-hacs id=154194100967 success

## Refusals
head-ready: not ready at stage review: unread: classify unreadable (rc 2): REFUSE head: could not read #4325's live head: HTTP 403: GitHub GraphQL is not available from Claude Code sessions; use the REST API (gh api repos/{owner}/{repo}/...).

## Advisories
none

## carry_audit at the head
NOTE stale tree: e6ac29cea64ae971b31832f403510e8bc637a3c8 lacks origin/main 2d8a4d093dd1c80de57d256f61254b739e57fd56; roster read at origin/main
NOTE body item 178dfeb2: dismissed:closed in this diff
NOTE body item c1b69c8c: dismissed:both shapes are handled and tested
NOTE body item 6b0db5cb: dismissed:outside this integration's code
NOTE body item 632d40ca: R11-OPTIONS-FLOW-CONSOLIDATION: R11-OPTIONS-FLOW-CONSOLIDATION resolved on origin/handoff/audit-r11-roster
NOTE body item a84b6929: dismissed:environment, not the diff
NOTE body item 2930a153: dismissed:one-off environment route, recorder unchanged
NOTE body item ef25b664: dismissed:the key is the exact field name, so no sensor slot is silenced
CARRY-AUDIT: 7 finding item(s): 7 routed, 0 unrouted, 0 bad destination(s)

## figure_lint at the head
ok         PYTHONPATH=tests/hastub:tests:custom_components python3 tests/assistant.py
             `tests/assistant.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub:tests:custom_components python3 tests/config_flow_steps.py
             `tests/config_flow_steps.py` is in the tree at this head
  ok         node tests/card.mjs
             `tests/card.mjs` is in the tree at this head
  ok         node tests/card_drift.mjs
             `tests/card_drift.mjs` is in the tree at this head
  ok         PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/ha_contract.py
             `tests/ha_contract.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub python3 tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         python3 tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         PYTHONPATH=tests/hastub:tests:custom_components python3 tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         python3 tools/audit/archscore/score.py --diff 3efca419f5cf325ea99f6190ce0aa23aa48b92f3 HEAD
             `tools/audit/archscore/score.py` is in the tree at this head
  unverified python3 /tmp/vp.py --repo . --head HEAD --base 3efca419f5 --body BODY.md
             `/tmp/vp.py` resolves outside this repository, so whether it is in the tree at this head is not a question this check can answer
  ok         python3 tests/closure.py select --diff a160f9796f2ba3444cd3124fa8202858c54039dc
             `tests/closure.py` is in the tree at this head
  ok         tests/golden.py
             `tests/golden.py` is in the tree at this head
  ok         tests/arch_score_head.py
             `tests/arch_score_head.py` is in the tree at this head
  ok         tests/assistant.py
             `tests/assistant.py` is in the tree at this head
  ok         tests/block_duty.py
             `tests/block_duty.py` is in the tree at this head
  ok         tests/boost_duration.py
             `tests/boost_duration.py` is in the tree at this head
  ok         tests/config_flow_steps.py
             `tests/config_flow_steps.py` is in the tree at this head
  ok         tests/deployment_shape.py
             `tests/deployment_shape.py` is in the tree at this head
  ok         tests/doc_claims.py
             `tests/doc_claims.py` is in the tree at this head
  ok         tests/entities.py
             `tests/entities.py` is in the tree at this head
  ok         tests/env_drift.py
             `tests/env_drift.py` is in the tree at this head
  ok         tests/features.py
             `tests/features.py` is in the tree at this head
  ok         tests/features_actuation.py
             `tests/features_actuation.py` is in the tree at this head
  ok         tests/features_inputs.py
             `tests/features_inputs.py` is in the tree at this head
  ok         tests/features_model.py
             `tests/features_model.py` is in the tree at this head
  ok         tests/structure.py
             `tests/structure.py` is in the tree at this head
  ok         tests/ha_contract.py
             `tests/ha_contract.py` is in the tree at this head
  ok         tests/typing_ruler.py
             `tests/typing_ruler.py` is in the tree at this head
  ok         tests/features_plan.py
             `tests/features_plan.py` is in the tree at this head
  ok         tests/features_surface.py
             `tests/features_surface.py` is in the tree at this head
  ok         tests/finite_boundary.py
             `tests/finite_boundary.py` is in the tree at this head
  ok         tests/harness_headers.py
             `tests/harness_headers.py` is in the tree at this head
  ok         tests/manual_plan.py
             `tests/manual_plan.py` is in the tree at this head
  ok         tests/ha_contract.py --contracts-only
             `tests/ha_contract.py` is in the tree at this head

FIGURES: 34 resolved, 1 not verified, 0 refused

## Finder's harness: none named
### at the base
not run
### at the head
not run

## Mutation-ledger diff
diff --git a/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.GUARD_OFF.57414d88.json b/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.GUARD_OFF.57414d88.json
new file mode 100644
index 0000000000..c3e87475c2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.GUARD_OFF.57414d88.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant.py:_item_from_structured GUARD_OFF 57414d88",
+  "killed_by": "tests/assistant.py",
+  "old": "    if not isinstance(item, dict) or \"value\" in item:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.GUARD_OFF.61ca7bde.json b/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.GUARD_OFF.61ca7bde.json
new file mode 100644
index 0000000000..3e9c180c27
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.GUARD_OFF.61ca7bde.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant.py:_item_from_structured GUARD_OFF 61ca7bde",
+  "killed_by": "tests/assistant.py",
+  "old": "    if len(filled) != 1:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.RETURN_DEL.c4220adf.json b/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.RETURN_DEL.c4220adf.json
new file mode 100644
index 0000000000..e966d7260f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.RETURN_DEL.c4220adf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant.py:_item_from_structured RETURN_DEL c4220adf",
+  "killed_by": "tests/assistant.py",
+  "old": "    return renamed",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.GUARD_OFF.09a0db99.json b/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.GUARD_OFF.09a0db99.json
new file mode 100644
index 0000000000..01fe40e1af
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.GUARD_OFF.09a0db99.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant.py:answer_from_structured GUARD_OFF 09a0db99",
+  "killed_by": "tests/assistant.py",
+  "old": "    if isinstance(mapped.get(\"items\"), list):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.GUARD_OFF.372057de.json b/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.GUARD_OFF.372057de.json
new file mode 100644
index 0000000000..82d364be0f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.GUARD_OFF.372057de.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant.py:answer_from_structured GUARD_OFF 372057de",
+  "killed_by": "tests/assistant.py",
+  "old": "    if not isinstance(data, dict):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.RETURN_DEL.c1535c04.json b/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.RETURN_DEL.c1535c04.json
new file mode 100644
index 0000000000..3f3ae69180
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.RETURN_DEL.c1535c04.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant.py:answer_from_structured RETURN_DEL c1535c04",
+  "killed_by": "tests/assistant.py",
+  "old": "    return json.dumps(mapped)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.BOOLOP.a817ca19.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.BOOLOP.a817ca19.json
new file mode 100644
index 0000000000..87d56fcd05
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.BOOLOP.a817ca19.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task BOOLOP a817ca19",
+  "killed_by": "tests/assistant.py",
+  "old": "                elif not parsed.accepted and parsed.refused:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`elif not parsed.accepted or parsed.refused:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.a817ca19.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.a817ca19.json
new file mode 100644
index 0000000000..fd6bcaea36
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.a817ca19.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task GUARD_OFF a817ca19",
+  "killed_by": "tests/assistant.py",
+  "old": "                elif not parsed.accepted and parsed.refused:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.b75e92ec.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.b75e92ec.json
new file mode 100644
index 0000000000..6d10d0586b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.b75e92ec.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task GUARD_OFF b75e92ec",
+  "killed_by": "tests/assistant.py",
+  "old": "        if user_input is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.dcecad83.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.dcecad83.json
new file mode 100644
index 0000000000..f0e593e063
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.dcecad83.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task GUARD_OFF dcecad83",
+  "killed_by": "tests/assistant.py",
+  "old": "            if not entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.e2969db2.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.e2969db2.json
new file mode 100644
index 0000000000..a66525c78b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.e2969db2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task GUARD_OFF e2969db2",
+  "killed_by": "tests/assistant.py",
+  "old": "        if ai_task_available(self.hass):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.e4f24547.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.e4f24547.json
new file mode 100644
index 0000000000..57ea020dd3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.e4f24547.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task GUARD_OFF e4f24547",
+  "killed_by": "tests/assistant.py",
+  "old": "                if parsed.error:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.RETURN_DEL.53c9c2a1.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.RETURN_DEL.53c9c2a1.json
new file mode 100644
index 0000000000..54e9e1cdd3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.RETURN_DEL.53c9c2a1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task RETURN_DEL 53c9c2a1",
+  "killed_by": "tests/assistant.py",
+  "old": "                    return await self.async_step_quick_setup()",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin._render_assistant_export.GUARD_OFF.e2969db2.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin._render_assistant_export.GUARD_OFF.e2969db2.json
new file mode 100644
index 0000000000..7c8473d5e5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin._render_assistant_export.GUARD_OFF.e2969db2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin._render_assistant_export GUARD_OFF e2969db2",
+  "killed_by": "tests/assistant.py",
+  "old": "        if ai_task_available(self.hass):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.BOOLOP.7589e877.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.BOOLOP.7589e877.json
new file mode 100644
index 0000000000..1d7d2de3b3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.BOOLOP.7589e877.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant BOOLOP 7589e877",
+  "killed_by": "tests/assistant.py",
+  "old": "        if answer and entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if answer or entity:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.BOOLOP.f98f574a.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.BOOLOP.f98f574a.json
new file mode 100644
index 0000000000..30f360e54a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.BOOLOP.f98f574a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant BOOLOP f98f574a",
+  "killed_by": "tests/assistant.py",
+  "old": "        if not answer and not entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not answer or not entity:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.24dbc1db.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.24dbc1db.json
new file mode 100644
index 0000000000..4a15aa152f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.24dbc1db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant GUARD_OFF 24dbc1db",
+  "killed_by": "tests/assistant.py",
+  "old": "        if not entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.7589e877.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.7589e877.json
new file mode 100644
index 0000000000..c0fca08d9e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.7589e877.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant GUARD_OFF 7589e877",
+  "killed_by": "tests/assistant.py",
+  "old": "        if answer and entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.f98f574a.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.f98f574a.json
new file mode 100644
index 0000000000..d1d29a7417
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.f98f574a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant GUARD_OFF f98f574a",
+  "killed_by": "tests/assistant.py",
+  "old": "        if not answer and not entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.RETURN_DEL.0138e3da.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.RETURN_DEL.0138e3da.json
new file mode 100644
index 0000000000..1c3474623c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.RETURN_DEL.0138e3da.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant RETURN_DEL 0138e3da",
+  "killed_by": "tests/assistant.py",
+  "old": "            return await self._render_assistant_export(ctx, errors={err_field: err_key})",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.5a0235ab.json b/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.GUARD_OFF.3c5d92ac.json
similarity index 70%
rename from tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.5a0235ab.json
rename to tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.GUARD_OFF.3c5d92ac.json
index 1a9f8afb29..b1444d8a12 100644
--- a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.5a0235ab.json
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.GUARD_OFF.3c5d92ac.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant GUARD_OFF 5a0235ab",
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:async_answer_from_ai_task GUARD_OFF 3c5d92ac",
   "killed_by": "tests/assistant.py",
-  "old": "        if not answer:",
+  "old": "    if not ai_task_available(hass):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.GUARD_OFF.538c57c9.json b/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.GUARD_OFF.538c57c9.json
new file mode 100644
index 0000000000..341186f8af
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.GUARD_OFF.538c57c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:async_answer_from_ai_task GUARD_OFF 538c57c9",
+  "killed_by": "tests/assistant.py",
+  "old": "    if not isinstance(response, dict):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.RETURN_DEL.532eceaf.json b/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.RETURN_DEL.532eceaf.json
new file mode 100644
index 0000000000..fe34664420
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.RETURN_DEL.532eceaf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:async_answer_from_ai_task RETURN_DEL 532eceaf",
+  "killed_by": "tests/assistant.py",
+  "old": "    return assistant.answer_from_structured(response.get(\"data\"))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.bdae07c9.json b/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.bdae07c9.json
new file mode 100644
index 0000000000..23d3be31f2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.bdae07c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_suggest_settings GUARD_OFF bdae07c9",
+  "killed_by": "tests/assistant.py",
+  "old": "    if entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.e1319725.json b/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.e1319725.json
new file mode 100644
index 0000000000..883d032af5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.e1319725.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_suggest_settings GUARD_OFF e1319725",
+  "killed_by": "tests/assistant.py",
+  "old": "    if bool(answer) == bool(entity):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.f2ae85ef.json b/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.f2ae85ef.json
new file mode 100644
index 0000000000..e8c00799ea
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.f2ae85ef.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_suggest_settings GUARD_OFF f2ae85ef",
+  "killed_by": "tests/assistant.py",
+  "old": "            if err.kind == \"unavailable\":",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}


## Review scope: full (first round: no --reviewed-head)

## Three-dot diff
diff --git a/README.md b/README.md
index 69d8f0df9d..6190e273b7 100644
--- a/README.md
+++ b/README.md
@@ -438,7 +438,7 @@ be added later from the options pages.
 
 <picture>
 <source media="(prefers-color-scheme: dark)" srcset="./docs/img/readme/mermaid-setup-flow-dark.png">
-<img src="./docs/img/readme/mermaid-setup-flow.png" alt="The setup flow: basics, optional sensors, then a menu with Quick setup, Continue setup and Finish setup now, ending in a read-only review and confirm">
+<img src="./docs/img/readme/mermaid-setup-flow.png" alt="The setup flow: basics, optional sensors, then a menu with Quick setup, AI setup assistant, AI setup assistant with an AI Task entity (only when one can generate data), Continue setup and Finish setup now, ending in a read-only review and confirm">
 </picture>
 
 <details>
@@ -447,10 +447,14 @@ be added later from the options pages.
 ```mermaid
 flowchart TD
     A["1 · Basics<br/>name, price source (Tibber token or price entity),<br/>weather entity"] --> B["2 · Optional sensors<br/>temperatures, on/off switch, solar,<br/>tank probes, pump signals"]
-    B --> M{"3 · Finish setup now? A menu:<br/>Quick setup (recommended) ·<br/>Continue setup · Finish setup now"}
+    B --> M{"3 · Finish setup now? A menu:<br/>Quick setup (recommended) ·<br/>AI setup assistant ·<br/>AI setup assistant with an AI Task entity ·<br/>Continue setup · Finish setup now"}
     B -. "only if another entry turned the pre-fill<br/>offer on and a device qualifies" .-> P0["Heat pump entities<br/>read from a device<br/>(leave the pick empty to skip)"]
     P0 --> M
     M -- "Quick setup (recommended)" --> Q["Quick setup<br/>five house toggles and<br/>the building questionnaire"]
+    M -- "AI setup assistant" --> AI["AI setup assistant<br/>a pasted hpo-suggest/1 reply<br/>pre-fills Quick setup"]
+    M -. "AI setup assistant with an AI Task entity" .-> AT["Only when an AI Task entity<br/>can generate data: it answers<br/>the same brief, pre-fills Quick setup"]
+    AI --> Q
+    AT --> Q
     Q --> P["Heat pump entities<br/>read from a device<br/>(leave the pick empty to skip)"]
     P -- "back to the menu,<br/>without Quick setup" --> M
     M -- "Finish setup now" --> R["Review and confirm<br/>(read-only summary)"]
@@ -491,6 +495,9 @@ returns to this menu; **AI setup assistant** exports a redacted setup brief
 and accepts an `hpo-suggest/1` reply to pre-fill **Quick setup** for review
 (comfort and hot-water temperatures are never proposed, and suggestions may be
 wrong); **Continue setup** walks the wizard screens below;
+**AI setup assistant with an AI Task entity**, a fifth choice shown only when
+an AI Task entity that can generate data exists, sends the same brief to that
+entity instead of the clipboard;
 **Finish setup now** goes straight to the review with shipped defaults you
 refine later in Options.
 
@@ -1146,6 +1153,12 @@ What leaves your Home Assistant, and what stays:
   Suggestions may be wrong, you review every change before saving, and comfort
   and hot-water temperatures are never proposed. An install that never opens the
   assistant exports or sends nothing.
+- **AI setup assistant** (AI Task entity, opt-in). When you pick an AI Task
+  entity, Home Assistant sends the prompt shown (and, at first setup, the
+  description you type) to that entity, one generate-data call per request with
+  a 60-second limit. Its provider, or your own local model, receives it and
+  applies its own retention. Nothing is sent unless you pick an entity and
+  submit.
 - **Stored locally.** The token and your settings live in the config entry;
   learned state and ledgers live in the files under `.storage/` listed in
   [Removal](#removal).
diff --git a/custom_components/heatpump_optimizer/assistant.py b/custom_components/heatpump_optimizer/assistant.py
index 8bdd4fc29c..e3e0091979 100644
--- a/custom_components/heatpump_optimizer/assistant.py
+++ b/custom_components/heatpump_optimizer/assistant.py
@@ -787,3 +787,63 @@ def parse_setup_answer(raw_text: str) -> _ParsedSuggestions:
         owning_pages={key: "quick_setup" for key in _SETUP_CATALOG},
     )
     return parse_tuning_answer(raw_text, setup_catalog, {}, lambda _cfg: (False, False, False, False, False))
+
+
+AI_TASK_FIELD: Final = "ai_task_entity"
+NOTES_FIELD: Final = "assistant_notes"
+SETUP_KEYS: Final = tuple(_SETUP_CATALOG)
+_VALUE_FIELDS: Final = ("value_number", "value_boolean", "value_text")
+
+
+def suggest_structure(keys: Iterable[str]) -> dict[str, Any]:
+    """AI Task structure for an ``hpo-suggest/1`` answer over ``keys``.
+
+    One optional value field per JSON kind, because no selector serialises to an
+    untyped value and the parser refuses coercion; ``answer_from_structured``
+    renames the one filled field back to ``value``.
+    """
+    return {
+        "format": {"required": True, "selector": {"select": {"options": [ANSWER_FORMAT_VERSION]}}},
+        "items": {
+            "required": True,
+            "selector": {
+                "object": {
+                    "multiple": True,
+                    "fields": {
+                        "key": {"required": True, "selector": {"select": {"options": list(keys)}}},
+                        "reason": {"required": True, "selector": {"text": {}}},
+                        "value_number": {"selector": {"number": {}}},
+                        "value_boolean": {"selector": {"boolean": {}}},
+                        "value_text": {"selector": {"text": {}}},
+                    },
+                }
+            },
+        },
+    }
+
+
+def _item_from_structured(item: Any) -> Any:
+    """Rename an item's one non-null value field to ``value``; else pass it through."""
+    if not isinstance(item, dict) or "value" in item:
+        return item
+    filled = [field for field in _VALUE_FIELDS if item.get(field) is not None]
+    if len(filled) != 1:
+        return item
+    renamed = {k: v for k, v in item.items() if k not in _VALUE_FIELDS}
+    renamed["value"] = item[filled[0]]
+    return renamed
+
+
+def answer_from_structured(data: Any) -> str:
+    """Map AI Task structured ``data`` to the answer text the parsers read.
+
+    Nothing is converted or rounded: a dict keeps every key it returned, each
+    item only has its value field renamed, so a shape the parser refuses for a
+    pasted answer is refused here alike.
+    """
+    if not isinstance(data, dict):
+        return ""
+    mapped = dict(data)
+    if isinstance(mapped.get("items"), list):
+        mapped["items"] = [_item_from_structured(item) for item in mapped["items"]]
+    return json.dumps(mapped)
diff --git a/custom_components/heatpump_optimizer/assistant_flow.py b/custom_components/heatpump_optimizer/assistant_flow.py
index c854ec2707..e92fd46be7 100644
--- a/custom_components/heatpump_optimizer/assistant_flow.py
+++ b/custom_components/heatpump_optimizer/assistant_flow.py
@@ -6,6 +6,7 @@ Receives config_flow tables via ``FlowContext`` to avoid circular imports.
 """
 from __future__ import annotations
 
+import asyncio
 import json
 from collections.abc import Callable, Mapping, Sequence
 from datetime import datetime, timedelta
@@ -14,6 +15,8 @@ from typing import TYPE_CHECKING, Any, Final, NamedTuple
 import voluptuous as vol
 
 from homeassistant.core import HomeAssistant
+from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
+from homeassistant.helpers import selector
 from homeassistant.util import dt as dt_util
 
 from . import assistant, diagnostics, settings_index
@@ -41,6 +44,84 @@ _ERROR_KEYS: Final[dict[str, str]] = {
     "too-many-items": "assistant_too_many",
 }
 
+# Upstream names read as literals because homeassistant.components.ai_task does
+# not exist at the 2025.6.0 floor; tests/ha_contract.py pins them to upstream.
+AI_TASK_DOMAIN: Final = "ai_task"
+AI_TASK_SERVICE_GENERATE_DATA: Final = "generate_data"
+AI_TASK_FEATURE_GENERATE_DATA: Final = 1
+# Core applies no timeout to generate_data and no provider bounds the read.
+AI_TASK_TIMEOUT_SECONDS: Final = 60
+_AI_TASK_NAME: Final = "Heat Pump Optimizer settings suggestion"
+TRANSPORT_ERROR_KEYS: Final[dict[str, str]] = {
+    "unavailable": "assistant_ai_task_unavailable",
+    "failed": "assistant_ai_task_failed",
+}
+
+
+class AssistantTransportError(Exception):
+    """The AI Task call gave no answer; ``kind`` is ``unavailable`` or ``failed``."""
+
+    def __init__(self, kind: str) -> None:
+        self.kind = kind
+
+
+def ai_task_available(hass: HomeAssistant) -> bool:
+    """True when generate_data is registered and an AI Task entity supports it."""
+    return hass.services.has_service(AI_TASK_DOMAIN, AI_TASK_SERVICE_GENERATE_DATA) and any(
+        int(state.attributes.get("supported_features") or 0) & AI_TASK_FEATURE_GENERATE_DATA
+        for state in hass.states.async_all(AI_TASK_DOMAIN)
+    )
+
+
+def ai_task_entity_selector() -> selector.EntitySelector:
+    """Entity picker for AI Task entities that can generate data.
+
+    Built only when ``ai_task_available``: upstream resolves the feature string
+    by importing ``homeassistant.components.ai_task``, which the floor lacks.
+    ``supported_features`` sits under ``filter``: the legacy top-level keys
+    upstream accepts are only integration, domain and device_class.
+    """
+    return selector.EntitySelector(
+        selector.EntitySelectorConfig(
+            filter=[
+                {
+                    "domain": AI_TASK_DOMAIN,
+                    "supported_features": ["ai_task.AITaskEntityFeature.GENERATE_DATA"],
+                }
+            ],
+        )
+    )
+
+
+async def async_answer_from_ai_task(
+    hass: HomeAssistant, entity_id: str, instructions: str, keys: Sequence[str]
+) -> str:
+    """Ask one AI Task entity for an hpo-suggest/1 answer and return its text."""
+    if not ai_task_available(hass):
+        raise AssistantTransportError("unavailable")
+    try:
+        async with asyncio.timeout(AI_TASK_TIMEOUT_SECONDS):
+            response = await hass.services.async_call(
+                AI_TASK_DOMAIN,
+                AI_TASK_SERVICE_GENERATE_DATA,
+                {
+                    "task_name": _AI_TASK_NAME,
+                    "entity_id": entity_id,
+                    "instructions": instructions,
+                    "structure": assistant.suggest_structure(keys),
+                },
+                blocking=True,
+                return_response=True,
+            )
+    except (ServiceValidationError, vol.Invalid) as err:
+        # vol.Invalid: 2025.7's generate_data schema has no structure key.
+        raise AssistantTransportError("unavailable") from err
+    except (TimeoutError, HomeAssistantError) as err:
+        raise AssistantTransportError("failed") from err
+    if not isinstance(response, dict):
+        raise AssistantTransportError("failed")
+    return assistant.answer_from_structured(response.get("data"))
+
 
 class FlowContext(NamedTuple):
     """Tables and pure helpers passed in by ``config_flow``."""
@@ -356,16 +437,32 @@ class OptionsAssistantMixin(_OptionsFlowBase):
             return await self._render_assistant_export(ctx)
 
         answer = str(user_input.get(assistant.ANSWER_FIELD) or "").strip()
-        if not answer:
+        entity = str(user_input.get(assistant.AI_TASK_FIELD) or "").strip()
+        if answer and entity:
+            return await self._render_assistant_export(ctx, errors={"base": "assistant_one_source"})
+        if not answer and not entity:
             return await self.async_step_advanced()
 
-        catalog = await self._load_entry_catalog(ctx)
+        err_field = assistant.ANSWER_FIELD
+        if not entity:
+            catalog = await self._load_entry_catalog(ctx)
+        else:
+            translations = await settings_index.load_translations(self.hass, "options")
+            try:
+                catalog, _brief, prompt = build_entry_brief(self.hass, self._entry, ctx, translations)
+            except ValueError:
+                return await self._render_assistant_export(ctx, errors={"base": "assistant_brief_failed"})
+            try:
+                answer = await async_answer_from_ai_task(self.hass, entity, prompt, tuple(catalog.items))
+            except AssistantTransportError as err:
+                return await self._render_assistant_export(
+                    ctx, errors={assistant.AI_TASK_FIELD: TRANSPORT_ERROR_KEYS[err.kind]}
+                )
+            err_field = "base"
         parsed = assistant.parse_tuning_answer(answer, catalog, self._current, shape_tuple)
         if parsed.error:
             err_key = _ERROR_KEYS.get(parsed.error, "assistant_bad_format")
-            return await self._render_assistant_export(
-                ctx, errors={assistant.ANSWER_FIELD: err_key}
-            )
+            return await self._render_assistant_export(ctx, errors={err_field: err_key})
         self._assistant_review = {
             "items": parsed.accepted,
             "refused": parsed.refused,
@@ -384,6 +481,8 @@ class OptionsAssistantMixin(_OptionsFlowBase):
             body = "Could not build a tuning brief for the current state."
             errors = {**(errors or {}), "base": "assistant_brief_failed"}
         schema = _answer_schema(ctx.multiline_text)
+        if ai_task_available(self.hass):
+            schema = schema.extend({vol.Optional(assistant.AI_TASK_FIELD): ai_task_entity_selector()})
         return self.async_show_form(
             step_id="assistant",
             data_schema=schema,
@@ -511,3 +610,40 @@ class ConfigAssistantMixin(_ConfigFlowBase):
             errors=errors,
             description_placeholders={"summary": prompt},
         )
+
+    async def async_step_assistant_setup_ai_task(
+        self, user_input: dict[str, Any] | None = None
+    ) -> ConfigFlowResult:
+        """Setup assistant that asks an AI Task entity; notes and entity are not stored."""
+        lang = getattr(getattr(self.hass, "config", None), "language", "en") or "en"
+        brief = assistant.build_setup_brief()
+        errors: dict[str, str] = {}
+        if user_input is not None:
+            entity = str(user_input.get(assistant.AI_TASK_FIELD) or "").strip()
+            if not entity:
+                return await self.async_step_finish_setup()
+            notes = str(user_input.get(assistant.NOTES_FIELD) or "")
+            instructions = assistant.render_setup_prompt(brief, lang, notes)
+            try:
+                text = await async_answer_from_ai_task(self.hass, entity, instructions, assistant.SETUP_KEYS)
+            except AssistantTransportError as err:
+                errors[assistant.AI_TASK_FIELD] = TRANSPORT_ERROR_KEYS[err.kind]
+            else:
+                parsed = assistant.parse_setup_answer(text)
+                if parsed.error:
+                    errors["base"] = _ERROR_KEYS.get(parsed.error, "assistant_bad_format")
+                elif not parsed.accepted and parsed.refused:
+                    errors["base"] = "assistant_bad_format"
+                else:
+                    self._assistant_setup_suggestions = {item.key: item.value for item in parsed.accepted}
+                    return await self.async_step_quick_setup()
+
+        fields: dict[Any, Any] = {vol.Optional(assistant.NOTES_FIELD, default=""): self._assistant_multiline()}
+        if ai_task_available(self.hass):
+            fields[vol.Optional(assistant.AI_TASK_FIELD)] = ai_task_entity_selector()
+        return self.async_show_form(
+            step_id="assistant_setup_ai_task",
+            data_schema=vol.Schema(fields),
+            errors=errors,
+            description_placeholders={"summary": assistant.render_setup_prompt(brief, lang)},
+        )
diff --git a/custom_components/heatpump_optimizer/config_flow.py b/custom_components/heatpump_optimizer/config_flow.py
index 17fca72d94..2a91c63cb1 100644
--- a/custom_components/heatpump_optimizer/config_flow.py
+++ b/custom_components/heatpump_optimizer/config_flow.py
@@ -2997,7 +2997,7 @@ class HeatPumpOptimizerConfigFlow(assistant_flow.ConfigAssistantMixin, _StoredVa
         answers store the same key, so a user who described their house
         that way is not offered a second questionnaire either.
         """
-        qs = {} if CONF_BUILDING_STRUCTURE in self._data else {"quick_setup": "Quick setup (recommended)", "assistant_setup": "AI setup assistant"}
+        qs = {} if CONF_BUILDING_STRUCTURE in self._data else {"quick_setup": "Quick setup (recommended)", "assistant_setup": "AI setup assistant", **({"assistant_setup_ai_task": "AI setup assistant with an AI Task entity"} if assistant_flow.ai_task_available(self.hass) else {})}
         return self.async_show_menu(step_id="finish_setup", menu_options=await settings_index.translated_menu(
             self.hass, "config", "finish_setup", {**qs, "temperature": "Continue setup", "finish_now": "Finish setup now"},
         ))
diff --git a/custom_components/heatpump_optimizer/manifest.json b/custom_components/heatpump_optimizer/manifest.json
index 03071ccca4..2b9170c372 100644
--- a/custom_components/heatpump_optimizer/manifest.json
+++ b/custom_components/heatpump_optimizer/manifest.json
@@ -2,6 +2,7 @@
   "domain": "heatpump_optimizer",
   "name": "Heat Pump Cost Optimizer",
   "after_dependencies": [
+    "ai_task",
     "mqtt",
     "recorder"
   ],
diff --git a/custom_components/heatpump_optimizer/services.py b/custom_components/heatpump_optimizer/services.py
index 3a4cdb729e..26606c9c79 100644
--- a/custom_components/heatpump_optimizer/services.py
+++ b/custom_components/heatpump_optimizer/services.py
@@ -369,7 +369,8 @@ SERVICE_SCHEMA_EXPORT_TUNING_BRIEF = _entry_id_schema()
 SERVICE_SCHEMA_SUGGEST_SETTINGS = vol.Schema(
     {
         vol.Optional("entry_id"): cv.string,
-        vol.Required("answer"): cv.string,
+        vol.Optional("answer"): cv.string,
+        vol.Optional("ai_task_entity"): cv.entity_id,
         vol.Optional("stage", default=False): cv.boolean,
     }
 )
@@ -1599,14 +1600,37 @@ async def handle_export_tuning_brief(hass: HomeAssistant, call: ServiceCall) ->
 async def handle_suggest_settings(hass: HomeAssistant, call: ServiceCall) -> dict[str, Any]:
     """Validate and optionally stage an assistant reply without writing options."""
     data = dict(call.data)
+    answer: str = data.get("answer") or ""
+    entity = data.get("ai_task_entity")
+    if bool(answer) == bool(entity):
+        raise ServiceValidationError(
+            "Fill either the reply field or the AI Task entity, not both.",
+            translation_domain=DOMAIN,
+            translation_key="assistant_one_source",
+        )
     entry = _assistant_target_entry(hass, data.get("entry_id"))
     ctx = assistant_runtime()
     translations = await settings_index.load_translations(hass, "options")
-    catalog, brief, _prompt = _entry_brief(hass, entry, ctx, translations)
+    catalog, brief, prompt = _entry_brief(hass, entry, ctx, translations)
+    if entity:
+        try:
+            answer = await assistant_flow.async_answer_from_ai_task(hass, entity, prompt, tuple(catalog.items))
+        except assistant_flow.AssistantTransportError as err:
+            if err.kind == "unavailable":
+                raise ServiceValidationError(
+                    "No AI Task entity that can generate data is available. Choose another entity or use the copy-and-paste assistant.",
+                    translation_domain=DOMAIN,
+                    translation_key="assistant_ai_task_unavailable",
+                ) from err
+            raise HomeAssistantError(
+                "The AI Task entity did not return a usable answer within 60 seconds. Try again, or use the copy-and-paste assistant.",
+                translation_domain=DOMAIN,
+                translation_key="assistant_ai_task_failed",
+            ) from err
 
     stored = ctx.in_force(entry)
     parsed = assistant.parse_tuning_answer(
-        data["answer"], catalog, stored, assistant_flow.shape_tuple
+        answer, catalog, stored, assistant_flow.shape_tuple
     )
     if parsed.error == "too-many-items":
         raise ServiceValidationError(
diff --git a/custom_components/heatpump_optimizer/services.yaml b/custom_components/heatpump_optimizer/services.yaml
index 70e8fca4fa..ede5d165b7 100644
--- a/custom_components/heatpump_optimizer/services.yaml
+++ b/custom_components/heatpump_optimizer/services.yaml
@@ -639,10 +639,13 @@ suggest_settings:
       selector:
         text: null
     answer:
-      required: true
       selector:
         text:
           multiline: true
+    ai_task_entity:
+      selector:
+        entity:
+          domain: ai_task
     stage:
       default: false
       selector:
diff --git a/custom_components/heatpump_optimizer/strings.json b/custom_components/heatpump_optimizer/strings.json
index 510c8f3973..f36e3936a3 100644
--- a/custom_components/heatpump_optimizer/strings.json
+++ b/custom_components/heatpump_optimizer/strings.json
@@ -290,6 +290,7 @@
         "menu_options": {
           "quick_setup": "Quick setup (recommended)",
           "assistant_setup": "AI setup assistant",
+          "assistant_setup_ai_task": "AI setup assistant with an AI Task entity",
           "temperature": "Continue setup",
           "finish_now": "Finish setup now"
         }
@@ -387,6 +388,18 @@
         "data_description": {
           "assistant_answer": "Copy the prompt above into your AI assistant, paste its hpo-suggest/1 JSON reply here (at most 12 items), and submit to pre-fill Quick setup. Leave empty to go back."
         }
+      },
+      "assistant_setup_ai_task": {
+        "title": "AI setup assistant via an entity",
+        "description": "Suggestions may be wrong. You review every value on the next step before anything is saved. Home Assistant sends the text shown here and the description you type to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention. Comfort and hot-water temperatures are never proposed.\n\n{summary}",
+        "data": {
+          "assistant_notes": "Describe your house (optional)",
+          "ai_task_entity": "AI Task entity"
+        },
+        "data_description": {
+          "assistant_notes": "Free text added to the prompt above, for example floors, heated area, emitters. Not stored.",
+          "ai_task_entity": "Home Assistant sends the text shown here and the description you type to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention. Leave empty to go back."
+        }
       }
     },
     "error": {
@@ -411,7 +424,9 @@
       "prefill_device_unreadable": "That device could not be read. Its integration has no mapping here yet, or none of its entities holds a value. Leave the device empty to skip the pre-fill and continue setup; the Modbus package prefix route is on the options page, under Pre-fill from a heat pump device.",
       "heat_curve_entity_in_use": "The heat-curve offset entity is already written by the optimizer for another purpose (a set-point, the valve, the compressor or the mode). Choose a different entity for one of them.",
       "assistant_bad_format": "That reply could not be read as an hpo-suggest/1 JSON object. Paste the assistant's JSON reply and try again, or leave it empty to go back.",
-      "assistant_too_many": "The reply lists more than 12 items. Ask the assistant for at most 12 settings and paste again."
+      "assistant_too_many": "The reply lists more than 12 items. Ask the assistant for at most 12 settings and paste again.",
+      "assistant_ai_task_unavailable": "No AI Task entity that can generate data is available. Choose another entity or use the copy-and-paste assistant.",
+      "assistant_ai_task_failed": "The AI Task entity did not return a usable answer within 60 seconds. Try again, or use the copy-and-paste assistant."
     },
     "abort": {
       "already_configured": "This integration is already set up.",
@@ -647,6 +662,15 @@
     },
     "assistant_too_many": {
       "message": "The reply lists more than 12 items. Ask the assistant for at most 12 settings and paste again."
+    },
+    "assistant_one_source": {
+      "message": "Fill either the reply field or the AI Task entity, not both."
+    },
+    "assistant_ai_task_unavailable": {
+      "message": "No AI Task entity that can generate data is available. Choose another entity or use the copy-and-paste assistant."
+    },
+    "assistant_ai_task_failed": {
+      "message": "The AI Task entity did not return a usable answer within 60 seconds. Try again, or use the copy-and-paste assistant."
     }
   },
   "options": {
@@ -1835,6 +1859,7 @@
         "description": "{stage_banner}\n\nSuggestions may be wrong, and every change is yours to review before anything is saved. When copying and pasting, only the redacted configuration brief leaves Home Assistant to whichever assistant you paste it into. Comfort and hot-water temperatures are never proposed.\n\n{summary}",
         "data": {
           "assistant_answer": "Assistant JSON reply",
+          "ai_task_entity": "AI Task entity",
           "after_save": "After saving",
           "dhw_daily_consumption": "Hot water used per day",
           "dhw_cooling_rate": "Tank heat loss (learned)",
@@ -1889,6 +1914,7 @@
         },
         "data_description": {
           "assistant_answer": "Copy the prompt above into your AI assistant, paste its hpo-suggest/1 JSON reply here (at most 12 items), and submit to review each proposed change. Leave empty to go back.",
+          "ai_task_entity": "Instead of pasting, pick an AI Task entity to ask directly. Home Assistant sends the text shown here to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention. Fill either this or the reply field, not both.",
           "after_save": "Saving writes through immediately; this chooses where the dialog goes next.",
           "dhw_daily_consumption": "Roughly how many litres of hot water your household uses per day. Used to work out how much to store before each period.",
           "dhw_cooling_rate": "How fast the tank cools when nobody uses hot water, measured at 45 °C in a 20 °C room. This is only a starting point: the integration measures your tank's actual cooling and refines it automatically. A tank that holds heat well can be charged further ahead of time, so more of the heating lands in cheap hours.",
@@ -2002,7 +2028,10 @@
       "pv_forecast_no_unit": "That forecast series has no recognised power or energy unit (W, kW, MW, mW, Wh, kWh or MWh). Set forecast_unit or unit_of_measurement on the sensor.",
       "assistant_bad_format": "That reply could not be read as an hpo-suggest/1 JSON object. Paste the assistant's JSON reply and try again, or leave it empty to go back.",
       "assistant_too_many": "The reply lists more than 12 items. Ask the assistant for at most 12 settings and paste again.",
-      "assistant_brief_failed": "Could not build the tuning brief for this configuration; verify stored values and try again."
+      "assistant_brief_failed": "Could not build the tuning brief for this configuration; verify stored values and try again.",
+      "assistant_one_source": "Fill either the reply field or the AI Task entity, not both.",
+      "assistant_ai_task_unavailable": "No AI Task entity that can generate data is available. Choose another entity or use the copy-and-paste assistant.",
+      "assistant_ai_task_failed": "The AI Task entity did not return a usable answer within 60 seconds. Try again, or use the copy-and-paste assistant."
     },
     "abort": {
       "factory_reset_done": "Reset done. The integration has reloaded and is planning again. To undo the reset, run the Restore learned snapshot action.",
@@ -3322,7 +3351,11 @@
         },
         "answer": {
           "name": "Assistant reply",
-          "description": "The assistant's hpo-suggest/1 JSON response (up to 12 setting items)."
+          "description": "The assistant's hpo-suggest/1 JSON response (up to 12 setting items). Give exactly one of answer and ai_task_entity."
+        },
+        "ai_task_entity": {
+          "name": "AI Task entity",
+          "description": "Ask this AI Task entity instead of passing an answer. Give exactly one of answer and ai_task_entity. Home Assistant sends the text shown here to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention."
         },
         "stage": {
           "name": "Stage for Configure",
diff --git a/custom_components/heatpump_optimizer/translations/da.json b/custom_components/heatpump_optimizer/translations/da.json
index 48de35133c..164fcfece1 100644
--- a/custom_components/heatpump_optimizer/translations/da.json
+++ b/custom_components/heatpump_optimizer/translations/da.json
@@ -290,6 +290,7 @@
         "menu_options": {
           "quick_setup": "Hurtig opsætning (anbefalet)",
           "assistant_setup": "AI-opsætningsassistent",
+          "assistant_setup_ai_task": "AI-opsætningsassistent med en AI Task-entitet",
           "temperature": "Fortsæt opsætningen",
           "finish_now": "Afslut opsætningen nu"
         }
@@ -387,6 +388,18 @@
         "data_description": {
           "assistant_answer": "Kopiér prompten ovenfor til din AI-assistent, indsæt dens hpo-suggest/1 JSON-svar her (højst 12 punkter), og indsend for at forudfylde Hurtig opsætning. Lad feltet stå tomt for at gå tilbage."
         }
+      },
+      "assistant_setup_ai_task": {
+        "title": "AI-opsætningsassistent via en entitet",
+        "description": "Forslagene kan være forkerte. Du gennemgår hver værdi i næste trin, før noget gemmes. Home Assistant sender teksten, der vises her, og beskrivelsen, du skriver, til den AI Task-entitet, du vælger; dens udbyder, eller din egen lokale model, modtager den og anvender sin egen opbevaring. Komfort- og brugsvandstemperaturer foreslås aldrig.\n\n{summary}",
+        "data": {
+          "assistant_notes": "Beskriv dit hus (valgfrit)",
+          "ai_task_entity": "AI Task-entitet"
+        },
+        "data_description": {
+          "assistant_notes": "Fri tekst, der tilføjes til prompten ovenfor, for eksempel etager, opvarmet areal, varmeafgivere. Gemmes ikke.",
+          "ai_task_entity": "Home Assistant sender teksten, der vises her, og beskrivelsen, du skriver, til den AI Task-entitet, du vælger; dens udbyder, eller din egen lokale model, modtager den og anvender sin egen opbevaring. Lad feltet stå tomt for at gå tilbage."
+        }
       }
     },
     "error": {
@@ -411,7 +424,9 @@
       "prefill_device_unreadable": "Den enhed kunne ikke læses. Dens integration har ikke nogen kobling her endnu, eller ingen af dens entiteter har en værdi. Lad enheden stå tom for at springe forudfyldningen over og fortsætte opsætningen; ruten med Modbus-pakkens præfiks findes på indstillingssiden under Forudfyld fra en varmepumpeenhed.",
       "heat_curve_entity_in_use": "Entiteten for varmekurvens forskydning skrives allerede af optimeringen til et andet formål (et setpunkt, ventilen, kompressoren eller tilstanden). Vælg en anden entitet til en af dem.",
       "assistant_bad_format": "Svaret kunne ikke læses som et hpo-suggest/1 JSON-objekt. Indsæt assistentens JSON-svar igen, eller lad feltet stå tomt for at gå tilbage.",
-      "assistant_too_many": "Svaret indeholder mere end 12 punkter. Bed assistenten om højst 12 indstillinger og indsæt svaret igen."
+      "assistant_too_many": "Svaret indeholder mere end 12 punkter. Bed assistenten om højst 12 indstillinger og indsæt svaret igen.",
+      "assistant_ai_task_unavailable": "Ingen AI Task-entitet, der kan generere data, er tilgængelig. Vælg en anden entitet, eller brug kopiér-og-indsæt-assistenten.",
+      "assistant_ai_task_failed": "AI Task-entiteten returnerede ikke et brugbart svar inden for 60 sekunder. Prøv igen, eller brug kopiér-og-indsæt-assistenten."
     },
     "abort": {
       "already_configured": "Denne integration er allerede sat op.",
@@ -647,6 +662,15 @@
     },
     "assistant_too_many": {
       "message": "Svaret indeholder mere end 12 punkter. Bed assistenten om højst 12 indstillinger og indsæt svaret igen."
+    },
+    "assistant_one_source": {
+      "message": "Udfyld enten svarfeltet eller AI Task-entiteten, ikke begge."
+    },
+    "assistant_ai_task_unavailable": {
+      "message": "Ingen AI Task-entitet, der kan generere data, er tilgængelig. Vælg en anden entitet, eller brug kopiér-og-indsæt-assistenten."
+    },
+    "assistant_ai_task_failed": {
+      "message": "AI Task-entiteten returnerede ikke et brugbart svar inden for 60 sekunder. Prøv igen, eller brug kopiér-og-indsæt-assistenten."
     }
   },
   "options": {
@@ -1835,6 +1859,7 @@
         "description": "{stage_banner}\n\nForslag kan være forkerte, og du gennemgår hver ændring, før noget gemmes. Ved kopiering og indsættelse forlader kun det redigerede konfigurationsgrundlag Home Assistant til den assistent, du indsætter det i. Komfort- og varmtvandstemperaturer foreslås aldrig.\n\n{summary}",
         "data": {
           "assistant_answer": "Assistentens JSON-svar",
+          "ai_task_entity": "AI Task-entitet",
           "after_save": "Efter gem",
           "dhw_daily_consumption": "Brugt varmt vand pr. dag",
           "dhw_cooling_rate": "Tankens varmetab (indlært)",
@@ -1889,6 +1914,7 @@
         },
         "data_description": {
           "assistant_answer": "Kopiér prompten ovenfor til din AI-assistent, indsæt dens hpo-suggest/1 JSON-svar her (højst 12 punkter), og indsend for at gennemgå foreslåede ændringer. Lad feltet stå tomt for at gå tilbage.",
+          "ai_task_entity": "Vælg en AI Task-entitet for at spørge direkte i stedet for at indsætte. Home Assistant sender teksten, der vises her, til den AI Task-entitet, du vælger; dens udbyder, eller din egen lokale model, modtager den og anvender sin egen opbevaring. Udfyld enten dette eller svarfeltet, ikke begge.",
           "after_save": "Gem skriver straks igennem; dette vælger, hvor dialogen går hen bagefter.",
           "dhw_daily_consumption": "Cirka hvor mange liter varmt vand din husstand bruger pr. dag. Bruges til at beregne, hvor meget der skal lagres før hver periode.",
           "dhw_cooling_rate": "Hvor hurtigt tanken køler af, når ingen bruger varmt vand, målt ved 45 °C i et rum på 20 °C. Det er kun et udgangspunkt: integrationen måler din tanks faktiske afkøling og finjusterer den automatisk. En tank, der holder godt på varmen, kan oplades længere tid i forvejen, så mere af opvarmningen lander i billige timer.",
@@ -2002,7 +2028,10 @@
       "pv_forecast_no_unit": "Prognoseserien mangler en genkendt effekt- eller energienhed (W, kW, MW, mW, Wh, kWh eller MWh). Angiv forecast_unit eller unit_of_measurement på sensoren.",
       "assistant_bad_format": "Svaret kunne ikke læses som et hpo-suggest/1 JSON-objekt. Indsæt assistentens JSON-svar igen, eller lad feltet stå tomt for at gå tilbage.",
       "assistant_too_many": "Svaret indeholder mere end 12 punkter. Bed assistenten om højst 12 indstillinger og indsæt svaret igen.",
-      "assistant_brief_failed": "Kunne ikke opbygge konfigurationsgrundlaget for denne opsætning; kontrollér gemte værdier og prøv igen."
+      "assistant_brief_failed": "Kunne ikke opbygge konfigurationsgrundlaget for denne opsætning; kontrollér gemte værdier og prøv igen.",
+      "assistant_one_source": "Udfyld enten svarfeltet eller AI Task-entiteten, ikke begge.",
+      "assistant_ai_task_unavailable": "Ingen AI Task-entitet, der kan generere data, er tilgængelig. Vælg en anden entitet, eller brug kopiér-og-indsæt-assistenten.",
+      "assistant_ai_task_failed": "AI Task-entiteten returnerede ikke et brugbart svar inden for 60 sekunder. Prøv igen, eller brug kopiér-og-indsæt-assistenten."
     },
     "abort": {
       "factory_reset_done": "Nulstillingen er udført. Integrationen er genindlæst og planlægger igen. For at fortryde nulstillingen skal du køre handlingen Gendan indlært snapshot.",
@@ -3322,7 +3351,11 @@
         },
         "answer": {
           "name": "Assistentens svar",
-          "description": "Assistentens hpo-suggest/1 JSON-svar (højst 12 indstillingspunkter)."
+          "description": "Assistentens hpo-suggest/1 JSON-svar (højst 12 indstillingspunkter). Angiv præcis én af answer og ai_task_entity."
+        },
+        "ai_task_entity": {
+          "name": "AI Task-entitet",
+          "description": "Spørg denne AI Task-entitet i stedet for at sende et svar. Angiv præcis én af answer og ai_task_entity. Home Assistant sender teksten, der vises her, til den AI Task-entitet, du vælger; dens udbyder, eller din egen lokale model, modtager den og anvender sin egen opbevaring."
         },
         "stage": {
           "name": "Klargør til Konfigurér",
diff --git a/custom_components/heatpump_optimizer/translations/de.json b/custom_components/heatpump_optimizer/translations/de.json
index 872ba98090..7594eee6f7 100644
--- a/custom_components/heatpump_optimizer/translations/de.json
+++ b/custom_components/heatpump_optimizer/translations/de.json
@@ -290,6 +290,7 @@
         "menu_options": {
           "quick_setup": "Schnelleinrichtung (empfohlen)",
           "assistant_setup": "KI-Einrichtungsassistent",
+          "assistant_setup_ai_task": "KI-Einrichtungsassistent mit einer AI-Task-Entität",
           "temperature": "Einrichtung fortsetzen",
           "finish_now": "Einrichtung jetzt abschließen"
         }
@@ -387,6 +388,18 @@
         "data_description": {
           "assistant_answer": "Kopieren Sie die Eingabeaufforderung oben in Ihren KI-Assistenten, fügen Sie die JSON-Antwort im Format hpo-suggest/1 hier ein (höchstens 12 Einträge) und senden Sie sie ab, um die Schnelleinrichtung vorab auszufüllen. Leer lassen, um zurückzugehen."
         }
+      },
+      "assistant_setup_ai_task": {
+        "title": "KI-Einrichtungsassistent über eine Entität",
+        "description": "Vorschläge können falsch sein. Sie prüfen jeden Wert im nächsten Schritt, bevor etwas gespeichert wird. Home Assistant sendet den hier angezeigten Text und die von Ihnen eingegebene Beschreibung an die gewählte AI-Task-Entität; deren Anbieter oder Ihr eigenes lokales Modell erhält ihn und wendet seine eigene Aufbewahrung an. Komfort- und Warmwassertemperaturen werden nie vorgeschlagen.\n\n{summary}",
+        "data": {
+          "assistant_notes": "Beschreiben Sie Ihr Haus (optional)",
+          "ai_task_entity": "AI-Task-Entität"
+        },
+        "data_description": {
+          "assistant_notes": "Freitext, der der Eingabeaufforderung oben hinzugefügt wird, zum Beispiel Etagen, beheizte Fläche, Wärmeabgabe. Wird nicht gespeichert.",
+          "ai_task_entity": "Home Assistant sendet den hier angezeigten Text und die von Ihnen eingegebene Beschreibung an die gewählte AI-Task-Entität; deren Anbieter oder Ihr eigenes lokales Modell erhält ihn und wendet seine eigene Aufbewahrung an. Leer lassen, um zurückzugehen."
+        }
       }
     },
     "error": {
@@ -411,7 +424,9 @@
       "prefill_device_unreadable": "Dieses Gerät konnte nicht gelesen werden. Seine Integration hat hier noch keine Zuordnung, oder keine seiner Entitäten enthält einen Wert. Lass das Gerät leer, um das Vorbefüllen zu überspringen und die Einrichtung fortzusetzen; der Weg über das Modbus-Paket-Präfix befindet sich auf der Optionsseite unter „Aus einem Wärmepumpengerät vorbefüllen“.",
       "heat_curve_entity_in_use": "Die Offset-Entität der Heizkurve wird vom Optimierer bereits für einen anderen Zweck geschrieben (einen Sollwert, das Ventil, den Verdichter oder den Modus). Wähle für einen davon eine andere Entität.",
       "assistant_bad_format": "Die Antwort konnte nicht als hpo-suggest/1 JSON-Objekt gelesen werden. Fügen Sie die JSON-Antwort erneut ein oder lassen Sie das Feld leer, um zurückzugehen.",
-      "assistant_too_many": "Die Antwort enthält mehr als 12 Einträge. Bitten Sie den Assistenten um höchstens 12 Einstellungen und fügen Sie diese erneut ein."
+      "assistant_too_many": "Die Antwort enthält mehr als 12 Einträge. Bitten Sie den Assistenten um höchstens 12 Einstellungen und fügen Sie diese erneut ein.",
+      "assistant_ai_task_unavailable": "Es ist keine AI-Task-Entität verfügbar, die Daten erzeugen kann. Wählen Sie eine andere Entität oder nutzen Sie den Kopieren-und-Einfügen-Assistenten.",
+      "assistant_ai_task_failed": "Die AI-Task-Entität hat innerhalb von 60 Sekunden keine brauchbare Antwort geliefert. Versuchen Sie es erneut oder nutzen Sie den Kopieren-und-Einfügen-Assistenten."
     },
     "abort": {
       "already_configured": "Diese Integration ist bereits eingerichtet.",
@@ -647,6 +662,15 @@
     },
     "assistant_too_many": {
       "message": "Die Antwort enthält mehr als 12 Einträge. Bitten Sie den Assistenten um höchstens 12 Einstellungen und fügen Sie diese erneut ein."
+    },
+    "assistant_one_source": {
+      "message": "Füllen Sie entweder das Antwortfeld oder die AI-Task-Entität aus, nicht beide."
+    },
+    "assistant_ai_task_unavailable": {
+      "message": "Es ist keine AI-Task-Entität verfügbar, die Daten erzeugen kann. Wählen Sie eine andere Entität oder nutzen Sie den Kopieren-und-Einfügen-Assistenten."
+    },
+    "assistant_ai_task_failed": {
+      "message": "Die AI-Task-Entität hat innerhalb von 60 Sekunden keine brauchbare Antwort geliefert. Versuchen Sie es erneut oder nutzen Sie den Kopieren-und-Einfügen-Assistenten."
     }
   },
   "options": {
@@ -1835,6 +1859,7 @@
         "description": "{stage_banner}\n\nVorschläge können fehlerhaft sein, und Sie prüfen jede Änderung vor dem Speichern selbst. Beim Kopieren und Einfügen verlässt nur die bereinigte Konfigurationszusammenfassung Home Assistant zu dem von Ihnen gewählten Assistenten. Komfort- und Warmwassertemperaturen werden niemals vorgeschlagen.\n\n{summary}",
         "data": {
           "assistant_answer": "JSON-Antwort des Assistenten",
+          "ai_task_entity": "AI-Task-Entität",
           "after_save": "Nach dem Speichern",
           "dhw_daily_consumption": "Warmwasserverbrauch pro Tag",
           "dhw_cooling_rate": "Wärmeverlust des Speichers (gelernt)",
@@ -1889,6 +1914,7 @@
         },
         "data_description": {
           "assistant_answer": "Kopieren Sie die Eingabeaufforderung oben in Ihren KI-Assistenten, fügen Sie die JSON-Antwort im Format hpo-suggest/1 hier ein (höchstens 12 Einträge) und senden Sie sie ab, um jede vorgeschlagene Änderung zu prüfen. Leer lassen, um zurückzugehen.",
+          "ai_task_entity": "Wählen Sie statt des Einfügens eine AI-Task-Entität, um direkt zu fragen. Home Assistant sendet den hier angezeigten Text an die gewählte AI-Task-Entität; deren Anbieter oder Ihr eigenes lokales Modell erhält ihn und wendet seine eigene Aufbewahrung an. Füllen Sie entweder dieses oder das Antwortfeld aus, nicht beide.",
           "after_save": "Das Speichern wirkt sofort; hier wählst du, wohin der Dialog danach führt.",
           "dhw_daily_consumption": "Ungefähr wie viele Liter Warmwasser dein Haushalt pro Tag verbraucht. Damit wird berechnet, wie viel vor jedem Zeitraum gespeichert werden soll.",
           "dhw_cooling_rate": "Wie schnell der Speicher abkühlt, wenn niemand Warmwasser nutzt, gemessen bei 45 °C in einem 20 °C warmen Raum. Das ist nur ein Startwert: Die Integration misst die tatsächliche Abkühlung deines Speichers und verfeinert ihn automatisch. Ein Speicher, der die Wärme gut hält, kann weiter im Voraus geladen werden, sodass mehr Heizenergie in günstige Stunden fällt.",
@@ -2002,7 +2028,10 @@
       "pv_forecast_no_unit": "Diese Prognosereihe hat keine erkannte Leistungs- oder Energieeinheit (W, kW, MW, mW, Wh, kWh oder MWh). Setzen Sie forecast_unit oder unit_of_measurement.",
       "assistant_bad_format": "Die Antwort konnte nicht als hpo-suggest/1 JSON-Objekt gelesen werden. Fügen Sie die JSON-Antwort erneut ein oder lassen Sie das Feld leer, um zurückzugehen.",
       "assistant_too_many": "Die Antwort enthält mehr als 12 Einträge. Bitten Sie den Assistenten um höchstens 12 Einstellungen und fügen Sie diese erneut ein.",
-      "assistant_brief_failed": "Die Konfigurationszusammenfassung konnte nicht erstellt werden; prüfen Sie die gespeicherten Werte und versuchen Sie es erneut."
+      "assistant_brief_failed": "Die Konfigurationszusammenfassung konnte nicht erstellt werden; prüfen Sie die gespeicherten Werte und versuchen Sie es erneut.",
+      "assistant_one_source": "Füllen Sie entweder das Antwortfeld oder die AI-Task-Entität aus, nicht beide.",
+      "assistant_ai_task_unavailable": "Es ist keine AI-Task-Entität verfügbar, die Daten erzeugen kann. Wählen Sie eine andere Entität oder nutzen Sie den Kopieren-und-Einfügen-Assistenten.",
+      "assistant_ai_task_failed": "Die AI-Task-Entität hat innerhalb von 60 Sekunden keine brauchbare Antwort geliefert. Versuchen Sie es erneut oder nutzen Sie den Kopieren-und-Einfügen-Assistenten."
     },
     "abort": {
       "factory_reset_done": "Zurücksetzen abgeschlossen. Die Integration wurde neu geladen und plant wieder. Um das Zurücksetzen rückgängig zu machen, führe die Aktion „Gelernten Snapshot wiederherstellen“ aus.",
@@ -3322,7 +3351,11 @@
         },
         "answer": {
           "name": "Antwort des Assistenten",
-          "description": "Die hpo-suggest/1 JSON-Antwort des Assistenten (höchstens 12 Einträge)."
+          "description": "Die hpo-suggest/1 JSON-Antwort des Assistenten (höchstens 12 Einträge). Geben Sie genau eines von answer und ai_task_entity an."
+        },
+        "ai_task_entity": {
+          "name": "AI-Task-Entität",
+          "description": "Fragt diese AI-Task-Entität, statt eine Antwort zu übergeben. Geben Sie genau eines von answer und ai_task_entity an. Home Assistant sendet den hier angezeigten Text an die gewählte AI-Task-Entität; deren Anbieter oder Ihr eigenes lokales Modell erhält ihn und wendet seine eigene Aufbewahrung an."
         },
         "stage": {
           "name": "Für Konfigurieren vormerken",
diff --git a/custom_components/heatpump_optimizer/translations/en.json b/custom_components/heatpump_optimizer/translations/en.json
index 510c8f3973..f36e3936a3 100644
--- a/custom_components/heatpump_optimizer/translations/en.json
+++ b/custom_components/heatpump_optimizer/translations/en.json
@@ -290,6 +290,7 @@
         "menu_options": {
           "quick_setup": "Quick setup (recommended)",
           "assistant_setup": "AI setup assistant",
+          "assistant_setup_ai_task": "AI setup assistant with an AI Task entity",
           "temperature": "Continue setup",
           "finish_now": "Finish setup now"
         }
@@ -387,6 +388,18 @@
         "data_description": {
           "assistant_answer": "Copy the prompt above into your AI assistant, paste its hpo-suggest/1 JSON reply here (at most 12 items), and submit to pre-fill Quick setup. Leave empty to go back."
         }
+      },
+      "assistant_setup_ai_task": {
+        "title": "AI setup assistant via an entity",
+        "description": "Suggestions may be wrong. You review every value on the next step before anything is saved. Home Assistant sends the text shown here and the description you type to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention. Comfort and hot-water temperatures are never proposed.\n\n{summary}",
+        "data": {
+          "assistant_notes": "Describe your house (optional)",
+          "ai_task_entity": "AI Task entity"
+        },
+        "data_description": {
+          "assistant_notes": "Free text added to the prompt above, for example floors, heated area, emitters. Not stored.",
+          "ai_task_entity": "Home Assistant sends the text shown here and the description you type to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention. Leave empty to go back."
+        }
       }
     },
     "error": {
@@ -411,7 +424,9 @@
       "prefill_device_unreadable": "That device could not be read. Its integration has no mapping here yet, or none of its entities holds a value. Leave the device empty to skip the pre-fill and continue setup; the Modbus package prefix route is on the options page, under Pre-fill from a heat pump device.",
       "heat_curve_entity_in_use": "The heat-curve offset entity is already written by the optimizer for another purpose (a set-point, the valve, the compressor or the mode). Choose a different entity for one of them.",
       "assistant_bad_format": "That reply could not be read as an hpo-suggest/1 JSON object. Paste the assistant's JSON reply and try again, or leave it empty to go back.",
-      "assistant_too_many": "The reply lists more than 12 items. Ask the assistant for at most 12 settings and paste again."
+      "assistant_too_many": "The reply lists more than 12 items. Ask the assistant for at most 12 settings and paste again.",
+      "assistant_ai_task_unavailable": "No AI Task entity that can generate data is available. Choose another entity or use the copy-and-paste assistant.",
+      "assistant_ai_task_failed": "The AI Task entity did not return a usable answer within 60 seconds. Try again, or use the copy-and-paste assistant."
     },
     "abort": {
       "already_configured": "This integration is already set up.",
@@ -647,6 +662,15 @@
     },
     "assistant_too_many": {
       "message": "The reply lists more than 12 items. Ask the assistant for at most 12 settings and paste again."
+    },
+    "assistant_one_source": {
+      "message": "Fill either the reply field or the AI Task entity, not both."
+    },
+    "assistant_ai_task_unavailable": {
+      "message": "No AI Task entity that can generate data is available. Choose another entity or use the copy-and-paste assistant."
+    },
+    "assistant_ai_task_failed": {
+      "message": "The AI Task entity did not return a usable answer within 60 seconds. Try again, or use the copy-and-paste assistant."
     }
   },
   "options": {
@@ -1835,6 +1859,7 @@
         "description": "{stage_banner}\n\nSuggestions may be wrong, and every change is yours to review before anything is saved. When copying and pasting, only the redacted configuration brief leaves Home Assistant to whichever assistant you paste it into. Comfort and hot-water temperatures are never proposed.\n\n{summary}",
         "data": {
           "assistant_answer": "Assistant JSON reply",
+          "ai_task_entity": "AI Task entity",
           "after_save": "After saving",
           "dhw_daily_consumption": "Hot water used per day",
           "dhw_cooling_rate": "Tank heat loss (learned)",
@@ -1889,6 +1914,7 @@
         },
         "data_description": {
           "assistant_answer": "Copy the prompt above into your AI assistant, paste its hpo-suggest/1 JSON reply here (at most 12 items), and submit to review each proposed change. Leave empty to go back.",
+          "ai_task_entity": "Instead of pasting, pick an AI Task entity to ask directly. Home Assistant sends the text shown here to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention. Fill either this or the reply field, not both.",
           "after_save": "Saving writes through immediately; this chooses where the dialog goes next.",
           "dhw_daily_consumption": "Roughly how many litres of hot water your household uses per day. Used to work out how much to store before each period.",
           "dhw_cooling_rate": "How fast the tank cools when nobody uses hot water, measured at 45 °C in a 20 °C room. This is only a starting point: the integration measures your tank's actual cooling and refines it automatically. A tank that holds heat well can be charged further ahead of time, so more of the heating lands in cheap hours.",
@@ -2002,7 +2028,10 @@
       "pv_forecast_no_unit": "That forecast series has no recognised power or energy unit (W, kW, MW, mW, Wh, kWh or MWh). Set forecast_unit or unit_of_measurement on the sensor.",
       "assistant_bad_format": "That reply could not be read as an hpo-suggest/1 JSON object. Paste the assistant's JSON reply and try again, or leave it empty to go back.",
       "assistant_too_many": "The reply lists more than 12 items. Ask the assistant for at most 12 settings and paste again.",
-      "assistant_brief_failed": "Could not build the tuning brief for this configuration; verify stored values and try again."
+      "assistant_brief_failed": "Could not build the tuning brief for this configuration; verify stored values and try again.",
+      "assistant_one_source": "Fill either the reply field or the AI Task entity, not both.",
+      "assistant_ai_task_unavailable": "No AI Task entity that can generate data is available. Choose another entity or use the copy-and-paste assistant.",
+      "assistant_ai_task_failed": "The AI Task entity did not return a usable answer within 60 seconds. Try again, or use the copy-and-paste assistant."
     },
     "abort": {
       "factory_reset_done": "Reset done. The integration has reloaded and is planning again. To undo the reset, run the Restore learned snapshot action.",
@@ -3322,7 +3351,11 @@
         },
         "answer": {
           "name": "Assistant reply",
-          "description": "The assistant's hpo-suggest/1 JSON response (up to 12 setting items)."
+          "description": "The assistant's hpo-suggest/1 JSON response (up to 12 setting items). Give exactly one of answer and ai_task_entity."
+        },
+        "ai_task_entity": {
+          "name": "AI Task entity",
+          "description": "Ask this AI Task entity instead of passing an answer. Give exactly one of answer and ai_task_entity. Home Assistant sends the text shown here to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention."
         },
         "stage": {
           "name": "Stage for Configure",
diff --git a/custom_components/heatpump_optimizer/translations/fi.json b/custom_components/heatpump_optimizer/translations/fi.json
index b21ca172a1..894272c23e 100644
--- a/custom_components/heatpump_optimizer/translations/fi.json
+++ b/custom_components/heatpump_optimizer/translations/fi.json
@@ -290,6 +290,7 @@
         "menu_options": {
           "quick_setup": "Pika-asennus (suositus)",
           "assistant_setup": "Tekoälyavusteinen määritys",
+          "assistant_setup_ai_task": "Tekoälyavusteinen määritys AI Task -entiteetillä",
           "temperature": "Jatka asennusta",
           "finish_now": "Viimeistele asennus nyt"
         }
@@ -387,6 +388,18 @@
         "data_description": {
           "assistant_answer": "Kopioi yllä oleva kehote tekoälyavustajalle, liitä sen hpo-suggest/1 JSON-vastaus tähän (enintään 12 kohtaa) ja lähetä esitäyttääksesi pika-asetuksen. Jätä tyhjäksi palataksesi."
         }
+      },
+      "assistant_setup_ai_task": {
+        "title": "Tekoälyavusteinen määritys entiteetin kautta",
+        "description": "Ehdotukset voivat olla virheellisiä. Tarkistat jokaisen arvon seuraavassa vaiheessa ennen kuin mitään tallennetaan. Home Assistant lähettää tässä näytetyn tekstin ja kirjoittamasi kuvauksen valitsemallesi AI Task -entiteetille; sen palveluntarjoaja tai oma paikallinen mallisi vastaanottaa sen ja soveltaa omaa säilytysaikaansa. Mukavuus- ja käyttövesilämpötiloja ei koskaan ehdoteta.\n\n{summary}",
+        "data": {
+          "assistant_notes": "Kuvaile talosi (valinnainen)",
+          "ai_task_entity": "AI Task -entiteetti"
+        },
+        "data_description": {
+          "assistant_notes": "Vapaa teksti, joka lisätään yllä olevaan kehotteeseen, esimerkiksi kerrokset, lämmitetty ala, lämmönluovuttimet. Ei tallenneta.",
+          "ai_task_entity": "Home Assistant lähettää tässä näytetyn tekstin ja kirjoittamasi kuvauksen valitsemallesi AI Task -entiteetille; sen palveluntarjoaja tai oma paikallinen mallisi vastaanottaa sen ja soveltaa omaa säilytysaikaansa. Jätä tyhjäksi palataksesi."
+        }
       }
     },
     "error": {
@@ -411,7 +424,9 @@
       "prefill_device_unreadable": "Laitetta ei voitu lukea. Sen integraatiolle ei ole vielä määritystä täällä, tai mikään sen entiteeteistä ei sisällä arvoa. Jätä laite tyhjäksi ohittaaksesi esitäytön ja jatkaaksesi asennusta; Modbus-paketin etuliitereitti on asetussivulla kohdassa Esitäytä lämpöpumppulaitteesta.",
       "heat_curve_entity_in_use": "Lämmityskäyrän siirtymäentiteettiin kirjoittaa jo optimoija toiseen tarkoitukseen (asetusarvo, venttiili, kompressori tai tila). Valitse jollekin niistä eri entiteetti.",
       "assistant_bad_format": "Vastausta ei voitu lukea hpo-suggest/1 JSON-objektina. Liitä avustajan JSON-vastaus uudelleen tai jätä kenttä tyhjäksi palataksesi.",
-      "assistant_too_many": "Vastauksessa on yli 12 kohtaa. Pyydä avustajalta enintään 12 asetusta ja liitä vastaus uudelleen."
+      "assistant_too_many": "Vastauksessa on yli 12 kohtaa. Pyydä avustajalta enintään 12 asetusta ja liitä vastaus uudelleen.",
+      "assistant_ai_task_unavailable": "Dataa tuottamaan kykenevää AI Task -entiteettiä ei ole saatavilla. Valitse toinen entiteetti tai käytä kopioi ja liitä -avustajaa.",
+      "assistant_ai_task_failed": "AI Task -entiteetti ei palauttanut käyttökelpoista vastausta 60 sekunnissa. Yritä uudelleen tai käytä kopioi ja liitä -avustajaa."
     },
     "abort": {
       "already_configured": "Tämä integraatio on jo otettu käyttöön.",
@@ -647,6 +662,15 @@
     },
     "assistant_too_many": {
       "message": "Vastauksessa on yli 12 kohtaa. Pyydä avustajalta enintään 12 asetusta ja liitä vastaus uudelleen."
+    },
+    "assistant_one_source": {
+      "message": "Täytä joko vastauskenttä tai AI Task -entiteetti, älä molempia."
+    },
+    "assistant_ai_task_unavailable": {
+      "message": "Dataa tuottamaan kykenevää AI Task -entiteettiä ei ole saatavilla. Valitse toinen entiteetti tai käytä kopioi ja liitä -avustajaa."
+    },
+    "assistant_ai_task_failed": {
+      "message": "AI Task -entiteetti ei palauttanut käyttökelpoista vastausta 60 sekunnissa. Yritä uudelleen tai käytä kopioi ja liitä -avustajaa."
     }
   },
   "options": {
@@ -1835,6 +1859,7 @@
         "description": "{stage_banner}\n\nEhdotukset voivat olla virheellisiä, ja tarkistat jokaisen muutoksen ennen tallennusta. Kopioitaessa ja liitettäessä vain suodatettu määritystiivistelmä poistuu Home Assistantista valitsemaasi avustajaan. Mukavuus- tai käyttövesilämpötiloja ei ehdoteta koskaan.\n\n{summary}",
         "data": {
           "assistant_answer": "Avustajan JSON-vastaus",
+          "ai_task_entity": "AI Task -entiteetti",
           "after_save": "Tallennuksen jälkeen",
           "dhw_daily_consumption": "Päivittäin käytetty lämmin vesi",
           "dhw_cooling_rate": "Varaajan lämpöhäviö (opittu)",
@@ -1889,6 +1914,7 @@
         },
         "data_description": {
           "assistant_answer": "Kopioi yllä oleva kehote tekoälyavustajalle, liitä sen hpo-suggest/1 JSON-vastaus tähän (enintään 12 kohtaa) ja lähetä tarkistaaksesi ehdotetut muutokset. Jätä tyhjäksi palataksesi.",
+          "ai_task_entity": "Liittämisen sijaan valitse AI Task -entiteetti kysyäksesi suoraan. Home Assistant lähettää tässä näytetyn tekstin valitsemallesi AI Task -entiteetille; sen palveluntarjoaja tai oma paikallinen mallisi vastaanottaa sen ja soveltaa omaa säilytysaikaansa. Täytä joko tämä tai vastauskenttä, älä molempia.",
           "after_save": "Tallennus kirjoitetaan heti; tämä valitsee, minne dialogi siirtyy seuraavaksi.",
           "dhw_daily_consumption": "Suunnilleen kuinka monta litraa lämmintä vettä kotitaloutesi käyttää päivässä. Käytetään laskemaan, kuinka paljon varastoidaan ennen kutakin jaksoa.",
           "dhw_cooling_rate": "Kuinka nopeasti varaaja jäähtyy, kun kukaan ei käytä lämmintä vettä, mitattuna 45 °C:ssa 20 °C:n huoneessa. Tämä on vain lähtökohta: integraatio mittaa varaajasi todellisen jäähtymisen ja tarkentaa arvoa automaattisesti. Lämpöä hyvin pitävä varaaja voidaan ladata pidemmälle etukäteen, jolloin suurempi osa lämmityksestä osuu edullisiin tunteihin.",
@@ -2002,7 +2028,10 @@
       "pv_forecast_no_unit": "Ennustesarjalla ei ole tunnistettavaa teho- tai energiayksikköä (W, kW, MW, mW, Wh, kWh tai MWh). Aseta anturille forecast_unit tai unit_of_measurement.",
       "assistant_bad_format": "Vastausta ei voitu lukea hpo-suggest/1 JSON-objektina. Liitä avustajan JSON-vastaus uudelleen tai jätä kenttä tyhjäksi palataksesi.",
       "assistant_too_many": "Vastauksessa on yli 12 kohtaa. Pyydä avustajalta enintään 12 asetusta ja liitä vastaus uudelleen.",
-      "assistant_brief_failed": "Tiivistelmää ei voitu muodostaa tälle kokoonpanolle; tarkista tallennetut arvot ja yritä uudelleen."
+      "assistant_brief_failed": "Tiivistelmää ei voitu muodostaa tälle kokoonpanolle; tarkista tallennetut arvot ja yritä uudelleen.",
+      "assistant_one_source": "Täytä joko vastauskenttä tai AI Task -entiteetti, älä molempia.",
+      "assistant_ai_task_unavailable": "Dataa tuottamaan kykenevää AI Task -entiteettiä ei ole saatavilla. Valitse toinen entiteetti tai käytä kopioi ja liitä -avustajaa.",
+      "assistant_ai_task_failed": "AI Task -entiteetti ei palauttanut käyttökelpoista vastausta 60 sekunnissa. Yritä uudelleen tai käytä kopioi ja liitä -avustajaa."
     },
     "abort": {
       "factory_reset_done": "Palautus tehty. Integraatio on ladattu uudelleen ja suunnittelee taas. Peruuttaaksesi palautuksen suorita toiminto Palauta opittu tilannekuva.",
@@ -3322,7 +3351,11 @@
         },
         "answer": {
           "name": "Avustajan vastaus",
-          "description": "Avustajan hpo-suggest/1 JSON-vastaus (enintään 12 kohtaa)."
+          "description": "Avustajan hpo-suggest/1 JSON-vastaus (enintään 12 kohtaa). Anna täsmälleen yksi kentistä answer ja ai_task_entity."
+        },
+        "ai_task_entity": {
+          "name": "AI Task -entiteetti",
+          "description": "Kysy tältä AI Task -entiteetiltä vastauksen antamisen sijaan. Anna täsmälleen yksi kentistä answer ja ai_task_entity. Home Assistant lähettää tässä näytetyn tekstin valitsemallesi AI Task -entiteetille; sen palveluntarjoaja tai oma paikallinen mallisi vastaanottaa sen ja soveltaa omaa säilytysaikaansa."
         },
         "stage": {
           "name": "Valmistele Määritä-näkymään",
diff --git a/custom_components/heatpump_optimizer/translations/nb.json b/custom_components/heatpump_optimizer/translations/nb.json
index 9d50eaf083..605123c780 100644
--- a/custom_components/heatpump_optimizer/translations/nb.json
+++ b/custom_components/heatpump_optimizer/translations/nb.json
@@ -290,6 +290,7 @@
         "menu_options": {
           "quick_setup": "Hurtigoppsett (anbefalt)",
           "assistant_setup": "AI-oppsettsassistent",
+          "assistant_setup_ai_task": "AI-oppsettsassistent med en AI Task-entitet",
           "temperature": "Fortsett oppsettet",
           "finish_now": "Fullfør oppsettet nå"
         }
@@ -387,6 +388,18 @@
         "data_description": {
           "assistant_answer": "Kopier ledeteksten ovenfor inn i AI-assistenten, lim inn JSON-svaret i formatet hpo-suggest/1 her (høyst 12 punkter), og send inn for å forhåndsutfylle Hurtigoppsett. La stå tomt for å gå tilbake."
         }
+      },
+      "assistant_setup_ai_task": {
+        "title": "AI-oppsettsassistent via en entitet",
+        "description": "Forslagene kan være feil. Du går gjennom hver verdi i neste steg før noe lagres. Home Assistant sender teksten som vises her og beskrivelsen du skriver til AI Task-entiteten du velger; leverandøren, eller din egen lokale modell, mottar den og bruker sin egen lagringstid. Komfort- og varmtvannstemperaturer foreslås aldri.\n\n{summary}",
+        "data": {
+          "assistant_notes": "Beskriv huset ditt (valgfritt)",
+          "ai_task_entity": "AI Task-entitet"
+        },
+        "data_description": {
+          "assistant_notes": "Fritekst som legges til i ledeteksten ovenfor, for eksempel etasjer, oppvarmet areal, varmeavgivere. Lagres ikke.",
+          "ai_task_entity": "Home Assistant sender teksten som vises her og beskrivelsen du skriver til AI Task-entiteten du velger; leverandøren, eller din egen lokale modell, mottar den og bruker sin egen lagringstid. La stå tomt for å gå tilbake."
+        }
       }
     },
     "error": {
@@ -411,7 +424,9 @@
       "prefill_device_unreadable": "Den enheten kunne ikke leses. Integrasjonen har ingen tilordning her ennå, eller ingen av entitetene har en verdi. La enheten stå tom for å hoppe over forhåndsutfyllingen og fortsette oppsettet; Modbus-pakkeprefikset finnes på alternativsiden, under Forhåndsutfyll fra en varmepumpeenhet.",
       "heat_curve_entity_in_use": "Entiteten for varmekurveforskyvning skrives allerede av optimalisereren til et annet formål (et settpunkt, ventilen, kompressoren eller modusen). Velg en annen entitet for en av dem.",
       "assistant_bad_format": "Svaret kunne ikke leses som et hpo-suggest/1 JSON-objekt. Lim inn assistentens JSON-svar på nytt, eller la feltet stå tomt for å gå tilbake.",
-      "assistant_too_many": "Svaret inneholder flere enn 12 punkter. Be assistenten om høyst 12 innstillinger og lim inn på nytt."
+      "assistant_too_many": "Svaret inneholder flere enn 12 punkter. Be assistenten om høyst 12 innstillinger og lim inn på nytt.",
+      "assistant_ai_task_unavailable": "Ingen AI Task-entitet som kan generere data er tilgjengelig. Velg en annen entitet eller bruk kopier-og-lim-inn-assistenten.",
+      "assistant_ai_task_failed": "AI Task-entiteten ga ikke noe brukbart svar innen 60 sekunder. Prøv igjen, eller bruk kopier-og-lim-inn-assistenten."
     },
     "abort": {
       "already_configured": "Denne integrasjonen er allerede satt opp.",
@@ -647,6 +662,15 @@
     },
     "assistant_too_many": {
       "message": "Svaret inneholder flere enn 12 punkter. Be assistenten om høyst 12 innstillinger og lim inn på nytt."
+    },
+    "assistant_one_source": {
+      "message": "Fyll ut enten svarfeltet eller AI Task-entiteten, ikke begge."
+    },
+    "assistant_ai_task_unavailable": {
+      "message": "Ingen AI Task-entitet som kan generere data er tilgjengelig. Velg en annen entitet eller bruk kopier-og-lim-inn-assistenten."
+    },
+    "assistant_ai_task_failed": {
+      "message": "AI Task-entiteten ga ikke noe brukbart svar innen 60 sekunder. Prøv igjen, eller bruk kopier-og-lim-inn-assistenten."
     }
   },
   "options": {
@@ -1835,6 +1859,7 @@
         "description": "{stage_banner}\n\nForslag kan være feil, og du gjennomgår hver endring før noe lagres. Ved kopiering og liming forlater bare det redigerte konfigurasjonssammendraget Home Assistant til assistenten du limer det inn i. Komfort- og varmtvannstemperaturer foreslås aldri.\n\n{summary}",
         "data": {
           "assistant_answer": "Assistentens JSON-svar",
+          "ai_task_entity": "AI Task-entitet",
           "after_save": "Etter lagring",
           "dhw_daily_consumption": "Varmtvann brukt per dag",
           "dhw_cooling_rate": "Varmetap i tanken (lært)",
@@ -1889,6 +1914,7 @@
         },
         "data_description": {
           "assistant_answer": "Kopier ledeteksten ovenfor inn i AI-assistenten, lim inn JSON-svaret i formatet hpo-suggest/1 her (høyst 12 punkter), og send inn for å gjennomgå foreslåtte endringer. La stå tomt for å gå tilbake.",
+          "ai_task_entity": "Velg en AI Task-entitet for å spørre direkte i stedet for å lime inn. Home Assistant sender teksten som vises her til AI Task-entiteten du velger; leverandøren, eller din egen lokale modell, mottar den og bruker sin egen lagringstid. Fyll ut enten dette eller svarfeltet, ikke begge.",
           "after_save": "Lagring skrives umiddelbart; dette velger hvor dialogen går videre.",
           "dhw_daily_consumption": "Omtrent hvor mange liter varmtvann husstanden bruker per dag. Brukes til å regne ut hvor mye som skal lagres før hver periode.",
           "dhw_cooling_rate": "Hvor raskt tanken kjøles ned når ingen bruker varmtvann, målt ved 45 °C i et rom på 20 °C. Dette er bare et utgangspunkt: integrasjonen måler tankens faktiske nedkjøling og finjusterer verdien automatisk. En tank som holder godt på varmen kan lades lenger i forveien, slik at mer av oppvarmingen havner i billige timer.",
@@ -2002,7 +2028,10 @@
       "pv_forecast_no_unit": "Prognoseserien mangler en gjenkjent effekt- eller energienhet (W, kW, MW, mW, Wh, kWh eller MWh). Sett forecast_unit eller unit_of_measurement på sensoren.",
       "assistant_bad_format": "Svaret kunne ikke leses som et hpo-suggest/1 JSON-objekt. Lim inn assistentens JSON-svar på nytt, eller la feltet stå tomt for å gå tilbake.",
       "assistant_too_many": "Svaret inneholder flere enn 12 punkter. Be assistenten om høyst 12 innstillinger og lim inn på nytt.",
-      "assistant_brief_failed": "Kunne ikke lage konfigurasjonssammendraget for gjeldende oppsett; kontroller lagrede verdier og prøv igjen."
+      "assistant_brief_failed": "Kunne ikke lage konfigurasjonssammendraget for gjeldende oppsett; kontroller lagrede verdier og prøv igjen.",
+      "assistant_one_source": "Fyll ut enten svarfeltet eller AI Task-entiteten, ikke begge.",
+      "assistant_ai_task_unavailable": "Ingen AI Task-entitet som kan generere data er tilgjengelig. Velg en annen entitet eller bruk kopier-og-lim-inn-assistenten.",
+      "assistant_ai_task_failed": "AI Task-entiteten ga ikke noe brukbart svar innen 60 sekunder. Prøv igjen, eller bruk kopier-og-lim-inn-assistenten."
     },
     "abort": {
       "factory_reset_done": "Tilbakestillingen er ferdig. Integrasjonen har lastet på nytt og planlegger igjen. For å angre tilbakestillingen, kjør handlingen Gjenopprett lært øyeblikksbilde.",
@@ -3322,7 +3351,11 @@
         },
         "answer": {
           "name": "Assistentens svar",
-          "description": "Assistentens hpo-suggest/1 JSON-svar (opptil 12 innstillingspunkter)."
+          "description": "Assistentens hpo-suggest/1 JSON-svar (opptil 12 innstillingspunkter). Oppgi nøyaktig ett av answer og ai_task_entity."
+        },
+        "ai_task_entity": {
+          "name": "AI Task-entitet",
+          "description": "Spør denne AI Task-entiteten i stedet for å sende et svar. Oppgi nøyaktig ett av answer og ai_task_entity. Home Assistant sender teksten som vises her til AI Task-entiteten du velger; leverandøren, eller din egen lokale modell, mottar den og bruker sin egen lagringstid."
         },
         "stage": {
           "name": "Klargjør for Konfigurer",
diff --git a/custom_components/heatpump_optimizer/translations/sv.json b/custom_components/heatpump_optimizer/translations/sv.json
index a3a9fd6296..32c1938a6b 100644
--- a/custom_components/heatpump_optimizer/translations/sv.json
+++ b/custom_components/heatpump_optimizer/translations/sv.json
@@ -290,6 +290,7 @@
         "menu_options": {
           "quick_setup": "Snabb installation (rekommenderas)",
           "assistant_setup": "AI-installationsassistent",
+          "assistant_setup_ai_task": "AI-installationsassistent med en AI Task-entitet",
           "temperature": "Fortsätt installationen",
           "finish_now": "Avsluta installationen nu"
         }
@@ -387,6 +388,18 @@
         "data_description": {
           "assistant_answer": "Kopiera prompten ovan till din AI-assistent, klistra in dess JSON-svar i formatet hpo-suggest/1 här (högst 12 poster) och skicka för att förfylla Snabbinstallation. Lämna tomt för att gå tillbaka."
         }
+      },
+      "assistant_setup_ai_task": {
+        "title": "AI-installationsassistent via en entitet",
+        "description": "Förslagen kan vara felaktiga. Du granskar varje värde i nästa steg innan något sparas. Home Assistant skickar texten som visas här och beskrivningen du skriver till den AI Task-entitet du väljer; dess leverantör, eller din egen lokala modell, tar emot den och tillämpar sin egen lagringstid. Komfort- och varmvattentemperaturer föreslås aldrig.\n\n{summary}",
+        "data": {
+          "assistant_notes": "Beskriv ditt hus (valfritt)",
+          "ai_task_entity": "AI Task-entitet"
+        },
+        "data_description": {
+          "assistant_notes": "Fritext som läggs till i prompten ovan, till exempel våningar, uppvärmd yta, värmeavgivare. Sparas inte.",
+          "ai_task_entity": "Home Assistant skickar texten som visas här och beskrivningen du skriver till den AI Task-entitet du väljer; dess leverantör, eller din egen lokala modell, tar emot den och tillämpar sin egen lagringstid. Lämna tomt för att gå tillbaka."
+        }
       }
     },
     "error": {
@@ -411,7 +424,9 @@
       "prefill_device_unreadable": "Enheten kunde inte läsas. Dess integration har ingen mappning här ännu, eller så har ingen av dess entiteter något värde. Lämna enheten tom för att hoppa över förifyllningen och fortsätta installationen; vägen via Modbus-paketets prefix finns på sidan Inställningar, under Förifyll från en värmepumpsenhet.",
       "heat_curve_entity_in_use": "Entiteten för värmekurvans förskjutning skrivs redan av optimeraren för ett annat syfte (ett börvärde, ventilen, kompressorn eller driftläget). Välj en annan entitet för en av dem.",
       "assistant_bad_format": "Svaret kunde inte tolkas som ett hpo-suggest/1 JSON-objekt. Klistra in assistentens JSON-svar och försök igen, eller lämna fältet tomt för att gå tillbaka.",
-      "assistant_too_many": "Svaret innehåller fler än 12 poster. Be assistenten om högst 12 inställningar och klistra in igen."
+      "assistant_too_many": "Svaret innehåller fler än 12 poster. Be assistenten om högst 12 inställningar och klistra in igen.",
+      "assistant_ai_task_unavailable": "Ingen AI Task-entitet som kan generera data är tillgänglig. Välj en annan entitet eller använd kopiera-och-klistra-assistenten.",
+      "assistant_ai_task_failed": "AI Task-entiteten returnerade inget användbart svar inom 60 sekunder. Försök igen, eller använd kopiera-och-klistra-assistenten."
     },
     "abort": {
       "already_configured": "Den här integrationen är redan konfigurerad.",
@@ -647,6 +662,15 @@
     },
     "assistant_too_many": {
       "message": "Svaret innehåller fler än 12 poster. Be assistenten om högst 12 inställningar och klistra in igen."
+    },
+    "assistant_one_source": {
+      "message": "Fyll i antingen svarsfältet eller AI Task-entiteten, inte båda."
+    },
+    "assistant_ai_task_unavailable": {
+      "message": "Ingen AI Task-entitet som kan generera data är tillgänglig. Välj en annan entitet eller använd kopiera-och-klistra-assistenten."
+    },
+    "assistant_ai_task_failed": {
+      "message": "AI Task-entiteten returnerade inget användbart svar inom 60 sekunder. Försök igen, eller använd kopiera-och-klistra-assistenten."
     }
   },
   "options": {
@@ -1835,6 +1859,7 @@
         "description": "{stage_banner}\n\nFörslag kan vara felaktiga och du granskar varje ändring innan något sparas. Vid kopiera och klistra in lämnar endast den redigerade konfigurationstexten Home Assistant till den assistent du klistrar in den i. Komfort- och varmvattentemperaturer föreslås aldrig.\n\n{summary}",
         "data": {
           "assistant_answer": "Assistentens JSON-svar",
+          "ai_task_entity": "AI Task-entitet",
           "after_save": "Efter sparande",
           "dhw_daily_consumption": "Varmvatten per dygn",
           "dhw_cooling_rate": "Beredarens värmeförlust (inlärd)",
@@ -1889,6 +1914,7 @@
         },
         "data_description": {
           "assistant_answer": "Kopiera prompten ovan till din AI-assistent, klistra in dess JSON-svar i formatet hpo-suggest/1 här (högst 12 poster) och skicka för att granska föreslagna ändringar. Lämna tomt för att gå tillbaka.",
+          "ai_task_entity": "Välj en AI Task-entitet för att fråga direkt i stället för att klistra in. Home Assistant skickar texten som visas här till den AI Task-entitet du väljer; dess leverantör, eller din egen lokala modell, tar emot den och tillämpar sin egen lagringstid. Fyll i antingen detta eller svarsfältet, inte båda.",
           "after_save": "Sparandet slår igenom direkt; detta val avgör vart dialogen går näst.",
           "dhw_daily_consumption": "Ungefär hur många liter varmvatten hushållet använder per dygn. Används för att räkna ut hur mycket som behöver lagras före varje period.",
           "dhw_cooling_rate": "Hur snabbt beredaren svalnar när ingen använder varmvatten, mätt vid 45 °C i ett 20-gradigt rum. Detta är bara en startpunkt: integrationen mäter beredarens faktiska avsvalning och justerar värdet automatiskt. En beredare som håller värmen väl kan laddas längre i förväg, så att mer av uppvärmningen hamnar på billiga timmar.",
@@ -2002,7 +2028,10 @@
       "pv_forecast_no_unit": "Prognosserien saknar en godkänd effekt- eller energienhet (W, kW, MW, mW, Wh, kWh eller MWh). Ange forecast_unit eller unit_of_measurement på sensorn.",
       "assistant_bad_format": "Svaret kunde inte tolkas som ett hpo-suggest/1 JSON-objekt. Klistra in assistentens JSON-svar och försök igen, eller lämna fältet tomt för att gå tillbaka.",
       "assistant_too_many": "Svaret innehåller fler än 12 poster. Be assistenten om högst 12 inställningar och klistra in igen.",
-      "assistant_brief_failed": "Kunde inte skapa inställningsunderlaget för denna konfiguration; kontrollera sparade värden och försök igen."
+      "assistant_brief_failed": "Kunde inte skapa inställningsunderlaget för denna konfiguration; kontrollera sparade värden och försök igen.",
+      "assistant_one_source": "Fyll i antingen svarsfältet eller AI Task-entiteten, inte båda.",
+      "assistant_ai_task_unavailable": "Ingen AI Task-entitet som kan generera data är tillgänglig. Välj en annan entitet eller använd kopiera-och-klistra-assistenten.",
+      "assistant_ai_task_failed": "AI Task-entiteten returnerade inget användbart svar inom 60 sekunder. Försök igen, eller använd kopiera-och-klistra-assistenten."
     },
     "abort": {
       "factory_reset_done": "Återställningen är klar. Integrationen har laddats om och planerar igen. Kör åtgärden Återställ inlärd ögonblicksbild för att ångra återställningen.",
@@ -3322,7 +3351,11 @@
         },
         "answer": {
           "name": "Assistentens svar",
-          "description": "Assistentens JSON-svar i formatet hpo-suggest/1 (högst 12 inställningsposter)."
+          "description": "Assistentens JSON-svar i formatet hpo-suggest/1 (högst 12 inställningsposter). Ange exakt ett av answer och ai_task_entity."
+        },
+        "ai_task_entity": {
+          "name": "AI Task-entitet",
+          "description": "Fråga denna AI Task-entitet i stället för att ange ett svar. Ange exakt ett av answer och ai_task_entity. Home Assistant skickar texten som visas här till den AI Task-entitet du väljer; dess leverantör, eller din egen lokala modell, tar emot den och tillämpar sin egen lagringstid."
         },
         "stage": {
           "name": "Förbered för Konfigurera",
diff --git a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
index 5fc8378c7f..657fe4b1c0 100644
--- a/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
+++ b/custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
@@ -337,6 +337,9 @@ const STRINGS = {
     "setup.assistant_unchanged_head": "Already at suggested value",
     "setup.assistant_empty": "No changes to apply.",
     "setup.assistant_applied": "Proposal staged for 5 minutes. Opening settings — press Configure to review and save.",
+    "setup.assistant_ai_task_label": "Or ask an AI Task entity",
+    "setup.assistant_btn_ask": "Ask",
+    "setup.assistant_ai_task_disclaimer": "Home Assistant sends the text shown here to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention.",
     "setup.assistant_err": "Could not run assistant action: {err}",
     "savings.col_month": "Month",
     "savings.col_baseline": "Baseline",
@@ -1314,6 +1317,9 @@ const STRINGS = {
     "setup.assistant_unchanged_head": "Redan som föreslaget",
     "setup.assistant_empty": "Inga ändringar att tillämpa.",
     "setup.assistant_applied": "Förslag förberett i 5 minuter. Öppnar inställningar — tryck på Konfigurera för att granska och spara.",
+    "setup.assistant_ai_task_label": "Eller fråga en AI Task-entitet",
+    "setup.assistant_btn_ask": "Fråga",
+    "setup.assistant_ai_task_disclaimer": "Home Assistant skickar texten som visas här till den AI Task-entitet du väljer; dess leverantör, eller din egen lokala modell, tar emot den och tillämpar sin egen lagringstid.",
     "setup.assistant_err": "Kunde inte köra assistentåtgärden: {err}",
     "savings.col_month": "Månad",
     "savings.col_baseline": "Referens",
@@ -2229,6 +2235,9 @@ const STRINGS = {
     "setup.assistant_unchanged_head": "Bereits wie vorgeschlagen",
     "setup.assistant_empty": "Keine Änderungen anzuwenden.",
     "setup.assistant_applied": "Vorschlag 5 Minuten vorgemerkt. Einstellungen werden geöffnet — tippen Sie auf Konfigurieren.",
+    "setup.assistant_ai_task_label": "Oder eine AI-Task-Entität fragen",
+    "setup.assistant_btn_ask": "Fragen",
+    "setup.assistant_ai_task_disclaimer": "Home Assistant sendet den hier gezeigten Text an die von Ihnen gewählte AI-Task-Entität; deren Anbieter oder Ihr eigenes lokales Modell erhält ihn und wendet eigene Aufbewahrungsfristen an.",
     "setup.assistant_err": "Assistentenaktion fehlgeschlagen: {err}",
     "savings.col_month": "Monat",
     "savings.col_baseline": "Referenz",
@@ -2974,6 +2983,9 @@ const STRINGS = {
     "setup.assistant_unchanged_head": "Jo ehdotetussa arvossa",
     "setup.assistant_empty": "Ei sovellettavia muutoksia.",
     "setup.assistant_applied": "Ehdotus valmisteltu 5 minuutiksi. Avataan asetukset — paina Määritä tarkistaaksesi ja tallentaaksesi.",
+    "setup.assistant_ai_task_label": "Tai kysy AI Task -entiteetiltä",
+    "setup.assistant_btn_ask": "Kysy",
+    "setup.assistant_ai_task_disclaimer": "Home Assistant lähettää tässä näytetyn tekstin valitsemallesi AI Task -entiteetille; sen palveluntarjoaja tai oma paikallinen mallisi vastaanottaa sen ja noudattaa omaa säilytysaikaansa.",
     "setup.assistant_err": "Avustajan toiminto epäonnistui: {err}",
     "savings.col_month": "Kuukausi",
     "savings.col_baseline": "Vertailukohta",
@@ -3710,6 +3722,9 @@ const STRINGS = {
     "setup.assistant_unchanged_head": "Allerede som foreslått",
     "setup.assistant_empty": "Ingen endringer å bruke.",
     "setup.assistant_applied": "Forslag klargjort i 5 minutter. Åpner innstillinger — trykk Konfigurer for å gjennomgå og lagre.",
+    "setup.assistant_ai_task_label": "Eller spør en AI Task-entitet",
+    "setup.assistant_btn_ask": "Spør",
+    "setup.assistant_ai_task_disclaimer": "Home Assistant sender teksten som vises her til AI Task-entiteten du velger; leverandøren, eller din egen lokale modell, mottar den og bruker sin egen lagringstid.",
     "setup.assistant_err": "Kunne ikke kjøre assistenthandlingen: {err}",
     "savings.col_month": "Måned",
     "savings.col_baseline": "Referanse",
@@ -4446,6 +4461,9 @@ const STRINGS = {
     "setup.assistant_unchanged_head": "Allerede som foreslået",
     "setup.assistant_empty": "Ingen ændringer at anvende.",
     "setup.assistant_applied": "Forslag klargjort i 5 minutter. Åbner indstillinger — tryk på Konfigurér for at gennemgå og gemme.",
+    "setup.assistant_ai_task_label": "Eller spørg en AI Task-entitet",
+    "setup.assistant_btn_ask": "Spørg",
+    "setup.assistant_ai_task_disclaimer": "Home Assistant sender teksten vist her til den AI Task-entitet, du vælger; dens udbyder, eller din egen lokale model, modtager den og anvender sin egen opbevaringstid.",
     "setup.assistant_err": "Kunne ikke køre assistenthandlingen: {err}",
     "savings.col_month": "Måned",
     "savings.col_baseline": "Baseline",
@@ -14227,6 +14245,13 @@ const ASSISTANT_CSS = `
 .setup-assistant .asst-status { margin-top: 6px; font-size: var(--hpo-text-sm, 13px); color: var(--hpo-text, #212121); }
 `;
 
+function aiTaskEntities(hass) {
+  if (!hass || !hass.services || !hass.services.ai_task || !hass.services.ai_task.generate_data) return [];
+  return Object.keys(hass.states || {})
+    .filter((id) => id.startsWith("ai_task.") && (Number(hass.states[id].attributes?.supported_features) || 0) & 1)
+    .sort();
+}
+
 function setupAssistantHtml(host) {
   if (!isAdmin(host.hass)) return "";
   const res = host._asstResult;
@@ -14260,6 +14285,16 @@ function setupAssistantHtml(host) {
   const unchBlock = unchanged.length
     ? `<p class="asst-note"><strong>${escL("setup.assistant_unchanged_head")}:</strong> ${unchanged.map((k) => esc(String(k))).join(", ")}</p>`
     : "";
+  const aiEntities = aiTaskEntities(host.hass);
+  const aiBlock = aiEntities.length
+    ? `
+      <p class="asst-note">${escL("setup.assistant_ai_task_label")}</p>
+      <div class="asst-row">
+        <select class="asst-ai-entity">${aiEntities.map((id) => `<option value="${esc(id)}"${id === host._asstAiEntity ? " selected" : ""}>${esc(id)}</option>`).join("")}</select>
+        <button type="button" class="asst-btn asst-ask">${escL("setup.assistant_btn_ask")}</button>
+      </div>
+      <p class="asst-note">${escL("setup.assistant_ai_task_disclaimer")}</p>`
+    : "";
   const dark = Boolean(host.hass && host.hass.themes && host.hass.themes.darkMode);
   return `<style>${themeFallbacks(ASSISTANT_CSS, dark)}</style>
     <div class="setup-assistant">
@@ -14267,7 +14302,7 @@ function setupAssistantHtml(host) {
       <p class="asst-note">${escL("setup.assistant_disclaimer")}</p>
       <div class="asst-row">
         <button type="button" class="asst-btn asst-export">${escL("setup.assistant_btn_export")}</button>
-      </div>
+      </div>${aiBlock}
       ${host._asstPrompt ? `<pre class="asst-brief">${esc(host._asstPrompt)}</pre>` : ""}
       <textarea class="asst-answer" rows="5" placeholder="${escL("setup.assistant_answer_ph")}">${esc(host._asstAnswer || "")}</textarea>
       <div class="asst-row">
@@ -14292,6 +14327,7 @@ function attachSetupAssistant(host, root) {
   ta?.addEventListener("input", (ev) => {
     host._asstAnswer = (ev.target && ev.target.value) || "";
   });
+  const aiSel = box.querySelector(".asst-ai-entity");
   const call = async (svc, payload) => {
     const entryId = await configEntryId(host);
     const args = entryId ? { entry_id: entryId, ...payload } : payload;
@@ -14299,8 +14335,18 @@ function attachSetupAssistant(host, root) {
     return (res && res.response) || res || {};
   };
   const readAnswer = () => (ta && ta.value) || host._asstAnswer || "";
+  // Validate and Ask render the same result; the source decides what Apply re-sends.
+  const suggest = async (payload, source) => {
+    const out = await call("suggest_settings", payload);
+    host._asstResult = out;
+    host._asstSource = source;
+    host._asstStatus = (!(out.accepted || []).length && !(out.refused || []).length)
+      ? L("setup.assistant_empty") : "";
+    host._render();
+  };
   const runAction = async (ev, handler) => {
     stop(ev);
+    if (aiSel && aiSel.value) host._asstAiEntity = aiSel.value;
     try {
       await handler();
     } catch (err) {
@@ -14319,15 +14365,21 @@ function attachSetupAssistant(host, root) {
   wireAction(".asst-validate", async () => {
     const answer = readAnswer();
     host._asstAnswer = answer;
-    const out = await call("suggest_settings", { answer, stage: false });
-    host._asstResult = out;
-    host._asstStatus = (!(out.accepted || []).length && !(out.refused || []).length)
-      ? L("setup.assistant_empty") : "";
-    host._render();
+    await suggest({ answer, stage: false }, "paste");
+  });
+  wireAction(".asst-ask", async () => {
+    const entity = host._asstAiEntity || aiTaskEntities(host.hass)[0] || "";
+    await suggest({ ai_task_entity: entity, stage: false }, "ai_task");
   });
   if (host._asstResult && Array.isArray(host._asstResult.accepted) && host._asstResult.accepted.length) {
     box.querySelector(".asst-apply")?.addEventListener("click", (ev) => runAction(ev, async () => {
-      const out = await call("suggest_settings", { answer: readAnswer(), stage: true });
+      const answer = host._asstSource === "ai_task"
+        ? JSON.stringify({
+          format: "hpo-suggest/1",
+          items: host._asstResult.accepted.map((i) => ({ key: i.key, value: i.value, reason: i.reason })),
+        })
+        : readAnswer();
+      const out = await call("suggest_settings", { answer, stage: true });
       if (out && out.staged === false) {
         setStatus(L("setup.assistant_empty"));
         return;
diff --git a/dev/audit/rounds/round4/D6/claims.json b/dev/audit/rounds/round4/D6/claims.json
index d6f28397c2..80eb28dff5 100644
--- a/dev/audit/rounds/round4/D6/claims.json
+++ b/dev/audit/rounds/round4/D6/claims.json
@@ -965,9 +965,9 @@
  {
   "id": "C108",
   "source": "README.md + docs/*.md",
-  "claim": "every relative link resolves (112 links)",
+  "claim": "every relative link resolves (113 links)",
   "command": "PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py",
-  "result": "112 links, broken=[], of which removed-by-the-export=[]",
+  "result": "113 links, broken=[], of which removed-by-the-export=[]",
   "verdict": "true",
   "truth": ""
  },
diff --git a/dev/audit/rounds/round4/D6/claims.md b/dev/audit/rounds/round4/D6/claims.md
index bbdddc4df6..1df12075b5 100644
--- a/dev/audit/rounds/round4/D6/claims.md
+++ b/dev/audit/rounds/round4/D6/claims.md
@@ -111,7 +111,7 @@ Generated by `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.
 | C105 | `docs/automations.md` | the Power Headroom sensor appears once anything bounds the house -- a main fuse OR a capacity tariff -- and a tariff-only install reads 0.0 kW with limit_source='capacity tariff with no peak reference yet' until the month's first metering window closes; with neither it stays unavailable | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | no fuse + capacity tariff enabled -> {'available': True, 'limit_kw': 0.0, 'headroom_kw': 0.0, 'baseline_source': 'planned power only (no meter)', 'limit_source': 'capacity tariff with no peak reference yet'}; fuse only -> available=True; neither -> available=False | **true** |  |
 | C106 | `docs/automations.md` | Power Headroom is min(main fuse, capacity threshold) - current house draw, clamped at zero, in kW | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | fuse 20 A 3-phase -> limit_kw=13.8, headroom_kw=13.8, limit_source='main fuse' | **true** |  |
 | C107 | `README.md + docs/*.md + the card` | every entity id quoted in the documentation is an entity the platforms construct | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 9 distinct ids cited, not constructed=[] | **true** |  |
-| C108 | `README.md + docs/*.md` | every relative link resolves (112 links) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 112 links, broken=[], of which removed-by-the-export=[] | **true** |  |
+| C108 | `README.md + docs/*.md` | every relative link resolves (113 links) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 113 links, broken=[], of which removed-by-the-export=[] | **true** |  |
 | C109 | `README.md + docs/how-it-works.md` | the links to docs/audit-2026-08.md, docs/audit-2026-09.md and docs/backlog.md resolve | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | finder_wall in tools/audit/prepare_baseline.sh removes docs/audit-*.md, dev/archive/audits/audit-*.md and dev/archive/backlog.md; this tree cannot answer | **unverifiable** | not checkable in the export -- finder_wall removes docs/audit-*.md, dev/archive/audits/audit-*.md and dev/archive/backlog.md |
 | C110 | `README.md + docs/*.md` | every image the documentation embeds exists (21 images) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` | 21 images, missing=[] | **true** |  |
 | C111 | `README.md + docs/*.md` | every external link answers 200 to a HEAD request (22 links) | `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py --links` | not run: pass --links | **unverifiable** | re-run with --links |
diff --git a/dev/programme/delivery/4325.md b/dev/programme/delivery/4325.md
new file mode 100644
index 0000000000..755607e70c
--- /dev/null
+++ b/dev/programme/delivery/4325.md
@@ -0,0 +1 @@
+- [#4325](https://github.com/tvofi/heatpump_optimizer/pull/4325) — **open**, AI setup assistant: part 3 (R11-AI-SETUP-ASSISTANT-P3)
diff --git a/docs/configuration.md b/docs/configuration.md
index 9fa7543ce4..ebabfba4ef 100644
--- a/docs/configuration.md
+++ b/docs/configuration.md
@@ -85,7 +85,7 @@ whose controller takes nothing over MQTT never touches the topics.
 
 ### 3 · The finish menu — Finish setup now?
 
-After the optional sensors the flow asks **Finish setup now?** with four answers when adding a fresh entry: **Quick setup (recommended)**, **AI setup assistant**, **Continue setup** and **Finish setup now**. **Quick setup** and its pre-fill return to this menu; **AI setup assistant** exports a redacted setup brief and parses a pasted `hpo-suggest/1` JSON answer to pre-fill **Quick setup** with suggested values (suggestions may be wrong, you review them before saving, and comfort and hot-water temperatures are never proposed); **Continue setup** runs the screens numbered 4 to 7 below; **Finish setup now** goes to the review. Nothing else on this menu has fields of its own.
+After the optional sensors the flow asks **Finish setup now?** with four answers when adding a fresh entry: **Quick setup (recommended)**, **AI setup assistant**, **Continue setup** and **Finish setup now**, and a fifth, **AI setup assistant with an AI Task entity**, when Home Assistant has an AI Task entity that supports Generate data. **Quick setup** and its pre-fill return to this menu; **AI setup assistant** exports a redacted setup brief and parses a pasted `hpo-suggest/1` JSON answer to pre-fill **Quick setup** with suggested values (suggestions may be wrong, you review them before saving, and comfort and hot-water temperatures are never proposed); **Continue setup** runs the screens numbered 4 to 7 below; **Finish setup now** goes to the review. Nothing else on this menu has fields of its own.
 
 ### The Quick setup screen
 
@@ -149,6 +149,15 @@ Available from **Finish setup now?** when adding a new entry (see [AI setup assi
 |---|---|---|
 | Assistant JSON reply | *(empty)* | Paste the `hpo-suggest/1` JSON reply from an external AI assistant to pre-fill **Quick setup** with suggested values, or leave empty to return to **Finish setup now?**. |
 
+### AI setup assistant via an entity
+
+This is the same screen without the pasting: describe your house (optional, not stored), pick an **AI Task entity**, and the reply pre-fills **Quick setup** the same way. Leave the entity empty to go back. The entity is asked once per submit, with a 60-second limit; if it is unavailable or does not answer in time, the screen says so and nothing is saved.
+
+| Setting | Default | What it means |
+|---|---|---|
+| Describe your house (optional) | *(empty)* | Optional free text added to the prompt shown. Not stored. |
+| AI Task entity | *(empty)* | The entity to ask. Only entities that support Generate data are offered. Home Assistant sends the prompt shown and your description to it; its provider, or your own local model, receives it and applies its own retention. |
+
 ### 4 · Temperature settings
 
 The gap between your target and your minimum is what makes savings possible:
@@ -354,7 +363,7 @@ control, described once here rather than twenty-three times below:
 | Fuse and peak guards | Main fuse, the fuse cap, the live peak guard, the heat pump's silent mode |
 | Transfer fees and contract | DSO product, per-kWh fees, the fixed-contract comparison |
 | Heat curve control | MQTT topics, the offset entity, displace limits and the controller response time |
-| AI setup assistant | Copy a redacted brief to an external assistant and review pasted `hpo-suggest/1` suggestions before saving |
+| AI setup assistant | Copy a redacted brief to an external assistant, or ask an AI Task entity directly, and review the `hpo-suggest/1` suggestions before saving |
 | Reset to factory defaults | The settings, the learned values, or both, back to a fresh installation; undone by `restore_learned_snapshot` |
 
 ### Your system, as configured
@@ -1562,13 +1571,15 @@ Copies a redacted configuration brief and prompt for an external AI assistant an
 - **Suggestions may be wrong.** Verify every proposed value against your house and plant before saving.
 - **You review every change.** Leaving the review form unchanged or clearing proposed fields writes nothing.
 - **What leaves Home Assistant (copy/paste).** Only the redacted brief and prompt leave Home Assistant to whichever assistant you paste them into — never your Tibber token, entry name, coordinates, entity IDs, or personal entities.
+- **What leaves Home Assistant (AI Task entity).** Home Assistant sends the text shown here to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention. Nothing is sent unless you pick an entity and submit.
 - **No comfort or hot-water temperatures.** Comfort temperatures and domestic hot-water temperature set-points are never proposed (`not-suggestible`).
 
 | Setting | Default | What it means |
 |---|---|---|
 | Assistant JSON reply | *(empty)* | Paste the `hpo-suggest/1` JSON object from your external AI assistant (at most 12 items) and submit to review each proposed change. Leave empty to return to Advanced settings. |
+| AI Task entity | *(empty)* | Shown only when Home Assistant has an AI Task entity that supports Generate data. Pick one instead of pasting to ask it directly; fill either this or the reply field, not both. The same review follows. |
 
-As cited capability guidance (estimated, not a measured floor in this repository): any assistant producing one `hpo-suggest/1` JSON object works for copy/paste; for local or self-hosted models, size at least an 8k-token context window (estimated at ~3 bytes per token for the 12 kB prompt-plus-brief cap) and ~7B-parameter class or larger for JSON schema reliability.
+As cited capability guidance (estimated, not a measured floor in this repository): any assistant producing one `hpo-suggest/1` JSON object works for copy/paste; for local or self-hosted models, size at least an 8k-token context window (estimated at ~3 bytes per token for the 12 kB prompt-plus-brief cap) and ~7B-parameter class or larger for JSON schema reliability. An AI Task entity must support Generate data and honour a structured output, and each request has a 60-second limit; the context and model-size figures remain estimates.
 
 ### Reset to factory defaults
 
@@ -1712,7 +1723,7 @@ or is not loaded — fails with a validation error rather than doing nothing.
 | `debug_collect` | `action` (required), `entry_id` | optional |
 | `set_boost` | `channel` (required), `duration` or `extend`, `active`, `block`, `entry_id` | — |
 | `export_tuning_brief` | `entry_id` | always |
-| `suggest_settings` | `answer` (required), `stage`, `entry_id` | always |
+| `suggest_settings` | `answer`, `ai_task_entity` (exactly one of the two), `stage`, `entry_id` | always |
 
 **`run_optimization`** fetches prices and weather and re-solves the 24-hour plan
 immediately. The **Optimize Now** button does the same thing. A run that cannot
@@ -1896,7 +1907,7 @@ the option off when no bug report needs it.
 
 **`export_tuning_brief`** (administrator only, returns response) builds and returns the redacted configuration brief and prompt (`brief`, `prompt`, `entry_id`) for an entry without modifying any option, entity, or store. Accepts an optional `entry_id` (required when more than one entry is loaded).
 
-**`suggest_settings`** (administrator only, returns response) parses and validates an `hpo-suggest/1` JSON `answer` against the entry's active suggestible catalog and plant-shape guard without writing options or store files. Accepts `answer` (required), optional `entry_id`, and `stage` (boolean, default `false`); when `stage` is `true` and accepted changes exist, holds them in memory for 5 minutes for one single-use review upon opening **Configure**.
+**`suggest_settings`** (administrator only, returns response) parses and validates an `hpo-suggest/1` JSON answer against the entry's active suggestible catalog and plant-shape guard without writing options or store files. Accepts exactly one of `answer` and `ai_task_entity` (an AI Task entity asked with the same prompt `export_tuning_brief` returns, 60-second limit, the reply then validated as a pasted `answer` would be), optional `entry_id`, and `stage` (boolean, default `false`); when `stage` is `true` and accepted changes exist, holds them in memory for 5 minutes for one single-use review upon opening **Configure**.
 
 ---
 
diff --git a/docs/img/readme/mermaid-setup-flow-dark.png b/docs/img/readme/mermaid-setup-flow-dark.png
index 6d09b243bd..3dbd2e579e 100644
Binary files a/docs/img/readme/mermaid-setup-flow-dark.png and b/docs/img/readme/mermaid-setup-flow-dark.png differ
diff --git a/docs/img/readme/mermaid-setup-flow.png b/docs/img/readme/mermaid-setup-flow.png
index 06f46e4b6d..77bbbd310d 100644
Binary files a/docs/img/readme/mermaid-setup-flow.png and b/docs/img/readme/mermaid-setup-flow.png differ
diff --git a/docs/img/readme/mermaid_figures.json b/docs/img/readme/mermaid_figures.json
index da48d4ec02..2e8957526c 100644
--- a/docs/img/readme/mermaid_figures.json
+++ b/docs/img/readme/mermaid_figures.json
@@ -1,6 +1,6 @@
 {
  "generator": "docs/img/readme/render_mermaid.mjs",
- "mermaid": "12.3.0",
+ "mermaid": "12.4.1",
  "source": "README.md",
  "figures": [
   {
@@ -13,9 +13,9 @@
   {
    "png": "docs/img/readme/mermaid-setup-flow.png",
    "png_dark": "docs/img/readme/mermaid-setup-flow-dark.png",
-   "block_sha256": "e14dda04c9aa932ef2255be95c1220aacb2475423f59db71972a7d84d51e0e64",
-   "png_sha256": "57b03429cdbed126c15494b4a1515517447730685f9a418ac03fee39a47b43b4",
-   "png_dark_sha256": "3fd4a950793a122073d89662333d1dfb016a7317bbad47077ece1a0041e482d5"
+   "block_sha256": "66a4fb5437bb1a67ff643321b4f8ef0cacd4472ede502c18f86dd24f08e5ee7a",
+   "png_sha256": "75f7c18d4bfb2bc8c1bae8e54a5c869fddf8c14dbfa10798e17c3cf3994da6ad",
+   "png_dark_sha256": "fd1a38c3b2d39764391f29eb569efe7ba5df131741164cae0e012759d04e998a"
   }
  ]
 }
diff --git a/docs/setup.md b/docs/setup.md
index 34613fd5f2..fc63e39d0e 100644
--- a/docs/setup.md
+++ b/docs/setup.md
@@ -172,11 +172,16 @@ with three answers:
 |---|---|
 | **Quick setup (recommended)** | One page of questions about the house, then a page where you can pick the heat pump's device and check the settings read from its entities (leave it empty to skip). See [below](#quick-setup-recommended). |
 | **AI setup assistant** | Copy a redacted setup prompt/brief into an external AI assistant and paste its `hpo-suggest/1` JSON reply to pre-fill **Quick setup** with suggested values. Suggestions may be wrong, you review every value before saving, only the anonymized brief leaves Home Assistant to whichever assistant you paste it into, and comfort and hot-water temperatures are never proposed. |
+| **AI setup assistant with an AI Task entity** | Shown only when Home Assistant has an AI Task entity that supports Generate data. Pick it instead of pasting and its reply pre-fills **Quick setup**. Suggestions may be wrong and you review every value before saving. Home Assistant sends the prompt shown and the description you type to that entity; its provider, or your own local model, receives it and applies its own retention. The entity must honour a structured output, and each request has a 60-second limit. |
 | **Continue setup** | The full wizard: temperatures, the building, the heat pump, hot water, weather sensitivity. See [below](#continue-setup--the-full-wizard). |
 | **Finish setup now** | Go straight to the review screen, then create the entry with shipped defaults; refine everything later in Options. |
 
 As cited capability guidance (estimated, not a measured floor in this repository): any assistant capable of emitting one `hpo-suggest/1` JSON object works for copy and paste; for self-hosted or local models, aim for at least an 8k-token context window (sized for the 12 kB prompt-plus-brief cap at an estimated ~3 bytes per token) and roughly ~7B-parameter class or larger for reliable JSON schema adherence.
 
+### AI setup assistant via an entity
+
+The menu entry **AI setup assistant with an AI Task entity** (above) opens this screen; its fields are listed in [the configuration reference](configuration.md#ai-setup-assistant-via-an-entity).
+
 Two things worth knowing about this menu:
 
 - **It belongs to adding a new entry, and Quick setup also to changing one.**
diff --git a/tests/assistant.py b/tests/assistant.py
index bef6dcca9e..2ae8a919c6 100644
--- a/tests/assistant.py
+++ b/tests/assistant.py
@@ -188,6 +188,20 @@ def _base_config(**extra):
     return cfg
 
 
+_PAGE_CASES = [
+    ("hot_water_tank", {const.CONF_DHW_TANK_VOLUME: 200.0}, const.CONF_DHW_DAILY_CONSUMPTION, 240.0),
+    ("hot_water_pumps", {const.CONF_DHW_TANK_VOLUME: 200.0}, const.CONF_VVC_LEAD_MINUTES, 15),
+    ("building", {const.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf"}, const.CONF_TANK_ROOM_TEMP, 17.5),
+    ("building_preset", {const.CONF_BUILDING_PRESET_ENABLED: True}, const.CONF_WINDOW_AREA, 24.0),
+    ("thermal_model", {const.CONF_BUILDING_PRESET_ENABLED: True, const.CONF_HOUSE_THERMAL_MASS: 10.0}, const.CONF_HOUSE_THERMAL_MASS, 14.5),
+    ("thermal_model_zones", {const.CONF_TWO_ZONE_MODE: "on", const.CONF_UPPER_FLOOR_THERMAL_MASS: 4.0, const.CONF_LOWER_FLOOR_THERMAL_MASS: 6.0}, const.CONF_INTER_ZONE_TRANSFER, 0.3),
+    ("tuning", {}, const.CONF_PRICE_WEIGHT, 2.5),
+    ("solar_pv", {const.CONF_PV_ENABLED: True}, const.CONF_PV_EFFICIENCY, 0.85),
+    ("learning", {}, const.CONF_COMFORT_LEARNING_ENABLED, False),
+    ("learning_features", {}, const.CONF_OUTAGE_RECOVERY_ENABLED, False),
+]
+
+
 def _answer_json(*items, fmt="hpo-suggest/1"):
     return json.dumps({
         "format": fmt,
@@ -724,18 +738,7 @@ async def test_hand_edit_equality_and_staging():
         return hass, entry
 
     # One single-field edit per owning page compared to hand edit.
-    page_cases = [
-        ("hot_water_tank", {c.CONF_DHW_TANK_VOLUME: 200.0}, c.CONF_DHW_DAILY_CONSUMPTION, 240.0),
-        ("hot_water_pumps", {c.CONF_DHW_TANK_VOLUME: 200.0}, c.CONF_VVC_LEAD_MINUTES, 15),
-        ("building", {c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.buf"}, c.CONF_TANK_ROOM_TEMP, 17.5),
-        ("building_preset", {c.CONF_BUILDING_PRESET_ENABLED: True}, c.CONF_WINDOW_AREA, 24.0),
-        ("thermal_model", {c.CONF_BUILDING_PRESET_ENABLED: True, c.CONF_HOUSE_THERMAL_MASS: 10.0}, c.CONF_HOUSE_THERMAL_MASS, 14.5),
-        ("thermal_model_zones", {c.CONF_TWO_ZONE_MODE: "on", c.CONF_UPPER_FLOOR_THERMAL_MASS: 4.0, c.CONF_LOWER_FLOOR_THERMAL_MASS: 6.0}, c.CONF_INTER_ZONE_TRANSFER, 0.3),
-        ("tuning", {}, c.CONF_PRICE_WEIGHT, 2.5),
-        ("solar_pv", {c.CONF_PV_ENABLED: True}, c.CONF_PV_EFFICIENCY, 0.85),
-        ("learning", {}, c.CONF_COMFORT_LEARNING_ENABLED, False),
-        ("learning_features", {}, c.CONF_OUTAGE_RECOVERY_ENABLED, False),
-    ]
+    page_cases = _PAGE_CASES
 
     for page, seed_opts, key, val in page_cases:
         data = _base_config()
@@ -1489,6 +1492,318 @@ async def test_mutation_survivor_kills() -> None:
     R.check("survivor: two-page review save equals hand saves in page order", ok14, f"rev={o1} hand={o2}")
 
 
+def _typed(*items, fmt="hpo-suggest/1"):
+    """The structured ``data`` an AI Task entity returns for (key, value, reason) rows."""
+    out = []
+    for key, value, reason in items:
+        field = "value_boolean" if isinstance(value, bool) else "value_text" if isinstance(value, str) else "value_number"
+        out.append({"key": key, "reason": reason, field: value})
+    return {"format": fmt, "items": out}
+
+
+def _field_keys(form):
+    return {str(getattr(m, "schema", m)) for m in form["data_schema"].schema}
+
+
+async def test_ai_task_transport() -> None:
+    R.section("5. AI Task transport (part 3): floor, typed, outcomes, parity, null controls")
+    from homeassistant.components import ai_task
+    from homeassistant.config_entries import ConfigEntryState
+    from homeassistant.exceptions import HomeAssistantError
+    from heatpump_optimizer import assistant, assistant_flow, const as c, services
+
+    GOOD = "ai_task.good"
+    box: dict[str, Any] = {"v": _typed((c.CONF_PRICE_WEIGHT, 3.0, "w"))}
+
+    def _reply(data):
+        v = box["v"]
+        return v(data) if callable(v) else v
+
+    def _mk(data=None, options=None, *, stub=None):
+        hass = FakeHass()
+        hass.states._states = {}
+        entry = FakeEntry(data=dict(data or _base_config()), options=dict(options or {}))
+        entry.state = ConfigEntryState.LOADED
+        entry.runtime_data = SimpleNamespace(effective_config={**entry.data, **entry.options}, data={})
+        hass.config_entries.entries.append(entry)
+        calls = ai_task.async_setup_stub(hass, stub, _reply) if stub is not None else None
+        flow = config_flow.HeatPumpOptimizerOptionsFlow(entry)
+        flow.hass = hass
+        return hass, entry, flow, calls
+
+    def _ai_calls(hass):
+        return [x for x in hass.services.calls if x[0] == "ai_task"]
+
+    def _review(flow):
+        rev = flow._assistant_review
+        if rev is None:
+            return None
+        return ([(i.key, i.value) for i in rev["items"]], [(r.key, r.reason_class) for r in rev["refused"]])
+
+    R.check("literals equal upstream names", (assistant_flow.AI_TASK_DOMAIN, assistant_flow.AI_TASK_SERVICE_GENERATE_DATA, assistant_flow.AI_TASK_FEATURE_GENERATE_DATA)
+            == (ai_task.DOMAIN, ai_task.SERVICE_GENERATE_DATA, int(ai_task.AITaskEntityFeature.GENERATE_DATA)))
+    R.check("timeout constant is 60 s", assistant_flow.AI_TASK_TIMEOUT_SECONDS == 60)
+    R.check("transport error keys", assistant_flow.TRANSPORT_ERROR_KEYS == {
+        "unavailable": "assistant_ai_task_unavailable", "failed": "assistant_ai_task_failed"})
+
+    # --- floor: no ai_task service ---
+    hass, entry, flow, _ = _mk()
+    page = await flow.async_step_assistant(None)
+    R.check("floor: options page keeps part 2's single field", _field_keys(page) == {assistant.ANSWER_FIELD}, str(_field_keys(page)))
+    setup = config_flow.HeatPumpOptimizerConfigFlow()
+    setup.hass = hass
+    await setup.async_step_user({"name": "New House", c.CONF_TIBBER_TOKEN: "tok", c.CONF_WEATHER_ENTITY: "weather.home"})
+    menu = await setup.async_step_user_sensors({})
+    R.check("floor: finish_setup has no ai_task option", "assistant_setup_ai_task" not in menu["menu_options"]
+            and "assistant_setup" in menu["menu_options"])
+    try:
+        await services.handle_suggest_settings(hass, SimpleNamespace(data={"entry_id": entry.entry_id, "ai_task_entity": GOOD}))
+        err = None
+    except ServiceValidationError as e:
+        err = e
+    R.check("floor: action with entity raises unavailable", err is not None and err.translation_key == "assistant_ai_task_unavailable")
+    R.check("floor: no ai_task call recorded", _ai_calls(hass) == [])
+    floor_paste = None
+    await flow.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((c.CONF_PRICE_WEIGHT, 3.0, "w"))})
+    floor_paste = _review(flow)
+
+    # --- typed: stub present ---
+    hass, entry, flow, calls = _mk(stub={GOOD: 1})
+    page = await flow.async_step_assistant(None)
+    R.check("typed: options page adds the entity field", _field_keys(page) == {assistant.ANSWER_FIELD, assistant.AI_TASK_FIELD}, str(_field_keys(page)))
+    shown = page["description_placeholders"]["summary"]
+    res = await flow.async_step_assistant({assistant.AI_TASK_FIELD: GOOD})
+    R.check("typed: entity-only submit opens the review", res.get("step_id") == "assistant" and _review(flow) == floor_paste and floor_paste is not None, str(_review(flow)))
+    R.check("typed: call data is exactly four keys", len(calls) == 1 and set(calls[0]) == {"task_name", "entity_id", "instructions", "structure"}, str(set(calls[0])) if calls else "none")
+    R.check("typed: instructions equal the shown prompt", calls[0]["instructions"] == shown and calls[0]["entity_id"] == GOOD
+            and calls[0]["structure"] == assistant.suggest_structure(tuple(
+                (await flow._load_entry_catalog(flow._assistant_ctx)).items)))
+    R.check("typed: nothing written before review save", not hass.config_entries.updated)
+
+    setup = config_flow.HeatPumpOptimizerConfigFlow()
+    setup.hass = hass
+    await setup.async_step_user({"name": "New House", c.CONF_TIBBER_TOKEN: "tok", c.CONF_WEATHER_ENTITY: "weather.home"})
+    menu = await setup.async_step_user_sensors({})
+    R.check("typed: finish_setup offers the ai_task option after assistant_setup",
+            list(menu["menu_options"])[:3] == ["quick_setup", "assistant_setup", "assistant_setup_ai_task"], str(list(menu["menu_options"])))
+    form = await setup.async_step_assistant_setup_ai_task(None)
+    R.check("typed: setup step has notes and entity", form["step_id"] == "assistant_setup_ai_task"
+            and _field_keys(form) == {assistant.NOTES_FIELD, assistant.AI_TASK_FIELD})
+    R.check("typed: setup step empty entity goes back to finish_setup",
+            (await setup.async_step_assistant_setup_ai_task({assistant.NOTES_FIELD: "x", assistant.AI_TASK_FIELD: ""})).get("step_id") == "finish_setup")
+    box["v"] = _typed(("two_zone", True, "2 floors"))
+    n_before = len(calls)
+    out = await setup.async_step_assistant_setup_ai_task({assistant.NOTES_FIELD: "two floors", assistant.AI_TASK_FIELD: GOOD})
+    R.check("typed: setup answer pre-fills quick_setup, nothing stored", out.get("step_id") == "quick_setup"
+            and setup._assistant_setup_suggestions == {"two_zone": True}
+            and "two floors" not in str(setup._data) and GOOD not in str(setup._data))
+    R.check("typed: setup instructions carry the notes", calls[n_before]["instructions"]
+            == assistant.render_setup_prompt(assistant.build_setup_brief(), "en", "two floors")
+            and calls[n_before]["structure"] == assistant.suggest_structure(assistant.SETUP_KEYS))
+    box["v"] = _typed((c.CONF_TARGET_TEMP, 21.0, "R2"))
+    out = await setup.async_step_assistant_setup_ai_task({assistant.NOTES_FIELD: "", assistant.AI_TASK_FIELD: GOOD})
+    R.check("typed: setup refusal-only answer errors on base", out.get("step_id") == "assistant_setup_ai_task" and out["errors"] == {"base": "assistant_bad_format"}, str(out.get("errors")))
+    # Both arms of the refusal-only test: one accepted row beside a refused one
+    # pre-fills quick_setup with the accepted row alone, not an error.
+    setup._assistant_setup_suggestions = None
+    box["v"] = _typed(("two_zone", True, "2 floors"), (c.CONF_TARGET_TEMP, 21.0, "R2"))
+    out = await setup.async_step_assistant_setup_ai_task({assistant.NOTES_FIELD: "", assistant.AI_TASK_FIELD: GOOD})
+    R.check("typed: setup mixed answer pre-fills the accepted row", out.get("step_id") == "quick_setup"
+            and setup._assistant_setup_suggestions == {"two_zone": True}, str(out.get("step_id")) + str(out.get("errors")))
+    box["v"] = _typed((c.CONF_PRICE_WEIGHT, 3.0, "w"))
+    exported = await services.handle_export_tuning_brief(hass, SimpleNamespace(data={"entry_id": entry.entry_id}))
+    n_before = len(calls)
+    act = await services.handle_suggest_settings(hass, SimpleNamespace(data={"entry_id": entry.entry_id, "ai_task_entity": GOOD, "stage": False}))
+    R.check("typed: action works and sends the exported prompt", [(a["key"], a["value"]) for a in act["accepted"]] == [(c.CONF_PRICE_WEIGHT, 3.0)]
+            and calls[n_before]["instructions"] == exported["prompt"] and set(act) >= {"entry_id", "brief", "accepted", "refused", "unchanged", "staged", "staged_at"})
+
+    # --- presence rows ---
+    for label, stub in (("service only, no entity", {}), ("entity without bit 1", {"ai_task.nobit": 2})):
+        h, e, f, _ = _mk(stub=stub)
+        pg = await f.async_step_assistant(None)
+        R.check(f"presence: {label} hides the field", _field_keys(pg) == {assistant.ANSWER_FIELD})
+        s2 = config_flow.HeatPumpOptimizerConfigFlow()
+        s2.hass = h
+        await s2.async_step_user({"name": "N", c.CONF_TIBBER_TOKEN: "t", c.CONF_WEATHER_ENTITY: "weather.home"})
+        R.check(f"presence: {label} hides the menu option", "assistant_setup_ai_task" not in (await s2.async_step_user_sensors({}))["menu_options"])
+    hass, entry, flow, calls = _mk(stub={GOOD: 1})
+    await flow.async_step_assistant(None)
+    hass.states._states.pop(GOOD)
+    res = await flow.async_step_assistant({assistant.AI_TASK_FIELD: GOOD})
+    R.check("presence: entity removed before submit is unavailable", res["errors"] == {assistant.AI_TASK_FIELD: "assistant_ai_task_unavailable"} and calls == [])
+
+    # --- outcomes (page and action) ---
+    async def _page(value, **patches):
+        box["v"] = value
+        h, e, f, cl = _mk(stub={GOOD: 1})
+        await f.async_step_assistant(None)
+        before = (dict(e.data), dict(e.options))
+        with patch.object(assistant_flow, "AI_TASK_TIMEOUT_SECONDS", patches.get("timeout", 60)):
+            r = await f.async_step_assistant({assistant.AI_TASK_FIELD: GOOD})
+        return r, f, (dict(e.data), dict(e.options)) == before and not h.config_entries.updated
+
+    async def _sleepy(_data):
+        await asyncio.sleep(1)
+        return _typed((c.CONF_PRICE_WEIGHT, 3.0, "w"))
+
+    def _raise(exc):
+        def _r(_data):
+            raise exc
+        return _r
+
+    r, f, untouched = await _page(_sleepy, timeout=0.05)
+    R.check("outcome: timeout is failed, nothing written", r["errors"] == {assistant.AI_TASK_FIELD: "assistant_ai_task_failed"} and untouched and f._assistant_review is None)
+    r, f, untouched = await _page(_raise(HomeAssistantError("boom")))
+    R.check("outcome: HomeAssistantError is failed", r["errors"] == {assistant.AI_TASK_FIELD: "assistant_ai_task_failed"} and untouched)
+    r, f, untouched = await _page(_raise(ServiceValidationError("no")))
+    R.check("outcome: upstream ServiceValidationError is unavailable", r["errors"] == {assistant.AI_TASK_FIELD: "assistant_ai_task_unavailable"} and untouched)
+    # Home Assistant 2025.7 registers generate_data without a structure key, and
+    # core re-raises the schema's vol.Invalid from async_call.
+    import voluptuous as vol
+    r, f, untouched = await _page(_raise(vol.MultipleInvalid([vol.Invalid("extra keys not allowed", path=["structure"])])))
+    R.check("outcome: a generate_data schema without structure is unavailable", r.get("errors") == {assistant.AI_TASK_FIELD: "assistant_ai_task_unavailable"} and untouched, str(r.get("errors")))
+    r, f, _u = await _page("not a dict")
+    R.check("outcome: data not a dict is unknown-format", r["errors"] == {"base": "assistant_bad_format"} and f._assistant_review is None, str(r["errors"]))
+    two = {"format": "hpo-suggest/1", "items": [{"key": c.CONF_PRICE_WEIGHT, "reason": "w", "value_number": 3.0, "value_text": "x"}]}
+    r, f, _u = await _page(two)
+    R.check("outcome: two value fields is malformed-item", r["errors"] == {"base": "assistant_bad_format"} and f._assistant_review is None)
+    none = {"format": "hpo-suggest/1", "items": [{"key": c.CONF_PRICE_WEIGHT, "reason": "w"}]}
+    r, f, _u = await _page(none)
+    R.check("outcome: no value field is malformed-item", r["errors"] == {"base": "assistant_bad_format"} and f._assistant_review is None)
+    r, f, _u = await _page({"format": "hpo-suggest/1", "items": [{"key": c.CONF_PRICE_WEIGHT, "reason": "w", "value_text": "3.0"}]})
+    R.check("outcome: numeric string for a number key is refused wrong-type",
+            _review(f) == ([], [(c.CONF_PRICE_WEIGHT, "wrong-type")]), str(_review(f)))
+    r, f, _u = await _page(_typed(*[(c.CONF_PRICE_WEIGHT, 3.0, "w")] * 13))
+    R.check("outcome: 13 items is too-many-items", r["errors"] == {"base": "assistant_too_many"}, str(r["errors"]))
+    strict = {"format": "hpo-suggest/1", "items": [{"key": c.CONF_PRICE_WEIGHT, "reason": "w", "value_number": 3.0, "value_boolean": None, "value_text": None}]}
+    r, f, _u = await _page(strict)
+    R.check("outcome: strict-mode nulls are accepted", _review(f) == floor_paste, str(_review(f)))
+
+    hass, entry, flow, calls = _mk(stub={GOOD: 1})
+    await flow.async_step_assistant(None)
+    both = await flow.async_step_assistant({assistant.AI_TASK_FIELD: GOOD, assistant.ANSWER_FIELD: _answer_json((c.CONF_PRICE_WEIGHT, 3.0, "w"))})
+    R.check("sources: both on the page is assistant_one_source", both["errors"] == {"base": "assistant_one_source"} and calls == [] and flow._assistant_review is None)
+    for label, extra in (("both", {"answer": "{}", "ai_task_entity": GOOD}), ("neither", {})):
+        try:
+            await services.handle_suggest_settings(hass, SimpleNamespace(data={"entry_id": entry.entry_id, **extra}))
+            err = None
+        except ServiceValidationError as e:
+            err = e
+        R.check(f"sources: action with {label} is assistant_one_source", err is not None and err.translation_key == "assistant_one_source")
+    R.check("sources: refused action made no call", calls == [])
+    for label, val, exc, key in (("timeout", _sleepy, HomeAssistantError, "assistant_ai_task_failed"),
+                                  ("provider error", _raise(HomeAssistantError("b")), HomeAssistantError, "assistant_ai_task_failed"),
+                                  ("upstream validation", _raise(ServiceValidationError("n")), ServiceValidationError, "assistant_ai_task_unavailable")):
+        box["v"] = val
+        try:
+            with patch.object(assistant_flow, "AI_TASK_TIMEOUT_SECONDS", 0.05):
+                await services.handle_suggest_settings(hass, SimpleNamespace(data={"entry_id": entry.entry_id, "ai_task_entity": GOOD}))
+            err = None
+        except HomeAssistantError as e:
+            err = e
+        R.check(f"action: {label} maps to {key}", err is not None and err.translation_key == key
+                and isinstance(err, ServiceValidationError) == (exc is ServiceValidationError))
+
+    # --- parity over part 2's page cells ---
+    for page_name, seed, key, val in _PAGE_CASES:
+        box["v"] = _typed((key, val, "tune"))
+        ha, ea, fa, _ = _mk(options=seed, stub={GOOD: 1})
+        await fa.async_step_assistant(None)
+        await fa.async_step_assistant({assistant.AI_TASK_FIELD: GOOD})
+        hc, ec, fc, _ = _mk(options=seed)
+        await fc.async_step_assistant(None)
+        await fc.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((key, val, "tune"))})
+        R.check(f"parity on {page_name} ({key})", _review(fa) is not None and _review(fa) == _review(fc), f"A={_review(fa)} C={_review(fc)}")
+
+    # --- null controls ---
+    h1, e1, f1, _ = _mk()
+    before = (copy.deepcopy(dict(e1.data)), copy.deepcopy(dict(e1.options)))
+    await f1.async_step_init(None)
+    await f1.async_step_assistant(None)
+    R.check("null 1: no ai_task, page opened: entry untouched", (dict(e1.data), dict(e1.options)) == before and not h1.config_entries.updated)
+    h2, e2, f2, c2 = _mk(stub={GOOD: 1})
+    await f2.async_step_assistant(None)
+    await f2.async_step_assistant({assistant.ANSWER_FIELD: _answer_json((c.CONF_PRICE_WEIGHT, 3.0, "w"))})
+    R.check("null 2: stub present, paste chosen: zero ai_task calls", c2 == [] and _ai_calls(h2) == [])
+    R.check("null 3: paste with entity present equals the floor result", _review(f2) == floor_paste)
+    h4, e4, f4, _ = _mk()
+    with patch.object(assistant_flow, "ai_task_available", lambda _h: True):
+        pg = await f4.async_step_assistant(None)
+    R.check("null 4: forcing availability shows the field with no service", assistant.AI_TASK_FIELD in _field_keys(pg))
+
+    # --- survivor kills: structure literal, item guard, availability, call flags, response guard, selector, errors ---
+    R.check("structure: suggest_structure is the full literal", assistant.suggest_structure(["a", "b"]) == {
+        "format": {"required": True, "selector": {"select": {"options": ["hpo-suggest/1"]}}},
+        "items": {"required": True, "selector": {"object": {"multiple": True, "fields": {
+            "key": {"required": True, "selector": {"select": {"options": ["a", "b"]}}},
+            "reason": {"required": True, "selector": {"text": {}}},
+            "value_number": {"selector": {"number": {}}},
+            "value_boolean": {"selector": {"boolean": {}}},
+            "value_text": {"selector": {"text": {}}}}}}}})
+    bad_item = assistant.parse_setup_answer(assistant.answer_from_structured({"format": "hpo-suggest/1", "items": ["x"]}))
+    R.check("item guard: non-dict item is malformed-item, no crash", bad_item.error == "malformed-item", str(bad_item.error))
+    both_val = assistant.parse_setup_answer(assistant.answer_from_structured({"format": "hpo-suggest/1", "items": [
+        {"key": "two_zone", "reason": "r", "value": True, "value_number": 2}]}))
+    R.check("item guard: value plus value_number is malformed-item", both_val.error == "malformed-item", str(both_val.error))
+
+    hass, entry, flow, _ = _mk(stub={})
+    hass.states.set("ai_task.nofeat", SimpleNamespace(state="unknown", attributes={}))
+    R.check("availability: entity without supported_features is unavailable", assistant_flow.ai_task_available(hass) is False)
+    R.check("availability: options page has no ai_task field", assistant.AI_TASK_FIELD not in _field_keys(await flow.async_step_assistant(None)))
+
+    hass, entry, flow, calls = _mk(stub={GOOD: 1})
+    page = await flow.async_step_assistant(None)
+    sel = {str(getattr(k, "schema", k)): v for k, v in page["data_schema"].schema.items()}[assistant.AI_TASK_FIELD]
+    R.check("selector: ai_task entity field is an EntitySelector on ai_task/GENERATE_DATA",
+            isinstance(sel, assistant_flow.selector.EntitySelector)
+            and set(sel.config) == {"filter"}
+            and sel.config["filter"] == [{"domain": "ai_task",
+                                          "supported_features": ["ai_task.AITaskEntityFeature.GENERATE_DATA"]}],
+            repr(sel))
+    await flow.async_step_assistant({assistant.AI_TASK_FIELD: GOOD})
+    R.check("call flags: generate_data is blocking with return_response", hass.services.call_flags[-1] == (True, True), str(hass.services.call_flags))
+
+    for label, bad in (("None", None), ("list", [1])):
+        async def _bad_call(domain, service, data=None, blocking=False, **kw):
+            return bad
+        hass.services.async_call = _bad_call
+        try:
+            await assistant_flow.async_answer_from_ai_task(hass, GOOD, "p", ("a",))
+            kind = None
+        except assistant_flow.AssistantTransportError as e:
+            kind = e.kind
+        R.check(f"response guard: {label} response is failed", kind == "failed", str(kind))
+        try:
+            await services.handle_suggest_settings(hass, SimpleNamespace(data={"entry_id": entry.entry_id, "ai_task_entity": GOOD}))
+            err = None
+        except HomeAssistantError as e:
+            err = e
+        R.check(f"response guard: action with {label} response raises assistant_ai_task_failed",
+                err is not None and err.translation_key == "assistant_ai_task_failed")
+
+    hass, entry, flow, calls = _mk(stub={GOOD: 1})
+    await flow.async_step_assistant(None)
+    with patch.object(assistant_flow, "build_entry_brief", side_effect=ValueError("x")):
+        res = await flow.async_step_assistant({assistant.AI_TASK_FIELD: GOOD})
+    R.check("brief failure: entity path errors assistant_brief_failed, no call",
+            res.get("errors") == {"base": "assistant_brief_failed"} and calls == [] and _ai_calls(hass) == [], str(res.get("errors")))
+
+    async def _setup_submit(value):
+        box["v"] = value
+        h, e, f, cl = _mk(stub={GOOD: 1})
+        s = config_flow.HeatPumpOptimizerConfigFlow()
+        s.hass = h
+        await s.async_step_user({"name": "N", c.CONF_TIBBER_TOKEN: "t", c.CONF_WEATHER_ENTITY: "weather.home"})
+        await s.async_step_user_sensors({})
+        return await s.async_step_assistant_setup_ai_task({assistant.NOTES_FIELD: "", assistant.AI_TASK_FIELD: GOOD})
+    out = await _setup_submit(_raise(HomeAssistantError("boom")))
+    R.check("setup: transport error shows on the entity field", out.get("step_id") == "assistant_setup_ai_task"
+            and out["errors"] == {assistant.AI_TASK_FIELD: "assistant_ai_task_failed"}, str(out.get("errors")))
+    out = await _setup_submit("text")
+    R.check("setup: non-dict data stays on the step with assistant_bad_format", out.get("step_id") == "assistant_setup_ai_task"
+            and out["errors"] == {"base": "assistant_bad_format"}, str(out.get("step_id")) + str(out.get("errors")))
+
+
 def main() -> int:
     test_registry_and_assertions()
     test_catalog_gates_and_shape_guard()
@@ -1496,6 +1811,7 @@ def main() -> int:
     asyncio.run(test_hand_edit_equality_and_staging())
     asyncio.run(test_edge_branches_and_errors())
     asyncio.run(test_mutation_survivor_kills())
+    asyncio.run(test_ai_task_transport())
     return R.close("assistant checks")
 
 
diff --git a/tests/card.mjs b/tests/card.mjs
index 5b59191cc8..22971b30b5 100644
--- a/tests/card.mjs
+++ b/tests/card.mjs
@@ -13698,7 +13698,7 @@ check("without an indoor reading the corner now label is absent",
         for (const [k, v] of Object.entries(n)) {
           if (k === "data" && v && typeof v === "object") {
             for (const [f, l] of Object.entries(v)) {
-              if (f.endsWith("_entity") && typeof l === "string") (fields[f] ||= []).push([path.concat(k), l]);
+              if (f.endsWith("_entity") && f !== "ai_task_entity" && typeof l === "string") (fields[f] ||= []).push([path.concat(k), l]);
             }
           }
           walk(v, path.concat(k));
@@ -15866,5 +15866,81 @@ console.log("\n-- R11-OUTSIDE-HYBRID-SOURCE-P3C: card-equal and price-panel thir
     calls.some(([, svc, d]) => svc === "suggest_settings" && d.stage === true));
 }
 
+// --- AI setup assistant: AI Task entity picker (R11-AI-SETUP-ASSISTANT-P3) ---
+{
+  const st = mkStates(DEFAULT_SPACE, DEFAULT_DHW, true);
+  st[DEFAULT_SPACE].attributes.setup_topology = {
+    layout: "single_buffer",
+    slots: [{ key: "indoor_temp_entity", label: "Indoor", role: "sensor", entity_id: "sensor.in" }],
+  };
+  const stub = { stopPropagation() {}, preventDefault() {} };
+  const fire = (el) => Promise.all((el._listeners.click || []).map((f) => f(stub)));
+  const mk = (states, services) => {
+    const calls = [];
+    const c = new Card();
+    c.setConfig({ type: "custom:heatpump-optimizer-card" });
+    c.hass = {
+      states, services, user: { is_admin: true },
+      callWS: async () => ({ config_entry_id: "01JASSISTANTENTRY" }),
+      callService: async (domain, svc, data) => {
+        calls.push([domain, svc, data]);
+        return { response: {
+          accepted: [{ key: "price_weight", current: 1.0, value: 1.5, reason: "ok" }],
+          refused: [], unchanged: [], staged: Boolean(data.stage) } };
+      },
+    };
+    c._onCardClick({});
+    c.dialog.page = "setup";
+    c._render();
+    return { c, calls };
+  };
+  const withAi = { ...st,
+    "ai_task.b": { state: "unknown", attributes: { supported_features: 1 } },
+    "ai_task.a": { state: "unknown", attributes: { supported_features: 3 } },
+    "ai_task.img": { state: "unknown", attributes: { supported_features: 4 } } };
+  const svc = { ai_task: { generate_data: {} } };
+
+  const none = mk(st, {});
+  check("AI Task picker hidden without the ai_task generate_data service",
+    !none.c.shadowRoot.querySelector(".asst-ai-entity") && !none.c.shadowRoot.querySelector(".asst-ask"));
+  const noSvc = mk(withAi, {});
+  check("AI Task picker hidden with entities but no ai_task service",
+    !noSvc.c.shadowRoot.querySelector(".asst-ask"));
+  const noBit = mk({ ...st, "ai_task.img": withAi["ai_task.img"] }, svc);
+  check("AI Task picker hidden with the service but no entity supporting generate data",
+    !noBit.c.shadowRoot.querySelector(".asst-ask"));
+
+  const { c, calls } = mk(withAi, svc);
+  const sel = c.shadowRoot.querySelector(".asst-ai-entity");
+  const html = collect(c.shadowRoot).join("\n");
+  check("AI Task picker shown with service and capable entities, sorted, incapable omitted",
+    Boolean(sel && c.shadowRoot.querySelector(".asst-ask") && c.shadowRoot.querySelector(".asst-note"))
+    && html.indexOf("ai_task.a") !== -1 && html.indexOf("ai_task.a") < html.indexOf("ai_task.b")
+    && !html.includes("ai_task.img"));
+
+  await fire(c.shadowRoot.querySelector(".asst-ask"));
+  const ask = calls.filter(([, s]) => s === "suggest_settings");
+  check("Ask calls suggest_settings with exactly entry_id, ai_task_entity, stage false",
+    ask.length === 1 && JSON.stringify(Object.keys(ask[0][2]).sort()) === '["ai_task_entity","entry_id","stage"]'
+    && ask[0][2].ai_task_entity === "ai_task.a" && ask[0][2].stage === false && !("answer" in ask[0][2]));
+  check("Ask renders the result and enables Apply",
+    Boolean(c.shadowRoot.querySelector(".asst-table"))
+    && c.shadowRoot.querySelector(".asst-apply").getAttribute("disabled") == null);
+
+  await fire(c.shadowRoot.querySelector(".asst-apply"));
+  const ap = calls.filter(([, s, d]) => s === "suggest_settings" && d.stage === true);
+  const parsed = ap.length === 1 && JSON.parse(ap[0][2].answer);
+  check("Apply after Ask sends the accepted items as answer text, stage true, no entity",
+    ap.length === 1 && !("ai_task_entity" in ap[0][2]) && parsed.format === "hpo-suggest/1"
+    && JSON.stringify(parsed.items) === JSON.stringify([{ key: "price_weight", value: 1.5, reason: "ok" }]));
+
+  c._asstAnswer = '{"format":"hpo-suggest/1","items":[]}';
+  await fire(c.shadowRoot.querySelector(".asst-validate"));
+  await fire(c.shadowRoot.querySelector(".asst-apply"));
+  const ap2 = calls.filter(([, s, d]) => s === "suggest_settings" && d.stage === true);
+  check("a paste Validate after Ask returns Apply to the paste path",
+    ap2.length === 2 && ap2[1][2].answer === c._asstAnswer && !("ai_task_entity" in ap2[1][2]));
+}
+
 console.log(fails ? `\n${fails} CARD CHECK(S) FAILED` : "\nALL CARD CHECKS PASSED");
 process.exit(fails?1:0);
diff --git a/tests/closures.json b/tests/closures.json
index ef755e3ffa..33ab523723 100644
--- a/tests/closures.json
+++ b/tests/closures.json
@@ -462,6 +462,7 @@
    "tests/harness.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/ai_task.py",
    "tests/hastub/homeassistant/components/diagnostics.py",
    "tests/hastub/homeassistant/components/mqtt.py",
    "tests/hastub/homeassistant/components/recorder/__init__.py",
@@ -2143,6 +2144,7 @@
    "tests/harness_headers.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/ai_task.py",
    "tests/hastub/homeassistant/components/binary_sensor.py",
    "tests/hastub/homeassistant/components/button.py",
    "tests/hastub/homeassistant/components/climate.py",
@@ -2622,6 +2624,7 @@
    "tests/harness_headers.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/ai_task.py",
    "tests/hastub/homeassistant/components/binary_sensor.py",
    "tests/hastub/homeassistant/components/button.py",
    "tests/hastub/homeassistant/components/climate.py",
@@ -3158,6 +3161,7 @@
    "tests/golden/wood_two_tank_smart_write.json",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/ai_task.py",
    "tests/hastub/homeassistant/components/binary_sensor.py",
    "tests/hastub/homeassistant/components/button.py",
    "tests/hastub/homeassistant/components/climate.py",
@@ -4705,6 +4709,7 @@
    "tests/golden/wood_two_tank_smart_write.json",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/ai_task.py",
    "tests/hastub/homeassistant/components/binary_sensor.py",
    "tests/hastub/homeassistant/components/button.py",
    "tests/hastub/homeassistant/components/climate.py",
@@ -4875,9 +4880,11 @@
    "tests/hastub/homeassistant/util/dt.py"
   ],
   "tests/ha_contract.py": [
+   "custom_components/heatpump_optimizer/services.yaml",
    "tests/ha_contract.py",
    "tests/hastub/homeassistant/__init__.py",
    "tests/hastub/homeassistant/components/__init__.py",
+   "tests/hastub/homeassistant/components/ai_task.py",
    "tests/hastub/homeassistant/components/binary_sensor.py",
    "tests/hastub/homeassistant/components/button.py",
    "tests/hastub/homeassistant/components/climate.py",
@@ -8234,11 +8241,11 @@
   },
   "tests/assistant.py": {
    "rc": 0,
-   "seconds": 2.1
+   "seconds": 4.9
   },
   "tests/backtest.py": {
    "rc": 0,
-   "seconds": 90.4
+   "seconds": 201.8
   },
   "tests/block_duty.py": {
    "rc": 0,
@@ -8250,7 +8257,7 @@
   },
   "tests/boost_duration.py": {
    "rc": 0,
-   "seconds": 0.8
+   "seconds": 1.9
   },
   "tests/card.mjs": {
    "rc": 0,
@@ -8290,11 +8297,11 @@
   },
   "tests/entities.py": {
    "rc": 0,
-   "seconds": 1651.9
+   "seconds": 3936.8
   },
   "tests/env_drift.py": {
    "rc": 0,
-   "seconds": 0.4
+   "seconds": 1.0
   },
   "tests/features.py": {
    "rc": 0,
@@ -8302,7 +8309,7 @@
   },
   "tests/features_actuation.py": {
    "rc": 0,
-   "seconds": 3.6
+   "seconds": 7.9
   },
   "tests/features_cycle.py": {
    "rc": 0,
@@ -8310,19 +8317,19 @@
   },
   "tests/features_inputs.py": {
    "rc": 0,
-   "seconds": 24.3
+   "seconds": 54.2
   },
   "tests/features_model.py": {
    "rc": 0,
-   "seconds": 14.4
+   "seconds": 42.3
   },
   "tests/features_plan.py": {
    "rc": 0,
-   "seconds": 599.4
+   "seconds": 1625.4
   },
   "tests/features_surface.py": {
    "rc": 0,
-   "seconds": 48.3
+   "seconds": 99.4
   },
   "tests/finite_boundary.py": {
    "rc": 0,
@@ -8338,11 +8345,11 @@
   },
   "tests/guard_pins.py": {
    "rc": 0,
-   "seconds": 13.0
+   "seconds": 27.3
   },
   "tests/ha_contract.py": {
    "rc": 0,
-   "seconds": 0.2
+   "seconds": 0.6
   },
   "tests/harness_headers.py": {
    "rc": 0,
@@ -8350,11 +8357,11 @@
   },
   "tests/layout.py": {
    "rc": 0,
-   "seconds": 11.1
+   "seconds": 22.8
   },
   "tests/manual_plan.py": {
    "rc": 0,
-   "seconds": 6.5
+   "seconds": 16.4
   },
   "tests/md_tables.mjs": {
    "rc": 0,
@@ -8370,19 +8377,19 @@
   },
   "tests/plan_view.py": {
    "rc": 0,
-   "seconds": 1.1
+   "seconds": 3.4
   },
   "tests/solar_alignment.py": {
    "rc": 0,
-   "seconds": 0.8
+   "seconds": 1.8
   },
   "tests/stress.py": {
    "rc": 0,
-   "seconds": 840.9
+   "seconds": 2272.6
   },
   "tests/structure.py": {
    "rc": 0,
-   "seconds": 23.3
+   "seconds": 49.9
   },
   "tests/typing_ruler.py": {
    "rc": 0,
diff --git a/tests/entities.py b/tests/entities.py
index f0b0ca7112..2f11f76496 100644
--- a/tests/entities.py
+++ b/tests/entities.py
@@ -11493,7 +11493,13 @@ for _row in config_flow._OPTION_FIELDS:
              str(getattr(_k, "schema", _k)))
         )
 _setup_render_errors = []
-for _name, _handler in sorted(vars(config_flow.HeatPumpOptimizerConfigFlow).items()):
+# Every step the integration defines, on the flow class or a mixin of this package
+# (assistant_flow.ConfigAssistantMixin), never Home Assistant's own base steps.
+_setup_steps = {
+    _n: _h for _klass in reversed(config_flow.HeatPumpOptimizerConfigFlow.__mro__)
+    if _klass.__module__.startswith("heatpump_optimizer") for _n, _h in vars(_klass).items()
+}
+for _name, _handler in sorted(_setup_steps.items()):
     if not _name.startswith("async_step_") or _name == "async_step_reconfigure":
         continue
     _lflow = config_flow.HeatPumpOptimizerConfigFlow()
@@ -11724,6 +11730,64 @@ _ut_planted["set_thermal_parameters"]["fields"]["house_thermal_mass"]["selector"
 _ut_planted["simulate_plan"]["fields"]["planted_field"] = {"selector": {"text": None}}
 R.check("null control: a planted out-of-range selector max and a planted field no schema names are both refused",
         len(_ut_bad := _ut_field_findings(_ut_planted)) == 2, repr(_ut_bad))
+
+
+def _ai_filter_findings(catalog: dict, answers: dict) -> list[str]:
+    """Entity-selector ``supported_features`` strings that name a domain whose module the floor does not record as
+    present. At 2025.6.0 such a string fails to import and the whole services.yaml loses its descriptions."""
+    out = []
+
+    def walk(node, where):
+        if isinstance(node, dict):
+            entity = node.get("entity")
+            for feature in (entity.get("supported_features") or []) if isinstance(entity, dict) else []:
+                domain = str(feature).split(".", 1)[0]
+                if answers.get(f"module:homeassistant.components.{domain}") is not True:
+                    out.append(f"{where}: {feature} names a module the floor is not recorded to have")
+            for key, child in node.items():
+                walk(child, f"{where}.{key}")
+        elif isinstance(node, list):
+            for index, child in enumerate(node):
+                walk(child, f"{where}[{index}]")
+
+    walk(catalog, "services")
+    return out
+
+
+_ai_answers = _p11_snap["answers"]
+R.check("no services.yaml entity selector filters on a supported_features string whose module the 2025.6.0 floor "
+        "lacks (the ai_task_entity selector carries no filter)",
+        not (_ai_bad := _ai_filter_findings(services, _ai_answers)), repr(_ai_bad))
+_ai_planted = json.loads(json.dumps(services))
+_ai_planted["suggest_settings"]["fields"]["ai_task_entity"]["selector"]["entity"]["supported_features"] = [
+    "ai_task.AITaskEntityFeature.GENERATE_DATA"]
+R.check("null control: a planted supported_features filter naming ai_task is refused while the floor records no "
+        "ai_task module, and accepted once it records one",
+        len(_ai_filter_findings(_ai_planted, _ai_answers)) == 1
+        and not _ai_filter_findings(
+            _ai_planted, {**_ai_answers, "module:homeassistant.components.ai_task": True}),
+        repr(_ai_filter_findings(_ai_planted, _ai_answers)))
+
+import homeassistant.components.ai_task as _ai_up
+from heatpump_optimizer import assistant as _ai_assistant, assistant_flow as _ai_const
+
+R.check("assistant_flow's AI_TASK_* literals equal the upstream names the stub carries and tests/ha_contract.py pins at "
+        "real Home Assistant (the module is absent at the floor, so they are not imported)",
+        (_ai_const.AI_TASK_DOMAIN, _ai_const.AI_TASK_SERVICE_GENERATE_DATA, _ai_const.AI_TASK_FEATURE_GENERATE_DATA)
+        == (_ai_up.DOMAIN, _ai_up.SERVICE_GENERATE_DATA, int(_ai_up.AITaskEntityFeature.GENERATE_DATA)))
+_ai_contract_src = pathlib.Path("tests/ha_contract.py").read_text()
+_ai_ns: dict = {}
+exec(ast.get_source_segment(_ai_contract_src, next(
+    n for n in ast.parse(_ai_contract_src).body if isinstance(n, ast.FunctionDef) and n.name == "_suggest_structure")),
+    _ai_ns)
+R.check("tests/ha_contract.py's inlined structure equals assistant.suggest_structure for a pair of keys and for the "
+        "setup catalog, so the selectors it validates upstream are the ones sent",
+        all(_ai_ns["_suggest_structure"](keys) == _ai_assistant.suggest_structure(keys)
+            for keys in (["a", "b"], _ai_assistant.SETUP_KEYS)))
+R.check("services.yaml suggest_settings.ai_task_entity is an entity selector on domain ai_task, exactly the selector "
+        "ha_contract validates upstream, and the manifest lists ai_task among after_dependencies",
+        services["suggest_settings"]["fields"]["ai_task_entity"]["selector"] == {"entity": {"domain": "ai_task"}}
+        and "ai_task" in json.loads((ROOT / "manifest.json").read_text())["after_dependencies"])
 try:
     _UT_SCHEMAS["set_thermal_parameters"]({"planted_probe": 1.0})
     _ut_probe_refused = False
diff --git a/tests/features.py b/tests/features.py
index 4e50bd7dbb..d2ce8e8632 100644
--- a/tests/features.py
+++ b/tests/features.py
@@ -42658,6 +42658,7 @@ _ET_KEYS = {
     # R10-FACTORY-RESET: an unload Home Assistant refuses.
     "factory_reset_not_applied": {"entry_id"}, "boost_all_needs_block": set(), "block_length_needs_all": {"channel"},  # R11-OWNER-HEAT-BLOCK
     **{f"assistant_{k}": set() for k in ("entry_id_required", "brief_failed", "bad_format", "too_many")},  # R11-AI-SETUP-ASSISTANT-P2
+    **{f"assistant_{k}": set() for k in ("one_source", "ai_task_unavailable", "ai_task_failed")},  # R11-AI-SETUP-ASSISTANT-P3
 }
 
 
diff --git a/tests/ha_contract.py b/tests/ha_contract.py
index 2b09706e54..1496d274cd 100644
--- a/tests/ha_contract.py
+++ b/tests/ha_contract.py
@@ -249,6 +249,28 @@ def H(why: str) -> Entry:
 # become something to route around rather than to satisfy.
 
 INVENTORY: dict[str, Entry] = {
+    # -- components.ai_task -------------------------------------------------
+    "homeassistant.components.ai_task.DOMAIN": F(
+        "the string upstream's ai_task/const.py declares; the module is absent "
+        "at the floor, so the contract states that absence there instead"
+    ),
+    "homeassistant.components.ai_task.SERVICE_GENERATE_DATA": F(
+        "the string upstream's ai_task/const.py declares; absent at the floor"
+    ),
+    "homeassistant.components.ai_task.AITaskEntityFeature": F(
+        "the four IntFlag members upstream's ai_task/const.py declares; the "
+        "integration reads only GENERATE_DATA, as the literal "
+        "AI_TASK_FEATURE_GENERATE_DATA, because the module is absent at the floor"
+    ),
+    "homeassistant.components.ai_task.GENERATE_DATA_SCHEMA": U(
+        "the six keys of upstream's generate_data schema (ai_task/services.py); "
+        "the stub's structure value is a plain dict, so upstream's per-field "
+        "selector validation is covered by the real-only selector contracts"
+    ),
+    "homeassistant.components.ai_task.async_setup_stub": H(
+        "a test-facing setup with no upstream counterpart: registers "
+        "generate_data and publishes the entities' states"
+    ),
     # -- components.binary_sensor ------------------------------------------
     "homeassistant.components.binary_sensor.BinarySensorDeviceClass": H(
         "string constants; every member is probed against the real enum"
@@ -528,6 +550,12 @@ INVENTORY: dict[str, Entry] = {
         "cv.boolean in three service schemas",
         issue="#577",
     ),
+    "homeassistant.helpers.config_validation.entity_id": F(
+        "lower-cases, then matches core's VALID_ENTITY_ID (slug domain, a dot, "
+        "slug object id, no double underscore past the first character), "
+        "else vol.Invalid; read at 2025.6.0 helpers/config_validation.py "
+        "entity_id and core.py valid_entity_id"
+    ),
     "homeassistant.helpers.config_validation.positive_int": D(
         "upstream is vol.All(vol.Coerce(int), vol.Range(min=0)); the stub is "
         "int(), which accepts a negative",
@@ -1430,6 +1458,20 @@ def _cv_boolean_strings():
     assert raises(lambda: boolean("maybe"))
 
 
+@contract(
+    "homeassistant.helpers.config_validation.entity_id",
+    "an entity id is lower-cased and a malformed one is refused",
+    cite="helpers/config_validation.py -- entity_id: `string(value).lower()`, then valid_entity_id",
+)
+def _cv_entity_id():
+    from homeassistant.helpers.config_validation import entity_id
+
+    assert entity_id("AI_Task.OpenAI") == "ai_task.openai"
+    assert raises(lambda: entity_id("not an entity"))
+    assert raises(lambda: entity_id("ai__task.x"))
+    assert raises(lambda: entity_id("ai_task._x"))
+
+
 @contract(
     "homeassistant.helpers.config_validation.positive_int",
     "a negative is refused",
@@ -3078,6 +3120,215 @@ def _entity_category_every_platform():
         assert probe().entity_category == EntityCategory.CONFIG, base.__name__
 
 
+# -- components.ai_task -------------------------------------------------------
+# FLOOR FACT (Home Assistant 2025.6.0, wheel sha1 ab8e0f3e28de6588d37dac4a29c5fa9d57b573c9):
+# ai_task is not in the install, and listing it in manifest after_dependencies
+# does not fail setup. In bootstrap.py:799-801 after-dependencies resolve with
+# ignore_exceptions=True (loader.py:1579-1582 `if ignore_exceptions: continue`).
+# In bootstrap.py:865-867 they are intersected with the integrations being set up.
+# In setup.py:224-226 an after-dependency not in `to_be_loaded` is skipped. Production
+# therefore carries the upstream names as literals (const.AI_TASK_*), and the
+# literals are pinned to these contracts by tests/entities.py, offline.
+
+def _ai_task():
+    """The upstream constants module, or None where the integration does not exist.
+
+    Loaded from its own file: importing the package pulls in the conversation
+    stack, which a bare install lacks, and const.py needs none of it.
+    """
+    import importlib.util
+
+    spec = importlib.util.find_spec("homeassistant.components.ai_task")
+    if spec is None:
+        assert _release_order(upstream_version()) <= _release_order(UPSTREAM), (
+            "ai_task is missing from a Home Assistant newer than the floor"
+        )
+        return None
+    origin = Path(spec.origin)
+    if spec.submodule_search_locations:
+        origin = origin.parent / "const.py"
+    loaded = importlib.util.spec_from_file_location("_hpo_ai_task_const", origin)
+    module = importlib.util.module_from_spec(loaded)
+    loaded.loader.exec_module(module)
+    return module
+
+
+@contract(
+    "homeassistant.components.ai_task.DOMAIN",
+    "the domain is ai_task",
+    cite="components/ai_task/const.py -- DOMAIN: Final = 'ai_task'; absent at the 2025.6.0 floor",
+)
+def _ai_task_domain():
+    module = _ai_task()
+    assert module is None or module.DOMAIN == "ai_task"
+
+
+@contract(
+    "homeassistant.components.ai_task.SERVICE_GENERATE_DATA",
+    "the generate-data service is generate_data",
+    cite="components/ai_task/const.py -- SERVICE_GENERATE_DATA = 'generate_data'",
+)
+def _ai_task_service():
+    module = _ai_task()
+    assert module is None or module.SERVICE_GENERATE_DATA == "generate_data"
+
+
+@contract(
+    "homeassistant.components.ai_task.AITaskEntityFeature",
+    "GENERATE_DATA is bit 1 and the four members are 1, 2, 4, 8",
+    cite="components/ai_task/const.py -- class AITaskEntityFeature(IntFlag)",
+)
+def _ai_task_feature():
+    module = _ai_task()
+    members = None if module is None else {m.name: int(m.value) for m in module.AITaskEntityFeature}
+    assert members is None or members == {"GENERATE_DATA": 1, "SUPPORT_ATTACHMENTS": 2, "GENERATE_IMAGE": 4, "EVALUATE": 8}
+
+
+@contract(
+    "homeassistant.components.ai_task.GENERATE_DATA_SCHEMA",
+    "task_name and instructions are required and an unknown key is refused",
+    cite="components/ai_task/services.py -- generate_data schema: Required task_name, "
+         "instructions; Optional entity_id, structure, attachments",
+    expect="stub",
+)
+def _ai_task_schema():
+    from homeassistant.components.ai_task import GENERATE_DATA_SCHEMA
+
+    good = {"task_name": "t", "instructions": "i"}
+    GENERATE_DATA_SCHEMA(good)
+    assert raises(lambda: GENERATE_DATA_SCHEMA({"instructions": "i"}))
+    assert raises(lambda: GENERATE_DATA_SCHEMA({"task_name": "t"}))
+    assert raises(lambda: GENERATE_DATA_SCHEMA({**good, "llm_api": "assist"}))
+
+
+# The structure assistant.suggest_structure(keys) hands generate_data, copied
+# because this file is mounted alone in the container and must not import the
+# package. The test tests/entities.py asserts the copy equals suggest_structure for both
+# key sets, so a change there is refused until this one follows.
+def _suggest_structure(keys):
+    return {
+        "format": {"required": True, "selector": {"select": {"options": ["hpo-suggest/1"]}}},
+        "items": {
+            "required": True,
+            "selector": {
+                "object": {
+                    "multiple": True,
+                    "fields": {
+                        "key": {"required": True, "selector": {"select": {"options": list(keys)}}},
+                        "reason": {"required": True, "selector": {"text": {}}},
+                        "value_number": {"selector": {"number": {}}},
+                        "value_boolean": {"selector": {"boolean": {}}},
+                        "value_text": {"selector": {"text": {}}},
+                    },
+                }
+            },
+        },
+    }
+
+
+def _selectors_of(structure) -> list:
+    found = []
+    for field in structure.values():
+        selector = field["selector"]
+        found.append(selector)
+        for sub in (next(iter(selector.values())) or {}).get("fields", {}).values():
+            found.append(sub["selector"])
+    return found
+
+
+# The ai_task_entity field of services.yaml suggest_settings. No
+# supported_features filter: at the floor its string names a module that is not
+# there and the selector is refused (see _ai_task_filter_needs_module).
+SERVICES_AI_TASK_SELECTOR = {"entity": {"domain": "ai_task"}}
+
+
+@contract(
+    "homeassistant.helpers.selector.validate_selector",
+    "every selector of the generate_data structure validates and builds",
+    cite="components/ai_task/services.py -- STRUCTURE_FIELD_SCHEMA: Required selector: "
+         "selector.validate_selector; helpers/selector.py -- validate_selector, selector",
+    expect="real",
+)
+def _ai_task_structure_selectors():
+    from homeassistant.helpers import selector
+
+    from itertools import chain
+
+    structures = (_suggest_structure(["a", "b"]), _suggest_structure(["x", "y", "z"]))
+    selectors = list(chain.from_iterable(_selectors_of(s) for s in structures))
+    assert len(selectors) == 14
+    if _ai_task() is None:
+        # No generate_data to send a structure to: the 2025.6.0 floor's object
+        # selector has no fields or multiple key, and nothing builds one there.
+        assert raises(lambda: selector.validate_selector(selectors[1]))
+        return
+    for config in selectors:
+        selector.validate_selector(config)
+        selector.selector(config)
+
+
+def _services_yaml_selectors() -> list:
+    """Every ``fields.*.selector`` of the repository's services.yaml, or [] where it is not mounted."""
+    import yaml
+
+    path = Path(__file__).resolve().parent.parent / "custom_components" / "heatpump_optimizer" / "services.yaml"
+    if not path.is_file():
+        return []
+    catalog = yaml.safe_load(path.read_text(encoding="utf-8"))
+    return [
+        spec["selector"]
+        for body in catalog.values()
+        for spec in (body.get("fields") or {}).values()
+        if spec and "selector" in spec
+    ]
+
+
+@contract(
+    "homeassistant.helpers.selector.validate_selector",
+    "the ai_task_entity selector and every selector in services.yaml validate",
+    cite="helpers/selector.py -- validate_selector; entity selector config, domain",
+    expect="real",
+)
+def _services_selectors_validate():
+    from homeassistant.helpers import selector
+
+    for config in [SERVICES_AI_TASK_SELECTOR, *_services_yaml_selectors()]:
+        selector.validate_selector(config)
+
+
+@contract(
+    "homeassistant.helpers.selector.validate_selector",
+    "a supported_features filter naming ai_task is refused exactly where the module cannot be imported",
+    cite="helpers/selector.py -- _validate_supported_feature imports the named module and "
+         "raises Invalid('Unknown supported feature ...') on failure",
+    expect="real",
+)
+def _ai_task_filter_needs_module():
+    import importlib
+
+    from homeassistant.helpers import selector
+
+    # The shape assistant_flow.ai_task_entity_selector builds: under ``filter``,
+    # since the legacy top-level schema refuses supported_features whether or
+    # not the module imports, which would make this contract pass vacuously.
+    config = {
+        "entity": {
+            "filter": [
+                {
+                    "domain": "ai_task",
+                    "supported_features": ["ai_task.AITaskEntityFeature.GENERATE_DATA"],
+                }
+            ]
+        }
+    }
+    try:
+        importlib.import_module("homeassistant.components.ai_task")
+        importable = True
+    except ImportError:
+        importable = False
+    assert raises(lambda: selector.validate_selector(config)) == (not importable)
+
+
 # ---------------------------------------------------------------------------
 # probes
 # ---------------------------------------------------------------------------
diff --git a/tests/ha_floor_names.json b/tests/ha_floor_names.json
index 742005b736..30cb053989 100644
--- a/tests/ha_floor_names.json
+++ b/tests/ha_floor_names.json
@@ -108,7 +108,6 @@
   "module:homeassistant.helpers.service": true,
   "module:homeassistant.helpers.storage": true,
   "module:homeassistant.helpers.translation": true,
-  "module:homeassistant.helpers.typing": true,
   "module:homeassistant.helpers.update_coordinator": true,
   "module:homeassistant.loader": true,
   "module:homeassistant.util": true,
@@ -160,6 +159,7 @@
   "name:homeassistant.helpers.aiohttp_client:async_get_clientsession": true,
   "name:homeassistant.helpers.config_validation:boolean": true,
   "name:homeassistant.helpers.config_validation:config_entry_only_config_schema": true,
+  "name:homeassistant.helpers.config_validation:entity_id": true,
   "name:homeassistant.helpers.config_validation:string": true,
   "name:homeassistant.helpers.device_registry:DeviceEntryType": true,
   "name:homeassistant.helpers.dispatcher:async_dispatcher_connect": true,
@@ -196,8 +196,6 @@
   "name:homeassistant.helpers.storage:Store": true,
   "name:homeassistant.helpers.storage:UnsupportedStorageVersionError": false,
   "name:homeassistant.helpers.translation:async_get_translations": true,
-  "name:homeassistant.helpers.typing:UNDEFINED": true,
-  "name:homeassistant.helpers.typing:UndefinedType": true,
   "name:homeassistant.helpers.update_coordinator:CoordinatorEntity": true,
   "name:homeassistant.helpers.update_coordinator:DataUpdateCoordinator": true,
   "name:homeassistant.helpers.update_coordinator:UpdateFailed": true,
diff --git a/tests/harness.py b/tests/harness.py
index 3409007b11..24c668ece6 100644
--- a/tests/harness.py
+++ b/tests/harness.py
@@ -128,6 +128,19 @@ class FakeStates:
     def keys(self):
         return self._states.keys()
 
+    def async_all(self, domain_filter=None):
+        """Upstream ``StateMachine.async_all``: each state carries its ``entity_id``."""
+        if isinstance(domain_filter, str):
+            domain_filter = (domain_filter,)
+        out = []
+        for entity_id, state in self._states.items():
+            if domain_filter is not None and entity_id.split(".", 1)[0] not in domain_filter:
+                continue
+            if not hasattr(state, "entity_id"):
+                state.entity_id = entity_id
+            out.append(state)
+        return out
+
 
 class FakeBus:
     """The slice of ``hass.bus`` the integration touches: one-shot listeners.
@@ -259,12 +272,14 @@ class FakeServices:
 
     def __init__(self) -> None:
         self.calls = []
+        self.call_flags = []
         self._registry: dict[str, dict] = {}
         self._schemas: dict[tuple, object] = {}
         self.supports_response: dict[tuple, object] = {}
 
     async def async_call(self, domain, service, data=None, blocking=False, context=None, **kwargs):
         self.calls.append((domain, service, data))
+        self.call_flags.append((blocking, kwargs.get("return_response", False)))
         handler = self._registry.get(domain, {}).get(service)
         if handler is None:
             return None
@@ -272,6 +287,10 @@ class FakeServices:
         payload = schema(dict(data or {})) if schema is not None else dict(data or {})
         return await handler(FakeServiceCall(domain, service, payload, context))
 
+    def has_service(self, domain, service) -> bool:
+        """Upstream ``ServiceRegistry.has_service``: both names compare lower-cased."""
+        return service.lower() in self._registry.get(domain.lower(), {})
+
     def async_register(self, domain, service, handler, schema=None, supports_response=None, **kwargs):
         # ``supports_response`` is upstream's fifth positional parameter, which
         # ``async_register_admin_service`` passes positionally.
diff --git a/tests/hastub/homeassistant/components/ai_task.py b/tests/hastub/homeassistant/components/ai_task.py
new file mode 100644
index 0000000000..1b1e92cbd9
--- /dev/null
+++ b/tests/hastub/homeassistant/components/ai_task.py
@@ -0,0 +1,71 @@
+"""Stand-in for ``homeassistant.components.ai_task`` (absent at the 2025.6.0 floor).
+
+Names and the generate_data schema follow upstream ``ai_task/const.py`` and
+``services.py`` at 2026.12.x; ``tests/ha_contract.py`` pins them. Typed
+installs only: a floor install has no such module, so tests that want the
+floor simply do not call ``async_setup_stub``.
+"""
+from __future__ import annotations
+
+import inspect
+from enum import IntFlag
+from types import SimpleNamespace
+
+import voluptuous as vol
+
+from homeassistant.core import SupportsResponse
+from homeassistant.exceptions import ServiceValidationError
+
+DOMAIN = "ai_task"
+SERVICE_GENERATE_DATA = "generate_data"
+
+
+class AITaskEntityFeature(IntFlag):
+    GENERATE_DATA = 1
+    SUPPORT_ATTACHMENTS = 2
+    GENERATE_IMAGE = 4
+    EVALUATE = 8
+
+
+GENERATE_DATA_SCHEMA = vol.Schema(
+    {
+        vol.Required("task_name"): str,
+        vol.Optional("entity_id"): str,
+        vol.Required("instructions"): str,
+        vol.Optional("structure"): dict,
+        vol.Optional("attachments"): list,
+    },
+    extra=vol.PREVENT_EXTRA,
+)
+
+
+def async_setup_stub(hass, entities: dict[str, int], reply):
+    """Register generate_data on ``hass`` and publish ``entities`` as states.
+
+    ``reply(call_data)`` returns the structured ``data`` (or an awaitable of it,
+    or raises). Returns the list that records each accepted call's data.
+    """
+    calls: list[dict] = []
+
+    async def _handler(call):
+        data = dict(call.data)
+        calls.append(data)
+        entity_id = data.get("entity_id")
+        if not entity_id:
+            raise ServiceValidationError("No entity_id provided")
+        if entity_id not in entities:
+            raise ServiceValidationError(f"AI Task entity {entity_id} not found")
+        if not entities[entity_id] & AITaskEntityFeature.GENERATE_DATA:
+            raise ServiceValidationError(f"AI Task entity {entity_id} does not support generating data")
+        result = reply(data)
+        if inspect.isawaitable(result):
+            result = await result
+        return {"conversation_id": "stub", "data": result}
+
+    hass.services.async_register(
+        DOMAIN, SERVICE_GENERATE_DATA, _handler, schema=GENERATE_DATA_SCHEMA,
+        supports_response=SupportsResponse.ONLY,
+    )
+    for entity_id, features in entities.items():
+        hass.states.set(entity_id, SimpleNamespace(state="unknown", attributes={"supported_features": features}))
+    return calls
diff --git a/tests/hastub/homeassistant/helpers/config_validation.py b/tests/hastub/homeassistant/helpers/config_validation.py
index 9de6f6da0d..282c63f08f 100644
--- a/tests/hastub/homeassistant/helpers/config_validation.py
+++ b/tests/hastub/homeassistant/helpers/config_validation.py
@@ -4,6 +4,18 @@ def positive_int(v): return int(v)
 def positive_float(v): return float(v)
 
 
+def entity_id(value):
+    """Upstream ``cv.entity_id``: lower-cased ``domain.object_id`` or Invalid."""
+    import re
+
+    import voluptuous as vol
+
+    value = str(value).lower()
+    if not re.fullmatch(r"(?!_)[a-z0-9_]+(?<!_)\.(?!_)[a-z0-9_]+(?<!_)", value) or "__" in value:
+        raise vol.Invalid(f"Entity ID {value} is an invalid entity ID")
+    return value
+
+
 def config_entry_only_config_schema(domain):
     """The CONFIG_SCHEMA of a UI-only integration.
 
diff --git a/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.GUARD_OFF.57414d88.json b/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.GUARD_OFF.57414d88.json
new file mode 100644
index 0000000000..c3e87475c2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.GUARD_OFF.57414d88.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant.py:_item_from_structured GUARD_OFF 57414d88",
+  "killed_by": "tests/assistant.py",
+  "old": "    if not isinstance(item, dict) or \"value\" in item:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.GUARD_OFF.61ca7bde.json b/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.GUARD_OFF.61ca7bde.json
new file mode 100644
index 0000000000..3e9c180c27
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.GUARD_OFF.61ca7bde.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant.py:_item_from_structured GUARD_OFF 61ca7bde",
+  "killed_by": "tests/assistant.py",
+  "old": "    if len(filled) != 1:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.RETURN_DEL.c4220adf.json b/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.RETURN_DEL.c4220adf.json
new file mode 100644
index 0000000000..e966d7260f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant.py/_item_from_structured.RETURN_DEL.c4220adf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant.py:_item_from_structured RETURN_DEL c4220adf",
+  "killed_by": "tests/assistant.py",
+  "old": "    return renamed",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.GUARD_OFF.09a0db99.json b/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.GUARD_OFF.09a0db99.json
new file mode 100644
index 0000000000..01fe40e1af
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.GUARD_OFF.09a0db99.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant.py:answer_from_structured GUARD_OFF 09a0db99",
+  "killed_by": "tests/assistant.py",
+  "old": "    if isinstance(mapped.get(\"items\"), list):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.GUARD_OFF.372057de.json b/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.GUARD_OFF.372057de.json
new file mode 100644
index 0000000000..82d364be0f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.GUARD_OFF.372057de.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant.py:answer_from_structured GUARD_OFF 372057de",
+  "killed_by": "tests/assistant.py",
+  "old": "    if not isinstance(data, dict):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.RETURN_DEL.c1535c04.json b/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.RETURN_DEL.c1535c04.json
new file mode 100644
index 0000000000..3f3ae69180
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant.py/answer_from_structured.RETURN_DEL.c1535c04.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant.py:answer_from_structured RETURN_DEL c1535c04",
+  "killed_by": "tests/assistant.py",
+  "old": "    return json.dumps(mapped)",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.BOOLOP.a817ca19.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.BOOLOP.a817ca19.json
new file mode 100644
index 0000000000..87d56fcd05
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.BOOLOP.a817ca19.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task BOOLOP a817ca19",
+  "killed_by": "tests/assistant.py",
+  "old": "                elif not parsed.accepted and parsed.refused:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`elif not parsed.accepted or parsed.refused:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.a817ca19.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.a817ca19.json
new file mode 100644
index 0000000000..fd6bcaea36
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.a817ca19.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task GUARD_OFF a817ca19",
+  "killed_by": "tests/assistant.py",
+  "old": "                elif not parsed.accepted and parsed.refused:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`elif False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.b75e92ec.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.b75e92ec.json
new file mode 100644
index 0000000000..6d10d0586b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.b75e92ec.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task GUARD_OFF b75e92ec",
+  "killed_by": "tests/assistant.py",
+  "old": "        if user_input is not None:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.dcecad83.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.dcecad83.json
new file mode 100644
index 0000000000..f0e593e063
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.dcecad83.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task GUARD_OFF dcecad83",
+  "killed_by": "tests/assistant.py",
+  "old": "            if not entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.e2969db2.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.e2969db2.json
new file mode 100644
index 0000000000..a66525c78b
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.e2969db2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task GUARD_OFF e2969db2",
+  "killed_by": "tests/assistant.py",
+  "old": "        if ai_task_available(self.hass):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.e4f24547.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.e4f24547.json
new file mode 100644
index 0000000000..57ea020dd3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.GUARD_OFF.e4f24547.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task GUARD_OFF e4f24547",
+  "killed_by": "tests/assistant.py",
+  "old": "                if parsed.error:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.RETURN_DEL.53c9c2a1.json b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.RETURN_DEL.53c9c2a1.json
new file mode 100644
index 0000000000..54e9e1cdd3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/ConfigAssistantMixin.async_step_assistant_setup_ai_task.RETURN_DEL.53c9c2a1.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:ConfigAssistantMixin.async_step_assistant_setup_ai_task RETURN_DEL 53c9c2a1",
+  "killed_by": "tests/assistant.py",
+  "old": "                    return await self.async_step_quick_setup()",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin._render_assistant_export.GUARD_OFF.e2969db2.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin._render_assistant_export.GUARD_OFF.e2969db2.json
new file mode 100644
index 0000000000..7c8473d5e5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin._render_assistant_export.GUARD_OFF.e2969db2.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin._render_assistant_export GUARD_OFF e2969db2",
+  "killed_by": "tests/assistant.py",
+  "old": "        if ai_task_available(self.hass):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.BOOLOP.7589e877.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.BOOLOP.7589e877.json
new file mode 100644
index 0000000000..1d7d2de3b3
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.BOOLOP.7589e877.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant BOOLOP 7589e877",
+  "killed_by": "tests/assistant.py",
+  "old": "        if answer and entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if answer or entity:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.BOOLOP.f98f574a.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.BOOLOP.f98f574a.json
new file mode 100644
index 0000000000..30f360e54a
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.BOOLOP.f98f574a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant BOOLOP f98f574a",
+  "killed_by": "tests/assistant.py",
+  "old": "        if not answer and not entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: BOOLOP (`if not answer or not entity:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=11."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.24dbc1db.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.24dbc1db.json
new file mode 100644
index 0000000000..4a15aa152f
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.24dbc1db.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant GUARD_OFF 24dbc1db",
+  "killed_by": "tests/assistant.py",
+  "old": "        if not entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=12."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.7589e877.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.7589e877.json
new file mode 100644
index 0000000000..c0fca08d9e
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.7589e877.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant GUARD_OFF 7589e877",
+  "killed_by": "tests/assistant.py",
+  "old": "        if answer and entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=2."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.f98f574a.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.f98f574a.json
new file mode 100644
index 0000000000..d1d29a7417
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.f98f574a.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant GUARD_OFF f98f574a",
+  "killed_by": "tests/assistant.py",
+  "old": "        if not answer and not entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.RETURN_DEL.0138e3da.json b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.RETURN_DEL.0138e3da.json
new file mode 100644
index 0000000000..1c3474623c
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.RETURN_DEL.0138e3da.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant RETURN_DEL 0138e3da",
+  "killed_by": "tests/assistant.py",
+  "old": "            return await self._render_assistant_export(ctx, errors={err_field: err_key})",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=5."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.5a0235ab.json b/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.GUARD_OFF.3c5d92ac.json
similarity index 70%
rename from tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.5a0235ab.json
rename to tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.GUARD_OFF.3c5d92ac.json
index 1a9f8afb29..b1444d8a12 100644
--- a/tests/mutation_ledger/killed_by/assistant_flow.py/OptionsAssistantMixin.async_step_assistant.GUARD_OFF.5a0235ab.json
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.GUARD_OFF.3c5d92ac.json
@@ -1,6 +1,6 @@
 {
-  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:OptionsAssistantMixin.async_step_assistant GUARD_OFF 5a0235ab",
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:async_answer_from_ai_task GUARD_OFF 3c5d92ac",
   "killed_by": "tests/assistant.py",
-  "old": "        if not answer:",
+  "old": "    if not ai_task_available(hass):",
   "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
 }
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.GUARD_OFF.538c57c9.json b/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.GUARD_OFF.538c57c9.json
new file mode 100644
index 0000000000..341186f8af
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.GUARD_OFF.538c57c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:async_answer_from_ai_task GUARD_OFF 538c57c9",
+  "killed_by": "tests/assistant.py",
+  "old": "    if not isinstance(response, dict):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.RETURN_DEL.532eceaf.json b/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.RETURN_DEL.532eceaf.json
new file mode 100644
index 0000000000..fe34664420
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/assistant_flow.py/async_answer_from_ai_task.RETURN_DEL.532eceaf.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/assistant_flow.py:async_answer_from_ai_task RETURN_DEL 532eceaf",
+  "killed_by": "tests/assistant.py",
+  "old": "    return assistant.answer_from_structured(response.get(\"data\"))",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: RETURN_DEL (`pass`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.bdae07c9.json b/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.bdae07c9.json
new file mode 100644
index 0000000000..23d3be31f2
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.bdae07c9.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_suggest_settings GUARD_OFF bdae07c9",
+  "killed_by": "tests/assistant.py",
+  "old": "    if entity:",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.e1319725.json b/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.e1319725.json
new file mode 100644
index 0000000000..883d032af5
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.e1319725.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_suggest_settings GUARD_OFF e1319725",
+  "killed_by": "tests/assistant.py",
+  "old": "    if bool(answer) == bool(entity):",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=3."
+}
diff --git a/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.f2ae85ef.json b/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.f2ae85ef.json
new file mode 100644
index 0000000000..e8c00799ea
--- /dev/null
+++ b/tests/mutation_ledger/killed_by/services.py/handle_suggest_settings.GUARD_OFF.f2ae85ef.json
@@ -0,0 +1,6 @@
+{
+  "anchor": "custom_components/heatpump_optimizer/services.py:handle_suggest_settings GUARD_OFF f2ae85ef",
+  "killed_by": "tests/assistant.py",
+  "old": "            if err.kind == \"unavailable\":",
+  "reason": "Recorded by `mutation_table.py --pin-killed`: GUARD_OFF (`if False:`) took tests/assistant.py from rc=0 failed=0 to rc=1 failed=1."
+}

## Before you return the verdict (P275)
Run `python3 -I tools/audit/carry_audit.py check --body <PR body file> --comments <file holding [{"id": 0, "body": <verdict.md text>}]>`. Give every reported item its own `Carry: <GROUP> | #<issue> | O<n> | dismissed: <reason>`;
an evidence line flagged by its wording takes `Carry: dismissed: evidence, not a finding`. Return the verdict only at rc 0.
