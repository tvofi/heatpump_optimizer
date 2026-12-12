Closes R11-D12-TWOZONE-NO-LOWER-LEARNER (roster carry from R11-D12-no-indoor-lower-floor, item 9d280c72). On a two-zone model with the indoor entity mapped and no lower-floor sensor configured, the fabric baseline `_last_house_sample` held the room-temperature stand-in as its lower zone, so every house-learner replay opened that zone about 1 K cold of the floor it models; the upper zone then received less inter-zone heat than the plant passed up, and `_async_learn_house_heat_loss` booked the gap as loss. The suspected cause is confirmed: carrying the modelled lower zone removes the drift (Null control below).

The fix: `_closed_carrying_lower_zone` (coordinator.py, seam `learning` in `tests/seam_map.json`) closes the interval as before and, on two zones with no `lower_floor_temp_entity`, replays the closed interval through `_replay_interval` (the inputs both learners replay) and writes the replay's lower zone into the new baseline through `fabric_learning.carried_lower_zone`; with no interval (hot-water dwell, unread power, a gap outside the sample bounds) or a failed replay, the opening baseline's value holds. The published state, the solver's start state and every comfort reader keep the stand-in: only the learners' baseline moves.

Choice between the brief's two shapes (fixer.md step 17), measured with the companion harness `dev/audit/harnesses/twozone_lower_carry.py` (sha1 bc4c2231a0d591dfa7d7a6a4009818fab2f6c454) at 384 cycles, P=1.43: with the plant's true `house_heat_loss_scale` at 1.2 / 0.8, the carried learner reaches 1.1999 / 0.8000 on the no-lower arm, as the lower-sensor arm does. Freezing the house learner on two zones with no lower sensor (the losing alternative) holds the scale at its configured 1.0 on that arm whatever the plant (a frozen learner does not move), so a mis-sized nameplate is never corrected on that install class; it also adds a second freeze reason beside `learner_room_unread`. Other alternatives not taken: (a) carry the modelled lower zone in the published state (`_update_current_state`), which would also move the solver's start state and the comfort readers (`_guard_floor_hold`, `_track_curve_comfort`, `_async_drive_pumps`) onto a model value: a wider product change than the brief, and those readers would treat the model's value as evidence; (b) fall back to the plan's `lower_temp_trajectory` (`_open_loop_plan_value`), which needs a solve between cycles and starts from the same stand-in; (c) no hold on a missing interval, which reverts the baseline to the stand-in at every hot-water dwell, more often than the lower zone's convergence time.

## Head

e28261b35824fa6b590d38fd2b336cd45c7e0b20, merge base origin/main dc0facbae733e874449a7733d8f349964c8c68a0 (origin/main tip at measurement), measured 2026-12-12T13:13Z-14:00Z. Production at e28261b358 differs from f15c61411b (where most figures below were taken) by one line: `interval: FabricInterval | None = coord._close_fabric_interval()` in `_closed_carrying_lower_zone`, its type annotation.

## Mutation proof

Killing check: `env PYTHONPATH=tests/hastub python3 tests/features_model.py`, checks `R11-D12-TWOZONE-NO-LOWER-LEARNER: with no lower-floor sensor the house scale holds at the plant's 1.0 ...` and `R11-D12-TWOZONE-NO-LOWER-LEARNER: only two zones with no lower-floor sensor carry ...`.

`python3 tools/audit/seat/mutant_run.py --probe --diff dc0facbae7...HEAD --mutant '<site> LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, one call per site, at f15c61411b (5764 re-run at e28261b358, same line):

```
PROOF custom_components/heatpump_optimizer/coordinator.py:5764 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:1094 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:1139 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

5764 is the fix's own revert (`interval = self._close_fabric_interval()`); 1094 and 1139 revert the dropped `outdoor` parameter of `_replay_interval`. Failing first: the closed-loop check copied onto the merge base prints `two-zone, no lower sensor: scale 0.7812 baseline lower 23.582 true 24.532` and `1 of 171 FEATURE CHECKS (MODEL SEAM) FAILED`; at the head `ALL 173 FEATURE CHECKS (MODEL SEAM) PASSED`.

The diff arm, `python3 tools/audit/seat/mutant_run.py --report-only --diff dc0facbae7...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'` over all 13 mutants `--list` draws, prints no `SURVIVED` line.

## Unpinned sites

`python3 tools/pr/ci_predict.py` lists four ADDED UNPINNED sites; each is killed by `tests/features_model.py` in the diff arm above (no `SURVIVED` line), left to `mutation-autofix` to pin:
- custom_components/heatpump_optimizer/coordinator.py:1111 GUARD_OFF (the carry's gate): the matrix check's one-zone, lower-sensor and first-close rows.
- custom_components/heatpump_optimizer/coordinator.py:1115 RETURN_DEL (`return interval`): every matrix row's interval-handed-on field, and the closed loop.
- custom_components/heatpump_optimizer/coordinator.py:1208 RETURN_DEL (`_replay_fabric`'s return): the closed loop (no replay, no house fold) and the meter check `the house meter's kW reaches a fabric learner's replay step as given`.
- custom_components/heatpump_optimizer/fabric_learning.py:127 RETURN_DEL (`carried_lower_zone`): the check `carried_lower_zone moves the baseline's lower zone alone`.

## Null control

The finder's harness `dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py` (sha1 d655732a024e199dd1ecebfa1b1fa5c13dbb1349, in the tree), `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round11/D12-survey-p3/lower_floor_no_indoor.py --power P | grep CELL`, 96 cycles, `house_scale=` field:

| arm | dc0facbae7 P=1.15 / 1.29 / 1.43 | f15c61411b P=1.15 / 1.29 / 1.43 |
|---|---|---|
| indoor (lower sensor, null) | 0.9998 / 1.0000 / 1.0000 | 0.9998 / 1.0000 / 1.0000 |
| no_indoor, no_indoor_rooms, no_lower_sensor | 1.0000 each | 1.0000 each |
| indoor_no_lower | 0.8138 / 0.8104 / 0.8086 | 1.0099 / 0.9937 / 0.9815 |

At P=1.29, `diff` of the two ends' CELL lines prints only the two no-lower arms: the indoor, no_indoor and no_indoor_rooms lines are byte-identical; on the no-lower arms `replays` (the carry's own) and `model_lower_U` (the lower U the scale multiplies) move beside `house_scale`. The head's residual at 96 cycles is the carry's start-up transient (the first opening holds the stand-in): `--power 1.43 --cycles N` reads 0.9278 / 0.9815 / 0.9990 / 0.9999 at N = 48 / 96 / 192 / 384 at the head, against 0.7767 at N = 384 at the merge base, so the base drifts on and the head converges. Perturbation (companion harness, 384 cycles, P=1.43): `--truth-scale 1.2` reads no_lower 1.1999 at the head and 0.9348 at the base, lower arm 1.1999 both; `--truth-scale 0.8` reads 0.8000 head and 0.6195 base, lower arm 0.8000 both; at 1.0, 0.9999 head and 0.7767 base. The baseline's lower zone (`baseline_lower=`) equals the plant's (`true_lower=`) to the printed 0.001 K at the head on every run and equals the upper (the stand-in) at the base.

Goldens: `tests/golden.py` and `tests/env_drift.py --all origin/main` in the scoped gate under `GOLDEN_MODE=drift`; no claim file is touched.

## Figures

- Finder's harness, both ends: the command in Null control, P in 1.15 / 1.29 / 1.43, at dc0facbae7 and at f15c61411b's production tree (04f2b39787 onward; later commits change tests and `tests/closures.json` only).
- Companion harness: `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/twozone_lower_carry.py --cycles 384 --truth-scale S` for S in 1.0 / 1.2 / 0.8, run at the head and with the file copied onto the merge base; figures in Null control. The carry's cost, its `carry=` field: 0.309 / 0.312 / 0.340 ms per call over 384 calls on this host (one `_replay_step` per cycle, on two-zone installs with no lower sensor only); the lower arm reads 0.001 ms (the gate alone).
- D12 combination matrix (zones x lower-floor sensor x indoor entity x floor return x house heat meter x interval availability), `tests/features_model.py`, `_TL_CARRY_ROWS` plus the meter row, every row tested: one zone; two zones with a lower sensor, floor return or not; two zones with no lower sensor at the first close: the stand-in kept and no replay (the merge base's behaviour). Two zones with no lower sensor, indoor mapped or not, floor return or not: carried to the replay's end, one replay; with the house meter mapped, the meter's kW replayed; no interval (10 h gap) or a failed replay: the opening's value held. Every row hands the learners the interval `_close_fabric_interval` closed. The closed-loop rows (lower sensor mapped, the null, and not) are the check above the matrix. Room list and buffer/valve/secondary-heat/DHW/cooling axes: the carry reads none of them; they reach it only through `_replay_interval`'s own inputs, unchanged.
- Enumeration (fixer step 8, the brief's rule): `grep -n "_replay_step\|room_temperature" custom_components/heatpump_optimizer/coordinator.py` at f15c61411b prints 26 lines; the class is a learner replay opened from a stand-in for an unmeasured zone. Each by enclosing function:
  - `_replay_step` (1022), `_replay_interval` (1088, 1093): the replay; its callers `grep -n "_replay_interval(" custom_components/heatpump_optimizer/coordinator.py`: the carry and `_replay_fabric` (closed in this diff: the house learner's opening is now carried; the lower-floor learner runs only with a lower sensor, whose reading is its opening) and `_propagated_slab` (the slab, already propagated, not a stand-in).
  - `_update_current_state` (6501, 6503, 6505, 6531, 6675, 6694, 6697): the writers. 6531 and 6697 write the lower-zone stand-in into the published state, deliberately unchanged (alternative (a)); the baseline the learners replay is carried in this diff. 6694 is the slab's first seed, advanced by `_propagated_slab`: already guarded.
  - `_async_learn_house_heat_loss` (5655, 5688): reads the measured upper zone; with no indoor entity already frozen by `learner_room_unread`.
  - `_record_accuracy` (9771): already guarded by `learner_room_unread` on the same line.
  - `_run_system_identification` (10811): sysid models its hidden lower zone itself (`sysid.py`, its steady-state solve for `lower`), never the state's stand-in: already guarded.
  - Non-learners, out of the class: `_async_drive_pumps` (4558), `_space_demand_kw` (5182), `_solve_record` (6197), `_thermal_view` (7663), `_guard_floor_hold` (8610), `_maybe_run_fuse_advisor` (8773, 8774), `_mold_floor_series` (8953), `_track_curve_comfort` (9002), `record_setpoint_override` (10709), `async_simulate` (11004, 11009).
- Gate scope: `python3 tests/closure.py select --diff dc0facbae7 --workdir $D` prints `MODE: SCOPED -- 31 script(s) run, 10 scoped out`; `GATE_SCOPE=auto GOLDEN_MODE=drift PYTHONPATH=tests/hastub ./tests/run.sh` at 33c8f9779c (with the closures entry uncommitted in the tree): 29 scripts ok, `tests/doc_claims.py` and `tests/typing_ruler.py` FAILED. `typing_ruler.py` read one `no-any-return` in coordinator.py (green at the merge base): the helper returned `coord._close_fabric_interval()` through `coord: Any`; repaired at e28261b358 by annotating the interval, after which `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py` prints `ALL 12 typing-ruler source checks PASSED`. `doc_claims.py` refused a 41-word sentence in the new `tests/features_model.py` comment (comment ratchet `long units 0 -> 1`); split at e28261b358, after which it exits 0. `tests/env_drift.py --all origin/main`, `tests/golden.py` and `tests/card_drift.mjs origin/main` were green in that run.
- Structure ratchet, `python3 tests/structure.py`: the first cut read `class_excess_loc` +15, `module_excess_loc` +17, `seam_cut_total` +1. Paid by: dropping `_replay_interval`'s `outdoor` parameter, which all three callers passed as the opening state's own `outdoor_temperature`; cutting prose that restated another docstring (`_close_fabric_interval`'s meter paragraph, `_interval_space_power`'s; its first paragraph, `FabricInterval`'s; `_async_learn_interval`'s ordering paragraph, `FabricInterval`'s; the house learner's Newton derivation and coefficient comment, `fold_house_heat_loss`'s and `learner_newton_step`'s); and moving the new baseline's value into `fabric_learning.carried_lower_zone` (pure, tested without a coordinator), which also took the ThermalState field read the seam table counted (`lower_floor_temperature` referenced by `learning`, owned by none) out of the coordinator. Now every row passes; recorded gains `class_excess_loc` 16946 -> 16943, `max_class_loc` 7568 -> 7555 (commit 04f2b39787). No raise.
- Kernels: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.
- `vacuous_probe.py --head HEAD --base dc0facbae7 --body BODY.md` (proto/vacuous-probe) at e28261b358 prints `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)`.
- `python3 tools/pr/ci_predict.py --apply-inert` classified the companion harness into `tests/harness_headers.py`'s closure (commit f15c61411b); before it `ci_predict.py` printed `PREDICT tests / closures INERT READS tests/harness_headers.py: dev/audit/harnesses/twozone_lower_carry.py`, after it `no closures, fast, governance or instrument red predicted`.

## Architecture score

- `coord_footprint` 2473 -> 2478 (`python3 tools/audit/archscore/score.py --diff dc0facbae7` at e28261b358: dS -0.0029): the carry's five statements (its gate, the replay, the baseline write, the interval handed on, and the interval's type annotation that mypy's `no-any-return` needs through `coord: Any`) orchestrate what only the coordinator holds (the process worker, the live model, the weather and the house meter `_replay_interval` reads, and the fabric baseline); the value itself is `fabric_learning.carried_lower_zone`'s, outside the footprint.

## Red checks

- `tests / mutation` at e28261b35824: red by construction on the 4 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push. Each is killed by `tests/features_model.py` in the diff arm (Mutation proof); no cheaper detector exists, since the pin is the ledger entry that job writes (`ci-autofix.md`).

## Forward-carry

- Carry 0 (moved from R11-D12-no-indoor-lower-floor, item 9d280c72; the house scale's drift on two zones with no lower-floor sensor): built in this pull request, the carry shape, re-measured at dc0facbae7 with the same harness and arm (Null control). Carry: dismissed: built here

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
