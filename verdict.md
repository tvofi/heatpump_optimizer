Design review: revise c1252451e4479d9db849faed5ff0770303e3f396 class-open

Seat: design-reviewer-r11-d12-no-indoor-learners. Note read at c1252451 (design/r11-d12-no-indoor-learners); code read at the predecessor head the note names, 021356b75a (R11-D12-no-indoor-house, unmerged), against base 004f30d3f5. Line numbers below are at 021356b75a.

## Revise points

1. class-open: axis d12 unenumerated (no indoor, list whole -> accuracy drift watch). design.md "The behaviour change" table and "Sibling sites": `_record_accuracy`'s `actual_now` (coordinator.py:9771) is also `AccuracySample.actual_temp` (coordinator.py:9796), which `AccuracyTracker.temperature_bias` (accuracy.py:370-380) feeds to `_async_watch_learning_drift` (coordinator.py:9417-9466): the `accuracy_drift` repair issue and the learner auto-rollback through `_apply_learner_payloads`. It also feeds `temperature_mae` and the day-ahead replay's realised room line (accuracy.py:607). On a no-indoor install all of these read None today, so the drift watch can never alarm or roll back. After this design they read the whole-list mean. The note names none of these outputs. They are absent from the owner-facing table, from the sibling list and from the D12 matrix. The note also dismisses `_inputs_unhealthy` (coordinator.py:9378-9380) as "no room value", but that is the health flag gating the rollback, which room evidence would now feed. Fix wanted: add the drift alarm and rollback, MAE and replay line to the owner table with their before and after, and say why they must move with the one-step sample or gate them out. Say whether `_inputs_unhealthy` must count `rooms_partial`. Add a matrix row (no indoor, list whole for N days with a biased model: alarm and rollback either fire or are pinned not to) with its null control (indoor present: byte-identical).

2. class-open: sibling call site not in the shape (sysid). design.md "Owning seam and shape", Coordinator bullet: it says "the three call sites (house learner, curve comfort, `_record_accuracy`) pass the flag". The fourth caller of the predicate is `_run_system_identification`'s `sysid.hold_reason(...)` (coordinator.py:10798-10803), and it is not named. With the default `rooms_whole=False`, an armed experiment on a no-indoor install would hold on `rooms_partial` forever. That contradicts the table's "the step-response experiment's stand-down" and matrix rows 4 and 6 ("house loss incl. sysid stand-down"). Passing the flag is a product change the owner statement does not state in plain terms. An armed step-response experiment overrides the pump's commanded power (coordinator.py:10786-10789), and `arm_refusal` has no indoor gate (sysid.py:2822 onward). With the flag passed, such an experiment would run on the whole-list mean on these installs. Fix wanted: name the site, decide whether the experiment runs on room evidence or stays held, state that in the owner table, and give it a matrix row (armed experiment, no indoor, list whole and then partial for one cycle: runs, then stands down).

## Checked, no point

- Seam: `thermal_model.learner_room_unread` stays the one predicate. `rooms.py` owns the list semantics in its existing `_READINGS` side table (rooms.py:108-118), and the coordinator gains no attribute. No new write path into another module's state.
- Shape against the finding: the house loss, curve comfort and lead-time learners are the ones the brief names. Internal gains rides the house residual (coordinator.py:9175-9190) and is stated.
- Evidence plan: rows 4 and 6 fail at 021356b7, because `learner_room_unread` returns `INDOOR_UNCONFIGURED_FREEZE` there (thermal_model.py:1606-1631). Goldens: no fixture configures a room list, so claim files stay byte-identical. The harness is the designer's probe under the owner order (no finder harness), to be committed and run at both ends.
- Sibling designs in flight: design/R11-OUTSIDE-ROOMS-3B 09049ddbbd touches `rooms.py`'s lift only (`lifted`, `floor_limits`), so the seams do not overlap. design/r11-owner-flow-meter-heat 2651b7376e makes one passing mention and claims no seam.
- Cost: four production files plus tests and a harness, which fits L.
- The round note's vacuous_probe was not run: the head is a design note with no code. The note assigns it to the fixer before handoff.

## Notes for the fixer

- `rooms.record`'s "previous cycle" must be the same pair as `_close_fabric_interval`'s baseline (`_last_house_sample`, coordinator.py:5574-5579). If `_update_current_state` runs more than once between two learner cycles (a manual refresh, a restart), the both-ends check compares a different pair from the replay's start. Pin that the two advance together, or key the prior readings to the baseline. Carry: R11-D12-no-indoor-learners
- Counter spans (coordinator.py:1215, `_async_learn_heat_span`): whole-at-both-ends must hold on every cycle of the span. It does if `raw` carries `rooms_partial` into `_replay_gate`'s clean flag, as the note implies. Pin it with a span whose membership changes mid-span. Carry: R11-D12-no-indoor-learners

## Out of scope, reported (D12)

- `tools/audit/enumerate.py d12-cells` lists no level for the room-list axis (`CONF_ROOM_TEMPERATURE_ENTITIES` present or absent); the designer reported this first. Carry: dismissed: pending orchestrator routing, no live group owns d12 levels
- The two-zone, no-indoor `_async_learn_lower_floor_loss` replays from the plan stand-in. Unmeasured; the designer reported it first. Carry: dismissed: measure first before carrying as finding
