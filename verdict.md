Fix review: merge e6ac29cea64ae971b31832f403510e8bc637a3c8

bus-nonce: 8d05bab9fc9212d47ce81bd3b9e1f892

## Scope

Round 1: a full review of this head. No earlier verdict ref exists for PR #4325. `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` printed nothing, so the role contract is current.

## Findings

- When availability goes false between render and submit, the error is keyed on a field the re-rendered form does not show. In `OptionsAssistantMixin.async_step_assistant` (options page) and `ConfigAssistantMixin.async_step_assistant_setup_ai_task` (setup step), an AI Task entity that loses availability after the form rendered and before submit gets its error keyed on `ai_task_entity`. The re-render extends the schema with that field only `if ai_task_available(self.hass)`, so the error names a field the form no longer carries. Home Assistant's form shows field errors only for schema fields, so the user sees the picker disappear and no message. `tests/assistant.py` "presence: entity removed before submit is unavailable" asserts the error key and the absence of the call, never the re-rendered schema. The setup step has no check for this race. This is a narrow race whose symptom is visible (the field vanishes), and nothing is written or lost. Remedy: key `unavailable` on `base` when the field will not be re-rendered. Carry: R11-OPTIONS-FLOW-CONSOLIDATION

## Evidence

- Head reviewed: e6ac29cea64ae971b31832f403510e8bc637a3c8. The PR API reads the same head SHA. Merge base: 870a610b01925eacfc0f9cba97b60791ba08c83c.
- CI: `merge_train.py classify e6ac29ce --pr 4325` exits 0 with `GREEN e6ac29cea64ae971b31832f403510e8bc637a3c8 pending: none red: none` (ev/classify-final.txt). Cloud CI ref ciproxy/4325-e6ac29ce (5b13ebdf) RESULT.md reads `VERDICT: PASS` at this head: run.sh `MODE: SCOPED -- 39 script(s) run`, and selftests, structure, policy_lint, brief_lint and closure-no-copies each rc 0 (ev/ciproxy-RESULT.md). The packet digest shows `tests / nightly-status` failing. That check is not in `merge_train.py owed-reds` (ev/owed-reds.txt), so it is owed no answer and blocks nothing.
- Merge with main: `git merge-tree --write-tree origin/main e6ac29ce` exits 0 (`LEDGER-MERGE: resolved tests/closures.json`, tree ecd07185). There is no conflict.
- Step 1, mutation proof: I re-ran the PR's two named repairs by hand. `assistant_flow.py` BOOLOP `and`->`or` at the setup refusal-only arm is KILLED (`1 of 155 assistant checks FAILED`). Dropping the `vol.Invalid` catch is KILLED (`MultipleInvalid: extra keys not allowed @ data['structure']` escapes the flow).
- I also wrote 13 mutants of my own, outside the drawn set, and every one was killed: options one-source guard off; err_field `base` dropped; service exactly-one check weakened to both-empty; timeout 60->600; `finish_setup` menu ungated; feature bit ignored (Python and card); timeout mapped to unavailable; card Apply ignoring `_asstSource` (killed by the Apply-after-Ask check, whose `JSON.parse` of the empty pasted answer throws); card service gate off; setup notes not sent; options schema field ungated; service `failed` mapped to unavailable. The list with rc and failing lines is in ev/reviewer-mutants.txt. Every file was restored afterwards and `git diff` is clean.
- Kernels: `cloud-setup.sh --kernels python3 tests/assistant.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- Vacuous probe (round note), at the head against the merge base: `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (2 line revert(s), 0 hand-owed)` (ev/vacuous-probe.txt).
- Head runs: `tests/assistant.py` ALL 155 PASSED, `node tests/card.mjs` ALL CARD CHECKS PASSED, `tests/structure.py` STRUCTURE RATCHET PASSED (ev/head-runs.txt). These match the body's figures of 155 and PASSED. I did not re-derive the other figures in the body (config_flow_steps 923, doc_claims 473, entities 3114, ha_contract 125/78 and the 2025.6.0/2025.7.0 wheel reads). They are covered only by CI's GREEN and the ciproxy PASS at this head.
- Step 2, finder's harness: none exists (owner item). As the body says, the design's D12 matrix and its null controls are the measurement.
- Steps 3 and 6, D12: the transport reaches the control-surface axis (options page, setup step, action, card), and each surface has checks. The HA-version axis (floor without the service, typed stub, and 2025.7 without `structure`) is covered by checks. The plant axes go through the same part 2 catalog and parser, which is checked by the parity row. I found no reachable row missing. The class rule in the body (`grep -n "elif not parsed.accepted and parsed.refused"`) returns 597, the paste setup step that was already on main at the merge base, and 635, which this PR closes.
- Step 4: `env_drift.py --all` prints `NO UNCLAIMED DRIFT: 57 scenario(s)` and `NO STALE FIXTURE: 57`. Neither claim file is in the diff.
- Step 5: `VERSION` and `RELEASE_NOTES.md` are untouched, and the manifest `version` is 10.4.14 at both the base and the head. The only manifest change is `after_dependencies` gaining `ai_task`. The body's floor read shows an absent after-dependency does not fail setup at 2025.6.0. I did not re-derive that read.
- Step 14: archscore dS +0.0000 and a structure ratchet with no budget change are taken from the body, the ciproxy run and CI's arch-score check (success). No budget file is in the diff.
- Step 16: the diff adds no actuator write and no write refusal.
- Head: the body's `## Head` names e6ac29ce, which is the head I measured.
