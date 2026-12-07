Fix review: merge dcc5d72edec75e386fbea2da0fe761e32d1daa58

bus-nonce: b5ba1057fd1f7e8b96535b81bf95efda

Round: first review of #4136 (no earlier verdict in the PR's comments). The head I measured is dcc5d72edec75e386fbea2da0fe761e32d1daa58, and it is still the PR's live head.

## Evidence

- RESULT CI: `merge_train.py classify dcc5d72edec75e386fbea2da0fe761e32d1daa58 --pr 4136` prints `GREEN dcc5d72edec75e386fbea2da0fe761e32d1daa58 pending: none red: none`, rc 0. The review packet's `head-ready` refusal is GraphQL being unreachable from this seat (HTTP 403), not a check state. classify decides, and it reads GREEN.
- RESULT merge: `git merge-tree --write-tree origin/main dcc5d72edec75e386fbea2da0fe761e32d1daa58` exits 0, so there is no conflict. The merge base is 004cfc9296.
- RESULT untouched files: across the three-dot diff, VERSION, manifest.json, RELEASE_NOTES.md, tests/golden/claimed_drift.txt and card_claimed_drift.txt are all unchanged, and nothing under tests/golden/ moves. The only changes to tests/structure_budgets.json are decreases (class_excess_loc 16980->16979, max_class_loc 7619->7618, module_excess_loc 21660->21658).
- RESULT feature scripts at the head (ev/head_scripts.txt): features_model `ALL 82 ... PASSED`, features_inputs `ALL 49 ... PASSED`, features_actuation `ALL 116 ... PASSED`, guard_pins `ALL 485 ... PASSED`, block_duty `ALL 249 ... PASSED`.
- RESULT kernels (ev/kernels.txt): I ran features_model, features_inputs and features_actuation under `cloud-setup.sh --kernels`. Each one printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- RESULT mutation, the whole diff (ev/mutants_combined.txt): `mutant_run.py --report-only --diff 004cfc9296...HEAD --path custom_components` drew 53 mutants (`--list`). The command ran features_model, features_inputs, features_actuation, block_duty and guard_pins in sequence. It printed no `SURVIVED` line and exited rc 0, so all 53 were killed. This covers the seven LINE_REVERTs the body names (coordinator 5616/8980/9762, thermal_model 1609/1628, pump_arbiter 1698, boost 1037). Null control (ev/mutants_null_control_true.txt): the same driver on rooms.py with `--cmd true` prints SURVIVED lines, including rooms.py:157 CONST_SWAP `[0]`->`[1]`, which the real run killed.
- RESULT my own mutants (ev/targeted_mutants.txt). In `whole_since`, changing the restart default `(True, True)` to `(False, False)` turns features_inputs red (1 of 49). In `advance`, changing the first-close default `(now, now)` to `(False, False)` turns features_model red (4 of 82). Deleting `rooms.advance` from `_close_fabric_interval` (F1) turns features_model red (3 of 82). All three are killed.
- RESULT vacuous probe (round note), `--base 004cfc9296`: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT finder's harness, `dev/audit/harnesses/r11_no_indoor_learners.py`, run at the predecessor handoff 36851e27d4 and at the head (ev/harness_base_36851e27d4.txt, ev/harness_head.txt). Part 1 is identical at both ends and reproduces the body's figures: H +0.079 K and scale 0.9900 on the 20->19 drop, +2.000 rejected on the 2-room flip; lead sigma H/F 0.600, P 0.000; curve +0.20/+0.20/+0.50; drift F bias 0.6, alarm day 5, trust 0.80; P bias 0.0, trust 1.00. Part 2 differs only in its seven no-indoor list rows. At the base all seven read `0 | not_configured:indoor_temp_entity | False | None | False`. At the head, "one room, read" and "20 rooms, all read" read `1 | None | True | 20.9 | True`, and the other five read `0 | rooms_partial | False | None | False`. The indoor null-control row reads the same at both ends. This matches the body.
- RESULT fix reverted: I copied the head's tests onto 36851e27d4's production. They cannot run there: the predecessor's base predates main symbols they import (ev/fix_reverted_36851e27d4.txt). So the fix-reverted direction rests on the LINE_REVERT kills above, which put back each of this PR's learner lines one at a time at the head.
- RESULT D12 matrix (round-note owner order): tests/features_model.py's `R11-D12-no-indoor-learners` section drives rows 1-10 through the production coordinator methods. They cover indoor present/absent, list none/whole/partial, quorum met/not, one room/twenty, and single-zone/two-zone. Each row reads health, curve, sample, lead score, house fold/freeze/clean and sysid. The section also tests F1, row 11 (lead filing), row 12 (drift alarm/rollback/snapshot tag), and row 15 (Carry 0) in features_actuation. The axes the change does not reach (buffer, secondary heat, mixing valve, DHW, control surface, emitters, cooling) are argued in the body: the predicate reads only the indoor key, the room list and the zone flag. Every row this change reaches is enumerated and tested.
- RESULT enumeration rule: the body's grep, re-run at the head, finds `learner_room_unread(` calls at coordinator 5616, 8980, 9371, 9762 and 9963 and sysid 1751. Each is dispositioned in the body (sysid is unchanged by design, row 13).
- RESULT owed reds: classify shows none at this head. The earlier `tests / closures` and `tests / mutation` reds (at 413bd3796f) are answered under the body's `## Red checks`.
- Unmeasured observation, not a finding: `rooms.advance` runs only on the fabric close, inside `async_run_optimization`, and `_record_accuracy` also runs in fixed modes. In those modes the baseline bit can lag, exactly as `_last_house_sample` already does. This is the approved design's F1 coupling.
- Note: figure: the body's `## Figures` counts (`ALL 47`/`ALL 21`) were measured at earlier heads, as the body says. At this head the counts are 82/49. figure_lint marks the vacuous_probe path `unverified` because the probe is not a tree path.

## Findings

- Residual (D12, from the body's forward-carry): `tools/audit/enumerate.py d12-cells` lists no level for the room-list axis. Carry: dismissed: pending orchestrator routing, no live group owns d12 levels
- Residual (D12, from the body's forward-carry): on a two-zone, no-indoor install, `_async_learn_lower_floor_loss` replays from the plan stand-in. This has not been measured. Carry: dismissed: measure first before carrying as finding
- Residual (D12, from the body's forward-carry): `sysid.arm_refusal` has no indoor gate, so a no-indoor install can arm an experiment that then holds. This needs an owner product decision. Carry: dismissed: pending owner decision, no finding names it

## Friction

none
