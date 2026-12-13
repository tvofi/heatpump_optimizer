Closes R11-D12-TWOZONE-NO-LOWER-LEARNER and builds its Carry 0 (moved from R11-D12-no-indoor-lower-floor, item 9d280c72), re-measured at the merge base with the same harness and arm (Null control). On a two-zone model with the indoor entity mapped and no lower-floor sensor configured, the fabric baseline `_last_house_sample` held the room-temperature stand-in as its lower zone, so every house-learner replay opened that zone about 1 K cold of the floor it models; the upper zone then received less inter-zone heat than the plant passed up, and `_async_learn_house_heat_loss` booked the gap as loss. The suspected cause is confirmed: carrying the modelled lower zone removes the drift (Null control below).

The fix: `_closed_carrying_lower_zone` (coordinator.py, seam `learning` in `tests/seam_map.json`) closes the interval as before and, on two zones with no `lower_floor_temp_entity`, replays the closed interval through `_replay_interval` (the inputs both learners replay) and writes the replay's lower zone into the new baseline through `fabric_learning.carried_lower_zone`; with no interval (hot-water dwell, unread power, a gap outside the sample bounds) or a failed replay, the opening baseline's value holds. The published state, the solver's start state and every comfort reader keep the stand-in: only the learners' baseline moves.

Choice between the brief's two shapes (fixer.md step 17), measured with the companion harness `dev/audit/harnesses/twozone_lower_carry.py` (sha1 bc4c2231a0d591dfa7d7a6a4009818fab2f6c454) at 384 cycles, P=1.43: with the plant's true `house_heat_loss_scale` at 1.2 / 0.8, the carried learner reaches 1.1999 / 0.8000 on the no-lower arm, as the lower-sensor arm does. Freezing the house learner on two zones with no lower sensor (the losing alternative) holds the scale at its configured 1.0 on that arm whatever the plant (a frozen learner does not move), so a mis-sized nameplate is never corrected on that install class; it also adds a second freeze reason beside `learner_room_unread`. Other alternatives not taken: (a) carry the modelled lower zone in the published state (`_update_current_state`), which would also move the solver's start state and the comfort readers (`_guard_floor_hold`, `_track_curve_comfort`, `_async_drive_pumps`) onto a model value: a wider product change than the brief, and those readers would treat the model's value as evidence; (b) fall back to the plan's `lower_temp_trajectory` (`_open_loop_plan_value`), which needs a solve between cycles and starts from the same stand-in; (c) no hold on a missing interval, which reverts the baseline to the stand-in at every hot-water dwell, more often than the lower zone's convergence time.

Round-1 repair (verdict/4252 at 284c168afe, `blocked bbcb35e003 class-open: axis d12 unenumerated`), against each blocking point:
- **Heat-counter span axis.** The span keeps the carried lower zone: a counter span (re)opened this cycle anchors at the learners' baseline (`HeatEnergyMeter.settle`), so its replay opens from the same modelled lower zone as the per-cycle learners, which is the fix's purpose; anchoring it at the stand-in would reintroduce the cold opening on counter installs. A new check runs one real `_async_learn_interval` with the counter's first read opening a span at that cycle and reads the meter's anchor: two zones with no lower sensor anchor at the carried 22.4 (20.6 when the replay fails), a mapped lower sensor and one zone at the read 21.0. The reviewer's M10 fails it (Mutation proof).
- **Companion harness.** `dev/audit/harnesses/twozone_lower_carry.py` now times `_closed_carrying_lower_zone` (the name at the head) and counts the carry's own replays (`_replay_interval` calls labelled `Lower zone carry`); a third arm `no_lower_no_indoor` maps neither sensor. Cost figures re-taken at the new head (Figures).
- **M9 (residual, own seam, built).** A check steps one interval with the outdoor moved from -9 (opening) to -5 (current) through the carry, a learner's `_replay_fabric` and `_propagated_slab`, spying `_replay_step`'s outdoor argument: `[-9.0, -9.0, -9.0]`. M9 reads `[-5.0, -5.0, -5.0]` and fails it.
- **Replay with no reader (follow-up, own seam, built).** The carry now also requires `learner_room_unread(ctx._config) is None`: with no indoor entity the house learner and a counter span's house fold are frozen and the lower learner needs a lower sensor, so the carry had no reader. Finder harness `no_lower_sensor` arm: `replays=0` at the merge base 7f730058b1, `95` at round 0's live head 21b32a7d53, `0` at this head, `house_scale` and `model_lower_U` identical at all three. The matrix's `no indoor` row now reads the stand-in kept, no replay.


## Head

`40689c631895d5795e6582d373d98bfbef7f9adf` merges the authored code head `2094e105a202cc31ebed53b58bbbb7be3d63be72` and then merges origin/main `9c732e5dc2` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`2094e105a202cc31ebed53b58bbbb7be3d63be72` merges origin/main `8938c1bc223d61509b662a87c15188e9ba3813ff` into the PR's live head `d74d57981bb8fad664085d8968a9fd5996fc5d8a`; the one conflict, `tests/features_model.py`, was two appended blocks at the file's end and keeps both whole (this PR's `R11-D12-TWOZONE-NO-LOWER-LEARNER` section, then main's `R11-OUTSIDE-HYBRID-SOURCE-P3` section), no check edited: `PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ALL 185 FEATURE CHECKS (MODEL SEAM) PASSED`, against 176 at d74d5798, 180 at 8938c1bc and 171 at their merge base 884ac91c80 (171 + 5 + 9 = 185). `tests/structure_budgets.json` and `tests/closures.json` resolved by the ledger driver (`class_excess_loc` 16825, `max_class_loc` 7529); `python3 tests/structure.py` at the merged tree measures every row at its merged budget, so nothing is re-recorded. Measured 2026-12-13T04:00Z-04:20Z.

`d74d57981bb8fad664085d8968a9fd5996fc5d8a` merges the authored code head `270be0e3d36c92f341645b79ee39069cd406d1e4`.

`270be0e3d36c92f341645b79ee39069cd406d1e4` sits on `b2820ed6c7`, the merge of origin/main `884ac91c80b41cb9b7d40d73830bf97e43f94684` into the PR's live head `520bbab05534b115431f712cfdb85582beaa12e6`, and records `class_excess_loc` 16836 -> 16833 (`python3 tests/structure.py --record`; the coordinator-class docstrings this branch shortened), measured 2026-12-13T00:09Z.

`17b56350cb7f88451e2188ab26dd2d815511ce2c` merges the authored code head `fe38b69b253a802ab2a62ab8d26c7192027ed278`.

`fe38b69b253a802ab2a62ab8d26c7192027ed278` (handoff/r11-d12-twozone-no-lower-learner-4252-repair): four commits on bbcb35e003 and a merge of the PR's live head 21b32a7d53 (`ci: merge main`, the bot's main merge that followed the verdict), so the handoff fast-forwards the PR. Merge base origin/main 7f730058b123f74047a94c8b455b6114bfbf76a5, the tip at measurement; measured 2026-12-12T17:25Z-18:15Z at this head, steps 2-8 re-executed after the merge. The first pass at abe93db55d (before the merge, base dc0facbae7) is not restated.

## Mutation proof

Killing check: `env PYTHONPATH=tests/hastub python3 tests/features_model.py`, section `R11-D12-TWOZONE-NO-LOWER-LEARNER`.

`python3 tools/audit/seat/mutant_run.py --probe --diff <base>...HEAD --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, one call per site at this head: 1111 against bbcb35e003 (this round's own revert, the gate without `learner_room_unread`), the rest against 7f730058b1 (every LINE_REVERT `--list` draws there):

```
PROOF custom_components/heatpump_optimizer/coordinator.py:1111 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:5764 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:1094 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:1139 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

The same command at `270be0e3d3` (the merge of main moved the lines; 1094 -> 1096, 1139 -> 1141, 5764 -> 5763), base `884ac91c80`:

```
PROOF custom_components/heatpump_optimizer/coordinator.py:1096 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:1141 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:5763 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

The same command at `2094e105a2` (main's merge moved 5763 -> 5765), base `8938c1bc22`:

```
PROOF custom_components/heatpump_optimizer/coordinator.py:5765 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:1096 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:1141 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

5764 is the fix's own revert (`interval = self._close_fabric_interval()`); 1094 and 1139 restore the dropped `outdoor` parameter, which the M9 check now also pins by value.

Hand mutants at this head, `features_model.py`, each against the unmutated control `ALL 175 FEATURE CHECKS (MODEL SEAM) PASSED`:
- M10 (the span anchor back to the stand-in, `replace(coord._last_house_sample, lower_floor_temperature=ctx._current_state.lower_floor_temperature)` in `_async_learn_heat_span`): `1 of 175 FEATURE CHECKS (MODEL SEAM) FAILED`, the span check, `two-zone, no lower sensor, heat counter: (21.0, 22.4)`.
- M9 (`_replay_interval` passes `_ctx_of(coord)._current_state.outdoor_temperature`): `1 of 175 ... FAILED`, the outdoor check, `[-5.0, -5.0, -5.0]`.

Failing first for the gate: the `no indoor` row reads `(22.4, 1, True, None)` without it (the 1111 PROOF above).

## Unpinned sites

None at this head: `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_model.py --budget-minutes 3` printed `pinned` for coordinator.py:1111 GUARD_OFF, 1115 RETURN_DEL, 1208 RETURN_DEL and fabric_learning.py:127 RETURN_DEL, each `killed by tests/features_model.py`, against its null control `coordinator.py:403 NULL_COMMENT survived tests/features_model.py`, and `PIN KILLED: 4 pinned, 0 left unpinned` (at 1939840d8f's parent, before the merge, whose production is this head's); the ledger entries are committed. `python3 tools/pr/ci_predict.py` then prints no `ADDED UNPINNED` line. The same command over every driver in play (no `--scripts`, `--budget-minutes 25`) refused, `4 not started for --budget-minutes`.

## Null control

The finder's harness `dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py` (sha1 d655732a024e199dd1ecebfa1b1fa5c13dbb1349, in the tree), `PYTHONPATH=tests/hastub python3 <it> --power 1.43 --cycles 96 | grep CELL`, run from each worktree:

| arm | 7f730058b1 (merge base) | 21b32a7d53 (round 0's live head) | fe38b69b25 (this head) |
|---|---|---|---|
| indoor (lower sensor, null) | scale 1.0000, replays 190 | 1.0000, 190 | 1.0000, 190 |
| no_indoor, no_indoor_rooms | 1.0000, 0 | 1.0000, 0 | 1.0000, 0 |
| no_lower_sensor (no indoor) | 1.0000, 0 | 1.0000, 95 | 1.0000, 0 |
| indoor_no_lower | 0.8086, 95 | 0.9815, 190 | 0.9815, 190 |

`model_lower_U` on no_lower_sensor reads 0.0700 at all three ends. Round 0's 1.15 / 1.29 / 1.43 table and its convergence and perturbation figures describe production this round changes only on no-indoor installs (the gate) and stand.

Companion harness at this head, `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --cycles 384 --truth-scale 1.2`: lower 1.1999, no_lower 1.1999 (`baseline_lower=20.021` = `true_lower=20.021`), no_lower_no_indoor 1.0000 (frozen learner, no replay).

Goldens: no claim file is touched; `tests/env_drift.py --all origin/main` (run.sh's drift mode, `GOLDEN_MODE=drift`) is green in the scoped gate at this head.

## Figures

- At `2094e105a2` (main merged): `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py` CELL lines, `carry=` timings removed, are byte-identical to the same run at d74d5798 (`diff` exit 0; no_lower `house_scale=0.9815 replays=95`, lower and no_lower_no_indoor `1.0000 replays=0`). `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`, `0 new unpinned site(s) against 8938c1bc22`. `python3 tests/closure.py no-copies`: `no test file defines a symbol production also defines`. `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- Scoped gate at `2094e105a2`, `GATE_SCOPE=auto ./tests/run.sh` (`GOLDEN_MODE` left at run.sh's default `strict`): `MODE: SCOPED -- 31 script(s) run, 10 scoped out`; 33 `ok` lines and `1 TEST SCRIPT(S) FAILED`, the one being `tests/golden.py` (strict, 55 `DIFF` fixtures). Null control: `GOLDEN_MODE=strict GOLDEN_REF=origin/main PYTHONPATH=tests/hastub python3 tests/golden.py` in a worktree of origin/main 8938c1bc22 prints the same 354 DIFF/field lines (`diff` exit 0), so the strict red is this environment's BLAS against the canonically recorded fixtures, not this tree; `tests/env_drift.py origin/main` (the drift check fixer.md step 5 names) is `ok` in the same run, and no claim file is touched.
- Companion harness (sha1 7f00fb2633325077b009f8cd0d3978ba5733f97d), `--power 1.43 --cycles 96` at this head, `carry=` (mean wall time per `_closed_carrying_lower_zone` call, the interval's close included) and `replays=`: lower `0.026ms/96 replays=0`; no_lower `0.396ms/96 replays=95`; no_lower_no_indoor `0.020ms/96 replays=0`. At 384 cycles (`--truth-scale 1.2`): 0.026 / 0.317 / 0.021 ms, replays 0 / 383 / 0. Taken while the scoped gate ran on the same 4 cores, so the times are upper bounds; the replay count is exact: one replay per cycle, on two zones with an indoor entity and no lower sensor only.
- D12 combination matrix, `tests/features_model.py`, one closed interval per row (`_TL_CARRY_ROWS`, the house-meter row, `_TL_AXIS_ROWS`), every row tested by the check `only two zones with no lower-floor sensor and an indoor entity carry ...`:
  - Not carrying, stand-in kept, no replay: one zone; two zones with a lower sensor, floor return or not; two zones, no lower sensor, first close; two zones, no lower sensor, no indoor; the same with a room list (two zones read no room list, `rooms.whole_since`).
  - Carrying (lower zone = the replay's end, one replay): two zones, indoor, no lower sensor; and with each of floor return, power entity read, thermal power entity, heat energy counter, room list, buffer tank with its sensor, mixing valve (`manual`), DHW tank with its sensor, wood furnace, emitters (`radiator_power_fraction` 0.5), `no_cooling_circuit`; with the house heat meter, the meter's 3.1 kW replayed.
  - Opening's value held: no interval (10 h gap; power entity mapped and unread) and a failed replay (which still replays once).
  - Heat-counter span rows (the span check): two zones, no lower sensor, anchor 22.4; replay failed, 20.6; lower sensor 21.0; one zone 21.0.
  - Closed-loop rows (192 cycles): no lower sensor 1.0 learnt and the true lower zone carried; lower sensor (null) 1.0.
  - Dismissed, with reason: a cooling or hot-water-only mode closes no interval (`_interval_space_power` returns `None` for a mode heating no rooms, a dwell that saw hot water, an unplanned charge), which is the no-interval row's path; the control surface (frequency control, write targets) and secondary-heat actuation are not read by the carry or `_replay_interval`, which take only the action's power the matrix sets. No user-facing text is touched, so no `translations/` row.
- Enumeration (fixer step 8): readers of the carried value, `grep -nw "_last_house_sample" custom_components/heatpump_optimizer/coordinator.py` at this head prints 1109, 1114, 1222, 3850, 5619, 5623: the carry (1109, 1114), the span anchor (1222, now pinned by the span check), the constructor (3850), `_close_fabric_interval` (5619, 5623, which hands the baseline to both learners: the matrix and closed loop). Callers of `_replay_interval` (`grep -n "_replay_interval(" ...`): the carry, `_propagated_slab`, `_replay_fabric`, all three driven by the outdoor check.
- Class enumeration (the rule prepr names): `grep -n "_replay_step\|room_temperature" custom_components/heatpump_optimizer/coordinator.py` at this head prints 26 lines, the same lines in the same 16 functions as round 0; the class is a learner replay opened from a stand-in for an unmeasured zone. By enclosing function:
  - `_replay_step` (1022), `_replay_interval` (1088, 1093): the replay; its three callers are closed in this diff (the carry, `_replay_fabric`) or already guarded (`_propagated_slab` advances the slab, not a stand-in), and all three now read the opening state's outdoor (the M9 check).
  - `_update_current_state` (6501, 6503, 6505, 6531, 6675, 6694, 6697): the writers. 6531 and 6697 write the lower-zone stand-in into the published state, deliberately unchanged (alternative (a) above); the baseline the learners and a counter span replay is carried in this diff. 6694 is the slab's first seed, advanced by `_propagated_slab`: already guarded.
  - `_async_learn_house_heat_loss` (5655, 5688): reads the measured upper zone; with no indoor entity frozen by `learner_room_unread`, the predicate the carry's gate now shares.
  - `_record_accuracy` (9771): already guarded by `learner_room_unread` on the same line.
  - `_run_system_identification` (10811): sysid models its hidden lower zone itself, never the state's stand-in: already guarded.
  - Non-learners, outside the class: `_async_drive_pumps` (4558), `_space_demand_kw` (5182), `_solve_record` (6197), `_thermal_view` (7663), `_guard_floor_hold` (8610), `_maybe_run_fuse_advisor` (8773, 8774), `_mold_floor_series` (8953), `_track_curve_comfort` (9002), `record_setpoint_override` (10709), `async_simulate` (11004, 11009).
- Gate scope: `python3 tests/closure.py select --diff 7f730058b1 --workdir $D` prints `MODE: SCOPED -- 31 script(s) run, 10 scoped out`. `GATE_SCOPE=auto GOLDEN_MODE=drift ./tests/run.sh` at this head (2623 s, 3 lanes): `33 TEST SCRIPT(S) PASSED; 9 SCOPED OUT AND NOT RUN`, no FAILED line; among them `tests/features.py`, `tests/features_model.py`, `tests/entities.py`, `tests/doc_claims.py`, `tests/structure.py`, `tests/typing_ruler.py`, `tests/env_drift.py --all origin/main`, `tests/harness_headers.py`.
- Structure ratchet, `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, `seam_cut_total` 415. This round's first cut of the gate read `class_excess_loc` and `module_excess_loc` +4 each; paid by condensing the docstring the gate extends; a cut folding the close into the tuple assignment read `seam_cut_total` +7 and was not taken. No raise.
- `python3 tools/audit/archscore/score.py --diff 21b32a7d53`: `dS +0.0000 NULL` (this round's delta); `--diff 7f730058b1`: `dS -0.0029`, `coord_footprint 2473 -> 2478`, as round 0 (Architecture score).
- Kernels: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` at this head prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- `vacuous_probe.py --head HEAD --base 7f730058b1 --body BODY.md` (proto/vacuous-probe) at this head: `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)`.
- `python3 tools/pr/ci_predict.py` at this head: `CI PREDICT: no closures, fast, governance or instrument red predicted against 7f730058b123` and no unpinned site.

## Architecture score

- `coord_footprint` 2473 -> 2478 (`python3 tools/audit/archscore/score.py --diff 7f730058b1`: dS -0.0029), unchanged by this round (`--diff 21b32a7d53`: dS +0.0000): the carry's statements orchestrate what only the coordinator holds (the process worker, the live model, the weather and house meter `_replay_interval` reads, the fabric baseline); the value is `fabric_learning.carried_lower_zone`'s and the reader test `learner_room_unread`'s, both outside the footprint.

## Red checks

- `tests / mutation` at bbcb35e003 (round 0's head): red by construction on the 4 added unpinned sites round 0 named; each is killed by `tests/features_model.py` and pinned in this diff (Unpinned sites), so `ci_predict.py` predicts no mutation red at this head. No cheaper detector exists: the pin is the ledger entry `mutation-autofix` or `mutation_table.py --pin-killed` writes (`ci-autofix.md`).

- `tests / closures` at d74d57981b (job 150878683141): `closure.py no-copies` printed `COPY-CLAIMED: tests/debug_collect.py defines 'kept', which is production's slab_seed.kept`. Inherited, not this diff's: the same `kept` is in `tests/debug_collect.py` at the merge base 884ac91c80, and main renamed it in 4bcd628c71 (`tests: rename debug_collect's ring-load result off production's slab_seed.kept`), which this merge brings in; `python3 tests/closure.py no-copies` at 2094e105a2 prints `closure: no test file defines a symbol production also defines`. Cheaper detector: `closure.py no-copies` itself runs locally in under a second, and prepr's code-keyed step runs it; no new one is owed for a red this branch inherited.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.



