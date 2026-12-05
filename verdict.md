Design review: approve ec9e6994aae42d944801992aeafe4f0de571e34e

Seat: design-reviewer-r11-d12-no-indoor-learners, round 2. Note read at ec9e6994aa (design/r11-d12-no-indoor-learners). Code read at the predecessor head the note names, 021356b75a (R11-D12-no-indoor-house, unmerged), against base 004f30d3f5. Line numbers below are at 021356b75a. The review covered `git diff c1252451e4..ec9e6994aa` and the previous verdict 0a128b2812.

## Previous revise points

1. Drift watch, MAE, replay and `_inputs_unhealthy`: closed. The owner table now has R1 rows for the one-step sample (`temperature_mae`, `trust`, `temperature_bias`, `measured_since`) and for the drift watch (alarm and rollback), each with before and after. The note gives a reason for moving them with the sample instead of gating them out. Matrix row 12 adds the biased-model case: whole for 6 days, then one partial cycle (alarm without rollback), then the indoor null control. Checked in the code: `_inputs_unhealthy` (coordinator.py:9378-9380) goes through `_learning_frozen` -> `learning_freeze.reason`, and an unconfigured slot does not freeze (learning_freeze.py:180). So a no-indoor day is healthy today, and adding only the rooms-partial reason leaves no-list and two-zone installs as they are. `auto_rollback_justified` (snapshots.py:173-180) reads that day health. The note's "alarm still raises, rollback blocked" therefore matches the code. `trust` reaches `_confidence_margins` (coordinator.py:8898), and the lead-time row covers that.
2. sysid as the fourth caller: closed. The note names it and decides it stays held. The predicate's new argument is optional, and `sysid.hold_reason` calls `learner_room_unread(config)` with no second argument (sysid.py:1752), so its answer is today's. Matrix row 13 pins it, and the note withdraws revision 1's stand-down row. The arm-time question goes to the owner as an out-of-scope carry, so no decision blocks this group.

Both fixer notes from round 1 are built into the design as F1 (the baseline bit advances in `_close_fabric_interval` beside `_last_house_sample`) and F2 (a span folds only if every cycle was whole).

## Checked, no point

- Seam: `thermal_model.learner_room_unread` stays the one predicate. `rooms._READINGS` (rooms.py side table) holds the list state. The coordinator only calls these, so no new write path is added.
- Shape: every changed output is one of the three learners the brief names or the accuracy record that guards them, and the note gives the reason for each. `rooms.house_c` returns `summarize(...).mean_c`, which is the whole-list mean whenever F holds. So "`room_temperature` is the whole-list mean under F" is true at 021356b7.
- Sibling sites: the note's grep matches the tree. The readers of `_inputs_unhealthy` are the drift watch (9405) and the factory-reset undo point (1508). The readers of `trust`/`temperature_mae` are `summary`, sensor.py:1975, debugger.py:425 and `_confidence_margins`. All of them are named.
- D12 matrix: indoor present/absent x list none/whole/partial x quorum met/not met x one room/20 rooms x single/two-zone. Each row is tested on all six outputs, and row 1 is the null control. The axes the predicate cannot reach are stated with the reason.
- Evidence: rows 4, 6 and 12 fail at 021356b7, because `learner_room_unread` returns `INDOOR_UNCONFIGURED_FREEZE` there and the sample's `actual_temp` is None. The probe runs at both ends, and it shows the plan stand-in is vacuous (bias 0.0, trust 1.00, never alarms). No golden configures a room list, so the claim files stay byte-identical.
- Sibling designs: design/R11-ARCH-fabric-learner 221c246ece moves `_last_house_sample` into a learners-seam object (its design.md:87) and leaves `_close_fabric_interval` whole. That is an ordering interaction, not a second claim on the seam (see the fixer note). design/R11-D3-PINS-fabric fabdb28000 cites `_file_lead_predictions` only as a mutation-pin site. design/R11-OUTSIDE-ROOMS-3B 09049ddbbd touches only the rooms lift.
- Cost: three production files (sysid.py has dropped out), plus tests and a harness. That fits L.
- The round note's vacuous_probe was not run: the head is a design note and has no code. The note assigns it to the fixer before handoff.

## Notes for the fixer

- `_file_lead_predictions` (coordinator.py:9944-9990) also files the tank's lead record (`_file_dhw_lead_predictions`) and the day-ahead replay promise (`note_promise`). "Files no lead note at rooms partial" must skip only the room `note_lead_prediction` loop. The tank record must stay byte-identical, and a test should pin that. Also decide whether the replay promise is filed at rooms partial, and pin the choice. Carry: R11-D12-no-indoor-learners
- With the rooms-partial reason in `_inputs_unhealthy`, a weekly snapshot or factory-reset undo point taken on a partial tick on a no-indoor list install is tagged unhealthy, and `best_restore` then skips it. That matches indoor parity but is not in the owner table. Pin it in matrix row 12, and state it in the PR body's behaviour section. Carry: R11-D12-no-indoor-learners
- If design/R11-ARCH-fabric-learner lands first, `_last_house_sample` moves into a learners-seam object. F1's baseline bit must move with it and advance at the same point. The F1 pin ("the two advance together") is the guard for this, so keep it as a test and not only as a comment. Carry: R11-D12-no-indoor-learners

## Out of scope, reported (D12)

- `tools/audit/enumerate.py d12-cells` lists no level for the room-list axis (`CONF_ROOM_TEMPERATURE_ENTITIES` present or absent). Carry: dismissed: pending orchestrator routing, no live group owns d12 levels
- On a two-zone, no-indoor install, `_async_learn_lower_floor_loss` replays from the plan stand-in. Not yet measured. Carry: dismissed: measure first before carrying as finding
- `sysid.arm_refusal` has no indoor gate, so a no-indoor install can arm a step-response experiment that then holds forever. Refusing at arm or running on room evidence is an owner product decision. Carry: dismissed: pending owner decision, no finding names it
